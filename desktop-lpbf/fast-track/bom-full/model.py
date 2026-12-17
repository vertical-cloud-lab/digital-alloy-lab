"""Which model parts belong to each configuration, read from collect.py's out/ tables.

A configuration is the union of some builds' parts, by part name: a part that appears in several
builds counts once, at its largest count. This follows parts.csv's FT0 / FT1 / FT1V columns:

- FT-0 is S1 + S2 + FT-0.
- FT-1 is S1 + S2 + FT-1 with each of its three beds (T3, Ø40, Ø25): it grows from S2 and does not
  order FT-0's own parts (G1, G3, H2, H2c, M4 and MK-17 have FT1 = 0 in parts.csv).
- FT-1V is S1 + FT-1V, plus S2's beam dump and its stand (L9, MK-31), which parts.csv counts for
  FT-1V too. The rest of S2 is the box, which FT-1V does not have.

A part whose parts.csv row has a quantity of 0 in every configuration is an option and is dropped (L9b,
the step-response fixture), and so is a made part named for the other enclosure (a "box" piece in
FT-1V, a "cube" piece in FT-0 or FT-1).
"""
from __future__ import annotations

import csv
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
FT = HERE.parent

BUILDS = {
    "FT-0": ["S1", "S2", "FT-0"],
    "FT-1": ["S1", "S2", "FT-1/t3", "FT-1/d40", "FT-1/d25"],
    "FT-1V": ["S1", "FT-1V"],
}
EXTRA = {"FT-1V": [("S2", {"L9", "MK-31"})]}
CONFIGS = list(BUILDS)
PCOL = {"FT-0": "FT0", "FT-1": "FT1", "FT-1V": "FT1V"}


def parts_csv() -> dict[str, dict]:
    return {r["id"]: r for r in csv.DictReader(open(FT / "parts.csv"))}


def model_rows() -> list[dict]:
    return list(csv.DictReader(open(OUT / "model-parts.csv")))


def _qty0(pc: dict, pid: str, cfg: str) -> bool:
    """An option parts.csv buys in no configuration (L9b). A row with a quantity in some configuration is
    not dropped from the others: their builds draw what they need, under that id or not (FT-1's builds
    draw G3 fittings although parts.csv prices FT-1's gas plumbing as G3b)."""
    r = pc.get(pid)
    if not r:
        return False
    try:
        return all(float(r[c] or 0) == 0 for c in PCOL.values())
    except ValueError:
        return False


def _wrong_enclosure(pid: str, name: str, cfg: str) -> bool:
    if not pid.startswith("MK-"):
        return False
    n = name.lower()
    box, cube = bool(re.search(r"\bbox\b", n)), bool(re.search(r"\bcube\b", n))
    return (box and not cube) if cfg == "FT-1V" else (cube and not box)


def config_parts(rows: list[dict] | None = None, pc: dict | None = None) -> dict[str, dict[str, dict[str, dict]]]:
    """{config: {part name: {build: row}}} with the exclusions above applied."""
    rows = rows if rows is not None else model_rows()
    pc = pc if pc is not None else parts_csv()
    byb = defaultdict(list)
    for r in rows:
        byb[r["build"]].append(r)
    out = {}
    for cfg in CONFIGS:
        d = defaultdict(dict)
        sel = [(b, None) for b in BUILDS[cfg]] + EXTRA.get(cfg, [])
        for b, only in sel:
            for r in byb[b]:
                if not r["pid"]:
                    continue  # keep-out zones and other non-physical volumes
                if only is not None and r["pid"] not in only:
                    continue
                if _qty0(pc, r["pid"], cfg) or _wrong_enclosure(r["pid"], r["name"], cfg):
                    continue
                d[r["name"]][b] = r
        out[cfg] = dict(d)
    return out


def fab_in_config(piece: dict, cfg: str, model_pids: set[str]) -> bool:
    """Whether a fab/parts.py piece is made for a configuration."""
    st = piece["state"]
    states = {
        "FT-0": {"S1", "S2", "FT-0"},
        "FT-1": {"S1", "S2", "FT-0", "FT-1", "FT-1T3"},
        "FT-1V": {"S1", "S2", "FT-0", "FT-1", "FT-1V"},
    }[cfg]
    if st not in states:
        return False
    if _wrong_enclosure(piece["mk"] or "MK-", piece["name"], cfg):
        return False
    mk = piece["mk"]
    return (not mk) or mk in model_pids
