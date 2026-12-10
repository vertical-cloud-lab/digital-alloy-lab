"""Check lo_parts' beam dump against the maker's CAD, and re-derive what was read from it (#348).

EKSMA's 990-0820 is Standa's 10BDWC01-2 (FIDELITY.md says why), and Standa publishes its STEP. The file is not
committed: this script fetches Standa's zip (fetch_sources.py, key standa_10bdwc_step), checks the zip's and the STEP's
sha256, imports the solid, moves it into eksma_990_0820()'s frame (back face on z = 0, aperture up, the second barb on
+x), and then

  1. measures it: overall size and volume, the cavity's cones, the back face's screw counterbores and M6 hole, and the
     barb fittings and their ports (the CAD draws a tapped hole at its thread's minor diameter, Inventor's convention,
     so the ports' Ø6.647 is M8 x 1.25: 8 - 1.0825 x 1.25);
  2. compares it with eksma_990_0820(elbows=False) (body and the straight fittings): the volume each has that the other
     hasn't, and their overlap.

    /tmp/venv/bin/python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_vendor_cad.py [--dir /tmp/lo-sources]

Writes out/vendor_cad.json and out/vendor_cad.md. The STEP is only read by OpenCASCADE's STEP reader (untrusted data,
never executed).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import pathlib
import sys
import zipfile

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane
from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt, gp_Trsf

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fetch_sources as FS  # noqa: E402
import lo_parts as LO  # noqa: E402

OUT = HERE / "out"
KEY = "standa_10bdwc_step"
STEP_NAME = "10BDWC01-2-beam-dump-water-cooled-STANDA.STEP"
STEP_SHA = "e58541f79158c51d2fcd482c7fc101d0f8567f9eb4180862f56fab338c1272ca"
M8_MINOR = {"M8 x 1.25": 8 - 1.082532 * 1.25, "M8 x 1": 8 - 1.082532 * 1.0, "M6 x 1": 6 - 1.082532,
            "M10 x 1": 10 - 1.082532, "G1/8 (BSPP)": 8.566, "1/8-27 NPT (at the gauge plane)": 8.76}


def fetch_step(d: pathlib.Path) -> pathlib.Path:
    name, url, sha, _ = FS.SOURCES[KEY]
    z = d / name
    if not z.exists() or FS.sha256(z) != sha:
        FS.fetch(url, z)
    got = FS.sha256(z)
    if got != sha:
        raise SystemExit(f"{name}: sha256 {got} != {sha} (re-read the file before trusting lo_parts' dump)")
    out = d / "standa"
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(z) as zf:
        if STEP_NAME not in zf.namelist():
            raise SystemExit(f"{name}: no {STEP_NAME} in it ({zf.namelist()})")
        (out / STEP_NAME).write_bytes(zf.read(STEP_NAME))
    step = out / STEP_NAME
    if hashlib.sha256(step.read_bytes()).hexdigest() != STEP_SHA:
        raise SystemExit(f"{STEP_NAME}: sha256 changed")
    return step


def surfaces(shape):
    res = []
    for f in shape.Faces():
        a = BRepAdaptor_Surface(f.wrapped)
        t = a.GetType()
        bb = f.BoundingBox()
        e = dict(area=f.Area(), bb=(bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        if t == GeomAbs_Cylinder:
            c = a.Cylinder()
            ax = c.Axis()
            e.update(kind="cyl", d=2 * c.Radius(), p=(ax.Location().X(), ax.Location().Y(), ax.Location().Z()),
                     dir=(ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()))
        elif t == GeomAbs_Cone:
            c = a.Cone()
            e.update(kind="cone", semi_deg=math.degrees(abs(c.SemiAngle())))
        elif t == GeomAbs_Plane:
            n = a.Plane().Axis().Direction()
            e.update(kind="plane", n=(n.X(), n.Y(), n.Z()))
        else:
            e.update(kind=str(t).split(".")[-1])
        res.append(e)
    return res


def to_local(shape):
    """Find the body's axis (its Ø80 face), the back face (the largest plane square to the axis, on the barbs' side)
    and the second barb (the Ø7 face off the axis); return the shape in eksma_990_0820()'s frame."""
    S = surfaces(shape)
    body = max((e for e in S if e["kind"] == "cyl"), key=lambda e: e["d"])
    ax = gp_Dir(*body["dir"])
    if abs(abs(ax.X()) - 1) > 1e-6:
        raise SystemExit(f"the body's axis is {body['dir']}, not along x as in the file read on 2026-12-10: re-read it")
    bbx = shape.BoundingBox()
    ridges = [e for e in S if e["kind"] == "cyl" and abs(e["d"] - 7.0) < 0.05]
    # the barbs stick out past the back face: the axis end nearer the ridges is the back
    ridge_x = sum(r["bb"][0] + r["bb"][1] for r in ridges) / (2 * len(ridges))
    back_sign = 1.0 if abs(ridge_x - bbx.xmax) < abs(ridge_x - bbx.xmin) else -1.0
    backs = [e for e in S if e["kind"] == "plane" and abs(abs(e["n"][0]) - 1) < 1e-6]
    back = max(backs, key=lambda e: e["area"])
    xb = back["bb"][0]
    ya, za = body["p"][1], body["p"][2]
    off = max(ridges, key=lambda e: math.hypot(e["p"][1] - ya, e["p"][2] - za))
    ox, oy = off["p"][1] - ya, off["p"][2] - za
    n = math.hypot(ox, oy)
    sys_ = gp_Ax3(gp_Pnt(xb, ya, za), gp_Dir(-back_sign, 0, 0), gp_Dir(0, ox / n, oy / n))
    t = gp_Trsf()
    t.SetTransformation(sys_)
    loc = cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, t, True).Shape())
    return loc, dict(axis_dir=[round(v, 4) for v in (ax.X(), ax.Y(), ax.Z())], back_x=round(xb, 3),
                     axis_yz=[round(ya, 3), round(za, 3)], second_barb_off=round(n, 3))


