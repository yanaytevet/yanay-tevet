from typing import Type

from ninja import Path, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.schemas.empty_schema import EmptySchema
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.views.calendar_views.calendar_action_view import CalendarActionView


class ResetCalendarLinkView(CalendarActionView):
    requires_owner = True

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return EmptySchema

    @classmethod
    async def run_action(cls, request: APIRequest, obj: Calendar, data: Schema, path: Path) -> None:
        await CalendarManager(await request.future_user).reset_join_token(obj)
        return None
