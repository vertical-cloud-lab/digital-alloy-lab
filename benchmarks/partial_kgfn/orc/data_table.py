"""The data table that ends each ORC report (CLAUDE.md, "ORC provenance and archiving").

Reads a session's ``MANIFEST.csv`` (written by ``fetch.sh`` or ``fetch_fixed_fantasy.sh``:
every file of the session on ORC, its size and sha256, and where a copy with the same sha256
lives) and prints one row per folder: files, bytes, a digest of the folder (the sha256 of its
sorted ``sha256  path`` lines, so one value pins every file in it), and where the copies are.
Per-file sizes and hashes are in the manifest itself. Run from the repo root::

    python benchmarks/partial_kgfn/orc/data_table.py                        # results/, the first session
    python benchmarks/partial_kgfn/orc/data_table.py results_fixed_fantasy  # the second session
"""

from __future__ import annotations

import csv
import hashlib
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def folder_of(orc_path: str, run: str) -> str:
    rel = orc_path.split(f"{run}/", 1)[1]
    parts = rel.split("/")
    if parts[0] == "out" and len(parts) > 2:
        sub = parts[2] if parts[1] in ("step3", "step3_hd8") and len(parts) > 3 else ""
        return "/".join(parts[:2] + ([sub] if sub else []))
    return "/".join(parts[:2]) if len(parts) > 2 else parts[0]


def main(folder: str = "results") -> None:
    man = HERE / folder / "MANIFEST.csv"
    rows = list(csv.DictReader(man.open()))
    run = re.search(r"runs/([^/]+)/", rows[0]["orc_path"]).group(1)
    groups: dict = defaultdict(list)
    for r in rows:
        groups[folder_of(r["orc_path"], run)].append(r)
    print(f"| folder on ORC (`~/dal_hpc/runs/{run}/`) | files | size | sha256 digest (first 16 hex) | copies |")
    print("|---|---|---|---|---|")
    for g in sorted(groups):
        rs = groups[g]
        lines = sorted(f"{r['sha256']}  {r['orc_path'].split(f'{run}/', 1)[1]}" for r in rs)
        dig = hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]
        size = sum(int(r["bytes"]) for r in rs)
        copies = sorted({r["copies"] for r in rs})
        print(f"| `{g}` | {len(rs)} | {size / 1e6:.2f} MB | `{dig}` | {'; '.join(copies)} |")
    total = sum(int(r["bytes"]) for r in rows)
    only = [r for r in rows if "repo" not in r["copies"]]
    mdig = hashlib.sha256(man.read_bytes()).hexdigest()
    print(f"| **total** | {len(rows)} | {total / 1e6:.1f} MB | `MANIFEST.csv` sha256 `{mdig[:16]}` "
          f"({man.stat().st_size / 1e6:.2f} MB) | {len(only)} files only on ORC |")


if __name__ == "__main__":
    main(*sys.argv[1:2])
