# Panel de administración (admin.dominio.com)

Panel propio en React (no usa el admin de Django). Se compila desde el mismo
código que la app principal con `APP=admin` (ver `Dockerfile`).

## Cómo correrlo

```bash
npm install
npm run dev              # app principal  -> http://localhost:5173
npm run dev:admin        # panel          -> http://localhost:5174
npm run build:admin      # build de producción del panel
```

### Del login principal al panel

Al iniciar sesión en el `LoginPage` de la app principal, ADMIN y SUPERVISOR
se redirigen a `VITE_ADMIN_URL` (por defecto `http://localhost:5174`; en
producción `https://admin.${DOMAIN}`, definido en `docker-compose.yml`). Los
demás roles se quedan en la app principal.

La sesión pasa de una app a otra por **cookie**: en producción el backend debe
emitir la cookie del JWT con `Domain=.dominio.com` para que `admin.` la reciba.
En modo mock la sesión también es una cookie, y como las cookies no distinguen
puertos, `localhost:5173` y `localhost:5174` la comparten. Para probarlo hay que
levantar las dos apps a la vez.

### Modo mock (sin backend)

Mientras Django no tenga la API, el panel usa un **backend falso en memoria**
(`src/shared/api/mock/`) que imita el contrato de abajo: paginación, filtros y
orden "en servidor", permisos por rol, errores de validación y latencia.

- Se activa solo cuando **no** hay `VITE_DJANGO_URL`, o forzándolo con `VITE_USE_MOCKS=true`.
- `VITE_USE_MOCKS=false` lo apaga siempre. En producción (Docker) `VITE_DJANGO_URL` viene definido, así que usa la API real.
- `VITE_MOCK_ERROR_RATE=0.3` hace fallar el 30 % de las peticiones, para probar los estados de error y el botón "Reintentar".
- Se carga con `import()` dinámico: no entra en el bundle si el mock está apagado.

Usuarios del mock, solo sin backend (se entra con **correo** y contraseña). Con Django real las cuentas son otras: ver la tabla "Cuentas iniciales" en `backend/django/README.md`.

| Correo | Contraseña | Rol |
|---|---|---|
| `admin@servicio-militar.bo` | `admin123` | ADMIN |
| `supervisor@servicio-militar.bo` | `super123` | SUPERVISOR |
| `registrador@servicio-militar.bo` | `regis123` | REGISTRADOR (sin acceso al panel) |

## Conectar con Django

Toda la comunicación pasa por `src/shared/api/httpClient.js`:

- `djangoApi` (alias `http`): lo usan las entidades. `fetch` con
  `credentials: "include"` (cookie del JWT), `X-CSRFToken` automático en
  POST/PATCH/PUT/DELETE (si no hay cookie `csrftoken`, la pide antes a
  `GET /api/auth/csrf/`), timeout de 15 s, cancelación con `AbortSignal` y
  errores normalizados al formato de DRF (`ApiError`).
- `flaskApi`: igual pero sin CSRF, para `servicios.dominio.com`.
- `createHttpClient({ baseUrl })`: por si hace falta otro backend.

De dónde salen los datos se elige con variables de entorno (ver `.env.example`):

| Configuración | Resultado |
|---|---|
| nada | backend falso (mock) |
| `VITE_USE_MOCKS=false` | Django real vía proxy de Vite: `/api` → `localhost:8000`, `/flask` → `localhost:5000` |
| `VITE_DJANGO_URL=https://…` | Django real en esa URL (Docker / producción) |

Recomendado en desarrollo: `VITE_USE_MOCKS=false` en `frontend/.env.local`,
`python manage.py runserver` en el puerto 8000 y `npm run dev` /
`npm run dev:admin`. Con el proxy no hace falta CORS. Mientras se usa el mock,
el panel muestra la etiqueta **"Datos de prueba"**.

### Lo que Django necesita para que funcione de punta a punta

1. **Endpoints** de la tabla "Contrato de API" (abajo), más `GET /api/auth/csrf/`
   con `@ensure_csrf_cookie`.
2. **User propio** (`AUTH_USER_MODEL`) con `email` único, `USERNAME_FIELD = "email"`
   y campo `role`.
3. **JWT en cookie httpOnly**: login responde `Set-Cookie` y una clase de
   autenticación de DRF lo lee de la cookie (p. ej. simplejwt con una
   `JWTAuthentication` que lea `request.COOKIES`).
4. **Permisos por rol** en cada vista (ADMIN para `/api/users/`, ADMIN o
   SUPERVISOR para métricas y auditoría).
5. **Paginación, búsqueda y orden** de DRF: `PageNumberPagination` con
   `page_size_query_param = "page_size"`, `SearchFilter`, `OrderingFilter`,
   `django_filters`.
6. **Settings** cuando el frontend está en otro origen (Docker / producción):
   `corsheaders.middleware.CorsMiddleware` en `MIDDLEWARE` (está instalado pero
   no en el middleware), `CORS_ALLOWED_ORIGINS` con los dos frontends,
   `CORS_ALLOW_CREDENTIALS = True`, `CSRF_TRUSTED_ORIGINS`, `ALLOWED_HOSTS`, y
   cookies con `Domain=.dominio.com` (`CSRF_COOKIE_DOMAIN` y la del JWT) para
   que la sesión sirva en `dominio.com` y `admin.dominio.com`.

