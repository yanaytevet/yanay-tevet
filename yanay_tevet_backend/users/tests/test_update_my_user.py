from django.test import TestCase

from common.testing.authenticated_client import AuthenticatedClient
from users.models import User


class UpdateMyUserTest(TestCase):
    """The profile update saves the names and never the email, whatever the client sends."""

    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create(username='user@example.com', email='user@example.com')

    async def update(self, data: dict) -> None:
        response = await AuthenticatedClient(self.user).post_json('/api/users/update-my-user/', data)
        self.assertEqual(response.status_code, 200)
        await self.user.arefresh_from_db()
        self.assertEqual((self.user.first_name, self.user.last_name), ('New', 'Name'))
        self.assertEqual(self.user.email, 'user@example.com')
        self.assertEqual(response.json()['email'], 'user@example.com')

    async def test_the_names_are_saved(self) -> None:
        await self.update({'first_name': 'New', 'last_name': 'Name'})

    async def test_an_older_page_that_still_sends_the_email_can_save(self) -> None:
        for email in ('user@example.com', None):
            with self.subTest(email=email):
                await self.update({'first_name': 'New', 'last_name': 'Name', 'email': email})

    async def test_another_email_is_ignored(self) -> None:
        await self.update({'first_name': 'New', 'last_name': 'Name', 'email': 'victim@example.com'})
