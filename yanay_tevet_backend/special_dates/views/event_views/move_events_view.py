from typing import Type

from ninja import Path, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from common.simple_api.schemas.empty_schema import EmptySchema
from common.simple_api.views.simple_views.simple_post_api_view import SimplePostAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.managers.event_manager import MAX_EVENTS_PER_CALENDAR, EventManager
from special_dates.models.event import Event
from special_dates.permissions_checkers.event_member_permission_checker import EventMemberPermissionChecker


class MoveEventsSchema(Schema):
    special_date_ids: list[int] = Field(min_length=1, max_length=MAX_EVENTS_PER_CALENDAR)
    calendar_id: int


class MoveEventsView(SimplePostAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return EmptySchema

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return MoveEventsSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, data: Schema = None, path: Path = None) -> None:
        pass

    @classmethod
    async def run_action(cls, api_request: APIRequest, data: MoveEventsSchema, path: Path = None) -> EmptySchema:
        user = await api_request.future_user
        target = await CalendarManager(user).get_member_calendar(data.calendar_id)
        events = [d async for d in Event.objects.filter(id__in=data.special_date_ids)]
        for event in events:
            await EventMemberPermissionChecker(event).async_raise_exception_if_not_valid(user)
        await EventManager(user).move(events, target)
        return EmptySchema()
