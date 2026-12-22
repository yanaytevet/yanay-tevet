from typing import Any

from asgiref.sync import async_to_sync
from django.test import TestCase
from mcp.server.auth.middleware.auth_context import auth_context_var
from mcp.server.auth.middleware.bearer_auth import AuthenticatedUser
from mcp.server.auth.provider import AccessToken
from mcp.server.fastmcp.exceptions import ToolError

from mcp_server.mcp.server import build_mcp_server
from task_management.enums.project_role import ProjectRole
from task_management.enums.task_status import TaskStatus
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from task_management.serializers.task_serializers.task_serializer import TaskSerializer
from users.enums.permissions import Permissions
from users.models import User

DESCRIPTION = 'Context: something long\nSize: quick\n  size: ' + 'x' * 300 + '\nSizes: no\nOpen questions: one'


class TaskToolsTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(
            username='user@example.com', email='user@example.com', permissions=[Permissions.TASK_MANAGEMENT])
        cls.stranger = User.objects.create(
            username='other@example.com', email='other@example.com', permissions=[Permissions.TASK_MANAGEMENT])
        cls.project = TaskProject.objects.create(name='Backlog', owner=cls.user)
        TaskProjectMembership.objects.create(project=cls.project, user=cls.user, role=ProjectRole.OWNER)
        cls.task = Task.objects.create(
            project=cls.project, name='First', description=DESCRIPTION, order=1)
        cls.open_subtask = Task.objects.create(project=cls.project, name='Open', parent=cls.task, order=2)
        cls.done_subtask = Task.objects.create(
            project=cls.project, name='Done', parent=cls.task, order=3, status=TaskStatus.DONE)

    async def call(self, name: str, arguments: dict, user: User | None = None) -> Any:
        token = AccessToken(token='t', client_id='c', scopes=[], subject=str((user or self.user).id))
        auth_context_var.set(AuthenticatedUser(token))
        _, structured = await build_mcp_server().call_tool(name, arguments)
        return structured

    async def test_list_tasks_leaves_out_descriptions_and_done_tasks(self) -> None:
        tasks = (await self.call('list_tasks', {'project_id': self.project.id}))['result']
        self.assertEqual([task['id'] for task in tasks], [self.task.id, self.open_subtask.id])
        self.assertNotIn('description', tasks[0])
        self.assertEqual(tasks[0]['description_lines'], [])
        self.assertEqual(tasks[1]['parent_id'], self.task.id)

    async def test_list_tasks_returns_the_labelled_lines(self) -> None:
        tasks = (await self.call('list_tasks', {
            'project_id': self.project.id, 'include_done': True, 'description_labels': ['Size:', 'open questions', ''],
        }))['result']
        self.assertEqual(len(tasks), 3)
        self.assertEqual(tasks[0]['description_lines'], [
            'Size: quick', 'size: ' + 'x' * 194, 'Open questions: one'])

    async def test_get_task_returns_it_in_full(self) -> None:
        task = await self.call('get_task', {'task_id': self.task.id})
        self.assertEqual(task['description'], DESCRIPTION)
        self.assertEqual((task['subtask_count'], task['done_subtask_count']), (2, 1))

    async def test_a_non_member_cannot_read(self) -> None:
        for name, arguments in (('list_tasks', {'project_id': self.project.id}), ('get_task', {'task_id': self.task.id})):
            with self.subTest(tool=name), self.assertRaises(ToolError):
                await self.call(name, arguments, self.stranger)

    async def test_get_task_project_still_returns_everything(self) -> None:
        details = await self.call('get_task_project', {'project_id': self.project.id})
        self.assertEqual(set(details), {'project', 'tasks'})
        self.assertEqual(details['tasks'][0]['description'], DESCRIPTION)
        self.assertEqual(details['tasks'][0]['subtask_count'], 2)
        self.assertEqual(details['tasks'][1]['subtask_count'], 0)

    async def test_writes_leave_the_description_out_only_on_request(self) -> None:
        update = {'task_id': self.task.id, 'changes': {'priority': 'high'}}
        self.assertEqual((await self.call('update_task', update))['description'], DESCRIPTION)
        self.assertEqual((await self.call('update_task', {**update, 'include_description': False}))['description'], '')
        created = await self.call('create_tasks', {
            'project_id': self.project.id, 'tasks': [{'name': 'New', 'description': 'Kept'}], 'include_description': False,
        })
        self.assertEqual(created['result'][0]['description'], '')
        self.assertEqual((await Task.objects.aget(id=created['result'][0]['id'])).description, 'Kept')
        await self.task.arefresh_from_db()
        self.assertEqual(self.task.description, DESCRIPTION)

    async def test_an_update_based_on_an_old_read_is_refused_with_the_newer_value(self) -> None:
        seen = (await self.call('get_task', {'task_id': self.task.id}))['updated_at']
        await self.call('update_task', {'task_id': self.task.id, 'changes': {'description': 'Newer text'}})
        mine = {'task_id': self.task.id, 'changes': {'description': 'Mine'}}
        with self.assertRaisesRegex(ToolError, 'Newer text') as raised:
            await self.call('update_task', {**mine, 'seen_updated_at': seen})
        # The version in the error is the one to save with next.
        newer_version = str(raised.exception).split('seen_updated_at=')[1].split()[0]
        saved = await self.call('update_task', {**mine, 'seen_updated_at': newer_version})
        self.assertEqual(saved['description'], 'Mine')
        with self.assertRaisesRegex(ToolError, 'timezone'):
            await self.call('update_task', {**mine, 'seen_updated_at': '2026-12-22T13:49:50'})


    async def test_links_tags_and_cancelled_go_through_the_connector(self) -> None:
        links = [{'label': 'Reminder', 'target': 'trig_1'}]
        created = await self.call('create_tasks', {
            'project_id': self.project.id, 'tasks': [{'name': 'New', 'links': links, 'tags': ['Tax']}]})
        task = created['result'][0]
        self.assertEqual((task['links'], task['tags']), (links, ['Tax']))
        await self.call('update_task', {'task_id': self.open_subtask.id, 'changes': {'tags': ['tax', 'bank']}})
        self.assertEqual((await self.call('list_task_tags', {}))['result'], [
            {'tag': 'Tax', 'task_count': 2}, {'tag': 'bank', 'task_count': 1}])
        updated = await self.call('update_task', {'task_id': task['id'], 'changes': {'status': 'cancelled'}})
        self.assertEqual((updated['status'], updated['links']), ('cancelled', links))
        project = {'project_id': self.project.id}
        for arguments, listed in (({}, False), ({'include_done': True}, False), ({'include_cancelled': True}, True)):
            with self.subTest(arguments=arguments):
                short = (await self.call('list_tasks', {**project, **arguments}))['result']
                full = (await self.call('get_task_project', {**project, **arguments}))['tasks']
                self.assertEqual(task['id'] in [row['id'] for row in short], listed)
                self.assertEqual(task['id'] in [row['id'] for row in full], listed)
        self.assertEqual((await self.call('list_task_tags', {}, self.stranger))['result'], [])

    async def test_claim_wait_answer_and_log_go_through_the_connector(self) -> None:
        task_id = self.task.id
        claimed = await self.call('claim_task', {'task_id': task_id, 'session_name': 'One'})
        self.assertEqual((claimed['status'], claimed['claimed_by']), ('in_progress', 'One'))
        with self.assertRaisesRegex(ToolError, '"One" already claimed'):
            await self.call('claim_task', {'task_id': task_id, 'session_name': 'Two'})
        waiting = {'task_id': task_id, 'changes': {'status': 'waiting'}, 'session_name': 'One'}
        with self.assertRaisesRegex(ToolError, 'question'):
            await self.call('update_task', waiting)
        question = (await self.call('update_task', {**waiting, 'question': 'Which?'}))['question']
        self.assertEqual((question['text'], question['session_name']), ('Which?', 'One'))
        # Sessions connected before the status existed don't know it, so they only see it on request.
        for arguments, listed in (({}, False), ({'include_waiting': True}, True)):
            with self.subTest(arguments=arguments):
                project = {'project_id': self.project.id, **arguments}
                short = (await self.call('list_tasks', project))['result']
                full = (await self.call('get_task_project', project))['tasks']
                self.assertEqual(task_id in [row['id'] for row in short], listed)
                self.assertEqual(task_id in [row['id'] for row in full], listed)
        self.assertEqual([row['id'] for row in (await self.call('list_waiting_tasks', {}))['result']], [task_id])
        answered = await self.call('answer_task', {
            'task_id': task_id, 'question_id': question['id'], 'answer': 'This', 'session_name': 'One'})
        self.assertEqual((answered['status'], answered['question']), ('in_progress', None))
        await self.call('add_task_log_entry', {'task_id': task_id, 'text': 'Built it', 'session_name': 'One'})
        log = (await self.call('list_task_log', {'task_id': task_id}))['result']
        self.assertEqual([row['kind'] for row in log], ['note', 'answer', 'question'])
        with self.assertRaises(ToolError):
            await self.call('list_task_log', {'task_id': task_id}, self.stranger)


class TaskSerializerQueriesTest(TestCase):
    def test_the_number_of_queries_does_not_grow_with_the_tasks(self) -> None:
        user = User.objects.create(username='user@example.com')
        project = TaskProject.objects.create(name='Backlog', owner=user)
        for index in range(10):
            Task.objects.create(project=project, name=str(index))
        with self.assertNumQueries(2):
            async_to_sync(TaskSerializer().serialize_query)(Task.objects.filter(project=project))
