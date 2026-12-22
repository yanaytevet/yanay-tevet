from common.base_enum import BaseEnum


class TaskStatus(BaseEnum):
    TODO = 'todo'
    IN_PROGRESS = 'in_progress'
    DONE = 'done'
    CANCELLED = 'cancelled'

    @classmethod
    def get_closed(cls) -> list['TaskStatus']:
        """The statuses of a task that needs no more work."""
        return [cls.DONE, cls.CANCELLED]
