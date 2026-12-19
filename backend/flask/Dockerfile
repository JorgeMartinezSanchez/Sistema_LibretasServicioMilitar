# ---------- Etapa 1: build de dependencias ----------
FROM python:3.13-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Si alguna dependencia necesita compilar (ej. psycopg2), descomenta:
# RUN apt-get update && apt-get install -y --no-install-recommends build-essential libpq-dev \
#     && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt


# ---------- Etapa 2: imagen final ----------
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_ENV=production

WORKDIR /app

# Usuario sin privilegios
RUN addgroup --system app && adduser --system --ingroup app app

# Dependencias ya instaladas desde la etapa anterior
COPY --from=builder /install /usr/local

# Código de la aplicación (como paquete backend.flask para sus imports relativos)
COPY --chown=app:app . /app/backend/flask

ENV PYTHONPATH=/app

USER app

EXPOSE 5000

# Gunicorn: backend.flask.main:app = paquete backend/flask/main.py, variable `app`
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "3", "--timeout", "60", "--access-logfile", "-", "backend.flask.main:app"]