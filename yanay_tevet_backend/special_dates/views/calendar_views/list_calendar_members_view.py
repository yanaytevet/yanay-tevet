from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.exceptions.object_doesnt_exist_api_exception import ObjectDoesntExistAPIException
from common.simple_api.views.item_by_id_api_mixin import ItemByIdPath
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.permissions_checkers.calendar_member_permission_checker import (
    CalendarMemberPermissionChecker,
)
from special_dates.serializers.calendar_serializers.calendar_member_serializer import (
    CalendarMemberSchema,
    CalendarMemberSerializer,
)
from users.serializers.invitation.pending_invitation_serializer import (
    PendingInvitationSchema,
    PendingInvitationSerializer,
)


class CalendarMembersSchema(Schema):
    members: list[CalendarMemberSchema]
    pending_invitations: list[PendingInvitationSchema]


class ListCalendarMembersView(SimpleGetAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return CalendarMembersSchema

    @classmethod
    def get_path_args_schema(cls) -> Type[Schema]:
        return ItemByIdPath

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> CalendarMembersSchema:
        calendar = await Calendar.objects.filter(id=path.object_id).afirst()
        if calendar is None:
            raise ObjectDoesntExistAPIException(Calendar, path.object_id)
        user = await api_request.future_user
        await CalendarMemberPermissionChecker(calendar).async_raise_exception_if_not_valid(user)
        manager = CalendarManager(user)
        member_serializer = CalendarMemberSerializer(user)
        pending_serializer = PendingInvitationSerializer()
        return CalendarMembersSchema(
            members=[await member_serializer.serialize(m) for m in await manager.list_members(calendar)],
            pending_invitations=[await pending_serializer.serialize(p) for p in await manager.list_pending_invitations(calendar)],
        )
