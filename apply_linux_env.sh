#!/usr/bin/env bash
# Meckel AI — record tooth-ID decision B + Linux environment notes. Files only.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p docs

python3 - <<'PY'
from pathlib import Path
p = Path("docs/TOOTH_ID_OPTIONS.md")
t = p.read_text(encoding="utf-8")
old = "Decision: ____ (CTO). Default proceeding assumption: B + C-as-hint."
new = ("Decision: **B** (CTO sign-off 2026-12-04). Teeth labeled by image position; "
       "dentist assigns/confirms FDI number in the Correct flow (tooth-number dropdown). "
       "C used only as a pre-fill hint when reliable metadata/orientation markers exist. "
       "A deferred pending DenPAR audit proof of trustworthy FDI labels.")
assert old in t, "decision line not found - inspect docs/TOOTH_ID_OPTIONS.md"
p.write_text(t.replace(old, new), encoding="utf-8")
print("Recorded tooth-ID decision B")
PY

sed -i 's|python scripts/audit_denpar.py|python3 scripts/audit_denpar.py|' scripts/audit_denpar.py

cat > docs/ENVIRONMENT_LINUX.md <<'MDEOF'
# Linux environment record (2026-12-04)

- Host: shadot@shadot-dev; fresh clone of github.com/Explogame/meckel-ai.
- Repo dir contains a space ("Meckel AI") -> quote paths in shell commands.
- Interpreter: system `python3` (no `python` alias). Audit scripts are stdlib-only:
  run them with `python3`, no virtualenv required.
- Present in clone: weights/ (V2), curation/actions.jsonl (dentist overlay), docs/, scripts/.
- Absent (gitignored): .venv/, runs/, datasets/, outputs/reviews (live reviews live on the VPS).
- ML bootstrap (only when ML work resumes):
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -U pip
    nvidia-smi                      # decide GPU vs CPU torch wheel FIRST
    pip install -r requirements.txt
- Dataset: original Roboflow zip lived on the old Windows box; re-download/transfer before
  any conversion or retrain. DenPAR acquisition still pending official link + license from founder.
- Convention: all documentation/examples use `python3` on Linux.
MDEOF

echo "Applied: docs/TOOTH_ID_OPTIONS.md (decision B), docs/ENVIRONMENT_LINUX.md, audit usage strings"