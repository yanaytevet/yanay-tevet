from typing import Type

from django.db.models import Model
from ninja import Path, Schema

from common.simple_api.api_request import APIRequest
from common.simple_api.views.delete_views.delete_item_by_id_api_view import DeleteItemByIdAPIView
from special_dates.managers.calendar_manager import CalendarManager
from special_dates.models.calendar import Calendar
from special_dates.permissions_checkers.calendar_member_permission_checker import (
    CalendarMemberPermissionChecker,
)


class DeleteCalendarView(DeleteItemByIdAPIView):
    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Calendar

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(cls, request: APIRequest, obj: Calendar, data: Schema, path: Path) -> None:
        await CalendarMemberPermissionChecker(obj, require_owner=True).async_raise_exception_if_not_valid(
            await request.future_user
        )

    @classmethod
    async def run_before_deletion(cls, request: APIRequest, obj: Calendar, data: Schema, path: Path) -> None:
        await CalendarManager(await request.future_user).raise_if_last_owned(obj)
