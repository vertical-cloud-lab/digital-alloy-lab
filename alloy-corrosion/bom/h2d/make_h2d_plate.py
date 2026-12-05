#!/usr/bin/env python3
"""One Bambu Lab H2D plate, in PETG, holding every printed part of the CubXL corrosion setup that the lab
doesn't already have. PLA until 2026-12-01, when Ben said on #264 the lab will print it all in PETG.

Ben asked on #180 (2026-11-06) for all the parts at once on the H2D, leaving out what the lab already
has: the vial caps (P13), a tip rack (P11), the stir modules and a vial rack (P14). This script lays
the rest out on one H2D plate and checks the layout:
- every part is inside the area both nozzles reach, with a margin, and clear of the H2D's
  nozzle-wrap detection zone;
- the parts are a gap apart;
- the magnet pockets close exactly at each pause height.
It draws plate.png and writes plate.json. Given an unpacked Bambu Studio, it also writes the plate as
a Bambu Studio project (.3mf) and as sliced G-code (.gcode.3mf), with 100 % infill on the parts the
BOM asks it for, scarf seams on the lids and caps, and two pauses for the magnets. It then reads the
G-code back to check the pauses, the pockets and where the extrusions land, and measures each deck key's
nub and each key pocket from their outer-wall toolpaths to check the press between them (2026-11-30).

The parts, their print orientations and infill, and the mesh and G-code helpers come from
../a1-mini/make_plates.py, so the two plate sets print the same parts the same way.

    python make_h2d_plate.py
    python make_h2d_plate.py --bambu /tmp/bambu/squashfs-root

--bambu  an unpacked Bambu Studio Linux AppImage (`--appimage-extract`); tested with 02.09.01.70.

Needs trimesh (with scipy and networkx), shapely, matplotlib and numpy.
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
from shapely.geometry import MultiPoint, box

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "a1-mini"))
import make_plates as a1  # noqa: E402  (PARTS, part_mesh, pause_layer, pocket and G-code helpers)

PARTS = a1.PARTS

# The H2D, from Bambu Studio's "Bambu Lab H2D 0.4 nozzle" profile (checked against it when --bambu is given).
BED_X, BED_Y, BED_Z = 350.0, 320.0, 325.0  # printable_area, printable_height
REACH = {"left": (0.0, 325.0), "right": (25.0, 350.0)}  # extruder_printable_area, x range of each nozzle
BOTH_X = (25.0, 325.0)  # where both nozzles reach: the layout stays in here, so either nozzle can print it
WRAP_ZONE = (145.0, 310.0, 256.0, 326.0)  # wrapping_exclude_area (x0, y0, x1, y1): kept clear
MARGIN = 5.0  # keep parts this far inside BOTH_X, the bed's front and back, and the wrap zone
GAP = 5.0  # minimum gap between parts

MACHINE = "Bambu Lab H2D 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL H2D"
# PETG since 2026-12-01 (Ben on #264; it was "Bambu PLA Basic @BBL H2D"). Bambu PETG Basic since the print run of
# 2026-12-01: the lab's white PETG, in the H2D's AMS slot A3, reads as Bambu PETG Basic from its RFID tag. Its profile
# runs 250 C (245 C first layer) and 18 mm3/s, where PETG HF's runs 245 C and 25 mm3/s, so it is slower; both use a
# 70 C textured PEI plate. For another brand of PETG, "Generic PETG @BBL H2D" is the cautious choice (12 mm3/s).
FILAMENT = "Bambu PETG Basic @BBL H2D 0.4 nozzle"
FILAMENT_TYPE = "PETG"
MACHINE_MODEL = "Bambu Lab H2D"  # its model_id goes into slice_info (the command-line slicer leaves it blank)
# The command-line slicer doesn't know how many nozzles each H2D extruder holds, and stops with "No valid
# nozzle found" unless told: one standard nozzle on each side.
NOZZLES = ["--extruder-nozzle-count", "1,1", "--extruder-nozzle-volume-type", "Standard,Standard"]
NOZZLE_SIDE = {1: "left", 2: "right"}  # filament_map values: the extruder that prints filament 1
# The left nozzle: the lab's default for a single-filament print (re-sliced 2026-11-17; it was the right, the
# H2D's main one, master_extruder_id). The other nozzle is checked too.
PRINT_WITH = 1

LID_KEYS = ("lid_006", "lid_008", "lid_010")

# What isn't on the plate, and why (BOM IDs from ../README.md §1).
NOT_PRINTED = [
    ("P11", "Tip rack 2 x 15", "the lab has a tip rack"),
    ("P12 (tip)", "Fit strip for the tip rack's holes", "it only sizes P11's holes"),
    ("P13", "Magnetic vial caps (8)", "the lab has vial caps"),
    ("P14", "9-position vial holder", "the lab has a vial rack"),
    ("P18", "Fallback electrode cap with an O-ring", "the BOM's quantity is 0"),
    ("stirrers", "Stir-module prints (../../stirrers/BOM.md §3)", "the lab has the stir modules"),
]

# (part, x, y, z-rotation in degrees), with x, y the centre of the part's footprint on the bed.
# Front row: the seven lids, which get magnets at the first pause. Behind them the cup block, which
# gets magnets at the second pause, so nothing tall stands in front of it. Re-laid out 2026-12-01, when the
# tray (now 55 mm) and the cup block (now 59 mm) grew 15-16 mm in y for a second pair of keys each.
ITEMS = [
    # row 1, y 20-55: lids; the 008 and 010 calibration lids at the right end
    ("lid_006", 73, 37.5, 0), ("lid_006", 107, 37.5, 0), ("lid_006", 141, 37.5, 0),
    ("lid_006", 175, 37.5, 0), ("lid_006", 209, 37.5, 0), ("lid_008", 243, 37.5, 0), ("lid_010", 277, 37.5, 0),
    # row 2, y 61-120: cup block, coupon tray, tip waste cup
    ("cup_block", 81, 90.5, 0), ("tray", 188.5, 88.5, 0), ("tip_waste", 272, 83, 0),
    # row 3, y 126-212: bench cell body and cover, the tube rack, the clamp plate behind it, the two electrode
    # caps and the three carriers at the right
    ("cell_body", 68, 159, 0), ("cell_cover", 143, 161, 0), ("tube_rack", 236, 143, 0), ("cell_clamp", 211, 189, 0),
    ("cap", 304, 140, 0), ("cap", 304, 174, 0),
    ("carrier", 248, 176, 0), ("carrier", 262, 176, 0), ("carrier", 276, 176, 0),
    # left, y 200-267: the tube rack's fit strip, then the shims (1 mm in front, 3 mm behind)
    ("strip_tube", 73, 207, 0),
    ("shim_1", 45.2, 230.2, 0), ("shim_1", 71.6, 230.2, 0), ("shim_1", 98, 230.2, 0), ("shim_1", 124.4, 230.2, 0),
    ("shim_3", 45.2, 256.6, 0), ("shim_3", 71.6, 256.6, 0), ("shim_3", 98, 256.6, 0), ("shim_3", 124.4, 256.6, 0),
    # right, x 256-318, y 198-312: the deck keys, byu-vcl's clip-in key from #354 (2026-11-30). Eleven to fit
    # (tray 4, cup block 4, tube rack 2, tip waste 1; since 2026-12-01 the tray and cup block have 4 each) and a
    # spare, all with the 0.05 mm nub, plus two line-to-line keys, at the back, in case a pocket prints tight.
    # 11.5 mm across the barbs, so 16.6 mm apart; 24.8 mm long, so 30 mm apart.
    ("clip_key", 262, 210, 0), ("clip_key", 278.6, 210, 0), ("clip_key", 295.2, 210, 0), ("clip_key", 311.8, 210, 0),
    ("clip_key", 262, 240, 0), ("clip_key", 278.6, 240, 0), ("clip_key", 295.2, 240, 0), ("clip_key", 311.8, 240, 0),
    ("clip_key", 262, 270, 0), ("clip_key", 278.6, 270, 0), ("clip_key", 295.2, 270, 0), ("clip_key", 311.8, 270, 0),
    ("clip_key_000", 295.2, 300, 0), ("clip_key_000", 311.8, 300, 0),
]

# Pauses: (height of the pocket tops, parts whose pockets close there, what to insert).
PAUSES = [
    (5.6, LID_KEYS, "fourteen 4 x 2 mm magnets, two per lid, same pole up"),
    (44.6, ("cup_block",), "six 4 x 2 mm magnets in the cup block, same pole up as the lids"),
]

PLATE_NAME = "Corrosion setup, all parts"  # plate name in Bambu Studio (no colons: it drops those)

# Deck-key pockets (2026-11-09): from ../cad/deck_keys.json, written by ../cad/deck_keys.py. Part key here ->
# its name there. Each pocket is 2.1 mm deep in the part's underside, at the slot centre listed there (D frame).
KEYED = {"tray": "coupon_tray", "cup_block": "cup_block_3", "tube_rack": "tube_rack_2x8", "tip_waste": "tip_waste_cup",
         "tip_rack": "tip_rack_2x15"}
POCKET_DEPTH = 2.1
ITEMS_PLACED: list = []  # the placed items, set by main() for the G-code checks

# The deck keys (../cad/deck_keys.py): each one's nub press a side over the parts' pockets, and the per-object
# settings Ben's tested keys were printed with on #354 (three walls, 20 % grid infill; the profile has two).
KEY_PRESS = {"clip_key": 0.05, "clip_key_000": 0.0}
KEY_WALLS = 3
KEY_NUB_Z = (15.0, 16.7)  # print z of the nub below its 0.3 mm lead-in (latch end on the bed)
KEY_PILL_Z = 12.0         # a layer through the locating pill, whose width sets the fit in the deck's slot
TRI_R, POCKET_R = 3.1, 1.1  # the pocket: a sharp equilateral triangle of this circumradius grown by R1.1


def placed():
    out, count = [], {}
    for key, x, y, rot in ITEMS:
        m = a1.part_mesh(key, None)
        if rot:
            m.apply_transform(a1.trimesh.transformations.rotation_matrix(math.radians(rot), [0, 0, 1]))
        m.apply_translation([x, y, 0])
        count[key] = count.get(key, 0) + 1
        out.append({"key": key, "name": f"{PARTS[key][0]}_{key}_{count[key]}", "x": x, "y": y, "rot": rot, "mesh": m})
    return out


def check(items):
    """Inside the reach of both nozzles, clear of the wrap zone, a gap apart; pockets close at each pause."""
    area = box(BOTH_X[0] + MARGIN, MARGIN, BOTH_X[1] - MARGIN, BED_Y - MARGIN)
    wrap = box(*WRAP_ZONE)
    hulls = []
    for it in items:
        m = it["mesh"]
        hull = MultiPoint(m.vertices[:, :2]).convex_hull
        it["footprint_mm"] = [round(float(v), 2) for v in (m.extents[0], m.extents[1])]
        it["height_mm"] = round(float(m.extents[2]), 2)
        assert area.contains(hull), f"{it['name']} is closer than {MARGIN} mm to the edge of where both nozzles reach"
        assert hull.distance(wrap) >= MARGIN, f"{it['name']} is closer than {MARGIN} mm to the wrap detection zone"
        assert m.bounds[1][2] <= BED_Z, f"{it['name']} is taller than the H2D's {BED_Z} mm"
        hulls.append((it["name"], hull))
    gaps = []
    for i in range(len(hulls)):
        for j in range(i + 1, len(hulls)):
            d = hulls[i][1].distance(hulls[j][1])
            gaps.append((d, hulls[i][0], hulls[j][0]))
            assert d >= GAP - 1e-6, f"{hulls[i][0]} and {hulls[j][0]} are {d:.1f} mm apart"
    union = MultiPoint(np.vstack([it["mesh"].vertices[:, :2] for it in items])).bounds
    res = {"min_gap_mm": round(min(gaps)[0], 1), "closest_pair": list(min(gaps)[1:]),
           "layout_extent_mm": [round(v, 1) for v in union],
           "footprint_area_cm2": round(sum(h.area for _, h in hulls) / 100, 1),
           "pauses": [], "pockets": []}
    for h, keys, what in PAUSES:
        z = a1.pause_layer(h)
        n = 0
        for it in items:
            if it["key"] not in keys:
                continue
            below, above = a1.holes_at(it["mesh"], h - 0.1), a1.holes_at(it["mesh"], h + 0.1)
            assert below > above, f"{it['name']}: no pocket closes at z {h}"
            # Pocket centres: solid just above the pocket tops, empty just below.
            new = a1.section_xy(it["mesh"], h + 0.1).difference(a1.section_xy(it["mesh"], h - 0.1))
            for g in getattr(new, "geoms", [new]):
                if g.area > 1.0:
                    res["pockets"].append((h, it["name"], g.centroid.x, g.centroid.y))
                    n += 1
        res["pauses"].append({"pocket_top_z": h, "pause_before_layer_z": z, "parts": list(keys),
                              "pockets": n, "insert": what})
    return res


def part_rows(items):
    rows = {}
    for it in items:
        bom, what, _, _, infill, note = PARTS[it["key"]]
        r = rows.setdefault(it["key"], {"bom": bom, "part": what, "qty": 0, "infill": infill or "15% (profile)",
                                         "on_the_bed": note, "volume_cm3": 0.0})
        r["qty"] += 1
        r["volume_cm3"] += it["mesh"].volume / 1000
    for r in rows.values():
        r["volume_cm3"] = round(r["volume_cm3"], 2)
    return list(rows.values())


# ---------------------------------------------------------------- drawing

def draw(items, res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPolygon, Rectangle
    from trimesh.path.polygons import projected

    magnet_keys = {k for _, keys, _ in PAUSES for k in keys}
    fig, ax = plt.subplots(figsize=(12.5, 9.6))
    ax.add_patch(Rectangle((0, 0), BED_X, BED_Y, facecolor="#f4f4f2", edgecolor="#555", lw=1.2))
    for x0, x1 in ((0, BOTH_X[0]), (BOTH_X[1], BED_X)):
        ax.add_patch(Rectangle((x0, 0), x1 - x0, BED_Y, facecolor="#e2e2de", edgecolor="none", hatch="///",
                               alpha=0.8))
    ax.add_patch(Rectangle((BOTH_X[0] + MARGIN, MARGIN), BOTH_X[1] - BOTH_X[0] - 2 * MARGIN, BED_Y - 2 * MARGIN,
                           fill=False, edgecolor="#bbb", lw=0.8, ls="--"))
    wx0, wy0, wx1, wy1 = WRAP_ZONE
    ax.add_patch(Rectangle((wx0, wy0), wx1 - wx0, min(wy1, BED_Y) - wy0, facecolor="#e9c7c7", edgecolor="#a55", lw=0.8))
    ax.text((wx0 + wx1) / 2, (wy0 + BED_Y) / 2, "wrap detection zone", ha="center", va="center", fontsize=7, color="#733")
    ax.text(BOTH_X[0] / 2, BED_Y / 2, "left nozzle only", rotation=90, ha="center", va="center", fontsize=8, color="#555")
    ax.text((BOTH_X[1] + BED_X) / 2, BED_Y / 2, "right nozzle only", rotation=90, ha="center", va="center", fontsize=8,
            color="#555")
    for it in items:
        solid = PARTS[it["key"]][4] == "100%"
        outline = projected(it["mesh"], normal=[0, 0, 1], ignore_sign=True, rpad=1e-4, apad=1e-4)
        for g in getattr(outline, "geoms", [outline]):
            mag = it["key"] in magnet_keys
            ax.add_patch(MplPolygon(np.asarray(g.exterior.coords), closed=True,
                                    facecolor="#d9824b" if solid else "#7fa7c9",
                                    edgecolor="#7a1010" if mag else "#333", lw=1.8 if mag else 0.6))
            for hole in g.interiors:
                ax.add_patch(MplPolygon(np.asarray(hole.coords), closed=True, facecolor="#f4f4f2",
                                        edgecolor="#333", lw=0.4))
        label = PARTS[it["key"]][0]
        if it["key"] in ("lid_008", "lid_010"):
            label += "\n" + it["key"][-3:]
        if it["key"] != "carrier":
            ax.text(it["x"], it["y"], label, ha="center", va="center", fontsize=7.5, color="black",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    car = [it for it in items if it["key"] == "carrier"]
    ax.annotate("P02 x3", xy=(car[-1]["x"] + 4, car[-1]["y"]), xytext=(car[-1]["x"] + 14, car[-1]["y"] - 14),
                fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333"))
    s = res.get("slice")
    sub = f"{len(items)} pieces in {FILAMENT_TYPE}"
    if s:
        sub += f", {s['time_h']:.1f} h, {s['filament_g']:.0f} g"
    sub += "; magnet pauses before z " + " and ".join(f"{p['pause_before_layer_z']:g}" for p in res["pauses"])
    ax.set_title("CubXL corrosion setup: every part still to print, on one Bambu Lab H2D plate\n" + sub,
                 fontsize=11, loc="left")
    ax.set_xlim(-4, BED_X + 4)
    ax.set_ylim(-4, BED_Y + 4)
    ax.set_aspect("equal")
    ax.set_xticks(np.arange(0, BED_X + 1, 50))
    ax.set_yticks(np.arange(0, BED_Y + 1, 40))
    ax.tick_params(labelsize=7)
    ax.set_xlabel("x (mm); front of the printer at y = 0", fontsize=8)
    handles = [Rectangle((0, 0), 1, 1, facecolor="#d9824b", edgecolor="#333"),
               Rectangle((0, 0), 1, 1, facecolor="#7fa7c9", edgecolor="#333"),
               Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#7a1010", lw=1.8)]
    ax.legend(handles, ["100 % infill", "profile infill (15 %;\nthe deck keys 20 %)", "magnets go in at a pause"],
              loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8, frameon=False)
    ax.text(1.02, 0.80, "H2D bed 350 x 320 mm, seen from above.\n"
            "Hatched: reached by one nozzle only.\nDashed: 5 mm inside where both reach.\n"
            "Labels are BOM IDs.\n\n"
            f"{FILAMENT.split(' @')[0]} profile, 0.20 mm\nlayers, 0.4 mm nozzle, textured PEI plate.\n"
            "Times and grams are Bambu Studio's\nestimates.",
            transform=ax.transAxes, va="top", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------- Bambu Studio

def profiles(bambu: Path):
    bbl = bambu / "resources" / "profiles" / "BBL"
    index = json.loads((bbl.parent / "BBL.json").read_text())
    files = {it["name"]: bbl / it["sub_path"]
             for k in ("machine_model_list", "machine_list", "process_list", "filament_list") for it in index.get(k, [])}

    def flat(name):
        d = json.loads(files[name].read_text())
        out = flat(d["inherits"]) if d.get("inherits") else {}
        for inc in d.get("include", []) or []:
            out.update({k: v for k, v in flat(inc).items()
                        if k not in ("name", "instantiation", "type", "from", "setting_id", "inherits")})
        out.update({k: v for k, v in d.items() if k != "include"})
        return out
    return flat


def flatten_presets(bambu: Path, work: Path):
    """System presets with `inherits` resolved, marked as user presets of themselves (what the CLI accepts).
    Also checks that the bed numbers this script lays out against are the profile's."""
    flat = profiles(bambu)
    m = flat(MACHINE)
    area = [tuple(float(v) for v in p.split("x")) for p in m["printable_area"]]
    assert (max(a for a, _ in area), max(b for _, b in area)) == (BED_X, BED_Y), m["printable_area"]
    assert float(m["printable_height"]) == BED_Z
    ext = [[tuple(float(v) for v in p.split("x")) for p in s.split(",")] for s in m["extruder_printable_area"]]
    assert [(min(x for x, _ in e), max(x for x, _ in e)) for e in ext] == [REACH["left"], REACH["right"]], ext
    w = [tuple(float(v) for v in p.split("x")) for p in m["wrapping_exclude_area"]]
    assert (min(x for x, _ in w), min(y for _, y in w), max(x for x, _ in w), max(y for _, y in w)) == WRAP_ZONE, w
    model_id = flat(MACHINE_MODEL)["model_id"]

    paths = {}
    for typ, name, sid in (("machine", MACHINE, "printer_settings_id"), ("process", PROCESS, "print_settings_id"),
                           ("filament", FILAMENT, "filament_settings_id")):
        d = flat(name)
        d.update({"type": typ, "name": name, "inherits": name, "from": "User", "instantiation": "true"})
        d.pop("include", None)
        d[sid] = [name] if typ == "filament" else name
        if typ == "process":
            d["curr_bed_type"] = "Textured PEI Plate"  # the H2D's default plate; set explicitly for the CLI
        if typ == "filament":
            d["filament_colour"] = ["#FFFFFF"]  # display colour only; see the README on pigments
        paths[typ] = work / f"{typ}.json"
        paths[typ].write_text(json.dumps(d, indent=1))
    return paths, model_id


