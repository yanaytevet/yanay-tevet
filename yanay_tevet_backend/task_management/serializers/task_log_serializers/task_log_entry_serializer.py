from datetime import datetime
from typing import Annotated, Optional

from ninja import Schema
from pydantic import StringConstraints

from common.simple_api.serializers.serializer import Serializer
from task_management.enums.task_log_kind import TaskLogKind
from task_management.models.task_log_entry import TaskLogEntry

TaskLogText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10000)]


class TaskLogEntrySchema(Schema):
    id: int
    task_id: int
    kind: TaskLogKind
    text: str
    author_id: Optional[int]
    author_name: str
    # The Claude session that wrote it for the author; empty when they wrote it in the app.
    session_name: str
    created_at: datetime


class TaskLogEntrySerializer(Serializer[TaskLogEntrySchema]):
    """Load the entries with select_related('author')."""

    async def inner_serialize(self, obj: TaskLogEntry) -> TaskLogEntrySchema:
        return self.build(obj)

    @classmethod
    def build(cls, obj: TaskLogEntry) -> TaskLogEntrySchema:
        return TaskLogEntrySchema(
            id=obj.id,
            task_id=obj.task_id,
            kind=TaskLogKind(obj.kind),
            text=obj.text,
            author_id=obj.author_id,
            author_name=(obj.author.get_full_name() or obj.author.username) if obj.author else '',
            session_name=obj.session_name,
            created_at=obj.created_at,
        )
