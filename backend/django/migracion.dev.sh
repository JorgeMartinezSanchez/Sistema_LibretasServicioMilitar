#!/bin/sh
# Entrypoint de la imagen de Django: prepara la base y luego ejecuta el CMD
# (por defecto runserver; en docker-compose.dev.yml también runserver).
set -e

echo "==> Esperando a PostgreSQL en ${POSTGRES_HOST:-db}:5432..."
python init_scripts/schema_conn_creation.py

echo "==> Aplicando migraciones (crea content.civiles/militar/libreta y las tablas de Django)..."
python manage.py migrate --noinput

echo "==> Cargando datos de prueba (solo si content.libreta está vacía)..."
python manage.py cargar_datos

echo "==> Asegurando el superusuario inicial..."
python manage.py init_superuser

echo "==> Asegurando una cuenta inicial para cada rol..."
python manage.py crear_usuarios

exec "$@"