## Vistas y permisos

| Ruta          | Vista             | Roles                |
|---------------|-------------------|----------------------|
| `/usuarios`   | Usuarios y roles  | ADMIN                |
| `/metricas`   | Métricas          | ADMIN, SUPERVISOR    |
| `/auditoria`  | Auditoría         | ADMIN, SUPERVISOR    |
| `/login`      | Inicio de sesión  | público              |
| `/sin-acceso` | Sin permisos      | público              |

La verificación en el frontend (`RequireRole`) es solo UX: **el backend debe
validar el rol en cada endpoint** (requisito 2).

## Estructura (Feature-Sliced Design)

Regla: cada capa solo importa de las capas de **abajo**
(`app → pages → widgets → features → entities → shared`).

```
src/
├── app/            main.jsx, providers (QueryProvider), routers (main/admin)
├── pages/admin/    login, users, metrics, audit, unauthorized, not-found
├── widgets/        admin-layout, users-table, audit-log, metrics-overview
├── features/
│   ├── auth/       login (LoginForm), logout, require-role
│   └── user/       create (crear usuario), edit (rol / activo)
├── entities/       session, user, audit, metrics  → api + model + ui
└── shared/         api (httpClient, ApiError, mock), ui (kit), lib, config
```

## Requisitos de UX cubiertos (req. 10)

- **Cargando / vacío / error con reintentar**: `shared/ui/QueryState`.
- **Gana el último filtro**: cada combinación de filtros es una clave distinta
  de TanStack Query y la petición recibe un `AbortSignal`; una respuesta vieja
  nunca pisa la tabla del filtro actual.
- **Filtros en la URL**: recargar o compartir el enlace conserva página, orden y filtros.
- **Sincronización entre vistas sin recargar**: crear/editar un usuario invalida
  `users`, `metrics` y `audit`; las otras vistas se actualizan solas.
- **Cerrar sesión limpia la caché**: `queryClient.clear()`. Un 401 en cualquier
  petición también cierra la sesión local y manda al login.
- **Validación en cliente sin perder lo escrito**: react-hook-form + zod; los
  errores 400 del backend se muestran en su campo (`applyServerErrors`).
- **Móvil y teclado**: menú lateral desplegable, tablas como tarjetas en móvil,
  `<dialog>` nativo (foco atrapado, Esc), "Saltar al contenido", foco visible.

## Contrato de API que espera el panel

Todas las rutas van con `credentials: "include"` (cookie con el JWT compartida
entre subdominios). En POST/PATCH se envía `X-CSRFToken` si existe la cookie
`csrftoken`. Errores en formato DRF: `{ "detail": "..." }` o
`{ "campo": ["mensaje"] }`.

| Método | Ruta | Respuesta |
|---|---|---|
| POST | `/api/auth/login/` `{email, password}` | `{ user }` + cookie |
| POST | `/api/auth/logout/` | 204 |
| GET | `/api/auth/me/` | `user` o 401 |
| GET | `/api/auth/{github,google}/login/?next=` | redirección OAuth |
| GET | `/api/users/?page&page_size&search&role&is_active&ordering` | lista paginada |
| POST | `/api/users/` `{username, first_name, last_name, email, role}` | `user` |
| PATCH | `/api/users/:id/` `{role?, is_active?}` | `user` |
| GET | `/api/metrics/summary/?days=7\|30\|90` | ver abajo |
| GET | `/api/audit/?page&page_size&search&action&entity&date_from&date_to&ordering` | lista paginada |

**Login por correo**: igual que el `LoginPage` de la app principal, el inicio de
sesión es con `email` + `password`. En Django esto implica un `User` propio
(`AUTH_USER_MODEL`) con `email = models.EmailField(unique=True)` y
`USERNAME_FIELD = "email"`, para que `authenticate(email=..., password=...)`
funcione. El campo `username` se mantiene como dato visible en el panel.

**user**: `{ id, username, first_name, last_name, full_name, email, role, is_active, date_joined, last_login }`
con `role ∈ ADMIN | SUPERVISOR | REGISTRADOR | RECEPCIONISTA | ENTREGADOR`.

**Lista paginada** (PageNumberPagination de DRF): `{ count, next, previous, results }`.
`ordering` es `campo` o `-campo` (OrderingFilter de DRF).

**Evento de auditoría**: `{ id, timestamp, actor, actor_id, action, entity, entity_id, detail, ip }`
con `action ∈ LOGIN | LOGOUT | CREATE | UPDATE | DELETE | STATE_CHANGE | ROLE_CHANGE`.

**Métricas**:
```json
{
  "generated_at": "ISO", "days": 30,
  "total_usuarios": 0, "usuarios_activos": 0, "total_libretas": 0, "eventos_periodo": 0,
  "libretas_por_estado": [{ "estado": "REG", "label": "Registrado", "total": 0 }],
  "usuarios_por_rol": [{ "role": "ADMIN", "total": 0 }],
  "actividad_diaria": [{ "fecha": "2026-12-01", "total": 0 }]
}
```
Si las métricas se sirven desde Flask, solo cambia la URL base en
`entities/metrics/api/metricsApi.js` (`{ baseUrl: FLASK_URL }`).
