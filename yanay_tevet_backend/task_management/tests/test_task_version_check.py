import datetime

from django.db import connection
from django.test import TestCase
from django.utils import timezone

from task_management.enums.task_priority import TaskPriority
from task_management.enums.task_status import TaskStatus
from task_management.exceptions.task_changed_exception import TaskChangedException
from task_management.managers.task_manager import TaskManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.serializers.task_serializers.task_serializer import TaskWritableSchema
from users.models import User


class TaskVersionCheckTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(username='owner@example.com', email='owner@example.com')
        cls.project = TaskProject.objects.create(name='Backlog', owner=cls.user)
        cls.task = Task.objects.create(project=cls.project, name='Task', description='Old')
        # Read a while ago, so what the tests save next is clearly later.
        cls.seen = timezone.now() - datetime.timedelta(minutes=1)

    async def save(self, seen: datetime.datetime | None = None, **changes) -> Task:
        task = await Task.objects.aget(id=self.task.id)
        await TaskManager(self.user).update_task(task, TaskWritableSchema(**changes), seen_updated_at=seen)
        return task

    async def test_the_same_field_changed_since_is_refused_and_nothing_is_saved(self) -> None:
        newer = await self.save(description='Newer')
        with self.assertRaises(TaskChangedException) as raised:
            await self.save(self.seen, description='Mine', priority=TaskPriority.HIGH)
        self.assertEqual(raised.exception.newer_values, {'description': 'Newer'})
        self.assertEqual(raised.exception.updated_at, newer.updated_at)
        task = await Task.objects.aget(id=self.task.id)
        self.assertEqual((task.description, task.priority), ('Newer', TaskPriority.NONE))

    async def test_different_fields_both_go_through(self) -> None:
        await self.save(description='Newer')
        task = await self.save(self.seen, priority=TaskPriority.HIGH)
        self.assertEqual((task.description, task.priority), ('Newer', TaskPriority.HIGH))

    async def test_the_version_a_save_returns_is_good_for_the_next_one(self) -> None:
        first = await self.save(description='One')
        # The web API cuts times to milliseconds.
        seen = first.updated_at.replace(microsecond=first.updated_at.microsecond // 1000 * 1000)
        self.assertEqual((await self.save(seen, description='Two')).description, 'Two')

    async def test_without_a_version_the_save_goes_through(self) -> None:
        await self.save(description='Newer')
        self.assertEqual((await self.save(description='Mine')).description, 'Mine')

    async def test_saving_the_value_that_is_already_there_is_not_a_clash(self) -> None:
        await self.save(description='Same')
        self.assertEqual((await self.save(self.seen, description='Same')).description, 'Same')

    async def test_saving_an_unchanged_value_does_not_count_as_a_change(self) -> None:
        await self.save(description='Old', priority=TaskPriority.HIGH)
        self.assertEqual((await self.save(self.seen, description='Mine')).description, 'Mine')

    def test_a_task_can_be_added_by_code_that_does_not_know_the_column(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "select column_default, is_nullable from information_schema.columns "
                "where table_name = %s and column_name = 'field_changed_at'", [Task._meta.db_table])
            default, _ = cursor.fetchone()
        self.assertIsNotNone(default)

    async def test_the_daily_reset_counts_as_a_change_of_status_only(self) -> None:
        await self.save(is_repeating=True, description='Before the reset')
        two_days_ago = timezone.now() - datetime.timedelta(days=2)
        await Task.objects.filter(id=self.task.id).aupdate(
            status=TaskStatus.DONE, last_reset_at=two_days_ago, updated_at=two_days_ago)
        await TaskManager(self.user).reset_due_repeating_tasks(self.project.id)
        task = await Task.objects.aget(id=self.task.id)
        self.assertEqual(task.status, TaskStatus.TODO)
        self.assertEqual(set(task.field_changed_at), {'is_repeating', 'description', 'status'})
        # Someone who read it after the reset can change the status.
        self.assertEqual((await self.save(task.updated_at, status=TaskStatus.DONE)).status, TaskStatus.DONE)
        with self.assertRaises(TaskChangedException):
            await self.save(self.seen, status=TaskStatus.IN_PROGRESS)
