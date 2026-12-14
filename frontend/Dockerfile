# Build del frontend para producción.
FROM node:20-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# El compose de producción elige main para frontend y admin para el panel.
ARG APP=main
ARG VITE_DJANGO_URL
ARG VITE_FLASK_URL
ARG VITE_ADMIN_URL

ENV VITE_APP=${APP} \
    VITE_DJANGO_URL=${VITE_DJANGO_URL} \
    VITE_FLASK_URL=${VITE_FLASK_URL} \
    VITE_ADMIN_URL=${VITE_ADMIN_URL}

RUN npx vite build --mode "${APP}" --outDir dist

FROM nginx:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
