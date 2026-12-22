from asgiref.sync import sync_to_async

from apartment_hunt.models.project_membership import ProjectMembership
from apartment_hunt.models.rental_project import RentalProject
from common.time_utils import TimeUtils
from emails.email_templates.invitation_email import InvitationEmail, InvitationEmailContext
from itinerary_lists.models.itinerary_list import ItineraryList
from itinerary_lists.models.itinerary_list_membership import ItineraryListMembership
from shopping_lists.models.shopping_list import ShoppingList
from shopping_lists.models.shopping_list_membership import ShoppingListMembership
from special_dates.models.special_date_calendar import SpecialDateCalendar
from special_dates.models.special_date_calendar_membership import SpecialDateCalendarMembership
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from users.enums.invitation_membership_type import InvitationMembershipType
from users.enums.invitation_status import InvitationStatus
from users.enums.permissions import Permissions
from users.models.invitation import Invitation
from users.models.user import User
from users.schemas.invitation_schema import InvitationMembership
from workout_plan.models.workout_plan import WorkoutPlan
from workout_plan.models.workout_plan_membership import WorkoutPlanMembership
from yanay_tevet_backend.logger import app_logger


class InvitationResult:
    """Outcome of an invite call, so callers/UI can phrase the response."""

    def __init__(self, applied_immediately: bool, invitation: Invitation | None) -> None:
        self.applied_immediately = applied_immediately
        self.invitation = invitation


