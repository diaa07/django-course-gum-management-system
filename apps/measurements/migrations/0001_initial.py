# BodyMeasurement moved here from the subscriptions app.
#
# The table already exists: subscriptions.0002_move_bodymeasurement_to_measurements
# renamed subscriptions_bodymeasurement to measurements_bodymeasurement.
# This migration only registers the model in the measurements app state
# (no database operations), then moves the existing content type so that
# its permissions keep pointing to the same model.

import django.core.validators
import django.db.models.deletion
from decimal import Decimal
from django.conf import settings
from django.db import migrations, models


def content_type_move_forwards(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    db_alias = schema_editor.connection.alias

    if ContentType.objects.using(db_alias).filter(
        app_label='measurements', model='bodymeasurement'
    ).exists():
        return

    ContentType.objects.using(db_alias).filter(
        app_label='subscriptions', model='bodymeasurement'
    ).update(app_label='measurements')


def content_type_move_backwards(apps, schema_editor):
    ContentType = apps.get_model('contenttypes', 'ContentType')
    db_alias = schema_editor.connection.alias

    if ContentType.objects.using(db_alias).filter(
        app_label='subscriptions', model='bodymeasurement'
    ).exists():
        return

    ContentType.objects.using(db_alias).filter(
        app_label='measurements', model='bodymeasurement'
    ).update(app_label='subscriptions')


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('contenttypes', '0002_remove_content_type_name'),
        ('subscriptions', '0002_move_bodymeasurement_to_measurements'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name='BodyMeasurement',
                    fields=[
                        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                        ('created_at', models.DateTimeField(auto_now_add=True)),
                        ('updated_at', models.DateTimeField(auto_now=True)),
                        ('height', models.DecimalField(decimal_places=2, max_digits=5, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('weight', models.DecimalField(decimal_places=2, max_digits=5, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('chest', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('waist', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('arm', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('thigh', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('muscle_mass', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
                        ('body_fat_percentage', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, validators=[django.core.validators.MinValueValidator(Decimal('0.00')), django.core.validators.MaxValueValidator(Decimal('100.00'))])),
                        ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='%(app_label)s_%(class)s_created_by', to=settings.AUTH_USER_MODEL)),
                        ('updated_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='%(app_label)s_%(class)s_updated_by', to=settings.AUTH_USER_MODEL)),
                        ('subscription', models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name='body_measurement', to='subscriptions.subscription')),
                    ],
                    options={
                        'constraints': [
                            models.CheckConstraint(condition=models.Q(('height__gt', 0), ('weight__gt', 0)), name='measurement_positive_height_weight'),
                            models.CheckConstraint(condition=models.Q(('arm__gt', 0), ('chest__gt', 0), ('muscle_mass__gt', 0), ('thigh__gt', 0), ('waist__gt', 0)), name='measurement_positive_optional_values'),
                            models.CheckConstraint(condition=models.Q(('body_fat_percentage__gte', 0), ('body_fat_percentage__lte', 100)), name='measurement_valid_body_fat_percentage'),
                        ],
                    },
                ),
            ],
        ),
        migrations.RunPython(
            content_type_move_forwards,
            content_type_move_backwards,
        ),
    ]
