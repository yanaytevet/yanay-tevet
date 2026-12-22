from typing import TYPE_CHECKING

from django.db import models

from task_management.enums.task_log_kind import TaskLogKind
from task_management.models.task import Task
from users.models import User


class TaskLogEntry(models.Model):
    """One entry in a task's work log. Entries are never edited, so people and Claude sessions can write at
    the same time without replacing each other's text."""

    if TYPE_CHECKING:
        id: int
        task_id: int
        author_id: int | None

    list_display = ['id', 'task', 'kind', 'author', 'session_name', 'created_at']
    list_filter = ['kind']
    raw_id_fields = ['task', 'author']

    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='log_entries')
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='task_log_entries')
    # The Claude session that wrote it on the author's behalf. Empty when they wrote it in the app.
    session_name = models.CharField(max_length=120, blank=True, default='')
    kind: TaskLogKind = models.CharField(max_length=16, choices=TaskLogKind.choices(), default=TaskLogKind.NOTE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self) -> str:
        return f'TaskLogEntry({self.id}) - task={self.task_id} ({self.kind})'

    async def get_task(self) -> Task | None:
        return await Task.objects.filter(id=self.task_id).afirst()
