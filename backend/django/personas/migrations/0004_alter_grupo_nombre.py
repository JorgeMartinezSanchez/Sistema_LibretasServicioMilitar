from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("personas", "0003_grupo_solicitante_grupo"),
    ]

    operations = [
        migrations.AlterField(
            model_name="grupo",
            name="nombre",
            field=models.CharField(max_length=200),
        ),
    ]
