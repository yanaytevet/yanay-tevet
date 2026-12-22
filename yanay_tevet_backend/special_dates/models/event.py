from typing import TYPE_CHECKING

from django.db import models

from special_dates.enums.calendar_type import CalendarType
from special_dates.enums.event_category import EventCategory
from special_dates.models.calendar import Calendar
from users.models import User


class Event(models.Model):
    if TYPE_CHECKING:
        id: int
        created_by_id: int | None
        calendar_id: int | None

    list_display = ['id', 'name', 'date', 'category', 'calendar', 'created_by']
    raw_id_fields = ['created_by', 'calendar']

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_events')
    # Nullable only so events from before calendars existed can be attached lazily (CalendarManager).
    calendar = models.ForeignKey(Calendar, on_delete=models.CASCADE, null=True, blank=True, related_name='events')
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=32, choices=EventCategory.choices(), default=EventCategory.BIRTHDAY)
    # Always stored as the Gregorian date; `after_sunset` means between sunset and midnight, so the Hebrew day is the next one.
    date = models.DateField()
    after_sunset = models.BooleanField(default=False)
    input_calendar = models.CharField(max_length=16, choices=CalendarType.choices(), default=CalendarType.GREGORIAN)
    remind_hebrew = models.BooleanField(default=True)
    remind_gregorian = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # The table keeps the model's first name.
        db_table = 'special_dates_specialdate'
        ordering = ['name', 'id']
        indexes = [models.Index(fields=['calendar', 'name'])]

    def __str__(self) -> str:
        return f'Event({self.id}) - {self.name} ({self.date})'

    async def get_created_by(self) -> User | None:
        if self.created_by_id is None:
            return None
        if Event.created_by.is_cached(self):
            return self.created_by
        return await User.objects.filter(id=self.created_by_id).afirst()