def bambu_plate(items, res, bambu: Path, presets, model_id: str, work: Path):
    app = bambu / "AppRun"
    stl_dir = work / "stl"
    stl_dir.mkdir()
    names = []
    for it in items:
        f = stl_dir / f"{it['name']}.stl"
        it["mesh"].export(f)
        names.append(f.name)
    settings = ["--load-settings", f"{presets['machine']};{presets['process']}", "--load-filaments", str(presets["filament"]),
                *NOZZLES]

    def side(n):
        return ["--filament-map-mode", "Manual", "--filament-map", str(n)]

    raw = work / "raw"
    raw.mkdir()
    a1.run([app, "--arrange", "0", "--orient", "0", *settings, *side(PRINT_WITH), "--outputdir", raw,
            "--export-3mf", "p.3mf", *names], stl_dir)

    # Per-object infill and scarf seams, the plate's name, and the magnet pauses.
    with zipfile.ZipFile(raw / "p.3mf") as z:
        ms = z.read("Metadata/model_settings.config").decode()
    for it in items:
        infill = PARTS[it["key"]][4]
        extra = []
        if infill:
            extra.append(f'<metadata key="sparse_infill_density" value="{infill}"/>')
        if it["key"] in LID_KEYS + ("cap",):
            extra.append('<metadata key="seam_slope_type" value="all"/>')  # scarf seam: no bump on the boss or bore
        if it["key"] in KEY_PRESS:
            extra.append(f'<metadata key="wall_loops" value="{KEY_WALLS}"/>')
        if extra:
            pat = f'(<object id="\\d+">\\s*<metadata key="name" value="{re.escape(it["name"])}\\.stl"/>)'
            ms, n = re.subn(pat, lambda mm: mm.group(1) + "\n    " + "\n    ".join(extra), ms)
            assert n == 1, f"object {it['name']} not found in model_settings.config"
    ms, n = re.subn(r'<metadata key="plater_name" value="[^"]*"/>',
                    f'<metadata key="plater_name" value="{PLATE_NAME}"/>', ms)
    assert n == 1, "plate name not found in model_settings.config"
    # The plate's own nozzle map overrides the project's. Left at "Auto For Flush", the project goes to the
    # right nozzle whenever it is sliced again without --filament-map (checked 2026-11-17); the flags still
    # override it, so the other-nozzle check below still works.
    ms, n = re.subn(r'<metadata key="filament_map_mode" value="[^"]*"/>',
                    '<metadata key="filament_map_mode" value="Manual"/>\n'
                    f'    <metadata key="filament_maps" value="{PRINT_WITH}"/>', ms)
    assert n == 1, "the plate's filament_map_mode not found in model_settings.config"
    layers = "".join(f'<layer top_z="{p["pause_before_layer_z"]}" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>\n'
                     for p in res["pauses"])
    edits = {"Metadata/model_settings.config": ms.encode(),
             "Metadata/custom_gcode_per_layer.xml": (
                 '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n'
                 f'{layers}<mode value="SingleExtruder"/>\n</plate>\n</custom_gcodes_per_layer>\n').encode()}
    project = HERE / "h2d-corrosion-all.3mf"
    a1.rezip(raw / "p.3mf", project, edits)

    out = {}
    for n in (PRINT_WITH, 3 - PRINT_WITH):  # the file to print, then the other nozzle as a check only
        sliced_dir = work / f"sliced-{NOZZLE_SIDE[n]}"
        sliced_dir.mkdir()
        a1.run([app, "--slice", "0", *settings, *side(n), "--outputdir", sliced_dir, "--export-3mf", "s.gcode.3mf",
                str(project)], work)
        with zipfile.ZipFile(sliced_dir / "s.gcode.3mf") as z:
            info = z.read("Metadata/slice_info.config").decode()
            gcode = z.read("Metadata/plate_1.gcode").decode()
            proj = json.loads(z.read("Metadata/project_settings.config"))
        info, k = re.subn(r'(key="printer_model_id" value=")[^"]*(")', rf"\g<1>{model_id}\g<2>", info)
        assert k == 1, "printer_model_id not found in slice_info.config"
        s = summarise(info, gcode, proj, res["pockets"])
        assert s["nozzle"] == NOZZLE_SIDE[n], (s["nozzle"], n)
        if n == PRINT_WITH:
            a1.rezip(sliced_dir / "s.gcode.3mf", HERE / "h2d-corrosion-all.gcode.3mf",
                     {"Metadata/slice_info.config": info.encode()})
            out = s
        else:
            out["other_nozzle_check"] = {kk: s[kk] for kk in ("nozzle", "time_h", "filament_g", "pause_count",
                                                              "extrusion_xy_extent_mm")}
            out["other_nozzle_check"]["pockets_ok"] = len(s["magnet_pockets"]) == len(res["pockets"])
    return out


