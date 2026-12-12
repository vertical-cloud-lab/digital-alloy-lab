"""The scan head's flange for CH-16 and CH-18 as flat DXFs (for an instant quote) and a STEP in FT-1's frame.

The hurrySCAN mounts by its entrance face (SCANLAB's drawing: M6 screws and 6 h6 pins), so on the portal it hangs from
a flange standing on the head plate, as FT-1's MK-09a hangs it from the gantry. This is frame_fea.py's MK09W2R, the
flange of the `_mk09w2r` runs and of fit_checks.py's `flange` check, at the head's real entrance face:

- the flange: 12.7 mm (1/2 in.) 6061-T6, 278 x 120 mm, with FT-1's opening for the input turret through its bottom
  edge (52 wide, 56 up) and a window for the head's DB-25 and DB-9 plugs and their cables through its top edge;
- four outer gussets, right triangles 120 mm deep along the head plate and 100 mm up the flange's outer face, at the
  flange's ends and either side of the input stack;
- two inner gussets, 100 x 100 mm, beside the head on its side of the flange.

The gussets are welded to the flange (frame_fea holds the welds stiff), and the head face is skimmed flat after
welding. The model draws the flange 12 mm thick; the DXFs are cut from 1/2 in. plate, as the portal's head plate is.

Not drawn: the M6 and 6 mm pin holes for the head (to SCANLAB's drawing, drilled at BYU, as FT-1's MK-09a holes A),
the holes that fasten the flange and the gussets' feet to the head plate, and the input stack's holes.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/cad/head_flange.py
Writes cad/out/ch16/head_flange*.dxf, head_flange.step and head_flange.json (CH-18 uses the same parts).
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sim"))
sys.path.insert(0, str(HERE))
import cadquery as cq  # noqa: E402
import frame_fea as F  # noqa: E402
from portal_plates import flat  # noqa: E402

OUT = HERE / "out" / "ch16"
AXIS_Y, HEAD_BOTTOM, HEAD_ENTRANCE_X = -30.0, 346.7, -57.15     # ft_model's lens axis, head bottom and entrance face


def parts():
    """The flange and its gussets from frame_fea's MK09W2R geometry, moved into FT-1's frame."""
    g = F.geo_plate_portal(slots=True, brackets=True, front=F.FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3, layout=True,
                           foot_l=80.0, mk09=F.MK09W2R, **F.FT1_PORTAL)
    dv = cq.Vector(HEAD_ENTRANCE_X - g["head_face"]["x"], AXIS_Y, HEAD_BOTTOM - F.Z_HB)
    return [(m["name"], m["bodies"][0][1].translate(dv)) for m in g["G"] if m["name"].startswith("head flange")]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = parts()
    asm = cq.Assembly(name="head_flange")
    kinds = {}
    for name, s in P:
        asm.add(s, name=name.replace(" ", "_").replace("(", "").replace(")", ""), color=cq.Color(0.8, 0.8, 0.85))
        kind = ("head_flange" if "gusset" not in name else "head_gusset_inner" if " in " in name else "head_gusset_outer")
        kinds.setdefault(kind, []).append((name, s))
    info = {}
    for kind, L in kinds.items():
        name, s = L[0]
        f = flat(kind, s)
        bb = f.BoundingBox()
        cq.exporters.export(cq.Workplane("XY").add(f).section(bb.zlen / 2), str(OUT / f"{kind}.dxf"))
        info[kind] = dict(dxf=f"ch16/{kind}.dxf", qty=len(L), size_mm=[round(bb.xlen, 1), round(bb.ylen, 1)],
                          model_thickness_mm=round(bb.zlen, 2), cut_from="1/2 in. (12.7 mm) 6061-T6",
                          mass_kg_each=round(s.Volume() * 2.70e-6 * 12.7 / bb.zlen, 3), parts=[n for n, _ in L])
    asm.save(str(OUT / "head_flange.step"))
    info["note"] = ("frame_fea.MK09W2R in FT-1's frame (the head's entrance face at x -57.15); the gussets are welded to "
                    "the flange, the head face skimmed flat after welding; holes not drawn (see head_flange.py)")
    (OUT / "head_flange.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
