#!/usr/bin/env python3
"""The refined rePowder model, read from byu-vcl's export at one pinned commit.

byu-vcl's `vertical-lab/repowder/export/` is the one refined model of the atomizer: `repowder_machine.step` (one
named solid per part) and `repowder_dims.json` (every dimension marked measured, video, vendor or assumed, every
part's color and status, and the joints). See its README:
https://github.com/vertical-cloud-lab/byu-vcl/blob/e80a925/vertical-lab/repowder/export/README.md

`BYU_VCL_COMMIT` below is the only place the version is set. To move to a newer model, change that line and rerun
units.py and render.py. The files are fetched into `.cache/repowder/<commit>/` (git ignores it) on first use.

Frames: the export is in Mark A's frame (the floor under the cone's axis). The camera units, the Onshape design and
the scripts here use the model's own frame (the floor under the furnace axis, same axes: x to the operator's right,
y back into the machine, z up), so every part is moved by the export's own `model_from_mark_a` (x + 288 today).

What the scripts need from the machine is read off the solids themselves, not copied as numbers, so a newer export
moves the units with it:
- the view port's axis: the axis of its glass (`viewport_glass`), and where that axis meets the chamber's front;
- the door's sight glass: the axis of `door_glass`, and the face of the door's raised panel the ring stands on;
- the lid window: the center and normal of `hood_window`;
- the plate: the center of `plate`.

    python refined.py      # fetches the files, prints the parts, the windows and the joints
"""
from __future__ import annotations

import json
import math
import pickle
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

BYU_VCL_COMMIT = "e80a9256e319b5fd753796754903086a032157b9"     # byu-vcl, 2026-12-31: the refined model (PR 318)

HERE = Path(__file__).resolve().parent
BASE = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{BYU_VCL_COMMIT}/vertical-lab/repowder/export/"
CACHE = HERE / ".cache" / "repowder" / BYU_VCL_COMMIT
SOURCE = f"byu-vcl vertical-lab/repowder/export/ at {BYU_VCL_COMMIT[:7]}"

# parts that ride on the door when it swings: the joint's own parts, plus the ultrasonic stack, which goes through the
# door in a housing on it (the export's joint lists only the door, its glass and its KF clamp)
STACK = ("connector", "sonotrode", "booster", "transducer", "stack_cover", "plate", "upper_sonotrode")


def fetch(name: str) -> Path:
    """A file of the export, downloaded once into the cache."""
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(BASE + name, timeout=120) as r:
            data = r.read()
        tmp = path.with_suffix(path.suffix + ".part")
        tmp.write_bytes(data)
        tmp.rename(path)
    return path


DIMS = json.loads(fetch("repowder_dims.json").read_text())
MODEL_FROM_MARK_A = np.array(DIMS["frames"]["model_from_mark_a"], float)


def dim(key: str):
    v = DIMS["dims"][key]["value"]
    return tuple(float(x) for x in v) if isinstance(v, list) else float(v)


def to_model(p) -> np.ndarray:
    """A point in Mark A's frame -> the model frame."""
    return (MODEL_FROM_MARK_A @ np.append(np.asarray(p, float), 1.0))[:3]


CH_FRONT_Y = dim("chamber.front_y")          # -120, measured (Dec 29)
CH_LEFT_X = to_model([dim("chamber.left_x"), 0, 0])[0]          # -115, videos
CH_TOP = dim("chamber.top_z")                # 1130, videos
CABINET_FRONT_Y = dim("cabinet.front_y")     # 148, measured
CABINET_TOP = dim("cabinet.top_z")           # 1600, the vendor's envelope
CABINET_LEFT_X = to_model([dim("cabinet.x")[0], 0, 0])[0]       # -115, videos
WALKWAY_Y = dim("room.walkway_y")            # -400: nothing fixed further forward than this (Audrey, Dec 29)
DOOR_SWING_R = dim("door.swing_r")           # 300: Audrey's reading of the door's swing radius
# Audrey (Dec 30): stay out of everything right of the couplings, from the coupling's closest edge (65.97 mm right of
# the cone's axis) down to the floor; its top is taken here as the couplings' stub (320 up), generously
COUPLING_ZONE_X = to_model([dim("couplings.edge_r"), 0, 0])[0]
COUPLING_ZONE_TOP = dim("couplings.stub_z")


def joint(name: str) -> dict:
    """A joint of the export in the model frame: kind, parts, point, axis, deg (or vec for a slide)."""
    j = dict(DIMS["joints"][name])
    if "point" in j:
        j["point"] = to_model(j["point"])
    return j


def rotation(point, axis, deg) -> np.ndarray:
    """4 x 4: a turn of `deg` about the line through `point` along `axis` (right-handed)."""
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    r = np.eye(3) + math.sin(t) * k + (1 - math.cos(t)) * k @ k
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = np.asarray(point, float) - r @ np.asarray(point, float)
    return m


def joint_matrix(name: str, deg: float, point=None) -> np.ndarray:
    """The joint turned `deg` from shut (the export's 'deg' is how far it opens), about its own axis, or about a
    line parallel to it through `point`."""
    j = joint(name)
    return rotation(j["point"] if point is None else point, j["axis"], deg)


