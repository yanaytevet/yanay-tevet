from django.db import migrations

REMOVED_PERMISSIONS = {'villa_villekulla', 'itinerary_lists'}


def forget_removed_apps(apps, schema_editor):
    """The code can no longer load these values, so none may stay behind."""
    Invitation = apps.get_model('users', 'Invitation')
    Invitation.objects.filter(membership__type='itinerary_list').delete()
    for model in (apps.get_model('users', 'User'), Invitation):
        for object_id, permissions in model.objects.values_list('id', 'permissions'):
            kept = [permission for permission in permissions or [] if permission not in REMOVED_PERMISSIONS]
            if len(kept) != len(permissions or []):
                model.objects.filter(id=object_id).update(permissions=kept)


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0009_more_languages'),
    ]

    operations = [
        migrations.RunPython(forget_removed_apps, migrations.RunPython.noop),
    ]
