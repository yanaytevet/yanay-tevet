import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """Renames the code's words to GLOSSARY.md's. Tables and columns keep their names, so nothing in the
    database changes and the previous version can keep serving while this runs."""

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('apartment_hunt', '0007_remove_unitbooking_unit_and_more'),
    ]

    operations = [
        migrations.AlterModelTable(name='rentalproject', table='apartment_hunt_rentalproject'),
        migrations.AlterModelTable(name='apartmentprospect', table='apartment_hunt_apartmentprospect'),
        migrations.AlterModelTable(name='renterprospect', table='apartment_hunt_renterprospect'),
        migrations.AlterModelTable(name='prospectcontact', table='apartment_hunt_prospectcontact'),
        migrations.RenameModel(old_name='RentalProject', new_name='HousingProject'),
        migrations.RenameModel(old_name='ApartmentProspect', new_name='Apartment'),
        migrations.RenameModel(old_name='RenterProspect', new_name='Renter'),
        migrations.RenameModel(old_name='ProspectContact', new_name='ApartmentContact'),
        migrations.AlterField(
            model_name='apartmentcontact',
            name='prospect',
            field=models.ForeignKey(db_column='prospect_id', on_delete=django.db.models.deletion.CASCADE, related_name='contacts', to='apartment_hunt.apartment'),
        ),
        migrations.AlterField(
            model_name='apartmentimage',
            name='prospect',
            field=models.ForeignKey(db_column='prospect_id', on_delete=django.db.models.deletion.CASCADE, related_name='images', to='apartment_hunt.apartment'),
        ),
        migrations.RenameField(model_name='apartmentcontact', old_name='prospect', new_name='apartment'),
        migrations.RenameField(model_name='apartmentimage', old_name='prospect', new_name='apartment'),
        migrations.AlterField(
            model_name='housingproject',
            name='owner',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='owned_housing_projects', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='apartment',
            name='project',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='apartments', to='apartment_hunt.housingproject'),
        ),
        migrations.AlterField(
            model_name='apartment',
            name='created_by',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_apartments', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='renter',
            name='project',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='renters', to='apartment_hunt.housingproject'),
        ),
        migrations.AlterField(
            model_name='renter',
            name='created_by',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_renters', to=settings.AUTH_USER_MODEL),
        ),
    ]
