"""#413: the Ø40 hopper's outlet shutter (parts.csv M3s), drawn as the backup for a powder lot that runs free through
the re-cut 1.5 mm slit. Not in the first order: the bench calibration (control/ftctl/commission.py dose_calibration)
decides. Fit it if the strokes with no pulse let out more than half a layer's worth. By #413's DEM
(analysis/configurations/powder_slit_dem.py) 316L does: with the vibrator off it pours until its own heap chokes the
slit, and a stroke with no pulse lets out about «NP_LAYERS» layers' worth. The three AlSi10Mg lots run don't. How well
the shutter doses 316L is not simulated: closed, the slit's throat below the gate still empties (~0.27 g of 316L,
~1.8 layers' worth), and closing pushes out some of the powder under the lifted gate (below).

What it is. A spring-closed gate that rests on the slit, inside the V, lifted GATE_LIFT by a 12 V pull solenoid while
the vibrator runs:
- gate (M3s-a): a 0.030 in. 304 strip 44 x 7.2 mm bent along its middle into the V's angle (each wing at 24 deg, as the
  lips' inner faces: fab/parts.py lip_fold()), faced underneath with 1/32 in. silicone sheet. Closed, the pad seats on
  both lips' inner faces beside the slit and closes its whole length;
- lift frame (M3s-b): 1/16 in. 304 spring wire, two legs at y +-20.5 from the gate up to a top bar at z 30.5,
  under the hopper's top edge, hung on the solenoid's plunger at the middle;
- bridge (M3s-c): a 0.030 in. 304 strip across the hopper's top at y 0, its ends bent down over walls A and B as clips
  (no new holes in MK-08a/b), with a tab bent up that carries the solenoid;
- solenoid (M3s-d): Adafruit 412, 12 V ~0.3 A, 5.5 mm throw (adafruit.com, read 2026-12-12), its return spring closing
  the gate; set so the plunger lifts the frame GATE_LIFT (3 mm), where its pull is well above its 0.5 N starting
  force at the full throw;
- wiring: its two leads (26 AWG pair, a 1N4007 across them in heat-shrink) run to the vibration motor's terminals on
  the arm, in parallel with the motor. The VIBRATOR relay (GPIO 24) then opens the gate with the motor, and its NC
  brake contact shorts both, so the gate drops when the pulse ends. No ninth Pi output, no new cable to the box: the
  motor's pair carries both (0.45 + 0.3 A from the DDR-30G-12, 2.5 A).

Why a gate in the V and not a slide under the slit (powder-deposit.md remedy 6's first idea): under the slit there is
1.0 mm between the lips and the powder plane. A slide there would run 0.1-0.5 mm over the powder and, during the
stroke, push the parked dose's heap ahead of the cord, which is not the deposit issue 388's DEM modeled. Inside the V
nothing changes below the lips. The cost: closing (at the brake, still parked), the gate pushes powder through the
slit: at least the slit's own throat (~1.5 mm^2 x 44 mm, ~0.09 g of AlSi10Mg), and up to the ~1 g under the lifted gate
(3 mm x 7.2 mm x 44 mm) if little of it escapes past the wings. It adds to the parked dose, about the same each stroke,
so the bench calibration weighs it with the dose.

The Ø25 bed's outlet inserts (MK-29d) block the ends of the V where the legs run; with them the gate would be 30 mm long
with its legs at +-14. Not drawn: apply() draws the shutter for the Ø40 only (FT-1 with bed 'd40', and FT-1V).

Hopper frame: x across (wall A at -x), y along the slit, z up from the powder plane; placed at (hx, 0, zbed).
"""
from __future__ import annotations

import math
import pathlib

import cadquery as cq

V = cq.Vector

