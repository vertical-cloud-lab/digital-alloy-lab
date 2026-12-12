"""CH-16's portal plates as flat-pattern DXFs (for an instant quote) and a STEP of the portal in FT-1's frame.

The plates are frame_fea.py's FT1_PORTAL and FT1_FRONT_OPENING, the geometry the FEA and fit_checks.py used:
1/2 in. (12.7 mm) 6061-T6, laser- or waterjet-cut. Each DXF is one plate's outline with its large cut-outs (the lens
bore, the mirror-block notch, the feedthrough openings, the front frame's opening). The screw holes for the edge and
foot angles are not drawn: add them once the angles are chosen (16 edge angles and 12 foot angles of 2 x 2 x 1/4 in.
aluminum, M6-M8; about 4 holes an angle), or drill them at BYU. The head plate's tapped holes for the scan head's
flange come from FT-1's head mount (MK-09) and are not drawn either.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/cad/portal_plates.py   -> cad/out/portal_*.dxf, cad/out/portal_ft1.step
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sim"))
import cadquery as cq  # noqa: E402
import frame_fea as F  # noqa: E402

OUT = HERE / "out"
T = 12.7
AXIS_Y = -30.0          # FT-1's lens axis: FT-1 y = this script's y + AXIS_Y (fit_checks.py)
HEAD_BOTTOM = 346.7     # the scan head's bottom face in FT-1's model (fit_checks.py)


def plates():
    """The five plates in FT-1's frame, as fit_checks.portal_parts() draws them."""
    g = F.FT1_PORTAL
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - T

    def box(x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))

    P = {}
    for sx, name in ((-1, "side_wall_left"), (1, "side_wall_right")):
        x0 = xw if sx > 0 else -xn - T
        P[name] = box(x0, x0 + T, yf, yb, zb, zt0).cut(box(x0 - 1, x0 + T + 1, -100.0 + AXIS_Y, 100.0 + AXIS_Y, -40.0, 180.0))
    P["back_wall"] = box(-xn, xw, yb - T, yb, zb, zt0)
    o = F.FT1_FRONT_OPENING
    P["front_frame"] = box(-xn, xw, yf, yf + T, zb, zt0).cut(box(o[0], o[1], yf - 1, yf + T + 1, o[2], o[3]))
    n = g["notch"]
    P["head_plate"] = (box(-xn - T, xw + T, yf, yb, zt0, HEAD_BOTTOM)
                       .cut(cq.Solid.makeCylinder(62.5, T + 2, cq.Vector(0, AXIS_Y, zt0 - 1)))
                       .cut(box(n[0], n[1], n[2] + AXIS_Y, n[3] + AXIS_Y, zt0 - 1, HEAD_BOTTOM + 1)))
    return P


def flat(name, s):
    """The plate laid flat: its thin direction to z, its largest face at z = 0, then that face as a 2D section."""
    bb = s.BoundingBox()
    dims = {"x": bb.xlen, "y": bb.ylen, "z": bb.zlen}
    thin = min(dims, key=dims.get)
    if thin == "x":
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    elif thin == "y":
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)
    bb = s.BoundingBox()
    s = s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))
    return s


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    P = plates()
    summary = {}
    asm = cq.Assembly(name="portal_ft1")
    for name, s in P.items():
        asm.add(s, name=name, color=cq.Color(0.75, 0.75, 0.8))
        f = flat(name, s)
        bb = f.BoundingBox()
        wp = cq.Workplane("XY").add(f).section(T / 2)
        cq.exporters.export(wp, str(OUT / f"portal_{name}.dxf"))
        summary[name] = dict(size_mm=[round(bb.xlen, 1), round(bb.ylen, 1)], thickness_mm=T,
                             mass_kg=round(s.Volume() * 2.70e-6, 2), material="6061-T6, 1/2 in.", dxf=f"portal_{name}.dxf")
        print(name, summary[name])
    asm.save(str(OUT / "portal_ft1.step"))
    total = round(sum(v["mass_kg"] for v in summary.values()), 1)
    (OUT / "portal_plates.json").write_text(json.dumps(dict(plates=summary, total_mass_kg=total,
                                                            frame="FT-1 (ft_model): lens axis at (0, -30), bench top at z -272.6",
                                                            source="frame_fea.py FT1_PORTAL and FT1_FRONT_OPENING"), indent=1))
    print("total", total, "kg")


if __name__ == "__main__":
    main()
