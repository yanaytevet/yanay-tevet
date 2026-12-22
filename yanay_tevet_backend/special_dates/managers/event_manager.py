from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from special_dates.enums.calendar_type import CalendarType
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.event import Event
from special_dates.models.calendar import Calendar
from special_dates.utils.hebrew_calendar import HebrewCalendar, HebrewDate
from users.models import User

MAX_EVENTS_PER_CALENDAR = 500
UPCOMING_DAYS = 14
LOCAL_TIMEZONE = ZoneInfo('Asia/Jerusalem')
FIRST_SELECTABLE_HEBREW_YEAR = 5600
SELECTABLE_HEBREW_YEARS_AHEAD = 10


@dataclass
class EventOccurrence:
    event: Event
    date: date
    calendars: list[CalendarType]
    years: int
    days_until: int


@dataclass
class ConvertedDate:
    date: date
    after_sunset: bool
    hebrew: HebrewDate


class EventManager:
    def __init__(self, user: User | None = None) -> None:
        self.user = user

    @staticmethod
    def display_name(user: User | None) -> str:
        if user is None:
            return ''
        return user.get_full_name() or user.username

    @staticmethod
    def today() -> date:
        return datetime.now(LOCAL_TIMEZONE).date()

    @staticmethod
    def hebrew_date_of(gregorian: date, after_sunset: bool) -> HebrewDate:
        """The Hebrew day starts at sunset, so an event after sunset belongs to the next Hebrew day."""
        ordinal = gregorian.toordinal() + (1 if after_sunset else 0)
        return HebrewCalendar.from_ordinal(ordinal)

    @staticmethod
    def format_hebrew_date(gregorian: date, after_sunset: bool) -> str:
        return HebrewCalendar.format(EventManager.hebrew_date_of(gregorian, after_sunset))

    @staticmethod
    def from_gregorian(gregorian: date, after_sunset: bool) -> ConvertedDate:
        return ConvertedDate(gregorian, after_sunset, EventManager.hebrew_date_of(gregorian, after_sunset))

    @staticmethod
    def from_hebrew(hebrew: HebrewDate, after_sunset: bool) -> ConvertedDate:
        """`after_sunset` here means between sunset and midnight, i.e. still the previous Gregorian day."""
        if not HebrewCalendar.is_valid(hebrew):
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message='התאריך הזה לא קיים בשנה שנבחרה.',
                error_code='invalid_hebrew_date',
            )
        ordinal = HebrewCalendar.to_ordinal(hebrew) - (1 if after_sunset else 0)
        return ConvertedDate(date.fromordinal(ordinal), after_sunset, hebrew)

    @staticmethod
    def selectable_hebrew_years() -> list[int]:
        current = HebrewCalendar.from_gregorian(EventManager.today()).year
        return list(range(current + SELECTABLE_HEBREW_YEARS_AHEAD, FIRST_SELECTABLE_HEBREW_YEAR - 1, -1))

    @staticmethod
    def _gregorian_in_year(original: date, year: int) -> date:
        if original.month == 2 and original.day == 29:
            try:
                return date(year, 2, 29)
            except ValueError:
                return date(year, 2, 28)
        return original.replace(year=year)

    @staticmethod
    def next_gregorian_occurrence(event: Event, from_date: date) -> tuple[date, int]:
        year = max(from_date.year, event.date.year)
        occurrence = EventManager._gregorian_in_year(event.date, year)
        if occurrence < from_date:
            year += 1
            occurrence = EventManager._gregorian_in_year(event.date, year)
        return occurrence, year - event.date.year

    @staticmethod
    def next_hebrew_occurrence(event: Event, from_date: date) -> tuple[date, int]:
        original = EventManager.hebrew_date_of(event.date, event.after_sunset)
        year = max(HebrewCalendar.from_gregorian(from_date).year, original.year)
        occurrence = HebrewCalendar.to_gregorian(HebrewCalendar.anniversary_in_year(original, year))
        if occurrence < from_date:
            year += 1
            occurrence = HebrewCalendar.to_gregorian(HebrewCalendar.anniversary_in_year(original, year))
        return occurrence, year - original.year

    def occurrences_between(self, event: Event, from_date: date, to_date: date) -> list[EventOccurrence]:
        candidates: list[tuple[date, int, CalendarType]] = []
        if event.remind_hebrew:
            occurrence, years = self.next_hebrew_occurrence(event, from_date)
            candidates.append((occurrence, years, CalendarType.HEBREW))
        if event.remind_gregorian:
            occurrence, years = self.next_gregorian_occurrence(event, from_date)
            candidates.append((occurrence, years, CalendarType.GREGORIAN))

        by_date: dict[date, EventOccurrence] = {}
        for occurrence, years, calendar in candidates:
            if occurrence > to_date:
                continue
            existing = by_date.get(occurrence)
            if existing is not None:
                existing.calendars.append(calendar)
                continue
            by_date[occurrence] = EventOccurrence(
                event=event,
                date=occurrence,
                calendars=[calendar],
                years=years,
                days_until=(occurrence - from_date).days,
            )
        return list(by_date.values())

    async def upcoming(self, days: int = UPCOMING_DAYS) -> list[EventOccurrence]:
        from_date = self.today()
        to_date = from_date + timedelta(days=days)
        calendar_ids = await CalendarManager(self.user).calendar_ids(include_hidden=False)
        occurrences: list[EventOccurrence] = []
        async for event in Event.objects.filter(calendar_id__in=calendar_ids).select_related('created_by'):
            occurrences.extend(self.occurrences_between(event, from_date, to_date))
        occurrences.sort(key=lambda o: (o.date, o.event.name))
        return occurrences

    @staticmethod
    async def count_in_calendar(calendar: Calendar) -> int:
        return await Event.objects.filter(calendar_id=calendar.id).acount()

    @staticmethod
    async def raise_if_calendar_full(calendar: Calendar, adding: int = 1) -> None:
        if await EventManager.count_in_calendar(calendar) + adding > MAX_EVENTS_PER_CALENDAR:
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message=f'בלוח "{calendar.name}" יש כבר {MAX_EVENTS_PER_CALENDAR} אירועים — זו המגבלה.',
                error_code='special_dates_limit_reached',
            )

    async def move(self, events: list[Event], target: Calendar) -> None:
        """Callers must have checked access to every event and to the target calendar."""
        moving = [d for d in events if d.calendar_id != target.id]
        await self.raise_if_calendar_full(target, adding=len(moving))
        await Event.objects.filter(id__in=[d.id for d in moving]).aupdate(calendar=target)
