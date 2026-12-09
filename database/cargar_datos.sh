#!/usr/bin/env sh
# Carga los datos de prueba con un solo comando.
#
#   DATABASE_URL=postgresql://usuario:clave@localhost:5432/libretas ./database/cargar_datos.sh
#
# Crea el esquema "content" (schema.ddl) si todavía no existe y luego carga
# 100 000 filas por tabla. Argumentos extra se pasan a generar_datos.py,
# por ejemplo: ./database/cargar_datos.sh --filas 150000
set -eu
DIR="$(cd "$(dirname "$0")" && pwd)"
: "${DATABASE_URL:?Define DATABASE_URL, ej. postgresql://postgres:postgres@localhost:5432/libretas}"
PY="$(command -v python3 || command -v python)"

if [ "$(psql "$DATABASE_URL" -tAc "SELECT to_regclass('content.libreta') IS NOT NULL")" != "t" ]; then
  echo "Creando esquema content..."
  psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -q -f "$DIR/schema.ddl"
fi

echo "Generando y cargando datos..."
"$PY" "$DIR/generar_datos.py" "$@" | psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -q
psql "$DATABASE_URL" -c "SELECT 'civiles' AS tabla, COUNT(*) FROM content.civiles
  UNION ALL SELECT 'militar', COUNT(*) FROM content.militar
  UNION ALL SELECT 'libreta', COUNT(*) FROM content.libreta;"
