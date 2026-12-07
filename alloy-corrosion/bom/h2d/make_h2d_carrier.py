#!/usr/bin/env python3
"""A small H2D plate of the v2 electrode carrier (P02), sliced for the 0.4 mm and the 0.2 mm nozzle.

Ben on #264 (2026-12-07): the printer has trouble with P02's legs. ../../copper/cad/cad_cu_cell.py now draws v2, whose
legs are 50 degree arcs merged into the sleeve at the top (../../copper/cad/carrier_check.py). This script lays out
four of them, turned over as every plate prints them (plug on the bed, legs up), 100 % infill, no supports, and
slices the plate in white PETG for the left nozzle twice: on the 0.4 mm nozzle at 0.12 mm layers, and on the 0.2 mm
nozzle at 0.10 mm. It then reads each G-code back, carrier by carrier, to check that every leg is printed to its
full height, how many lines wide each zone is, and how long each layer of the free legs takes.

It reuses make_h2d_plate.py's layout checks and preset handling, and ../a1-mini/make_plates.py's parts.

    python make_h2d_carrier.py --bambu /tmp/bambu/squashfs-root

Writes carrier-v2/: for each nozzle the project (.3mf) and the file to print (.gcode.3mf), plate.json and
sliced.png (one carrier's toolpaths at four heights, for each nozzle).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_h2d_plate as h2d  # noqa: E402

a1 = h2d.a1
OUT = HERE / "carrier-v2"
COUNT = 4
# Four carriers 20 mm apart in the middle of the bed: the BOM's three and a spare.
ITEMS = [("carrier", 160, 150, 0), ("carrier", 180, 150, 0), ("carrier", 160, 170, 0), ("carrier", 180, 170, 0)]
NOZZLES = {
    "0.4": dict(machine="Bambu Lab H2D 0.4 nozzle", process="0.12mm Fine @BBL H2D",
                filament="Bambu PETG Basic @BBL H2D 0.4 nozzle"),
    "0.2": dict(machine="Bambu Lab H2D 0.2 nozzle", process="0.10mm Standard @BBL H2D 0.2 nozzle",
                filament="Bambu PETG Basic @BBL H2D 0.2 nozzle"),
}
# Heights in the print (turned over: z_print = 7.3 - z_C, the plug's top on the bed). The free legs start where they
# leave the sleeve (C z 0.5), the seat is C z -1.998..-1.598 and the tips end at C z -3.8.
Z_PLUG = 7.3
ZONES = {"merged into the sleeve": (Z_PLUG - 3.7, Z_PLUG - 0.5), "above the coil, 0.9 mm": (Z_PLUG - 0.5, Z_PLUG + 1.598),
         "the seat": (Z_PLUG + 1.598, Z_PLUG + 1.998), "along the coil, 0.5 mm": (Z_PLUG + 1.998, Z_PLUG + 3.8)}
LEG_ANGLES_PRINT = (60.0, 180.0, 300.0)  # turned over about x: polar angle a goes to -a, and the set maps to itself


def slice_plate(items, nozzle, bambu: Path, work: Path):
    cfg = NOZZLES[nozzle]
    h2d.MACHINE, h2d.PROCESS, h2d.FILAMENT = cfg["machine"], cfg["process"], cfg["filament"]
    presets, model_id = h2d.flatten_presets(bambu, work)
    proc = json.loads(presets["process"].read_text())
    proc.update({"enable_support": "0"})
    presets["process"].write_text(json.dumps(proc, indent=1))
    app = bambu / "AppRun"
    stl_dir = work / "stl"
    stl_dir.mkdir()
    names = []
    for it in items:
        f = stl_dir / f"{it['name']}.stl"
        it["mesh"].export(f)
        names.append(f.name)
    settings = ["--load-settings", f"{presets['machine']};{presets['process']}", "--load-filaments",
                str(presets["filament"]), *h2d.NOZZLES]
    side = ["--filament-map-mode", "Manual", "--filament-map", str(h2d.PRINT_WITH)]
    raw = work / "raw"
    raw.mkdir()
    a1.run([app, "--arrange", "0", "--orient", "0", *settings, *side, "--outputdir", raw, "--export-3mf", "p.3mf",
            *names], stl_dir)
    with zipfile.ZipFile(raw / "p.3mf") as z:
        ms = z.read("Metadata/model_settings.config").decode()
    for it in items:
        pat = f'(<object id="\\d+">\\s*<metadata key="name" value="{re.escape(it["name"])}\\.stl"/>)'
        ms, n = re.subn(pat, lambda mm: mm.group(1) + '\n    <metadata key="sparse_infill_density" value="100%"/>', ms)
        assert n == 1, it["name"]
    ms, n = re.subn(r'<metadata key="plater_name" value="[^"]*"/>',
                    f'<metadata key="plater_name" value="P02 carrier v2, {nozzle} mm nozzle"/>', ms)
    assert n == 1
    ms, n = re.subn(r'<metadata key="filament_map_mode" value="[^"]*"/>',
                    '<metadata key="filament_map_mode" value="Manual"/>\n'
                    f'    <metadata key="filament_maps" value="{h2d.PRINT_WITH}"/>', ms)
    assert n == 1
    stem = f"h2d-carrier-v2-{nozzle}"
    project = OUT / f"{stem}.3mf"
    a1.rezip(raw / "p.3mf", project, {"Metadata/model_settings.config": ms.encode()})
    sliced = work / "sliced"
    sliced.mkdir()
    a1.run([app, "--slice", "0", *settings, *side, "--outputdir", sliced, "--export-3mf", "s.gcode.3mf", str(project)], work)
    with zipfile.ZipFile(sliced / "s.gcode.3mf") as z:
        info = z.read("Metadata/slice_info.config").decode()
        gcode = z.read("Metadata/plate_1.gcode").decode()
        proj = json.loads(z.read("Metadata/project_settings.config"))
    info, k = re.subn(r'(key="printer_model_id" value=")[^"]*(")', rf"\g<1>{model_id}\g<2>", info)
    assert k == 1
    a1.rezip(sliced / "s.gcode.3mf", OUT / f"{stem}.gcode.3mf", {"Metadata/slice_info.config": info.encode()})
    meta = dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', info))
    s = {"file": f"{stem}.gcode.3mf", "project": f"{stem}.3mf", **cfg,
         "slicer_version": re.search(r'X-BBL-Client-Version" value="([^"]+)"', info).group(1),
         "time_min": round(float(meta["prediction"]) / 60, 1), "filament_g": float(meta["weight"]),
         "nozzle": h2d.NOZZLE_SIDE.get(int(meta["filament_maps"].split()[0]), "?"),
         "nozzle_mm": [float(v) for v in proj["nozzle_diameter"]], "layer_height_mm": float(proj["layer_height"]),
         "line_width_mm": {k_: proj.get(k_) for k_ in ("outer_wall_line_width", "inner_wall_line_width")},
         "slow_down_min_layer_time_s": proj.get("slow_down_layer_time"), "support": proj.get("enable_support"),
         "bed": proj.get("curr_bed_type"),
         "nozzle_temp_C": int(re.search(r"^; nozzle_temperature = (\d+)", gcode, re.M).group(1)),
         "bed_temp_C": int(re.search(r"^; textured_plate_temp = (\d+)", gcode, re.M).group(1))}
    assert s["nozzle"] == "left", s["nozzle"]
    return s, gcode


def layers(gcode):
    """Per layer: z, its extrusion segments (x0, y0, x1, y1) and the time its moves take at their feed rates. Arcs
    (G2/G3, which the slicer uses on curved walls) are split into 10-degree chords."""
    out, z, segs, x, y, f, t = [], None, [], 0.0, 0.0, 1000.0, 0.0
    for line in gcode.splitlines():
        if line.startswith("; Z_HEIGHT:"):
            if z is not None:
                out.append((z, segs, t))
            z, segs, t = float(line.split(":")[1]), [], 0.0
            continue
        if not line.startswith(("G1 ", "G0 ", "G2 ", "G3 ")):
            continue
        d = dict(re.findall(r"([XYZEFIJ])(-?[\d.]+)", line.split(";")[0]))
        if "F" in d:
            f = float(d["F"])
        nx, ny = float(d.get("X", x)), float(d.get("Y", y))
        pts = [(x, y), (nx, ny)]
        if line.startswith(("G2 ", "G3 ")) and ("I" in d or "J" in d):
            cx_, cy_ = x + float(d.get("I", 0)), y + float(d.get("J", 0))
            rr = math.hypot(x - cx_, y - cy_)
            a0, a1 = math.atan2(y - cy_, x - cx_), math.atan2(ny - cy_, nx - cx_)
            if line.startswith("G2 "):  # clockwise
                while a1 >= a0:
                    a1 -= 2 * math.pi
            else:
                while a1 <= a0:
                    a1 += 2 * math.pi
            n = max(1, int(abs(a1 - a0) / math.radians(10)) + 1)
            pts = [(cx_ + rr * math.cos(a0 + (a1 - a0) * k / n), cy_ + rr * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
        dist = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1))
        if z is not None and f > 0:
            t += dist / (f / 60.0)
        if z is not None and "E" in d and float(d["E"]) > 0 and dist > 0 and not line.startswith("G0"):
            segs += [(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1]) for k in range(len(pts) - 1)]
        x, y = nx, ny
    if z is not None:
        out.append((z, segs, t))
    return out


def leg_report(gcode, items):
    """For each carrier and zone: the legs' top z, and the extruded length per leg per layer (a 0.5 mm wall shows as
    about one pass of its arc, 2.6 mm, per layer on the 0.4 mm nozzle; two passes on the 0.2 mm nozzle)."""
    L = layers(gcode)
    res = {}
    for it in items:
        cx, cy = it["x"], it["y"]
        top = {a: 0.0 for a in LEG_ANGLES_PRINT}
        per_zone = {zn: [] for zn in ZONES}
        times = []
        for z, segs, t in L:
            if not segs:
                continue
            arr = np.array(segs)
            mx, my = (arr[:, 0] + arr[:, 2]) / 2 - cx, (arr[:, 1] + arr[:, 3]) / 2 - cy
            r = np.hypot(mx, my)
            ang = np.degrees(np.arctan2(my, mx)) % 360
            ln = np.hypot(arr[:, 2] - arr[:, 0], arr[:, 3] - arr[:, 1])
            for a in LEG_ANGLES_PRINT:
                da = np.abs((ang - a + 180) % 360 - 180)
                sel = (r > 2.2) & (r < 3.6) & (da < 32)
                if sel.any():
                    top[a] = max(top[a], z)
                    for zn, (z0, z1) in ZONES.items():
                        if z0 < z <= z1 + 1e-6:
                            per_zone[zn].append(float(ln[sel].sum()))
            if Z_PLUG + 0.5 < z <= Z_PLUG + 3.8 + 1e-6:
                times.append(t)
        res[it["name"]] = {"legs_top_z": {f"{a:.0f}": round(v, 3) for a, v in top.items()},
                           "extruded_mm_per_leg_per_layer": {zn: round(float(np.mean(v)), 2) if v else None
                                                             for zn, v in per_zone.items()}}
    res["plate_layer_time_s_in_the_free_legs"] = [round(min(times), 1), round(max(times), 1)] if times else None
    return res


def draw_sliced(results, gcodes, items, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    it = items[0]
    hs = [("merged into the sleeve", Z_PLUG - 2.0), ("above the coil", Z_PLUG + 0.8), ("the seat", Z_PLUG + 1.8),
          ("along the coil", Z_PLUG + 3.0)]
    fig, axs = plt.subplots(2, 4, figsize=(12, 6.4))
    for ax in axs.ravel():
        ax.set_xlim(-4.6, 4.6); ax.set_ylim(-4.6, 4.6); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("P02 v2 as sliced: one carrier's toolpaths at four heights, drawn at their line width "
                 "(dotted: the reference, the coil's OD and the 8 mm bore)", fontsize=10)
    fig.tight_layout()
    for row, nz in enumerate(("0.4", "0.2")):
        L = layers(gcodes[nz])
        zs = np.array([z for z, _, _ in L])
        w_mm = float(results[nz]["line_width_mm"]["outer_wall_line_width"])
        for col, (name, zt) in enumerate(hs):
            ax = axs[row, col]
            pt_per_mm = ax.get_window_extent().width * 72 / fig.dpi / 9.2
            k = int(np.argmin(np.abs(zs - zt)))
            z, segs, _ = L[k]
            for x0, y0, x1, y1 in segs:
                if max(abs(x0 - it["x"]), abs(y0 - it["y"])) < 5:
                    ax.plot([x0 - it["x"], x1 - it["x"]], [y0 - it["y"], y1 - it["y"]], color="#b5651d",
                            lw=w_mm * pt_per_mm, solid_capstyle="round", alpha=0.5)
            for r_ in (1.0, 2.75, 4.0):
                ax.add_patch(plt.Circle((0, 0), r_, fill=False, ls=":", lw=0.6, color="#3b7dd8" if r_ == 4.0 else "#555"))
            ax.set_title(f"{nz} mm nozzle, z {z:.2f}: {name}", fontsize=8.5)
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bambu", type=Path, required=True, help="unpacked Bambu Studio AppImage (squashfs-root)")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    h2d.ITEMS, h2d.PAUSES = ITEMS, []
    items = h2d.placed()
    h2d.ITEMS_PLACED = items
    res = h2d.check(items)
    summary = {"made_by": "make_h2d_carrier.py",
               "request": "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7498230635",
               "part": "P02 electrode carrier v2, ../../copper/cad/electrode_carrier.stl, turned over (plug on the bed)",
               "pieces": len(items), "min_gap_mm": res["min_gap_mm"], "infill": "100%", "supports": "none",
               "placements": [{"name": it["name"], "centre_xy": [it["x"], it["y"]]} for it in items], "slices": {}}
    gcodes = {}
    for nz in NOZZLES:
        work = Path(tempfile.mkdtemp(prefix=f"h2dcarrier-{nz}-"))
        s, gcode = slice_plate(items, nz, args.bambu, work)
        s["legs"] = leg_report(gcode, items)
        summary["slices"][nz] = s
        gcodes[nz] = gcode
        print(nz, s["time_min"], "min", s["filament_g"], "g", json.dumps(s["legs"][items[0]["name"]]),
              s["legs"]["plate_layer_time_s_in_the_free_legs"])
        shutil.rmtree(work, ignore_errors=True)
    draw_sliced(summary["slices"], gcodes, items, OUT / "sliced.png")
    (OUT / "plate.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
