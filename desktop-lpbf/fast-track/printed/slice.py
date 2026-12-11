"""In-house print times and filament for the FT-1 printing study (PR 294, 2026-12-11): PrusaSlicer's CLI on the fab
pieces' STLs (../fab/parts.py), with speeds and accelerations set near a Bambu Lab H2D's for engineering filaments
(volumetric flow capped at 12 mm3/s, 8 mm3/s for the carbon-filled grades). PrusaSlicer's estimate, not Bambu
Studio's: treat it as +-30 %.

    /tmp/venv312/bin/python desktop-lpbf/fast-track/printed/slice.py      # needs prusa-slicer on PATH

Writes out/slice.csv. STLs are exported to /tmp/printed-slice/ (not committed).
"""
from __future__ import annotations

import csv
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "fab"))
sys.path.insert(0, str(HERE.parent / "cad"))
import cadquery as cq  # noqa: E402

TMP = pathlib.Path("/tmp/printed-slice")

# profile: layer, perimeters, infill %, flow cap (mm3/s), density g/cm3 (the material printed)
PROFILES = {
    "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid": dict(lh=0.2, per=5, inf=40, flow=8.0, rho=1.25),
    "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid": dict(lh=0.2, per=3, inf=25, flow=12.0, rho=1.20),
    "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid": dict(lh=0.28, per=2, inf=10, flow=15.0, rho=1.24),
    "fine (PC / PETG, 0.2 mm nozzle), 0.1 mm, 3 walls, 30 %": dict(lh=0.1, per=3, inf=30, flow=4.0, rho=1.20, nozzle=0.2),
}

JOBS = [  # (piece, qty, profile, why)
    ("MK-18a", 1, "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid", "S1 guide-laser target stand: print"),
    ("MK-20a", 1, "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid", "camera post foot: print"),
    ("MK-20c", 3, "fine (PC / PETG, 0.2 mm nozzle), 0.1 mm, 3 walls, 30 %", "Scheimpflug wedges, C-mount: print"),
    ("MK-17b", 1, "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid", "FT-0 lead terminal bracket: print"),
    ("MK-28d", 1, "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid", "T3 hopper arm: rejected by FEA"),
    ("MK-28e", 1, "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid", "T3 carriage bracket: rejected"),
    ("MK-08d", 1, "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid", "Ø40 hopper arm: rejected by FEA"),
    ("MK-08e", 1, "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid", "Ø40 carriage bracket: rejected"),
    ("MK-15b", 1, "structural CF (PPA-CF / PA6-CF), 0.2 mm, 5 walls, 40 % gyroid", "piston riser: rejected"),
    ("MK-27a", 1, "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid", "T3 nozzle: cold-flow prototype only"),
    ("MK-27c", 1, "general (PC / PETG / ASA), 0.2 mm, 3 walls, 25 % gyroid", "T3 collector: cold-flow prototype only"),
    ("MK-02a", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "window ring: fit-check copy"),
    ("MK-02d", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "slide holder base: fit-check copy"),
    ("MK-02e", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "slide holder cover: fit-check copy"),
    ("MK-10a", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "beam tube half-shells: fit-check copy"),
    ("MK-24", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "T3 well block: fit-check copy (bed swap, "
                                                                          "recoater path)"),
    ("MK-25", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "T3 heater plate: fit-check copy"),
    ("MK-01", 1, "fit check (PLA / PETG), 0.28 mm, 2 walls, 10 % gyroid", "deck: fit-check copy / drill template"),
]


def export(pid):
    import parts as F
    pcs = {p.pid: p for p in F.build_all()} if not hasattr(export, "cache") else export.cache
    export.cache = pcs
    pc = pcs[pid]
    s = pc.solid
    if isinstance(s, cq.Compound) or s.ShapeType() == "Compound":
        s = cq.Workplane().add(s).combine().val() if len(list(s.Solids())) > 1 else list(s.Solids())[0]
    TMP.mkdir(parents=True, exist_ok=True)
    path = TMP / f"{pid}.stl"
    cq.exporters.export(cq.Workplane().add(pc.solid), str(path), tolerance=0.02, angularTolerance=0.1)
    return path


def slice_one(stl, prof, out):
    p = PROFILES[prof]
    noz = p.get("nozzle", 0.4)
    cmd = ["prusa-slicer", "--export-gcode", "--nozzle-diameter", str(noz), "--filament-diameter", "1.75",
           "--layer-height", str(p["lh"]), "--first-layer-height", str(max(p["lh"], 0.2)),
           "--perimeters", str(p["per"]), "--top-solid-layers", "5", "--bottom-solid-layers", "4",
           "--fill-density", f"{p['inf']}%", "--fill-pattern", "gyroid", "--max-volumetric-speed", str(p["flow"]),
           "--max-print-speed", "300", "--perimeter-speed", "150", "--external-perimeter-speed", "100",
           "--infill-speed", "200", "--solid-infill-speed", "150", "--top-solid-infill-speed", "100",
           "--travel-speed", "400", "--default-acceleration", "6000", "--perimeter-acceleration", "4000",
           "--infill-acceleration", "8000", "--first-layer-speed", "40", "--bridge-speed", "60",
           "--bed-shape", "0x0,350x0,350x320,0x320", "--max-print-height", "325", "--gcode-flavor", "marlin2",
           "--machine-max-acceleration-extruding", "12000", "--machine-max-acceleration-x", "12000",
           "--machine-max-acceleration-y", "12000", "--machine-max-feedrate-x", "800",
           "--machine-max-feedrate-y", "800", "--support-material", "--support-material-auto",
           "--support-material-threshold", "40", "--center", "175,160", "--output", str(out), str(stl)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if r.returncode != 0 or not out.exists():
        return None
    g = out.read_text(errors="ignore")
    t = re.search(r"estimated printing time \(normal mode\) = (.+)", g)
    v = re.search(r"filament used \[cm3\] = ([\d.]+)", g)
    tt = t.group(1).strip() if t else ""
    h = sum(float(n) * {"d": 24, "h": 1, "m": 1 / 60, "s": 1 / 3600}[u] for n, u in re.findall(r"(\d+)([dhms])", tt))
    return dict(time=tt, hours=round(h, 2), cm3=float(v.group(1)) if v else None)


def main():
    rows = []
    for pid, qty, prof, why in JOBS:
        stl = export(pid)
        out = TMP / f"{pid}.gcode"
        r = slice_one(stl, prof, out)
        if r is None:
            print("slice failed", pid)
            continue
        rho = PROFILES[prof]["rho"]
        rows.append(dict(piece=pid, qty=qty, profile=prof, why=why, hours_each=r["hours"], hours_total=round(r["hours"] * qty, 2),
                         filament_cm3_each=round(r["cm3"], 1), filament_g_total=round(r["cm3"] * rho * qty, 0)))
        print(rows[-1], flush=True)
    out = HERE / "out" / "slice.csv"
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
