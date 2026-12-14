"""
Carga data.sql (civiles, militar y libreta, 100 000 filas cada una) en el
esquema "content", después de `migrate`.

data.sql es un volcado para psql (usa `\\set` y `COPY ... FROM stdin`), que
no se puede pasar tal cual a cursor.execute(). Este comando lo interpreta:
las sentencias SQL normales se ejecutan y cada bloque COPY se envía con
psycopg `cursor.copy()`. Así el contenedor de Django no necesita psql.

Si content.libreta ya tiene filas no hace nada (salvo --forzar), para que
reiniciar el contenedor no vuelva a cargar todo.

El TRUNCATE ... CASCADE de data.sql no se ejecuta tal cual: el CASCADE
también vaciaría usuarios_usuario (FK a content.militar) y con él todas las
cuentas. En su lugar se desvinculan los usuarios (militar_id = NULL), se
borran las tablas de contenido en orden de dependencias y se reinician sus
secuencias; al iniciar, `init_superuser` vuelve a vincular el superusuario.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from libretas.models import Libreta, TipoLibreta
from personas.models import Grupo, Solicitante, Militar, Persona, Rango
from usuarios.models import Usuario


def vaciar_content(cur):
    """Equivale al TRUNCATE de data.sql pero sin borrar usuarios."""
    Usuario.objects.filter(militar__isnull=False).update(militar=None)
    for modelo in (Libreta, Persona, Solicitante, TipoLibreta, Militar, Rango, Grupo):
        tabla = connection.ops.quote_name(modelo._meta.db_table)
        cur.execute(f"DELETE FROM {tabla}")
        cur.execute(f"SELECT setval(pg_get_serial_sequence('{tabla}', 'id'), 1, false)")


def sincronizar_secuencias(cur):
    """COPY con IDs explícitos no avanza las secuencias de PostgreSQL."""
    for modelo in (Libreta, Persona, Solicitante, TipoLibreta, Militar, Rango, Grupo):
        tabla = connection.ops.quote_name(modelo._meta.db_table)
        cur.execute(
            f"SELECT setval(pg_get_serial_sequence('{tabla}', 'id'), "
            f"COALESCE(MAX(id), 1), COUNT(*) > 0) FROM {tabla}"
        )


def leer_bloques(ruta):
    """Devuelve ("sql", texto) o ("copy", sentencia, datos) en orden."""
    sql, copy, datos = [], None, []
    with open(ruta, encoding="utf-8") as f:
        for linea in f:
            if copy is not None:
                if linea.rstrip("\n") == "\\.":
                    yield ("copy", copy, "".join(datos))
                    copy, datos = None, []
                else:
                    datos.append(linea)
                continue
            limpia = linea.strip()
            if not limpia or limpia.startswith("--") or limpia.startswith("\\"):
                continue  # comentarios y comandos de psql (\set ...)
            if limpia.upper().startswith("COPY ") and limpia.upper().endswith("FROM STDIN;"):
                if sql:
                    yield ("sql", "\n".join(sql))
                    sql = []
                copy = limpia.rstrip(";")
                continue
            sql.append(linea.rstrip("\n"))
    if copy is not None:
        raise CommandError(f"Bloque COPY sin terminar en {ruta}: {copy}")
    if sql:
        yield ("sql", "\n".join(sql))


class Command(BaseCommand):
    help = "Carga data.sql en las tablas content si content.libreta está vacía."

    def add_arguments(self, parser):
        parser.add_argument("--archivo", default=str(Path(settings.BASE_DIR) / "data.sql"))
        parser.add_argument("--forzar", action="store_true", help="Cargar aunque ya haya datos (data.sql hace TRUNCATE).")

    def handle(self, *args, archivo, forzar, **options):
        if connection.vendor != "postgresql":
            raise CommandError("cargar_datos necesita PostgreSQL (DATABASE_URL).")
        if not forzar and Libreta.objects.exists():
            self.stdout.write("content.libreta ya tiene datos, se omite la carga.")
            return
        if not Path(archivo).exists():
            raise CommandError(f"No existe {archivo}")

        self.stdout.write(f"Cargando {archivo} ...")
        with transaction.atomic(), connection.cursor() as cursor:
            cur = cursor.cursor  # cursor psycopg real (para COPY)
            for bloque in leer_bloques(archivo):
                if bloque[0] == "copy":
                    _, sentencia, datos = bloque
                    if sentencia.startswith("COPY content.libreta "):
                        columnas = sentencia.split("(", 1)[1].split(")", 1)[0]
                        if "militar_id" not in {col.strip() for col in columnas.split(",")}:
                            raise CommandError(
                                "El COPY de content.libreta debe incluir la columna militar_id."
                            )
                    if sentencia.startswith("COPY content.solicitante "):
                        columnas = sentencia.split("(", 1)[1].split(")", 1)[0]
                        if "grupo_id" not in {col.strip() for col in columnas.split(",")}:
                            raise CommandError(
                                "El COPY de content.solicitante debe incluir la columna grupo_id."
                            )
                    if sentencia.startswith("COPY content.persona "):
                        columnas = sentencia.split("(", 1)[1].split(")", 1)[0]
                        requeridas = {"solicitante_id", "militar_id"}
                        if not requeridas.issubset({col.strip() for col in columnas.split(",")}):
                            raise CommandError(
                                "El COPY de content.persona debe incluir solicitante_id y militar_id."
                            )
                    if sentencia.startswith("COPY content.militar "):
                        columnas = sentencia.split("(", 1)[1].split(")", 1)[0]
                        if "rango_id" not in {col.strip() for col in columnas.split(",")}:
                            raise CommandError("El COPY de content.militar debe incluir la columna rango_id.")
                    if sentencia.startswith("COPY content.rango "):
                        columnas = sentencia.split("(", 1)[1].split(")", 1)[0]
                        if "nombre" not in {col.strip() for col in columnas.split(",")}:
                            raise CommandError("El COPY de content.rango debe incluir la columna nombre.")
                    with cur.copy(sentencia) as copy:
                        copy.write(datos)
                    self.stdout.write(f"  {sentencia.split('(')[0].strip()}: {datos.count(chr(10))} filas")
                else:
                    # BEGIN/COMMIT del archivo se quitan: ya estamos en una transacción.
                    texto = bloque[1]
                    for palabra in ("BEGIN;", "COMMIT;"):
                        texto = "\n".join(l for l in texto.splitlines() if l.strip().upper() != palabra)
                    lineas = []
                    for l in texto.splitlines():
                        if l.strip().upper().startswith("TRUNCATE "):
                            vaciar_content(cur)
                        else:
                            lineas.append(l)
                    texto = "\n".join(lineas)
                    if texto.strip():
                        cur.execute(texto)
            if Militar.objects.filter(libretas__isnull=True).exists():
                raise CommandError(
                    "El data.sql debe asignar al menos una libreta a cada militar."
                )
            if Grupo.objects.filter(solicitantes__isnull=True).exists():
                raise CommandError(
                    "El data.sql debe asignar al menos un solicitante a cada grupo."
                )
            if Militar.objects.filter(persona__isnull=True).exists():
                raise CommandError("El data.sql debe asociar cada militar con una persona.")
            if Solicitante.objects.filter(persona__isnull=True).exists():
                raise CommandError("El data.sql debe asociar cada solicitante con una persona.")
            sincronizar_secuencias(cur)
        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados."))
