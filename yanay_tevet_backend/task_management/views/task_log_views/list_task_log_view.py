from typing import Type

from ninja import Path, Query, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.exceptions.object_doesnt_exist_api_exception import ObjectDoesntExistAPIException
from common.simple_api.views.item_by_id_api_mixin import ItemByIdPath
from common.simple_api.views.simple_views.simple_get_api_view import SimpleGetAPIView
from task_management.managers.task_log_manager import TaskLogManager
from task_management.models.task import Task
from task_management.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from task_management.serializers.task_log_serializers.task_log_entry_serializer import (
    TaskLogEntrySchema,
    TaskLogEntrySerializer,
)


class TaskLogSchema(Schema):
    # Newest first.
    entries: list[TaskLogEntrySchema]


class ListTaskLogView(SimpleGetAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return TaskLogSchema

    @classmethod
    def get_path_args_schema(cls) -> Type[Schema]:
        return ItemByIdPath

    @classmethod
    async def check_permitted(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> None:
        pass

    @classmethod
    async def get_data(cls, api_request: APIRequest, query: Query = None, path: Path = None) -> TaskLogSchema:
        task = await Task.objects.filter(id=path.object_id).afirst()
        if task is None:
            raise ObjectDoesntExistAPIException(Task, path.object_id)
        user = await api_request.future_user
        await ProjectMemberPermissionChecker(await task.get_project()).async_raise_exception_if_not_valid(user)
        entries = await TaskLogManager(user).list_entries(task)
        return TaskLogSchema(entries=[await TaskLogEntrySerializer().serialize(entry) for entry in entries])
