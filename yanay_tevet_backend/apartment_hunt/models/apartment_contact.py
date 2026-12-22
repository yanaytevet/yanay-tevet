from typing import TYPE_CHECKING

from django.db import models

from apartment_hunt.enums.contact_method import ContactMethod
from apartment_hunt.models.apartment import Apartment


class ApartmentContact(models.Model):
    if TYPE_CHECKING:
        id: int
        apartment_id: int

    list_display = ['id', 'apartment', 'method', 'value', 'label', 'order']
    list_filter = ['method']
    raw_id_fields = ['apartment']

    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name='contacts', db_column='prospect_id')
    method: ContactMethod = models.CharField(
        max_length=16,
        choices=ContactMethod.choices(),
        default=ContactMethod.OTHER,
        blank=True,
    )
    value = models.CharField(max_length=512, blank=True, default='')
    label = models.CharField(max_length=255, blank=True, default='')
    order = models.PositiveIntegerField(default=0, blank=True)

    class Meta:
        # The table keeps the model's first name.
        db_table = 'apartment_hunt_prospectcontact'
        ordering = ['order', 'id']

    def __str__(self) -> str:
        return f'ApartmentContact({self.id}) - {self.method}: {self.value}'
