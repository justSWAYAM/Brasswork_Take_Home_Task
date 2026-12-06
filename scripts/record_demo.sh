#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)
PROJECT_DIR=$(CDPATH= cd "$SCRIPT_DIR/.." && pwd)
INSTANCE_DIR="$PROJECT_DIR/instance"
OUTPUT_DIR="$INSTANCE_DIR/recording-output"
DB_PATH="$INSTANCE_DIR/recording-decisions.db"
PORT=${BRASSWORK_PORT:-5001}
cd "$PROJECT_DIR"

if [ -n "${PYTHON:-}" ]; then
    PYTHON_COMMAND=$PYTHON
elif [ -x "$PROJECT_DIR/.venv/bin/python" ]; then
    PYTHON_COMMAND="$PROJECT_DIR/.venv/bin/python"
else
    PYTHON_COMMAND=python3
fi

if ! command -v "$PYTHON_COMMAND" >/dev/null 2>&1 && [ ! -x "$PYTHON_COMMAND" ]; then
    printf 'Python executable not found: %s\n' "$PYTHON_COMMAND" >&2
    exit 1
fi

if [ -L "$INSTANCE_DIR" ] || [ -L "$OUTPUT_DIR" ] || [ -L "$DB_PATH" ]; then
    printf 'Refusing to reset recording data through a symlink.\n' >&2
    exit 1
fi

"$PYTHON_COMMAND" - "$PORT" <<'PY'
import socket
import sys

try:
    port = int(sys.argv[1])
except ValueError:
    print(f"Invalid port: {sys.argv[1]}", file=sys.stderr)
    raise SystemExit(1)

if not 1 <= port <= 65535:
    print(f"Port out of range: {port}", file=sys.stderr)
    raise SystemExit(1)

with socket.socket() as connection:
    connection.settimeout(0.25)
    if connection.connect_ex(("127.0.0.1", port)) == 0:
        print(f"Port {port} is already in use; stop the old demo app first.", file=sys.stderr)
        raise SystemExit(1)
PY

mkdir -p "$INSTANCE_DIR"
rm -rf "$OUTPUT_DIR"
rm -f "$DB_PATH" "$DB_PATH-wal" "$DB_PATH-shm" "$DB_PATH-journal"

printf 'Fresh offline ingest from %s\n' "$PROJECT_DIR/data"
"$PYTHON_COMMAND" -m src.pipeline \
    --input "$PROJECT_DIR/data" \
    --output "$OUTPUT_DIR" \
    --offline

for file in applications_current.jsonl drafts.jsonl rule_checks.csv areas.json; do
    if [ ! -f "$OUTPUT_DIR/$file" ]; then
        printf 'Pipeline did not create %s\n' "$OUTPUT_DIR/$file" >&2
        exit 1
    fi
done

printf 'Clean recording database: %s\n' "$DB_PATH"
printf 'Review app: http://127.0.0.1:%s/\n' "$PORT"
exec env BRASSWORK_DB="$DB_PATH" "$PYTHON_COMMAND" -m src.app \
    --output "$OUTPUT_DIR" \
    --port "$PORT"
