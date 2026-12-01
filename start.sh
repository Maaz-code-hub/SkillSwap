#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=== SkillSwap Street: Zero-Friction Bootstrap ==="

if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  echo "[init] Created .env from .env.example (Smart Fallback active if GROQ_API_KEY is blank)"
fi

if [ ! -d ".venv" ]; then
  echo "[python] Creating virtual environment..."
  python3 -m venv .venv
fi

echo "[python] Installing FastAPI backend dependencies..."
.venv/bin/pip install -q -r backend/requirements.txt

echo "[db] Seeding SQLite database (backend/skillswap.db)..."
.venv/bin/python -m backend.seed

if [ ! -d "node_modules" ]; then
  echo "[node] Installing root runner dependencies..."
  npm install --no-audit --no-fund
fi

if [ ! -d "frontend/node_modules" ]; then
  echo "[node] Installing frontend Vite/React dependencies..."
  npm --prefix frontend install --no-audit --no-fund
fi

echo "=== Launching FastAPI (:8000) & Vite (:5173) ==="
echo "-> Frontend UI: http://localhost:5173"
echo "-> Swagger API: http://localhost:8000/docs"
exec npm run dev
