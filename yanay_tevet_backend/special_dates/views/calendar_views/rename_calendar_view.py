from typing import Type

from ninja import Path, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.views.calendar_views.calendar_action_view import CalendarActionView


class RenameCalendarSchema(Schema):
    name: str = Field(min_length=1, max_length=100)


class RenameCalendarView(CalendarActionView):
    requires_owner = True

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return RenameCalendarSchema

    @classmethod
    async def run_action(cls, request: APIRequest, obj: Calendar, data: RenameCalendarSchema, path: Path) -> None:
        await CalendarManager(await request.future_user).rename(obj, data.name)
        return None
