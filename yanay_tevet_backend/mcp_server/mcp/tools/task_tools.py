from typing import Annotated

from django.db.models import QuerySet
from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations
from pydantic import AwareDatetime, Field

from common.simple_api.exceptions.object_doesnt_exist_api_exception import ObjectDoesntExistAPIException
from mcp_server.mcp.context import get_current_user
from mcp_server.mcp.schemas.task_schemas import (
    INCLUDE_DESCRIPTION_DESCRIPTION,
    QUESTION_DESCRIPTION,
    SEEN_UPDATED_AT_DESCRIPTION,
    DeletedTaskResult,
    NewTask,
    ReorderedTasksResult,
    SessionName,
    TaskChanges,
    TaskProjectDetails,
    TaskSummary,
    TaskTagCount,
)
from mcp_server.mcp.tool_errors import handle_tool_errors
from task_management.enums.project_status import ProjectStatus
from task_management.enums.task_priority import TaskPriority
from task_management.enums.task_status import TaskStatus
from task_management.exceptions.task_changed_exception import TaskChangedException
from task_management.managers.task_log_manager import TaskLogManager
from task_management.managers.task_manager import TaskManager
from task_management.managers.task_project_manager import TaskProjectManager
from task_management.managers.task_tag_manager import TaskTagManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from task_management.permissions_checkers.task_management_permission_checker import TaskManagementPermissionChecker
from task_management.serializers.task_log_serializers.task_log_entry_serializer import (
    TaskLogEntrySchema,
    TaskLogEntrySerializer,
    TaskLogText,
)
from task_management.serializers.task_project_serializers.task_project_serializer import (
    TaskProjectSchema,
    TaskProjectSerializer,
)
from task_management.serializers.task_serializers.task_serializer import (
    TaskSchema,
    TaskSerializer,
    TaskWritableSchema,
)
from task_management.serializers.task_serializers.waiting_task_serializer import (
    WaitingTaskSchema,
    WaitingTaskSerializer,
)
from users.models import User

READ_ONLY = ToolAnnotations(readOnlyHint=True)
WRITE = ToolAnnotations(readOnlyHint=False, destructiveHint=False)
DESTRUCTIVE = ToolAnnotations(readOnlyHint=False, destructiveHint=True)

MAX_DESCRIPTION_LINE_LENGTH = 200


async def _get_user() -> User:
    """The connected user, provided they have the Task Management app (the web API applies the same
    check at router level)."""
    user = await get_current_user()
    await TaskManagementPermissionChecker().async_raise_exception_if_not_valid(user)
    return user


async def _load_project(user: User, project_id: int) -> TaskProject:
    project = await TaskProject.objects.filter(id=project_id).afirst()
    if project is None:
        raise ObjectDoesntExistAPIException(TaskProject, project_id)
    await ProjectMemberPermissionChecker(project).async_raise_exception_if_not_valid(user)
    return project


async def _load_task(user: User, task_id: int) -> Task:
    task = await Task.objects.filter(id=task_id).afirst()
    if task is None:
        raise ObjectDoesntExistAPIException(Task, task_id)
    await _load_project(user, task.project_id)
    return task


def _project_tasks(project_id: int, include_done: bool, include_cancelled: bool, include_waiting: bool) -> QuerySet[Task]:
    tasks = Task.objects.filter(project_id=project_id).order_by('order', 'id')
    if not include_done:
        tasks = tasks.exclude(status=TaskStatus.DONE)
    if not include_cancelled:
        tasks = tasks.exclude(status=TaskStatus.CANCELLED)
    if not include_waiting:
        tasks = tasks.exclude(status=TaskStatus.WAITING)
    return tasks


def _labelled_lines(description: str, labels: list[str]) -> list[str]:
    """The description's lines that start with one of the labels and a colon, cut to a readable length."""
    prefixes = tuple(f'{label.strip().rstrip(":").lower()}:' for label in labels if label.strip(' :'))
    lines = [line.strip() for line in description.splitlines()]
    return [line[:MAX_DESCRIPTION_LINE_LENGTH] for line in lines if line.lower().startswith(prefixes)]


def _without_description(task: TaskSchema) -> TaskSchema:
    return task.model_copy(update={'description': ''})


def _describe_newer_values(exc: TaskChangedException) -> str:
    values = '\n'.join(f'{field}: {value}' for field, value in exc.newer_values.items())
    return (
        f'Nothing was saved: {", ".join(exc.newer_values)} changed since you read this task. Work your change into '
        f'the newer value below, then update again with seen_updated_at={exc.updated_at.isoformat()}\n\n{values}'
    )


