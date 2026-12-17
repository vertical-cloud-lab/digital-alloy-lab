"""Every model part and made piece in FT-0, FT-1 and FT-1V, tagged with the work area that owns it.

Writes out/inventory.csv (one row a model part name) and out/inventory-fab.csv (one row a made
piece). The solids column sorts each hardware-like part's solids by their oriented bounding box
(three sizes, mm, rounded to 0.5) so a reader can check a count against the drawn geometry.
"""
from __future__ import annotations

import csv
from collections import Counter, defaultdict

import model

AREAS = {
    "frame": "B1 B2 B3 B4 B5 B6 B7 B9 B10 E4 C6b L12".split(),
    "enclosure-optics": "E1 E2 E3 E5 E6 E7 E8 L1 L3 L4 L8 L8b MK-02 MK-09 MK-10 MK-13 MK-14 MK-18 MK-22b MK-31 S5 S6".split(),
    "bed-recoater": ("H1 H4 H4b M1 M1b M1c M1d M2 M3 M4 MK-01 MK-03 MK-04 MK-05 MK-06 MK-07 MK-08 MK-12 MK-15 MK-16 "
                     "MK-17 MK-24 MK-25 MK-26 MK-28 MK-29 MK-30").split(),
    "gas-water": "G1 G1b G1c G2 G2b G3 G3b G4 G5 G6 G7 G8 G9 G10 G10b G10c MK-11 MK-27 L9 L10 L11".split(),
    "electrical": "C1 C2 C3 C4 C5 C6 C7 H2 H2b H2c H3 H5 L5b L6 L7 M1e S1".split(),
    "monitoring-safety": ("MON1 MON1b MON2 MON3 MON4 MON5 MON6 MON7 MON8 MON8b MON9 MON10 MK-19 MK-20 MK-21 MK-22 L9b "
                          "S2 S3 S4 S10 S11 S13 S14 S15 S16 S17 S18 S19 S20 S21 S22 S23 S24 S25 S26 S27 S28 P1").split(),
    "stock-services": "F1 F1t F1e F2b F2d".split(),
}
AREA_OF = {pid: a for a, pids in AREAS.items() for pid in pids}


def area_of(pid: str) -> str:
    if pid in AREA_OF:
        return AREA_OF[pid]
    if pid.startswith("MK-"):
        base = pid[:5]
        return AREA_OF.get(base, "stock-services")
    return "unassigned"


def solids_summary(rows: list[dict]) -> str:
    c = Counter()
    for s in rows:
        dims = tuple(round(float(s[k]) * 2) / 2 for k in ("l0", "l1", "l2"))
        c[dims] += 1
    return "; ".join(f"{k} x {d[0]:g}x{d[1]:g}x{d[2]:g}" for d, k in sorted(c.items(), key=lambda x: (-x[1], x[0])))


def main() -> None:
    rows = model.model_rows()
    cp = model.config_parts(rows)
    sol = defaultdict(list)
    for s in csv.DictReader(open(model.OUT / "model-solids.csv")):
        sol[(s["build"], s["name"])].append(s)
    names = sorted({n for d in cp.values() for n in d})
    out = []
    for n in names:
        builds = {}
        for cfg in model.CONFIGS:
            builds.update(cp[cfg].get(n, {}))
        r0 = next(iter(builds.values()))
        # the build with the most solids stands for the part
        bmax = max(builds, key=lambda b: int(builds[b]["n_solids"] or 0))
        row = {
            "area": area_of(r0["pid"]), "pid": r0["pid"], "name": n, "sub": r0["sub"], "group": r0["group"],
            "builds": " ".join(sorted(builds)),
        }
        for cfg in model.CONFIGS:
            d = cp[cfg].get(n)
            row[f"in_{cfg}"] = int(bool(d))
            row[f"solids_{cfg}"] = max((int(r["n_solids"] or 0) for r in d.values()), default=0) if d else 0
        row["solids_sizes"] = solids_summary(sol.get((bmax, n)) or sol.get(("*", n), []))
        out.append(row)
    out.sort(key=lambda r: (r["area"], r["pid"], r["name"]))
    with open(model.OUT / "inventory.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    fp = list(csv.DictReader(open(model.OUT / "fab-pieces.csv")))
    fout = []
    for p in fp:
        row = {"area": area_of(p["mk"] or p["pid"]), **{k: p[k] for k in ("pid", "mk", "name", "qty", "material", "route", "state", "stock", "stock_pn", "buy", "outside", "n_holes")}}
        for cfg in model.CONFIGS:
            pids = {r["pid"] for d in cp[cfg].values() for r in d.values()}
            row[f"in_{cfg}"] = int(model.fab_in_config(p, cfg, pids))
        fout.append(row)
    with open(model.OUT / "inventory-fab.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fout[0]))
        w.writeheader()
        w.writerows(fout)
    print(f"{len(out)} model part names, {len(fout)} made pieces")
    print(Counter(r["area"] for r in out))


if __name__ == "__main__":
    main()
