from typing import Type

from ninja import Path, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_post_api_view import SimplePostAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.serializers.calendar_serializers.calendar_serializer import (
    CalendarSchema,
    CalendarSerializer,
)


class CreateCalendarSchema(Schema):
    name: str = Field(min_length=1, max_length=100)


class CreateCalendarView(SimplePostAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return CalendarSchema

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CreateCalendarSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, data: Schema = None, path: Path = None) -> None:
        pass

    @classmethod
    async def run_action(cls, api_request: APIRequest, data: CreateCalendarSchema, path: Path = None) -> CalendarSchema:
        user = await api_request.future_user
        calendar = await CalendarManager(user).create(data.name)
        return await CalendarSerializer(user).serialize(calendar)
