from typing import TYPE_CHECKING

from django.db import models

from apartment_hunt.models.apartment import Apartment


class ApartmentImage(models.Model):
    if TYPE_CHECKING:
        id: int
        apartment_id: int

    list_display = ['id', 'apartment', 'image_url', 'order', 'created_at']
    list_filter = []
    raw_id_fields = ['apartment']

    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name='images', db_column='prospect_id')
    image_url = models.CharField(max_length=1024)
    caption = models.CharField(max_length=255, blank=True, default='')
    order = models.PositiveIntegerField(default=0, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self) -> str:
        return f'ApartmentImage({self.id}) - apartment={self.apartment_id}'
