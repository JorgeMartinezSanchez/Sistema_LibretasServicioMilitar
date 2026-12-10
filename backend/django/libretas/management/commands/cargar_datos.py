"""
Carga data.sql (civiles, militar y libreta, 100 000 filas cada una) en el
esquema "content", después de `migrate`.

data.sql es un volcado para psql (usa `\\set` y `COPY ... FROM stdin`), que
no se puede pasar tal cual a cursor.execute(). Este comando lo interpreta:
las sentencias SQL normales se ejecutan y cada bloque COPY se envía con
psycopg `cursor.copy()`. Así el contenedor de Django no necesita psql.

Si content.libreta ya tiene filas no hace nada (salvo --forzar), para que
reiniciar el contenedor no vuelva a cargar todo.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from libretas.models import Libreta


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
    help = "Carga data.sql en content.civiles/militar/libreta si están vacías."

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
                    with cur.copy(sentencia) as copy:
                        copy.write(datos)
                    self.stdout.write(f"  {sentencia.split('(')[0].strip()}: {datos.count(chr(10))} filas")
                else:
                    # BEGIN/COMMIT del archivo se quitan: ya estamos en una transacción.
                    texto = bloque[1]
                    for palabra in ("BEGIN;", "COMMIT;"):
                        texto = "\n".join(l for l in texto.splitlines() if l.strip().upper() != palabra)
                    if texto.strip():
                        cur.execute(texto)
        self.stdout.write(self.style.SUCCESS("Datos de prueba cargados."))
