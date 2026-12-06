#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)
PROJECT_DIR=$(CDPATH= cd "$SCRIPT_DIR/.." && pwd)
cd "$PROJECT_DIR"

PYTHON="$PROJECT_DIR/.venv/bin/python"
OUTPUT_DIR=${BRASSWORK_OUTPUT:-output}
PORT=${BRASSWORK_PORT:-5000}

if [ ! -x "$PYTHON" ]; then
    python3 -m venv .venv
fi

"$PYTHON" -m pip install -r requirements.txt

if [ ! -f .env ]; then
    cp .env.example .env
fi

if [ ! -f "$OUTPUT_DIR/drafts.jsonl" ] || \
   [ ! -f "$OUTPUT_DIR/applications_current.jsonl" ] || \
   [ ! -f "$OUTPUT_DIR/rule_checks.csv" ] || \
   [ ! -f "$OUTPUT_DIR/areas.json" ]; then
    printf 'Pipeline output is missing; generating offline output in %s.\n' "$OUTPUT_DIR"
    "$PYTHON" -m src.pipeline --input data --output "$OUTPUT_DIR" --offline
fi

printf 'Review app: http://127.0.0.1:%s/\n' "$PORT"
exec "$PYTHON" -m src.app --output "$OUTPUT_DIR" --port "$PORT"