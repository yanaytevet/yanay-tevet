from ninja import Schema

from common.simple_api.serializers.serializer import Serializer
from task_management.enums.task_priority import TaskPriority
from task_management.models.task_log_entry import TaskLogEntry
from task_management.serializers.task_log_serializers.task_log_entry_serializer import (
    TaskLogEntrySchema,
    TaskLogEntrySerializer,
)


class WaitingTaskSchema(Schema):
    id: int
    name: str
    priority: TaskPriority
    project_id: int
    project_name: str
    claimed_by: str
    question: TaskLogEntrySchema


class WaitingTaskSerializer(Serializer[WaitingTaskSchema]):
    """Built from the task's current question, loaded with its author and the task's project."""

    async def inner_serialize(self, obj: TaskLogEntry) -> WaitingTaskSchema:
        return WaitingTaskSchema(
            id=obj.task.id,
            name=obj.task.name,
            priority=TaskPriority(obj.task.priority),
            project_id=obj.task.project_id,
            project_name=obj.task.project.name,
            claimed_by=obj.task.claimed_by,
            question=TaskLogEntrySerializer.build(obj),
        )
