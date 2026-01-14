from django.db import migrations


def create_admin_user(apps, schema_editor):
    User = apps.get_model("auth", "User")
    User.objects.create_user(
        username="gd",
        password="changeme",
        is_staff=True,
        is_superuser=True,
    )


def create_activity_types(apps, schema_editor):
    ActivityType = apps.get_model("core", "ActivityType")
    ActivityType.objects.bulk_create(
        [
            ActivityType(name="Applied"),
            ActivityType(name="Call"),
            ActivityType(name="Email"),
            ActivityType(name="Hired"),
            ActivityType(name="Interview"),
            ActivityType(name="No Thanks"),
            ActivityType(name="Update"),
        ]
    )


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0001_create_models"),
    ]

    operations = [
        migrations.RunPython(create_admin_user, migrations.RunPython.noop),
        migrations.RunPython(create_activity_types, migrations.RunPython.noop),
    ]
