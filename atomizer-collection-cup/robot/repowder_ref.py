"""The atomizer as byu-vcl's refined rePowder model draws it, pinned to one commit.

    python robot/repowder_ref.py            # fetch the export into the cache and print what it holds

The model is byu-vcl's `vertical-lab/repowder/export/` (PR 318), refined on 2026-12-31 with Audrey's Dec 29 readings
and the Dec 4 calipers on the cone. Every dimension in it is marked measured, video, vendor or assumed
(`repowder_dims.json`). Its origin is Mark A, the floor (bare concrete) under the cone's axis: x to the operator's
right, y back into the machine, z up, in mm: the frame of scene3d.py and readings.py.

SHA below is the only place the version is set: to move to a newer export, change that one line. Files are fetched
from raw.githubusercontent.com at that commit (public, immutable) into CACHE the first time they're needed.

Who loads it:
- scene3d.py: the whole machine for the guides, the floor plan and the next-visit sheet (meshes(), dims());
- params_r.py: ROOM and MACHINE, the machine the arm study (fixed_base_r.py, catalog/clamp_ur.py) loads, as boxes
  in the CAD frame (room_cad(), machine_cad());
- refined_compare.py: the table of what changed against this PR's earlier machine.
"""

import functools
import json
import os
import sys
import urllib.request
from pathlib import Path

SHA = "e80a9256e319b5fd753796754903086a032157b9"     # byu-vcl, 2026-12-31 00:52 UTC ("20 mm tape marked open")
REPO = "vertical-cloud-lab/byu-vcl"
BASE = f"https://raw.githubusercontent.com/{REPO}/{SHA}/vertical-lab/repowder/export/"
TREE = f"https://github.com/{REPO}/tree/{SHA[:7]}/vertical-lab/repowder/export"
CACHE = Path(os.environ.get("REPOWDER_CACHE", "/tmp/repowder_cache")) / SHA[:12]
FILES = ("repowder_dims.json", "repowder.glb", "README.md")

# The refined model's parts, by what the guides call them. Parts inside the furnace, the hood, the stack's cover and
# the chamber are left out: in a see-through view they'd only add clutter. The utilities (argon cylinder, vacuum pump,
# heat exchanger, air unit and their lines) are "assumed" in the model, and photo E disagrees on at least one (the gas
# cylinder stands by the right wall), so they're left out too unless asked for (utilities=True).
GROUPS = {
    "chamber": ("chamber", "chamber_slots", "viewport_flange", "viewport_glass", "platform"),
    "furnace": ("furnace_body", "furnace_ext", "connector_plate", "coil_lead0", "coil_lead1"),
    "lid": ("hood", "hood_window", "hood_window_plate", "hood_hot_label", "hood_hinge", "hood_hinge_leaf"),
    "knob": ("hood_knob",),
    "latch": ("latch_foot", "latch_base", "latch_pin", "latch_lever", "latch_loop", "latch_keeper", "latch_bolt",
              "bolt_housing"),
    "door": ("door", "door_glass", "door_hinge", "door_kf_clamp"),
    "door_knobs": ("clamp0", "clamp1", "clamp_body0", "clamp_body1"),      # the door's two swing bolts and star knobs
    "tower": ("stack_cover",),                                               # the ultrasonic stack's housing
    "cable": ("pipe_tower_cable",),
    "cabinet": ("cabinet", "side_door_l", "side_door_r", "cabinet_ports", "control_panel", "panel_lcd", "panel_keys"),
    "switch": ("main_switch", "main_switch_handle"),                        # the red switch on its yellow plate
    "hmi": ("hmi_arm", "hmi", "hmi_screen", "hmi_widgets"),
    "rails": ("base_frame",),
    "feet": ("feet",),
    "chute": ("chute",),                     # the measured cone: split by scene3d into cone, cone_flange, side_port
    "handles": ("cone_latch_l", "cone_latch_l_grip", "cone_latch_r", "cone_latch_r_grip"),
    "couplings": ("cone_couplings",),
    "hoses_refined": ("cone_hoses",),        # replaced in scene3d by this PR's loop (far leg 166-184, Dec 30)
}
UTILITIES = {
    "utilities": ("argon_cylinder", "argon_regulator", "argon_gauges", "vacuum_pump", "pump_sight_glass",
                  "heat_exchanger", "hx_grille", "hx_display", "air_frl"),
    "lines": ("pipe_water_supply", "pipe_water_return", "pipe_argon", "pipe_air", "pipe_vacuum"),
}
INSIDE = ("crucible", "nozzle_holder", "nozzle", "nozzle_white", "graphite_seal", "nut", "bottom_insulation",
          "side_insulation", "top_insulation", "coil", "oring", "sealing_rod", "rod_adapter", "holder_arm",
          "lever_clevis", "lever_pin", "lift_post", "thermocouple", "tc_plug", "slug0", "slug1", "slug2", "slug3",
          "catch_bowl", "plate", "connector", "upper_sonotrode", "sonotrode", "booster", "transducer")


