import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    """Renames the code's words to GLOSSARY.md's. Tables and columns keep their names, so nothing in the
    database changes and the previous version can keep serving while this runs."""

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('workout_plan', '0007_seed_exercise_name_translations'),
    ]

    operations = [
        migrations.AlterModelTable(name='workoutsession', table='workout_plan_workoutsession'),
        migrations.RenameModel(old_name='WorkoutSession', new_name='Workout'),
        migrations.AlterField(
            model_name='setlog',
            name='session',
            field=models.ForeignKey(db_column='session_id', on_delete=django.db.models.deletion.CASCADE, related_name='set_logs', to='workout_plan.workout'),
        ),
        migrations.RenameField(model_name='setlog', old_name='session', new_name='workout'),
        migrations.AlterField(
            model_name='workout',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='workouts', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='workout',
            name='plan',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='workouts', to='workout_plan.workoutplan'),
        ),
        migrations.AlterField(
            model_name='workout',
            name='day',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='workouts', to='workout_plan.planday'),
        ),
    ]
