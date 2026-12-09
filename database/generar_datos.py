#!/usr/bin/env python3
"""
Generador reproducible de datos de prueba (requisito 5 del proyecto).

Produce un script SQL que carga, con COPY (carga masiva), al menos 100 000
filas en cada tabla de dominio:

    content.civiles   (premilitares)      100 000 por defecto
    content.militar   (personal militar)  100 000 por defecto
    content.libreta                       100 000 por defecto (1 por civil)

Solo usa la biblioteca estándar de Python, así que no hay que instalar nada.
La semilla es fija: con los mismos parámetros siempre salen los mismos datos.

Uso (un solo comando, desde la raíz del repo):

    python database/generar_datos.py | psql "$DATABASE_URL"

o con el script envoltorio, que además crea el esquema si no existe:

    ./database/cargar_datos.sh

Opciones útiles:

    --filas N          filas por tabla (mínimo 100 000 para la rúbrica)
    --semilla N        cambia la semilla (por defecto 2026)
    --destino django   usa las tablas que crean las migraciones de Django
                       (personas_civiles, personas_militar, libretas_libreta)
                       en vez del esquema "content" de schema.ddl
    -o archivo.sql     escribe a un archivo en vez de a la salida estándar

Los catálogos fijos (estados de la libreta, rangos, grupos sanguíneos) no
son tablas: son listas cerradas definidas por el dominio, por eso no llevan
100 000 filas (ver la justificación en database/README.md).
"""

from __future__ import annotations

import argparse
import datetime as dt
import random
import sys
from bisect import bisect
from itertools import accumulate

# ---------------------------------------------------------------------------
# Catálogos (realistas para Bolivia)
# ---------------------------------------------------------------------------

NOMBRES_H = [
    "Juan", "José", "Luis", "Carlos", "Jorge", "Miguel", "Mario", "Pedro",
    "Fernando", "Daniel", "David", "Marco", "Álvaro", "Diego", "Rodrigo",
    "Javier", "Sergio", "Andrés", "Alejandro", "Gabriel", "Ricardo", "Raúl",
    "Víctor", "Freddy", "Wilson", "Edwin", "Limbert", "Wilmer", "Rubén",
    "Ronald", "Franz", "Iván", "Hugo", "Óscar", "René", "Rolando", "Germán",
    "Eduardo", "Cristian", "Kevin", "Brayan", "Jhonny", "Jhonatan", "Elvis",
    "Nelson", "Henry", "Gonzalo", "Mauricio", "Pablo", "Santiago", "Mateo",
    "Sebastián", "Adrián", "Fabricio", "Gustavo", "Ramiro", "Efraín", "Teodoro",
    "Alberto", "Antonio", "Ángel", "Samuel", "Ismael", "Abel", "Marcelo",
    "Ariel", "Joel", "Rafael", "Erick", "Saúl", "Nicolás", "Esteban",
]
NOMBRES_M = [
    "María", "Ana", "Rosa", "Carmen", "Juana", "Lucía", "Patricia", "Silvia",
    "Sandra", "Gabriela", "Daniela", "Andrea", "Mónica", "Paola", "Carla",
    "Verónica", "Claudia", "Lourdes", "Ximena", "Wendy", "Mariela", "Roxana",
    "Jhovana", "Fabiola", "Nayeli", "Camila", "Valeria", "Fernanda", "Alejandra",
    "Elizabeth", "Isabel", "Beatriz", "Noemí", "Ruth", "Sonia", "Miriam",
]
APELLIDOS = [
    # Quechua / aymara (muy frecuentes en Bolivia)
    "Mamani", "Quispe", "Condori", "Choque", "Huanca", "Ticona", "Apaza",
    "Limachi", "Copa", "Calle", "Chura", "Colque", "Poma", "Yupanqui", "Cusi",
    "Huarachi", "Laura", "Nina", "Paco", "Tola", "Ajata", "Callisaya",
    "Machaca", "Alanoca", "Quisbert", "Cruz", "Coaquira", "Villca", "Chambi",
    "Mendoza", "Vargas", "Flores", "Gutiérrez", "Rodríguez", "Fernández",
    "López", "Pérez", "García", "Martínez", "Sánchez", "Rojas", "Torrez",
    "Gonzales", "Ramírez", "Romero", "Suárez", "Salazar", "Aguilar", "Castro",
    "Morales", "Ortiz", "Rivera", "Medina", "Herrera", "Arce", "Guzmán",
    "Montaño", "Vásquez", "Espinoza", "Rocha", "Cardozo", "Zeballos",
    "Saavedra", "Soliz", "Paredes", "Velasco", "Antezana", "Camacho",
    "Justiniano", "Añez", "Peña", "Cuéllar", "Ribera", "Vaca",
    "Terrazas", "Villarroel", "Arancibia", "Siles", "Iriarte", "Patiño",
]
# Apellidos frecuentes con más peso, para que la distribución no sea plana.
PESO_APELLIDOS = [8 if i < 12 else 4 if i < 40 else 2 for i in range(len(APELLIDOS))]