# ------------------------------------------------------------------------------------------------ fetching
def fetch(name):
    """The export's file `name` at SHA, from the cache, fetched once."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / name
    if not f.exists() or f.stat().st_size == 0:
        req = urllib.request.Request(BASE + name, headers={"User-Agent": "dal-atomizer-cup/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        tmp = f.with_suffix(f.suffix + ".part")
        tmp.write_bytes(data)
        tmp.replace(f)
    return f


@functools.lru_cache(maxsize=1)
def dims():
    """repowder_dims.json: dims (value, status, source, open), parts (group, status, color, box), joints, points."""
    return json.loads(fetch("repowder_dims.json").read_text())


def dim(key):
    """A dimension's value, e.g. dim("chamber.front_y") -> -120.0."""
    return dims()["dims"][key]["value"]


def dim_row(key):
    return dims()["dims"][key]


def box(name):
    """A part's box in Mark A's frame: (x0, x1, y0, y1, z0, z1)."""
    return tuple(dims()["parts"][name]["box_mark_a"])


def union_box(names):
    bs = [box(n) for n in names]
    return (min(b[0] for b in bs), max(b[1] for b in bs), min(b[2] for b in bs), max(b[3] for b in bs),
            min(b[4] for b in bs), max(b[5] for b in bs))


def status(name):
    return dims()["parts"][name]["status"]


def point(name):
    return tuple(dims()["named_points_mark_a"][name])


def joint(name):
    return dims()["joints"][name]


# -------------------------------------------------------------------------------------------------- meshes
@functools.lru_cache(maxsize=1)
def _scene():
    import trimesh
    return trimesh.load(str(fetch("repowder.glb")), file_type="glb")


def mesh(name):
    """One part as a pyvista mesh in Mark A's mm (the GLB's geometry without its node transforms, which only turn
    Mark A's mm into glTF's meters with +Y up)."""
    import numpy as np
    import pyvista as pv
    g = _scene().geometry[name]
    faces = np.hstack([np.full((len(g.faces), 1), 3), np.asarray(g.faces, int)]).ravel()
    m = pv.PolyData(np.asarray(g.vertices, float), faces).clean(tolerance=1e-6)
    return m.compute_normals(split_vertices=True, feature_angle=35.0, auto_orient_normals=False)


def color(name):
    return tuple(dims()["parts"][name]["color"])


def meshes(utilities=False):
    """{key: [(part name, pyvista mesh, color, status)]} for GROUPS (and UTILITIES if asked)."""
    groups = dict(GROUPS)
    if utilities:
        groups.update(UTILITIES)
    return {k: [(n, mesh(n), color(n), status(n)) for n in names] for k, names in groups.items()}


# ----------------------------------------------------------------------------- the machine for the arm study
FACE = None


def face():
    """The cone's KF sealing face above the concrete (246, measured)."""
    return dim("cone.kf_face_z")


def to_cad(p):
    """Mark A's frame -> the CAD frame of params.py / params_r.py (z 0 at the KF joint's mid-plane, 2 mm under the
    cone's sealing face)."""
    dz = face() - 2.0
    return (p[0], p[1], p[2] - dz)


def box_cad(b):
    """A Mark A box (x0, x1, y0, y1, z0, z1) as ((x0, y0, z0), (x1, y1, z1)) in the CAD frame."""
    lo, hi = to_cad((b[0], b[2], b[4])), to_cad((b[1], b[3], b[5]))
    return (tuple(round(v, 1) for v in lo), tuple(round(v, 1) for v in hi))


def z_floor_cad():
    """The concrete's height in the CAD frame: -244 (params.Z_FLOOR, -238, is Gage's 240 and the cup's design
    value; the arm study uses this one)."""
    return to_cad((0.0, 0.0, 0.0))[2]


def _center(b):
    return ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2)


def stack_axis():
    """The ultrasonic stack's housing as an axis: (out end, door end, radius), Mark A, from its mesh."""
    import numpy as np
    pts = np.asarray(_scene().geometry["stack_cover"].vertices, float)
    c = pts.mean(axis=0)
    u = np.linalg.svd(pts - c)[2][0]
    if u[0] < 0:
        u = -u                                           # from the outer end toward the door (+x)
    t = (pts - c) @ u
    radial = np.linalg.norm((pts - c) - np.outer(t, u), axis=1)
    return tuple(c + u * t.min()), tuple(c + u * t.max()), float(np.percentile(radial, 98))