class InvitationManager:
    def __init__(self, inviter: User | None = None) -> None:
        self.inviter = inviter

    async def invite(
        self,
        email: str,
        permissions: list[Permissions],
        membership: InvitationMembership | None = None,
    ) -> InvitationResult:
        normalized = Invitation.normalize_email(email)

        existing_user = await User.objects.filter(email__iexact=normalized).afirst()
        if existing_user is not None:
            # Edge case: invitee already has an account — grant access now, no email.
            await self._grant_permissions(existing_user, permissions)
            await self._grant_membership(existing_user, membership)
            return InvitationResult(applied_immediately=True, invitation=None)

        # Edge case: a pending invitation for the same target already exists — merge
        # into it instead of creating a duplicate, and don't re-email.
        match = await self._find_matching_pending(normalized, membership)
        if match is not None:
            await self._merge_into(match, permissions, membership)
            return InvitationResult(applied_immediately=False, invitation=match)

        invitation = await Invitation.objects.acreate(
            email=normalized,
            permissions=[permission.value for permission in permissions],
            membership=membership,
            invited_by=self.inviter,
        )
        await self._send_email(invitation)
        return InvitationResult(applied_immediately=False, invitation=invitation)

    async def list_pending_for_membership(
        self, membership_type: InvitationMembershipType, object_id: int
    ) -> list[Invitation]:
        """Pending invitations whose membership targets the given object."""
        return [
            invitation
            async for invitation in Invitation.objects.filter(
                status=InvitationStatus.PENDING,
                membership__type=membership_type.value,
                membership__object_id=object_id,
            )
        ]

    async def cancel_pending(self, user: User, membership_type: InvitationMembershipType, object_id: int) -> None:
        """Call when a user is removed from a target: a pending invitation left behind would give the
        access back at their next sign-in."""
        if not user.email:
            return
        await Invitation.objects.filter(
            email=Invitation.normalize_email(user.email),
            status=InvitationStatus.PENDING,
            membership__type=membership_type.value,
            membership__object_id=object_id,
        ).adelete()

    async def apply_for_user(self, user: User) -> None:
        """Apply every pending invitation addressed to a user who just signed in.

        The caller must have proven that the user owns ``user.email``. One invitation that fails is
        logged and stays pending, so it blocks neither the others nor the sign-in.
        """
        if not user.is_active or not user.email:
            return
        try:
            pending = await Invitation.get_pending_for_email(user.email)
        except Exception:
            # A stored membership that no longer matches its schema fails while loading.
            app_logger.logger.exception('Could not load the pending invitations of user %s', user.id)
            return
        for invitation in pending:
            try:
                await self._apply_invitation(user, invitation)
            except Exception:
                app_logger.logger.exception('Could not apply invitation %s', invitation.id)

    async def _apply_invitation(self, user: User, invitation: Invitation) -> None:
        # The membership foreign keys are only checked at commit, so look for a deleted target up front.
        if not await self._target_exists(invitation.membership):
            app_logger.logger.info('Invitation %s skipped: its target no longer exists.', invitation.id)
            return
        await self._grant_permissions(user, [Permissions(value) for value in invitation.permissions])
        # Someone who already has access keeps their role: an old invitation must not lower it.
        await self._grant_membership(user, invitation.membership, overwrite_role=False)
        invitation.status = InvitationStatus.ACCEPTED
        invitation.accepted_at = TimeUtils.now()
        await invitation.asave(update_fields=['status', 'accepted_at'])

    @classmethod
    async def _target_exists(cls, membership: InvitationMembership | None) -> bool:
        if membership is None:
            return True
        match membership.type:
            case InvitationMembershipType.RENTAL_PROJECT:
                targets = RentalProject.objects
            case InvitationMembershipType.TASK_PROJECT:
                targets = TaskProject.objects
            case InvitationMembershipType.ITINERARY_LIST:
                targets = ItineraryList.objects
            case InvitationMembershipType.SHOPPING_LIST:
                targets = ShoppingList.objects
            case InvitationMembershipType.SPECIAL_DATE_CALENDAR:
                targets = SpecialDateCalendar.objects
            case InvitationMembershipType.WORKOUT_PLAN:
                targets = WorkoutPlan.objects
        return await targets.filter(id=membership.object_id).aexists()

    async def _find_matching_pending(
        self, normalized_email: str, membership: InvitationMembership | None
    ) -> Invitation | None:
        pending = await Invitation.get_pending_for_email(normalized_email)
        for invitation in pending:
            if self._same_membership(invitation.membership, membership):
                return invitation
        return None

    @classmethod
    def _same_membership(
        cls, left: InvitationMembership | None, right: InvitationMembership | None
    ) -> bool:
        if left is None or right is None:
            return left is None and right is None
        return left.type == right.type and left.object_id == right.object_id

    async def _merge_into(
        self,
        invitation: Invitation,
        permissions: list[Permissions],
        membership: InvitationMembership | None,
    ) -> None:
        merged = list(invitation.permissions)
        for permission in permissions:
            if permission.value not in merged:
                merged.append(permission.value)
        invitation.permissions = merged
        if membership is not None:
            invitation.membership = membership
        await invitation.asave(update_fields=['permissions', 'membership'])

    @classmethod
    async def _grant_permissions(cls, user: User, permissions: list[Permissions]) -> None:
        updated = list(user.permissions)
        changed = False
        for permission in permissions:
            if permission.value not in updated:
                updated.append(permission.value)
                changed = True
        if changed:
            user.permissions = updated
            await user.asave(update_fields=['permissions'])

    @classmethod
    async def _grant_membership(
        cls, user: User, membership: InvitationMembership | None, overwrite_role: bool = True
    ) -> None:
        if membership is None:
            return
        create_defaults = {'role': membership.role}
        update_defaults = create_defaults if overwrite_role else {}
        match membership.type:
            case InvitationMembershipType.RENTAL_PROJECT:
                await ProjectMembership.objects.aupdate_or_create(
                    project_id=membership.object_id,
                    user_id=user.id,
                    defaults=update_defaults,
                    create_defaults=create_defaults,
                )
            case InvitationMembershipType.TASK_PROJECT:
                await TaskProjectMembership.objects.aupdate_or_create(
                    project_id=membership.object_id,
                    user_id=user.id,
                    defaults=update_defaults,
                    create_defaults=create_defaults,
                )
            case InvitationMembershipType.ITINERARY_LIST:
                await ItineraryListMembership.objects.aupdate_or_create(
                    itinerary_list_id=membership.object_id,
                    user_id=user.id,
                    defaults=update_defaults,
                    create_defaults=create_defaults,
                )
            case InvitationMembershipType.SHOPPING_LIST:
                await ShoppingListMembership.objects.aupdate_or_create(
                    shopping_list_id=membership.object_id,
                    user_id=user.id,
                    defaults=update_defaults,
                    create_defaults=create_defaults,
                )
            case InvitationMembershipType.SPECIAL_DATE_CALENDAR:
                # get_or_create, not update_or_create: never demote someone who is already a member (e.g. the owner).
                await SpecialDateCalendarMembership.objects.aget_or_create(
                    calendar_id=membership.object_id,
                    user_id=user.id,
                    defaults={'role': membership.role},
                )
            case InvitationMembershipType.WORKOUT_PLAN:
                # get_or_create: never demote the owner if they are invited to their own plan.
                await WorkoutPlanMembership.objects.aget_or_create(
                    plan_id=membership.object_id,
                    user_id=user.id,
                    defaults={'role': membership.role},
                )

    async def _send_email(self, invitation: Invitation) -> None:
        inviter_name = self.inviter.get_full_name() if self.inviter is not None else ''
        context = InvitationEmailContext(inviter_name=inviter_name)
        await sync_to_async(InvitationEmail().send_to_address)(context, invitation.email)
