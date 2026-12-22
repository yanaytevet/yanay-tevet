from datetime import date, datetime
from typing import Optional

from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from special_dates.enums.calendar_type import CalendarType
from special_dates.enums.event_category import EventCategory
from special_dates.managers.event_manager import EventManager
from special_dates.models.event import Event
from special_dates.utils.hebrew_calendar import HebrewCalendar


class EventSchema(Schema):
    id: int
    calendar_id: Optional[int]
    created_by_name: str
    name: str
    category: EventCategory
    date: date
    after_sunset: bool
    input_calendar: CalendarType
    hebrew_year: int
    hebrew_month: int
    hebrew_day: int
    hebrew_date: str
    remind_hebrew: bool
    remind_gregorian: bool
    next_gregorian_date: Optional[date]
    next_hebrew_date: Optional[date]
    created_at: datetime
    updated_at: datetime


class EventSerializer(Serializer[EventSchema]):
    async def inner_serialize(self, obj: Event) -> EventSchema:
        today = EventManager.today()
        hebrew = EventManager.hebrew_date_of(obj.date, obj.after_sunset)
        next_gregorian_date = None
        if obj.remind_gregorian:
            next_gregorian_date, _ = EventManager.next_gregorian_occurrence(obj, today)
        next_hebrew_date = None
        if obj.remind_hebrew:
            next_hebrew_date, _ = EventManager.next_hebrew_occurrence(obj, today)
        return EventSchema(
            id=obj.id,
            calendar_id=obj.calendar_id,
            created_by_name=EventManager.display_name(await obj.get_created_by()),
            name=obj.name,
            category=EventCategory(obj.category),
            date=obj.date,
            after_sunset=obj.after_sunset,
            input_calendar=CalendarType(obj.input_calendar),
            hebrew_year=hebrew.year,
            hebrew_month=hebrew.month,
            hebrew_day=hebrew.day,
            hebrew_date=HebrewCalendar.format(hebrew),
            remind_hebrew=obj.remind_hebrew,
            remind_gregorian=obj.remind_gregorian,
            next_gregorian_date=next_gregorian_date,
            next_hebrew_date=next_hebrew_date,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )
