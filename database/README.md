# Base de datos: esquema y datos de prueba

| Archivo | Qué es |
|---|---|
| `schema.ddl` | Esquema PostgreSQL `content` (civiles, militar, libreta) |
| `data.sql` | Datos ya generados: 100 000 filas por tabla (salida de `generar_datos.py`) |
| `generar_datos.py` | Genera `data.sql` (carga masiva con COPY), semilla fija, solo biblioteca estándar |
| `cargar_datos.sh` | Un solo comando: crea el esquema si falta y carga los datos |

## Cargar los datos (requisito 5 y 9)

Con el `data.sql` ya generado (solo hace falta `psql`):

```bash
psql "$DATABASE_URL" -f database/schema.ddl -f database/data.sql
```

O generándolo en el momento:

```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/libretas ./database/cargar_datos.sh
```

Necesita `python3` y `psql`. Tarda unos 6 segundos y deja **100 000 filas en
cada tabla de dominio**. Se puede volver a correr: vacía las tablas
(`TRUNCATE ... RESTART IDENTITY`) y carga lo mismo otra vez.

Sin el envoltorio (por ejemplo en Windows, o dentro del contenedor):

```bash
python database/generar_datos.py | psql "$DATABASE_URL"
python database/generar_datos.py -o database/data.sql              # regenerar data.sql
python database/generar_datos.py --filas 150000 -o /tmp/data.sql   # más filas
python database/generar_datos.py --destino django | psql "$DATABASE_URL"  # tablas de Django
```

## Por qué los datos son coherentes

- **Reproducible**: semilla fija (`--semilla 2026`); misma semilla = mismo archivo byte a byte.
- **Civiles (premilitares)**: nombres y apellidos bolivianos (incluye quechua/aymara),
  12 % mujeres; edad 17–22 (moda 18); estatura con distribución normal según sexo
  (1,45–1,95 m) y peso derivado de un IMC realista (17,5–31).
- **Grupo sanguíneo**: distribución de la población boliviana (O+ ≈ 72 %, A+ ≈ 18 %, negativos < 3 %).
- **Militar**: rangos del Ejército de Bolivia (Sargento Inicial … General de Ejército),
  con más sargentos/suboficiales/tenientes que generales.
- **Libreta**: una por premilitar (`premilitar_id` único), `fecha_inicio` entre 2020 y
  noviembre 2026 con más trámites recientes; el **estado depende de la antigüedad**
  (las de menos de un mes siguen en REG/ENV, las de más de un año están casi todas
  ENT/CON); `grupo` = contingente `AAAA` + `A`/`B` según el semestre de `fecha_inicio`
  (ej. `2025B`).
- Todas las claves foráneas apuntan a filas que existen; las secuencias de `id` quedan
  ajustadas para que los nuevos registros sigan en 100 001.

## Catálogos exentos de las 100 000 filas

Estados de la libreta (8), grupos sanguíneos (8) y rangos (17) son **listas cerradas
definidas por el dominio**, no datos que crezcan con el uso: inventar 100 000 estados o
rangos rompería la coherencia. Por eso viven como valores fijos (CHECK / `TextChoices`)
y no como tablas con volumen. Lo mismo para los roles de usuario.