@dataclass
class Part:
    name: str
    shape: object             # cq.Shape, in the model frame
    color: tuple
    opacity: float
    group: str                # the joint that moves it ("door", "lid", "clamp0", ...), or "static"
    status: str               # measured, partly, video, assumed (the export's)


def _group_of(name: str) -> str:
    for jn, j in DIMS["joints"].items():
        if name in j.get("parts", ()):
            return jn
    return "door" if name in STACK else "static"


_PARTS: list[Part] | None = None


def parts() -> list[Part]:
    """Every solid of repowder_machine.step, in the model frame, with the export's colors and statuses."""
    global _PARTS
    if _PARTS is None:
        import cadquery as cq
        from OCP.gp import gp_Trsf
        from check import read_named_solids
        t = gp_Trsf()
        t.SetValues(*[float(MODEL_FROM_MARK_A[i, j]) for i in range(3) for j in range(4)])
        loc = cq.Location(t)
        out = []
        for name, shape in read_named_solids(fetch("repowder_machine.step")):
            base = name.split(" [")[0]
            info = DIMS["parts"].get(base, {})
            out.append(Part(name, shape.moved(loc), tuple(info.get("color", (0.78, 0.79, 0.81))),
                            float(info.get("opacity", 1.0)), _group_of(base), info.get("status", "?")))
        _PARTS = out
    return _PARTS


def part(name: str):
    hits = [p.shape for p in parts() if p.name.split(" [")[0] == name]
    if not hits:
        raise KeyError(name)
    if len(hits) == 1:
        return hits[0]
    import cadquery as cq
    return cq.Compound.makeCompound(hits)


def meshes(tol: float = 0.4) -> dict:
    """name -> (pyvista mesh, color, opacity, group), cached per commit."""
    path = CACHE / f"meshes_{tol}.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    from units import tess
    out = {p.name: (tess(p.shape, tol), p.color, p.opacity, p.group) for p in parts()}
    path.write_bytes(pickle.dumps(out))
    return out


# ------------------------------------------------------------------------------------------------ windows
def _props(shape):
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, g)
    c = g.CentreOfMass()
    m = g.MatrixOfInertia()
    inertia = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    return np.array([c.X(), c.Y(), c.Z()]), inertia


def disc_axis(shape, outward) -> tuple[np.ndarray, np.ndarray]:
    """(center, unit axis) of a thin disc or slab: the axis of its largest moment of inertia, turned to `outward`."""
    c, inertia = _props(shape)
    w, v = np.linalg.eigh(inertia)
    n = v[:, int(np.argmax(w))]
    return c, n if n @ np.asarray(outward, float) > 0 else -n


def _windows() -> dict:
    vc, vn = disc_axis(part("viewport_glass"), (0, -1, 0))
    face = vc + vn * (CH_FRONT_Y - vc[1]) / vn[1]            # the port's axis where it meets the chamber's front
    sc, sn = disc_axis(part("door_glass"), (-1, 0, 0))
    door = part("door")
    base = sc
    for k in range(400):                                     # in along the axis to the raised panel's face
        q = sc - sn * (0.25 * k)
        if door.isInside(tuple(float(x) for x in q), 0.01):
            base = q
            break
    lc, ln = disc_axis(part("hood_window"), (0, -1, 0.5))
    pc, _ = _props(part("plate"))
    return {"viewport_glass": vc, "viewport_n": vn, "viewport_face": face, "sight_glass": sc, "sight_n": sn,
            "sight_base": base, "lid_window": lc, "lid_window_n": ln, "plate": pc}


_WIN: dict | None = None


def windows() -> dict:
    global _WIN
    if _WIN is None:
        path = CACHE / "windows.json"
        if path.exists():
            _WIN = {k: np.array(v) for k, v in json.loads(path.read_text()).items()}
        else:
            _WIN = _windows()
            path.write_text(json.dumps({k: np.round(v, 4).tolist() for k, v in _WIN.items()}, indent=1))
    return _WIN


def live_model():
    """byu-vcl's `vertical-lab/repowder/model.py` itself, at the same pinned commit, imported as `model`: for what the
    export can't give, such as the stack's other set-ups (VIZ3D_STACK=training, oct6) that aim_views.py compares.
    Its README: "To use the live model rather than an export ... import model"."""
    import importlib
    import sys
    live = CACHE / "live"
    live.mkdir(parents=True, exist_ok=True)
    for name in ("model.py", "dims.json"):
        path = live / name
        if not path.exists():
            with urllib.request.urlopen(BASE.replace("/export/", "/") + name, timeout=120) as r:
                path.write_bytes(r.read())
    if str(live) not in sys.path:
        sys.path.insert(0, str(live))
    return importlib.import_module("model")


def main() -> None:
    ps = parts()
    print(SOURCE, f"{len(ps)} solids")
    for k, v in windows().items():
        print(f"  {k:16s}", np.round(v, 2).tolist())
    for jn in DIMS["joints"]:
        j = joint(jn)
        print(f"  joint {jn:13s}", {k: (np.round(v, 1).tolist() if isinstance(v, np.ndarray) else v)
                                    for k, v in j.items() if k != "parts"})


if __name__ == "__main__":
    main()
