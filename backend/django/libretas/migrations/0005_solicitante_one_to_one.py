import django.db.models.deletion
from django.db import migrations, models
from django.db.models import Count


def validar_sin_duplicados(apps, schema_editor):
    Libreta = apps.get_model("libretas", "Libreta")
    alias = schema_editor.connection.alias
    duplicado = (
        Libreta.objects.using(alias)
        .values("solicitante_id")
        .annotate(total=Count("id"))
        .filter(total__gt=1)
        .order_by("solicitante_id")
        .values_list("solicitante_id", flat=True)
        .first()
    )
    if duplicado is not None:
        raise RuntimeError(
            f"El solicitante id={duplicado} tiene varias libretas; "
            "corrige esos datos antes de aplicar la relación uno a uno."
        )


class Migration(migrations.Migration):
    dependencies = [
        ("libretas", "0004_allow_empty_numero"),
    ]

    operations = [
        migrations.RunPython(validar_sin_duplicados, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="libreta",
            name="solicitante",
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="libreta",
                to="personas.solicitante",
            ),
        ),
    ]
