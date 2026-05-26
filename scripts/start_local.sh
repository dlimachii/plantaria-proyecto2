#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
PORT="${PLANTARIA_PORT:-8000}"

require_command() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Falta el comando requerido: $1" >&2
    exit 1
  fi
}

echo "==> Comprobando entorno local"
require_command docker
require_command php

if [[ ! -f "$BACKEND_DIR/vendor/autoload.php" ]]; then
  require_command composer
  echo "==> Instalando dependencias PHP"
  (cd "$BACKEND_DIR" && composer install --no-interaction --prefer-dist)
fi

if [[ ! -f "$BACKEND_DIR/.env" ]]; then
  cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
  echo "==> Creado backend/.env desde backend/.env.example"
fi

echo "==> Levantando PostgreSQL/PostGIS local en 127.0.0.1:5433"
docker compose -f "$ROOT_DIR/compose.yaml" up -d postgis

echo "==> Esperando a PostGIS"
for _ in {1..40}; do
  if docker compose -f "$ROOT_DIR/compose.yaml" exec -T postgis pg_isready -U plantaria -d plantaria >/dev/null 2>&1; then
    break
  fi
  sleep 0.5
done

if ! docker compose -f "$ROOT_DIR/compose.yaml" exec -T postgis pg_isready -U plantaria -d plantaria >/dev/null 2>&1; then
  echo "PostGIS no esta listo. Revisa: docker compose ps" >&2
  exit 1
fi

echo "==> Preparando Laravel"
cd "$BACKEND_DIR"
if ! grep -q '^APP_KEY=base64:' .env 2>/dev/null; then
  php artisan key:generate --ansi
fi

php artisan config:clear
php artisan migrate --seed --no-interaction
php artisan optimize:clear
php artisan storage:link || true

echo
echo "Backend local listo:"
echo "- API:        http://127.0.0.1:${PORT}/api/"
echo "- Admin web:  http://127.0.0.1:${PORT}/admin"
echo "- Android emulador: http://10.0.2.2:${PORT}/api/"
echo "- Android USB:      http://127.0.0.1:${PORT}/api/ con adb reverse tcp:${PORT} tcp:${PORT}"
echo
echo "==> Iniciando Laravel en http://0.0.0.0:${PORT}"
exec php \
  -d upload_max_filesize=20M \
  -d post_max_size=24M \
  -d memory_limit=512M \
  artisan serve --host=0.0.0.0 --port="$PORT"
