#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$ROOT_DIR/rag_app"
VENV_DIR="$ROOT_DIR/.venv"
PYTHON_BIN="${PYTHON_BIN:-python3}"
PORT="${PORT:-8000}"
OLLAMA_CHAT_MODEL="${OLLAMA_MODEL:-llama3.1:8b}"
OLLAMA_EMBED_MODEL="${OLLAMA_EMBED_MODEL:-nomic-embed-text}"

if [[ ! -d "$APP_DIR" ]]; then
  echo "Error: rag_app directory not found at $APP_DIR"
  exit 1
fi

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Error: $PYTHON_BIN is not installed or not in PATH."
  exit 1
fi

if [[ ! -d "$VENV_DIR" ]]; then
  echo "[1/6] Creating virtual environment at $VENV_DIR"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"

echo "[2/6] Upgrading pip"
python -m ensurepip --upgrade >/dev/null 2>&1 || true
python -m pip install --upgrade pip

echo "[3/6] Installing Python dependencies"
python -m pip install -r "$APP_DIR/requirements.txt"

if ! command -v ollama >/dev/null 2>&1; then
  echo "Error: Ollama is not installed. Install it first: brew install ollama"
  exit 1
fi

echo "[4/6] Ensuring Ollama server is running"
if ! ollama list >/dev/null 2>&1; then
  nohup ollama serve >/tmp/ollama.log 2>&1 &
  sleep 3
fi

echo "[5/6] Pulling Ollama models"
ollama pull "$OLLAMA_CHAT_MODEL"
ollama pull "$OLLAMA_EMBED_MODEL"

echo "[6/6] Starting FastAPI server"
cd "$APP_DIR"
exec python -m uvicorn app.main:app --reload --app-dir "$APP_DIR" --port "$PORT"
