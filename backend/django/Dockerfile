# Imagen de PRODUCCIÓN de Django.
# El desarrollo usa Dockerfile.dev (docker-compose.dev.yml), que sí ejecuta
# runserver con recarga automática.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Usuario sin privilegios para no ejecutar Gunicorn como root.
RUN addgroup --system django \
    && adduser --system --ingroup django django

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x ./migracion.sh \
    && mkdir -p /app/staticfiles \
    && chown -R django:django /app

USER django

EXPOSE 8000

# migracion.sh espera a PostgreSQL, aplica migraciones, recolecta estáticos
# y luego ejecuta este CMD (Gunicorn, no el servidor de desarrollo).
ENTRYPOINT ["sh", "./migracion.sh"]
CMD ["gunicorn", "config.wsgi:application", \
     "--bind", "0.0.0.0:8000", \
     "--workers", "3", \
     "--threads", "2", \
     "--timeout", "60", \
     "--access-logfile", "-", \
     "--error-logfile", "-"]
