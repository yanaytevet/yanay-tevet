from typing import TYPE_CHECKING

from django.db import models
from django.db.models import Manager

from apartment_hunt.enums.currency import Currency
from apartment_hunt.enums.project_app import ProjectApp
from apartment_hunt.enums.project_status import ProjectStatus
from users.models import User

if TYPE_CHECKING:
    from apartment_hunt.models.project_membership import ProjectMembership
    from apartment_hunt.models.apartment import Apartment
    from apartment_hunt.models.renter import Renter


class HousingProject(models.Model):
    if TYPE_CHECKING:
        id: int
        owner_id: int
        memberships: Manager['ProjectMembership']
        apartments: Manager['Apartment']
        renters: Manager['Renter']

    list_display = ['id', 'name', 'owner', 'app', 'currency', 'status', 'updated_at']
    list_filter = ['app', 'currency', 'status']
    raw_id_fields = ['owner']

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_housing_projects')
    app: ProjectApp = models.CharField(
        max_length=32,
        choices=ProjectApp.choices(),
        default=ProjectApp.APARTMENT_HUNT,
        blank=True,
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    initial_asked_rent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status: ProjectStatus = models.CharField(
        max_length=16,
        choices=ProjectStatus.choices(),
        default=ProjectStatus.ACTIVE,
        blank=True,
    )
    currency: Currency = models.CharField(
        max_length=8,
        choices=Currency.choices(),
        default=Currency.NIS,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # The table keeps the model's first name.
        db_table = 'apartment_hunt_rentalproject'
        ordering = ['-updated_at']

    def __str__(self) -> str:
        return f'HousingProject({self.id}) - {self.name}'

    async def get_owner(self) -> User | None:
        return await User.objects.filter(id=self.owner_id).afirst()
