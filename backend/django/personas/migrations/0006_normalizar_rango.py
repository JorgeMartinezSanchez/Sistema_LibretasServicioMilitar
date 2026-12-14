from django.db import migrations, models
import django.db.models.deletion


def _copiar_rangos_a_catalogo(apps, schema_editor):
    alias = schema_editor.connection.alias
    Militar = apps.get_model("personas", "Militar")
    Rango = apps.get_model("personas", "Rango")

    nombres = (
        Militar.objects.using(alias)
        .order_by("rango")
        .values_list("rango", flat=True)
        .distinct()
    )
    for nombre in nombres.iterator(chunk_size=1000):
        Rango.objects.using(alias).get_or_create(nombre=nombre)

    rangos = dict(Rango.objects.using(alias).values_list("nombre", "id"))
    lote = []
    for militar in Militar.objects.using(alias).only("id", "rango_ref_id", "rango").iterator(chunk_size=2000):
        militar.rango_ref_id = rangos[militar.rango]
        lote.append(militar)
        if len(lote) == 2000:
            Militar.objects.using(alias).bulk_update(lote, ["rango_ref"], batch_size=2000)
            lote.clear()
    if lote:
        Militar.objects.using(alias).bulk_update(lote, ["rango_ref"], batch_size=2000)


def _restaurar_rangos_texto(apps, schema_editor):
    alias = schema_editor.connection.alias
    Militar = apps.get_model("personas", "Militar")
    lote = []
    for militar in Militar.objects.using(alias).select_related("rango_ref").iterator(chunk_size=2000):
        militar.rango = militar.rango_ref.nombre
        lote.append(militar)
        if len(lote) == 2000:
            Militar.objects.using(alias).bulk_update(lote, ["rango"], batch_size=2000)
            lote.clear()
    if lote:
        Militar.objects.using(alias).bulk_update(lote, ["rango"], batch_size=2000)


class Migration(migrations.Migration):
    dependencies = [("personas", "0005_normalizar_persona")]

    operations = [
        migrations.CreateModel(
            name="Rango",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nombre", models.CharField(blank=False, max_length=50, null=False, unique=True)),
            ],
            options={
                "verbose_name": "Rango",
                "verbose_name_plural": "Rangos",
                "db_table": 'content"."rango',
            },
        ),
        migrations.AddField(
            model_name="militar",
            name="rango_ref",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="militares",
                to="personas.rango",
            ),
        ),
        migrations.RunPython(_copiar_rangos_a_catalogo, _restaurar_rangos_texto),
        migrations.RemoveField(model_name="militar", name="rango"),
        migrations.RenameField(model_name="militar", old_name="rango_ref", new_name="rango"),
        migrations.AlterField(
            model_name="militar",
            name="rango",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="militares",
                to="personas.rango",
            ),
        ),
    ]