def summarise(info: str, gcode: str, proj: dict, pockets):
    meta = dict(re.findall(r'<metadata key="([^"]+)" value="([^"]*)"/>', info))
    out = {"slicer_version": re.search(r'X-BBL-Client-Version" value="([^"]+)"', info).group(1),
           "time_s": int(float(meta["prediction"])), "time_h": round(float(meta["prediction"]) / 3600, 2),
           "filament_g": float(meta["weight"]), "pause_count": int(meta.get("pause_count", 0)),
           "filament_m": float(re.search(r'used_m="([\d.]+)"', info).group(1)),
           "bed_type": proj.get("curr_bed_type"),
           "bed_temp_C": int(re.search(r"^; textured_plate_temp = (\d+)", gcode, re.M).group(1)),
           "nozzle_temp_C": int(re.search(r"^; nozzle_temperature = (\d+)", gcode, re.M).group(1)),
           "filament_map_mode": proj.get("filament_map_mode")}
    # Which nozzle prints: slice_info's filament_maps is the extruder used for each filament (1 left, 2 right).
    out["nozzle"] = NOZZLE_SIDE.get(int(meta["filament_maps"].split()[0]), "?")
    assert [str(v) for v in proj.get("filament_map", [])][:1] == meta["filament_maps"].split()[:1], "filament map"
    # When each pause comes: the last progress report (M73 P<percent> R<minutes left>) before it.
    out["pauses"] = []
    for m in re.finditer(r"^M400 U1", gcode, re.M):
        before = gcode[:m.start()]
        z = re.findall(r"^; Z_HEIGHT: ([\d.]+)", before, re.M)[-1]
        pct, left = re.findall(r"^M73 P(\d+) R(\d+)", before, re.M)[-1]
        out["pauses"].append({"before_layer_z": float(z), "progress_pct": int(pct),
                              "elapsed_h": round(out["time_s"] / 3600 - int(left) / 60, 2),
                              "remaining_h": round(int(left) / 60, 2)})
    # Where the extrusions landed: inside the bed, and inside the printing nozzle's reach.
    xs, ys = [], []
    for _, _, x0, y0, x1, y1 in a1.extrusions(gcode):
        xs += [x0, x1]
        ys += [y0, y1]
    ext = [round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1)]
    out["extrusion_xy_extent_mm"] = ext
    lo, hi = REACH[out["nozzle"]]
    assert lo <= ext[0] and ext[2] <= hi and 0 <= ext[1] and ext[3] <= BED_Y, ext
    out["magnet_pockets"] = a1.pocket_check(gcode, pockets)
    out["key_pockets"] = key_pocket_check(gcode, ITEMS_PLACED)
    out["key_fit"] = key_fit_check(gcode, ITEMS_PLACED)
    return out


