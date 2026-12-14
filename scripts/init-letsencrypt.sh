#!/usr/bin/env bash
# =====================================================================
#  Obtiene el certificado HTTPS de Let's Encrypt la PRIMERA vez.
#  Después, el contenedor certbot lo renueva solo.
#
#  Uso (en el servidor, desde la raíz del proyecto):
#     ./scripts/init-letsencrypt.sh
#
#  Antes de correrlo:
#   1. Los registros DNS (tipo A) de dominio, admin., backend. y servicios.
#      deben apuntar a la IP del servidor.
#   2. Los puertos 80 y 443 deben estar abiertos en el firewall.
#   3. Debe existir el archivo .env con DOMAIN y CERTBOT_EMAIL configurados.
# =====================================================================
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -f .env ]; then
  echo "ERROR: falta el archivo .env en la raíz del proyecto" >&2
  exit 1
fi
set -a; source .env; set +a

: "${DOMAIN:?Define DOMAIN en .env}"
: "${CERTBOT_EMAIL:?Define CERTBOT_EMAIL en .env}"
STAGING="${CERTBOT_STAGING:-0}"

COMPOSE="docker compose -f docker-compose.yml -f docker-compose.prod.yml"
DOMAINS=("$DOMAIN" "admin.$DOMAIN" "backend.$DOMAIN" "servicios.$DOMAIN")
LIVE="/etc/letsencrypt/live/$DOMAIN"

mkdir -p ./certbot/conf ./certbot/www

echo "### 1/5  Creando certificado temporal para que nginx pueda arrancar..."
$COMPOSE run --rm --entrypoint "mkdir -p $LIVE" certbot
$COMPOSE run --rm --entrypoint "openssl req -x509 -nodes -newkey rsa:2048 -days 1 \
  -keyout $LIVE/privkey.pem -out $LIVE/fullchain.pem -subj /CN=localhost" certbot

echo "### 2/5  Levantando nginx (y los servicios de los que depende)..."
$COMPOSE up -d --build nginx

echo "### 3/5  Borrando certificado temporal..."
$COMPOSE run --rm --entrypoint "rm -rf /etc/letsencrypt/live/$DOMAIN \
  /etc/letsencrypt/archive/$DOMAIN /etc/letsencrypt/renewal/$DOMAIN.conf" certbot

echo "### 4/5  Pidiendo certificado real a Let's Encrypt para: ${DOMAINS[*]}"
DOMAIN_ARGS=""
for d in "${DOMAINS[@]}"; do DOMAIN_ARGS="$DOMAIN_ARGS -d $d"; done

STAGING_ARG=""
if [ "$STAGING" != "0" ]; then
  STAGING_ARG="--staging"
  echo "    (modo STAGING: certificado de prueba, el navegador mostrará advertencia)"
fi

$COMPOSE run --rm --entrypoint "certbot certonly --webroot -w /var/www/certbot \
  $STAGING_ARG $DOMAIN_ARGS --cert-name $DOMAIN \
  --email $CERTBOT_EMAIL --rsa-key-size 4096 \
  --agree-tos --no-eff-email --force-renewal" certbot

echo "### 5/5  Recargando nginx con el certificado nuevo..."
$COMPOSE exec nginx nginx -s reload

echo
echo "Listo. Levanta todo con:"
echo "  $COMPOSE up -d --build"
if [ "$STAGING" != "0" ]; then
  echo
  echo "Funcionó en staging. Ahora pon CERTBOT_STAGING=0 en .env y vuelve a correr este script."
fi
