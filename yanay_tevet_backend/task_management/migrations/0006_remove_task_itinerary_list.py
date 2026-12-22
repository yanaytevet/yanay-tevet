import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Keeps the column. Production migrates while the previous version still serves, and that version reads
    the column in every task query. A later release can drop it. Only its foreign key goes now, so that the
    Itinerary Lists tables can be dropped."""

    dependencies = [
        ('itinerary_lists', '0002_itinerarytask'),
        ('task_management', '0005_task_links_tags_cancelled'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.AlterField(
                    model_name='task',
                    name='itinerary_list',
                    field=models.ForeignKey(
                        blank=True, null=True, db_constraint=False, on_delete=django.db.models.deletion.SET_NULL,
                        related_name='linked_tasks', to='itinerary_lists.itinerarylist',
                    ),
                ),
            ],
            state_operations=[
                migrations.RemoveField(model_name='task', name='itinerary_list'),
            ],
        ),
    ]
