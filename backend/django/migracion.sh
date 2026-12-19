#!/bin/sh
# Entrypoint de la imagen de PRODUCCIÓN de Django: prepara la base, recolecta
# los estáticos y luego ejecuta el CMD (Gunicorn).
set -e

echo "==> Esperando a PostgreSQL en ${POSTGRES_HOST:-db}:5432..."
python init_scripts/schema_conn_creation.py

echo "==> Aplicando migraciones (crea content.civiles/militar/libreta y las tablas de Django)..."
python manage.py migrate --noinput

echo "==> Recolectando archivos estáticos..."
python manage.py collectstatic --noinput

echo "==> Asegurando el superusuario inicial..."
if ! python manage.py init_superuser; then
    echo "==> AVISO: no se pudo inicializar el superusuario (faltan datos iniciales en content.militar)." >&2
    echo "    Django arrancará igualmente; carga/inicializa los datos y vuelve a ejecutar init_superuser." >&2
fi

exec "$@"