def room_cad():
    """params_r.ROOM's keys, from the refined model, in the CAD frame (mm). The shapes are boxes round each group
    (the arm study tests its link capsules against boxes), so they are on the safe side of the parts they stand
    for."""
    import math
    j = dims()["joints"]
    out = {}
    out["chamber"] = box_cad(box("chamber"))
    out["cone_latches"] = [box_cad(union_box(("cone_latch_l", "cone_latch_l_grip"))),
                           box_cad(union_box(("cone_latch_r", "cone_latch_r_grip")))]
    fb = box("furnace_body")
    hb = box("hood")
    out["furnace"] = dict(c=(dim("furnace.axis_x"), 0.0), r=dim("furnace.body_r"),
                          z=(to_cad((0, 0, fb[4]))[2], to_cad((0, 0, fb[5]))[2]), lid_top=to_cad((0, 0, hb[5]))[2])
    lp = j["lid"]["point"]
    out["lid_hinge"] = dict(x=lp[0], z=to_cad(lp)[2], open_deg=j["lid"]["deg"])
    out["lid_knob"] = to_cad(point("lid_knob_ball"))
    lv = box("latch_lever")
    pin = j["latch"]["point"]
    out["latch"] = dict(pivot=to_cad(pin), grip=to_cad(((lv[0] + lv[1]) / 2, (lv[2] + lv[3]) / 2, lv[4] + 15.0)))
    db = box("door")
    dp = j["door"]["point"]
    out["door"] = dict(x=dim("chamber.left_x"), y=(db[2], db[3]), z=(to_cad((0, 0, db[4]))[2], to_cad((0, 0, db[5]))[2]),
                       hinge=(dp[0], dp[1]), open_deg=j["door"]["deg"])
    out["door_knobs"] = [to_cad(_center(union_box((f"clamp{i}",)))) for i in (0, 1)]
    out["stack"] = box_cad(union_box(("stack_cover", "transducer", "booster", "sonotrode")))
    sb = box("hmi_screen")
    hb2 = box("hmi")
    sx = _scene().geometry["hmi_screen"].vertices
    # the screen's turn about z: its long horizontal edge's direction in plan
    import numpy as np
    xy = np.asarray(sx, float)[:, :2]
    i0, i1 = int(np.argmin(xy[:, 0])), int(np.argmax(xy[:, 0]))
    turn = math.degrees(math.atan2(xy[i1, 1] - xy[i0, 1], xy[i1, 0] - xy[i0, 0]))
    w = float(np.hypot(*(xy[i1] - xy[i0])))
    out["hmi"] = dict(c=to_cad(_center(hb2)), w=round(w, 1), h=round(sb[5] - sb[4], 1), turn_deg=round(turn, 1))
    out["cabinet"] = box_cad(box("cabinet"))
    out["heat_exchanger"] = box_cad(union_box(("heat_exchanger", "hx_grille", "hx_display")))
    out["vacuum_pump"] = box_cad(union_box(("vacuum_pump", "pump_sight_glass")))
    out["source"] = f"byu-vcl {SHA[:7]} (repowder_ref.py)"
    return out


def machine_cad():
    """params_r.MACHINE's keys from the refined model, CAD frame (mm)."""
    cb = box("cone_couplings")
    bf = box("base_frame")
    w = dim("rails.w")
    xin = dim("rails.inside_x")
    zf = z_floor_cad()
    return dict(
        couplings=dict(r_in=dim("couplings.edge_r"), x_extent=round(cb[1] - dim("couplings.edge_r"), 1),
                       y_half=round(max(-cb[2], cb[3]), 1), z_top=round(to_cad((0, 0, cb[5]))[2], 1),
                       z_bot=round(to_cad((0, 0, cb[4]))[2], 1)),
        chamber_front_y=dim("chamber.front_y"), chamber_bot_z=round(to_cad((0, 0, dim("chamber.underside_z")))[2], 1),
        cabinet_front_y=dim("cabinet.front_y"), cabinet_bot_z=round(zf + dim("cabinet.underside_z"), 1),
        rails_x=(xin[0] - w / 2, xin[1] + w / 2), rail_w=w,
        rails_z=(round(zf + dim("rails.z")[0], 1), round(zf + dim("rails.z")[1], 1)), rails_y0=bf[2],
        source=f"byu-vcl {SHA[:7]} (repowder_ref.py); rails_x are the rails' centers, 20 mm outside the inside "
               "faces the model takes the 460 and 205 to be (open)",
    )


def main():
    for n in FILES:
        print(fetch(n), fetch(n).stat().st_size)
    d = dims()
    print("built from", d["built_from_commit"], "parts", len(d["parts"]), "dims", len(d["dims"]))
    for k, v in meshes().items():
        print(f"{k:14s}", ", ".join(n for n, *_ in v))
    print(json.dumps(room_cad(), indent=1)[:1500])
    print(machine_cad())


if __name__ == "__main__":
    sys.exit(main())
