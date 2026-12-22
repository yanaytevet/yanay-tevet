from datetime import datetime
from typing import Annotated, Optional

from django.db.models import Count, Q, QuerySet
from ninja import Schema
from pydantic import AwareDatetime, Field, StringConstraints

from task_management.enums.task_priority import TaskPriority
from task_management.enums.task_status import TaskStatus
from task_management.models.task import Task
from common.simple_api.serializers.serializer import Serializer
from task_management.managers.task_log_manager import TaskLogManager
from task_management.models.task_log_entry import TaskLogEntry
from task_management.serializers.task_log_serializers.task_log_entry_serializer import (
    TaskLogEntrySchema,
    TaskLogEntrySerializer,
    TaskLogText,
)


class TaskLinkSchema(Schema):
    label: Annotated[str, StringConstraints(strip_whitespace=True, max_length=200)] = ''
    # A web address, or an id from another system, such as a ticket number.
    target: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]


TaskLinks = Annotated[list[TaskLinkSchema], Field(max_length=50)]
TaskTags = Annotated[
    list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]], Field(max_length=20)]


class TaskSchema(Schema):
    id: int
    project_id: int
    parent_id: Optional[int]
    name: str
    description: str
    status: TaskStatus
    priority: TaskPriority
    due_at: Optional[datetime]
    completed_at: Optional[datetime]
    order: int
    is_repeating: bool
    repeat_days: list[int]
    subtask_count: int
    done_subtask_count: int
    cancelled_subtask_count: int
    links: list[TaskLinkSchema]
    tags: list[str]
    # The Claude session working on it, and since when; empty when nobody claimed it.
    claimed_by: str
    claimed_at: Optional[datetime]
    # What a waiting task needs answered. Null unless its status is waiting.
    question: Optional[TaskLogEntrySchema]
    created_at: datetime
    updated_at: datetime


class TaskWritableSchema(Schema):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_at: Optional[datetime] = None
    order: Optional[int] = None
    is_repeating: Optional[bool] = None
    repeat_days: Optional[list[int]] = None
    parent_id: Optional[int] = None
    # Each replaces the whole list; null empties it.
    links: Optional[TaskLinks] = None
    tags: Optional[TaskTags] = None


class TaskUpdateSchema(TaskWritableSchema):
    # The updated_at of the task as the caller read it. With it, the save is refused (409, task_changed) when a
    # field it changes was also changed since. Without it, the save always goes through.
    seen_updated_at: Optional[AwareDatetime] = None
    # Needed to change the status to waiting.
    question: Optional[TaskLogText] = None


class TaskSerializer(Serializer[TaskSchema]):
    async def inner_serialize(self, obj: Task) -> TaskSchema:
        return (await self._serialize_all([obj]))[0]

    async def serialize_query(self, cursor: QuerySet) -> list[TaskSchema]:
        return await self._serialize_all([task async for task in cursor])

    async def _serialize_all(self, tasks: list[Task]) -> list[TaskSchema]:
        """One query for the subtask counts, and one for the questions if any task is waiting."""
        # order_by() drops the model's default ordering, which would otherwise join the GROUP BY.
        counts = {
            row['parent_id']: row
            async for row in Task.objects.filter(parent_id__in=[task.id for task in tasks]).order_by()
            .values('parent_id')
            .annotate(
                total=Count('id'),
                done=Count('id', filter=Q(status=TaskStatus.DONE)),
                cancelled=Count('id', filter=Q(status=TaskStatus.CANCELLED)),
            )
        }
        waiting_ids = [task.id for task in tasks if task.status == TaskStatus.WAITING]
        questions = await TaskLogManager.current_questions(waiting_ids) if waiting_ids else {}
        no_subtasks = {'total': 0, 'done': 0, 'cancelled': 0}
        return [
            self._build(task, counts.get(task.id, no_subtasks), questions.get(task.id)) for task in tasks
        ]

    @classmethod
    def _build(cls, obj: Task, subtask_counts: dict[str, int], question: TaskLogEntry | None) -> TaskSchema:
        return TaskSchema(
            id=obj.id,
            project_id=obj.project_id,
            parent_id=obj.parent_id,
            name=obj.name,
            description=obj.description,
            status=TaskStatus(obj.status),
            priority=TaskPriority(obj.priority),
            due_at=obj.due_at,
            completed_at=obj.completed_at,
            order=obj.order,
            is_repeating=obj.is_repeating,
            repeat_days=obj.repeat_days,
            subtask_count=subtask_counts['total'],
            done_subtask_count=subtask_counts['done'],
            cancelled_subtask_count=subtask_counts['cancelled'],
            links=obj.links,
            tags=obj.tags,
            claimed_by=obj.claimed_by,
            claimed_at=obj.claimed_at,
            question=TaskLogEntrySerializer.build(question) if question else None,
            created_at=obj.created_at,
            updated_at=obj.updated_at,
        )
