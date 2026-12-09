# Imagen de Django. En desarrollo (docker-compose.dev.yml) el código se monta
# como volumen y se usa runserver con recarga automática.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x ./migracion.sh

ENTRYPOINT ["sh", "./migracion.sh"]
EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
