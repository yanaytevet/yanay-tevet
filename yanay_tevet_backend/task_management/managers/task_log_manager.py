from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from task_management.enums.project_status import ProjectStatus
from task_management.enums.task_log_kind import TaskLogKind
from task_management.enums.task_status import TaskStatus
from task_management.models.task import Task
from task_management.models.task_log_entry import TaskLogEntry
from users.managers.websocket_events_manager.task_project_websocket_events_manager import (
    TaskProjectWebsocketEventManager)
from users.models import User


class TaskLogManager:
    def __init__(self, user: User) -> None:
        self.user = user

    async def list_entries(self, task: Task) -> list[TaskLogEntry]:
        """Newest first."""
        return [
            entry async for entry in
            TaskLogEntry.objects.filter(task_id=task.id).select_related('author').order_by('-id')
        ]

    async def add_note(self, task: Task, text: str, session_name: str = '') -> TaskLogEntry:
        entry = await TaskLogEntry.objects.acreate(
            task=task, author=self.user, session_name=session_name, kind=TaskLogKind.NOTE, text=text)
        await TaskProjectWebsocketEventManager(task.project_id).announce_change()
        return entry

    async def delete_entry(self, entry: TaskLogEntry) -> None:
        task = await entry.get_task()
        current = await self.current_questions([task.id]) if task.status == TaskStatus.WAITING else {}
        if task.id in current and current[task.id].id == entry.id:
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message='The task is waiting for an answer to this question, so it can\'t be deleted.',
                error_code='question_is_open',
            )
        await entry.adelete()
        await TaskProjectWebsocketEventManager(task.project_id).announce_change()

    @classmethod
    async def current_questions(cls, task_ids: list[int]) -> dict[int, TaskLogEntry]:
        """The newest question of each task, by task id."""
        return {
            entry.task_id: entry async for entry in
            TaskLogEntry.objects.filter(task_id__in=task_ids, kind=TaskLogKind.QUESTION)
            .select_related('author', 'task__project').order_by('task_id', '-id').distinct('task_id')
        }

    async def list_open_questions(self) -> list[TaskLogEntry]:
        """The question of every waiting task in the user's active projects, the longest waiting first."""
        task_ids = [
            task_id async for task_id in Task.objects.filter(
                status=TaskStatus.WAITING, project__status=ProjectStatus.ACTIVE,
                project__memberships__user_id=self.user.id,
            ).values_list('id', flat=True)
        ]
        return sorted((await self.current_questions(task_ids)).values(), key=lambda entry: entry.id)
