from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from task_management.managers.task_log_manager import TaskLogManager
from task_management.serializers.task_serializers.waiting_task_serializer import (
    WaitingTaskSchema,
    WaitingTaskSerializer,
)


class WaitingTasksSchema(Schema):
    # The longest waiting first.
    tasks: list[WaitingTaskSchema]


class ListWaitingTasksView(SimpleGetAPIView):
    """The waiting tasks in all the user's active projects, each with its question."""

    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return WaitingTasksSchema

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> WaitingTasksSchema:
        questions = await TaskLogManager(await api_request.future_user).list_open_questions()
        return WaitingTasksSchema(tasks=[await WaitingTaskSerializer().serialize(entry) for entry in questions])
