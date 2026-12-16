#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/node@24/bin:/opt/homebrew/bin:$PATH"
export NEXT_TELEMETRY_DISABLED=1
mkdir -p release-check
ROOT="$PWD"
exec > >(tee "$ROOT/release-check/run.log") 2>&1
cd frontend
npm install
npm audit --json > ../release-check/npm-audit.json || true
npm run build > ../release-check/build.log 2>&1 && echo 0 > ../release-check/build-status.txt || echo 1 > ../release-check/build-status.txt
cd ../backend
[ -d .venv ] || python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r artifacts/requirements.txt fastapi uvicorn python-multipart pillow pymupdf openpyxl
python validate.py
cp ../validation/backend.json ../release-check/backend.json
cd "$ROOT"
zip -qr "$HOME/Desktop/CardioSense_Release_Check.zip" release-check
echo 'Results: Desktop/CardioSense_Release_Check.zip'
