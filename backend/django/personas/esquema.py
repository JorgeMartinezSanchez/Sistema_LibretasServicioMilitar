"""
Las tablas de negocio (civiles, militar, libreta) viven en el esquema
PostgreSQL "content"; las de Django (usuarios, auditoría, sesiones...) en "public".

Django no tiene opción de esquema, así que se usa el truco de db_table
'content"."civiles' (Django lo cita como "content"."civiles").
SQLite no tiene esquemas: ahí la tabla se llama content_civiles, para que
`python manage.py test` siga funcionando sin Docker.

Se usa tanto en los modelos como en las migraciones, así ambos coinciden.
"""
from django.conf import settings

ESQUEMA = "content"


def es_postgres():
    return "postgresql" in settings.DATABASES["default"]["ENGINE"]


def tabla_content(nombre):
    if es_postgres():
        return f'{ESQUEMA}"."{nombre}'
    return f"{ESQUEMA}_{nombre}"
