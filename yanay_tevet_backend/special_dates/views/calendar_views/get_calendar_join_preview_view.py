from typing import Type

from ninja import Path, Query, Schema
from pydantic import Field

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.serializers.calendar_serializers.join_preview_serializer import (
    CalendarJoinPreviewSchema,
    CalendarJoinPreviewSerializer,
)


class JoinPreviewQuerySchema(Schema):
    token: str = Field(min_length=1, max_length=64)


class GetCalendarJoinPreviewView(SimpleGetAPIView):
    """Public: lets a logged-out visitor see which calendar a join link is for before signing in."""

    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return CalendarJoinPreviewSchema

    @classmethod
    def get_query_params_schema(cls) -> Type[Schema]:
        return JoinPreviewQuerySchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: JoinPreviewQuerySchema = None, path: Path = None) -> CalendarJoinPreviewSchema:
        calendar = await CalendarManager.get_by_join_token(query.token)
        return await CalendarJoinPreviewSerializer().serialize(calendar)
