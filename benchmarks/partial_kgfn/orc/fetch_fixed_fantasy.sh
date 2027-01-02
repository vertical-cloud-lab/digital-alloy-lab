#!/bin/bash
# ON THE RUNNER, from the repo root: bring the second ORC session's results (the exact fantasy
# conditioning at 48 seeds, fixed_fantasy.sh, run 2026-12-13 from PR 381) into
# benchmarks/partial_kgfn/orc/results_fixed_fantasy/ over the open `ssh orc` connection. Like
# fetch.sh: one tarball of out/ and env/, every file's sha256 checked after the transfer, a scrub
# gate for the ORC user, user id and home path, and MANIFEST.csv with every file and its copies.
#   RUN_REMOTE=dal_hpc/runs/381-49055217243 bash benchmarks/partial_kgfn/orc/fetch_fixed_fantasy.sh
# The initial fits and optimum.json the jobs read are copies of committed files (results/mcmc_batch/
# and orc/results/step3/), so they are not copied again; MANIFEST.csv checks their sha256 against
# the committed files instead.
set -euo pipefail
RUN_REMOTE="${RUN_REMOTE:?the run folder on ORC, relative to the home folder}"
HERE="benchmarks/partial_kgfn/orc"
DEST="$HERE/results_fixed_fantasy"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

ssh orc "bash -lc 'cd ~/$RUN_REMOTE && rm -rf .packx && tar -czf pack.tgz --exclude=\"*.tmp\" out env && mkdir .packx && tar -xzf pack.tgz -C .packx && (cd .packx && find out env -type f -print0 | sort -z | xargs -0 sha256sum) > sums.txt && rm -rf .packx'" > /dev/null 2>&1
scp -q "orc:$RUN_REMOTE/pack.tgz" "orc:$RUN_REMOTE/sums.txt" "$TMP/"
mkdir -p "$TMP/x"
tar -xzf "$TMP/pack.tgz" -C "$TMP/x"
cp "$TMP/sums.txt" "$TMP/x/sums.txt"
(cd "$TMP/x" && sha256sum -c --quiet sums.txt) || { echo "sha256 mismatch after transfer" >&2; exit 1; }

mkdir -p "$DEST"
rsync -a --exclude='init/' --exclude='optimum.json' "$TMP/x/out/step3/" "$DEST/step3/"
rsync -a "$TMP/x/out/slurm/" "$DEST/slurm/"
rsync -a "$TMP/x/env/" "$DEST/env/"
for f in jobs.txt; do [ -f "$TMP/x/out/$f" ] && cp "$TMP/x/out/$f" "$DEST/slurm/$f"; done

# scrub gate: no ORC username, user id or home path anywhere in what is committed
U="$(ssh orc 'id -un' 2>/dev/null | tail -1)"
UID_ORC="$(ssh orc 'id -u' 2>/dev/null | tail -1)"
hits=$(grep -rlw -e "$U" -e "$UID_ORC" -e "/home/$U" "$DEST" 2>/dev/null | wc -l || true)
echo "scrub gate: $hits files name the ORC user or user id"
[ "$hits" -eq 0 ] || { grep -rlw -e "$U" -e "$UID_ORC" "$DEST" | head; exit 1; }

# a file that .gitignore drops never reaches the branch, whatever MANIFEST.csv says (*.log, *.out
# and env/ kept 3244 files of the first ORC run off it until 2026-12-13)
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
    m = re.fullmatch(r"out/step3/init/seed(\d+)\.json", p)
    if m:  # seeds 0-11: the hosted run's fits; 12-47: the first ORC run's
        s = int(m.group(1))
        return (hosted / "init" if s < 12 else orc1 / "init") / f"seed{s}.json"
    if p == "out/step3/optimum.json":
        return hosted / "optimum.json"
    if p.startswith("out/step3/"):
        return dest / "step3" / p[len("out/step3/"):]
    if p.startswith("out/slurm/"):
        return dest / "slurm" / p[len("out/slurm/"):]
    if p == "out/jobs.txt":
        return dest / "slurm" / "jobs.txt"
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
