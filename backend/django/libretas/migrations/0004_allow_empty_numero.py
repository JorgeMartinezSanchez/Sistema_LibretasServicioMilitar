from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("libretas", "0003_require_militar"),
    ]

    operations = [
        migrations.AlterField(
            model_name="libreta",
            name="numero",
            field=models.CharField(blank=True, max_length=5),
        ),
    ]
