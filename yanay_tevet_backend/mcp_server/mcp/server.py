from mcp.server.auth.settings import AuthSettings
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings

from mcp_server.config import MCP_PATH, MCP_SCOPE, get_public_base_url, mcp_resource_url
from mcp_server.mcp.token_verifier import DjangoTokenVerifier
from mcp_server.mcp.tools import shopping_list_tools, task_tools, workout_plan_tools

INSTRUCTIONS = (
    "Tools for the user's personal Yanay Tevet workspace. "
    'Tasks: work is grouped into projects — call list_task_projects to find a project id, '
    'list_tasks to see its tasks briefly, get_task to read one in full (get_task_project returns the '
    'project with every full description), then create_tasks / update_task / delete_task / reorder_tasks. '
    'Before working on a task, claim_task it, so no other session starts it too; add_task_log_entry records progress '
    'and list_task_log reads it. When only the user can decide something, update_task to status waiting with the '
    'question; list_waiting_tasks shows what waits for them, and answer_task records their answer. '
    'list_task_tags shows the tags already in use; reuse one before making a new one. '
    'Shopping lists: call list_shopping_lists to find a list id, get_shopping_list to see its items, '
    'then add_shopping_items / update_shopping_items / delete_shopping_items. '
    'Workout plans: call list_workout_exercises to find exercise ids (create_workout_exercise for missing '
    'ones), then create_workout_plan with its days and every-day exercises; list_workout_plans / '
    'get_workout_plan to read one, add_workout_plan_day / add_workout_plan_exercises / '
    'update_workout_plan_exercises / remove_workout_plan_exercises to change it; list_workout_progress and '
    'get_workout_progress for the trainee\'s own progress. Workouts are logged in the app, not here. '
    'All changes show up in the web app immediately and are visible to everyone the project, list or plan '
    'is shared with.'
)


def build_mcp_server() -> FastMCP:
    """Build the FastMCP resource server: verifies bearer tokens against our OAuth
    authorization server and exposes the app's tools."""
    mcp = FastMCP(
        name='Yanay Tevet',
        instructions=INSTRUCTIONS,
        token_verifier=DjangoTokenVerifier(),
        auth=AuthSettings(
            issuer_url=get_public_base_url(),
            resource_server_url=mcp_resource_url(),
            required_scopes=[MCP_SCOPE],
        ),
        streamable_http_path=MCP_PATH,
        # Stateless: every request stands alone, so dev autoreloads and prod restarts don't strand
        # Claude on a session id the process no longer knows. No tool needs server-held session state.
        stateless_http=True,
        # DNS-rebinding protection guards browser-reachable localhost servers by pinning the Host
        # header. This is a remote server reached through a tunnel/reverse proxy (so the Host is the
        # public domain, not localhost) and every request is OAuth-authenticated, so that protection
        # doesn't apply and would only reject the legitimate public Host.
        transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
    )
    task_tools.register(mcp)
    shopping_list_tools.register(mcp)
    workout_plan_tools.register(mcp)
    return mcp
