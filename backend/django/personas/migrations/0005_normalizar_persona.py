from django.db import migrations, models
import django.db.models.deletion


def _crear_personas(apps, schema_editor):
    alias = schema_editor.connection.alias
    Militar = apps.get_model("personas", "Militar")
    Solicitante = apps.get_model("personas", "Solicitante")
    Persona = apps.get_model("personas", "Persona")

    def crear_desde(queryset, tipo):
        lote = []
        for fila in queryset.iterator(chunk_size=2000):
            entidad_id, primero, segundo, paterno, materno = fila
            datos = {
                "primer_nombre": primero,
                "segundo_nombre": segundo,
                "apellido_paterno": paterno,
                "apellido_materno": materno,
            }
            datos["militar_id" if tipo == "militar" else "solicitante_id"] = entidad_id
            lote.append(Persona(**datos))
            if len(lote) == 2000:
                Persona.objects.using(alias).bulk_create(lote, batch_size=2000)
                lote.clear()
        if lote:
            Persona.objects.using(alias).bulk_create(lote, batch_size=2000)

    crear_desde(
        Solicitante.objects.using(alias).order_by("id").values_list(
            "id", "primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno"
        ),
        "solicitante",
    )
    crear_desde(
        Militar.objects.using(alias).order_by("id").values_list(
            "id", "primer_nombre", "segundo_nombre", "apellido_paterno", "apellido_materno"
        ),
        "militar",
    )


def _restaurar_nombres(apps, schema_editor):
    alias = schema_editor.connection.alias
    Militar = apps.get_model("personas", "Militar")
    Solicitante = apps.get_model("personas", "Solicitante")
    Persona = apps.get_model("personas", "Persona")
    for persona in Persona.objects.using(alias).filter(militar__isnull=False).iterator(chunk_size=2000):
        Militar.objects.using(alias).filter(pk=persona.militar_id).update(
            primer_nombre=persona.primer_nombre,
            segundo_nombre=persona.segundo_nombre,
            apellido_paterno=persona.apellido_paterno,
            apellido_materno=persona.apellido_materno,
        )
    for persona in Persona.objects.using(alias).filter(solicitante__isnull=False).iterator(chunk_size=2000):
        Solicitante.objects.using(alias).filter(pk=persona.solicitante_id).update(
            primer_nombre=persona.primer_nombre,
            segundo_nombre=persona.segundo_nombre,
            apellido_paterno=persona.apellido_paterno,
            apellido_materno=persona.apellido_materno,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("personas", "0004_alter_grupo_nombre"),
        ("libretas", "0005_solicitante_one_to_one"),
    ]

    operations = [
        migrations.CreateModel(
            name="Persona",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("primer_nombre", models.CharField(blank=False, max_length=50, null=False)),
                ("segundo_nombre", models.CharField(blank=True, max_length=50, null=False)),
                ("apellido_paterno", models.CharField(blank=False, max_length=50, null=False)),
                ("apellido_materno", models.CharField(blank=False, max_length=50, null=False)),
                (
                    "militar",
                    models.OneToOneField(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="persona",
                        to="personas.militar",
                    ),
                ),
                (
                    "solicitante",
                    models.OneToOneField(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="persona",
                        to="personas.solicitante",
                    ),
                ),
            ],
            options={
                "verbose_name": "Persona",
                "verbose_name_plural": "Personas",
                "db_table": 'content"."persona',
                "constraints": [
                    models.CheckConstraint(
                        condition=(
                            models.Q(solicitante__isnull=False)
                            | models.Q(militar__isnull=False)
                        ),
                        name="persona_asociada_a_solicitante_o_militar",
                    ),
                ],
            },
        ),
        migrations.RunPython(_crear_personas, _restaurar_nombres),
        migrations.RemoveField(model_name="militar", name="primer_nombre"),
        migrations.RemoveField(model_name="militar", name="segundo_nombre"),
        migrations.RemoveField(model_name="militar", name="apellido_paterno"),
        migrations.RemoveField(model_name="militar", name="apellido_materno"),
        migrations.RemoveField(model_name="solicitante", name="primer_nombre"),
        migrations.RemoveField(model_name="solicitante", name="segundo_nombre"),
        migrations.RemoveField(model_name="solicitante", name="apellido_paterno"),
        migrations.RemoveField(model_name="solicitante", name="apellido_materno"),
    ]
