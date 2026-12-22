from datetime import date
from typing import Optional, Type

from django.db.models import Model
from ninja import Path, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from common.simple_api.schemas.schema_config import hidden_fields_config
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.create_views.create_item_api_view import CreateItemAPIView
from special_dates.enums.calendar_type import CalendarType
from special_dates.enums.event_category import EventCategory
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.managers.event_manager import EventManager
from special_dates.models.event import Event
from special_dates.serializers.event_serializers.event_serializer import EventSerializer


class CreateEventSchema(Schema):
    model_config = hidden_fields_config('created_by_id')
    created_by_id: Optional[int] = None
    calendar_id: int
    name: str = Field(min_length=1, max_length=255)
    category: EventCategory
    date: date
    after_sunset: bool = False
    input_calendar: CalendarType = CalendarType.GREGORIAN
    remind_hebrew: bool = True
    remind_gregorian: bool = True


class CreateEventView(CreateItemAPIView):
    @classmethod
    async def check_permitted_before_creation(cls, request: APIRequest, data: CreateEventSchema, path: Path) -> None:
        await CalendarManager(await request.future_user).get_member_calendar(data.calendar_id)

    @classmethod
    async def run_before_creation(cls, request: APIRequest, data: CreateEventSchema, path: Path) -> None:
        calendar = await CalendarManager(await request.future_user).get_member_calendar(data.calendar_id)
        await EventManager.raise_if_calendar_full(calendar)

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CreateEventSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return EventSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Event

    @classmethod
    async def modify_creation_data(cls, request: APIRequest, data: CreateEventSchema, path: Path) -> CreateEventSchema:
        data.created_by_id = (await request.future_user).id
        return data