def register(mcp: FastMCP) -> None:
    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def list_task_projects(include_archived: bool = False) -> list[TaskProjectSchema]:
        """List the task projects you're a member of (owned or shared with you), most recently
        updated first, with task counts. Open tasks include the waiting ones."""
        user = await _get_user()
        await TaskManager(user).reset_all_due_repeating_tasks()
        projects = TaskProject.objects.filter(memberships__user_id=user.id).distinct().order_by('-updated_at')
        if not include_archived:
            projects = projects.filter(status=ProjectStatus.ACTIVE)
        return await TaskProjectSerializer().serialize_query(projects)

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def get_task_project(
        project_id: int, include_done: bool = False, include_cancelled: bool = False,
        include_waiting: bool = False,
    ) -> TaskProjectDetails:
        """Get a project and its tasks (flat, in display order; subtasks carry parent_id). Done tasks
        are left out unless include_done is true, and cancelled ones unless include_cancelled is.
        Tasks waiting for somebody's answer are left out too unless include_waiting is true. Descriptions come
        in full, which is long for a big project: list_tasks gives a short list, and get_task one task in full."""
        user = await _get_user()
        project = await _load_project(user, project_id)
        await TaskManager(user).reset_due_repeating_tasks(project.id)
        tasks = _project_tasks(project.id, include_done, include_cancelled, include_waiting)
        return TaskProjectDetails(
            project=await TaskProjectSerializer().serialize(project),
            tasks=await TaskSerializer().serialize_query(tasks),
        )

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def list_tasks(
        project_id: int,
        include_done: bool = False,
        include_cancelled: bool = False,
        include_waiting: bool = False,
        description_labels: Annotated[list[str], Field(
            description='Also return the description lines that start with these labels, e.g. ["Size"] for '
                        'a line "Size: quick". Long lines are cut.',
        )] = [],
    ) -> list[TaskSummary]:
        """List a project's tasks without their descriptions (flat, in display order; subtasks carry
        parent_id). Done tasks are left out unless include_done is true, and cancelled ones unless
        include_cancelled is. Tasks waiting for somebody's answer are left out too unless include_waiting is
        true, so pass it to see every open task. Read one in full with get_task."""
        user = await _get_user()
        project = await _load_project(user, project_id)
        await TaskManager(user).reset_due_repeating_tasks(project.id)
        tasks = _project_tasks(project.id, include_done, include_cancelled, include_waiting)
        return [
            TaskSummary(
                id=task.id,
                parent_id=task.parent_id,
                name=task.name,
                status=TaskStatus(task.status),
                priority=TaskPriority(task.priority),
                due_at=task.due_at,
                tags=task.tags,
                claimed_by=task.claimed_by,
                claimed_at=task.claimed_at,
                description_lines=_labelled_lines(task.description, description_labels),
            )
            async for task in tasks
        ]

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def get_task(task_id: int) -> TaskSchema:
        """Get one task in full, with its description and subtask counts."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        await TaskManager(user).reset_due_repeating_tasks(task.project_id)
        await task.arefresh_from_db()
        return await TaskSerializer().serialize(task)

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def list_task_tags() -> list[TaskTagCount]:
        """List the tags on your tasks, in all your projects, with how many tasks carry each, most used
        first. Look here before tagging a task, and reuse a tag that fits."""
        user = await _get_user()
        return [TaskTagCount(tag=tag, task_count=count) for tag, count in await TaskTagManager(user).count_tags()]

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def create_task_project(name: str, description: str = '') -> TaskProjectSchema:
        """Create a new task project owned by you."""
        user = await _get_user()
        project = await TaskProjectManager(user).create_project(name, description)
        return await TaskProjectSerializer().serialize(project)

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def update_task_project(
        project_id: int,
        name: str | None = None,
        description: str | None = None,
        status: ProjectStatus | None = None,
    ) -> TaskProjectSchema:
        """Rename a project, change its description, or archive/unarchive it (status 'archived' or
        'active'). Omitted fields are left unchanged."""
        user = await _get_user()
        project = await _load_project(user, project_id)
        manager = TaskProjectManager(user)
        await manager.update_project(project, name=name, description=description)
        if status is not None:
            await manager.set_status(project, status)
        return await TaskProjectSerializer().serialize(project)

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def create_tasks(
        project_id: int,
        tasks: list[NewTask],
        include_description: Annotated[bool, Field(description=INCLUDE_DESCRIPTION_DESCRIPTION)] = True,
    ) -> list[TaskSchema]:
        """Create one or more tasks in a project, each optionally with subtasks. New tasks are added at
        the end of their group. Tasks are created in order; if one fails, the ones before it remain."""
        user = await _get_user()
        project = await _load_project(user, project_id)
        for new_task in tasks:
            if new_task.parent_id is not None and new_task.subtasks:
                raise ValueError(f'"{new_task.name}" has a parent_id, so it cannot have subtasks of its own '
                                 '(subtasks nest one level only).')
        manager = TaskManager(user)
        created: list[Task] = []
        for new_task in tasks:
            task = await manager.create_task(
                project.id, TaskWritableSchema(**new_task.model_dump(exclude={'subtasks'})),
            )
            created.append(task)
            for new_subtask in new_task.subtasks:
                subtask = await manager.create_task(
                    project.id, TaskWritableSchema(**new_subtask.model_dump(), parent_id=task.id),
                )
                created.append(subtask)
        serializer = TaskSerializer()
        results = [await serializer.serialize(task) for task in created]
        return results if include_description else [_without_description(result) for result in results]

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def update_task(
        task_id: int,
        changes: TaskChanges,
        seen_updated_at: Annotated[AwareDatetime | None, Field(description=SEEN_UPDATED_AT_DESCRIPTION)] = None,
        include_description: Annotated[bool, Field(description=INCLUDE_DESCRIPTION_DESCRIPTION)] = True,
        question: Annotated[TaskLogText | None, Field(description=QUESTION_DESCRIPTION)] = None,
        session_name: SessionName | None = None,
    ) -> TaskSchema:
        """Update a task — e.g. mark it done (status 'done') or dropped (status 'cancelled'), rename
        it, reprioritize, reschedule, link or tag it, or move it under another task. Only the fields included in
        `changes` are modified. To start a task use claim_task instead of status 'in_progress'. Status 'waiting'
        stops the task until somebody answers `question`. Status 'done', 'cancelled' or 'todo' ends its claim."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        writable = TaskWritableSchema(**changes.model_dump(exclude_unset=True))
        try:
            await TaskManager(user).update_task(
                task, writable, seen_updated_at=seen_updated_at, question=question, session_name=session_name or '')
        except TaskChangedException as exc:
            raise ValueError(_describe_newer_values(exc)) from exc
        result = await TaskSerializer().serialize(task)
        return result if include_description else _without_description(result)

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def claim_task(
        task_id: int,
        session_name: SessionName,
        take_over: Annotated[bool, Field(
            description='Take the task from the session that holds it. Only when the user asks for that.',
        )] = False,
    ) -> TaskSchema:
        """Start working on a task: puts your session's name on it and moves it from todo to in progress. Refused
        when a session already holds it, with its name and since when. If it is held, leave the task alone, unless
        this session is the one that claimed it. A waiting task can be claimed, and keeps waiting."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        await TaskManager(user).claim_task(task, session_name, take_over=take_over)
        return await TaskSerializer().serialize(task)

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def list_waiting_tasks() -> list[WaitingTaskSchema]:
        """List the tasks waiting for somebody's answer, in all your active projects, each with its question. The
        longest waiting come first."""
        user = await _get_user()
        questions = await TaskLogManager(user).list_open_questions()
        return [await WaitingTaskSerializer().serialize(entry) for entry in questions]

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def answer_task(task_id: int, question_id: int, answer: TaskLogText, session_name: SessionName) -> TaskSchema:
        """Record the user's answer to a waiting task's question and end the wait. question_id is the id of the
        task's `question`. Only for an answer the user gave you, never one you made up. The task goes back to in
        progress if it is claimed, otherwise to todo."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        await TaskManager(user).answer_question(task, question_id, answer, session_name)
        return await TaskSerializer().serialize(task)

    @mcp.tool(annotations=READ_ONLY)
    @handle_tool_errors
    async def list_task_log(task_id: int) -> list[TaskLogEntrySchema]:
        """Read a task's work log, newest first: progress notes, and the questions asked with their answers. Read it
        before picking up a task somebody already worked on."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        entries = await TaskLogManager(user).list_entries(task)
        return [await TaskLogEntrySerializer().serialize(entry) for entry in entries]

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def add_task_log_entry(task_id: int, text: TaskLogText, session_name: SessionName) -> TaskLogEntrySchema:
        """Add a note to a task's work log: what was done, what was found, or where the work stopped. A few plain
        sentences that let another session carry on. Entries can't be edited. The brief stays in the description."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        entry = await TaskLogManager(user).add_note(task, text, session_name)
        return await TaskLogEntrySerializer().serialize(entry)

    @mcp.tool(annotations=DESTRUCTIVE)
    @handle_tool_errors
    async def delete_task(task_id: int) -> DeletedTaskResult:
        """Permanently delete a task. Deleting a task also deletes all of its subtasks. Prefer status
        'cancelled' for work that was dropped, unless the user asked for it to be removed."""
        user = await _get_user()
        task = await _load_task(user, task_id)
        subtask_count = await task.subtasks.acount()
        await TaskManager(user).delete_task(task)
        return DeletedTaskResult(deleted_task_id=task_id, deleted_subtask_count=subtask_count)

    @mcp.tool(annotations=WRITE)
    @handle_tool_errors
    async def reorder_tasks(project_id: int, ordered_task_ids: list[int], parent_id: int | None = None) -> ReorderedTasksResult:
        """Reorder sibling tasks: the top-level tasks of a project (parent_id null) or the subtasks of
        one task (parent_id set). Listed ids go first in the given order; unlisted siblings keep their
        relative order after them."""
        user = await _get_user()
        project = await _load_project(user, project_id)
        await TaskManager(user).reorder_tasks(project.id, parent_id, ordered_task_ids)
        return ReorderedTasksResult(project_id=project.id, parent_id=parent_id, ordered_task_ids=ordered_task_ids)
