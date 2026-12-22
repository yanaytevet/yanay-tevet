from decimal import Decimal
from typing import Optional, Type

from django.db.models import Model
from ninja import Path, Schema

from apartment_hunt.enums.currency import Currency
from apartment_hunt.enums.project_app import ProjectApp
from apartment_hunt.managers.housing_project_manager import HousingProjectManager
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.serializers.housing_project_serializers.housing_project_serializer import HousingProjectSerializer
from common.simple_api.api_request import APIRequest
from common.simple_api.schemas.schema_config import hidden_fields_config
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.create_views.create_item_api_view import CreateItemAPIView


class CreateHousingProjectSchema(Schema):
    model_config = hidden_fields_config('owner_id', 'app')
    owner_id: Optional[int] = None
    app: ProjectApp = ProjectApp.APARTMENT_HUNT
    name: str
    description: str = ''
    currency: Currency = Currency.NIS
    initial_asked_rent: Optional[Decimal] = None


class CreateHousingProjectView(CreateItemAPIView):
    @classmethod
    def get_project_app(cls) -> ProjectApp:
        return ProjectApp.APARTMENT_HUNT

    @classmethod
    async def check_permitted_before_creation(cls, request: APIRequest, data: Schema, path: Path) -> None:
        pass

    @classmethod
    def get_data_schema(cls) -> Type[Schema]:
        return CreateHousingProjectSchema

    @classmethod
    def get_serializer(cls) -> Serializer:
        return HousingProjectSerializer()

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return HousingProject

    @classmethod
    async def modify_creation_data(cls, request: APIRequest, data: CreateHousingProjectSchema, path: Path) -> CreateHousingProjectSchema:
        data.owner_id = (await request.future_user).id
        data.app = cls.get_project_app()
        return data

    @classmethod
    async def run_after_creation(cls, request: APIRequest, obj: HousingProject, data: Schema, path: Path) -> None:
        user = await request.future_user
        await HousingProjectManager(user).ensure_owner_membership(obj)
