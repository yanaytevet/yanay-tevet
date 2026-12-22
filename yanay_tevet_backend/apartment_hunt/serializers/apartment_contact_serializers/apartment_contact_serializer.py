from ninja import Schema

from apartment_hunt.enums.contact_method import ContactMethod
from apartment_hunt.models.apartment_contact import ApartmentContact
from common.simple_api.serializers.serializer import Serializer


class ApartmentContactSchema(Schema):
    id: int
    method: ContactMethod
    value: str
    label: str
    order: int


class ApartmentContactSerializer(Serializer[ApartmentContactSchema]):
    async def inner_serialize(self, obj: ApartmentContact) -> ApartmentContactSchema:
        return ApartmentContactSchema(
            id=obj.id,
            method=ContactMethod(obj.method),
            value=obj.value,
            label=obj.label,
            order=obj.order,
        )
