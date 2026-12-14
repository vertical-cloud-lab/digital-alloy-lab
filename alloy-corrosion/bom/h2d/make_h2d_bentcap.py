#!/usr/bin/env python3
"""H2D plate: two electrode caps for the bent reference, electrode_cap_bent90 as redrawn on 2026-12-14.

Ben measured B19's replacement on #264 (2026-12-14): a 16 mm tip leg and a 6.7 mm wire leg. ../../copper/cad/
ref_b19_cap.py redraws the bent cap for those legs (the leg's seat 1.0 mm lower than on 2026-11-11, the slot 0.7 mm
longer, 1.5 mm deeper under the bend, 0.5 mm deeper past the seat). This script puts two of them on the H2D, with the
settings the electrode caps had in the 0.2 mm reprint of 2026-12-03 (make_h2d_reprint.py): white Bambu PETG Basic,
skirt down, 100 % infill, scarf seams, Bambu's tree supports at 30 degrees with a 0.2 mm gap above and below
(copied here, since importing that script changes make_h2d_plate's globals), the left nozzle. It slices for a 0.2 mm
nozzle (0.10 mm layers, the reprint's profile) and a 0.4 mm one (0.12 mm layers, as the carrier's 0.4 mm file).

The G-code is then checked on each cap: the slot is empty from its floors to the recess floor, nothing (support
included) is printed inside it, and its three floors come out where the CAD has them: the seat that sets the tip's
height (C z 11.0), the drop past it (10.5) and the relief under the bend (9.5). The cap prints skirt down, so print z
is the cap's own C z.

    python make_h2d_bentcap.py --bambu /tmp/bambu/squashfs-root

Writes bent-cap/: for each nozzle the project (h2d-bent-cap-<nozzle>.3mf) and the file to print
(h2d-bent-cap-<nozzle>.gcode.3mf), plate.json and sliced.png.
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
OUT = HERE / "bent-cap"
CAD = json.loads((HERE.parents[1] / "copper" / "cad" / "ref_b19_cap.json").read_text())
a1.PARTS["cap_bent90"] = ("P01", "Electrode cap, bent reference", "copper/cad/electrode_cap_bent90.stl", None, "100%",
                          "skirt down")
# Two caps side by side in the middle of the bed, 7 mm apart: the checklist's two.
ITEMS = [("cap_bent90", 160, 160, 0), ("cap_bent90", 195, 160, 0)]
NOZZLES = {
    "0.2": dict(machine="Bambu Lab H2D 0.2 nozzle", process="0.10mm Standard @BBL H2D 0.2 nozzle",
                filament="Bambu PETG Basic @BBL H2D 0.2 nozzle"),
    "0.4": dict(machine="Bambu Lab H2D 0.4 nozzle", process="0.12mm Fine @BBL H2D",
                filament="Bambu PETG Basic @BBL H2D 0.4 nozzle"),
}
SUPPORT = {"enable_support": "1", "support_type": "tree(auto)", "support_threshold_angle": "30",
           "support_on_build_plate_only": "0", "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2"}

SLOT = CAD["slot"]
SEAT_Z, DROP_Z, BEND_Z = SLOT["seat_C_z"], SLOT["drop"]["C_z_floor"], SLOT["bend_relief"]["C_z_floor"]
FLOOR_Z = round(SEAT_Z + SLOT["seat_below_recess_floor"], 3)          # the recess floor, 14.87
SLOT_X, SLOT_HALF_W = SLOT["x"], SLOT["width"] / 2
# probe points (x in the cap) on each floor, away from its edges
PROBES = {"seat": (sum(SLOT["seat_x"]) / 2, SEAT_Z), "drop": ((SLOT["drop"]["x"][0] + SLOT["drop"]["x"][1]) / 2, DROP_Z),
          "bend relief": (-1.85, BEND_Z)}


def slice_plate(items, nozzle, bambu: Path, work: Path):
    cfg = NOZZLES[nozzle]
    h2d.MACHINE, h2d.PROCESS, h2d.FILAMENT = cfg["machine"], cfg["process"], cfg["filament"]
    presets, model_id = h2d.flatten_presets(bambu, work)
    proc = json.loads(presets["process"].read_text())
    proc.update(SUPPORT)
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
    for it in items:  # 100 % infill and scarf seams, as the caps had on 2026-12-01 and 2026-12-03
        pat = f'(<object id="\\d+">\\s*<metadata key="name" value="{re.escape(it["name"])}\\.stl"/>)'
        ms, n = re.subn(pat, lambda mm: mm.group(1) + '\n    <metadata key="sparse_infill_density" value="100%"/>'
                        '\n    <metadata key="seam_slope_type" value="all"/>', ms)
        assert n == 1, it["name"]
    ms, n = re.subn(r'<metadata key="plater_name" value="[^"]*"/>',
                    f'<metadata key="plater_name" value="P01 bent-reference cap x2, {nozzle} mm nozzle, supports"/>', ms)
    assert n == 1
    ms, n = re.subn(r'<metadata key="filament_map_mode" value="[^"]*"/>',
                    '<metadata key="filament_map_mode" value="Manual"/>\n'
                    f'    <metadata key="filament_maps" value="{h2d.PRINT_WITH}"/>', ms)
    assert n == 1
    stem = f"h2d-bent-cap-{nozzle}"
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
         "support": {k_: proj.get(k_) for k_ in SUPPORT}, "bed": proj.get("curr_bed_type"),
         "nozzle_temp_C": int(re.search(r"^; nozzle_temperature = (\d+)", gcode, re.M).group(1)),
         "bed_temp_C": int(re.search(r"^; textured_plate_temp = (\d+)", gcode, re.M).group(1)),
         "pause_count": int(meta.get("pause_count", 0))}
    assert s["nozzle"] == "left", s["nozzle"]
    assert s["pause_count"] == 0
    return s, gcode


def slot_check(gcode, items, layer):
    """For each cap: the highest layer with plastic at each probe point (the top of that floor), and the model and
    support extrusions inside the slot's outline above its floors."""
    segs = [(z, feat, x0, y0, x1, y1) for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode)]
    A = np.array([(z, x0, y0, x1, y1) for z, _, x0, y0, x1, y1 in segs])
    sup = np.array([f.lower().startswith("support") for _, f, *_ in segs])
    xs, ys = A[:, 1:4:2], A[:, 2:5:2]
    lo_x, hi_x = A[:, [1, 3]].min(1), A[:, [1, 3]].max(1)
    lo_y, hi_y = A[:, [2, 4]].min(1), A[:, [2, 4]].max(1)
    del xs, ys
    out = []
    for it in items:
        cx, cy = it["x"], it["y"]
        rec = {"part": it["name"], "axis_xy": [cx, cy], "floors": {}}
        for name, (px, zc) in PROBES.items():
            bx, by = cx + px, cy
            # plastic at the probe: a model segment passing within 0.15 mm of it
            near = (lo_x <= bx + 0.15) & (hi_x >= bx - 0.15) & (lo_y <= by + 0.15) & (hi_y >= by - 0.15) & ~sup
            zs = []
            for (z, x0, y0, x1, y1) in A[near]:
                d = np.array([x1 - x0, y1 - y0])
                t = 0.0 if not d.any() else float(np.clip(((bx - x0) * d[0] + (by - y0) * d[1]) / (d @ d), 0, 1))
                if math.hypot(x0 + t * d[0] - bx, y0 + t * d[1] - by) <= 0.15:
                    zs.append(z)
            top = max(zs)
            rec["floors"][name] = {"probe_x_in_cap": round(px, 2), "cad_z": zc, "top_layer_z": round(top, 3),
                                   "off_mm": round(top - zc, 3)}
            assert abs(top - zc) <= layer + 1e-6, (it["name"], name, top, zc)
        # nothing inside the slot's outline between its highest floor (the seat) and the recess floor
        inside = ((lo_x >= cx + SLOT_X[0] + 0.15) & (hi_x <= cx + SLOT_X[1] - 0.15) & (lo_y >= cy - SLOT_HALF_W + 0.15)
                  & (hi_y <= cy + SLOT_HALF_W - 0.15) & (A[:, 0] > SEAT_Z + 1e-6) & (A[:, 0] <= FLOOR_Z + 1e-6))
        rec["segments_inside_slot_above_seat"] = {"model": int((inside & ~sup).sum()), "support": int((inside & sup).sum())}
        assert not inside.any(), (it["name"], rec["segments_inside_slot_above_seat"])
        rec["supports_max_z"] = round(float(A[sup & (np.abs(A[:, 1] - cx) < 16) & (np.abs(A[:, 2] - cy) < 16), 0].max()), 2) \
            if (sup & (np.abs(A[:, 1] - cx) < 16)).any() else None
        out.append(rec)
    return out


