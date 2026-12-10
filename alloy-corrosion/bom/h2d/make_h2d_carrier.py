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
    python make_h2d_carrier.py --bambu /tmp/bambu/squashfs-root --supports
    python make_h2d_carrier.py --bambu /tmp/bambu/squashfs-root --supports --legs-down 2 --nozzle 0.2

Writes carrier-v2/: for each nozzle the project (.3mf) and the file to print (.gcode.3mf), plate.json and
sliced.png (one carrier's toolpaths at four heights, for each nozzle).

With --supports (Ben on #264, 2026-12-10: "print the new versions of the electrode carriers with supports"), the same
four carriers are sliced with the 0.2 mm reprint's tree supports (make_h2d_reprint.py's SUPPORT), into files named
h2d-carrier-v2-supports-<nozzle>, plate-supports.json and supports.png. Turned over, the only overhang is the
flange's 0.8 mm ring round the plug, so that is the only place the supports go; the script checks that none reach
the legs, the sleeve or the reference bore. The part's own toolpaths come out the same as without supports.

With --legs-down N (Ben, the same day: "try flipping 2 of the carriers around so the legs are on the build plate"),
the last N carriers stand as drawn instead, on the legs' tips with the plug up, into
h2d-carrier-v2-supports-N-legs-down-<nozzle>, plate-supports-N-legs-down.json and supports-N-legs-down.png. Then the
supports also go up inside the legs, under the sleeve's end (to z 4.1), and in the gaps between the legs and outside
them, under the flange (to z 7.3); the script checks that none reach higher, and reports how much is inside the legs,
where it has to come out between them.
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
# --supports: the settings of the 0.2 mm reprint of 2026-12-03 (make_h2d_reprint.py's SUPPORT, copied, since importing
# that script changes make_h2d_plate's globals): Bambu's tree(auto) at its 30 degree threshold, everywhere, with a
# 0.2 mm gap above and below a support, because PETG sticks to itself.
SUPPORT = {"enable_support": "1", "support_type": "tree(auto)", "support_threshold_angle": "30",
           "support_on_build_plate_only": "0", "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2"}
# In the print, z 0-3.0 is the plug (r 2.975), 3.0-3.6 the flange (r 3.8), and from 3.6 up the sleeve (r 2.0) and the
# legs (r 2.4-3.3). A support may stand under the flange's ring and nowhere else: none above the flange's underside,
# and none inside the plug's radius (the reference bore and the lead hole run through it).
Z_FLANGE = (Z_PLUG - 4.3, Z_PLUG - 3.7)
R_PLUG, R_FLANGE = 5.95 / 2, 7.6 / 2
# --legs-down N (Ben on #264, 2026-12-10T21:19Z: "try flipping 2 of the carriers around so the legs are on the build
# plate"): the last N carriers print as drawn, the legs' tips on the bed and the plug up, so z_print = z_C + 3.8. Then
# the legs print first, as short walls standing on the bed, and two ceilings need support: the sleeve's end inside
# the legs (r 1.0-2.4, z 4.3) and the flange's underside outside them (to r 3.8, z 7.5).
a1.PARTS["carrier_legs_down"] = (a1.PARTS["carrier"][0], "Electrode carrier, legs down", a1.PARTS["carrier"][2], None,
                                 "100%", "as drawn: the legs' tips on the bed, the plug up")
Z_TIP = 3.8
ZONES_DOWN = {"along the coil, 0.5 mm": (0.0, Z_TIP - 1.998), "the seat": (Z_TIP - 1.998, Z_TIP - 1.598),
              "above the coil, 0.9 mm": (Z_TIP - 1.598, Z_TIP + 0.5), "merged into the sleeve": (Z_TIP + 0.5, Z_TIP + 3.7)}
Z_SLEEVE_END_DOWN, Z_FLANGE_DOWN = Z_TIP + 0.5, Z_TIP + 3.7


def slice_plate(items, nozzle, bambu: Path, work: Path, supports: bool = False, legs_down: int = 0):
    cfg = NOZZLES[nozzle]
    h2d.MACHINE, h2d.PROCESS, h2d.FILAMENT = cfg["machine"], cfg["process"], cfg["filament"]
    presets, model_id = h2d.flatten_presets(bambu, work)
    proc = json.loads(presets["process"].read_text())
    proc.update(SUPPORT if supports else {"enable_support": "0"})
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
                    f'<metadata key="plater_name" value="P02 carrier v2, {nozzle} mm nozzle{", supports" if supports else ""}'
                    f'{f", {legs_down} legs down" if legs_down else ""}"/>', ms)
    assert n == 1
    ms, n = re.subn(r'<metadata key="filament_map_mode" value="[^"]*"/>',
                    '<metadata key="filament_map_mode" value="Manual"/>\n'
                    f'    <metadata key="filament_maps" value="{h2d.PRINT_WITH}"/>', ms)
    assert n == 1
    stem = f"h2d-carrier-v2-{'supports-' if supports else ''}{f'{legs_down}-legs-down-' if legs_down else ''}{nozzle}"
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
         "slow_down_min_layer_time_s": proj.get("slow_down_layer_time"),
         "support": {k_: proj.get(k_) for k_ in SUPPORT} if supports else proj.get("enable_support"),
         "bed": proj.get("curr_bed_type"),
         "nozzle_temp_C": int(re.search(r"^; nozzle_temperature = (\d+)", gcode, re.M).group(1)),
         "bed_temp_C": int(re.search(r"^; textured_plate_temp = (\d+)", gcode, re.M).group(1))}
    assert s["nozzle"] == "left", s["nozzle"]
    return s, gcode


