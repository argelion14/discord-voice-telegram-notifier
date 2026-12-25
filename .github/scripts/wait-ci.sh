#!/usr/bin/env bash
set -euo pipefail
for attempt in {1..120}; do
  run=$(gh api "repos/$GH_REPO/actions/workflows/ci.yml/runs?event=push&branch=main&head_sha=$GITHUB_SHA&per_page=1" \
    --jq '.workflow_runs[0] | select(. != null) | [.id, .status, .conclusion] | @tsv')
  if [[ -n "$run" ]]; then
    read -r id status conclusion <<< "$run"
    if [[ "$status" == completed ]]; then
      echo "[CI $GITHUB_SHA]($GITHUB_SERVER_URL/$GH_REPO/actions/runs/$id) · $conclusion" >> "$GITHUB_STEP_SUMMARY"
      if [[ "$conclusion" != success ]]; then
        echo "::error::ci.yml finalizó con $conclusion para $GITHUB_SHA"
        exit 1
      fi
      echo "Compose, Ruff, pytest, pruebas del contenedor y controles de seguridad de CI superados." >> "$GITHUB_STEP_SUMMARY"
      exit 0
    fi
  fi
  sleep 20
done
echo "::error::No se ha confirmado el éxito de ci.yml en 40 minutos para $GITHUB_SHA"
exit 1
