"""Read the positions the wiring tables need out of the FT-1 model (issue 488), so make_wiring.py can run without
CadQuery.

    python wiring/positions.py            # builds FT-1 (about 2.5 min) and writes wiring/out/positions.json

What it saves, all in mm:
- every part's bounding box in world coordinates (x along the bench, y back, z up; the bench top at z -272.6);
- the cabinet's back panel (its corner and size in the cabinet frame, cab(u, v, w) -> world (437 + w, -180 + u,
  140 + v)), the DIN rails' screw slots, the wiring ducts and the HRP-600's side holes, for the hole table;
- the eleven drawn glands' outer ends (world), where the field cables enter;
- the drawn cables' routed lengths (ft_electrical.cable_table), so the new cables use the same rule.
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parent / "cad"
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE.parents[1] / "cad"))


def main(state="FT-1"):
    t0 = time.time()
    import ft_model as M                                    # noqa: PLC0415
    import ft_electrical as E                               # noqa: PLC0415
    from vendor.electronics import catalog as CAT           # noqa: PLC0415
    from vendor.electronics import din as DIN               # noqa: PLC0415
    from vendor.electronics import enclosures as ENC        # noqa: PLC0415
    parts = M.build(state)
    boxes = []
    for p in parts:
        try:
            b = p.shape.BoundingBox()
        except Exception:                                   # noqa: BLE001  (an empty compound)
            continue
        boxes.append(dict(name=p.name, pid=p.pid, bb=[round(v, 2) for v in (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax,
                                                                             b.zmax)]))
    cabi = ENC.wall_cabinet(door_open_deg=0.0, glands=[(f, uw, th) for f, uw, th in E.GLANDS.values()])
    px0, py0, pw, ph = cabi.meta["panel"]
    rails = dict(A=466.0, B=305.0, C=158.0, D=72.0)        # ft_electrical.cabinet()
    rail_x = dict(A=(px0 + 6.0, px0 + pw - 46.0), B=(px0 + 6.0, px0 + pw - 46.0), C=(px0 + 6.0, px0 + pw - 46.0),
                  D=(px0 + 282.0, px0 + pw - 38.0))
    every = dict(A=100.0, B=100.0, C=50.0, D=100.0)
    screws = {}
    for r, v in rails.items():
        x0, x1 = rail_x[r]
        rl = DIN.din_rail(x1 - x0, h=15.0, t=1.5) if r == "A" else DIN.din_rail(x1 - x0)
        n = int(round(every[r] / 25.0))
        screws[r] = dict(v=v, u0=x0, u1=x1, u=[round(x0 + s, 2) for s in rl.meta["slots"][::n]])
    sp = CAT.SPEC["hrp600"]
    hrp = dict(u0=px0 + 41.2, v0=py0 + 6.0, L=sp["L"], W=sp["W"], H=sp["H"], holes_side=sp["holes_side"])
    ducts = dict(top=dict(u0=px0 + 32.0, u1=px0 + pw - 40.0, v=py0 + ph - 20.0),
                 ab=dict(u0=px0, u1=px0 + pw - 40.0, v=385.0), bc=dict(u0=px0, u1=px0 + pw - 40.0, v=226.0),
                 vertical=dict(u=px0 + pw - 20.0, v0=py0 + 32.0, v1=py0 + ph - 32.0))
    glands = {}
    for name, (face, (u, w), th) in E.GLANDS.items():
        glands[name] = dict(face=face, u=u, w=w, thread=th, world=[round(c, 2) for c in E.cab(u, 0.0, w)])
    cables = [dict(r, name=r["name"]) for r in E.cable_table(state)] if state in E.LAST else []
    data = dict(state=state, cab=dict(X=E.CAB_X, Y0=E.CAB_Y0, Z=E.CAB_Z, panel=[px0, py0, pw, ph],
                                     panel_top=cabi.meta["panel_top"], door_z=cabi.meta["door_z"]),
                rails=screws, ducts=ducts, hrp600=hrp, glands=glands, cables=cables, parts=boxes,
                P={k: v for k, v in M.P.items() if isinstance(v, (int, float))})
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "positions.json").write_text(json.dumps(data, indent=1, default=str))
    print(f"{len(boxes)} parts, {len(glands)} glands, {len(cables)} cables, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(*sys.argv[1:])
