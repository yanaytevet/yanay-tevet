from typing import Type

from ninja import Path, Schema

from common.simple_api.api_request import APIRequest
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.views.calendar_views.calendar_action_view import CalendarActionView


class CalendarPreferencesSchema(Schema):
    hide_from_upcoming: bool


class UpdateCalendarPreferencesView(CalendarActionView):
    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CalendarPreferencesSchema

    @classmethod
    async def run_action(cls, request: APIRequest, obj: Calendar, data: CalendarPreferencesSchema, path: Path) -> None:
        await CalendarManager(await request.future_user).set_hide_from_upcoming(obj, data.hide_from_upcoming)
        return None
