#!/usr/bin/env bash
# Run ON THE VPS from the repo dir: capture known-good production env as a lockfile.
set -euo pipefail
docker exec meckel-ai-web pip freeze > requirements.lock.txt
echo "Wrote requirements.lock.txt ($(wc -l < requirements.lock.txt) pins)."
echo "Commit it; the Dockerfile switch to install-from-lock follows in a separate branch."
