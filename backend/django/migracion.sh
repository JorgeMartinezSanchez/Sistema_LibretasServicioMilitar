set -e

echo "==> Esperando a PostgreSQL en ${POSTGRES_HOST:-db}:5432..."
python init_scripts/schema_conn_creation.py


echo "==> Aplicando migraciones..."
echo " Aplicando migraciones ..."
python manage.py migrate --noinput

echo "==> Verificando dónde quedaron las tablas..."
python manage.py shell -c "
from django.db import connection
with connection.cursor() as c:
    c.execute(\"\"\"
        SELECT schemaname, tablename
        FROM pg_tables
        WHERE tablename IN ('libreta','civiles','militar')
        ORDER BY schemaname, tablename;
    \"\"\")
    for row in c.fetchall():
        print(row)
"

echo "==> Inicializando datos de prueba..."
python manage.py shell < init_scripts/init_data.py

exec "$@"