from datetime import datetime
from typing import Annotated, Optional

from ninja import Schema
from pydantic import Field, StringConstraints

from task_management.enums.task_priority import TaskPriority
from task_management.enums.task_status import TaskStatus
from task_management.serializers.task_project_serializers.task_project_serializer import TaskProjectSchema
from task_management.serializers.task_serializers.task_serializer import (
    TaskLinks,
    TaskSchema,
    TaskTags,
)

REPEAT_DAYS_DESCRIPTION = (
    'Weekdays a repeating task resets to todo on (at 4 AM in the project owner\'s timezone), '
    'as ints 0=Sunday .. 6=Saturday. Empty means every day. Ignored unless is_repeating.'
)

LINKS_DESCRIPTION = (
    'What the task points to. target is a web address (a doc, a calendar event, a pull request) or an id with no '
    'address (a ticket number, a scheduled reminder); label says what it is.'
)

TAGS_DESCRIPTION = (
    'Plain words. Look at list_task_tags first and reuse a tag that fits before making a new one. Upper and lower '
    'case are the same tag.'
)

INCLUDE_DESCRIPTION_DESCRIPTION = (
    'False returns the description empty, to keep the reply short. It is saved in full either way.'
)

SEEN_UPDATED_AT_DESCRIPTION = (
    'The updated_at, with its timezone, from the reply in which you read the value you are now changing. Pass it '
    'whenever a change is based on what you read, above all a rewritten description: the update is refused if that '
    'field was changed since, and the error gives the newer value. Do not take it from a reply that left the '
    'description out, or you may overwrite a description you never saw. Without it, the update always goes through.'
)


SESSION_NAME_DESCRIPTION = (
    'What this Claude session is called, so people and other sessions can tell who wrote it: the session title, or a '
    'few words on what it is doing. Use the same name throughout the session.'
)

QUESTION_DESCRIPTION = (
    'Required when changing the status to waiting: what somebody has to answer or decide before the work can go on. '
    'Write it so it makes sense on its own, with the options and your recommendation.'
)

SessionName = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120), Field(description=SESSION_NAME_DESCRIPTION)]


class NewSubtask(Schema):
    name: str
    description: str = ''
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.NONE
    due_at: Optional[datetime] = Field(default=None, description='ISO 8601 datetime, with timezone.')
    is_repeating: bool = False
    repeat_days: list[int] = Field(default_factory=list, description=REPEAT_DAYS_DESCRIPTION)
    links: TaskLinks = Field(default_factory=list, description=LINKS_DESCRIPTION)
    tags: TaskTags = Field(default_factory=list, description=TAGS_DESCRIPTION)


class NewTask(NewSubtask):
    parent_id: Optional[int] = Field(
        default=None,
        description='Make this a subtask of an existing top-level task in the same project.',
    )
    subtasks: list[NewSubtask] = Field(
        default_factory=list,
        description='Subtasks to create under this task. Subtasks nest one level only, so this must be '
                    'empty when parent_id is set.',
    )


class TaskChanges(Schema):
    """Only the fields you include are changed."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_at: Optional[datetime] = Field(default=None, description='ISO 8601 datetime; pass null to clear.')
    is_repeating: Optional[bool] = None
    repeat_days: Optional[list[int]] = Field(default=None, description=REPEAT_DAYS_DESCRIPTION)
    parent_id: Optional[int] = Field(
        default=None,
        description='Move under another top-level task in the same project; pass null to make it top-level.',
    )
    links: Optional[TaskLinks] = Field(
        default=None, description=f'{LINKS_DESCRIPTION} Replaces the whole list, so include the ones to keep.')
    tags: Optional[TaskTags] = Field(
        default=None, description=f'{TAGS_DESCRIPTION} Replaces the whole list, so include the ones to keep.')


class TaskProjectDetails(Schema):
    project: TaskProjectSchema
    # Flat, in display order; subtasks carry their parent's id in parent_id.
    tasks: list[TaskSchema]


class TaskSummary(Schema):
    id: int
    parent_id: Optional[int]
    name: str
    status: TaskStatus
    priority: TaskPriority
    due_at: Optional[datetime]
    tags: list[str]
    # The Claude session working on it, and since when; empty when nobody claimed it.
    claimed_by: str
    claimed_at: Optional[datetime]
    # The description lines asked for with description_labels; get_task has the whole description.
    description_lines: list[str]


class TaskTagCount(Schema):
    tag: str
    task_count: int


class DeletedTaskResult(Schema):
    deleted_task_id: int
    deleted_subtask_count: int


class ReorderedTasksResult(Schema):
    project_id: int
    parent_id: Optional[int]
    ordered_task_ids: list[int]