def key_pockets_on_plate(items):
    """(part name, x, y, z range of the pocket in print orientation) for every deck-key pocket on the plate."""
    table = json.loads((HERE.parent / "cad" / "deck_keys.json").read_text())["parts"]
    out = []
    for it in items:
        if it["key"] not in KEYED:
            continue
        _, _, src, orient, _, _ = PARTS[it["key"]]
        raw = a1.trimesh.load(a1.AC / src, force="mesh")
        if orient is not None:
            raw.apply_transform(orient)
        lo, hi = raw.bounds
        for pk in table[KEYED[it["key"]]]["pockets"]:
            pt = np.array([pk["x"], pk["y"], pk["underside_z"], 1.0])
            if orient is not None:
                pt = orient @ pt
            x = pt[0] - (lo[0] + hi[0]) / 2 + it["x"]
            y = pt[1] - (lo[1] + hi[1]) / 2 + it["y"]
            z_open = pt[2] - lo[2]  # the pocket's mouth, in print z
            zs = (z_open, z_open + POCKET_DEPTH) if orient is None else (z_open - POCKET_DEPTH, z_open)
            out.append((it["name"], x, y, zs))
    return out


def pocket_corners_on_plate(items):
    """The direction (degrees, bed frame) of each deck-key pocket's reference corner, in key_pockets_on_plate's order.
    Turned over (FLIP, about x), a corner at angle a points at -a."""
    table = json.loads((HERE.parent / "cad" / "deck_keys.json").read_text())["parts"]
    out = []
    for it in items:
        if it["key"] not in KEYED:
            continue
        orient = PARTS[it["key"]][3]
        for pk in table[KEYED[it["key"]]]["pockets"]:
            a = pk["corner_deg"] if orient is None else -pk["corner_deg"]
            out.append((a + it["rot"]) % 360)
    return out


