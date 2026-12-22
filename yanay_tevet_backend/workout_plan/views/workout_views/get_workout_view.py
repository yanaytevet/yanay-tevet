from typing import Type

from django.db.models import Model
from ninja import Path, Query

from common.simple_api.api_request import APIRequest
from common.simple_api.serializers.serializer import Serializer
from common.simple_api.views.read_views.read_item_by_id_api_view import ReadItemByIdAPIView
from workout_plan.models.workout import Workout
from workout_plan.permissions_checkers.own_workout_permission_checker import (
    OwnWorkoutPermissionChecker,
)
from workout_plan.serializers.workout_serializers.workout_detail_serializer import (
    WorkoutDetailSerializer,
)


class GetWorkoutView(ReadItemByIdAPIView):
    @classmethod
    def get_model_cls(cls) -> Type[Model]:
        return Workout

    @classmethod
    def get_serializer(cls) -> Serializer:
        return WorkoutDetailSerializer()

    @classmethod
    async def check_permitted_before_object(cls, request: APIRequest, query: Query, path: Path) -> None:
        pass

    @classmethod
    async def check_permitted_after_object(cls, request: APIRequest, obj: Workout, query: Query,
                                           path: Path) -> None:
        await OwnWorkoutPermissionChecker(obj).async_raise_exception_if_not_valid(await request.future_user)