GATE_LIFT = 3.0                 # mm the gate rises while the vibrator runs (the solenoid's working air gap)
LIP_DEG = 24.0                  # the lips' inner faces from horizontal (fab/parts.py lip_fold(): 66.0 deg bend)
GATE = dict(t=0.76, pad=0.79, wing=3.6, y=22.0)    # 0.030 in. 304; 1/32 in. silicone; wing to |x| 3.6; |y| <= 22
WIRE_D = 1.59                   # 1/16 in. 304 spring wire
LEG_Y = 20.5                    # the frame's legs
Z_TOP_BAR = 30.5                # closed; lifted GATE_LIFT it tops out at 34.3, under the bridge (z 35)
BRIDGE = dict(t=0.76, w=12.0, tab_z0=30.0)          # across the top at y 0; clips down to z 30 outside the walls
SOL = dict(x=16.0, y=13.0, z=30.0, plunger_d=6.0)   # Adafruit 412 frame (envelope, estimate)
HL, HH = 20.0, 35.0             # the Ø40 hopper (ft_model P['hopper'])

PARTS = [
    dict(id="M3s-a", what="gate: 0.030 in. 304, 44 x 7.2 flat, bent to the V; 1/32 in. silicone pad bonded under it "
                          "(RTV)", vendor="SendCutSend (with MK-08a/b) + silicone sheet", usd=(4.0, 12.0)),
    dict(id="M3s-b", what="lift frame: 1/16 in. 304 spring wire, bent by hand to a rectangle 41 x 28 with an eye at "
                          "the middle of its top bar; hooked through the gate's two 2 mm holes", vendor="McMaster (wire)",
         usd=(5.0, 12.0)),
    dict(id="M3s-c", what="bridge: 0.030 in. 304 strip 12 wide across the hopper's top, ends bent down as clips over "
                          "walls A and B, an 8 mm hole for the plunger and a tab bent up with 2 x M2 for the solenoid",
         vendor="SendCutSend (with MK-08a/b)", usd=(4.0, 10.0)),
    dict(id="M3s-d", what="pull solenoid, 12 V ~0.3 A, 5.5 mm throw, return spring (Adafruit 412, $7.50, in stock "
                          "2026-12-12) + 2 x M2 x 4 screws", vendor="Adafruit", usd=(8.0, 12.0)),
    dict(id="M3s-e", what="wiring: 26 AWG pair ~150 mm to the vibration motor's terminals, 1N4007 across the coil, "
                          "heat-shrink", vendor="Digi-Key", usd=(2.0, 5.0)),
]


def _band(z_apex, x_out, t):
    """a V-shaped band in XZ: its underside the two 24 deg lines from (0, z_apex) out to |x| = x_out, thickness t
    (measured square to the wings)"""
    k = math.tan(math.radians(LIP_DEG))
    dz = t / math.cos(math.radians(LIP_DEG))         # the band's vertical thickness
    lo = [(-x_out, z_apex + k * x_out), (0.0, z_apex), (x_out, z_apex + k * x_out)]
    hi = [(x_out, z_apex + k * x_out + dz), (0.0, z_apex + dz), (-x_out, z_apex + k * x_out + dz)]
    return lo + hi


def _prism_xz(pts, y0, y1):
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0).val()


def _rod(p0, p1, d):
    p0, p1 = V(*p0), V(*p1)
    return cq.Solid.makeCylinder(d / 2, (p1 - p0).Length, p0, (p1 - p0).normalized())


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def lip_apex():
    """z where the lips' inner faces, carried on past the slit's inner corners, meet at x = 0 (fab's lip_fold)"""
    import pathlib
    import sys
    fab = str(pathlib.Path(__file__).resolve().parents[1] / "fab")
    if fab not in sys.path:
        sys.path.insert(0, fab)
    import parts as F
    import ft_model as M
    lf = F.lip_fold(HL, M.P["hopper_v"], M.P["hopper_slit"] / 2, M.P["hopper_lip_z"])
    xi, zi = lf["it"]
    return zi - xi * math.tan(math.radians(LIP_DEG)), lf


