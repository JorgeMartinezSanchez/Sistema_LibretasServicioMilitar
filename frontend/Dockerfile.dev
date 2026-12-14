# Un solo Dockerfile para las dos apps:
#   APP=main  -> dominio.com
#   APP=admin -> admin.dominio.com

# ---------- 0) Desarrollo (docker-compose.dev.yml: target dev) ----------
# Solo instala dependencias; el código se monta como volumen y corre vite dev.
FROM node:20-alpine AS dev
WORKDIR /app
COPY package*.json ./
RUN npm ci
EXPOSE 5173
CMD ["npx", "vite", "--host", "0.0.0.0"]

# ---------- 1) Build con Vite ----------
FROM node:20-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG APP=main
ARG VITE_DJANGO_URL
ARG VITE_FLASK_URL
ARG VITE_ADMIN_URL

# Las variables de entorno tienen prioridad sobre .env.main / .env.admin
ENV VITE_APP=$APP \
    VITE_DJANGO_URL=$VITE_DJANGO_URL \
    VITE_FLASK_URL=$VITE_FLASK_URL \
    VITE_ADMIN_URL=$VITE_ADMIN_URL

RUN npx vite build --mode $APP --outDir dist

# ---------- 2) Servir con nginx ----------
FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
