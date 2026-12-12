from django.db import migrations, models
import django.db.models.deletion


def asignar_militar_a_libretas_existentes(apps, schema_editor):
    """Distribute existing seed libretas across every military record."""
    Libreta = apps.get_model("libretas", "Libreta")
    Militar = apps.get_model("personas", "Militar")
    alias = schema_editor.connection.alias
    militar_ids = list(Militar.objects.using(alias).order_by("id").values_list("id", flat=True))
    libretas = Libreta.objects.using(alias)
    if not libretas.exists():
        return

    if not militar_ids:
        raise RuntimeError(
            "Hay libretas, pero no hay militares para completar la relación obligatoria."
        )

    relacionados = set(
        libretas.exclude(militar_id__isnull=True).values_list("militar_id", flat=True).distinct()
    )
    militares_sin_libreta = [militar_id for militar_id in militar_ids if militar_id not in relacionados]
    pendientes = libretas.filter(militar_id__isnull=True).order_by("id")
    if pendientes.count() < len(militares_sin_libreta):
        raise RuntimeError(
            "No hay suficientes libretas sin militar para relacionar al menos una con cada militar."
        )

    batch = []
    for index, libreta in enumerate(pendientes.iterator(chunk_size=1000)):
        if index < len(militares_sin_libreta):
            libreta.militar_id = militares_sin_libreta[index]
        else:
            libreta.militar_id = militar_ids[(index - len(militares_sin_libreta)) % len(militar_ids)]
        batch.append(libreta)
        if len(batch) == 1000:
            Libreta.objects.using(alias).bulk_update(batch, ["militar"], batch_size=1000)
            batch.clear()
    if batch:
        Libreta.objects.using(alias).bulk_update(batch, ["militar"], batch_size=1000)


class Migration(migrations.Migration):
    dependencies = [
        ("libretas", "0002_alter_libreta_estado_add_militar"),
    ]

    operations = [
        migrations.RunPython(
            asignar_militar_a_libretas_existentes,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="libreta",
            name="militar",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="libretas",
                to="personas.militar",
            ),
        ),
    ]
