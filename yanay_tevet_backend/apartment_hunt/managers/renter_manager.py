from apartment_hunt.models.renter import Renter
from apartment_hunt.serializers.renter_serializers.renter_serializer import (
    RenterWritableSchema,
)
from common.django_utils.model_utils import ModelUtils
from users.models import User


class RenterManager:
    def __init__(self, user: User) -> None:
        self.user = user

    async def create_renter(
        self,
        project_id: int,
        writable: RenterWritableSchema,
    ) -> Renter:
        renter = Renter(project_id=project_id, created_by_id=self.user.id)
        await ModelUtils.update_from_schema(renter, writable)
        await renter.asave()
        return renter

    async def update_renter(
        self,
        renter: Renter,
        writable: RenterWritableSchema,
    ) -> None:
        await ModelUtils.update_from_schema(renter, writable)
        await renter.asave()
