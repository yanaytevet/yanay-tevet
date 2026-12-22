from datetime import date

from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from special_dates.enums.calendar_type import CalendarType
from special_dates.managers.event_manager import EventManager, EventOccurrence
from special_dates.serializers.event_serializers.event_serializer import (
    EventSchema,
    EventSerializer,
)


class EventOccurrenceSchema(Schema):
    # Sent under its first name: open pages read it.
    special_date: EventSchema
    date: date
    hebrew_date: str
    calendars: list[CalendarType]
    years: int
    days_until: int


class EventOccurrenceSerializer(Serializer[EventOccurrenceSchema]):
    async def inner_serialize(self, obj: EventOccurrence) -> EventOccurrenceSchema:
        return EventOccurrenceSchema(
            special_date=await EventSerializer().serialize(obj.event),
            date=obj.date,
            hebrew_date=EventManager.format_hebrew_date(obj.date, False),
            calendars=obj.calendars,
            years=obj.years,
            days_until=obj.days_until,
        )
