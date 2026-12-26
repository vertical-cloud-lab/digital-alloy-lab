#!/bin/bash
# ON THE RUNNER, from the repo root: bring issue 464's ORC session (pKGFN on the LPBF network,
# pkgfn_lpbf.sh, run 2026-12-16) into benchmarks/partial_kgfn/orc/results_pkgfn/ over the open
# `ssh orc` connection. Same steps as fetch_followup.sh: one tarball of out/ and env/, every
# file's sha256 checked after the transfer, a scrub gate for the ORC user, user id, home path
# and compute-node names, a .gitignore check, and MANIFEST.csv with every file and its copies.
#   RUN_REMOTE=dal_hpc/runs/464-49681651292 bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
# The follow-up session's folder (PR 468: the reruns of the 23 (a) seeds that died at the file
# quota, 16494002, and the knowledge-gradient fidelity probe) is under /nobackup, outside home;
# RUN_REMOTE may be absolute, with $USER left for ORC's shell to expand (single quotes), and DEST
# keeps it apart from the first session's folder:
#   RUN_REMOTE='/nobackup/autodelete/usr/$USER/dal_hpc/runs/468-50122072171' \
#     DEST=benchmarks/partial_kgfn/orc/results_pkgfn/followup bash benchmarks/partial_kgfn/orc/fetch_pkgfn.sh
# A follow-up session can rerun it at any time: it copies whatever has finished (a run writes its
# JSON only when it ends; the job ids are in slurm/jobs.txt).
# It writes no file on ORC (since 2026-12-17, when ORC's home sat at its 2,000,000-file quota and
# the old pack.tgz/.packx/sums.txt step could not run): a Python filter on ORC reads the tar
# stream, hashes every member as it is in the stream, and passes the stream on gzipped, and the
# runner checks every file it unpacks against those hashes. Hashing the stream rather than the
# files keeps the check exact for logs that running tasks are still writing.
# The initial fits and optimum.json staged on ORC are copies of committed files (C's
# orc/results_followup/c_lpbf/ for pk_lpbf and pk_smoke, results/mcmc_batch/ for the Manu
# reproduction), so they are not copied again; MANIFEST.csv checks their sha256 against the
# committed files instead.
set -euo pipefail
RUN_REMOTE="${RUN_REMOTE:-dal_hpc/runs/464-49681651292}"
HERE="benchmarks/partial_kgfn/orc"
DEST="${DEST:-$HERE/results_pkgfn}"
case "$RUN_REMOTE" in /*) RCD="$RUN_REMOTE" ;; *) RCD="~/$RUN_REMOTE" ;; esac
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# first put back numbers that a job's log scrub took for the user id (unscrub_logs.py's docstring).
# When ORC's home quota refuses every write (Disk quota exceeded, as on 2026-12-17, when even
# rewriting an existing file failed), the same script runs on the runner's copy after the transfer
# instead, and MANIFEST.csv lists the files it changed with ORC's sha256 next to the repo's
UNSCRUB_HERE=0
out_u="$(ssh orc "cd $RCD && venv/bin/python -" < "$HERE/unscrub_logs.py" 2>&1 || true)"
if grep -qE '^unscrub:' <<< "$out_u"; then
    grep -E '^unscrub:' <<< "$out_u"
elif grep -q 'Disk quota exceeded' <<< "$out_u"; then
    echo "unscrub on ORC: refused by the home quota; it runs on the runner's copy instead"
    UNSCRUB_HERE=1
else
    echo "unscrub_logs.py did not run on ORC" >&2; exit 1
fi
# the filter: the whole uncompressed tar in memory (tens of MB), each member's sha256 to stderr
# as "SUM <sha256>  <path>", the stream gzipped to stdout
FILTER="$(base64 -w0 <<'PYF'
import gzip, hashlib, io, sys, tarfile
data = sys.stdin.buffer.read()
with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as tf:
    for m in tf:
        if m.isfile():
            sys.stderr.write(f"SUM {hashlib.sha256(tf.extractfile(m).read()).hexdigest()}  {m.name}\n")
sys.stdout.buffer.write(gzip.compress(data, 6, mtime=0))
PYF
)"
ssh orc "cd $RCD && tar -cf - --exclude='*.tmp' out env 2>/dev/null | venv/bin/python -c \"\$(echo $FILTER | base64 -d)\"" \
    > "$TMP/pack.tgz" 2> "$TMP/filter_err.txt" || true
sed -n 's/^SUM //p' "$TMP/filter_err.txt" | sort -k2 > "$TMP/sums.txt"
[ -s "$TMP/sums.txt" ] || { echo "no member hashes from ORC:" >&2; grep -v '^SUM ' "$TMP/filter_err.txt" | tail -5 >&2; exit 1; }
mkdir -p "$TMP/x"
tar -xzf "$TMP/pack.tgz" -C "$TMP/x"
cp "$TMP/sums.txt" "$TMP/x/sums.txt"
(cd "$TMP/x" && sha256sum -c --quiet sums.txt) || { echo "sha256 mismatch after transfer" >&2; exit 1; }
n_orc=$(wc -l < "$TMP/sums.txt"); n_tar=$(cd "$TMP/x" && find out env -type f | wc -l)
echo "transfer: $n_orc files hashed on ORC (from the tar stream), $n_tar unpacked, every sha256 matched"
[ "$n_orc" -eq "$n_tar" ] || { echo "file counts differ" >&2; exit 1; }
: > "$TMP/restored.txt"
if [ "$UNSCRUB_HERE" -eq 1 ]; then
    (cd "$TMP/x" && python3 "$OLDPWD/$HERE/unscrub_logs.py")
    (cd "$TMP/x" && find out env -type f -print0 | sort -z | xargs -0 sha256sum) > "$TMP/sums_after.txt"
    # the files it changed: their ORC copies keep the scrub marks until a fetch can unscrub there
    diff <(sort "$TMP/sums.txt") <(sort "$TMP/sums_after.txt") | sed -n 's/^> [0-9a-f]\{64\}  //p' > "$TMP/restored.txt" || true
    echo "unscrub on the runner: $(wc -l < "$TMP/restored.txt") files changed"
fi

mkdir -p "$DEST"
# --no-links: symbolic links are left out (the replay check's out/replay_test links the session's
# initial fits and optimum.json, which are copies of committed files; the stream hashes files only)
for item in "$TMP/x/out/"*/; do
    name="$(basename "$item")"
    case "$name" in
    slurm) rsync -a --no-links "$item" "$DEST/slurm/" ;;
    pk_lpbf|pk_smoke|pk_probe|manu_repro)
        rsync -a --no-links --exclude='init/seed*.json' --exclude='optimum.json' "$item" "$DEST/$name/" ;;
    *) rsync -a --no-links "$item" "$DEST/$name/" ;;
    esac
