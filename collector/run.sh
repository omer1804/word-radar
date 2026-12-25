#!/usr/bin/env bash
# One pass over a third of the countries, then a wait until the next five-minute mark, then the next run.
# GitHub's own timer is too late to rely on: it only restarts the chain if it ever breaks.
set -u
R=$GITHUB_REPOSITORY; T=$(date +%s); WAIT=300
mkdir -p out; { git fetch -q origin live && git show FETCH_HEAD:state.json > out/state.json; } || rm -f out/state.json
python3 collector/collect.py out; CODE=$?
[ $CODE -eq 3 ] && WAIT=1200                                   # Google said "too many": stay away for a while
if [ $CODE -eq 0 ]; then (
  cd out && for i in 0 1 2 3 4 5 6 7 8 9; do mkdir -p s/$i && cp -r live.json now.json board.json week.json c s/$i/; done
  git init -q -b live && git add state.json s
  git -c user.name=collector -c user.email=collector@users.noreply.github.com commit -qm "Update"
  git push -qf "https://x-access-token:${GH_TOKEN}@github.com/$R.git" live
); fi
LEFT=$(( ((T + 90) / 300) * 300 + WAIT - 25 - $(date +%s) )); [ $LEFT -gt 0 ] && sleep $LEFT     # a new run needs about 25 seconds to start
N=$(gh api "repos/$R/actions/workflows/collect.yml/runs?per_page=10" -q "[.workflow_runs[]|select(.id!=$GITHUB_RUN_ID and .status!=\"completed\")]|length" || echo 0)
[ "${N:-0}" -gt 0 ] || gh api -X POST "repos/$R/actions/workflows/collect.yml/dispatches" -f ref=main
echo "pass ended with code $CODE"
