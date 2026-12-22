from typing import Type

from django.db.models import Model
from ninja import Path, Schema

from apartment_hunt.managers.apartment_manager import ApartmentManager
from apartment_hunt.models.apartment import Apartment
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.permissions_checkers.project_member_permission_checker import ProjectMemberPermissionChecker
from apartment_hunt.serializers.apartment_serializers.apartment_serializer import (
    ApartmentSerializer,
    ApartmentWritableSchema,
    ApartmentContactInputSchema,
)
from common.simple_api.api_request import APIRequest
from common.simple_api.exceptions.object_doesnt_exist_api_exception import ObjectDoesntExistAPIException
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.create_views.create_item_api_view import CreateItemAPIView


class CreateApartmentSchema(ApartmentWritableSchema):
    project_id: int
    contacts: list[ApartmentContactInputSchema] = []


class CreateApartmentView(CreateItemAPIView):
    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CreateApartmentSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return ApartmentSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Apartment

    @classmethod
    async def check_permitted_before_creation(cls, request: APIRequest, data: CreateApartmentSchema, path: Path) -> None:
        project = await HousingProject.objects.filter(id=data.project_id).afirst()
        if project is None:
            raise ObjectDoesntExistAPIException(HousingProject, data.project_id)
        await ProjectMemberPermissionChecker(project).async_raise_exception_if_not_valid(await request.future_user)

    @classmethod
    async def create_object(cls, request: APIRequest, data: CreateApartmentSchema, path: Path) -> Model:
        user = await request.future_user
        writable = ApartmentWritableSchema(
            **data.model_dump(exclude_unset=True, exclude={'project_id', 'contacts'})
        )
        return await ApartmentManager(user).create_apartment(data.project_id, writable, data.contacts)
