#!/bin/bash
# ON THE RUNNER, from the repo root: bring this session's ORC results into
# benchmarks/partial_kgfn/orc/results/ over the open `ssh orc` connection, check every
# file's sha256 against ORC, check that nothing names the ORC user, and write MANIFEST.csv.
#   RUN_REMOTE=dal_hpc/runs/343-48943363625 bash benchmarks/partial_kgfn/orc/fetch.sh
set -euo pipefail
RUN_REMOTE="${RUN_REMOTE:?the run folder on ORC, relative to the home folder}"
HERE="benchmarks/partial_kgfn/orc"
DEST="$HERE/results"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# one tarball of out/ and env/, and the sha256 of every file in it as packed (running jobs keep
# writing their logs, so the sums are taken from the tarball's contents, not the live files)
ssh orc "bash -lc 'cd ~/$RUN_REMOTE && rm -rf .packx && tar -czf pack.tgz --exclude=\"*.tmp\" out env && mkdir .packx && tar -xzf pack.tgz -C .packx && (cd .packx && find out env -type f -print0 | sort -z | xargs -0 sha256sum) > sums.txt && rm -rf .packx'" > /dev/null 2>&1
scp -q "orc:$RUN_REMOTE/pack.tgz" "orc:$RUN_REMOTE/sums.txt" "$TMP/"
mkdir -p "$TMP/x"
tar -xzf "$TMP/pack.tgz" -C "$TMP/x"
cp "$TMP/sums.txt" "$TMP/x/sums.txt"
(cd "$TMP/x" && sha256sum -c --quiet sums.txt) || { echo "sha256 mismatch after transfer" >&2; exit 1; }

# into the repo: results, logs, provenance, the new initial fits (seeds 0-11 are the hosted
# run's, already in results/mcmc_batch/init), Slurm output, smoke tests and the environment lock
mkdir -p "$DEST"
[ -d "$TMP/x/out/step3" ] && rsync -a --exclude='init/seed[0-9].json' --exclude='init/seed1[01].json' \
    "$TMP/x/out/step3/" "$DEST/step3/"
for part in step3_hd8 scaling wilson wilson_logmax batch_check grad_check grad_check2; do
    [ -d "$TMP/x/out/$part" ] && rsync -a "$TMP/x/out/$part/" "$DEST/$part/"
done
mkdir -p "$DEST/smoke" "$DEST/slurm" "$DEST/env"
for part in smoke smoke2 wilson_smoke smoke_local; do
    [ -d "$TMP/x/out/$part" ] && rsync -a --exclude='init/seed0.json' "$TMP/x/out/$part/" "$DEST/smoke/$part/"
done
rsync -a "$TMP/x/out/slurm/" "$DEST/slurm/"
rsync -a "$TMP/x/env/" "$DEST/env/"
[ -f "$TMP/x/out/jobs.txt" ] && cp "$TMP/x/out/jobs.txt" "$DEST/slurm/jobs.txt"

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

# MANIFEST.csv: every file, its size and sha256, and where each copy lives
python3 - "$TMP/x/sums.txt" "$DEST" "$RUN_REMOTE" <<'PY'
import csv, hashlib, re, sys
from pathlib import Path
sums = {}
for ln in Path(sys.argv[1]).read_text().splitlines():
    h, p = ln.split(maxsplit=1)
    sums[p.strip()] = h
dest = Path(sys.argv[2])
hosted_init = Path("benchmarks/partial_kgfn/results/mcmc_batch/init")

def repo_path(p: str) -> Path:
    """Where fetch.sh put the ORC file ``p`` (relative to the run folder) in the repo."""
    m = re.fullmatch(r"out/(step3|smoke|smoke2|smoke_local)/init/seed(\d+)\.json", p)
    if m and (m.group(1) == "step3" and int(m.group(2)) < 12 or m.group(1) != "step3"):
        return hosted_init / f"seed{m.group(2)}.json"  # the hosted run's fits, copied to ORC
    for part in ("step3_hd8", "step3", "scaling", "wilson_logmax", "wilson", "batch_check", "grad_check2", "grad_check"):
        if p.startswith(f"out/{part}/"):
            return dest / part / p[len(f"out/{part}/"):]
    for part in ("smoke2", "smoke", "wilson_smoke", "smoke_local"):
        if p.startswith(f"out/{part}/"):
            return dest / "smoke" / part / p[len(f"out/{part}/"):]
    if p.startswith("out/slurm/"):
        return dest / "slurm" / p[len("out/slurm/"):]
    if p == "out/jobs.txt":
        return dest / "slurm" / "jobs.txt"
    if p.startswith("env/"):
        return dest / "env" / p[len("env/"):]
    return dest / "unmapped" / p

rows = []
for p, h in sorted(sums.items()):
    src = Path(sys.argv[1]).parent / p
    rp = repo_path(p)
    ok = rp.is_file() and hashlib.sha256(rp.read_bytes()).hexdigest() == h
    rows.append({"orc_path": f"~/dal_hpc/runs/{Path(sys.argv[3]).name}/{p}", "bytes": src.stat().st_size,
                 "sha256": h, "repo_path": str(rp) if ok else "",
                 "copies": "ORC; repo (this branch)" if ok else "ORC only"})
with (dest / "MANIFEST.csv").open("w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
only_orc = [r for r in rows if not r["repo_path"]]
print(f"MANIFEST.csv: {len(rows)} files on ORC, {len(rows) - len(only_orc)} with a matching copy in the repo, "
      f"{len(only_orc)} only on ORC, {sum(r['bytes'] for r in rows) / 1e6:.1f} MB")
for r in only_orc[:10]:
    print("  only on ORC:", r["orc_path"])
PY
du -sh "$DEST" | cut -f1
