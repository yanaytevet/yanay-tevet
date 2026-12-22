from typing import Type

from django.db.models import Model, QuerySet
from ninja import FilterSchema, Path, Query

from apartment_hunt.enums.project_app import ProjectApp
from apartment_hunt.models.housing_project import HousingProject
from apartment_hunt.serializers.housing_project_serializers.housing_project_serializer import HousingProjectSerializer
from common.simple_api.api_request import APIRequest
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.pagination.paginate_items_api_view import PaginateItemsAPIView


class PaginateHousingProjectsFilterSchema(FilterSchema):
    pass


class PaginateHousingProjectsView(PaginateItemsAPIView):
    @classmethod
    def get_project_app(cls) -> ProjectApp:
        return ProjectApp.APARTMENT_HUNT

    @classmethod
    async def check_permitted_before_pagination(cls, request: APIRequest, query: Query, path: Path) -> None:
        pass

    @classmethod
    def get_serializer(cls) -> Serializer:
        return HousingProjectSerializer()

    @classmethod
    def get_allowed_order_by(cls) -> set[str]:
        return {'id', 'name', 'created_at', 'updated_at'}

    @classmethod
    def get_filter_schema(cls) -> Type[FilterSchema]:
        return PaginateHousingProjectsFilterSchema

    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return HousingProject

    @classmethod
    async def apply_initial_filter_and_order(cls, queryset: QuerySet, request: APIRequest,
                                             query: Query, path: Path) -> QuerySet:
        user = await request.future_user
        return (
            queryset.filter(app=cls.get_project_app(), memberships__user=user)
            .distinct()
            .order_by('-updated_at')
        )
