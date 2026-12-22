from django.db import migrations


def delete_villa_projects(apps, schema_editor):
    RentalProject = apps.get_model('apartment_hunt', 'RentalProject')
    Invitation = apps.get_model('users', 'Invitation')
    projects = RentalProject.objects.filter(app='villa_villekulla')
    Invitation.objects.filter(
        membership__type='rental_project', membership__object_id__in=list(projects.values_list('id', flat=True))
    ).delete()
    projects.delete()


class Migration(migrations.Migration):
    """The tables are dropped in the next migration: Postgres refuses to change a table that the same
    transaction deleted rows from."""

    dependencies = [
        ('apartment_hunt', '0005_unitbooking_booked_for'),
        ('users', '0009_more_languages'),
    ]

    operations = [
        migrations.RunPython(delete_villa_projects, migrations.RunPython.noop),
    ]
