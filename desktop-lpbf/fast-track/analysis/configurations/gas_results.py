"""Gas flow for the configuration comparison: the one writer of out/configurations/gas/results.json (PR 294).

results.json holds {"records": [...], "convergence": [...], "meta": {...}}. Each script that adds to it calls
put(tag, records=..., convergence=..., meta=...): everything an earlier call wrote under the same tag is replaced, the
rest is kept, and the file is written to a temporary name and renamed, so it is valid JSON at every moment.

A record is {"config", "metric", "value", "unit", "status", "source", "note"} plus, where a configuration has more
than one row for a metric, "variant" (e.g. "as drawn", "fix: 3 screens + pin"), "mesh" (coarse / medium / fine),
"cells", "flow_L_min" and "headline" (true on the one row per config and metric that the comparison should quote).
"""
from __future__ import annotations

import json
import os
import pathlib

HERE = pathlib.Path(__file__).resolve().parent                 # .../fast-track/analysis/configurations
FT = HERE.parents[1]
OUT = FT / "analysis" / "out" / "configurations" / "gas"
F = OUT / "results.json"

CONFIGS = ("FT-0", "FT-1-d40", "FT-1T3", "FT-1V")
PICKUP_LO, PICKUP_HI = 0.0525, 0.1179       # Pa, Shao & Lu (2000) for loose 63 um AlSi10Mg in argon (cfd.json)


def load() -> dict:
    if F.exists():
        return json.loads(F.read_text())
    return {"records": [], "convergence": [], "meta": {}}


def save(d: dict):
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = F.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(d, indent=1, default=float) + "\n")
    os.replace(tmp, F)


def rec(config, metric, value, unit, status, source, note="", **extra) -> dict:
    assert config in CONFIGS + ("all",), config
    assert status in ("simulated", "from repo", "hand calculation", "estimate"), status
    if isinstance(value, float):
        value = float(f"{value:.5g}")
    r = dict(config=config, metric=metric, value=value, unit=unit, status=status, source=source, note=note)
    r.update({k: v for k, v in extra.items() if v is not None})
    return r


def put(tag: str, records=None, convergence=None, meta=None):
    d = load()
    d.setdefault("records", [])
    d.setdefault("convergence", [])
    d.setdefault("meta", {})
    if records is not None:
        d["records"] = [r for r in d["records"] if r.get("tag") != tag] + [dict(r, tag=tag) for r in records]
    if convergence is not None:
        d["convergence"] = [r for r in d["convergence"] if r.get("tag") != tag] + [dict(r, tag=tag) for r in convergence]
    if meta:
        for k, v in meta.items():
            if isinstance(v, dict) and isinstance(d["meta"].get(k), dict):
                d["meta"][k].update(v)
            else:
                d["meta"][k] = v
    save(d)
    return d
