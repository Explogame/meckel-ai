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
