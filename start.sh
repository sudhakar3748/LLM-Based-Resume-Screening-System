#!/usr/bin/env bash
set -e

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

echo "========================================================="
echo "   Starting LLM-Based Resume Screening System   "
echo "========================================================="

# 1. Start Backend in Background
echo "-> Launching FastAPI Backend on http://127.0.0.1:8000..."
PYTHONPATH=. .venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload &
BACKEND_PID=$!

# 2. Start Frontend Dev Server
echo "-> Launching Vite React Dashboard on http://localhost:5173..."
cd frontend
npm run dev &
FRONTEND_PID=$!

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT TERM EXIT

echo ""
echo "System is LIVE:"
echo "• Web Dashboard:  http://localhost:5173"
echo "• API Swagger UI: http://127.0.0.1:8000/docs"
echo "Press Ctrl+C to stop all servers."
wait
