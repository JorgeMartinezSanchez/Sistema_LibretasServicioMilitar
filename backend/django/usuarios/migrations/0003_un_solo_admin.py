from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    dependencies = [("usuarios", "0002_usuario_militar")]

    operations = [
        migrations.AddConstraint(
            model_name="usuario",
            constraint=models.UniqueConstraint(
                fields=("role",),
                condition=Q(role="ADMIN"),
                name="un_solo_usuario_admin",
            ),
        ),
    ]
