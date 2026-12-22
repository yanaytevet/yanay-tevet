from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.serializers.calendar_serializers.calendar_serializer import (
    CalendarSchema,
    CalendarSerializer,
)


class CalendarsSchema(Schema):
    calendars: list[CalendarSchema]


class ListCalendarsView(SimpleGetAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return CalendarsSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> CalendarsSchema:
        user = await api_request.future_user
        manager = CalendarManager(user)
        await manager.ensure_personal_calendar()
        serializer = CalendarSerializer(user)
        return CalendarsSchema(
            calendars=[await serializer.serialize(c.calendar) for c in await manager.list_for_user()],
        )