done
find "$DEST" -type d -empty -delete
rsync -a "$TMP/x/env/" "$DEST/env/"
[ -f "$TMP/x/out/jobs.txt" ] && cp "$TMP/x/out/jobs.txt" "$DEST/slurm/jobs.txt"

# scrub gate: no ORC username, user id, home path or compute-node name in what is committed
U="$(ssh orc 'id -un' 2>/dev/null | tail -1)"
UID_ORC="$(ssh orc 'id -u' 2>/dev/null | tail -1)"
H_ORC="$(ssh orc 'echo $HOME' 2>/dev/null | tail -1)"
# an empty pattern would match every line; stop rather than scrub with one
[ -n "$U" ] && [ -n "$UID_ORC" ] && [ -n "$H_ORC" ] || { echo "could not read the ORC user, id or home" >&2; exit 1; }
# step3.sbatch scrubs a task's logs when the task ends, so the logs of tasks still running
# are scrubbed here (their sha256 then differs from ORC's until a later fetch). The user id is
# matched only where it is one (a /run/user/ path, uid=): as a bare number it also matches the
# runs' costs and times, which must stay as they are (see unscrub_logs.py)
PAT=(-e "\b$U\b" -e "$H_ORC" -e "/run/user/$UID_ORC\b" -e "\buid=$UID_ORC\b")
{ grep -rlE "${PAT[@]}" "$DEST" 2>/dev/null || true; } | while read -r f; do
    sed -i -E -e "s#$H_ORC#~#g" -e "s#\b$U\b#<user>#g" -e "s#/run/user/$UID_ORC\b#/run/user/<uid>#g" \
        -e "s#\buid=$UID_ORC\b#uid=<uid>#g" "$f"
done
# Slurm's own messages (a cancelled or timed-out task) name the compute node
{ grep -rlE ' ON [a-z0-9-]+ CANCELLED' "$DEST/slurm" 2>/dev/null || true; } | while read -r f; do
    sed -i -E 's/ ON [a-z0-9-]+ CANCELLED/ ON (node) CANCELLED/g' "$f"
done
hits=$(grep -rlE "${PAT[@]}" "$DEST" 2>/dev/null | wc -l || true)
echo "scrub gate: $hits files name the ORC user, home or user id"
[ "$hits" -eq 0 ] || { echo "scrub gate failed" >&2; exit 1; }
# a task that ended between unscrub_logs.py and the pack left a scrubbed number: fetch again
marks=$(grep -rlE ", cost <uid>,| in <uid> s " "$DEST" 2>/dev/null | wc -l || true)
[ "$marks" -eq 0 ] || { echo "$marks logs still have a scrubbed number: run this again" >&2; exit 1; }

