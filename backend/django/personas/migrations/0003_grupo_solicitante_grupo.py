from django.db import migrations, models
import django.db.models.deletion


def asignar_grupo_desde_libreta(apps, schema_editor):
    Grupo = apps.get_model("personas", "Grupo")
    Solicitante = apps.get_model("personas", "Solicitante")
    Libreta = apps.get_model("libretas", "Libreta")
    alias = schema_editor.connection.alias

    solicitantes = list(Solicitante.objects.using(alias).order_by("id"))
    if not solicitantes:
        return

    grupo_ids = {}
    for nombre in ("A", "B"):
        grupo, _ = Grupo.objects.using(alias).get_or_create(nombre=nombre)
        grupo_ids[nombre] = grupo.pk

    sufijo_por_solicitante = dict(
        Libreta.objects.using(alias).values_list("solicitante_id", "grupo")
    )
    actualizados = []
    for solicitante in solicitantes:
        grupo_libreta = sufijo_por_solicitante.get(solicitante.pk)
        nombre_grupo = grupo_libreta[-1:] if grupo_libreta else None
        if nombre_grupo not in grupo_ids:
            raise RuntimeError(
                f"No se pudo inferir el grupo A/B del solicitante id={solicitante.pk} "
                "desde su libreta."
            )
        solicitante.grupo_id = grupo_ids[nombre_grupo]
        actualizados.append(solicitante)
        if len(actualizados) == 1000:
            Solicitante.objects.using(alias).bulk_update(actualizados, ["grupo"], batch_size=1000)
            actualizados.clear()
    if actualizados:
        Solicitante.objects.using(alias).bulk_update(actualizados, ["grupo"], batch_size=1000)


class Migration(migrations.Migration):
    dependencies = [
        ("personas", "0002_allow_empty_second_names"),
        ("libretas", "0005_solicitante_one_to_one"),
    ]

    operations = [
        migrations.CreateModel(
            name="Grupo",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nombre", models.CharField(blank=False, max_length=200, null=False)),
            ],
            options={
                "verbose_name": "Grupo",
                "verbose_name_plural": "Grupos",
                "db_table": 'content"."grupo',
            },
        ),
        migrations.AddField(
            model_name="solicitante",
            name="grupo",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="solicitantes",
                to="personas.grupo",
            ),
        ),
        migrations.RunPython(
            asignar_grupo_desde_libreta,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="solicitante",
            name="grupo",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="solicitantes",
                to="personas.grupo",
            ),
        ),
    ]
