#!/usr/bin/env python3
"""The H2D reprint of 2026-12-03: the parts that need finer detail, with a 0.2 mm nozzle and supports, in PETG.

Ben asked on #264 (2026-12-03) to reprint the electrode caps, the electrode carriers, the coupon tray, the tube rack
and the "coupon tray lids (B03)" with a 0.2 mm nozzle, white PETG and supports, after the PETG plate of 2026-12-01
(make_h2d_plate.py, 0.4 mm nozzle, no supports). Checking the first slice, he asked for all seven lids and took the
tube rack off; the tube rack's support settings below stay, for a reprint of it. This script lays those parts out on one
H2D plate and slices it on Bambu's 0.2 mm nozzle profiles, with tree supports on, for the left nozzle.

Supports are kept out of the pockets that must stay empty, by painting the pockets' roofs as support blockers:
- the lids' magnet pockets, which take two magnets each at the pause;
- the coupon tray's four deck-key pockets, whose walls set the key's 0.05 mm press;
- the tube rack's 16 tube-tip recesses, which would otherwise draw supports up through the tube holes.
The G-code is then checked layer by layer: nothing is printed in a magnet pocket below its pause, or in a key pocket,
and the key pockets' as-sliced sizes are compared with the keys printed on 2026-12-01 (../h2d/plate.json).

It reuses make_h2d_plate.py's layout checks, preset handling and G-code checks, and ../a1-mini/make_plates.py's
parts, so the parts are the same meshes in the same print orientations.

    python make_h2d_reprint.py
    python make_h2d_reprint.py --bambu /tmp/bambu/squashfs-root

Writes reprint-0.2/: plate.png (the layout), plate.json and, with --bambu, the project (.3mf), the sliced file
(.gcode.3mf) and sliced.png (the toolpaths, with the supports, from above and in sections).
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
from shapely.geometry import MultiPoint, Point

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_h2d_plate as h2d  # noqa: E402

a1 = h2d.a1
PARTS = h2d.PARTS
OUT = HERE / "reprint-0.2"
STEM = "h2d-reprint-0.2"

# Bambu's profiles for the H2D's 0.2 mm nozzle. The process is the nozzle's default (0.10 mm layers, 4 walls, 7 top
# and 5 bottom layers); the PETG is the lab's white spool, Bambu PETG Basic (AMS A3 on 2026-12-01 and 2026-12-03).
h2d.MACHINE = "Bambu Lab H2D 0.2 nozzle"
h2d.PROCESS = "0.10mm Standard @BBL H2D 0.2 nozzle"
h2d.FILAMENT = "Bambu PETG Basic @BBL H2D 0.2 nozzle"
LAYER = 0.1
a1.LAYER = a1.FIRST_LAYER = LAYER  # pause_layer() and pocket_check() work in these layers
NOZZLE_MM = 0.2

# Supports: Bambu's tree(auto) at its 30 degree threshold, everywhere. PETG sticks to itself, so the gap between a
# support's top and the part is two layers (0.2 mm) instead of the profile's one, as for PETG on a 0.4 mm nozzle.
SUPPORT = {"enable_support": "1", "support_type": "tree(auto)", "support_threshold_angle": "30",
           "support_on_build_plate_only": "0", "support_top_z_distance": "0.2", "support_bottom_z_distance": "0.2"}

h2d.PLATE_NAME = "Corrosion reprint, 0.2 mm nozzle, supports"

# (part, x, y, z-rotation), x, y the centre of the part's footprint on the bed. The seven lids in a row at the front,
# for the magnets at the pause; the tray behind them; the caps and carriers to the right. Ben on #264
# (2026-12-03T23:12Z): all seven lids (five -006, one -008, one -010), and no tube rack.
ITEMS = [
    ("lid_006", 75, 40, 0), ("lid_006", 105, 40, 0), ("lid_006", 135, 40, 0), ("lid_006", 165, 40, 0),
    ("lid_006", 195, 40, 0), ("lid_008", 225, 40, 0), ("lid_010", 255, 40, 0),
    ("tray", 110, 102.5, 0), ("cap", 205, 90, 0), ("cap", 240, 90, 0),
    ("carrier", 200, 125, 0), ("carrier", 215, 125, 0), ("carrier", 230, 125, 0),
]
h2d.ITEMS = ITEMS
h2d.PAUSES = [(5.6, h2d.LID_KEYS, "fourteen 4 x 2 mm magnets, two per lid, same pole up")]
h2d.NOT_PRINTED = []

# The pockets that must stay empty. Magnet pockets: 4.1 mm across, roof at z 5.6 in the lid. Key pockets: the
# tray's, roof at z 2.1, opening onto the bed. (The tube rack prints upside down, so its key pockets open upward
# and need no support.)
MAGNET_R, KEY_CLEAR_R = 2.05, 2.3
# The tube rack, upside down: each tube's tip recess in the base plate has a 4.8 mm ceiling at z 29. Supported, it
# draws trees from the bed up through the 16 tube holes (seen in Studio's preview, 2026-12-03), so those ceilings
# are blocked too: a 4.8 mm circle bridges, and nothing touches that face.
TUBE_TIP_ROOF_Z = 29.0
# Blocking those alone wasn't enough: the base plate's underside (z 27) right over each hole still drew a column of
# support from the bed up through the hole. So the underside is blocked within 1 mm outside each hole as well, and
# its supports stand on the hole plate between the holes. The 2.7 mm ring left round each recess bridges.
TUBE_CEILING_Z, TUBE_BLOCK_R = 27.0, 5.1
# Even then, tree supports for the rest of that underside wandered over the holes on their way down and stood on
# the bed inside them (14 of 16). Normal supports drop straight down; in Bambu's snug style they also keep the
# blocked rings open (its grid style filled them back in). So the rack's supports land on the hole plate between
# the holes, and come out through the rack's open front and back.
PER_PART_SUPPORT = {"tube_rack": {"support_type": "normal(auto)", "support_style": "snug"}}
# The four end holes cut 1.1 mm into the end walls up to z 3.5; that ledge's ceiling drew support up from the bed
# inside those holes. A 1.1 mm ledge needs none, so it is blocked as well.
TUBE_LEDGE_Z = 3.5


def tube_holes(it):
    """The tube rack's 16 tube holes, as shapely polygons in bed x-y, from a section through its hole plate."""
    from shapely.geometry import Polygon
    sec = a1.section_xy(it["mesh"], 1.25)
    holes = [Polygon(h.coords) for g in getattr(sec, "geoms", [sec]) for h in g.interiors]
    holes = [h for h in holes if h.area > 30]
    assert len(holes) == 16, len(holes)
    return holes