# pKGFN's results hold every record and step, 0.3-1.5 MB of JSON a run; the repo keeps them
# gzipped (-n: no name or time stamp, so every fetch makes the same bytes), about 5 times
# smaller, and MANIFEST.csv gives the decompressed file's sha256, which is ORC's
for d in "$DEST/pk_lpbf/pkgfn" "$DEST/pk_probe/pkgfn"; do
    [ -d "$d" ] && find "$d" -name '*.json' -type f -exec gzip -n -9 -f {} +
done

ign=$(git ls-files --others --ignored --exclude-standard -- "$DEST" | wc -l)
echo "ignore check: $ign files under $DEST are ignored by .gitignore"
[ "$ign" -eq 0 ] || { git ls-files --others --ignored --exclude-standard -- "$DEST" | head; exit 1; }

python3 - "$TMP/x/sums.txt" "$DEST" "$RUN_REMOTE" "$TMP/restored.txt" <<'PY'
import csv, gzip, hashlib, re, sys
from pathlib import Path
sums = {}
for ln in Path(sys.argv[1]).read_text().splitlines():
    h, p = ln.split(maxsplit=1)
    sums[p.strip()] = h
dest, remote = Path(sys.argv[2]), sys.argv[3]
restored = set(Path(sys.argv[4]).read_text().split()) if len(sys.argv) > 4 else set()
c_lpbf = Path("benchmarks/partial_kgfn/orc/results_followup/c_lpbf")
hosted = Path("benchmarks/partial_kgfn/results/mcmc_batch")

def repo_path(p: str) -> Path:
    """Where the ORC file ``p`` (relative to the run folder) is in the repo."""
    m = re.fullmatch(r"out/(pk_lpbf|pk_smoke|pk_probe)/init/(seed\d+\.json)", p)
    if m:
        return c_lpbf / "init" / m.group(2)
    if re.fullmatch(r"out/(pk_lpbf|pk_smoke|pk_probe)/optimum\.json", p):
        return c_lpbf / "optimum.json"
    m = re.fullmatch(r"out/manu_repro/init/(seed\d+\.json)", p)
    if m:
        return hosted / "init" / m.group(1)
    if p == "out/manu_repro/optimum.json":
        return hosted / "optimum.json"
    if re.fullmatch(r"out/(pk_lpbf|pk_probe)/pkgfn/q\d+/[^/]+\.json", p):
        return dest / (p[len("out/"):] + ".gz")
    if p == "out/jobs.txt":
        return dest / "slurm" / "jobs.txt"
    if p.startswith("out/"):
        return dest / p[len("out/"):]
    if p.startswith("env/"):
        return dest / p
    return dest / "other" / p

import datetime
today = datetime.date.today().isoformat()
rows, bad, node = [], 0, 0
for p, h in sorted(sums.items()):
    rp = repo_path(p)
    data = rp.read_bytes() if rp.exists() else b""
    h_repo = hashlib.sha256(data).hexdigest() if rp.exists() else ""
    if rp.suffix == ".gz" and rp.exists() and hashlib.sha256(gzip.decompress(data)).hexdigest() == h:
        copies, h_row = "ORC; repo (this branch; gzip -n, the sha256 is the decompressed file's)", h
    elif h_repo == h:
        copies, h_row = "ORC; repo (this branch)", h
    elif p in restored and rp.exists():
        # unscrub_logs.py put back numbers on the runner's copy (ORC's quota refused the write):
        # listed with the repo copy's sha256, and ORC's (still scrubbed) in the note
        sub = gzip.decompress(data) if rp.suffix == ".gz" else data
        copies = (f"ORC (scrubbed numbers; sha256 {h}); repo (this branch; numbers put back by "
                  f"unscrub_logs.py on the runner on {today}, ORC's home quota refused the write)")
        h_row = hashlib.sha256(sub).hexdigest()
    elif b" ON (node) CANCELLED" in data:
        # the Slurm message of a cancelled task, with its compute-node name scrubbed: the repo
        # copy is listed with its own sha256, the ORC original's in the note
        node += 1
        copies = (f"ORC; repo (this branch; a compute-node name replaced with (node) on {today}; "
                  f"the ORC original has sha256 {h})")
        h_row = h_repo
    else:
        bad += 1
        print(f"not in the repo with this sha256: {p}", file=sys.stderr)
        copies, h_row = "ORC only", h
    where = remote.replace("$USER", "<user>") if remote.startswith("/") else f"~/{remote}"
    rows.append([f"{where}/{p}", len(data) if rp.exists() else "", h_row, str(rp), copies])
with open(dest / "MANIFEST.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["orc_path", "bytes", "sha256", "repo_path", "copies"])
    w.writerows(rows)
print(f"MANIFEST.csv: {len(rows)} files, {bad} not in the repo with a matching sha256, "
      f"{node} with a compute-node name scrubbed")
PY
