from typing import Type

from django.db.models import Model
from ninja import Path, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.delete_views.delete_item_by_id_api_view import DeleteItemByIdAPIView
from task_management.managers.task_log_manager import TaskLogManager
from task_management.models.task_log_entry import TaskLogEntry
from task_management.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from task_management.permissions_checkers.task_log_author_permission_checker import TaskLogAuthorPermissionChecker


class DeleteTaskLogEntryView(DeleteItemByIdAPIView):
    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return TaskLogEntry

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(
        cls, request: APIRequest, obj: TaskLogEntry, data: Schema, path: Path,
    ) -> None:
        user = await request.future_user
        task = await obj.get_task()
        await ProjectMemberPermissionChecker(await task.get_project()).async_raise_exception_if_not_valid(user)
        await TaskLogAuthorPermissionChecker(obj).async_raise_exception_if_not_valid(user)

    @classmethod
    async def delete_object(cls, request: APIRequest, obj: TaskLogEntry, data: Schema, path: Path) -> None:
        await TaskLogManager(await request.future_user).delete_entry(obj)
