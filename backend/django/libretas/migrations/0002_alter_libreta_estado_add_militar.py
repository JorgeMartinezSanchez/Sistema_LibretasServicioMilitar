import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("libretas", "0001_initial"),
        ("personas", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="libreta",
            name="estado",
            field=models.CharField(
                choices=[
                    ("registrado", "Registrado"),
                    ("enviado", "Enviado"),
                    ("recibido", "Recibido"),
                    ("devuelto_para_correccion", "Devuelto para corrección"),
                    ("revisado", "Revisado"),
                    ("entregado", "Entregado"),
                    ("por_revertir", "Por revertir"),
                    ("revertido", "Revertido"),
                ],
                default="registrado",
                max_length=100,
            ),
        ),
        migrations.AddField(
            model_name="libreta",
            name="militar",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                to="personas.militar",
            ),
        ),
    ]
