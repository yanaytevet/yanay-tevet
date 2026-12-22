from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from common.simple_api.permissions_checkers.permissions_checker import PermissionsChecker
from task_management.models.task_log_entry import TaskLogEntry
from users.models import User


class TaskLogAuthorPermissionChecker(PermissionsChecker):
    def __init__(self, entry: TaskLogEntry) -> None:
        self.entry = entry

    async def async_raise_exception_if_not_valid(self, user: User | None) -> None:
        if user is None or self.entry.author_id != user.id:
            raise RestAPIException(
                status_code=StatusCode.HTTP_403_FORBIDDEN,
                message='Only the person who wrote an entry can delete it.',
                error_code='not_log_entry_author',
            )
