from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from asgiref.sync import async_to_sync, sync_to_async
from django.db import transaction
from django.db.models import F, Func, JSONField, Max, Value
from django.utils import timezone

from itinerary_lists.models.itinerary_list import ItineraryList
from itinerary_lists.models.itinerary_list_membership import ItineraryListMembership
from task_management.enums.task_status import TaskStatus
from task_management.exceptions.task_changed_exception import TaskChangedException
from task_management.managers.task_tag_manager import TaskTagManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.serializers.task_serializers.task_serializer import TaskLinkSchema, TaskWritableSchema
from common.django_utils.model_utils import ModelUtils
from common.simple_api.enums.status_code import StatusCode
from common.simple_api.exceptions.rest_api_exception import RestAPIException
from users.managers.websocket_events_manager.task_project_websocket_events_manager import (
    TaskProjectWebsocketEventManager)
from users.models import User


class TaskManager:
    DAILY_RESET_HOUR = 4

    def __init__(self, user: User) -> None:
        self.user = user

    def _tzinfo_from_name(self, timezone_name: str | None) -> ZoneInfo:
        if timezone_name:
            try:
                return ZoneInfo(timezone_name)
            except (ZoneInfoNotFoundError, ValueError):
                pass
        return ZoneInfo('UTC')

    def _last_reset_boundary(self, tzinfo: ZoneInfo, repeat_days: list[int]) -> datetime:
        now = timezone.now().astimezone(tzinfo)
        today_boundary = now.replace(hour=self.DAILY_RESET_HOUR, minute=0, second=0, microsecond=0)
        candidate = today_boundary if now >= today_boundary else today_boundary - timedelta(days=1)
        allowed = self._sanitized_repeat_days(repeat_days)
        if not allowed:
            return candidate
        # Walk back to the most recent 4 AM that falls on one of the task's weekdays.
        for _ in range(7):
            # isoweekday() is 1=Mon..7=Sun; %7 maps it to 0=Sun..6=Sat (JS Date.getDay()).
            if candidate.isoweekday() % 7 in allowed:
                return candidate
            candidate -= timedelta(days=1)
        return candidate

    def _sanitized_repeat_days(self, repeat_days: list[int] | None) -> list[int]:
        if not repeat_days:
            return []
        return sorted({day for day in repeat_days if isinstance(day, int) and 0 <= day <= 6})

    async def reset_due_repeating_tasks(self, project_id: int) -> None:
        project = await TaskProject.objects.select_related('owner').filter(id=project_id).afirst()
        if project is None:
            return
        await self._reset_for_projects([project])

    async def reset_all_due_repeating_tasks(self) -> None:
        projects = [
            project
            async for project in TaskProject.objects.select_related('owner').filter(
                memberships__user_id=self.user.id
            ).distinct()
        ]
        await self._reset_for_projects(projects)

    async def _reset_for_projects(self, projects: list[TaskProject]) -> None:
        now = timezone.now()
        for project in projects:
            tzinfo = self._tzinfo_from_name(project.owner.timezone)
            # Each task may reset on a different set of weekdays, so its due boundary is
            # computed individually rather than with a single project-wide query.
            due_ids = [
                task.id
                async for task in Task.objects.filter(project_id=project.id, is_repeating=True)
                .exclude(status=TaskStatus.CANCELLED)
                if task.last_reset_at is None
                or task.last_reset_at < self._last_reset_boundary(tzinfo, task.repeat_days)
            ]
            if not due_ids:
                continue
            due_tasks = Task.objects.filter(id__in=due_ids)
            # Reset tasks that were started/completed in a previous cycle back to TODO.
            reset_count = await due_tasks.exclude(status__in=[TaskStatus.TODO, TaskStatus.CANCELLED]).aupdate(
                status=TaskStatus.TODO,
                completed_at=None,
                last_reset_at=now,
                updated_at=now,
                # Merged in the database (||), so it can't drop what a save at the same moment records.
                field_changed_at=Func(
                    F('field_changed_at'), Value({'status': now.isoformat()}, output_field=JSONField()),
                    template='%(expressions)s', arg_joiner=' || ', output_field=JSONField(),
                ),
            )
            # Advance the boundary for tasks already in TODO too. Otherwise their
            # last_reset_at stays stale, and they would be wrongly reset the moment
            # they leave TODO later in the same day.
            await due_tasks.filter(status=TaskStatus.TODO).aupdate(last_reset_at=now)
            if reset_count:
                await TaskProjectWebsocketEventManager(project.id).announce_change()

    async def create_task(self, project_id: int, writable: TaskWritableSchema) -> Task:
        await self._validate_parent(project_id, writable.parent_id)
        await self._validate_itinerary_link(writable.itinerary_list_id)
        writable = await self._with_clean_lists(writable, project_id)
        next_order = await self._next_order(project_id, writable.parent_id)
        task = Task(
            project_id=project_id,
            created_by_id=self.user.id,
            order=next_order,
        )
        await ModelUtils.update_from_schema(task, writable)
        self._sync_completed_at(task)
        self._sync_repeating(task)
        await task.asave()
        await TaskProjectWebsocketEventManager(project_id).announce_change()
        return task

    async def update_task(
        self, task: Task, writable: TaskWritableSchema, seen_updated_at: datetime | None = None,
    ) -> None:
        """Change the fields set on writable. Given seen_updated_at, the updated_at of the task as the caller
        read it, raises TaskChangedException if one of those fields was also changed since."""
        fields = writable.model_dump(exclude_unset=True)
        if 'parent_id' in fields:
            await self._validate_parent(task.project_id, fields['parent_id'], task_id=task.id)
        if 'itinerary_list_id' in fields:
            await self._validate_itinerary_link(fields['itinerary_list_id'])
        writable = await self._with_clean_lists(writable, task.project_id, task_id=task.id)
        if task.is_repeating:
            # A page left open overnight can update a task before anything has read it today. Without
            # the reset first, the next read would undo this update as if it were yesterday's.
            await self.reset_due_repeating_tasks(task.project_id)
        await sync_to_async(self._save_changes)(task.id, writable, seen_updated_at)
        await task.arefresh_from_db()
        await TaskProjectWebsocketEventManager(task.project_id).announce_change()

    async def _with_clean_lists(
        self, writable: TaskWritableSchema, project_id: int, task_id: int | None = None,
    ) -> TaskWritableSchema:
        changes: dict[str, object] = {}
        if 'links' in writable.model_fields_set:
            # Rebuilt with both fields set, as a label left out would not be saved.
            changes['links'] = [TaskLinkSchema(label=link.label, target=link.target) for link in writable.links or []]
        if 'tags' in writable.model_fields_set:
            changes['tags'] = await TaskTagManager(self.user).unify(writable.tags or [], project_id, task_id)
        return writable.model_copy(update=changes)

    async def delete_task(self, task: Task) -> None:
        """Deletes its subtasks too."""
        await task.adelete()
        await TaskProjectWebsocketEventManager(task.project_id).announce_change()

    def _save_changes(self, task_id: int, writable: TaskWritableSchema, seen_updated_at: datetime | None) -> None:
        # Two saves of one task take turns, so each checks and changes what the other left.
        with transaction.atomic():
            task = Task.objects.select_for_update().get(id=task_id)
            before = self._tracked_values(task)
            changed_at = dict(task.field_changed_at)
            async_to_sync(ModelUtils.update_from_schema)(task, writable)
            if seen_updated_at is not None:
                self._raise_if_changed_since(seen_updated_at, task, before)
            self._sync_completed_at(task)
            self._sync_repeating(task)
            now = timezone.now().isoformat()
            after = self._tracked_values(task)
            task.field_changed_at = {
                **changed_at, **{field: now for field, value in after.items() if value != before[field]},
            }
            task.save()

    def _tracked_values(self, task: Task) -> dict[str, object]:
        return {
            'name': task.name,
            'description': task.description,
            'status': task.status,
            'priority': task.priority,
            'due_at': task.due_at,
            'is_repeating': task.is_repeating,
            'repeat_days': task.repeat_days,
            'parent_id': task.parent_id,
            'itinerary_list_id': task.itinerary_list_id,
            'links': task.links,
            'tags': task.tags,
        }

    def _raise_if_changed_since(
        self, seen_updated_at: datetime, task: Task, current: dict[str, object],
    ) -> None:
        """The task already carries the wanted changes, and current holds the values saved now."""
        changed_at = task.field_changed_at
        wanted = self._tracked_values(task)
        seen = self._to_milliseconds(seen_updated_at)
        newer = {
            field: value for field, value in current.items()
            if wanted[field] != value and field in changed_at
            and self._to_milliseconds(datetime.fromisoformat(changed_at[field])) > seen
        }
        if newer:
            raise TaskChangedException(newer, task.updated_at)

    def _to_milliseconds(self, moment: datetime) -> datetime:
        # The web API sends times with milliseconds only, so a finer comparison would refuse a caller's own save.
        return moment.replace(microsecond=moment.microsecond // 1000 * 1000)

    def _sync_repeating(self, task: Task) -> None:
        if task.is_repeating:
            task.repeat_days = self._sanitized_repeat_days(task.repeat_days)
            # Any due reset has been applied by now, so the task is current as of this save. Advancing
            # on every save also keeps a changed set of weekdays from making a past 4 AM due.
            task.last_reset_at = timezone.now()
        else:
            task.repeat_days = []
            task.last_reset_at = None

    def _sync_completed_at(self, task: Task) -> None:
        if task.status == TaskStatus.DONE:
            if task.completed_at is None:
                task.completed_at = timezone.now()
        else:
            task.completed_at = None

    async def _validate_parent(self, project_id: int, parent_id: int | None, task_id: int | None = None) -> None:
        if parent_id is None:
            return
        if parent_id == task_id:
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message='A task cannot be its own parent.',
                error_code='invalid_parent',
            )
        parent = await Task.objects.filter(id=parent_id, project_id=project_id).afirst()
        if parent is None:
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message='The parent task must belong to the same project.',
                error_code='invalid_parent',
            )
        if parent.parent_id is not None:
            raise RestAPIException(
                status_code=StatusCode.HTTP_400_BAD_REQUEST,
                message='Subtasks can only be nested one level deep.',
                error_code='invalid_parent',
            )

    async def _validate_itinerary_link(self, itinerary_list_id: int | None) -> None:
        if itinerary_list_id is None:
            return
        itinerary_list = await ItineraryList.objects.filter(id=itinerary_list_id).afirst()
        if itinerary_list is None:
            raise RestAPIException(
                status_code=StatusCode.HTTP_404_NOT_FOUND,
                message='The itinerary list to link was not found.',
                error_code='itinerary_list_not_found',
            )
        is_member = await ItineraryListMembership.objects.filter(
            itinerary_list_id=itinerary_list_id, user_id=self.user.id
        ).aexists()
        if not is_member:
            raise RestAPIException(
                status_code=StatusCode.HTTP_403_FORBIDDEN,
                message='You can only link itinerary lists you are a member of.',
                error_code='itinerary_list_not_accessible',
            )

    async def reorder_tasks(self, project_id: int, parent_id: int | None, ordered_ids: list[int]) -> None:
        siblings = [
            task
            async for task in Task.objects.filter(project_id=project_id, parent_id=parent_id)
        ]
        by_id = {task.id: task for task in siblings}
        for task_id in ordered_ids:
            if task_id not in by_id:
                raise RestAPIException(
                    status_code=StatusCode.HTTP_400_BAD_REQUEST,
                    message='All tasks must belong to the same project and group.',
                    error_code='invalid_task_group',
                )
        ordered_id_set = set(ordered_ids)
        remaining = sorted(
            (task for task in siblings if task.id not in ordered_id_set),
            key=lambda task: (task.order, task.id),
        )
        full_order = [by_id[task_id] for task_id in ordered_ids] + remaining
        for index, task in enumerate(full_order):
            task.order = index
        if full_order:
            await Task.objects.abulk_update(full_order, ['order'])
            await TaskProjectWebsocketEventManager(project_id).announce_change()

    async def _next_order(self, project_id: int, parent_id: int | None) -> int:
        aggregate = await Task.objects.filter(
            project_id=project_id, parent_id=parent_id
        ).aaggregate(max_order=Max('order'))
        current_max = aggregate['max_order']
        return 0 if current_max is None else current_max + 1
