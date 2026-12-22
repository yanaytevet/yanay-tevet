import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from django.test import TestCase

from task_management.enums.task_status import TaskStatus
from task_management.managers.task_manager import TaskManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.serializers.task_serializers.task_serializer import TaskWritableSchema
from users.models import User

OWNER_TIMEZONE = 'Asia/Jerusalem'
CLOCK = 'task_management.managers.task_manager.timezone.now'
MONDAY, WEDNESDAY = 1, 3


def local(day: int, hour: int, minute: int = 0) -> datetime.datetime:
    """A moment in December 2026 on the owner's clock. The 21st is a Monday."""
    return datetime.datetime(2026, 12, day, hour, minute, tzinfo=ZoneInfo(OWNER_TIMEZONE))


class RepeatingTasksTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(username='owner@example.com', email='owner@example.com',
                                       timezone=OWNER_TIMEZONE)
        cls.project = TaskProject.objects.create(name='Daily', owner=cls.user)

    async def create(self, at: datetime.datetime, repeat_days: list[int] | None = None) -> Task:
        with patch(CLOCK, return_value=at):
            return await TaskManager(self.user).create_task(self.project.id, TaskWritableSchema(
                name='Stretch', is_repeating=True, repeat_days=repeat_days or []))

    async def update(self, task: Task, at: datetime.datetime, changes: TaskWritableSchema) -> Task:
        """Update a freshly loaded task, as the API does, with nothing having read the project first."""
        loaded = await Task.objects.aget(id=task.id)
        with patch(CLOCK, return_value=at):
            await TaskManager(self.user).update_task(loaded, changes)
        return loaded

    async def tick(self, task: Task, at: datetime.datetime) -> Task:
        return await self.update(task, at, TaskWritableSchema(status=TaskStatus.DONE))

    async def assert_status(self, task: Task, at: datetime.datetime, status: TaskStatus) -> None:
        """The status a read at that moment gives."""
        with patch(CLOCK, return_value=at):
            await TaskManager(self.user).reset_due_repeating_tasks(self.project.id)
        self.assertEqual((await Task.objects.aget(id=task.id)).status, status)

    async def test_a_tick_from_a_page_left_open_overnight_stays(self) -> None:
        task = await self.create(local(21, 10))
        await self.tick(task, local(22, 9))
        await self.assert_status(task, local(22, 9, 5), TaskStatus.DONE)
        await self.assert_status(task, local(23, 3, 59), TaskStatus.DONE)
        await self.assert_status(task, local(23, 4), TaskStatus.TODO)

    async def test_a_tick_just_before_4_am_belongs_to_the_day_before(self) -> None:
        task = await self.create(local(21, 10))
        await self.tick(task, local(22, 3, 59))
        await self.assert_status(task, local(22, 4), TaskStatus.TODO)

    async def test_a_tick_at_4_am_belongs_to_the_new_day(self) -> None:
        task = await self.create(local(21, 10))
        await self.tick(task, local(22, 4))
        await self.assert_status(task, local(22, 23), TaskStatus.DONE)

    async def test_chosen_weekdays_reset_only_on_those_days(self) -> None:
        task = await self.create(local(20, 10), [MONDAY, WEDNESDAY])
        await self.tick(task, local(21, 9))
        await self.assert_status(task, local(22, 12), TaskStatus.DONE)
        await self.assert_status(task, local(23, 3, 59), TaskStatus.DONE)
        await self.assert_status(task, local(23, 4), TaskStatus.TODO)

    async def test_an_unrelated_edit_applies_the_reset_that_was_due(self) -> None:
        task = await self.create(local(21, 10))
        await self.tick(task, local(21, 11))
        edited = await self.update(task, local(22, 9), TaskWritableSchema(name='Stretch more'))
        self.assertEqual((edited.name, edited.status, edited.completed_at), ('Stretch more', TaskStatus.TODO, None))

    async def test_changing_the_weekdays_keeps_todays_tick(self) -> None:
        task = await self.create(local(21, 10), [MONDAY])
        await self.tick(task, local(23, 9))
        await self.update(task, local(23, 10), TaskWritableSchema(repeat_days=[]))
        await self.assert_status(task, local(23, 11), TaskStatus.DONE)
        await self.assert_status(task, local(24, 4), TaskStatus.TODO)

    async def test_a_task_that_does_not_repeat_never_resets(self) -> None:
        task = await self.create(local(21, 10))
        await self.update(task, local(21, 11), TaskWritableSchema(is_repeating=False, status=TaskStatus.DONE))
        await self.assert_status(task, local(23, 12), TaskStatus.DONE)
