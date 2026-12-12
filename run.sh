#!/bin/bash
# One-command launch: sets up the venv, installs deps, builds the frontend, starts the server.
set -e
cd "$(dirname "$0")"

export PATH="$HOME/.local/node/bin:$PATH"

# Python venv
if [ ! -d ".venv" ]; then
  echo "Creating Python venv..."
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r requirements.txt

# .env
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "Created .env from .env.example — add your OPENAI_API_KEY to use real agents."
fi

# Build the React frontend if dist is missing or stale
if [ ! -d "frontend/dist" ] || [ "frontend/src" -nt "frontend/dist" ]; then
  echo "Building frontend..."
  cd frontend && npm install --silent && npm run build --silent && cd ..
fi

# (Optional) Build the Chroma vector store for qualitative RAG
if [ -n "$OPENAI_API_KEY" ] && [ ! -d ".chroma" ]; then
  echo "Building RAG vector store..."
  python scripts/ingest_filings.py
fi

echo ""
echo "Starting server → http://localhost:8000"
echo ""
uvicorn backend.api.main:app --reload --port 8000
