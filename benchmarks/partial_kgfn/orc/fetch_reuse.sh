#!/bin/bash
# ON THE RUNNER, from the repo root: bring PR 468's powder-reuse EIFN runs (reuse_eifn.sh, ORC
# session of 2026-12-27) into benchmarks/partial_kgfn/orc/results_reuse/ over the open `ssh orc`
# connection, as fetch_pkgfn.sh does: one tar stream of out/reuse, out/repro_stored (the stored EIFN
# arm rerun through step3.py, job 16761818; without its copies of C's committed initial fits and
# optimum.json), out/slurm, out/jobs.txt and env/,
# every member hashed on ORC as it is in the stream and checked after unpacking, nothing written on
# ORC; a scrub gate for the ORC user, user id, home path and compute-node names; the results and
# steps files gzipped (-n, so every fetch makes the same bytes); and MANIFEST.csv with every file,
# ORC's sha256 (of the decompressed file, for the gzipped ones) and where each copy lives. It can
# run at any time: a seed's result appears when it ends, its steps file and log grow as it runs.
#   RUN_REMOTE=dal_hpc/runs/468-51898553838 bash benchmarks/partial_kgfn/orc/fetch_reuse.sh
set -euo pipefail
RUN_REMOTE="${RUN_REMOTE:-dal_hpc/runs/468-51898553838}"
HERE="benchmarks/partial_kgfn/orc"
DEST="${DEST:-$HERE/results_reuse}"
RCD="~/$RUN_REMOTE"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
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
ssh orc "cd $RCD && tar -cf - --exclude='*.tmp' --exclude='*.cut' --exclude='out/repro_stored/init' --exclude='out/repro_stored/optimum.json' out/reuse \$(test -d out/repro_stored && echo out/repro_stored) out/slurm out/jobs.txt env 2>/dev/null | venv/bin/python -c \"\$(echo $FILTER | base64 -d)\"" \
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

mkdir -p "$DEST"
rsync -a --no-links "$TMP/x/out/reuse/" "$DEST/"
[ -d "$TMP/x/out/repro_stored" ] && rsync -a --no-links "$TMP/x/out/repro_stored/" "$DEST/repro_stored/"
rsync -a --no-links "$TMP/x/out/slurm/" "$DEST/slurm/"
cp "$TMP/x/out/jobs.txt" "$DEST/slurm/jobs.txt"
rsync -a "$TMP/x/env/" "$DEST/env/"
# the session's folder also holds other sessions' Slurm outputs only if they wrote there; keep this one's
find "$DEST/slurm" -type f ! -name 'dal343-reuse-*' ! -name 'dal343-eifn-16761818_*' ! -name 'jobs.txt' -delete

# scrub gate: no ORC username, user id, home path or compute-node name in what is committed
U="$(ssh orc 'id -un' 2>/dev/null | tail -1)"
UID_ORC="$(ssh orc 'id -u' 2>/dev/null | tail -1)"
H_ORC="$(ssh orc 'echo $HOME' 2>/dev/null | tail -1)"
[ -n "$U" ] && [ -n "$UID_ORC" ] && [ -n "$H_ORC" ] || { echo "could not read the ORC user, id or home" >&2; exit 1; }
PAT=(-e "\b$U\b" -e "$H_ORC" -e "/run/user/$UID_ORC\b" -e "\buid=$UID_ORC\b")
{ grep -rlE "${PAT[@]}" "$DEST" 2>/dev/null || true; } | while read -r f; do
    sed -i -E -e "s#$H_ORC#~#g" -e "s#\b$U\b#<user>#g" -e "s#/run/user/$UID_ORC\b#/run/user/<uid>#g" \
        -e "s#\buid=$UID_ORC\b#uid=<uid>#g" "$f"
done
{ grep -rlE ' ON [a-z0-9-]+ CANCELLED' "$DEST/slurm" 2>/dev/null || true; } | while read -r f; do
    sed -i -E 's/ ON [a-z0-9-]+ CANCELLED/ ON (node) CANCELLED/g' "$f"
done
hits=$(grep -rlE "${PAT[@]}" "$DEST" 2>/dev/null | wc -l || true)
echo "scrub gate: $hits files name the ORC user, home or user id"
[ "$hits" -eq 0 ] || { echo "scrub gate failed" >&2; exit 1; }
# reuse_eifn.sbatch's log scrub replaces the user id as a bare number too; say if it took a number
marks=$(grep -rl "<uid>" "$DEST/logs" 2>/dev/null | wc -l || true)
echo "logs with a number taken for the user id: $marks"

# results and steps files: gzipped in the repo, MANIFEST.csv gives the decompressed sha256 (ORC's)
find "$DEST/reuse" -type f \( -name '*.json' -o -name '*.steps.jsonl' \) -exec gzip -n -9 -f {} +
[ -d "$DEST/repro_stored/eifn" ] && find "$DEST/repro_stored/eifn" -type f -name '*.json' -exec gzip -n -9 -f {} +

ign=$(git ls-files --others --ignored --exclude-standard -- "$DEST" | wc -l)
echo "ignore check: $ign files under $DEST are ignored by .gitignore"
[ "$ign" -eq 0 ] || { git ls-files --others --ignored --exclude-standard -- "$DEST" | head; exit 1; }

python3 - "$TMP/x/sums.txt" "$DEST" "$RUN_REMOTE" <<'PY'
import csv, gzip, hashlib, sys
from pathlib import Path
sums = {}
for ln in Path(sys.argv[1]).read_text().splitlines():
    h, p = ln.split(maxsplit=1)
    sums[p.strip()] = h
dest, remote = Path(sys.argv[2]), sys.argv[3]

def repo_path(p: str) -> Path:
    if p.startswith("out/reuse/reuse/"):
        return dest / (p[len("out/reuse/"):] + ".gz")
    if p.startswith("out/repro_stored/eifn/"):
        return dest / (p[len("out/"):] + ".gz")
    if p.startswith("out/repro_stored/"):
        return dest / p[len("out/"):]
    if p.startswith("out/reuse/"):
        return dest / p[len("out/reuse/"):]
    if p == "out/jobs.txt":
        return dest / "slurm" / "jobs.txt"
    if p.startswith("out/slurm/"):
        return dest / "slurm" / p[len("out/slurm/"):]
    return dest / p

rows, bad, changed = [], 0, 0
for p, h in sorted(sums.items()):
    rp = repo_path(p)
    if not rp.exists():
        bad += 1
        rows.append([f"~/{remote}/{p}", "", h, "", "ORC only"])
        continue
    data = rp.read_bytes()
    raw = gzip.decompress(data) if rp.suffix == ".gz" else data
    h_repo = hashlib.sha256(raw).hexdigest()
    if h_repo == h:
        copies = "ORC; repo (this branch" + ("; gzip -n, the sha256 is the decompressed file's)" if rp.suffix == ".gz" else ")")
    else:  # a scrubbed Slurm node name, or a log a running task was still writing
        changed += 1
        copies = f"ORC (sha256 {h}); repo (this branch; differs from ORC's: scrubbed, or written since)"
    rows.append([f"~/{remote}/{p}", len(raw), h_repo, str(rp), copies])
with open(dest / "MANIFEST.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["orc_path", "bytes", "sha256", "repo_path", "copies"])
    w.writerows(rows)
print(f"MANIFEST.csv: {len(rows)} files, {bad} not in the repo, {changed} differing from ORC's copy")
PY
