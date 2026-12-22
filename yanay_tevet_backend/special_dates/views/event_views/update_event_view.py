import datetime
from typing import Optional, Type

from django.db.models import Model
from ninja import Path, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.update_views.update_item_by_id_api_view import UpdateItemByIdAPIView
from special_dates.enums.calendar_type import CalendarType
from special_dates.enums.event_category import EventCategory
from special_dates.models.event import Event
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.managers.event_manager import EventManager
from special_dates.permissions_checkers.event_member_permission_checker import EventMemberPermissionChecker
from special_dates.serializers.event_serializers.event_serializer import EventSerializer


class UpdateEventSchema(Schema):
    calendar_id: Optional[int] = None
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    category: Optional[EventCategory] = None
    date: Optional[datetime.date] = None
    after_sunset: Optional[bool] = None
    input_calendar: Optional[CalendarType] = None
    remind_hebrew: Optional[bool] = None
    remind_gregorian: Optional[bool] = None


class UpdateEventView(UpdateItemByIdAPIView):
    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return UpdateEventSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return EventSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Event

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(cls, request: APIRequest, obj: Event, data: UpdateEventSchema, path: Path) -> None:
        user = await request.future_user
        await EventMemberPermissionChecker(obj).async_raise_exception_if_not_valid(user)
        if data.calendar_id is not None and data.calendar_id != obj.calendar_id:
            await CalendarManager(user).get_member_calendar(data.calendar_id)

    @classmethod
    async def run_before_update(cls, request: APIRequest, obj: Event, data: UpdateEventSchema, path: Path) -> None:
        if data.calendar_id is not None and data.calendar_id != obj.calendar_id:
            target = await CalendarManager(await request.future_user).get_member_calendar(data.calendar_id)
            await EventManager.raise_if_calendar_full(target)
