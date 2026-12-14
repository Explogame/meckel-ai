#!/usr/bin/env bash
# Back up the Meckel data flywheel (reviews + curation overlay + weights). Run on VPS.
set -euo pipefail
REPO="${1:-/opt/stacks/hackathon/meckel-ai}"
DEST="${2:-/opt/backups}"
mkdir -p "$DEST"
stamp=$(date +%Y%m%d-%H%M%S)
tar -czf "$DEST/meckel-data-$stamp.tar.gz" -C "$REPO" outputs curation weights
echo "Wrote $DEST/meckel-data-$stamp.tar.gz"