# Grupo sanguíneo en población boliviana: predominio fuerte de O+.
GRUPOS_SANGUINEOS = ["O+", "A+", "B+", "AB+", "O-", "A-", "B-", "AB-"]
PESO_GRUPOS = [72.0, 18.0, 5.5, 1.5, 1.5, 0.9, 0.4, 0.2]

# Rangos del Ejército de Bolivia (de menor a mayor) con un peso que refleja
# quién suele estar a cargo de registrar/entregar libretas.
RANGOS = [
    ("Sargento Inicial", 12), ("Sargento Segundo", 12), ("Sargento Primero", 11),
    ("Suboficial Inicial", 9), ("Suboficial Segundo", 8), ("Suboficial Primero", 6),
    ("Suboficial Mayor", 4), ("Suboficial Maestre", 2),
    ("Subteniente", 10), ("Teniente", 10), ("Capitán", 8), ("Mayor", 4),
    ("Teniente Coronel", 2.5), ("Coronel", 1.2),
    ("General de Brigada", 0.2), ("General de División", 0.08),
    ("General de Ejército", 0.02),
]

# Edad del premilitar (servicio premilitar/militar: 17 a 22 años).
EDADES = [17, 18, 19, 20, 21, 22]
PESO_EDADES = [18, 34, 24, 12, 7, 5]

ESTADOS = ["REG", "ENV", "REC", "DEV", "ENT", "REV", "SOL", "CON"]

FECHA_MIN = dt.date(2020, 1, 1)
FECHA_MAX = dt.date(2026, 11, 30)

PROPORCION_MUJERES = 0.12  # el servicio es mayoritariamente masculino


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

class Elector:
    """random.choices con pesos, pero precalculando los acumulados (más rápido)."""

    def __init__(self, valores, pesos, rnd: random.Random):
        self.valores = list(valores)
        self.acum = list(accumulate(pesos))
        self.total = self.acum[-1]
        self.rnd = rnd

    def __call__(self):
        return self.valores[bisect(self.acum, self.rnd.random() * self.total)]


def esc(texto: str) -> str:
    """Escapa un valor para el formato de texto de COPY."""
    return texto.replace("\\", "\\\\").replace("\t", "\\t").replace("\n", "\\n")


def nombres_persona(rnd, nombre_h, nombre_m, apellido, mujer: bool):
    elegir = nombre_m if mujer else nombre_h
    primero = elegir()
    segundo = elegir()
    while segundo == primero:
        segundo = elegir()
    paterno = apellido()
    materno = apellido()
    return primero, segundo, paterno, materno


def estado_para(rnd: random.Random, antiguedad_dias: int) -> str:
    """
    El estado depende de cuánto tiempo lleva la libreta en trámite, para que
    los datos sean coherentes: las recientes siguen registradas o enviadas y
    las antiguas ya están entregadas o concluidas.
    """
    if antiguedad_dias < 30:
        pesos = [55, 30, 10, 5, 0, 0, 0, 0]
    elif antiguedad_dias < 120:
        pesos = [15, 25, 25, 12, 18, 2, 0, 3]
    elif antiguedad_dias < 365:
        pesos = [3, 7, 12, 6, 42, 4, 2, 24]
    else:
        pesos = [0.5, 1, 2, 1.5, 25, 3, 4, 63]
    return rnd.choices(ESTADOS, pesos)[0]


# ---------------------------------------------------------------------------
# Generación
# ---------------------------------------------------------------------------

