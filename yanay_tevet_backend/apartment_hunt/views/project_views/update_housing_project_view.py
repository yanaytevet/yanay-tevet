from decimal import Decimal
from typing import Optional, Type

from django.db.models import Model
from ninja import Path, Schema

from apartment_hunt.enums.currency import Currency
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from apartment_hunt.serializers.housing_project_serializers.housing_project_serializer import HousingProjectSerializer
from common.simple_api.api_request import APIRequest
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.update_views.update_item_by_id_api_view import UpdateItemByIdAPIView


class UpdateHousingProjectSchema(Schema):
    name: Optional[str] = None
    description: Optional[str] = None
    currency: Optional[Currency] = None
    initial_asked_rent: Optional[Decimal] = None


class UpdateHousingProjectView(UpdateItemByIdAPIView):
    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return UpdateHousingProjectSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return HousingProjectSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return HousingProject

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(cls, request: APIRequest, obj: HousingProject, data: Schema, path: Path) -> None:
        await ProjectMemberPermissionChecker(obj).async_raise_exception_if_not_valid(await request.future_user)
