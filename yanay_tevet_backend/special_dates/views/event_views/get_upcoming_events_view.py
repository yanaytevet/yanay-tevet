from datetime import date
from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.managers.event_manager import UPCOMING_DAYS, EventManager
from special_dates.serializers.event_serializers.event_occurrence_serializer import (
    EventOccurrenceSchema,
    EventOccurrenceSerializer,
)


class UpcomingEventsSchema(Schema):
    today: date
    today_hebrew_date: str
    days: int
    occurrences: list[EventOccurrenceSchema]


class GetUpcomingEventsView(SimpleGetAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return UpcomingEventsSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> UpcomingEventsSchema:
        user = await api_request.future_user
        await CalendarManager(user).ensure_personal_calendar()
        manager = EventManager(user)
        today = manager.today()
        serializer = EventOccurrenceSerializer()
        occurrences = [await serializer.serialize(o) for o in await manager.upcoming(UPCOMING_DAYS)]
        return UpcomingEventsSchema(
            today=today,
            today_hebrew_date=manager.format_hebrew_date(today, False),
            days=UPCOMING_DAYS,
            occurrences=occurrences,
        )
