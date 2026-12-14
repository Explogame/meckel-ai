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
cat > "$tmp/check.py" <<'PY'
import json, sys, pathlib
root = pathlib.Path(sys.argv[1])
jsonl = list(root.rglob("*.jsonl"))
parsed = 0
for p in jsonl:
    for line in p.read_text().splitlines():
        if line.strip():
            json.loads(line); parsed += 1
expected = [d for d in ("outputs/reviews", "curation", "weights") if (root / d).exists()]
if not jsonl and not expected:
    print("FAIL: backup contains neither review JSONL nor expected artifact dirs")
    sys.exit(1)
print(f"PASS: jsonl_files={len(jsonl)} records={parsed} artifact_dirs={expected or 'none'}")
PY
python3 "$tmp/check.py" "$tmp"
echo "RESTORE TEST PASS: $latest"