def key_pocket_check(gcode: str, items):
    """Each deck-key pocket in the sliced G-code: open in a layer at mid-depth (nothing printed within 2.3 mm of
    its centre; the pocket's flats are 2.65 mm from it), and roofed over in the first whole layer past its floor."""
    layers = {}
    for z, _, x0, y0, x1, y1 in a1.extrusions(gcode):
        layers.setdefault(z, []).append((x0, y0, x1, y1))
    zs_all = sorted(layers)

    def nearest(zl, px, py):
        seg = np.asarray(layers[zl])
        a, b = seg[:, :2], seg[:, 2:]
        ab = b - a
        t = np.clip(((px - a[:, 0]) * ab[:, 0] + (py - a[:, 1]) * ab[:, 1]) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
        return float(np.min(np.hypot(a[:, 0] + t * ab[:, 0] - px, a[:, 1] + t * ab[:, 1] - py)))

    out = []
    for name, px, py, (z0, z1) in key_pockets_on_plate(items):
        mid = min(zs_all, key=lambda z: abs(z - (z0 + z1) / 2))
        # the roof: for a pocket opening downward (on the bed), the first layer whose bottom is above z1;
        # for one opening upward (a part printed upside down), the last layer whose top is below z0
        roof = min(z for z in zs_all if z - 0.2 >= z1 - 1e-6) if z0 < 0.5 else max(z for z in zs_all if z <= z0 + 1e-6)
        open_mm, roof_mm = nearest(mid, px, py), nearest(roof, px, py)
        assert open_mm > 2.3 and roof_mm < 0.5, f"{name}: key pocket at ({px:.1f}, {py:.1f}) open {open_mm:.2f}, roof {roof_mm:.2f}"
        out.append({"part": name, "pocket_xy": [round(px, 2), round(py, 2)], "pocket_print_z": [round(z0, 2), round(z1, 2)],
                    f"nearest_extrusion_mm_at_z_{mid}": round(open_mm, 2), f"nearest_extrusion_mm_at_z_{roof}": round(roof_mm, 2)})
    return out


def outer_walls(gcode: str):
    """{layer z: [(line width, x0, y0, x1, y1)]} for every '; FEATURE: Outer wall' extrusion, arcs as 0.2 mm chords."""
    # a1.extrusions' parser, also tracking each move's '; LINE_WIDTH:'
    walls = {}
    z = feat = x = y = width = None
    for line in gcode.splitlines():
        if line.startswith("; Z_HEIGHT:"):
            z = round(float(line.split(":")[1]), 2)
            continue
        if line.startswith("; FEATURE:"):
            feat = line.split(":", 1)[1].strip()
            continue
        if line.startswith("; LINE_WIDTH:"):
            width = float(line.split(":")[1])
            continue
        if not line.startswith(("G0 ", "G1 ", "G2 ", "G3 ")):
            continue
        w = {t[0]: float(t[1:]) for t in line.split(";")[0].split()[1:] if t[0] in "XYEIJ" and len(t) > 1}
        nx, ny = w.get("X", x), w.get("Y", y)
        if None not in (x, y, nx, ny, z) and feat == "Outer wall" and w.get("E", 0.0) > 0:
            if line.startswith(("G2", "G3")):
                cx, cy = x + w.get("I", 0.0), y + w.get("J", 0.0)
                r = math.hypot(x - cx, y - cy)
                a0, a1_ = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
                if line.startswith("G2"):
                    while a1_ >= a0:
                        a1_ -= 2 * math.pi
                else:
                    while a1_ <= a0:
                        a1_ += 2 * math.pi
                n = max(2, int(abs(a1_ - a0) * r / 0.2) + 2)
                pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1_, n)]
                for (px, py), (qx, qy) in zip(pts, pts[1:]):
                    walls.setdefault(z, []).append((width, px, py, qx, qy))
            else:
                walls.setdefault(z, []).append((width, x, y, nx, ny))
        x, y = nx, ny
    return walls


