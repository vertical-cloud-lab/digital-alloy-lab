#!/bin/bash
# Run one ablation task and record its provenance (issue 558).
#   jobwrap.sh <campaign> <task> -- <command ...>
# Needs ABL_RUN (run folder), ABL_CODE (repo clone at the study's commit), ABL_TOOLS (this folder) and ABL_PY.
# Writes $ABL_RUN/out/<campaign>/<task>/{stdout.log,stderr.log,PROVENANCE.json,...};
# the command is run inside that folder, so it writes its outputs there.
set -uo pipefail
CAMPAIGN=$1; TASK=$2; shift 2; [ "${1:-}" = "--" ] && shift
OUT=$ABL_RUN/out/$CAMPAIGN/$TASK
mkdir -p "$OUT"
START=$(date -u +%Y-%m-%dT%H:%M:%SZ)
( cd "$OUT" && "$@" ) > "$OUT/stdout.log" 2> "$OUT/stderr.log"
RC=$?
END=$(date -u +%Y-%m-%dT%H:%M:%SZ)
"$ABL_PY" "$ABL_TOOLS/provenance.py" --out "$OUT" --base "$ABL_RUN" \
  --start "$START" --end "$END" --rc "$RC" --cmd "$*" \
  --commit "$(git -C "$ABL_CODE" rev-parse HEAD 2>/dev/null)" --envlock "$ABL_RUN/envlock/env-lock.txt" \
  --inputs ${ABL_INPUTS:-}
# keep a copy outside autodelete as soon as the task ends
if [ -n "${ABL_KEEP:-}" ]; then
  mkdir -p "$ABL_KEEP/out/$CAMPAIGN" && tar -C "$ABL_RUN/out/$CAMPAIGN" --zstd -cf "$ABL_KEEP/out/$CAMPAIGN/$TASK.tar.zst" "$TASK"
fi
exit $RC
