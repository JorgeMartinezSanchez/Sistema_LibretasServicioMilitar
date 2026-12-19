# Backend Django (backend.dominio.com)

## Correr con Docker (todo el entorno)

```bash
docker compose -f docker-compose.dev.yml up --build   # desde la raíz del repo
```

Levanta PostgreSQL, Django (:8000), Flask (:5000) y las dos apps React
(:5173 y :5174) con recarga automática; ver comentarios en `docker-compose.dev.yml`.

En desarrollo, el contenedor de Django usa `Dockerfile.dev` y su entrypoint
`migracion.dev.sh`: hace `migrate`, `cargar_datos` (carga `data.sql`, solo si
`content.libreta` está vacía), `init_superuser`, `crear_usuarios` y luego
`runserver`.

En producción, `Dockerfile` usa `migracion.sh`: hace `migrate`,
`collectstatic` e `init_superuser`, y luego arranca **Gunicorn** (no
`runserver`).

Configura `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` y
`DJANGO_SUPERUSER_MILITAR_ID` en el `.env` de la raíz. El nombre de usuario
es opcional (`DJANGO_SUPERUSER_USERNAME`; por defecto se usa el correo).
El comando crea un solo superusuario y, en reinicios posteriores, conserva
el superusuario que ya existe.

Las tablas del esquema `content` son de Django (migraciones de `personas` y
`libretas`); los grupos A/B se derivan de la letra final de `Libreta.grupo`.
No hay `schema.ddl`. El nombre de tabla sale de
`personas/esquema.py`: en PostgreSQL `content"."civiles`, en SQLite
`content_civiles` (para que los tests corran sin Docker). Si cambian las
migraciones de esas apps, empezar de cero con
`docker compose -f docker-compose.dev.yml down -v`.

## Correr en local

```bash
cd backend/django
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py cargar_datos            # solo con PostgreSQL: data.sql en content.*
python manage.py init_superuser          # usa las variables DJANGO_SUPERUSER_*
python manage.py generar_auditoria       # 100 000 eventos de auditoría de prueba (--cantidad N)
python manage.py runserver 8000
python manage.py test                    # tests
```

Para que el frontend use este backend, configura `VITE_USE_MOCKS=false` en el
`.env` de la raíz y levanta los servicios con `docker-compose.dev.yml`: Vite
reenvía `/api` a Django y `/flask` a Flask.

El superusuario debe referenciar un registro existente de `content.militar`.
El manager personalizado valida que se proporcione `militar_id` al crearlo.
El `data.sql` incluye `militar_id` aleatorios y cubre todos los militares al
menos una vez. La migración también asigna los registros antiguos sin militar,
preservando las relaciones ya existentes.

## Qué hay

- `usuarios`: `Usuario` propio (`AUTH_USER_MODEL`), se entra con **correo**
  (`USERNAME_FIELD = "email"`) y tiene `role`.
  - Reglas de negocio en `usuarios/reglas.py` (RN-U1…RN-U4) con tests.
  - JWT en cookie httpOnly `access` (`usuarios/authentication.py`); con cookie
    se exige CSRF (`X-CSRFToken`).
- `auditoria`: bitácora `EventoAuditoria` (quién, qué acción, sobre qué
  objeto, cuándo, IP y antes/después en `cambios`). Es solo de escritura.
  - Se registra solo: LOGIN (señal `user_logged_in`), LOGOUT, CREATE de usuario,
    UPDATE y ROLE_CHANGE al editar usuarios. Para libretas, llamar a
    `auditoria.servicio.registrar_cambio_estado_libreta(...)` al cambiar el estado.
  - Toda escritura pasa por `auditoria/servicio.py`; reglas en
    `auditoria/reglas.py` (RN-A1…RN-A7) con tests.
  - `GET /api/audit/` (lista paginada con búsqueda, filtros y orden) y
    `GET /api/metrics/summary/?days=7|30|90`, solo para ADMIN activo.
- Endpoints: `GET /api/auth/csrf/`, `POST /api/auth/login/`,
  `POST /api/auth/logout/`, `GET /api/auth/me/`, `GET|POST /api/users/`,
  `GET|PATCH /api/users/:id/`. Contrato completo en `frontend/docs/admin-panel.md`.

## Variables de entorno

| Variable | Por defecto | Para qué |
|---|---|---|
| `DATABASE_URL` | (vacío = SQLite) | `postgresql://postgres:postgres@db:5432/libretas` en Docker |
| `DJANGO_SECRET_KEY` | clave insegura de desarrollo | obligatorio en producción |
| `DJANGO_DEBUG` | `true` | `false` en producción (cookies `Secure`) |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,django` | `backend.dominio.com` |
| `JWT_SIGNING_KEY` | `DJANGO_SECRET_KEY` | la misma en Flask para validar el token |
| `JWT_ACCESS_HOURS` | `8` | duración de la sesión |
| `JWT_COOKIE_DOMAIN` | (vacío) | `.dominio.com` en producción |
| `DJANGO_CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://localhost:5174` | `https://dominio.com,https://admin.dominio.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | igual que CORS | igual que CORS |

## Pendiente

Login con GitHub/Google. API de libretas (y llamar a la auditoría al cambiar
de estado).
