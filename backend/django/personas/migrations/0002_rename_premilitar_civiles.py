from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("personas", "0001_initial"),
    ]

    operations = [
        migrations.RenameModel(old_name="Premilitar", new_name="Civiles"),
    ]
