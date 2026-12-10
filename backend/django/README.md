# Backend Django (backend.dominio.com)

## Correr con Docker (todo el entorno)

```bash
docker compose -f docker-compose.dev.yml up --build   # desde la raíz del repo
```

Levanta PostgreSQL, Django (:8000), Flask (:5000) y las dos apps React
(:5173 y :5174) con recarga automática; ver comentarios en `docker-compose.dev.yml`.

Al arrancar, el contenedor de Django (`migracion.sh`) hace, en orden:
`migrate` (crea `content.civiles`, `content.militar`, `content.libreta` y las
tablas de Django en `public`), `cargar_datos` (carga `data.sql`, 100 000 filas
por tabla, solo si `content.libreta` está vacía) y `crear_usuarios`, y
luego `runserver`.

Las tablas del esquema `content` son de Django (migraciones de `personas` y
`libretas`); no hay `schema.ddl`. El nombre de tabla sale de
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
python manage.py crear_usuarios          # una cuenta por rol, vinculada a content.militar (ver abajo)
python manage.py generar_auditoria       # 100 000 eventos de auditoría de prueba (--cantidad N)
python manage.py runserver 8000
python manage.py test                    # tests
```

Para que el frontend use este backend, crea `frontend/.env.local` con
`VITE_USE_MOCKS=false` y levanta `npm run dev` y `npm run dev:admin`: Vite
reenvía `/api` a `localhost:8000`.

## Cuentas iniciales

`crear_usuarios` crea una cuenta por rol. Cada una es un militar real de
`content.militar`: `Usuario.militar` apunta a esa fila y el nombre, apellidos
y correo salen de ella (se toma el militar de menor id con el grado indicado
que no tenga ya usuario). Con el `data.sql` actual (semilla 2026) salen:

| Correo | Contraseña inicial | Rol | Militar |
|---|---|---|---|
| `gabriel.quispe@servicio-militar.bo` | `admin123` | ADMIN | Coronel Gabriel Rolando Quispe Flores (id 81) |
| `santiago.justiniano@servicio-militar.bo` | `super123` | SUPERVISOR | Mayor Santiago Kevin Justiniano Huanca (id 23) |
| `alejandro.rodriguez@servicio-militar.bo` | `regis123` | REGISTRADOR | Sargento Primero Alejandro Marcelo Rodríguez Yupanqui (id 1) |
| `fabiola.machaca@servicio-militar.bo` | `recep123` | RECEPCIONISTA | Suboficial Segundo Fabiola Miriam Machaca Quispe (id 20) |
| `gonzalo.castro@servicio-militar.bo` | `entre123` | ENTREGADOR | Sargento Segundo Gonzalo Cristian Castro Peña (id 8) |

Es idempotente: al reiniciar el contenedor reutiliza las mismas cuentas y no
pisa una contraseña cambiada (`--reiniciar-claves` la vuelve a la inicial).
Si la base tenía los antiguos usuarios demo (`admin@`, `supervisor@`,
`registrador@servicio-militar.bo`), los convierte en estas cuentas
conservando su id y su auditoría. `cargar_datos --forzar` ya no borra los
usuarios (antes el `TRUNCATE ... CASCADE` vaciaba `usuarios_usuario`): solo
los desvincula y `crear_usuarios` los vuelve a vincular.

```sql
SELECT u.email, u.first_name, u.last_name, u.role, m.rango
FROM usuarios_usuario u JOIN content.militar m ON m.id = u.militar_id;
```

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
    `GET /api/metrics/summary/?days=7|30|90`, solo ADMIN y SUPERVISOR.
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
