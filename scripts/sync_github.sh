#!/usr/bin/env bash
# Sincroniza /home/hpp/amazon con DasLatam/amazon: si hay cambios, commit + push.
set -euo pipefail
cd /home/hpp/amazon

# Control fijo: voz de las hojas y un solo camino. Si falla, no se publica (detalle en logs/control_voz.log).
if [ -f scripts/control_voz.py ]; then
  mkdir -p logs
  if ! /usr/bin/python3 scripts/control_voz.py > logs/control_voz.log 2>&1; then
    echo "$(date '+%Y-%m-%d %H:%M:%S') control previo a publicar: hay observaciones, no se publica (logs/control_voz.log)" >&2
    exit 1
  fi
fi

git add -A

if git diff --cached --quiet; then
  exit 0
fi

git commit -q -m "Auto-sync $(date '+%Y-%m-%d %H:%M:%S')"
git push -q origin main
echo "$(date '+%Y-%m-%d %H:%M:%S') sincronizado: $(git log -1 --format=%H)"
