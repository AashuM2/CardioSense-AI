#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/node@24/bin:/opt/homebrew/bin:$PATH"
export NEXT_TELEMETRY_DISABLED=1
cd backend
[ -d .venv ] || python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r artifacts/requirements.txt fastapi uvicorn python-multipart pillow pymupdf openpyxl
python -m uvicorn main:app --host 127.0.0.1 --port 8000 &
PID=$!
trap 'kill "$PID" 2>/dev/null || true' EXIT
for i in $(seq 1 90); do curl -fs http://127.0.0.1:8000/health >/dev/null && break; kill -0 "$PID" || exit 1; sleep 1; done
curl -fs http://127.0.0.1:8000/health >/dev/null
cd ../frontend
npm install
npm run build
npm run start &
FPID=$!
trap 'kill "$PID" "$FPID" 2>/dev/null || true' EXIT
for i in $(seq 1 90); do curl -fs http://127.0.0.1:3000 >/dev/null && break; sleep 1; done
open http://127.0.0.1:3000
wait "$FPID"