def tri_outline(cx, cy, r_round, corner_deg):
    from shapely.geometry import Polygon
    pts = [(cx + TRI_R * math.cos(math.radians(corner_deg + 120 * k)), cy + TRI_R * math.sin(math.radians(corner_deg + 120 * k)))
           for k in range(3)]
    return Polygon(pts).buffer(r_round, resolution=48)


def loop_size(segs, cx, cy, corner_deg, path_r, grow):
    """The as-printed size of a nub (grow +1) or a pocket (grow -1) on one layer: the outer-wall toolpath that
    follows the outline (within 0.3 mm of the rounded triangle of corner radius path_r), offset by half its line
    width to the plastic's edge. A runs along the corner's axis (corner to opposite flat), B across it."""
    from shapely.geometry import Point, Polygon
    ideal = tri_outline(cx, cy, path_r, corner_deg).exterior
    pick = [sg for sg in segs if ideal.distance(Point((sg[1] + sg[3]) / 2, (sg[2] + sg[4]) / 2)) < 0.3]
    if len(pick) < 12:
        return None
    pts = [(sg[1], sg[2]) for sg in pick] + [(sg[3], sg[4]) for sg in pick]
    pts.sort(key=lambda q: math.atan2(q[1] - cy, q[0] - cx))
    w = float(np.median([sg[0] for sg in pick]))
    poly = Polygon(pts).buffer(grow * w / 2, join_style=1, resolution=48)
    bx0, by0, bx1, by1 = poly.bounds
    along_y = abs(math.sin(math.radians(corner_deg))) > 0.5
    a, b = (by1 - by0, bx1 - bx0) if along_y else (bx1 - bx0, by1 - by0)
    return round(a, 3), round(b, 3), w


