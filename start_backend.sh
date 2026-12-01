#!/bin/bash
set -e
cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
  echo "Creating virtual environment..."
  python3 -m venv .venv
  .venv/bin/pip install -r backend/requirements.txt
fi

export PYTHONPATH="$PWD/backend"
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --app-dir backend