def section(a, cx, cy, half=0.12):
    """Toolpaths a (z, x0, y0, x1, y1) cut by the plane y = cy: lines along it (x0, z, x1, z) and crossing points
    (x, z)."""
    d0, d1 = a[:, 2] - cy, a[:, 4] - cy
    along = (np.abs(d0) <= half) & (np.abs(d1) <= half)
    cross = ~along & (np.minimum(d0, d1) <= half) & (np.maximum(d0, d1) >= -half)
    f = np.clip(np.where(np.abs(d1 - d0) > 1e-9, -d0 / np.where(np.abs(d1 - d0) > 1e-9, d1 - d0, 1), 0.5), 0, 1)
    xc = a[:, 1] + f * (a[:, 3] - a[:, 1])
    return (np.c_[a[along, 1] - cx, a[along, 0], a[along, 3] - cx, a[along, 0]], np.c_[xc[cross] - cx, a[cross, 0]])


def draw(results, items, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    COL = {"model": "#8a939c", "support": "#e07b16"}
    fig, axes = plt.subplots(2, 2, figsize=(14, 9.6), gridspec_kw={"width_ratios": [1, 1.5]})
    for row, (nozzle, (s, gcode)) in enumerate(results.items()):
        S = {"model": [], "support": []}
        for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
            S["support" if feat.lower().startswith("support") else "model"].append((z, x0, y0, x1, y1))
        S = {k: np.asarray(v) for k, v in S.items() if v}
        ax = axes[row, 0]
        for k, a in S.items():
            a = a[np.argsort(a[:, 0])]
            ax.add_collection(LineCollection(a[:, 1:].reshape(-1, 2, 2), colors=COL[k], linewidths=0.25))
        ax.set_xlim(138, 217)
        ax.set_ylim(140, 180)
        ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.set_title(f"{nozzle} mm nozzle: {s['time_min']:.0f} min, {s['filament_g']:.1f} g; from above (bed mm)",
                     fontsize=9.5, loc="left")
        it = items[0]
        ax2 = axes[row, 1]
        for k, a in S.items():
            a = a[(np.abs(a[:, 1] - it["x"]) < 16) & (np.abs(a[:, 3] - it["x"]) < 16)]
            lines, pts = section(a, it["x"], it["y"])
            zc = s["layer_height_mm"] / 2
            ax2.add_collection(LineCollection(np.c_[lines[:, 0], lines[:, 1] - zc, lines[:, 2], lines[:, 3] - zc].reshape(-1, 2, 2),
                                              colors=COL[k], linewidths=1.4))
            ax2.scatter(pts[:, 0], pts[:, 1] - zc, s=2.0, c=COL[k], marker="s", linewidths=0)
        for name, (px, zc) in PROBES.items():
            ax2.plot([px - 0.6, px + 0.6], [zc, zc], color="#b00000", lw=1.2)
        ax2.text(PROBES["seat"][0], SEAT_Z + 0.35, "seat 11.0", fontsize=7, ha="center", color="#b00000")
        ax2.text(PROBES["drop"][0], DROP_Z - 0.75, "10.5", fontsize=7, ha="center", color="#b00000")
        ax2.text(PROBES["bend relief"][0] + 0.2, BEND_Z - 0.75, "9.5", fontsize=7, ha="center", color="#b00000")
        ax2.set_xlim(-15, 15)
        ax2.set_ylim(-0.5, 16)
        ax2.set_aspect("equal")
        ax2.tick_params(labelsize=7)
        ax2.set_title(f"The left cap cut through its slot and both pin holes (y 0), as printed, z up. Red: the CAD's floors",
                      fontsize=9, loc="left")
        ax2.set_xlabel("x in the cap (mm): the slot runs toward the RE pin at x −11", fontsize=8)
    fig.suptitle("Two electrode caps for B19's replacement (electrode_cap_bent90, 2026-12-14) on the H2D: Bambu PETG Basic, "
                 "left nozzle, tree supports (orange)", fontsize=11.5, x=0.01, ha="left", y=0.995)
    fig.tight_layout()
    fig.savefig(path, dpi=105, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bambu", type=Path, required=True, help="unpacked Bambu Studio AppImage (squashfs-root)")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    h2d.ITEMS, h2d.PAUSES = ITEMS, []
    items = h2d.placed()
    res = h2d.check(items)
    results, summary = {}, {"made_by": "make_h2d_bentcap.py",
                            "request": "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264 (Ben, 2026-12-14)",
                            "part": "copper/cad/electrode_cap_bent90.stl (ref_b19_cap.py)",
                            "measured_legs_mm": {"tip": CAD["measured"]["tip_leg"], "wire": CAD["measured"]["leg"]},
                            "pieces": len(items), "layout": {k: v for k, v in res.items() if k not in ("pauses", "pockets")},
                            "placements": [{"name": it["name"], "centre_xy": [it["x"], it["y"]], "footprint_mm": it["footprint_mm"],
                                            "height_mm": it["height_mm"]} for it in items],
                            "slices": {}}
    for nozzle in NOZZLES:
        work = Path(tempfile.mkdtemp(prefix=f"h2dbentcap{nozzle}-"))
        s, gcode = slice_plate(items, nozzle, args.bambu, work)
        s["slot"] = slot_check(gcode, items, s["layer_height_mm"])
        results[nozzle] = (s, gcode)
        summary["slices"][nozzle] = s
        print(nozzle, s["time_min"], "min", s["filament_g"], "g", json.dumps(s["slot"][0]["floors"]))
        shutil.rmtree(work, ignore_errors=True)
    draw(results, items, OUT / "sliced.png")
    (OUT / "plate.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
