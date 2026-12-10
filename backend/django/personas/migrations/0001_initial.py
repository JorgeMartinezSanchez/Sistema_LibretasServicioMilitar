# Crea las tablas de negocio directamente en el esquema "content" de PostgreSQL
# (en SQLite: content_civiles / content_militar). Reemplaza a las antiguas
# 0001 (personas_premilitar) + 0002 (rename): hace falta `down -v` una vez.

from django.db import migrations, models

from personas.esquema import ESQUEMA, tabla_content


def crear_esquema(apps, schema_editor):
    if schema_editor.connection.vendor == "postgresql":
        schema_editor.execute(f"CREATE SCHEMA IF NOT EXISTS {ESQUEMA}")


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.RunPython(crear_esquema, migrations.RunPython.noop),
        migrations.CreateModel(
            name="Civiles",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("primer_nombre", models.CharField(max_length=50)),
                ("segundo_nombre", models.CharField(max_length=50)),
                ("apellido_paterno", models.CharField(max_length=50)),
                ("apellido_materno", models.CharField(max_length=50)),
                ("grupo_sanguineo", models.CharField(max_length=5)),
                ("estatura", models.CharField(max_length=10)),
                ("edad", models.IntegerField()),
                ("peso", models.FloatField()),
            ],
            options={
                "verbose_name": "Civil",
                "verbose_name_plural": "Civiles",
                "db_table": tabla_content("civiles"),
            },
        ),
        migrations.CreateModel(
            name="Militar",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("primer_nombre", models.CharField(max_length=50)),
                ("segundo_nombre", models.CharField(max_length=50)),
                ("apellido_paterno", models.CharField(max_length=50)),
                ("apellido_materno", models.CharField(max_length=50)),
                ("rango", models.CharField(max_length=50)),
            ],
            options={
                "verbose_name": "Militar",
                "verbose_name_plural": "Militares",
                "db_table": tabla_content("militar"),
            },
        ),
    ]
