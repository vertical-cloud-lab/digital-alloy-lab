#!/bin/bash
# ON THE RUNNER, from the repo root: bring the third ORC session's results (followup.sh, items
# A-E, run 2026-12-15 from PR 381) into benchmarks/partial_kgfn/orc/results_followup/ over the
# open `ssh orc` connection. Like fetch_fixed_fantasy.sh: one tarball of out/ and env/, every
# file's sha256 checked after the transfer, a scrub gate for the ORC user, user id and home
# path, a .gitignore check, and MANIFEST.csv with every file and its copies.
#   RUN_REMOTE=dal_hpc/runs/343-49462606388 bash benchmarks/partial_kgfn/orc/fetch_followup.sh
# A follow-up session can rerun it at any time: it copies whatever has finished.
# The initial fits of B and E (seeds 0-47) and every Manu optimum.json are copies of committed
# files (results/mcmc_batch/, orc/results/step3/), so they are not copied again; MANIFEST.csv
# checks their sha256 against the committed files instead. The initial fits of A, C and D are
# new (seeds 48-95, the LPBF network, M = 32 and 64) and are kept.
set -euo pipefail
RUN_REMOTE="${RUN_REMOTE:?the run folder on ORC, relative to the home folder}"
HERE="benchmarks/partial_kgfn/orc"
DEST="$HERE/results_followup"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

ssh orc "bash -lc 'cd ~/$RUN_REMOTE && rm -rf .packx && tar -czf pack.tgz --exclude=\"*.tmp\" out env && mkdir .packx && tar -xzf pack.tgz -C .packx && (cd .packx && find out env -type f -print0 | sort -z | xargs -0 sha256sum) > sums.txt && rm -rf .packx'" > /dev/null 2>&1
scp -q "orc:$RUN_REMOTE/pack.tgz" "orc:$RUN_REMOTE/sums.txt" "$TMP/"
mkdir -p "$TMP/x"
tar -xzf "$TMP/pack.tgz" -C "$TMP/x"
cp "$TMP/sums.txt" "$TMP/x/sums.txt"
(cd "$TMP/x" && sha256sum -c --quiet sums.txt) || { echo "sha256 mismatch after transfer" >&2; exit 1; }

mkdir -p "$DEST"
for item in "$TMP/x/out/"*/; do
    name="$(basename "$item")"
    case "$name" in
    slurm) rsync -a "$item" "$DEST/slurm/" ;;
    b_qlarge|e_sab) rsync -a --exclude='init/seed*.json' --exclude='optimum.json' "$item" "$DEST/$name/" ;;
    a_q8|d_*) rsync -a --exclude='optimum.json' "$item" "$DEST/$name/" ;;
    *) rsync -a "$item" "$DEST/$name/" ;;
    esac
done
rsync -a "$TMP/x/env/" "$DEST/env/"
[ -f "$TMP/x/out/jobs.txt" ] && cp "$TMP/x/out/jobs.txt" "$DEST/slurm/jobs.txt"

# scrub gate: no ORC username, user id or home path anywhere in what is committed
U="$(ssh orc 'id -un' 2>/dev/null | tail -1)"
UID_ORC="$(ssh orc 'id -u' 2>/dev/null | tail -1)"
H_ORC="$(ssh orc 'echo $HOME' 2>/dev/null | tail -1)"
# step3.sbatch scrubs a task's logs when the task ends, so the logs of tasks still running
# are scrubbed here the same way (their sha256 then differs from ORC's until a later fetch)
{ grep -rlw -e "$U" -e "$UID_ORC" -e "$H_ORC" "$DEST" 2>/dev/null || true; } | while read -r f; do
    sed -i -e "s#$H_ORC#~#g" -e "s#\b$U\b#<user>#g" -e "s#\b$UID_ORC\b#<uid>#g" "$f"
done
hits=$(grep -rlw -e "$U" -e "$UID_ORC" -e "$H_ORC" "$DEST" 2>/dev/null | wc -l || true)
echo "scrub gate: $hits files name the ORC user or user id"
[ "$hits" -eq 0 ] || { grep -rlw -e "$U" -e "$UID_ORC" "$DEST" | head; exit 1; }

ign=$(git ls-files --others --ignored --exclude-standard -- "$DEST" | wc -l)
echo "ignore check: $ign files under $DEST are ignored by .gitignore"
[ "$ign" -eq 0 ] || { git ls-files --others --ignored --exclude-standard -- "$DEST" | head; exit 1; }

python3 - "$TMP/x/sums.txt" "$DEST" "$RUN_REMOTE" <<'PY'
import csv, hashlib, re, sys
from pathlib import Path
sums = {}
for ln in Path(sys.argv[1]).read_text().splitlines():
    h, p = ln.split(maxsplit=1)
    sums[p.strip()] = h
dest, remote = Path(sys.argv[2]), sys.argv[3]
hosted = Path("benchmarks/partial_kgfn/results/mcmc_batch")
orc1 = Path("benchmarks/partial_kgfn/orc/results/step3")

def repo_path(p: str) -> Path:
    """Where the ORC file ``p`` (relative to the run folder) is in the repo."""
    m = re.fullmatch(r"out/(b_qlarge|e_sab)/init/seed(\d+)\.json", p)
    if m:  # seeds 0-11: the hosted run's fits; 12-47: the first ORC run's
        s = int(m.group(2))
        return (hosted / "init" if s < 12 else orc1 / "init") / f"seed{s}.json"
    m = re.fullmatch(r"out/(a_q8|b_qlarge|e_sab|d_[a-z0-9_]+)/optimum\.json", p)
    if m:
        return hosted / "optimum.json"
    if p == "out/jobs.txt":
        return dest / "slurm" / "jobs.txt"
    if p.startswith("out/"):
        return dest / p[len("out/"):]
    if p.startswith("env/"):
        return dest / p
    return dest / "other" / p

rows, bad = [], 0
for p, h in sorted(sums.items()):
    rp = repo_path(p)
    ok = rp.exists() and hashlib.sha256(rp.read_bytes()).hexdigest() == h
    if not ok:
        bad += 1
        print(f"not in the repo with this sha256: {p}", file=sys.stderr)
    copies = "ORC; repo (this branch)" if ok else "ORC only"
    rows.append([f"~/{remote}/{p}", len(rp.read_bytes()) if rp.exists() else "", h, str(rp), copies])
with open(dest / "MANIFEST.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["orc_path", "bytes", "sha256", "repo_path", "copies"])
    w.writerows(rows)
print(f"MANIFEST.csv: {len(rows)} files, {bad} not in the repo with a matching sha256")
PY
