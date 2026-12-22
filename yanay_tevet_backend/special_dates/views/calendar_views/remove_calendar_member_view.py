from typing import Type

from ninja import Path, Schema

from common.simple_api.api_request import APIRequest
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.views.calendar_views.calendar_action_view import CalendarActionView


class RemoveCalendarMemberSchema(Schema):
    user_id: int


class RemoveCalendarMemberView(CalendarActionView):
    requires_owner = True

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return RemoveCalendarMemberSchema

    @classmethod
    async def run_action(cls, request: APIRequest, obj: Calendar, data: RemoveCalendarMemberSchema, path: Path) -> None:
        await CalendarManager(await request.future_user).remove_member(obj, data.user_id)
        return None
