#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLANTARIA_PORT="${PLANTARIA_PORT:-8000}"
AI_LAB_PORT="${AI_LAB_PORT:-5000}"
BACKEND_LOG="$ROOT_DIR/.plantaria-exam-backend.log"
BACKEND_PID=""

cleanup() {
  if [[ -n "$BACKEND_PID" ]] && kill -0 "$BACKEND_PID" >/dev/null 2>&1; then
    kill "$BACKEND_PID" >/dev/null 2>&1 || true
    wait "$BACKEND_PID" >/dev/null 2>&1 || true
  fi
}

trap cleanup EXIT INT TERM

require_command() {
  if ! command -v "$1" >/dev/null 2>&1; then
    echo "Falta el comando requerido: $1" >&2
    exit 1
  fi
}

require_command curl

echo "==> Arrancando Plantaria local en http://127.0.0.1:${PLANTARIA_PORT}"
PLANTARIA_PORT="$PLANTARIA_PORT" "$ROOT_DIR/scripts/start_local.sh" > "$BACKEND_LOG" 2>&1 &
BACKEND_PID=$!

echo "==> Esperando a la API de Plantaria"
for _ in {1..90}; do
  if curl -fsS "http://127.0.0.1:${PLANTARIA_PORT}/api/records?limit=1" >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$BACKEND_PID" >/dev/null 2>&1; then
    echo "Plantaria no ha podido arrancar. Ultimas lineas:" >&2
    tail -n 80 "$BACKEND_LOG" >&2 || true
    exit 1
  fi
  sleep 1
done

if ! curl -fsS "http://127.0.0.1:${PLANTARIA_PORT}/api/records?limit=1" >/dev/null 2>&1; then
  echo "La API no responde tras 90 segundos. Log: $BACKEND_LOG" >&2
  exit 1
fi

echo
echo "Stack local listo:"
echo "- Plantaria API: http://127.0.0.1:${PLANTARIA_PORT}/api"
echo "- Plantaria admin: http://127.0.0.1:${PLANTARIA_PORT}/admin"
echo "- Plantaria AI Lab: http://127.0.0.1:${AI_LAB_PORT}"
echo
echo "==> Arrancando Plantaria AI Lab"
PLANTARIA_API_BASE_URL="http://127.0.0.1:${PLANTARIA_PORT}/api" \
AI_LAB_PORT="$AI_LAB_PORT" \
"$ROOT_DIR/scripts/start_ai_lab.sh"
