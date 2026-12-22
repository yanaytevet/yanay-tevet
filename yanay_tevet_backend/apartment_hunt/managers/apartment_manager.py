import base64

import cloudinary.uploader
from asgiref.sync import sync_to_async
from django.conf import settings
from ninja import UploadedFile

from apartment_hunt.models.apartment_image import ApartmentImage
from apartment_hunt.models.apartment import Apartment
from apartment_hunt.models.apartment_contact import ApartmentContact
from apartment_hunt.serializers.apartment_serializers.apartment_serializer import (
    ApartmentWritableSchema,
    ApartmentContactInputSchema,
)
from common.django_utils.model_utils import ModelUtils
from users.models import User


class ApartmentManager:
    def __init__(self, user: User) -> None:
        self.user = user

    async def create_apartment(
        self,
        project_id: int,
        writable: ApartmentWritableSchema,
        contacts: list[ApartmentContactInputSchema],
    ) -> Apartment:
        apartment = Apartment(project_id=project_id, created_by_id=self.user.id)
        await ModelUtils.update_from_schema(apartment, writable)
        await apartment.asave()
        await self._replace_contacts(apartment, contacts)
        return apartment

    async def update_apartment(
        self,
        apartment: Apartment,
        writable: ApartmentWritableSchema,
        contacts: list[ApartmentContactInputSchema] | None,
    ) -> None:
        await ModelUtils.update_from_schema(apartment, writable)
        await apartment.asave()
        if contacts is not None:
            await self._replace_contacts(apartment, contacts)

    async def _replace_contacts(
        self, apartment: Apartment, contacts: list[ApartmentContactInputSchema]
    ) -> None:
        await ApartmentContact.objects.filter(apartment_id=apartment.id).adelete()
        rows = [
            ApartmentContact(
                apartment_id=apartment.id,
                method=contact.method,
                value=contact.value,
                label=contact.label,
                order=contact.order if contact.order else index,
            )
            for index, contact in enumerate(contacts)
        ]
        if rows:
            await ApartmentContact.objects.abulk_create(rows)

    async def add_image(self, apartment: Apartment, file: UploadedFile) -> ApartmentImage:
        b64_str = base64.b64encode(file.read()).decode()
        data_uri = f"data:{file.content_type};base64,{b64_str}"
        folder = f"{settings.CLOUDINARY_PATH}/apartment_hunt/{apartment.project_id}/{apartment.id}/"
        res = await sync_to_async(cloudinary.uploader.upload)(data_uri, folder=folder)
        next_order = await apartment.images.acount()
        return await ApartmentImage.objects.acreate(
            apartment_id=apartment.id,
            image_url=res['secure_url'],
            order=next_order,
        )
