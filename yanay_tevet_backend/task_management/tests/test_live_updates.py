import json
from unittest.mock import patch

from channels.layers import get_channel_layer
from channels.testing import WebsocketCommunicator
from django.test import TestCase, TransactionTestCase, override_settings

from task_management.enums.project_role import ProjectRole
from task_management.managers.task_manager import TaskManager
from task_management.managers.task_project_manager import TaskProjectManager
from task_management.models.task import Task
from task_management.models.task_project import TaskProject
from task_management.models.task_project_membership import TaskProjectMembership
from task_management.serializers.task_serializers.task_serializer import TaskWritableSchema
from users.consumers.main_websocket_consumer import MainWebsocketConsumer
from users.enums.permissions import Permissions
from users.managers.django_auth import DjangoAuth
from users.managers.websocket_events_manager.task_project_websocket_events_manager import (
    TaskProjectWebsocketEventManager)
from users.models import User

IN_MEMORY = {'default': {'BACKEND': 'channels.layers.InMemoryChannelLayer'}}


@override_settings(CHANNEL_LAYERS=IN_MEMORY)
class TaskProjectSubscriptionTest(TransactionTestCase):
    async def subscribe(self, user: User, project_id: object) -> WebsocketCommunicator:
        communicator = WebsocketCommunicator(MainWebsocketConsumer.as_asgi(), '/ws/socket/')
        await communicator.connect()
        await communicator.send_to(text_data=json.dumps({
            'action': 'subscribe', 'action_hash': 'hash', 'event_type': 'task_project',
            'additional_info': {'project_id': project_id}, 'access_token': DjangoAuth.create_access_token(user.id),
        }))
        return communicator

    async def test_only_a_member_hears_that_the_project_changed(self) -> None:
        owner = await User.objects.acreate(username='o', email='o@example.com', permissions=[Permissions.TASK_MANAGEMENT])
        other = await User.objects.acreate(username='x', email='x@example.com', permissions=[Permissions.TASK_MANAGEMENT])
        project = await TaskProject.objects.acreate(name='Backlog', owner=owner)
        await TaskProjectMembership.objects.acreate(project=project, user=owner, role=ProjectRole.OWNER)

        member = await self.subscribe(owner, project.id)
        self.assertTrue(json.loads(await member.receive_from())['is_connection_event'])
        stranger = await self.subscribe(other, project.id)
        odd = await self.subscribe(owner, 'nonsense')

        await TaskManager(owner).create_task(project.id, TaskWritableSchema(name='New'))
        event = json.loads(await member.receive_from())
        self.assertEqual((event['group_name'], event['payload']), (f'task_project_{project.id}', {}))
        self.assertTrue(await stranger.receive_nothing(timeout=0.2))
        self.assertTrue(await odd.receive_nothing(timeout=0.2))
        for communicator in (member, stranger, odd):
            await communicator.disconnect()


@override_settings(CHANNEL_LAYERS=IN_MEMORY)
class AnnounceTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(username='o', email='o@example.com')
        cls.project = TaskProject.objects.create(name='Backlog', owner=cls.user)
        cls.task = Task.objects.create(project=cls.project, name='Task')

    async def test_every_kind_of_change_is_announced(self) -> None:
        tasks, projects = TaskManager(self.user), TaskProjectManager(self.user)
        changes = {
            'update': lambda: tasks.update_task(self.task, TaskWritableSchema(name='Renamed')),
            'reorder': lambda: tasks.reorder_tasks(self.project.id, None, [self.task.id]),
            'project': lambda: projects.update_project(self.project, name='Renamed'),
            'status': lambda: projects.set_status(self.project, self.project.status),
            'delete': lambda: tasks.delete_task(self.task),
        }
        for name, change in changes.items():
            with self.subTest(change=name), patch.object(
                    TaskProjectWebsocketEventManager, 'announce_change', autospec=True) as announce:
                await change()
                self.assertEqual([call.args[0].project_id for call in announce.call_args_list], [self.project.id])

    async def test_a_save_works_when_the_announcement_fails(self) -> None:
        with patch.object(type(get_channel_layer()), 'group_send', side_effect=ConnectionError), \
                self.assertLogs(level='WARNING'):
            await TaskManager(self.user).update_task(self.task, TaskWritableSchema(name='Saved'))
        self.assertEqual((await Task.objects.aget(id=self.task.id)).name, 'Saved')