def blocker_faces(mesh, items_xy, z_roof, radius):
    """Indices of the mesh's downward-facing triangles at z_roof within radius of any (x, y)."""
    n = mesh.face_normals
    c = mesh.triangles_center
    sel = (n[:, 2] < -0.9) & (np.abs(c[:, 2] - z_roof) < 0.02)
    if not items_xy:
        return np.zeros(0, int)
    d = np.min([np.hypot(c[:, 0] - x, c[:, 1] - y) for x, y in items_xy], axis=0)
    return np.nonzero(sel & (d < radius))[0]


def paint_blockers(p3mf: Path, items, magnet_pockets, key_pockets):
    """Mark the roof triangles of the magnet and key pockets as painted support blockers (paint_supports="8", a
    whole triangle in TriangleSelector's encoding: state 2, not split) in the CLI's project. Returns the count per
    object."""
    import trimesh
    with zipfile.ZipFile(p3mf) as z:
        names = z.namelist()
        files = {n: z.read(n) for n in names}
    ms = files["Metadata/model_settings.config"].decode()
    main = files["3D/3dmodel.model"].decode()
    obj_name = dict(re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="([^"]+)\.stl"/>', ms))
    comp = {oid: (path, tr) for oid, path, tr in re.findall(
        r'<object id="(\d+)"[^>]*type="model">\s*<components>\s*<component p:path="([^"]+)" objectid="\d+"[^>]*'
        r'transform="([^"]+)"', main)}
    build = dict(re.findall(r'<item objectid="(\d+)"[^>]*transform="([^"]+)"', main))
    by_name = {it["name"]: it for it in items}
    counts, edits = {}, {}
    for oid, name in obj_name.items():
        it = by_name[name]
        roofs = []
        mp = [(x, y) for (h, nm, x, y) in magnet_pockets if nm == name]
        if mp:
            roofs.append((mp, 5.6, MAGNET_R + 0.3))
        kp = [(x, y) for (nm, x, y, (z0, z1)) in key_pockets if nm == name and z0 < 0.5]
        if kp:
            roofs.append((kp, h2d.POCKET_DEPTH, 4.5))
        if it["key"] == "tube_rack":  # the 16 tube-tip recesses' ceilings, and the base plate's underside over each hole
            roofs.append(([(it["x"], it["y"])], TUBE_TIP_ROOF_Z, 60.0))
            roofs.append(([h.centroid.coords[0] for h in tube_holes(it)], TUBE_CEILING_Z, TUBE_BLOCK_R))
            roofs.append(([(it["x"], it["y"])], TUBE_LEDGE_Z, 60.0))
        if not roofs:
            continue
        path, tr = comp[oid]
        t = np.eye(4)
        v = [float(s) for s in tr.split()]
        t[:3, :3] = np.array(v[:9]).reshape(3, 3).T
        t[:3, 3] = v[9:]
        b = np.eye(4)
        vb = [float(s) for s in build[oid].split()]
        b[:3, :3] = np.array(vb[:9]).reshape(3, 3).T
        b[:3, 3] = vb[9:]
        xml = files[path.lstrip("/")].decode()
        verts = np.array([[float(a), float(b_), float(c)] for a, b_, c in
                          re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"/>', xml)])
        tris = np.array([[int(a), int(b_), int(c)] for a, b_, c in
                         re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml)])
        w = (b @ t @ np.c_[verts, np.ones(len(verts))].T).T[:, :3]
        m = trimesh.Trimesh(w, tris, process=False)
        assert abs(m.bounds[0][2]) < 1e-3, (name, m.bounds)
        pick = set()
        for xy, zr, r in roofs:
            f = blocker_faces(m, xy, zr, r)
            assert len(f) > 0, f"{name}: no roof triangles at z {zr}"
            pick.update(int(i) for i in f)
        k = [-1]

        def tag(mm):
            k[0] += 1
            return mm.group(0)[:-2] + ' paint_supports="8"/>' if k[0] in pick else mm.group(0)
        xml = re.sub(r'<triangle v1="\d+" v2="\d+" v3="\d+"[^>]*/>', tag, xml)
        assert k[0] + 1 == len(tris)
        edits[path.lstrip("/")] = xml.encode()
        counts[name] = len(pick)
    return counts, edits


def pocket_floor(mesh, x, y, z_top):
    """The floor of the pocket whose roof is at z_top over (x, y), in print z: the highest z below it where (x, y)
    is inside the part's section again."""
    z = z_top - 0.05
    while z > 0.05:
        s = a1.section_xy(mesh, z)
        if s.contains(Point(x, y)):
            return round(z + 0.05, 2)
        z -= 0.05
    return 0.0


def empty_pocket_check(gcode, items, magnet_pockets, key_pockets):
    """Every layer inside each magnet pocket (floor to the pause) and each key pocket (bed to roof): nothing
    printed within MAGNET_R - 0.5 mm / KEY_CLEAR_R of the pocket's centre, supports included."""
    layers = {}
    for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
        layers.setdefault(z, []).append((x0, y0, x1, y1))

    def nearest(zl, px, py):
        seg = np.asarray(layers.get(zl, [(1e9, 1e9, 1e9, 1e9)]))
        a, b = seg[:, :2], seg[:, 2:]
        ab = b - a
        t = np.clip(((px - a[:, 0]) * ab[:, 0] + (py - a[:, 1]) * ab[:, 1]) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
        return float(np.min(np.hypot(a[:, 0] + t * ab[:, 0] - px, a[:, 1] + t * ab[:, 1] - py)))

    by_name = {it["name"]: it for it in items}
    out = []
    for h, name, px, py in magnet_pockets:
        floor = pocket_floor(by_name[name]["mesh"], px, py, h)
        zs = [z for z in sorted(layers) if floor + 1e-6 < z <= h + 1e-6]
        d = min(nearest(z, px, py) for z in zs)
        assert d > MAGNET_R - 0.5, f"{name}: something printed in the magnet pocket at ({px:.1f}, {py:.1f}): {d:.2f} mm"
        out.append({"part": name, "pocket": "magnet", "xy": [round(px, 2), round(py, 2)], "z": [floor, h],
                    "layers": len(zs), "nearest_extrusion_mm": round(d, 2)})
    for name, px, py, (z0, z1) in key_pockets:
        zs = [z for z in sorted(layers) if z0 + LAYER + 1e-6 < z <= z1 + 1e-6] if z0 < 0.5 else \
             [z for z in sorted(layers) if z0 + LAYER + 1e-6 < z <= z1 + 1e-6]
        d = min(nearest(z, px, py) for z in zs)
        assert d > KEY_CLEAR_R, f"{name}: something printed in the key pocket at ({px:.1f}, {py:.1f}): {d:.2f} mm"
        out.append({"part": name, "pocket": "deck key", "xy": [round(px, 2), round(py, 2)],
                    "z": [round(z0, 2), round(z1, 2)], "layers": len(zs), "nearest_extrusion_mm": round(d, 2)})
    return out


def tube_hole_check(gcode, items):
    """No support inside the tube rack's tube holes (the hole plate, on the bed, z 0 to 2.5)."""
    out = []
    for it in items:
        if it["key"] != "tube_rack":
            continue
        holes = tube_holes(it)
        grown = [h.buffer(0.5) for h in holes]
        bad = set()
        for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
            if z > 2.6 or not feat.lower().startswith("support"):
                continue
            p = Point((x0 + x1) / 2, (y0 + y1) / 2)
            bad.update(i for i, h in enumerate(grown) if h.contains(p))
        assert not bad, f"{it['name']}: support in {len(bad)} tube holes"
        out.append({"part": it["name"], "tube_holes": len(holes), "holes_with_support_below_z_2.6": 0})
    return out


def support_summary(gcode, items):
    """Where the supports are: for each part, the support extrusions over its footprint (by layer z), in mm of
    toolpath, the z range and the area they cover from above."""
    from shapely.ops import unary_union
    hulls = [(it["name"], MultiPoint(it["mesh"].vertices[:, :2]).convex_hull) for it in items]
    per = {}
    for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
        if not feat.lower().startswith("support"):
            continue
        p = Point((x0 + x1) / 2, (y0 + y1) / 2)
        name = min(hulls, key=lambda h: h[1].distance(p))[0]
        r = per.setdefault(name, {"length_mm": 0.0, "z": [z, z], "segs": []})
        r["length_mm"] += math.hypot(x1 - x0, y1 - y0)
        r["z"] = [min(r["z"][0], z), max(r["z"][1], z)]
        if len(r["segs"]) < 200000:
            r["segs"].append((x0, y0, x1, y1))
    out = {}
    for name, r in per.items():
        segs = np.asarray(r["segs"])
        cover = unary_union([MultiPoint([(s[0], s[1]), (s[2], s[3])]).buffer(0.3) for s in segs[::7]])
        out[name] = {"toolpath_m": round(r["length_mm"] / 1000, 2), "z_mm": [round(v, 2) for v in r["z"]],
                     "plan_area_cm2": round(cover.area / 100, 1)}
    return out


def bambu_plate(items, res, bambu: Path, work: Path):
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
        m = it["mesh"]
        if it["key"] == "tube_rack":
            # Its base plate's underside is a few big triangles, and a painted blocker covers whole triangles, so
            # split them to 1.5 mm first: the same solid, in small enough pieces to block only round the holes.
            import trimesh
            v, fc = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=1.5)
            m = trimesh.Trimesh(v, fc)
            assert m.is_watertight and abs(m.volume - it["mesh"].volume) < 1e-3 * it["mesh"].volume
        m.export(f)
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
        infill = PARTS[it["key"]][4]
        extra = []
        if infill:
            extra.append(f'<metadata key="sparse_infill_density" value="{infill}"/>')
        if it["key"] in h2d.LID_KEYS + ("cap",):
            extra.append('<metadata key="seam_slope_type" value="all"/>')
        extra += [f'<metadata key="{k_}" value="{v_}"/>' for k_, v_ in PER_PART_SUPPORT.get(it["key"], {}).items()]
        if extra:
            pat = f'(<object id="\\d+">\\s*<metadata key="name" value="{re.escape(it["name"])}\\.stl"/>)'
            ms, n = re.subn(pat, lambda mm: mm.group(1) + "\n    " + "\n    ".join(extra), ms)
            assert n == 1, it["name"]
    ms, n = re.subn(r'<metadata key="plater_name" value="[^"]*"/>',
                    f'<metadata key="plater_name" value="{h2d.PLATE_NAME}"/>', ms)
    assert n == 1
    ms, n = re.subn(r'<metadata key="filament_map_mode" value="[^"]*"/>',
                    '<metadata key="filament_map_mode" value="Manual"/>\n'
                    f'    <metadata key="filament_maps" value="{h2d.PRINT_WITH}"/>', ms)
    assert n == 1
    layers = "".join(f'<layer top_z="{p["pause_before_layer_z"]}" type="1" extruder="1" color="" extra="" '
                     f'gcode="M400 U1"/>\n' for p in res["pauses"])
    counts, edits = paint_blockers(raw / "p.3mf", items, res["pockets"], h2d.key_pockets_on_plate(items))
    edits.update({"Metadata/model_settings.config": ms.encode(),
                  "Metadata/custom_gcode_per_layer.xml": (
                      '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n'
                      f'{layers}<mode value="SingleExtruder"/>\n</plate>\n</custom_gcodes_per_layer>\n').encode()})
    project = OUT / f"{STEM}.3mf"
    a1.rezip(raw / "p.3mf", project, edits)

    sliced = work / "sliced"
    sliced.mkdir()
    a1.run([app, "--slice", "0", *settings, *side, "--outputdir", sliced, "--export-3mf", "s.gcode.3mf",
            str(project)], work)
    with zipfile.ZipFile(sliced / "s.gcode.3mf") as z:
        info = z.read("Metadata/slice_info.config").decode()
        gcode = z.read("Metadata/plate_1.gcode").decode()
        proj = json.loads(z.read("Metadata/project_settings.config"))
    info, k = re.subn(r'(key="printer_model_id" value=")[^"]*(")', rf"\g<1>{model_id}\g<2>", info)
    assert k == 1
    a1.rezip(sliced / "s.gcode.3mf", OUT / f"{STEM}.gcode.3mf", {"Metadata/slice_info.config": info.encode()})
    s = h2d.summarise(info, gcode, proj, res["pockets"])
    assert s["nozzle"] == "left", s["nozzle"]
    s["nozzle_mm"] = [float(v) for v in proj["nozzle_diameter"]]
    s["layer_height_mm"] = float(proj["layer_height"])
    s["support"] = {k_: proj.get(k_) for k_ in SUPPORT}
    s["support_blocker_triangles"] = counts
    s["empty_pockets"] = empty_pocket_check(gcode, items, res["pockets"], h2d.key_pockets_on_plate(items))
    s["supports_by_part"] = support_summary(gcode, items)
    s["tube_holes"] = tube_hole_check(gcode, items)
    # The key pockets as sliced, against the keys printed on 2026-12-01 with the 0.4 mm nozzle.
    old = json.loads((HERE / "plate.json").read_text())["slice"]["key_fit"]["keys"]
    for rec in s["key_fit"]["pockets"]:
        rec["press_each_side_mm"] = {k_: {"A": round((v["nub_A_mm"] - rec["A_mm"]) / 2, 3),
                                          "B": round((v["nub_B_mm"] - rec["B_mm"]) / 2, 3)} for k_, v in old.items()}
    s["key_fit"]["keys_printed_2026_12_01"] = {k_: {kk: v[kk] for kk in ("keys", "nub_A_mm", "nub_B_mm")}
                                              for k_, v in old.items()}
    return s, gcode


def draw_layout(items, res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MplPolygon, Rectangle
    from trimesh.path.polygons import projected

    fig, ax = plt.subplots(figsize=(12.5, 9.6))
    ax.add_patch(Rectangle((0, 0), h2d.BED_X, h2d.BED_Y, facecolor="#f4f4f2", edgecolor="#555", lw=1.2))
    for x0, x1 in ((0, h2d.BOTH_X[0]), (h2d.BOTH_X[1], h2d.BED_X)):
        ax.add_patch(Rectangle((x0, 0), x1 - x0, h2d.BED_Y, facecolor="#e2e2de", edgecolor="none", hatch="///", alpha=0.8))
    wx0, wy0, wx1, wy1 = h2d.WRAP_ZONE
    ax.add_patch(Rectangle((wx0, wy0), wx1 - wx0, min(wy1, h2d.BED_Y) - wy0, facecolor="#e9c7c7", edgecolor="#a55", lw=0.8))
    ax.text((wx0 + wx1) / 2, (wy0 + h2d.BED_Y) / 2, "wrap detection zone", ha="center", va="center", fontsize=7, color="#733")
    ax.text(h2d.BOTH_X[0] / 2, h2d.BED_Y / 2, "left nozzle only", rotation=90, ha="center", va="center", fontsize=8, color="#555")
    ax.text((h2d.BOTH_X[1] + h2d.BED_X) / 2, h2d.BED_Y / 2, "right nozzle only", rotation=90, ha="center", va="center",
            fontsize=8, color="#555")
    for it in items:
        solid = PARTS[it["key"]][4] == "100%"
        outline = projected(it["mesh"], normal=[0, 0, 1], ignore_sign=True, rpad=1e-4, apad=1e-4)
        mag = it["key"] in h2d.LID_KEYS
        for g in getattr(outline, "geoms", [outline]):
            ax.add_patch(MplPolygon(np.asarray(g.exterior.coords), closed=True, facecolor="#d9824b" if solid else "#7fa7c9",
                                    edgecolor="#7a1010" if mag else "#333", lw=1.8 if mag else 0.6))
            for hole in g.interiors:
                ax.add_patch(MplPolygon(np.asarray(hole.coords), closed=True, facecolor="#f4f4f2", edgecolor="#333", lw=0.4))
        if it["key"] != "carrier":
            label = PARTS[it["key"]][0] + ("\n" + it["key"][-3:].replace("0", "-0", 1) if it["key"] in h2d.LID_KEYS else "")
            ax.text(it["x"], it["y"], label, ha="center", va="center", fontsize=7.5,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    car = [it for it in items if it["key"] == "carrier"]
    ax.annotate(f"P02 x{len(car)}", xy=(car[-1]["x"] + 4, car[-1]["y"]), xytext=(car[-1]["x"] + 14, car[-1]["y"] + 12),
                fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6, color="#333"))
    s = res.get("slice")
    sub = f"{len(items)} pieces in PETG, 0.2 mm nozzle, with supports"
    if s:
        sub += f": {s['time_h']:.1f} h, {s['filament_g']:.0f} g"
    sub += "; magnet pause before z " + " and ".join(f"{p['pause_before_layer_z']:g}" for p in res["pauses"])
    ax.set_title("CubXL corrosion setup: the reprint of 3 Dec on the Bambu Lab H2D\n" + sub, fontsize=11, loc="left")
    ax.set_xlim(-4, h2d.BED_X + 4)
    ax.set_ylim(-4, h2d.BED_Y + 4)
    ax.set_aspect("equal")
    ax.set_xticks(np.arange(0, h2d.BED_X + 1, 50))
    ax.set_yticks(np.arange(0, h2d.BED_Y + 1, 40))
    ax.tick_params(labelsize=7)
    ax.set_xlabel("x (mm); front of the printer at y = 0", fontsize=8)
    handles = [Rectangle((0, 0), 1, 1, facecolor="#d9824b", edgecolor="#333"),
               Rectangle((0, 0), 1, 1, facecolor="#7fa7c9", edgecolor="#333"),
               Rectangle((0, 0), 1, 1, facecolor="white", edgecolor="#7a1010", lw=1.8)]
    ax.legend(handles, ["100 % infill", "profile infill (15 %)", "magnets go in at the pause"],
              loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8, frameon=False)
    ax.text(1.02, 0.84, "H2D bed 350 x 320 mm, seen from above.\nHatched: reached by one nozzle only.\n"
            "Labels are BOM IDs.\n\nBambu PETG Basic, 0.10 mm layers,\n0.2 mm nozzle (left), tree supports,\n"
            "textured PEI plate.\nTimes and grams are Bambu Studio's\nestimates.",
            transform=ax.transAxes, va="top", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=110, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def section(a, cx, cy, ang, half=0.12):
    """The toolpaths a (z, x0, y0, x1, y1) cut by the vertical plane through (cx, cy) at angle ang (degrees, in the
    bed's x-y): (lines along the plane as (t0, z, t1, z), points crossing it as (t, z)), t measured along the plane."""
    u = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))])
    n = np.array([-u[1], u[0]])
    p0, p1 = a[:, 1:3] - (cx, cy), a[:, 3:5] - (cx, cy)
    d0, d1 = p0 @ n, p1 @ n
    t0, t1 = p0 @ u, p1 @ u
    along = (np.abs(d0) <= half) & (np.abs(d1) <= half)
    cross = ~along & (np.minimum(d0, d1) <= half) & (np.maximum(d0, d1) >= -half)
    f = np.clip(np.where(np.abs(d1 - d0) > 1e-9, -d0 / np.where(np.abs(d1 - d0) > 1e-9, d1 - d0, 1), 0.5), 0, 1)
    tc = t0 + f * (t1 - t0)
    return np.c_[t0[along], a[along, 0], t1[along], a[along, 0]], np.c_[tc[cross], a[cross, 0]]


