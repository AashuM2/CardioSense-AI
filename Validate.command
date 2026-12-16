#!/bin/bash
set -u
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/node@24/bin:/opt/homebrew/bin:$PATH"
export NEXT_TELEMETRY_DISABLED=1
mkdir -p validation
ROOT="$PWD"
exec > >(tee "$ROOT/validation/run.log") 2>&1
cd backend
python3.13 -m venv .venv || exit 1
source .venv/bin/activate
python -m pip install -r artifacts/requirements.txt fastapi uvicorn python-multipart pillow pymupdf openpyxl || exit 1
python validate.py --external
cd ../frontend
npm install || exit 1
npm audit --json > ../validation/npm-audit.json
npm audit fix --package-lock-only --ignore-scripts > ../validation/npm-fix.log 2>&1
npm ci || exit 1
npm audit --json > ../validation/npm-audit-after.json
./node_modules/.bin/next build > ../validation/frontend-build.log 2>&1
BUILD=$?
echo "Next build exit status: $BUILD"
echo "$BUILD" > ../validation/build-status.txt
cd "$ROOT"
zip -qr "$HOME/Desktop/CardioSense_Validation_Results.zip" validation
 echo 'Results saved on Desktop: CardioSense_Validation_Results.zip'
