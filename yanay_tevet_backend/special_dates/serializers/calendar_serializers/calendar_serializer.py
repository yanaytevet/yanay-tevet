from typing import Optional

from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from special_dates.enums.calendar_role import CalendarRole
from special_dates.managers.event_manager import MAX_EVENTS_PER_CALENDAR, EventManager
from special_dates.models.calendar import Calendar
from special_dates.models.calendar_membership import CalendarMembership


class CalendarSchema(Schema):
    id: int
    name: str
    owner_name: str
    is_owner: bool
    member_count: int
    event_count: int
    max_event_count: int
    hide_from_upcoming: bool
    join_token: Optional[str]


class CalendarSerializer(Serializer[CalendarSchema]):
    """Serialized from the point of view of `self.user` — only the owner sees the join token."""

    async def inner_serialize(self, obj: Calendar) -> CalendarSchema:
        membership = await CalendarMembership.objects.filter(calendar_id=obj.id, user_id=self.user.id).afirst()
        is_owner = membership is not None and membership.role == CalendarRole.OWNER
        return CalendarSchema(
            id=obj.id,
            name=obj.name,
            owner_name=EventManager.display_name(await obj.get_owner()),
            is_owner=is_owner,
            member_count=await obj.memberships.acount(),
            event_count=await EventManager.count_in_calendar(obj),
            max_event_count=MAX_EVENTS_PER_CALENDAR,
            hide_from_upcoming=membership.hide_from_upcoming if membership is not None else False,
            join_token=obj.join_token if is_owner else None,
        )
