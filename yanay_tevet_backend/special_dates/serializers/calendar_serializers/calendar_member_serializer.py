from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from special_dates.enums.calendar_role import CalendarRole
from special_dates.managers.event_manager import EventManager
from special_dates.models.calendar_membership import CalendarMembership


class CalendarMemberSchema(Schema):
    user_id: int
    name: str
    email: str
    role: CalendarRole
    is_me: bool


class CalendarMemberSerializer(Serializer[CalendarMemberSchema]):
    async def inner_serialize(self, obj: CalendarMembership) -> CalendarMemberSchema:
        user = await obj.get_user()
        return CalendarMemberSchema(
            user_id=obj.user_id,
            name=EventManager.display_name(user),
            email=user.email if user is not None else '',
            role=CalendarRole(obj.role),
            is_me=self.user is not None and obj.user_id == self.user.id,
        )
