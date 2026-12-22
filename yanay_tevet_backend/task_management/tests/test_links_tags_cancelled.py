import datetime

from django.test import TestCase
from django.utils import timezone
from pydantic import ValidationError

from task_management.enums.project_role import ProjectRole
from task_management.enums.task_status import TaskStatus
from task_management.exceptions.task_changed_exception import TaskChangedException
from task_management.managers.task_manager import TaskManager
from task_management.managers.task_tag_manager import TaskTagManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from task_management.serializers.task_project_serializers.task_project_serializer import TaskProjectSerializer
from task_management.serializers.task_serializers.task_serializer import TaskSerializer, TaskWritableSchema
from users.models import User


class LinksTagsCancelledTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(username='owner@example.com', email='owner@example.com')
        cls.project = cls.add_project('Backlog', cls.user)
        cls.other_project = cls.add_project('Money', cls.user)

    @classmethod
    def add_project(cls, name: str, owner: User) -> TaskProject:
        project = TaskProject.objects.create(name=name, owner=owner)
        TaskProjectMembership.objects.create(project=project, user=owner, role=ProjectRole.OWNER)
        return project

    async def create(self, project: TaskProject | None = None, **fields) -> Task:
        return await TaskManager(self.user).create_task(
            (project or self.project).id, TaskWritableSchema(**{'name': 'Task', **fields}))

    async def update(self, task: Task, seen: datetime.datetime | None = None, **fields) -> Task:
        await TaskManager(self.user).update_task(task, TaskWritableSchema(**fields), seen_updated_at=seen)
        return task

    async def test_links_and_tags_are_saved_kept_and_emptied(self) -> None:
        links = [{'label': ' Doc ', 'target': ' https://example.com '}, {'target': 'trig_1'}]
        task = await self.create(links=links, tags=[' tax  return ', 'Tax Return', 'bank'])
        saved = await Task.objects.aget(id=task.id)
        self.assertEqual(saved.links, [
            {'label': 'Doc', 'target': 'https://example.com'}, {'label': '', 'target': 'trig_1'}])
        self.assertEqual(saved.tags, ['tax return', 'bank'])
        self.assertEqual(len((await self.update(saved, name='Renamed')).links), 2)
        await self.update(saved, links=None, tags=None)
        self.assertEqual((saved.links, saved.tags), ([], []))

    async def test_a_link_needs_a_target_and_a_tag_needs_text(self) -> None:
        for fields in ({'links': [{'label': 'Doc', 'target': ' '}]}, {'tags': [' ']}):
            with self.subTest(fields=fields), self.assertRaises(ValidationError):
                TaskWritableSchema(**fields)

    async def test_a_known_tag_keeps_its_spelling_this_project_first(self) -> None:
        for _ in range(2):
            await self.create(self.other_project, tags=['BUG', 'Bank'])
        task = await self.create(tags=['Bug'])
        # Only other projects know it, so their spelling is used, and this project then follows its own.
        self.assertEqual(task.tags, ['BUG'])
        await Task.objects.filter(id=task.id).aupdate(tags=['Bug'])
        self.assertEqual((await self.create(tags=['bug', 'bank'])).tags, ['Bug', 'Bank'])
        # Bug and BUG are now on two tasks each, and counted as one tag.
        self.assertEqual(await TaskTagManager(self.user).count_tags(), [('BUG', 4), ('Bank', 3)])

    async def test_a_tag_only_this_task_has_can_be_respelled(self) -> None:
        task = await self.create(tags=['bug'])
        self.assertEqual((await self.update(task, tags=['Bug'])).tags, ['Bug'])

    async def test_another_users_tags_stay_private(self) -> None:
        stranger = await User.objects.acreate(username='x@example.com', email='x@example.com')
        await self.create(tags=['secret'])
        self.assertEqual(await TaskTagManager(stranger).count_tags(), [])
        self.assertEqual(await TaskTagManager(self.user).count_tags(), [('secret', 1)])

    async def test_a_stale_save_of_tags_is_refused(self) -> None:
        task = await self.create(tags=['one'])
        seen = timezone.now() - datetime.timedelta(minutes=1)
        await self.update(task, tags=['two'])
        with self.assertRaises(TaskChangedException) as raised:
            await self.update(task, seen, tags=['three'])
        self.assertEqual(raised.exception.newer_values, {'tags': ['two']})

    async def test_cancelled_is_neither_open_nor_done(self) -> None:
        parent = await self.create()
        for status in (TaskStatus.TODO, TaskStatus.DONE, TaskStatus.CANCELLED):
            await self.create(parent_id=parent.id, status=status)
        schema = await TaskSerializer().serialize(parent)
        self.assertEqual(
            (schema.subtask_count, schema.done_subtask_count, schema.cancelled_subtask_count), (3, 1, 1))
        self.assertEqual((await TaskProjectSerializer().serialize(self.project)).open_task_count, 2)
        done = await Task.objects.aget(status=TaskStatus.DONE)
        self.assertIsNone((await self.update(done, status=TaskStatus.CANCELLED)).completed_at)

    async def test_a_cancelled_daily_task_does_not_come_back(self) -> None:
        cancelled = await self.create(is_repeating=True, status=TaskStatus.CANCELLED)
        done = await self.create(is_repeating=True, status=TaskStatus.DONE)
        await Task.objects.aupdate(last_reset_at=timezone.now() - datetime.timedelta(days=3))
        await TaskManager(self.user).reset_due_repeating_tasks(self.project.id)
        await cancelled.arefresh_from_db()
        await done.arefresh_from_db()
        self.assertEqual((cancelled.status, done.status), (TaskStatus.CANCELLED, TaskStatus.TODO))
        # Reopened days later, it isn't reset again the same day.
        await self.update(cancelled, status=TaskStatus.IN_PROGRESS)
        await TaskManager(self.user).reset_due_repeating_tasks(self.project.id)
        await cancelled.arefresh_from_db()
        self.assertEqual(cancelled.status, TaskStatus.IN_PROGRESS)