def shapes(open_=False):
    """[(name, shape, pid, color key)] in the hopper frame. open_: the gate lifted GATE_LIFT (vibrator on)."""
    z0, _ = lip_apex()
    lift = (GATE_LIFT if open_ else 0.0) + 0.02           # 0.02: resting, not touching, for the clash check
    g = GATE
    pad = _prism_xz(_band(z0 + lift, g["wing"], g["pad"]), -g["y"], g["y"])
    z_steel = z0 + lift + g["pad"] / math.cos(math.radians(LIP_DEG))
    steel = _prism_xz(_band(z_steel, g["wing"], g["t"]), -g["y"], g["y"])
    z_gate_top = z_steel + g["t"] / math.cos(math.radians(LIP_DEG))
    zt = Z_TOP_BAR + (GATE_LIFT if open_ else 0.0)
    frame = None
    for sy in (-1, 1):
        leg = _rod((0, sy * LEG_Y, z_gate_top - 0.3), (0, sy * LEG_Y, zt), WIRE_D)
        frame = leg if frame is None else frame.fuse(leg)
    frame = frame.fuse(_rod((0, -LEG_Y, zt), (0, LEG_Y, zt), WIRE_D))
    b = BRIDGE
    xo = HL / 2                                             # the walls' outer faces
    bridge = _box(-xo - b["t"], xo + b["t"], -b["w"] / 2, b["w"] / 2, HH, HH + b["t"])
    for sx in (-1, 1):                                      # clips down over the walls' outsides
        x0_, x1_ = (xo, xo + b["t"]) if sx > 0 else (-xo - b["t"], -xo)
        bridge = bridge.fuse(_box(x0_, x1_, -b["w"] / 2, b["w"] / 2, b["tab_z0"], HH + b["t"]))
    zb = HH + b["t"]                                        # the bridge's top
    s = SOL
    bridge = bridge.fuse(_box(-s["x"] / 2, s["x"] / 2, s["y"] / 2, s["y"] / 2 + b["t"], zb, zb + 18.0))   # the tab
    bridge = bridge.cut(cq.Solid.makeCylinder(4.0, 5.0, V(0, 0, HH - 1.0), V(0, 0, 1)))
    body = _box(-s["x"] / 2, s["x"] / 2, -s["y"] / 2, s["y"] / 2, zb + 0.2, zb + 0.2 + s["z"])
    plunger = cq.Solid.makeCylinder(s["plunger_d"] / 2, zb + 0.2 - (zt + WIRE_D / 2), V(0, 0, zt + WIRE_D / 2),
                                    V(0, 0, 1))
    sol = body.fuse(plunger)
    # the leads: from the solenoid's top along the bridge's tab toward the arm, down to the motor's -y end (ft_model:
    # the motor is a Ø10 x 22 cylinder along y from y 27 at z arm_z0 + 13 = 40)
    z_top = zb + 0.2 + s["z"]
    pts = [V(0, s["y"] / 2 - 2.0, z_top), V(0, s["y"] / 2 - 2.0, z_top + 3.0), V(0, 20.0, z_top + 3.0),
           V(0, 26.0, 46.5)]
    lead = None
    for a, c in zip(pts, pts[1:]):
        seg = _rod(a, c, 1.8)
        lead = seg if lead is None else lead.fuse(seg)
    return [("Shutter gate pad, silicone 1/32 in. (M3s-a)", pad, "M3s", "silicone"),
            ("Shutter gate, 0.030 in. 304 (M3s-a)", steel, "M3s", "ss"),
            ("Shutter lift frame, 1/16 in. 304 wire (M3s-b)", frame, "M3s", "ss_dark"),
            ("Shutter bridge and solenoid tab (M3s-c)", bridge, "M3s", "ss"),
            ("Shutter pull solenoid, 12 V (M3s-d, Adafruit 412)", sol, "M3s", "black"),
            ("Shutter solenoid leads, to the vibration motor (M3s-e)", lead, "M3s", "cable")]


def apply(parts, hx, zbed, bed, open_=False):
    """ft_model.build(..., shutter=True): add the shutter to the Ø40 hopper (bed 'd40'); other beds unchanged."""
    import ft_model as M
    if bed != "d40":
        return parts
    out = list(parts)
    for name, shp, pid, ck in shapes(open_):
        out.append(M.Part(name, shp.translate(V(hx, 0.0, zbed)), M.C.get(ck, M.C["ss"]), pid, "recoater", "recoater",
                          1.0))
    return out


