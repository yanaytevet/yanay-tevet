from datetime import datetime

from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException


class TaskClaimedException(RestAPIException):
    """A claim on a task that a Claude session already holds."""

    def __init__(self, claimed_by: str, claimed_at: datetime) -> None:
        super().__init__(
            status_code=StatusCode.HTTP_409_CONFLICT,
            error_code='task_claimed',
            message=f'"{claimed_by}" already claimed this task at {claimed_at.isoformat(timespec="minutes")}.',
        )
