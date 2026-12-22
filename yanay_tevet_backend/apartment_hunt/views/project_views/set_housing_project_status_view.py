from typing import Type

from django.db.models import Model
from ninja import Path, Schema

from apartment_hunt.enums.project_status import ProjectStatus
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from apartment_hunt.serializers.housing_project_serializers.housing_project_serializer import HousingProjectSerializer
from common.simple_api.api_request import APIRequest
from common.simple_api.schemas.empty_schema import EmptySchema
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.run_action_views.run_action_on_item_by_id_api_view import RunActionOnItemByIdAPIView


class _SetProjectStatusView(RunActionOnItemByIdAPIView):
    target_status: ProjectStatus

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return HousingProject

    @classmethod
    def get_serializer(cls) -> Serializer:
        return HousingProjectSerializer()

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return EmptySchema

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(cls, request: APIRequest, obj: HousingProject, data: Schema, path: Path) -> None:
        await ProjectMemberPermissionChecker(obj).async_raise_exception_if_not_valid(await request.future_user)

    @classmethod
    async def run_action(cls, request: APIRequest, obj: HousingProject, data: Schema, path: Path) -> None:
        obj.status = cls.target_status
        await obj.asave()
        return None


class FinishHousingProjectView(_SetProjectStatusView):
    target_status = ProjectStatus.FINISHED


class ReopenHousingProjectView(_SetProjectStatusView):
    target_status = ProjectStatus.ACTIVE
