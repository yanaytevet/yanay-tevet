import asyncio
import datetime

from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from common.simple_api.exceptions.rest_api_exception import RestAPIException
from common.testing.authenticated_client import AuthenticatedClient
from task_management.enums.project_role import ProjectRole
from task_management.enums.project_status import ProjectStatus
from task_management.enums.task_log_kind import TaskLogKind
from task_management.enums.task_status import TaskStatus
from task_management.exceptions.task_claimed_exception import TaskClaimedException
from task_management.managers.task_log_manager import TaskLogManager
from task_management.managers.task_manager import TaskManager
from task_management.models.task import Task
from task_management.models.task_log_entry import TaskLogEntry
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from task_management.serializers.task_serializers.task_serializer import TaskSerializer, TaskWritableSchema
from users.enums.permissions import Permissions
from users.models import User

API = '/api/task-management'


def add_user(name: str) -> User:
    return User.objects.create(username=name, email=f'{name}@example.com', permissions=[Permissions.TASK_MANAGEMENT])


def add_project(owner: User) -> TaskProject:
    project = TaskProject.objects.create(name='Backlog', owner=owner)
    TaskProjectMembership.objects.create(project=project, user=owner, role=ProjectRole.OWNER)
    return project


class ClaimsWaitingLogTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user, cls.other, cls.stranger = add_user('owner'), add_user('member'), add_user('stranger')
        cls.project = add_project(cls.user)
        TaskProjectMembership.objects.create(project=cls.project, user=cls.other, role=ProjectRole.COLLABORATOR)
        cls.task = Task.objects.create(project=cls.project, name='Task')

    def setUp(self) -> None:
        self.manager = TaskManager(self.user)

    async def set_status(self, status: TaskStatus, question: str | None = None) -> None:
        await self.manager.update_task(self.task, TaskWritableSchema(status=status), question=question)

    async def ask(self, question: str = 'Which one?') -> int:
        await self.set_status(TaskStatus.WAITING, question)
        return (await TaskSerializer().serialize(self.task)).question.id

    def state(self) -> tuple[str, str]:
        return self.task.status, self.task.claimed_by

    async def test_a_second_claim_is_refused_unless_it_takes_over(self) -> None:
        await self.manager.claim_task(self.task, 'One')
        self.assertEqual(self.state(), (TaskStatus.IN_PROGRESS, 'One'))
        for name in ('Two', 'One'):
            with self.subTest(name=name), self.assertRaisesRegex(TaskClaimedException, 'One'):
                await self.manager.claim_task(self.task, name)
        await self.manager.claim_task(self.task, 'Two', take_over=True)
        self.assertEqual(self.state(), (TaskStatus.IN_PROGRESS, 'Two'))

    async def test_closing_or_reopening_ends_the_claim(self) -> None:
        for status in (TaskStatus.DONE, TaskStatus.CANCELLED, TaskStatus.TODO):
            with self.subTest(status=status):
                await self.set_status(TaskStatus.TODO)
                await self.manager.claim_task(self.task, 'One')
                await self.set_status(status)
                self.assertEqual((self.state(), self.task.claimed_at), ((status, ''), None))
        await self.set_status(TaskStatus.DONE)
        with self.assertRaises(RestAPIException):
            await self.manager.claim_task(self.task, 'One')

    async def test_release(self) -> None:
        await self.manager.claim_task(self.task, 'One')
        await self.manager.release_task(self.task, 'One')
        self.assertEqual(self.state(), (TaskStatus.TODO, ''))
        await self.manager.claim_task(self.task, 'One')
        await self.ask()
        await self.manager.release_task(self.task, 'One')
        self.assertEqual(self.state(), (TaskStatus.WAITING, ''))
        await self.manager.claim_task(self.task, 'Two')
        with self.assertRaises(TaskClaimedException):
            await self.manager.release_task(self.task, 'One')
        self.assertEqual(self.state(), (TaskStatus.WAITING, 'Two'))

    async def test_waiting_needs_a_question_and_a_question_needs_waiting(self) -> None:
        for status, question in ((TaskStatus.WAITING, None), (TaskStatus.TODO, 'Why?')):
            with self.subTest(status=status), self.assertRaises(RestAPIException):
                await self.set_status(status, question)
        with self.assertRaises(RestAPIException):
            await self.manager.create_task(self.project.id, TaskWritableSchema(name='New', status=TaskStatus.WAITING))
        self.assertFalse(await TaskLogEntry.objects.aexists())
        await self.ask()
        # Saving something else, or the same status again, needs no new question.
        await self.manager.update_task(self.task, TaskWritableSchema(name='Renamed', status=TaskStatus.WAITING))
        self.assertEqual(await TaskLogEntry.objects.acount(), 1)

    async def test_an_answer_ends_the_wait_where_the_work_was(self) -> None:
        await self.manager.answer_question(self.task, await self.ask(), 'This one')
        self.assertEqual(self.state(), (TaskStatus.TODO, ''))
        await self.manager.claim_task(self.task, 'One')
        await self.manager.answer_question(self.task, await self.ask(), 'That one')
        self.assertEqual(self.state(), (TaskStatus.IN_PROGRESS, 'One'))
        self.assertIsNone((await TaskSerializer().serialize(self.task)).question)
        self.assertEqual(
            [entry.kind for entry in await TaskLogManager(self.user).list_entries(self.task)],
            [TaskLogKind.ANSWER, TaskLogKind.QUESTION] * 2)

    async def test_an_answer_to_an_older_question_is_refused(self) -> None:
        old = await self.ask('First?')
        # A second question would hide the first one.
        with self.assertRaises(RestAPIException):
            await self.ask('Second?')
        await self.set_status(TaskStatus.IN_PROGRESS)
        new = await self.ask('Second?')
        with self.assertRaises(RestAPIException):
            await self.manager.answer_question(self.task, old, 'Yes')
        await self.manager.answer_question(self.task, new, 'Yes')
        with self.assertRaises(RestAPIException):
            await self.manager.answer_question(self.task, new, 'Yes again')

    async def test_the_daily_reset_keeps_a_wait_and_ends_a_claim(self) -> None:
        await self.manager.update_task(self.task, TaskWritableSchema(is_repeating=True))
        for waiting in (True, False):
            with self.subTest(waiting=waiting):
                await self.set_status(TaskStatus.TODO)
                await self.manager.claim_task(self.task, 'One')
                if waiting:
                    question = await self.ask()
                await Task.objects.aupdate(last_reset_at=timezone.now() - datetime.timedelta(days=3))
                await self.manager.reset_due_repeating_tasks(self.project.id)
                await self.task.arefresh_from_db()
                self.assertEqual(self.state(), (TaskStatus.WAITING, 'One') if waiting else (TaskStatus.TODO, ''))
                if waiting:
                    await self.manager.answer_question(self.task, question, 'Yes')
                    await self.manager.reset_due_repeating_tasks(self.project.id)
                    await self.task.arefresh_from_db()
                    self.assertEqual(self.task.status, TaskStatus.IN_PROGRESS)

    async def test_the_api(self) -> None:
        owner, member = AuthenticatedClient(self.user), AuthenticatedClient(self.other)
        task_url = f'{API}/tasks/{self.task.id}'
        await self.manager.claim_task(self.task, 'One')
        question_id = await self.ask()
        waiting = (await member.get(f'{API}/waiting-tasks/')).json()['tasks']
        self.assertEqual([(row['id'], row['question']['text']) for row in waiting], [(self.task.id, 'Which one?')])
        response = await member.post_json(f'{task_url}/answer/', {'question_id': question_id, 'text': 'This'})
        self.assertEqual((response.status_code, response.json()['status']), (200, 'in_progress'))
        response = await member.post_json(f'{task_url}/answer/', {'question_id': question_id, 'text': 'This'})
        self.assertEqual(response.status_code, 409)
        note = (await member.post_json(f'{task_url}/log/', {'text': ' Looked into it '})).json()
        self.assertEqual((note['text'], note['author_id']), ('Looked into it', self.other.id))
        self.assertEqual((await owner.delete(f'{API}/task-log/{note["id"]}/')).status_code, 403)
        self.assertEqual((await member.delete(f'{API}/task-log/{note["id"]}/')).status_code, 200)
        self.assertEqual(len((await owner.get(f'{task_url}/log/')).json()['entries']), 2)
        self.assertEqual((await owner.post_json(f'{task_url}/release/', {'claimed_by': 'One'})).json()['claimed_by'], '')

    async def test_an_open_question_cannot_be_deleted(self) -> None:
        owner = AuthenticatedClient(self.user)
        url = f'{API}/task-log/{await self.ask()}/'
        self.assertEqual((await owner.delete(url)).status_code, 400)
        await self.set_status(TaskStatus.TODO)
        self.assertEqual((await owner.delete(url)).status_code, 200)

    async def test_strangers_and_archived_projects(self) -> None:
        question_id = await self.ask()
        stranger = AuthenticatedClient(self.stranger)
        url = f'{API}/tasks/{self.task.id}'
        self.assertEqual((await stranger.get(f'{API}/waiting-tasks/')).json()['tasks'], [])
        self.assertEqual((await stranger.get(f'{url}/log/')).status_code, 403)
        for path, body in (('log', {'text': 'x'}), ('release', {'claimed_by': 'One'}), ('answer', {'question_id': question_id, 'text': 'x'})):
            with self.subTest(path=path):
                self.assertEqual((await stranger.post_json(f'{url}/{path}/', body)).status_code, 403)
        await TaskProject.objects.aupdate(status=ProjectStatus.ARCHIVED)
        self.assertEqual(await TaskLogManager(self.user).list_open_questions(), [])


class ClaimRaceTest(TransactionTestCase):
    async def test_only_one_of_several_claims_at_once_wins(self) -> None:
        user = await User.objects.acreate(username='owner', email='owner@example.com')
        project = await TaskProject.objects.acreate(name='Backlog', owner=user)
        task = await Task.objects.acreate(project=project, name='Task')

        async def claim(name: str) -> str | None:
            try:
                await TaskManager(user).claim_task(await Task.objects.aget(id=task.id), name)
            except TaskClaimedException:
                return None
            return name

        winners = [name for name in await asyncio.gather(*(claim(str(n)) for n in range(5))) if name]
        await task.arefresh_from_db()
        self.assertEqual(winners, [task.claimed_by])
