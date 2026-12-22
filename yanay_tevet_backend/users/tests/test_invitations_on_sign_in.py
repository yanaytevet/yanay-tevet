from unittest.mock import AsyncMock, patch

from django.test import TestCase

from shopping_lists.enums.shopping_list_role import ShoppingListRole
from shopping_lists.managers.shopping_list_manager import ShoppingListManager
from shopping_lists.models.shopping_list import ShoppingList
from shopping_lists.models.shopping_list_membership import ShoppingListMembership
from special_dates.enums.special_date_calendar_role import SpecialDateCalendarRole
from special_dates.managers.special_date_calendar_manager import SpecialDateCalendarManager
from special_dates.models.special_date_calendar import SpecialDateCalendar
from special_dates.models.special_date_calendar_membership import SpecialDateCalendarMembership
from task_management.enums.project_role import ProjectRole
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from users.enums.invitation_membership_type import InvitationMembershipType
from users.enums.invitation_status import InvitationStatus
from users.enums.permissions import Permissions
from users.managers.invitation_manager import InvitationManager
from users.models import Invitation, User
from users.schemas.invitation_schema import InvitationMembership

GOOGLE_LOGIN = 'users.views.auth_views.google_login_view'


class InvitationsOnSignInTest(TestCase):
    """Signing in with Google applies the pending invitations sent to that address."""

    @classmethod
    def setUpTestData(cls) -> None:
        cls.owner = User.objects.create(username='owner@example.com', email='owner@example.com')
        cls.shopping_list = ShoppingList.objects.create(name='Groceries', owner=cls.owner)

    async def sign_in(self, email: str, expected_status: int = 200) -> dict:
        id_info = {'email': email, 'email_verified': True, 'given_name': 'Given', 'family_name': 'Family'}
        with patch(f'{GOOGLE_LOGIN}.GoogleLoginView._exchange_code_for_id_token', AsyncMock(return_value='token')), \
                patch(f'{GOOGLE_LOGIN}.id_token.verify_oauth2_token', return_value=id_info):
            response = await self.async_client.post(
                '/auth/google-login/', {'google_code': 'code'}, content_type='application/json')
        self.assertEqual(response.status_code, expected_status)
        return response.json()

    def list_membership(self, object_id: int | None = None) -> InvitationMembership:
        return InvitationMembership(
            type=InvitationMembershipType.SHOPPING_LIST,
            object_id=self.shopping_list.id if object_id is None else object_id,
            role=ShoppingListRole.COLLABORATOR.value,
        )

    async def invite_to_list(self, email: str, object_id: int | None = None) -> Invitation:
        return await Invitation.objects.acreate(
            email=email,
            permissions=[Permissions.SHOPPING_LISTS.value],
            membership=self.list_membership(object_id),
            invited_by=self.owner,
        )

    async def count_memberships(self, email: str) -> int:
        return await ShoppingListMembership.objects.filter(
            shopping_list=self.shopping_list, user__email=email).acount()

    async def test_a_new_user_gets_the_access_they_were_invited_to(self) -> None:
        invitation = await self.invite_to_list('new@example.com')
        body = await self.sign_in('New@Example.com')
        self.assertIn(Permissions.SHOPPING_LISTS.value, body['user']['permissions'])
        self.assertEqual(await self.count_memberships('New@Example.com'), 1)
        await invitation.arefresh_from_db()
        self.assertEqual(invitation.status, InvitationStatus.ACCEPTED)
        self.assertIsNotNone(invitation.accepted_at)

    async def test_an_existing_user_gets_it_at_the_next_sign_in_and_only_once(self) -> None:
        user = await User.objects.acreate(username='stuck@example.com', email='stuck@example.com')
        await self.invite_to_list('stuck@example.com')
        await self.sign_in('stuck@example.com')
        self.assertEqual(await self.count_memberships('stuck@example.com'), 1)

        await ShoppingListMembership.objects.filter(user=user).adelete()
        await self.sign_in('stuck@example.com')
        self.assertEqual(await self.count_memberships('stuck@example.com'), 0)

    async def test_without_an_invitation_nothing_is_granted(self) -> None:
        invitation = await self.invite_to_list('someone.else@example.com')
        body = await self.sign_in('new@example.com')
        self.assertEqual(body['user']['permissions'], [])
        self.assertEqual(await self.count_memberships('new@example.com'), 0)
        await invitation.arefresh_from_db()
        self.assertEqual(invitation.status, InvitationStatus.PENDING)

    async def test_a_deleted_target_is_skipped_and_the_other_invitations_apply(self) -> None:
        deleted_list = await ShoppingList.objects.acreate(name='Gone', owner=self.owner)
        orphan = await self.invite_to_list('new@example.com', deleted_list.id)
        await self.invite_to_list('new@example.com')
        await deleted_list.adelete()
        await self.sign_in('new@example.com')
        self.assertEqual(await self.count_memberships('new@example.com'), 1)
        await orphan.arefresh_from_db()
        self.assertEqual(orphan.status, InvitationStatus.PENDING)

    async def test_an_invitation_that_fails_does_not_break_the_sign_in(self) -> None:
        await self.invite_to_list('new@example.com')
        with patch.object(InvitationManager, '_apply_invitation', AsyncMock(side_effect=ValueError)):
            body = await self.sign_in('new@example.com')
        self.assertIs(body['is_authenticated'], True)

    async def test_an_inactive_user_gets_nothing(self) -> None:
        await User.objects.acreate(username='off@example.com', email='off@example.com', is_active=False)
        invitation = await self.invite_to_list('off@example.com')
        await self.sign_in('off@example.com', expected_status=401)
        self.assertEqual(await self.count_memberships('off@example.com'), 0)
        await invitation.arefresh_from_db()
        self.assertEqual(invitation.status, InvitationStatus.PENDING)

    async def test_an_old_invitation_does_not_lower_a_role(self) -> None:
        user = await User.objects.acreate(username='stuck@example.com', email='stuck@example.com')
        project = await TaskProject.objects.acreate(name='Work', owner=self.owner)
        await TaskProjectMembership.objects.acreate(project=project, user=user, role=ProjectRole.OWNER)
        await Invitation.objects.acreate(
            email='stuck@example.com',
            membership=InvitationMembership(
                type=InvitationMembershipType.TASK_PROJECT,
                object_id=project.id,
                role=ProjectRole.COLLABORATOR.value,
            ),
        )
        await self.sign_in('stuck@example.com')
        membership = await TaskProjectMembership.objects.aget(project=project, user=user)
        self.assertEqual(membership.role, ProjectRole.OWNER)

    async def test_removing_someone_cancels_their_pending_invitation(self) -> None:
        user = await User.objects.acreate(username='stuck@example.com', email='stuck@example.com')
        await ShoppingListMembership.objects.acreate(shopping_list=self.shopping_list, user=user)
        await self.invite_to_list('stuck@example.com')
        other_invitation = await self.invite_to_list('someone.else@example.com')
        await ShoppingListManager(self.owner).unshare(self.shopping_list, 'stuck@example.com')
        await self.sign_in('stuck@example.com')
        self.assertEqual(await self.count_memberships('stuck@example.com'), 0)
        self.assertTrue(await Invitation.objects.filter(id=other_invitation.id).aexists())

    async def test_removing_a_calendar_member_cancels_their_pending_invitation(self) -> None:
        user = await User.objects.acreate(username='stuck@example.com', email='stuck@example.com')
        calendar = await SpecialDateCalendar.objects.acreate(name='Dates', owner=self.owner)
        await Invitation.objects.acreate(
            email='stuck@example.com',
            membership=InvitationMembership(
                type=InvitationMembershipType.SPECIAL_DATE_CALENDAR,
                object_id=calendar.id,
                role=SpecialDateCalendarRole.EDITOR.value,
            ),
        )
        await SpecialDateCalendarManager(self.owner).remove_member(calendar, user.id)
        await self.sign_in('stuck@example.com')
        self.assertFalse(await SpecialDateCalendarMembership.objects.filter(user=user).aexists())
