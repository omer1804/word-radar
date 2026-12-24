#!/usr/bin/env bash
# Collects every five minutes. GitHub's own timer is often late, so one job keeps the rhythm,
# steps aside when another run is waiting, and starts its successor before the six-hour limit.
set -u
R=$GITHUB_REPOSITORY; ME=$GITHUB_RUN_ID; BORN=$(date +%s); BAD=0
URL="https://x-access-token:${GH_TOKEN}@github.com/$R.git"
mkdir -p out; { git fetch -q origin live && git show FETCH_HEAD:state.json > out/state.json; } || rm -f out/state.json
publish() (
  cd out && rm -rf .git s && for i in 0 1 2 3 4 5 6 7 8 9; do mkdir -p s/$i && cp live.json now.json s/$i/; done
  git init -q -b live && git add live.json now.json state.json s
  git -c user.name=collector -c user.email=collector@users.noreply.github.com commit -qm "Update" && git push -qf "$URL" live
)
while :; do
  T=$(date +%s)
  git fetch -q origin main && git reset -q --hard FETCH_HEAD          # pick up new rules without a restart
  if python3 collector/collect.py out && publish; then BAD=0; else BAD=$((BAD+1)); echo "pass failed ($BAD)"; fi
  [ "$BAD" -ge 6 ] && { echo "six failed passes in a row"; exit 1; }
  sleep $(( (T / 300 + 1) * 300 - $(date +%s) > 0 ? (T / 300 + 1) * 300 - $(date +%s) : 1 ))
  WAITING=$(gh api "repos/$R/actions/workflows/collect.yml/runs?per_page=10" -q "[.workflow_runs[]|select(.id!=$ME and .status!=\"completed\")]|length" 2>/dev/null || echo 0)
  [ "${WAITING:-0}" -gt 0 ] && { echo "another run is waiting, stepping aside"; exit 0; }
  if [ $(( $(date +%s) - BORN )) -gt 19800 ]; then gh api -X POST "repos/$R/actions/workflows/collect.yml/dispatches" -f ref=main && echo "successor started"; exit 0; fi
done
