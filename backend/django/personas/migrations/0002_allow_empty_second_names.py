from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("personas", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="militar",
            name="segundo_nombre",
            field=models.CharField(blank=True, max_length=50),
        ),
        migrations.AlterField(
            model_name="solicitante",
            name="segundo_nombre",
            field=models.CharField(blank=True, max_length=50),
        ),
    ]
