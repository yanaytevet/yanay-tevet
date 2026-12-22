from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from task_management.managers.task_tag_manager import TaskTagManager


class TaskTagsSchema(Schema):
    # Most used first.
    tags: list[str]


class ListTaskTagsView(SimpleGetAPIView):
    """The tags on the user's tasks, in all their projects."""

    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return TaskTagsSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> TaskTagsSchema:
        counts = await TaskTagManager(await api_request.future_user).count_tags()
        return TaskTagsSchema(tags=[tag for tag, _ in counts])