def measure(loc):
    S = surfaces(loc)
    bb = loc.BoundingBox()
    r1 = lambda v: round(v, 3) + 0.0  # noqa: E731
    on = lambda e, x, y: math.hypot(e["p"][0] - x, e["p"][1] - y) < 0.05 and abs(abs(e["dir"][2]) - 1) < 1e-6  # noqa: E731
    fits = {}
    for bx in LO.EKS["barb"]:
        cy = sorted({(r1(e["d"]), r1(e["bb"][4]), r1(e["bb"][5])) for e in S if e["kind"] == "cyl" and on(e, bx, 0.0)
                     and e["d"] < 12.5 and e["bb"][4] < 9.0})
        flats = sorted({r1(abs(e["bb"][0] - bx)) for e in S if e["kind"] == "plane" and abs(abs(e["n"][0]) - 1) < 1e-6
                        and abs(e["bb"][0] - e["bb"][1]) < 1e-6 and abs(e["bb"][0] - bx) < 6.5 and e["bb"][4] < -1})
        fits[f"x {bx:g}"] = dict(cylinders_d_zmin_zmax=cy, flats_from_axis=flats)
    ports = sorted({r1(c[0]) for f in fits.values() for c in f["cylinders_d_zmin_zmax"] if 6.4 < c[0] < 6.9})
    screws = sorted({(r1(e["d"]), r1(math.hypot(e["p"][0], e["p"][1])), round(math.degrees(math.atan2(e["p"][1], e["p"][0])) % 360, 1),
                      r1(e["bb"][4]), r1(e["bb"][5]))
                     for e in S if e["kind"] == "cyl" and abs(abs(e["dir"][2]) - 1) < 1e-6 and 24 < math.hypot(e["p"][0], e["p"][1]) < 26
                     and abs(e["p"][1]) > 1})
    m6 = sorted({(r1(e["d"]), r1(e["p"][0]), r1(e["p"][1]), r1(e["bb"][4]), r1(e["bb"][5])) for e in S
                 if e["kind"] == "cyl" and abs(e["d"] - 4.917) < 0.01})
    cones = sorted({(round(e["semi_deg"], 2), r1(e["bb"][4]), r1(e["bb"][5]), r1(max(e["bb"][1], -e["bb"][0])))
                    for e in S if e["kind"] == "cone" and e["bb"][5] - e["bb"][4] > 50})
    near = {k: abs(v - ports[0]) for k, v in M8_MINOR.items()} if ports else {}
    return dict(size=[r1(bb.xlen), r1(bb.ylen), r1(bb.zlen)], bbox=[r1(v) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                volume_cm3=round(loc.Volume() / 1000, 2), faces=len(S), fittings=fits, port_d=ports,
                port_thread=min(near, key=near.get) if near else None,
                minor_diameters={k: round(v, 3) for k, v in M8_MINOR.items()},
                screw_counterbores=[s for s in screws if s[0] > 5.9], m6=m6, cavity_cones=cones)


def compare(loc):
    d = LO.eksma_990_0820(elbows=False)
    ours = LO._fuse([d["body"]] + list(d["barbs"].Solids()))
    vo, vv = ours.Volume(), loc.Volume()
    cut_v, cut_o = loc.cut(ours), ours.cut(loc)
    only_v, only_o = cut_v.Volume(), cut_o.Volume()
    inter = loc.intersect(ours).Volume()

    def pieces(sh, n=10):
        out = []
        for s in sorted(sh.Solids(), key=lambda s: -s.Volume())[:n]:
            b = s.BoundingBox()
            out.append(dict(mm3=round(s.Volume(), 1), x=[round(b.xmin, 1), round(b.xmax, 1)], y=[round(b.ymin, 1), round(b.ymax, 1)],
                            z=[round(b.zmin, 2), round(b.zmax, 2)]))
        return out

    return dict(ours_cm3=round(vo / 1000, 2), maker_cm3=round(vv / 1000, 2), maker_not_ours_cm3=round(only_v / 1000, 3),
                ours_not_maker_cm3=round(only_o / 1000, 3), overlap_cm3=round(inter / 1000, 2),
                iou=round(inter / (vo + vv - inter), 4),
                maker_not_ours=pieces(cut_v), ours_not_maker=pieces(cut_o))


def write(res):
    OUT.mkdir(exist_ok=True)
    (OUT / "vendor_cad.json").write_text(json.dumps(res, indent=1))
    m, c = res["measured"], res["compare"]
    L = ["# The beam dump against the maker's CAD (`lo_vendor_cad.py`, #348)", "",
         "Standa's STEP of the 10BDWC01-2 (EKSMA's 990-0820), fetched by `fetch_sources.py` (`%s`), sha256 checked, moved "
         "into `lo_parts.eksma_990_0820()`'s frame (back face on z = 0, aperture up, the second barb on +x). Not committed." % KEY, "",
         "| | maker's CAD | `eksma_990_0820(elbows=False)` |", "|---|---:|---:|",
         "| volume, cm³ | %.2f | %.2f |" % (c["maker_cm3"], c["ours_cm3"]),
         "| in one and not the other, cm³ | %.3f | %.3f |" % (c["maker_not_ours_cm3"], c["ours_not_maker_cm3"]),
         "| overlap, cm³ (IoU) | %.2f (%.4f) | |" % (c["overlap_cm3"], c["iou"]), "",
         ("Ours holds all of the maker's solid and leaves out only what is inside it: " if c["maker_not_ours_cm3"] < 0.01
          else "Ours leaves out what is inside the maker's: ") +
         "the water passages (a Ø23 chamber on the axis 10-13 above the back "
         "face, a Ø74 gap at 7-9, the ports' bores past the fittings), the room round the six screws' heads and shanks, "
         "and the drill points. The largest pieces of each difference (mm³; bounding box, mm):", "",
         "| in | mm³ | x | y | z |", "|---|---:|---|---|---|"]
    L += ["| maker's, not ours | %.1f | %s | %s | %s |" % (q["mm3"], q["x"], q["y"], q["z"]) for q in c["maker_not_ours"]]
    L += ["| ours, not maker's | %.1f | %s | %s | %s |" % (q["mm3"], q["x"], q["y"], q["z"]) for q in c["ours_not_maker"]]
    L += ["",
         "Measured on the maker's CAD:", "",
         "- size %s mm (bbox %s), %.2f cm³, %d faces;" % (m["size"], m["bbox"], m["volume_cm3"], m["faces"]),
         "- the ports: drawn Ø%s, the minor diameter of **%s** (Inventor draws a tapped hole at its minor diameter): %s;"
         % ("/".join("%g" % v for v in m["port_d"]), m["port_thread"],
            ", ".join("%s %.3f" % kv for kv in m["minor_diameters"].items())),
         "- the fittings (d, z from, z to; flats' distance from the axis): %s;" % json.dumps(m["fittings"]),
         "- the screw counterbores (d, radius, angle from the barbs' line, z from, z to): %s;" % m["screw_counterbores"],
         "- the M6 (d, x, y, z from, z to): %s;" % m["m6"],
         "- the cavity's cones (semi-angle, z from, z to, largest radius): %s." % m["cavity_cones"], ""]
    (OUT / "vendor_cad.md").write_text("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/tmp/lo-sources")
    a = ap.parse_args()
    d = pathlib.Path(a.dir)
    d.mkdir(parents=True, exist_ok=True)
    step = fetch_step(d)
    shape = cq.importers.importStep(str(step)).val()
    loc, frame = to_local(shape)
    res = dict(source=dict(key=KEY, zip_sha256=FS.SOURCES[KEY][2], step=STEP_NAME, step_sha256=STEP_SHA, frame=frame),
               measured=measure(loc), compare=compare(loc))
    print(json.dumps(res["compare"]), flush=True)
    print(res["measured"]["port_d"], res["measured"]["port_thread"], flush=True)
    write(res)


if __name__ == "__main__":
    main()