# the shutter's designed contacts with each other and with the hopper (not clashes): the frame hooks through the gate,
# the plunger's clevis on the frame, the solenoid on the bridge's tab, the bridge resting on the walls' top edges, the
# leads at the motor's terminals
OWN_JOINTS = [("Shutter lift frame", "Shutter gate"), ("Shutter lift frame", "Shutter pull solenoid"),
              ("Shutter bridge", "Shutter pull solenoid"), ("Shutter solenoid leads", "Shutter pull solenoid"),
              ("Shutter solenoid leads", "Vibration motor"), ("Shutter gate pad", "Shutter gate"),
              ("Shutter bridge", "Hopper wall")]
PARKS_D40 = {"left park": -31.1, "middle": 0.0, "right park": 35.5}     # control/ftctl/config.py PARKS['d40']


def check(states=(("FT-1", "d40"), ("FT-1V", None)), out=None):
    """Clashes and the closest gaps of the shutter, closed and lifted, at both parks and over the plate: one build a
    state (the movers, ft_model's group 'recoater', translated with the hopper). Writes out (json) if given."""
    import json
    import ft_checks as C
    import ft_model as M
    res = {}
    for state, bed in states:
        hx0 = 0.0
        bed_ = M.bed_of(state, bed)
        zbed = M.levels(state)["dz"]
        parts = M.build(state, hx=hx0, bed=bed_ if state == "FT-1" else None)
        statics = [q for q in parts if q.group != "recoater"]
        movers = [q for q in parts if q.group == "recoater"]
        sbb = [q.shape.BoundingBox() for q in statics]
        rows, clashes = {}, []
        for where, hx in PARKS_D40.items():
            mv = [(q.name, q.shape.translate(V(hx - hx0, 0, 0))) for q in movers]
            for open_ in (False, True):
                sh = [(n, s_.translate(V(hx, 0.0, zbed))) for n, s_, _, _ in shapes(open_)]
                others = [(q.name, q.shape, bb) for q, bb in zip(statics, sbb)] + \
                         [(n, s_, s_.BoundingBox()) for n, s_ in mv]
                for n, s_ in sh:
                    b = s_.BoundingBox()
                    for n2, s2, b2 in others + [(a, c, c.BoundingBox()) for a, c in sh if a != n]:
                        if not C.bb_overlap(b, b2, pad=10.0):
                            continue
                        if any((x in n and y in n2) or (x in n2 and y in n) for x, y in OWN_JOINTS):
                            continue
                        v = C.common_volume(s_, s2)
                        if v > C.VOL_TOL:
                            clashes.append(dict(where=where, open=open_, part=n, other=n2, volume_mm3=round(v, 2)))
                            continue
                        d = s_.distance(s2)
                        k = (n, n2)
                        if k not in rows or d < rows[k][0]:
                            rows[k] = (d, where, open_)
        gaps = sorted(([a, b, round(d, 2), w, "lifted" if o else "closed"] for (a, b), (d, w, o) in rows.items()),
                      key=lambda r: r[2])
        res[f"{state} {bed_}"] = dict(clashes=clashes, closest=gaps[:15])
        print(state, bed_, "clashes:", clashes or "none", flush=True)
        for g in gaps[:10]:
            print("   ", g, flush=True)
    if out:
        pathlib.Path(out).write_text(json.dumps(res, indent=1))
    return res


def price():
    lo = sum(p["usd"][0] for p in PARTS)
    hi = sum(p["usd"][1] for p in PARTS)
    return lo, hi


if __name__ == "__main__":
    z0, lf = lip_apex()
    print("lips' inner faces meet at z %.3f on the slit's axis; inner corners (%.3f, %.3f)" % (z0, *lf["it"]))
    for n, s_, _, _ in shapes():
        bb = s_.BoundingBox()
        print("%-55s x %6.2f..%6.2f  y %6.2f..%6.2f  z %6.2f..%6.2f  vol %.1f" % (n, bb.xmin, bb.xmax, bb.ymin, bb.ymax,
                                                                              bb.zmin, bb.zmax, s_.Volume()))
    print("price $%.0f-%.0f" % price())
    import sys
    if "check" in sys.argv[1:]:
        import pathlib as _pl
        check(out=_pl.Path(__file__).resolve().parent / "out" / "shutter_check.json")