def generar(out, filas: int, semilla: int, destino: str) -> None:
    rnd = random.Random(semilla)
    nombre_h = Elector(NOMBRES_H, [1] * len(NOMBRES_H), rnd)
    nombre_m = Elector(NOMBRES_M, [1] * len(NOMBRES_M), rnd)
    apellido = Elector(APELLIDOS, PESO_APELLIDOS, rnd)
    grupo_sang = Elector(GRUPOS_SANGUINEOS, PESO_GRUPOS, rnd)
    rango = Elector([r for r, _ in RANGOS], [p for _, p in RANGOS], rnd)
    edad = Elector(EDADES, PESO_EDADES, rnd)

    if destino == "django":
        t_civ, t_mil, t_lib = "personas_civiles", "personas_militar", "libretas_libreta"
    else:
        t_civ, t_mil, t_lib = "content.civiles", "content.militar", "content.libreta"

    w = out.write
    w("-- Generado por database/generar_datos.py "
      f"(filas={filas}, semilla={semilla}, destino={destino}). No editar a mano.\n")
    w("\\set ON_ERROR_STOP on\n")
    w("BEGIN;\n")
    w(f"TRUNCATE {t_lib}, {t_civ}, {t_mil} RESTART IDENTITY CASCADE;\n\n")

    # --- civiles -----------------------------------------------------------
    w(f"COPY {t_civ} (id, primer_nombre, segundo_nombre, apellido_paterno, "
      "apellido_materno, grupo_sanguineo, estatura, edad, peso) FROM stdin;\n")
    for i in range(1, filas + 1):
        mujer = rnd.random() < PROPORCION_MUJERES
        n1, n2, ap, am = nombres_persona(rnd, nombre_h, nombre_m, apellido, mujer)
        # Estatura (m) y peso (kg) con correlación (IMC entre ~18 y ~30).
        media = 1.57 if mujer else 1.68
        estatura = min(max(rnd.gauss(media, 0.065), 1.45), 1.95)
        imc = min(max(rnd.gauss(22.5, 2.6), 17.5), 31.0)
        peso = round(imc * estatura * estatura, 1)
        w(f"{i}\t{esc(n1)}\t{esc(n2)}\t{esc(ap)}\t{esc(am)}\t{grupo_sang()}\t"
          f"{estatura:.2f}\t{edad()}\t{peso}\n")
    w("\\.\n\n")

    # --- militar -----------------------------------------------------------
    w(f"COPY {t_mil} (id, primer_nombre, segundo_nombre, apellido_paterno, "
      "apellido_materno, rango) FROM stdin;\n")
    for i in range(1, filas + 1):
        mujer = rnd.random() < 0.08
        n1, n2, ap, am = nombres_persona(rnd, nombre_h, nombre_m, apellido, mujer)
        w(f"{i}\t{esc(n1)}\t{esc(n2)}\t{esc(ap)}\t{esc(am)}\t{esc(rango())}\n")
    w("\\.\n\n")

    # --- libreta -----------------------------------------------------------
    # Una libreta por premilitar (orden aleatorio) y un militar responsable
    # elegido al azar entre todos.
    civiles = list(range(1, filas + 1))
    rnd.shuffle(civiles)
    dias_rango = (FECHA_MAX - FECHA_MIN).days
    w(f"COPY {t_lib} (id, fecha_inicio, premilitar_id, estado, militar_id, grupo) FROM stdin;\n")
    for i, civil_id in enumerate(civiles, start=1):
        # Más trámites en años recientes (distribución triangular hacia el final).
        fecha = FECHA_MIN + dt.timedelta(days=int(rnd.triangular(0, dias_rango, dias_rango * 0.75)))
        estado = estado_para(rnd, (FECHA_MAX - fecha).days)
        militar_id = rnd.randint(1, filas)
        # Grupo = contingente: año + A (1er semestre) o B (2do semestre). Ej: 2025B
        grupo = f"{fecha.year}{'A' if fecha.month <= 6 else 'B'}"
        w(f"{i}\t{fecha.isoformat()}\t{civil_id}\t{estado}\t{militar_id}\t{grupo}\n")
    w("\\.\n\n")

    # Las columnas IDENTITY/serial siguen desde el último id cargado.
    for tabla in (t_civ, t_mil, t_lib):
        w(f"DO $$ BEGIN PERFORM setval(pg_get_serial_sequence('{tabla}', 'id'), "
          f"(SELECT MAX(id) FROM {tabla})); END $$;\n")
    w("COMMIT;\n")
    w(f"ANALYZE {t_civ}; ANALYZE {t_mil}; ANALYZE {t_lib};\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--filas", type=int, default=100_000, help="filas por tabla (por defecto 100000)")
    p.add_argument("--semilla", type=int, default=2026, help="semilla del generador (por defecto 2026)")
    p.add_argument("--destino", choices=["content", "django"], default="content",
                   help="tablas destino: esquema content (schema.ddl) o tablas de Django")
    p.add_argument("-o", "--salida", help="archivo .sql de salida (por defecto stdout)")
    a = p.parse_args(argv)
    if a.filas < 100_000:
        print(f"Aviso: {a.filas} filas es menos de lo que pide la rúbrica (100000).", file=sys.stderr)

    if a.salida:
        with open(a.salida, "w", encoding="utf-8", newline="\n") as f:
            generar(f, a.filas, a.semilla, a.destino)
    else:
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        generar(sys.stdout, a.filas, a.semilla, a.destino)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
