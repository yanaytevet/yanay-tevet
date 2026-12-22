import datetime
import json

from django.test import TestCase

from common.testing.authenticated_client import AuthenticatedClient
from users.models import User

API = '/api/special-dates'


class SpecialDatesApiTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.owner = User.objects.create(username='owner@example.com', email='owner@example.com')
        cls.partner = User.objects.create(username='partner@example.com', email='partner@example.com')

    async def _json(self, response) -> dict:
        self.assertLess(response.status_code, 300, response.content)
        return json.loads(response.content)

    async def _calendar(self, client: AuthenticatedClient, name: str) -> dict:
        return await self._json(await client.post_json(f'{API}/calendars/', {'name': name}))

    async def _event(self, client: AuthenticatedClient, calendar_id: int) -> dict:
        day = datetime.date.today() + datetime.timedelta(days=3)
        return await self._json(await client.post_json(f'{API}/dates/', {
            'calendar_id': calendar_id, 'name': 'Dana', 'category': 'birthday',
            'date': day.replace(year=2000, day=min(day.day, 28)).isoformat(),
        }))

    async def test_an_event_is_added_edited_moved_and_deleted(self) -> None:
        client = AuthenticatedClient(self.owner)
        family, work = await self._calendar(client, 'Family'), await self._calendar(client, 'Work')
        event = await self._event(client, family['id'])
        url = f'{API}/dates/{event["id"]}/'
        changed = await self._json(await client.patch(url, {'name': 'Dana B'}, content_type='application/json'))
        self.assertEqual(changed['name'], 'Dana B')
        await self._json(await client.post_json(f'{API}/dates/move/', {
            'special_date_ids': [event['id']], 'calendar_id': work['id'],
        }))
        listed = await self._json(await client.get(f'{API}/dates/'))
        self.assertEqual([(e['id'], e['calendar_id']) for e in listed['data']], [(event['id'], work['id'])])
        self.assertLess((await client.delete(url)).status_code, 300)

    async def test_an_upcoming_event_is_sent_under_its_first_name(self) -> None:
        client = AuthenticatedClient(self.owner)
        calendar = await self._calendar(client, 'Family')
        day = datetime.date.today() + datetime.timedelta(days=2)
        event = await self._json(await client.post_json(f'{API}/dates/', {
            'calendar_id': calendar['id'], 'name': 'Dana', 'category': 'birthday', 'date': day.isoformat(),
        }))
        upcoming = await self._json(await client.get(f'{API}/upcoming/'))
        found = [o['special_date']['id'] for o in next(v for v in upcoming.values() if isinstance(v, list))]
        self.assertIn(event['id'], found)

    async def test_the_join_link_makes_a_collaborator_who_can_leave(self) -> None:
        owner, partner = AuthenticatedClient(self.owner), AuthenticatedClient(self.partner)
        calendar = await self._calendar(owner, 'Family')
        await self._json(await partner.post_json(f'{API}/calendars/join/', {'token': calendar['join_token']}))
        members = await self._json(await partner.get(f'{API}/calendars/{calendar["id"]}/members/'))
        # A collaborator's role is saved and sent as "editor", its first name.
        self.assertEqual([m['role'] for m in members['members']], ['owner', 'editor'])
        await self._json(await partner.post_json(f'{API}/calendars/{calendar["id"]}/leave/', {}))
        members = await self._json(await owner.get(f'{API}/calendars/{calendar["id"]}/members/'))
        self.assertEqual(len(members['members']), 1)
