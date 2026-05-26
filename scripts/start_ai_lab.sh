#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LAB_DIR="$ROOT_DIR/ai_lab"
PORT="${AI_LAB_PORT:-5000}"

if ! command -v python3 >/dev/null 2>&1; then
  echo "Falta python3 en PATH" >&2
  exit 1
fi

if [[ ! -d "$LAB_DIR/.venv" ]]; then
  echo "==> Creando entorno Python para Plantaria AI Lab"
  python3 -m venv "$LAB_DIR/.venv"
fi

# shellcheck disable=SC1091
source "$LAB_DIR/.venv/bin/activate"

if [[ ! -f "$LAB_DIR/.venv/.requirements-installed" ]] || [[ "$LAB_DIR/requirements.txt" -nt "$LAB_DIR/.venv/.requirements-installed" ]]; then
  echo "==> Instalando dependencias de Plantaria AI Lab"
  python -m pip install --upgrade pip
  pip install -r "$LAB_DIR/requirements.txt"
  touch "$LAB_DIR/.venv/.requirements-installed"
fi

echo
echo "Plantaria AI Lab listo:"
echo "- Web:      http://127.0.0.1:${PORT}"
echo "- Health:   http://127.0.0.1:${PORT}/health"
echo "- Plantaria esperada en: ${PLANTARIA_API_BASE_URL:-http://127.0.0.1:8000/api}"
echo "- Ollama esperado en:    ${OLLAMA_BASE_URL:-http://127.0.0.1:11434}"
echo

cd "$LAB_DIR"
exec env PORT="$PORT" python app.py
