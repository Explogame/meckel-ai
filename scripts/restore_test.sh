#!/usr/bin/env bash
# Rehearse restoring the newest backup into a temp dir. Never touches live paths.
set -euo pipefail
BACKUP_DIR="${1:-/opt/backups}"
latest="$(ls -1t "$BACKUP_DIR" | head -n1)"
[ -n "$latest" ] || { echo "FAIL: no backups in $BACKUP_DIR"; exit 1; }
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
case "$latest" in
  *.tar.gz|*.tgz) tar -xzf "$BACKUP_DIR/$latest" -C "$tmp" ;;
  *.zip) unzip -q "$BACKUP_DIR/$latest" -d "$tmp" ;;
  *) echo "FAIL: unknown archive format $latest"; exit 1 ;;
esac
python3 - "$tmp" <<'PY'
import json, sys, pathlib
root = pathlib.Path(sys.argv[1])
reviews = list(root.rglob("*.jsonl"))
assert reviews, "no review JSONL found in backup"
n = 0
for p in reviews:
    for line in p.read_text().splitlines():
        if line.strip():
            json.loads(line); n += 1
print(f"PASS: parsed {n} review records from {len(reviews)} JSONL file(s)")
PY
echo "RESTORE TEST PASS: $latest"
