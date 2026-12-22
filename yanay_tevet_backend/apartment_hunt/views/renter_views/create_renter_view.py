from typing import Type

from django.db.models import Model
from ninja import Path, Schema

from apartment_hunt.managers.renter_manager import RenterManager
from apartment_hunt.models.renter import Renter
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from apartment_hunt.serializers.renter_serializers.renter_serializer import (
    RenterSerializer,
    RenterWritableSchema,
)
from common.simple_api.api_request import APIRequest
from common.simple_api.exceptions.object_doesnt_exist_api_exception import ObjectDoesntExistAPIException
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.create_views.create_item_api_view import CreateItemAPIView


class CreateRenterSchema(RenterWritableSchema):
    project_id: int


class CreateRenterView(CreateItemAPIView):
    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CreateRenterSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return RenterSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Renter

    @classmethod
    async def check_permitted_before_creation(cls, request: APIRequest, data: CreateRenterSchema, path: Path) -> None:
        project = await HousingProject.objects.filter(id=data.project_id).afirst()
        if project is None:
            raise ObjectDoesntExistAPIException(HousingProject, data.project_id)
        await ProjectMemberPermissionChecker(project).async_raise_exception_if_not_valid(await request.future_user)

    @classmethod
    async def create_object(cls, request: APIRequest, data: CreateRenterSchema, path: Path) -> Model:
        user = await request.future_user
        writable = RenterWritableSchema(
            **data.model_dump(exclude_unset=True, exclude={'project_id'})
        )
        return await RenterManager(user).create_renter(data.project_id, writable)
