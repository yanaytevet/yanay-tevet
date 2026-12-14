from asgiref.sync import sync_to_async
from django.db import connection
from django.test import TransactionTestCase

from mcp_server.mcp.asgi_app import with_fresh_db_connection
from users.models import User


def _drop_database_connection() -> None:
    """Close the socket under Django's back, as when Postgres restarts or drops an idle connection."""
    connection.ensure_connection()
    connection.connection.close()


async def _counting_app(scope, receive, send) -> None:
    count = await User.objects.acount()
    await send({'type': 'http.response.start', 'status': 200, 'headers': []})
    await send({'type': 'http.response.body', 'body': str(count).encode()})


async def _call(app) -> list[dict]:
    sent: list[dict] = []

    async def receive() -> dict:
        return {'type': 'http.request', 'body': b'', 'more_body': False}

    async def send(message: dict) -> None:
        sent.append(message)

    await app({'type': 'http', 'path': '/mcp', 'method': 'POST', 'headers': []}, receive, send)
    return sent


# TransactionTestCase: the requests close the connection, which would end a TestCase's wrapping transaction.
class McpDatabaseConnectionTest(TransactionTestCase):
    async def test_a_dropped_connection_is_replaced_before_the_request(self) -> None:
        await sync_to_async(_drop_database_connection)()

        sent = await _call(lambda scope, receive, send: with_fresh_db_connection(_counting_app, scope, receive, send))

        self.assertEqual(sent[0]['status'], 200)
