import asyncio
from typing import Self

from common.type_hints import JSONType
from task_management.models.task_project import TaskProject
from task_management.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from task_management.permissions_checkers.task_management_permission_checker import TaskManagementPermissionChecker
from users.managers.websocket_events_manager.base_websocket_events_manager import BaseWebsocketEventsManager
from users.models import User
from yanay_tevet_backend.logger import app_logger


class TaskProjectWebsocketEventManager(BaseWebsocketEventsManager):
    """Tells open pages that a project or its tasks changed. The event carries no data: a page loads the change
    through the API, which checks that its user is still a member."""

    ANNOUNCE_TIMEOUT_SECONDS = 2

    def __init__(self, project_id: int):
        self.project_id = project_id

    def get_group_name(self) -> str:
        return f'task_project_{self.project_id}'

    @classmethod
    def get_event_type(cls) -> str:
        return 'task_project'

    @classmethod
    def generate_from_additional_info(cls, additional_info: JSONType) -> Self:
        project_id = additional_info['project_id']
        if not isinstance(project_id, int):
            raise ValueError('project_id must be a number.')
        return cls(project_id)

    async def check_permitted(self, user: User) -> None:
        await TaskManagementPermissionChecker().async_raise_exception_if_not_valid(user)
        # A project that doesn't exist has no members, so it is refused too.
        await ProjectMemberPermissionChecker(TaskProject(id=self.project_id)).async_raise_exception_if_not_valid(user)

    async def announce_change(self) -> None:
        # The change is already saved: a page that misses this only shows it later, so a failure here must not
        # turn a save that worked into an error.
        try:
            await asyncio.wait_for(self.async_send_event_to_group({}), self.ANNOUNCE_TIMEOUT_SECONDS)
        except Exception:
            app_logger.logger.warning('Could not announce a change in task project %s.', self.project_id, exc_info=True)
