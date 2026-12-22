import json

from django.test import TestCase

from common.testing.authenticated_client import AuthenticatedClient
from users.enums.permissions import Permissions
from users.models import User

HUNT = '/api/apartment-hunt'
RENTERS = '/api/renters-crm'


class HousingApiTest(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        permissions = [Permissions.APARTMENT_HUNT, Permissions.RENTERS_CRM]
        cls.owner = User.objects.create(username='owner@example.com', email='owner@example.com', permissions=permissions)
        cls.partner = User.objects.create(
            username='partner@example.com', email='partner@example.com', permissions=permissions)

    async def _json(self, response) -> dict:
        self.assertLess(response.status_code, 300, response.content)
        return json.loads(response.content)

    async def _patch(self, client: AuthenticatedClient, url: str, body: dict) -> dict:
        return await self._json(await client.patch(url, body, content_type='application/json'))

    async def test_an_apartment_is_added_edited_and_deleted(self) -> None:
        client = AuthenticatedClient(self.owner)
        project = await self._json(await client.post_json(f'{HUNT}/projects/', {'name': 'Tel Aviv'}))
        apartment = await self._json(await client.post_json(f'{HUNT}/prospects/', {
            'project_id': project['id'], 'title': 'Loft', 'status': 'saw', 'monthly_rent': 7000,
            'contacts': [{'method': 'phone', 'value': '050'}],
        }))
        self.assertEqual(apartment['contacts'][0]['value'], '050')
        url = f'{HUNT}/prospects/{apartment["id"]}/'
        changed = await self._patch(client, url, {
            'status': 'signed', 'contacts': [{'method': 'email', 'value': 'a@example.com'}],
        })
        self.assertEqual((changed['status'], changed['title']), ('signed', 'Loft'))
        self.assertEqual([c['value'] for c in changed['contacts']], ['a@example.com'])
        listed = await self._json(await client.get(f'{HUNT}/projects/{project["id"]}/prospects/'))
        self.assertEqual([a['id'] for a in listed['data']], [apartment['id']])
        self.assertLess((await client.delete(url)).status_code, 300)
        self.assertEqual((await client.get(url)).status_code, 404)

    async def test_a_renter_is_added_and_edited(self) -> None:
        client = AuthenticatedClient(self.owner)
        project = await self._json(await client.post_json(f'{RENTERS}/projects/', {'name': 'Allenby 12'}))
        renter = await self._json(await client.post_json(f'{RENTERS}/renters/', {
            'project_id': project['id'], 'name': 'Dana', 'status': 'contacted',
        }))
        changed = await self._patch(client, f'{RENTERS}/renters/{renter["id"]}/', {'status': 'visited'})
        self.assertEqual((changed['status'], changed['name']), ('visited', 'Dana'))
        listed = await self._json(await client.get(f'{RENTERS}/projects/{project["id"]}/renters/'))
        self.assertEqual([r['id'] for r in listed['data']], [renter['id']])
        # The two apps share a table, but a renters project is not an apartment hunt project.
        hunts = await self._json(await client.get(f'{HUNT}/projects/'))
        self.assertEqual(hunts['data'], [])

    async def test_a_shared_project_opens_for_its_collaborator_only(self) -> None:
        owner, partner = AuthenticatedClient(self.owner), AuthenticatedClient(self.partner)
        project = await self._json(await owner.post_json(f'{HUNT}/projects/', {'name': 'Tel Aviv'}))
        url = f'{HUNT}/projects/{project["id"]}/'
        self.assertEqual((await partner.get(url)).status_code, 403)
        await self._json(await owner.post_json(f'{url}share/', {'identifier': 'partner@example.com'}))
        await self._json(await partner.get(url))
        await self._json(await owner.post_json(f'{url}unshare/', {'identifier': 'partner@example.com'}))
        self.assertEqual((await partner.get(url)).status_code, 403)
