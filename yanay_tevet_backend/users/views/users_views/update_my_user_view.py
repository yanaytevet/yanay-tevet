from typing import Type

from ninja import Schema, Path

from common.simple_api.api_request import APIRequest
from common.simple_api.permissions_checkers.login_permission_checker import LoginPermissionChecker
from common.simple_api.views.simple_views.simple_post_api_view import SimplePostAPIView
from users.models import User
from users.serializers.user.user_serializer import UserSchema, UserSerializer


# No email: accounts are matched by it at sign-in and when sharing, so only an address Google verified may
# be there. A page loaded before the field was removed still sends one, and it is ignored.
class UpdateMyUserInputSchema(Schema):
    first_name: str
    last_name: str


class UpdateMyUserView(SimplePostAPIView):
    @classmethod
    def get_output_schema(cls) -> Type[Schema]:
        return UserSchema

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return UpdateMyUserInputSchema

    @classmethod
    async def check_permitted(cls, request: APIRequest, data: UpdateMyUserInputSchema, path: Path = None) -> None:
        user = await request.future_user
        await LoginPermissionChecker().async_raise_exception_if_not_valid(user)

    @classmethod
    async def run_action(cls, request: APIRequest, data: UpdateMyUserInputSchema, path: Path = None) -> UserSchema:
        user: User = await request.future_user
        user.first_name = data.first_name
        user.last_name = data.last_name
        await user.asave(update_fields=['first_name', 'last_name'])
        return await UserSerializer().serialize(user)