def key_fit_check(gcode: str, items):
    """The fit as sliced. Each key's nub and pill, and each deck-key pocket, measured from their outer-wall
    toolpaths plus half the line width, layer by layer; then each key's press a side in each pocket."""
    walls = outer_walls(gcode)
    zs = sorted(walls)
    out = {"method": "outer-wall toolpaths, arcs as 0.2 mm chords, offset by half their line width; A corner to "
                     "opposite flat, B across two corners; medians over the layers listed", "keys": {}, "pockets": []}
    nubs = {}
    for it in items:
        if it["key"] not in KEY_PRESS:
            continue
        press = KEY_PRESS[it["key"]]
        corner = (-90.0 + it["rot"]) % 360
        sizes = [loop_size(walls[z], it["x"], it["y"], corner, POCKET_R + press - 0.21, +1)
                 for z in zs if KEY_NUB_Z[0] < z <= KEY_NUB_Z[1]]
        sizes = [v for v in sizes if v]
        assert len(sizes) >= 6, f"{it['name']}: nub not found in the G-code"
        pill = [sg for sg in walls[KEY_PILL_Z] if abs(sg[1] - it["x"]) < 7 and abs(sg[2] - it["y"]) < 13.5]
        px = [v for sg in pill for v in (sg[1], sg[3])]
        pw = float(np.median([sg[0] for sg in pill]))
        nubs.setdefault(it["key"], []).append({"name": it["name"], "A": [v[0] for v in sizes], "B": [v[1] for v in sizes],
                                               "pill_w": max(px) - min(px) + pw})
    for k, recs in nubs.items():
        a = [v for r in recs for v in r["A"]]
        b = [v for r in recs for v in r["B"]]
        out["keys"][k] = {"keys": len(recs), "nub_A_mm": round(float(np.median(a)), 3), "nub_B_mm": round(float(np.median(b)), 3),
                          "nub_A_range_mm": [min(a), max(a)], "nub_B_range_mm": [min(b), max(b)],
                          "nub_layers_z": [z for z in zs if KEY_NUB_Z[0] < z <= KEY_NUB_Z[1]],
                          "pill_w_mm": round(float(np.median([r["pill_w"] for r in recs])), 3), "pill_layer_z": KEY_PILL_Z}
    for (name, px, py, (z0, z1)), corner in zip(key_pockets_on_plate(items), pocket_corners_on_plate(items)):
        layer_zs = [z for z in zs if z0 + 0.2 + 1e-6 < z <= z1 + 1e-6 and z > 0.2 + 1e-6]
        sizes = [loop_size(walls[z], px, py, corner, POCKET_R + 0.21, -1) for z in layer_zs]
        sizes = [v for v in sizes if v]
        assert len(sizes) >= 6, f"{name}: pocket at ({px:.1f}, {py:.1f}) not found in the G-code"
        rec = {"part": name, "pocket_xy": [round(px, 2), round(py, 2)], "layers": len(sizes),
               "A_mm": round(float(np.median([v[0] for v in sizes])), 3), "B_mm": round(float(np.median([v[1] for v in sizes])), 3)}
        if z0 < 0.5:  # opens onto the bed: the first layer, with the profile's elephant-foot compensation
            first = loop_size(walls[min(zs)], px, py, corner, POCKET_R + 0.25, -1)
            if first:
                rec["first_layer_A_B_mm"] = [first[0], first[1]]
        rec["press_each_side_mm"] = {k: {"A": round((v["nub_A_mm"] - rec["A_mm"]) / 2, 3), "B": round((v["nub_B_mm"] - rec["B_mm"]) / 2, 3)}
                                     for k, v in out["keys"].items()}
        for k, v in rec["press_each_side_mm"].items():
            assert abs(v["A"] - KEY_PRESS[k]) < 0.03 and abs(v["B"] - KEY_PRESS[k]) < 0.03, (name, k, v)
        out["pockets"].append(rec)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bambu", type=Path, help="unpacked Bambu Studio AppImage (squashfs-root)")
    args = ap.parse_args()

    items = placed()
    global ITEMS_PLACED
    ITEMS_PLACED = items
    res = check(items)
    res["key_pockets_on_plate"] = len(key_pockets_on_plate(items))
    work = Path(tempfile.mkdtemp(prefix="h2dplate-"))
    if args.bambu:
        presets, model_id = flatten_presets(args.bambu, work)
        res["slice"] = bambu_plate(items, res, args.bambu, presets, model_id, work)
        assert res["slice"]["pause_count"] == len(PAUSES), "pause count"
        assert [p["before_layer_z"] for p in res["slice"]["pauses"]] == [p["pause_before_layer_z"] for p in res["pauses"]]
    s = res.get("slice")
    print(f"{len(items)} pieces, min gap {res['min_gap_mm']} mm ({' / '.join(res['closest_pair'])}), "
          f"extent {res['layout_extent_mm']}" + (f", {s['time_h']} h, {s['filament_g']} g, pauses {s['pauses']}" if s else ""))

    draw(items, res, HERE / "plate.png")
    summary = {
        "made_by": "make_h2d_plate.py",
        "printer": MACHINE, "process": PROCESS, "filament": FILAMENT,
        "bed_mm": [BED_X, BED_Y, BED_Z], "nozzle_reach_x_mm": REACH, "layout_kept_in_x_mm": BOTH_X,
        "wrap_detection_zone_mm": WRAP_ZONE, "margin_mm": MARGIN, "min_gap_allowed_mm": GAP,
        "plate_name": PLATE_NAME,
        "not_printed": [{"bom": b, "part": p, "why": w} for b, p, w in NOT_PRINTED],
        "pieces": len(items),
        **{k: v for k, v in res.items() if k != "pockets"},
        "parts": part_rows(items),
        "placements": [{"name": it["name"], "centre_xy": [it["x"], it["y"]], "rot_z": it["rot"],
                        "footprint_mm": it["footprint_mm"], "height_mm": it["height_mm"]} for it in items],
    }
    (HERE / "plate.json").write_text(json.dumps(summary, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