def layers(gcode):
    """Per layer: z, the model's extrusion segments (x0, y0, x1, y1) and the time all its moves take at their feed
    rates. Arcs (G2/G3, which the slicer uses on curved walls) are split into 10-degree chords. Support extrusions
    count towards the time but are left out of the segments (support_report has them)."""
    out, z, segs, x, y, f, t, feat = [], None, [], 0.0, 0.0, 1000.0, 0.0, ""
    for line in gcode.splitlines():
        if line.startswith("; Z_HEIGHT:"):
            if z is not None:
                out.append((z, segs, t))
            z, segs, t = float(line.split(":")[1]), [], 0.0
            continue
        if line.startswith("; FEATURE:"):
            feat = line.split(":", 1)[1].strip()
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
        if z is not None and "E" in d and float(d["E"]) > 0 and dist > 0 and not line.startswith("G0") \
                and not feat.lower().startswith("support"):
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
    times = []
    for it in items:
        cx, cy = it["x"], it["y"]
        down = it["key"] == "carrier_legs_down"
        zones = ZONES_DOWN if down else ZONES
        top = {a: 0.0 for a in LEG_ANGLES_PRINT}
        bottom = {a: 99.0 for a in LEG_ANGLES_PRINT}
        per_zone = {zn: [] for zn in zones}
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
                    bottom[a] = min(bottom[a], z)
                    for zn, (z0, z1) in zones.items():
                        if z0 < z <= z1 + 1e-6:
                            per_zone[zn].append(float(ln[sel].sum()))
            if it is items[0] and Z_PLUG + 0.5 < z <= Z_PLUG + 3.8 + 1e-6:
                times.append(t)
        # Turned over, a leg ends at the top of the print; legs down, it starts on the bed (above z 7.5 the flange
        # and the plug fill the same radii, so the top says nothing there).
        ends = {"legs_bottom_z": {f"{a:.0f}": round(v, 3) for a, v in bottom.items()}} if down else \
               {"legs_top_z": {f"{a:.0f}": round(v, 3) for a, v in top.items()}}
        res[it["name"]] = {"orientation": "legs down" if down else "turned over", **ends,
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


def support_report(gcode, items):
    """Where each carrier's supports are, from the G-code: toolpath length, the z and radius (from the carrier's axis)
    they span, and the area they cover from above. Asserts that they stay under the flange's ring: none above its
    underside less the 0.2 mm gap, and none inside the plug's radius (the reference bore and the lead hole)."""
    from shapely.geometry import MultiPoint
    from shapely.ops import unary_union
    per = {it["name"]: {"len": 0.0, "z": [], "zs": [], "r": [], "pts": []} for it in items}
    feats = set()
    for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
        # Zero-length moves are the un-retractions at a feature's first point, before it travels; not support.
        if not feat.lower().startswith("support") or math.hypot(x1 - x0, y1 - y0) < 1e-6:
            continue
        feats.add(feat)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        it = min(items, key=lambda i: math.hypot(mx - i["x"], my - i["y"]))
        r = per[it["name"]]
        r["len"] += math.hypot(x1 - x0, y1 - y0)
        r["z"].append(z)
        r["zs"].append(z)
        r["r"] += [math.hypot(x0 - it["x"], y0 - it["y"]), math.hypot(x1 - it["x"], y1 - it["y"])]
        r["pts"].append((x0, y0, x1, y1))
    out = {"features": sorted(feats)}
    for it in items:
        r = per[it["name"]]
        assert r["len"] > 0, f"{it['name']}: no supports"
        z_top, r_in = max(r["z"]), min(r["r"])
        cover = unary_union([MultiPoint([(a, b), (c, d)]).buffer(0.2) for a, b, c, d in r["pts"]])
        out[it["name"]] = {"toolpath_m": round(r["len"] / 1000, 3), "z_mm": [round(min(r["z"]), 2), round(z_top, 2)],
                           "radius_mm": [round(r_in, 2), round(max(r["r"]), 2)],
                           "plan_area_mm2": round(cover.area, 1), "layers": len(set(r["z"]))}
        if it["key"] != "carrier_legs_down":
            assert z_top <= Z_FLANGE[0] - 0.1 + 1e-6, f"{it['name']}: a support at z {z_top}, above the flange's underside"
            assert r_in >= R_PLUG, f"{it['name']}: a support {r_in:.2f} mm from the axis, inside the plug"
            continue
        # Legs down: under the sleeve's end (r < 2.0 at the segment's middle) the supports must stop below z 4.3;
        # the rest stand outside the sleeve, in the gaps between the legs and outside them, and hold up the
        # flange, so none may reach above z 7.5. Those inside the legs' circle (r < 2.4) up to z 4.3 have to come out
        # between the legs, where the coil goes.
        assert z_top <= Z_FLANGE_DOWN - 0.1 + 1e-6, f"{it['name']}: a support at z {z_top}, above the flange's underside"
        rz = [(math.hypot((a + c) / 2 - it["x"], (b + d) / 2 - it["y"]), z, math.hypot(c - a, d - b))
              for z, (a, b, c, d) in zip(r["zs"], r["pts"])]
        z_sleeve = max((z for rr, z, _ in rz if rr < 2.0), default=None)
        assert z_sleeve is None or z_sleeve <= Z_SLEEVE_END_DOWN - 0.1 + 1e-6, \
            f"{it['name']}: a support under the sleeve at z {z_sleeve}, above its end"
        inner = [(z, ln) for rr, z, ln in rz if rr < 2.4 and z <= Z_SLEEVE_END_DOWN]
        out[it["name"]]["inside_the_legs"] = {"toolpath_m": round(sum(ln for _, ln in inner) / 1000, 3),
                                              "z_mm": [round(min(z for z, _ in inner), 2), round(max(z for z, _ in inner), 2)]} \
            if inner else None
    return out


def draw_supports(results, gcodes, items, path):
    """For each nozzle: one carrier from above at three heights (in the supports, their top layer under the flange,
    and the flange's first layer on them), drawn at line width, with the supports in orange; then the whole plate."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    COL = {"model": "#8a939c", "support": "#e07b16"}
    fig, axs = plt.subplots(2, 4, figsize=(15, 8.2))
    fig.suptitle("P02 v2 with tree supports, as sliced (Bambu PETG Basic, left nozzle). Turned over, plug on the bed: "
                 "the supports stand round the plug and hold up only the flange's ring", fontsize=10.5)
    for row, nz in enumerate(("0.2", "0.4")):
        s, g, it = results[nz], gcodes[nz], items[0]
        w = float(s["line_width_mm"]["outer_wall_line_width"])
        segs = {}
        for z, feat, x0, y0, x1, y1 in a1.extrusions(g):
            if math.hypot(x1 - x0, y1 - y0) >= 1e-6:
                kind = "support" if feat.lower().startswith("support") else "model"
                segs.setdefault(z, []).append((kind, x0, y0, x1, y1))
        zs = sorted(segs)
        sup = s["supports"][it["name"]]
        z_top = sup["z_mm"][1]
        z_fl = min(z for z in zs if z > Z_FLANGE[0] + 1e-6)
        z_mid = min(zs, key=lambda z: abs(z - 1.5))
        for col, (zt, what) in enumerate(((z_mid, "in the supports"), (z_top, "the supports' top layer"),
                                          (z_fl, "the flange's first layer, on the supports"))):
            ax = axs[row, col]
            ax.set_xlim(-8.2, 8.2); ax.set_ylim(-8.2, 8.2); ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            fig.canvas.draw()
            pt_per_mm = ax.get_window_extent().width * 72 / fig.dpi / 16.4
            for kind, x0, y0, x1, y1 in segs[zt]:
                if max(abs(x0 - it["x"]), abs(y0 - it["y"])) < 9:
                    ax.plot([x0 - it["x"], x1 - it["x"]], [y0 - it["y"], y1 - it["y"]], color=COL[kind],
                            lw=w * pt_per_mm, solid_capstyle="round", alpha=0.6)
            for r_, lab in ((R_PLUG, "plug"), (R_FLANGE, "flange")):
                ax.add_patch(plt.Circle((0, 0), r_, fill=False, ls=":", lw=0.8, color="#3b7dd8"))
            ax.set_title(f"{nz} mm nozzle, z {zt:.2f}: {what}", fontsize=8.5)
        ax = axs[row, 3]
        for z in zs:
            for kind, x0, y0, x1, y1 in segs[z]:
                ax.plot([x0, x1], [y0, y1], color=COL[kind], lw=0.4, alpha=0.5)
        xs = [i["x"] for i in items]; ys = [i["y"] for i in items]
        ax.set_xlim(min(xs) - 10, max(xs) + 10); ax.set_ylim(min(ys) - 10, max(ys) + 10); ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.set_title(f"All four from above: {s['time_min']:.0f} min, {s['filament_g']} g", fontsize=8.5)
    fig.text(0.01, 0.01, "Grey: the part. Orange: supports. Dotted: the plug (r 2.98) and the flange (r 3.8). "
             "Support z, r and area per carrier are in plate-supports.json.", fontsize=8)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    fig.savefig(path, dpi=120)
    plt.close(fig)


def draw_legs_down(results, gcodes, items, path):
    """For each nozzle sliced: a legs-down carrier from above at its first layer, in its legs, at the top of the
    supports inside the legs and at the top of those under the flange; then the whole plate."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    COL = {"model": "#8a939c", "support": "#e07b16"}
    nzs = list(results)
    fig, axs = plt.subplots(len(nzs), 5, figsize=(18, 4.4 * len(nzs)), squeeze=False)
    fig.suptitle("P02 v2, two legs down, with tree supports, as sliced (Bambu PETG Basic, left nozzle): "
                 "one legs-down carrier from above, then the plate", fontsize=10.5)
    it = [i for i in items if i["key"] == "carrier_legs_down"][0]
    for row, nz in enumerate(nzs):
        s, g = results[nz], gcodes[nz]
        w = float(s["line_width_mm"]["outer_wall_line_width"])
        segs = {}
        for z, feat, x0, y0, x1, y1 in a1.extrusions(g):
            if math.hypot(x1 - x0, y1 - y0) >= 1e-6:
                kind = "support" if feat.lower().startswith("support") else "model"
                segs.setdefault(z, []).append((kind, x0, y0, x1, y1))
        zs = sorted(segs)
        sup = s["supports"][it["name"]]
        z_in = (sup.get("inside_the_legs") or {}).get("z_mm", [None, None])[1]
        views = [(zs[0], "first layer"), (min(zs, key=lambda z: abs(z - 1.0)), "the legs, along the coil")]
        if z_in is not None:
            views.append((z_in, "top of the supports inside the legs"))
        views.append((sup["z_mm"][1], "top of the supports under the flange"))
        for col in range(4):
            ax = axs[row, col]
            ax.set_xlim(-8.2, 8.2); ax.set_ylim(-8.2, 8.2); ax.set_aspect("equal")
            ax.set_xticks([]); ax.set_yticks([])
            if col >= len(views):
                ax.axis("off")
                continue
            zt, what = views[col]
            fig.canvas.draw()
            pt_per_mm = ax.get_window_extent().width * 72 / fig.dpi / 16.4
            for kind, x0, y0, x1, y1 in segs.get(zt, []):
                if max(abs(x0 - it["x"]), abs(y0 - it["y"])) < 9:
                    ax.plot([x0 - it["x"], x1 - it["x"]], [y0 - it["y"], y1 - it["y"]], color=COL[kind],
                            lw=w * pt_per_mm, solid_capstyle="round", alpha=0.6)
            for r_ in (2.4, 3.3, R_FLANGE):
                ax.add_patch(plt.Circle((0, 0), r_, fill=False, ls=":", lw=0.8, color="#3b7dd8"))
            ax.set_title(f"{nz} mm nozzle, z {zt:.2f}: {what}", fontsize=8.5)
        ax = axs[row, 4]
        for z in zs:
            for kind, x0, y0, x1, y1 in segs[z]:
                ax.plot([x0, x1], [y0, y1], color=COL[kind], lw=0.4, alpha=0.5)
        for i in items:
            ax.text(i["x"], i["y"] + 9.2, "legs down" if i["key"] == "carrier_legs_down" else "plug down",
                    ha="center", fontsize=7.5)
        xs = [i["x"] for i in items]; ys = [i["y"] for i in items]
        ax.set_xlim(min(xs) - 10, max(xs) + 10); ax.set_ylim(min(ys) - 10, max(ys) + 11); ax.set_aspect("equal")
        ax.tick_params(labelsize=7)
        ax.set_title(f"All four from above: {s['time_min']:.0f} min, {s['filament_g']} g", fontsize=8.5)
    fig.text(0.01, 0.01, "Grey: the part. Orange: supports. Dotted: r 2.4 (inside of the legs above the coil), 3.3 (outside "
             "of the legs) and 3.8 (the flange). Supports per carrier are in the plate's JSON.", fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bambu", type=Path, required=True, help="unpacked Bambu Studio AppImage (squashfs-root)")
    ap.add_argument("--supports", action="store_true", help="slice with tree supports (the -supports files)")
    ap.add_argument("--legs-down", type=int, default=0, help="with --supports: print the last N carriers legs down")
    ap.add_argument("--nozzle", choices=list(NOZZLES), action="append", help="slice for this nozzle only (repeatable)")
    args = ap.parse_args()
    assert not args.legs_down or args.supports, "--legs-down needs --supports: the legs-down carriers have ceilings"
    OUT.mkdir(exist_ok=True)
    n = len(ITEMS)
    h2d.ITEMS = [("carrier_legs_down" if i >= n - args.legs_down else k, x, y, r) for i, (k, x, y, r) in enumerate(ITEMS)]
    h2d.PAUSES = []
    items = h2d.placed()
    h2d.ITEMS_PLACED = items
    res = h2d.check(items)
    summary = {"made_by": "make_h2d_carrier.py" + (" --supports" if args.supports else ""),
               "request": "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-"
                          + ("7600021576" if args.supports else "7498039895"),
               "part": "P02 electrode carrier v2, ../../copper/cad/electrode_carrier.stl, turned over (plug on the bed)",
               "pieces": len(items), "min_gap_mm": res["min_gap_mm"], "infill": "100%",
               "supports": SUPPORT if args.supports else "none",
               "placements": [{"name": it["name"], "centre_xy": [it["x"], it["y"]]} for it in items], "slices": {}}
    gcodes = {}
    if args.legs_down:
        summary["request"] = "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600772679"
        summary["made_by"] += f" --legs-down {args.legs_down}"
        summary["part"] += f"; the last {args.legs_down} as drawn instead (legs on the bed, plug up)"
        summary["placements"] = [{"name": it["name"], "centre_xy": [it["x"], it["y"]],
                                  "orientation": "legs down" if it["key"] == "carrier_legs_down" else "turned over"}
                                 for it in items]
    for nz in args.nozzle or list(NOZZLES):
        work = Path(tempfile.mkdtemp(prefix=f"h2dcarrier-{nz}-"))
        s, gcode = slice_plate(items, nz, args.bambu, work, args.supports, args.legs_down)
        s["legs"] = leg_report(gcode, items)
        if args.supports:
            s["supports"] = support_report(gcode, items)
            print(nz, json.dumps(s["supports"][items[0]["name"]]))
        summary["slices"][nz] = s
        gcodes[nz] = gcode
        print(nz, s["time_min"], "min", s["filament_g"], "g", json.dumps(s["legs"][items[0]["name"]]),
              s["legs"]["plate_layer_time_s_in_the_free_legs"])
        shutil.rmtree(work, ignore_errors=True)
    if args.legs_down:
        tag = f"supports-{args.legs_down}-legs-down"
        draw_legs_down(summary["slices"], gcodes, items, OUT / f"{tag}.png")
        (OUT / f"plate-{tag}.json").write_text(json.dumps(summary, indent=1) + "\n")
    elif args.supports:  # the part's own toolpaths are the same as without supports, so sliced.png stands for both
        draw_supports(summary["slices"], gcodes, items, OUT / "supports.png")
        (OUT / "plate-supports.json").write_text(json.dumps(summary, indent=1) + "\n")
    else:
        draw_sliced(summary["slices"], gcodes, items, OUT / "sliced.png")
        (OUT / "plate.json").write_text(json.dumps(summary, indent=1) + "\n")


if __name__ == "__main__":
    main()
