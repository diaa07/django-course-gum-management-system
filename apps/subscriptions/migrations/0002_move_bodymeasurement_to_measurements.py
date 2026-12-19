# BodyMeasurement moved to the measurements app.
#
# Database: the existing table is renamed (ALTER TABLE ... RENAME), so all rows,
# the primary key sequence, the OneToOne FK to subscriptions_subscription and the
# check constraints are kept as they are. Nothing is dropped or recreated.
# State: the model is removed from the subscriptions app; measurements.0001_initial
# adds it back to the state of the measurements app without touching the database.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('subscriptions', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.AlterModelTable(
                    name='bodymeasurement',
                    table='measurements_bodymeasurement',
                ),
            ],
            state_operations=[
                migrations.DeleteModel(
                    name='BodyMeasurement',
                ),
            ],
        ),
    ]