# One section per kind of part: (angle of the plane in degrees, offset of the plane from the part's centre, what
# it shows). The lids' and caps' diagonals run through both magnet pockets or both pin holes and the centre.
CUTS = {"lid_006": (math.degrees(math.atan2(8.92, 5.15)), (0, 0), "the counterbore and both magnet pockets"),
        "cap": (math.degrees(math.atan2(8.9, 5.15)), (0, 0), "the boss cavity, the carrier socket and both pin holes"),
        "carrier": (0, (0, 0), "the plug, flange and legs"),
        "tray": (90, (-35, 0), "two deck-key pockets and the two bus channels"),
        "tube_rack": (0, (0, 0), "along the rack: the hole plate on the bed, the base plate above")}


def draw_sliced(gcode, items, res, path):
    """The sliced plate: every extrusion from above (supports in orange), then a section through one of each kind
    of part, in its print orientation, with its supports."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    segs = {}
    for z, feat, x0, y0, x1, y1 in a1.extrusions(gcode):
        segs.setdefault("support" if feat.lower().startswith("support") else "model", []).append((z, x0, y0, x1, y1))
    S = {k: np.asarray(v) for k, v in segs.items()}
    COL = {"model": "#8a939c", "support": "#e07b16"}
    rack = any(it["key"] == "tube_rack" for it in items)
    fig = plt.figure(figsize=(17, 17 if rack else 14.5))
    gs = fig.add_gridspec(4 if rack else 3, 6, height_ratios=[3.2, 1.25, 1.25, 1.5][:4 if rack else 3], hspace=0.42,
                          wspace=0.35)
    ax = fig.add_subplot(gs[0, :4])
    for k in ("model", "support"):
        if k in S:
            a = S[k][np.argsort(S[k][:, 0])]
            ax.add_collection(LineCollection(a[:, 1:].reshape(-1, 2, 2), colors=COL[k], linewidths=0.2 if k == "model" else 0.3))
    for h, name, px, py in res["pockets"]:
        ax.plot(px, py, "o", mfc="none", mec="#b00000", ms=6, mew=1.4)
    for it in items:
        if it["key"] != "carrier" or it is [i for i in items if i["key"] == "carrier"][1]:
            lab = PARTS[it["key"]][0] + (" x3" if it["key"] == "carrier" else "")
            ax.text(it["x"], it["y"] + it["mesh"].extents[1] / 2 + 2.5, lab, ha="center", fontsize=9)
    ext = res["slice"]["extrusion_xy_extent_mm"]
    ax.set_xlim(ext[0] - 6, ext[2] + 6)
    ax.set_ylim(ext[1] - 6, ext[3] + 8)
    ax.set_aspect("equal")
    ax.set_title("From above: every toolpath (grey), the supports (orange), the magnet pockets (red rings). "
                 "Bed coordinates, mm", fontsize=10, loc="left")
    ax.tick_params(labelsize=7)

    s = res["slice"]
    txt = [f"{len(items)} pieces, {s['time_h']:.1f} h, {s['filament_g']:.0f} g of PETG",
           f"pause before z {s['pauses'][0]['before_layer_z']:g} mm, {s['pauses'][0]['elapsed_h']:.1f} h in", "",
           "Supports, by part (toolpath length,", "the z they reach):"]
    for it in items:
        r = s["supports_by_part"].get(it["name"])
        if r and it["name"].endswith("_1"):
            n = sum(1 for i in items if i["key"] == it["key"])
            txt.append(f"  {PARTS[it['key']][0]} {PARTS[it['key']][1].split(',')[0].split(' (')[0]}"
                       f"{' (each)' if n > 1 else ''}: {r['toolpath_m']:.1f} m, to z {r['z_mm'][1]:.1f}")
    nkey = sum(1 for p in h2d.key_pockets_on_plate(items) if p[3][0] < 0.5)
    txt += ["", "Kept empty (painted support blockers):",
            f"  the {len(res['pockets'])} magnet pockets, the tray's {nkey} key pockets",
            "", "Tree supports, 30 degrees, everywhere;", "0.2 mm gap above and below a support"]
    axt = fig.add_subplot(gs[0, 4:])
    axt.axis("off")
    axt.text(0, 1, "\n".join(txt), va="top", fontsize=9.5, family="DejaVu Sans")

    kinds = []
    for it in items:  # one of each kind of part; the three lids differ only in their bore, so one stands for them
        if it["key"] in CUTS and it["key"] not in [k["key"] for k in kinds]:
            kinds.append(it)
    cells = {"lid_006": gs[1, 0:2], "cap": gs[1, 2:4], "carrier": gs[1, 4:6], "tray": gs[2, 0:6]}
    if rack:
        cells["tube_rack"] = gs[3, 0:6]
    for it in kinds:
        ang, (ox, oy), what = CUTS[it["key"]]
        ax2 = fig.add_subplot(cells[it["key"]])
        lo, hi = it["mesh"].bounds
        for k in ("model", "support"):
            if k not in S:
                continue
            a = S[k]
            a = a[(np.minimum(a[:, 1], a[:, 3]) <= hi[0] + 4) & (np.maximum(a[:, 1], a[:, 3]) >= lo[0] - 4)
                  & (np.minimum(a[:, 2], a[:, 4]) <= hi[1] + 4) & (np.maximum(a[:, 2], a[:, 4]) >= lo[1] - 4)]
            lines, pts = section(a, it["x"] + ox, it["y"] + oy, ang)
            zc = LAYER / 2
            ax2.add_collection(LineCollection(np.c_[lines[:, 0], lines[:, 1] - zc, lines[:, 2], lines[:, 3] - zc].reshape(-1, 2, 2),
                                              colors=COL[k], linewidths=1.6))
            ax2.scatter(pts[:, 0], pts[:, 1] - zc, s=2.2, c=COL[k], marker="s", linewidths=0)
        if it["key"] in h2d.LID_KEYS:
            ax2.axhline(5.6, color="#b00000", lw=0.8, ls="--")
            ax2.text(0.99, 5.8, "pause: magnets in", transform=ax2.get_yaxis_transform(), ha="right", fontsize=7, color="#b00000")
        span = 0.5 * float(np.hypot(*it["mesh"].extents[:2])) if ang not in (0, 90) else \
            0.5 * float(it["mesh"].extents[0] if ang == 0 else it["mesh"].extents[1])
        ax2.set_xlim(-span - 1, span + 1)
        ax2.set_ylim(-0.6, it["mesh"].extents[2] + 1)
        ax2.set_aspect("equal")
        ax2.tick_params(labelsize=6.5)
        ax2.set_title(f"{PARTS[it['key']][0]} {PARTS[it['key']][1].split(',')[0].split(' (')[0]}: section showing {what}",
                      fontsize=8.5, loc="left")
    fig.suptitle("The sliced reprint plate: 0.2 mm nozzle (left), 0.10 mm layers, Bambu PETG Basic, tree supports in "
                 "orange. Sections in print orientation, z up, mm", fontsize=12, x=0.01, ha="left", y=0.995)
    fig.savefig(path, dpi=100, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bambu", type=Path, help="unpacked Bambu Studio AppImage (squashfs-root)")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    items = h2d.placed()
    h2d.ITEMS_PLACED = items
    res = h2d.check(items)
    res["key_pockets_on_plate"] = len(h2d.key_pockets_on_plate(items))
    work = Path(tempfile.mkdtemp(prefix="h2dreprint-"))
    gcode = None
    if args.bambu:
        res["slice"], gcode = bambu_plate(items, res, args.bambu, work)
        assert res["slice"]["pause_count"] == len(h2d.PAUSES)
        assert [p["before_layer_z"] for p in res["slice"]["pauses"]] == [p["pause_before_layer_z"] for p in res["pauses"]]
    s = res.get("slice")
    print(f"{len(items)} pieces, min gap {res['min_gap_mm']} mm, extent {res['layout_extent_mm']}"
          + (f", {s['time_h']} h, {s['filament_g']} g, pauses {s['pauses']}" if s else ""))
    draw_layout(items, res, OUT / "plate.png")
    if gcode:
        draw_sliced(gcode, items, res, OUT / "sliced.png")
    summary = {
        "made_by": "make_h2d_reprint.py",
        "request": "https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7394126961",
        "printer": h2d.MACHINE, "process": h2d.PROCESS, "filament": h2d.FILAMENT, "support_settings": SUPPORT,
        "plate_name": h2d.PLATE_NAME, "pieces": len(items),
        **{k: v for k, v in res.items() if k != "pockets"},
        "parts": h2d.part_rows(items),
        "placements": [{"name": it["name"], "centre_xy": [it["x"], it["y"]], "rot_z": it["rot"],
                        "footprint_mm": it["footprint_mm"], "height_mm": it["height_mm"]} for it in items],
    }
    (OUT / "plate.json").write_text(json.dumps(summary, indent=1) + "\n")
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
