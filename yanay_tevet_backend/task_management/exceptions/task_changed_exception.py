from datetime import datetime

from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException


class TaskChangedException(RestAPIException):
    """A save changes fields that were also changed since the caller read the task."""

    def __init__(self, newer_values: dict[str, object], updated_at: datetime) -> None:
        self.newer_values = newer_values
        self.updated_at = updated_at
        super().__init__(
            status_code=StatusCode.HTTP_409_CONFLICT,
            error_code='task_changed',
            message=f'The task changed since it was read: {", ".join(newer_values)}.',
        )
