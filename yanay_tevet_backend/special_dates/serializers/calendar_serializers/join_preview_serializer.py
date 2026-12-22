from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from special_dates.managers.event_manager import EventManager
from special_dates.models.calendar import Calendar


class CalendarJoinPreviewSchema(Schema):
    calendar_name: str
    owner_name: str
    member_count: int
    event_count: int


class CalendarJoinPreviewSerializer(Serializer[CalendarJoinPreviewSchema]):
    """What a (possibly logged-out) visitor sees before joining — no event contents, no member names."""

    async def inner_serialize(self, obj: Calendar) -> CalendarJoinPreviewSchema:
        return CalendarJoinPreviewSchema(
            calendar_name=obj.name,
            owner_name=EventManager.display_name(await obj.get_owner()),
            member_count=await obj.memberships.acount(),
            event_count=await EventManager.count_in_calendar(obj),
        )
