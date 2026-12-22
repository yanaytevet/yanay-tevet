import django.db.models.deletion
import special_dates.enums.calendar_role
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """Renames the code's words to GLOSSARY.md's. Tables and columns keep their names, so nothing in the
    database changes and the previous version can keep serving while this runs."""

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('special_dates', '0004_remove_specialdate_special_dat_owner_i_667675_idx_and_more'),
    ]

    operations = [
        migrations.AlterModelTable(name='specialdate', table='special_dates_specialdate'),
        migrations.AlterModelTable(name='specialdatecalendar', table='special_dates_specialdatecalendar'),
        migrations.AlterModelTable(name='specialdatecalendarmembership', table='special_dates_specialdatecalendarmembership'),
        migrations.RenameModel(old_name='SpecialDate', new_name='Event'),
        migrations.RenameModel(old_name='SpecialDateCalendar', new_name='Calendar'),
        migrations.RenameModel(old_name='SpecialDateCalendarMembership', new_name='CalendarMembership'),
        migrations.AlterField(
            model_name='calendar',
            name='owner',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='owned_calendars', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='calendarmembership',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='calendar_memberships', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='event',
            name='calendar',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='events', to='special_dates.calendar'),
        ),
        migrations.AlterField(
            model_name='event',
            name='created_by',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_events', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='calendarmembership',
            name='role',
            field=models.CharField(choices=[('owner', 'owner'), ('editor', 'editor')], default=special_dates.enums.calendar_role.CalendarRole['COLLABORATOR'], max_length=16),
        ),
    ]
