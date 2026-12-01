"""Parametric CadQuery model of the reference sounding rocket (issue #308).

    from model import build; parts, st = build()

Every part is built in vehicle coordinates (mm, +Z to the nose, z = 0 at the nozzle exit plane). Each `Part`
carries its material, its metal-AM verdict (strong / possible / no) and the direction it is installed from,
which the assembly-path sweep and the animation both use. Stations come from the engine contour
(out/engine.json) and the propellant volumes, so changing params.py moves everything consistently.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq
import numpy as np
from cadquery import Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402
from geom import (axial_bolts, box, compound, cut, cyl, cyl_axis, fuse, pipe, polar, radial_bolts,  # noqa: E402
                  rev, rotz, tube)


@dataclass
class Part:
    key: str
    name: str
    subsystem: str
    material: str
    am: str                      # "strong" | "possible" | "no"
    shape: object
    step: int                    # assembly step (sweep order and animation chapter)
    insert: tuple = (0, 0, -1)   # direction the part travels to reach its installed position
    explode: float = 250.0       # mm travelled along `insert` (0 = placed, not swept)
    mass_kg: float | None = None # override (soft goods, COPV with gas, avionics)
    qty: int = 1
    notes: str = ""
    extra: dict = field(default_factory=dict)


STEPS = {
    1: "Fuel tank: wall, bulkheads, LOX tunnel, radial bolts",
    2: "Intertank",
    3: "LOX tank: wall, bulkheads (anti-vortex baffle), radial bolts",
    4: "Engine-bay plumbing from below: downcomer, bellows, MOV, MFV, feed lines, valve bracket",
    5: "Engine-bay tube",
    6: "Engine module from below: chamber, injector, igniter, through-bolts, thrust structure",
    7: "Fin can, fins and fin brackets",
    8: "Pressurant bay: tube, COPV and cradles, manifold, vent valve, lines, raceway",
    9: "Avionics bay",
    10: "Recovery bay and nose cone",
}


# ------------------------------------------------------------------------------------------- stations
def stations():
    E = P.engine_result()
    g = E["geometry"]
    A, T = P.AIRFRAME, P.TANKS
    s = {}
    s["R_out"] = A["od"] / 2
    s["t"] = A["tank_wall"]
    s["R_in"] = s["R_out"] - s["t"]
    s["L_eng"] = g["length"]
    s["Z_IF"] = g["length"]                         # injector face plane
    s["flange_r"], s["flange_t"], s["bolt_r"] = 68.0, 12.0, 60.0
    s["inj_low_h"], s["inj_up_h"], s["inj_up_r"] = 22.0, 28.0, 50.0
    s["ring_r0"], s["ring_r1"], s["ring_t"] = 53.0, 68.0, 10.0
    s["Z_TR0"] = s["Z_IF"] + 82.0                   # thrust-structure outer ring (a coupler) bottom
    s["tr_h"] = 50.0
    s["tr_r0"] = s["R_in"] - 5.4                    # outer ring inner radius
    s["Z_FAB"] = s["Z_IF"] + 400.0                  # fuel-tank aft bulkhead bottom face
    s["bh_in"], s["bh_sh"] = T["bulkhead_len"], 25.0
    m_ox, m_f = E["propellant"]["m_ox"], E["propellant"]["m_fuel"]
    a_tank = math.pi * s["R_in"] ** 2
    a_tunnel = math.pi * (T["tunnel_od"] / 2) ** 2
    v_f = m_f / T["rho_fuel"] * (1 + P.ENGINE["ullage_frac"]) * 1e9
    v_o = m_ox / T["rho_lox"] * (1 + P.ENGINE["ullage_frac"]) * 1e9
    s["L_fuel_in"] = v_f / (a_tank - a_tunnel)
    s["L_lox_in"] = v_o / a_tank
    s["Z_FT0"] = s["Z_FAB"] + s["bh_sh"]
    s["Z_FT1"] = s["Z_FT0"] + s["L_fuel_in"] + 2 * s["bh_in"]
    s["Z_LT0"] = s["Z_FT1"] + P.SECTIONS["intertank"]
    s["Z_LT1"] = s["Z_LT0"] + s["L_lox_in"] + 2 * s["bh_in"]
    s["Z_PB1"] = s["Z_LT1"] + P.SECTIONS["press_bay"]
    s["Z_RB0"] = s["Z_PB1"] + 150.0                  # switch band is 150 mm
    s["Z_RB1"] = s["Z_RB0"] + P.SECTIONS["recovery"]
    s["L_nose"] = A["nose_len_cal"] * A["od"]
    s["Z_TIP"] = s["Z_RB1"] + s["L_nose"]
    s["v_fuel_l"], s["v_lox_l"] = v_f / 1e6, v_o / 1e6
    # clocking (deg): LOX side 0, fuel side 180, pressurant port 90, raceway 270; struts at 30 + 60k; fins 45 + 90k
    s["th_lox"], s["th_fuel"], s["th_press"], s["th_vent"], s["th_race"] = 0.0, 180.0, 90.0, 0.0, 270.0
    s["tank_bolt_deg0"] = 180.0 / P.TANKS["n_radial_bolts"]    # half a pitch: no bolt under the raceway
    return s


# ------------------------------------------------------------------------------------------- engine
def engine_parts(s):
    E = P.engine_result()
    R = P.REGEN
    x = np.array(E["contour_x_mm"])
    r = np.array(E["contour_r_mm"])
    L, zif = s["L_eng"], s["Z_IF"]
    xt = E["geometry"]["x_throat"]
    h = np.interp(x, [0, xt, L], [R["h_chamber"], R["h_throat"], R["h_exit"]])
    r1 = r + R["hot_wall"]
    r2 = r1 + h
    r3 = r2 + R["closeout"]
    z = zif - x
    wall = rev([(ri, zi) for ri, zi in zip(r, z)] + [(ro, zi) for ro, zi in zip(r3[::-1], z[::-1])])
    fl = tube(zif - s["flange_t"], zif, s["flange_r"], float(r[0]) + 0.5)
    # coolant inlet manifold near the exit + an integral up-turned elbow for the fuel line (consolidated in AM)
    zm = 20.0
    r2m = float(np.interp(zm, z[::-1], r2[::-1]))
    r3m = float(np.interp(zm, z[::-1], r3[::-1]))
    man = tube(zm - 7, zm + 7, r3m + 13, r3m - 1.0)
    man_void = tube(zm - 4.5, zm + 4.5, r3m + 10.5, r3m + 1.0)
    slot = tube(zm - 2.5, zm + 2.5, r3m + 1.01, r2m - 0.05)          # closeout slot: manifold -> channels
    th = s["th_fuel"]
    r_line = 80.0
    elbow = pipe([polar(r3m + 6, th, zm), polar(r_line, th, zm), polar(r_line, th, zm + 34)], 19.05, 0.0, 14.0)
    elbow_bore = pipe([polar(r3m + 6, th, zm), polar(r_line, th, zm), polar(r_line, th, zm + 34.5)], 15.0, 0.0,
                      14.0)
    body = fuse(wall, fl, man, elbow)
    # channels: revolved wedges between r1 and r2 (constant angular fraction, so narrower at the throat)
    n = R["n_channels"]
    ang = 360.0 / n * (1 - R["rib_frac"])
    msk = (x > 4.0) & (x < L - 10.0)
    ch0 = rev([(a, b) for a, b in zip(r1[msk], z[msk])] + [(a, b) for a, b in zip(r2[msk][::-1], z[msk][::-1])],
              0.0, ang)
    channels = compound([rotz(ch0, k * 360.0 / n) for k in range(n)])
    plen = tube(zif - 9, zif - 3, float(r2[0]) + 4.0, float(r1[0]))   # outlet plenum in the flange
    plen_out = compound([cyl(2.2, zif - 4, zif + 0.01, *polar(float(r2[0]) + 1.5, 15 + 30 * k)[:2])
                         for k in range(12)])
    z_ring_top = zif + s["inj_low_h"] + s["ring_t"]
    _, bolt_holes = axial_bolts(12, s["bolt_r"], 15.0, zif - s["flange_t"], z_ring_top)
    chamber = cut(body, channels, man_void, slot, elbow_bore, plen, plen_out, bolt_holes)

    # injector: lower body (fuel manifold + bolting flange), upper body (LOX dome), faceplate orifices
    zl, zu = zif + s["inj_low_h"], zif + s["inj_low_h"] + s["inj_up_h"]
    inj = fuse(cyl(s["flange_r"], zif, zl), cyl(s["inj_up_r"], zl - 0.01, zu),
               cyl(13.0, zu - 0.01, zu + 18.0, *polar(28.0, s["th_lox"])[:2]),   # LOX inlet boss
               cyl(12.0, zu - 0.01, zu + 12.0))                                 # igniter boss
    fuel_man = tube(zif + 4, zif + 14, float(r2[0]) + 4.0, float(r1[0]) - 4.0)
    lox_dome = cyl(40.0, zif + 16, zu - 6)
    lox_in = cyl(8.0, zif + 16, zu + 18.1, *polar(28.0, s["th_lox"])[:2])
    ign_bore = cyl(6.0, zif - 0.1, zu + 12.1)
    orifices = []
    for k in range(16):                     # conceptual element pattern (not sized)
        a = 360.0 * k / 16
        orifices.append(cyl(0.9, zif - 0.1, zif + 16.5, *polar(30.0, a)[:2]))
        orifices.append(cyl(0.7, zif - 0.1, zif + 4.5, *polar(41.0, a + 11.25)[:2]))
    fuel_feed = compound([cyl(2.2, zif - 0.01, zif + 4.5, *polar(float(r2[0]) + 1.5, 15 + 30 * k)[:2])
                          for k in range(12)])
    injector = cut(inj, fuel_man, lox_dome, lox_in, ign_bore, compound(orifices), fuel_feed, bolt_holes)

    zi = zu + 12.0
    ign = fuse(cyl(11.0, zi, zi + 50), cyl(13.0, zi + 50, zi + 58), cyl(7.0, zi + 58, zi + 80),
               cyl_axis(4.0, polar(8.0, 90, zi + 30), polar(18.0, 90, zi + 30)),
               cyl_axis(4.0, polar(8.0, 270, zi + 30), polar(18.0, 270, zi + 30)),
               cyl(5.5, zif + 1.0, zi + 0.01))
    igniter = cut(ign, cyl(3.0, zif + 0.9, zi + 45))
    bolts, _ = axial_bolts(12, s["bolt_r"], 15.0, zif - s["flange_t"], z_ring_top)
    s["r_fuel_line"], s["z_elbow_top"] = r_line, zm + 34
    s["z_lox_port"], s["z_ign_top"] = zu + 18.0, zi + 80
    s["contour"] = dict(z=z, r=r, r1=r1, r2=r2, r3=r3)
    return chamber, injector, igniter, bolts


def thrust_structure(s):
    """Outer coupler ring + inner engine ring + six struts (truss)."""
    zif = s["Z_IF"]
    z_in0 = zif + s["inj_low_h"]
    z_in1 = z_in0 + s["ring_t"]
    inner = tube(z_in0, z_in1, s["ring_r1"], s["ring_r0"])
    z0, z1 = s["Z_TR0"], s["Z_TR0"] + s["tr_h"]
    outer = fuse(tube(z0, z1, s["R_in"], s["tr_r0"]),
                 tube(z0 + s["tr_h"] / 2 - 2, z0 + s["tr_h"] / 2 + 2, s["R_out"], s["R_in"] - 0.5))  # stop ring
    struts, nodes = [], []
    for k in range(6):
        a = 30.0 + 60.0 * k
        p0 = polar(61.0, a, z_in1 - 3)
        p1 = polar(s["tr_r0"] - 1, a, z0 + 12)
        struts.append(cyl_axis(6.5, p0, p1))
        nodes.append(cyl(8.0, z_in0, z_in1 + 3, *p0[:2]))
    ts = fuse(inner, outer, *struts, *nodes)
    _, holes = axial_bolts(12, s["bolt_r"], 15.0, zif - s["flange_t"], z_in1)
    rb_lo, rh_lo = radial_bolts(8, z0 + 12, s["R_out"], 22.5, length=10.0)
    rb_hi, rh_hi = radial_bolts(8, z1 - 12, s["R_out"], 22.5, length=10.0)
    ts = cut(ts, holes, rh_lo, rh_hi)
    s["z_ts_inner"] = (z_in0, z_in1)
    return ts, (rb_lo, rb_hi), (rh_lo, rh_hi)


# ------------------------------------------------------------------------------------------- tanks
def bulkhead(s, z_wet, z_dry, ports=(), tunnel=False, outlet_center=False, anti_vortex=False):
    """Plug bulkhead between z_wet (tank side face) and z_dry (outside face, end of the 25 mm shoulder)."""
    R_in = s["R_in"]
    up = 1.0 if z_wet > z_dry else -1.0       # +1: tank is above (aft bulkhead)
    z0, z1 = min(z_wet, z_dry), max(z_wet, z_dry)
    body = cyl(R_in, z0, z1)
    # 16 mm web on the wet side (simply supported plate at MEOP x 1.5 on yield, see analysis/handcalcs.py),
    # 12 mm rim for the O-rings and radial bolts; everything else pocketed from the dry side
    depth = (z1 - z0) - 16.0
    pocket = cyl(R_in - 12, z_dry - 0.01, z_dry + depth) if up > 0 else cyl(R_in - 12, z_dry - depth, z_dry + 0.01)
    bosses = []
    for (rr, th, dia) in ports:
        x, y, _ = polar(rr, th)
        bosses.append(cyl(dia / 2 + 8, z0, z1, x, y))
    if tunnel:
        bosses.append(cyl(P.TANKS["tunnel_od"] / 2 + 8, z0, z1))
    if outlet_center:
        bosses.append(cyl(P.TANKS["downcomer_od"] / 2 + 8, z0, z1))
    body = cut(body, pocket)
    if bosses:
        body = fuse(body, *[b.intersect(cyl(R_in, z0, z1)) for b in bosses])
    zg = [z_wet - 5 * up, z_wet - 12 * up]          # O-rings on the wet side of the radial-bolt row
    tools = [tube(zz - 1.8, zz + 1.8, R_in + 0.01, R_in - 2.6) for zz in zg]
    for (rr, th, dia) in ports:
        tools.append(cyl(dia / 2, z0 - 0.1, z1 + 0.1, *polar(rr, th)[:2]))
    if tunnel:
        tools.append(cyl(P.TANKS["tunnel_od"] / 2, z0 - 0.1, z1 + 0.1))
    if outlet_center:
        tools.append(cyl(P.TANKS["downcomer_od"] / 2 + 0.2, z0 - 0.1, z1 + 0.1))
    bh = cut(body, *tools)
    if anti_vortex:      # cruciform anti-vortex baffle over the outlet (integral when printed)
        zz = z_wet
        bh = fuse(bh, box(0, 0, zz + 15, 70, 3, 30), box(0, 0, zz + 15, 3, 70, 30), cyl(36.0, zz + 30, zz + 33))
        bh = cut(bh, cyl(P.TANKS["downcomer_od"] / 2 + 0.2, z0 - 0.1, zz + 15))
    return bh


def tank(s, z_t0, z_t1, lox, aft_holes=None, fwd_holes=None):
    R_out, R_in = s["R_out"], s["R_in"]
    T = P.TANKS
    wall = tube(z_t0, z_t1, R_out, R_in)
    kw = dict(d=T["bolt_d"], length=14.0, head_d=14.0, head_h=4.4)
    b_aft, h_aft = radial_bolts(T["n_radial_bolts"], z_t0 + T["bolt_edge_mm"], R_out, s["tank_bolt_deg0"], **kw)
    b_fwd, h_fwd = radial_bolts(T["n_radial_bolts"], z_t1 - T["bolt_edge_mm"], R_out, s["tank_bolt_deg0"], **kw)
    wall = cut(wall, h_aft, h_fwd)
    aft = bulkhead(s, z_t0 + s["bh_in"], z_t0 - s["bh_sh"],
                   ports=() if lox else ((60.0, s["th_fuel"], 19.3),),
                   tunnel=not lox, outlet_center=lox, anti_vortex=lox)
    fwd_ports = [(60.0, s["th_press"], 8.0), (66.0, s["th_vent"], 12.0)] if lox else [(70.0, s["th_race"], 8.0)]
    fwd = bulkhead(s, z_t1 - s["bh_in"], z_t1 + s["bh_sh"], ports=fwd_ports, tunnel=not lox)
    return wall, cut(aft, h_aft, aft_holes), cut(fwd, h_fwd, fwd_holes), compound([b_aft, b_fwd])


def nose_profile(s, n=90):
    """von Karman (Haack C = 0) outer profile from the tip (u = 0) to the base (u = 1): list of (r, z)."""
    Ln, Rn, z_n0 = s["L_nose"], s["R_out"], s["Z_RB1"]
    out = []
    for u in np.linspace(0, 1, n):
        thv = math.acos(1 - 2 * u)
        out.append((Rn * math.sqrt((thv - math.sin(2 * thv) / 2) / math.pi), z_n0 + Ln * (1 - u)))
    return out


# ------------------------------------------------------------------------------------------- build
def build():
    s = stations()
    T = P.TANKS
    R_out, R_in = s["R_out"], s["R_in"]
    zif = s["Z_IF"]
    parts: list[Part] = []

    def add(*a, **k):
        parts.append(Part(*a, **k))

    # ---- coupler bolt patterns (shared by the tubes and the bulkhead shoulders they thread into)
    eb_bolts, eb_holes = radial_bolts(8, s["Z_FT0"] - s["bh_sh"] / 2, R_out, 22.5)
    it_b1, it_h1 = radial_bolts(8, s["Z_FT1"] + s["bh_sh"] / 2, R_out, 22.5)
    it_b2, it_h2 = radial_bolts(8, s["Z_LT0"] - s["bh_sh"] / 2, R_out, 22.5)
    pb_b, pb_h = radial_bolts(8, s["Z_LT1"] + s["bh_sh"] / 2, R_out, 22.5)

    # ---- step 1-3: tanks and intertank
    fw, fa, ff, fb = tank(s, s["Z_FT0"], s["Z_FT1"], lox=False, aft_holes=eb_holes, fwd_holes=it_h1)
    add("fuel_tank_wall", "Fuel tank wall (8 in x 0.125 in tube)", "fuel tank", "Al 6061-T6", "no", fw, 1,
        (0, 0, 1), 0)
    add("fuel_aft_bulkhead", "Fuel tank aft bulkhead (outlet, tunnel socket)", "fuel tank", "Al 6061-T6",
        "possible", fa, 1, (0, 0, 1), 200)
    add("fuel_fwd_bulkhead", "Fuel tank forward bulkhead (press port, tunnel socket)", "fuel tank", "Al 6061-T6",
        "possible", ff, 1, (0, 0, -1), 200)
    tunnel = tube(s["Z_FT0"] - s["bh_sh"], s["Z_FT1"] + s["bh_sh"], T["tunnel_od"] / 2,
                  T["tunnel_od"] / 2 - T["tunnel_wall"])
    add("tunnel", "LOX tunnel through the fuel tank (O-ring sealed at both bulkheads)", "fuel tank", "Al 6061-T6",
        "no", tunnel, 1, (0, 0, -1), 400)
    add("fuel_tank_bolts", f"Fuel tank radial bolts, {2 * T['n_radial_bolts']}x M{T['bolt_d']:.0f}", "fasteners",
        "Steel fasteners", "no", fb, 1, (0, 0, 0), 0, qty=2 * T["n_radial_bolts"])
    thr = s["th_race"]
    z_it_mid = (s["Z_FT1"] + s["Z_LT0"]) / 2 + 5
    pass_it = cyl_axis(6.0, polar(R_in - 5, thr, z_it_mid), polar(R_out + 5, thr, z_it_mid))
    it = cut(tube(s["Z_FT1"], s["Z_LT0"], R_out, R_in), it_h1, it_h2, pass_it)
    add("intertank", "Intertank (press-line pass-through)", "airframe", "Al 6061-T6", "no", it, 2, (0, 0, -1), 250)
    add("intertank_bolts", "Intertank radial bolts to the fuel tank, 8x M6", "fasteners", "Steel fasteners", "no",
        it_b1, 2, (0, 0, 0), 0, qty=8)
    lw, la, lf, lb = tank(s, s["Z_LT0"], s["Z_LT1"], lox=True, aft_holes=it_h2, fwd_holes=pb_h)
    add("lox_tank_wall", "LOX tank wall (8 in x 0.125 in tube)", "LOX tank", "Al 6061-T6", "no", lw, 3,
        (0, 0, -1), 300)
    add("lox_aft_bulkhead", "LOX tank aft bulkhead (outlet, anti-vortex baffle)", "LOX tank", "Al 6061-T6",
        "possible", la, 3, (0, 0, -1), 300)
    add("lox_fwd_bulkhead", "LOX tank forward bulkhead (press inlet, vent port)", "LOX tank", "Al 6061-T6",
        "possible", lf, 3, (0, 0, -1), 200)
    add("lox_tank_bolts", f"LOX tank radial bolts, {2 * T['n_radial_bolts']}x M{T['bolt_d']:.0f}", "fasteners",
        "Steel fasteners", "no", lb, 3, (0, 0, 0), 0, qty=2 * T["n_radial_bolts"])
    add("intertank_bolts_lox", "Intertank radial bolts to the LOX tank, 8x M6", "fasteners", "Steel fasteners",
        "no", it_b2, 3, (0, 0, 0), 0, qty=8)
    # LOX vent valve sits on the LOX forward bulkhead: it goes on before the COPV can block it (sweep finding)
    vx, vy, _ = polar(66.0, s["th_vent"])
    zlf = s["Z_LT1"] + s["bh_sh"]
    vent = fuse(cyl(10.0, zlf, zlf + 15, vx, vy), box(vx, vy, zlf + 35, 30, 30, 40))
    add("lox_vent_valve", "LOX vent/relief valve (bought)", "pressurization", "316L", "no", vent, 3, (0, 0, -1), 150)

    # ---- step 4: engine-bay plumbing, installed from below before the engine
    z_dc_top = s["Z_LT0"] + s["bh_in"] - 2.0
    zb0, zb1 = zif + 285.0, zif + 345.0
    dc = fuse(tube(zb1, z_dc_top, T["downcomer_od"] / 2, T["downcomer_od"] / 2 - T["downcomer_wall"]),
              tube(zb1, zb1 + 8, 22.0, T["downcomer_od"] / 2 - T["downcomer_wall"]))
    add("downcomer", "LOX downcomer through the tunnel, with flange", "feed system", "316L", "no", dc, 4, (0, 0, 1),
        300)
    bel = fuse(tube(zb0, zb0 + 8, 22.0, 8.5), tube(zb1 - 8, zb1, 22.0, 8.5),
               *[tube(zb0 + 9 + 4 * k, zb0 + 11 + 4 * k, 16.5, 8.5) for k in range(11)],
               tube(zb0 + 7.9, zb1 - 7.9, 12.5, 8.5))
    add("lox_bellows", "LOX line bellows (takes up chill-down contraction)", "feed system", "316L", "no", bel, 4,
        (0, 0, 1), 150)
    zv0, zv1 = zif + 215.0, zif + 275.0
    zvm = (zv0 + zv1) / 2
    mov = fuse(box(0, 0, zvm, 50, 50, zv1 - zv0), cyl(12.0, zv1 - 0.01, zb0), cyl(12.0, zv0 - 12, zv0 + 0.01),
               cyl_axis(15.0, (0, 25, zvm), (0, 80, zvm)))
    mov = cut(mov, cyl(8.5, zv0 - 12.1, zb0 + 0.1))
    add("mov", "Main oxidizer valve body + actuator", "feed system", "316L", "possible", mov, 4, (0, 0, 1), 200)
    z_sb_top, z_sb_bot = zv0 - 12, zif + 135.0
    th = s["th_fuel"]
    zf0, zf1 = zif + 245.0, zif + 305.0
    zfm = (zf0 + zf1) / 2
    cx, cy, _ = polar(60.0, th)
    mfv = fuse(box(cx, cy, zfm, 50, 50, zf1 - zf0), cyl(12.0, zf1 - 0.01, s["Z_FAB"] - 30, cx, cy),
               cyl(12.0, zf0 - 12, zf0 + 0.01, cx, cy), cyl_axis(15.0, (cx, cy + 25, zfm), (cx, cy + 55, zfm)))
    mfv = cut(mfv, cyl(8.5, zf0 - 12.1, s["Z_FAB"] - 29.9, cx, cy))
    fstub = pipe([polar(60.0, th, s["Z_FAB"] + 24), polar(60.0, th, s["Z_FAB"] - 30)], T["fuel_line_od"],
                 T["fuel_line_wall"], 20)
    add("fuel_outlet_stub", "Fuel outlet nipple", "feed system", "316L", "no", fstub, 4, (0, 0, 1), 120)
    add("mfv", "Main fuel valve body + actuator", "feed system", "316L", "possible", mfv, 4, (0, 0, 1), 200)
    vb_z0, vb_z1 = zif + 250.0, zif + 260.0
    vb = fuse(tube(vb_z0, vb_z1, R_in, R_in - 6),
              box((25 + R_in - 6) / 2 + 0.5, 0, (vb_z0 + vb_z1) / 2, R_in - 6 - 25 + 1, 30, vb_z1 - vb_z0),
              box(-(85 + R_in - 6) / 2 - 0.5, 0, (vb_z0 + vb_z1) / 2, R_in - 6 - 85 + 1, 30, vb_z1 - vb_z0))
    add("valve_bracket", "Valve bracket ring (MOV and MFV arms)", "structure", "Al 6061-T6", "possible", vb, 4,
        (0, 0, 1), 120)

    # ---- step 6: engine module (built first, installed from below); its feed lines belong to step 4
    chamber, injector, igniter, eng_bolts = engine_parts(s)
    lox_line = pipe([(0, 0, z_sb_top), (0, 0, z_sb_top - 10), polar(28.0, s["th_lox"], z_sb_bot),
                     polar(28.0, s["th_lox"], s["z_lox_port"])], T["downcomer_od"], T["downcomer_wall"], 35.0)
    add("lox_feed", "LOX feed line, MOV to injector", "feed system", "316L", "no", lox_line, 4, (0, 0, 1), 150)
    rl = s["r_fuel_line"]
    fuel_line = pipe([polar(60.0, th, zf0 - 12), polar(60.0, th, zif + 200), polar(rl, th, zif + 150),
                      polar(rl, th, s["z_elbow_top"])], T["fuel_line_od"], T["fuel_line_wall"], 30.0)
    add("fuel_feed", "Fuel feed line, MFV to regen inlet", "feed system", "316L", "no", fuel_line, 4, (0, 0, 1),
        150)
    z_eb0 = s["Z_TR0"] + s["tr_h"] / 2 + 2
    ts, ts_bolts, ts_holes = thrust_structure(s)
    hatch = [box(*polar(R_out, a)[:2], zif + 255, 60, 60, 120).rotate(V(*polar(R_out, a)), V(*polar(R_out, a, 1)),
                                                                       a) for a in (60.0, 240.0)]
    s["z_rail"] = (zif + 160.0, s["Z_LT1"] + 300.0)
    rb_holes = [cyl_axis(5.0, polar(R_in - 5, 90.0, zb), polar(R_out + 1, 90.0, zb)) for zb in s["z_rail"]]
    eng_bay = cut(tube(z_eb0, s["Z_FT0"], R_out, R_in), ts_holes[1], eb_holes, rb_holes[0], *hatch)
    add("engine_bay", "Engine bay tube (2 access hatches)", "airframe", "Al 6061-T6", "no", eng_bay, 5, (0, 0, 1),
        250)
    add("engine_bay_bolts", "Engine-bay radial bolts to the fuel tank, 8x M6", "fasteners", "Steel fasteners", "no",
        eb_bolts, 5, (0, 0, 0), 0, qty=8)
    add("chamber", "Regen-cooled chamber + nozzle (48 channels, integral inlet manifold and elbow)", "engine",
        "GRCop-42 (LPBF+HIP)", "strong", chamber, 6, (0, 0, 1), 350)
    add("injector", "Injector (LOX dome, fuel manifold, faceplate, bolting flange)", "engine",
        "Inconel 718 (LPBF+HIP)", "strong", injector, 6, (0, 0, 1), 350)
    add("igniter", "Torch igniter body", "engine", "Inconel 718 (LPBF+HIP)", "strong", igniter, 6, (0, 0, 1), 350)
    add("engine_bolts", "Chamber/injector/thrust-ring through-bolts, 12x M6", "fasteners", "Steel fasteners", "no",
        eng_bolts, 6, (0, 0, 1), 350, qty=12)
    add("thrust_structure", "Thrust structure (six-strut truss + coupler ring)", "structure", "AlSi10Mg (LPBF)",
        "strong", ts, 6, (0, 0, 1), 350)
    add("thrust_ring_bolts", "Engine-bay radial bolts to the thrust ring, 8x M6", "fasteners", "Steel fasteners",
        "no", ts_bolts[1], 6, (0, 0, 0), 0, qty=8)

    # ---- step 7: fin can, fins, brackets
    z_fc0, z_fc1 = 10.0, s["Z_TR0"] + s["tr_h"] / 2 - 2
    fin_can = cut(tube(z_fc0, z_fc1, R_out, R_in), ts_holes[0])
    add("fin_can", "Fin can / aft airframe tube", "airframe", "Al 6061-T6", "no", fin_can, 7, (0, 0, 1), 350)
    add("fin_can_bolts", "Fin-can radial bolts, 8x M6", "fasteners", "Steel fasteners", "no", ts_bolts[0], 7,
        (0, 0, 0), 0, qty=8)
    F = P.FINS
    fins, brackets = [], []
    z_te = F["te_from_aft"] + z_fc0
    for k in range(F["n"]):
        a = 45.0 + 90.0 * k
        fin2d = [(R_out, z_te), (R_out, z_te + F["root"]), (R_out + F["span"], z_te + F["root"] - F["sweep"]),
                 (R_out + F["span"], z_te + F["root"] - F["sweep"] - F["tip"])]
        f = cq.Workplane("XZ").polyline(fin2d).close().extrude(F["thickness"] / 2, both=True).val()
        fins.append(rotz(f, a))
        for side in (-1, 1):
            web = box(R_out + 12.5, side * (F["thickness"] / 2 + 2.5), z_te + F["root"] / 2, 25, 5, F["root"] - 60)
            foot = cut(box(R_out + 3, side * (F["thickness"] / 2 + 12), z_te + F["root"] / 2, 6, 24,
                           F["root"] - 60), cyl(R_out + 0.01, z_te, z_te + F["root"]))
            brackets.append(rotz(fuse(web, foot), a))
    add("fins", "Fins, 4x (CFRP plate)", "airframe", "CFRP", "no", compound(fins), 7, (-1, 0, 0), 0, qty=4,
        notes="each fin moves radially outward-in; swept individually")
    add("fin_brackets", "Fin root brackets, 8x", "airframe", "Al 6061-T6", "possible", compound(brackets), 7,
        (-1, 0, 0), 0, qty=8)

    # ---- step 8: pressurant bay
    zr = s["Z_LT1"] + s["bh_sh"] + 40.0
    rr = R_out + 9.0
    press_line = pipe([polar(32.0, thr, zr), polar(rr, thr, zr), polar(rr, thr, z_it_mid), polar(70.0, thr, z_it_mid),
                       polar(70.0, thr, s["Z_FT1"] + s["bh_sh"] - 22)], T["press_line_od"], 0.89, 12.0)
    av_b1, av_h1 = radial_bolts(6, s["Z_PB1"] - 40, R_out, 30.0, length=8.0)
    pb = cut(tube(s["Z_LT1"], s["Z_PB1"], R_out, R_in), pb_h, av_h1,
             cyl_axis(6.0, polar(R_in - 5, thr, zr), polar(R_out + 5, thr, zr)), rb_holes[1])
    add("press_bay", "Pressurant bay tube", "airframe", "CFRP", "no", pb, 8, (0, 0, -1), 300)
    add("press_bay_bolts", "Press-bay radial bolts, 8x M6", "fasteners", "Steel fasteners", "no", pb_b, 8,
        (0, 0, 0), 0, qty=8)
    Pp = P.PRESSURANT
    z_c0 = s["Z_LT1"] + s["bh_sh"] + 105.0
    rc = Pp["copv_od"] / 2
    zc1 = z_c0 + Pp["copv_len"]

    def capsule(rad, za, zb):
        return fuse(cyl(rad, za + rc, zb - rc), cq.Solid.makeSphere(rad, V(0, 0, za + rc), angleDegrees1=-90,
                                                                     angleDegrees2=0),
                    cq.Solid.makeSphere(rad, V(0, 0, zb - rc), angleDegrees1=0, angleDegrees2=90))
    copv = cut(fuse(capsule(rc, z_c0, zc1), cyl(14.0, z_c0 - 25, z_c0 + 5)), capsule(rc - 6, z_c0, zc1))
    add("copv", f"Helium COPV, {Pp['copv_volume_l']:.0f} L / 31 MPa (bought)", "pressurization",
        "COPV (CF/Al liner)", "no", copv, 8, (0, 0, -1), 500, mass_kg=4.6 + 0.40)
    cradles = []
    for zc in (z_c0 + 120, zc1 - 120):
        spokes = [rotz(box((R_in - 4 + rc + 5) / 2, 0, zc, R_in - 4 - rc - 5 + 1, 10, 24), 45 + 90 * k)
                  for k in range(4)]
        cradles.append(fuse(tube(zc - 12, zc + 12, R_in, R_in - 4), tube(zc - 12, zc + 12, rc + 5, rc), *spokes))
    add("copv_cradles", "COPV cradles, 2x (spoked rings)", "structure", "AlSi10Mg (LPBF)", "possible",
        compound(cradles), 8, (0, 0, -1), 0, qty=2, notes="installed with the COPV")
    zm0, zm1 = s["Z_LT1"] + s["bh_sh"] + 10, z_c0 - 25
    man = fuse(box(0, 0, (zm0 + zm1) / 2, 64, 64, zm1 - zm0), cyl(9.0, zm1 - 10, zm1),
               cyl_axis(12.0, (-32, 0, zm0 + 25), (-48, 0, zm0 + 25)))                  # regulator dome
    man = cut(man, cyl(5.0, zm0 + 5, zm1 + 0.1))
    add("press_manifold", "Pressurant manifold: regulator, check valves, fill, relief, transducer ports",
        "pressurization", "316L (LPBF)", "strong", man, 8, (0, 0, -1), 0, notes="installed with the COPV")
    lp = pipe([polar(32.0, s["th_press"], zm0 + 20), polar(60.0, s["th_press"], zm0 + 20),
               polar(60.0, s["th_press"], zlf - 22)], T["press_line_od"], 0.89, 10.0)
    add("press_line_lox", "Pressurant line to LOX tank (1/4 in)", "pressurization", "316L", "no", lp, 8, (0, 0, -1),
        0, notes="installed with the COPV")
    zr0, zr1 = z_it_mid - 30, zr + 30
    rw = cut(box(R_out + 5, 0, (zr0 + zr1) / 2, 22, 16, zr1 - zr0),            # 16 mm wide: fits between bolt heads
             box(R_out + 5, 0, (zr0 + zr1) / 2, 18.4, 12.4, zr1 - zr0 + 2), cyl(R_out + 0.01, zr0 - 2, zr1 + 2))
    add("raceway", "Raceway fairing over the fuel-tank press line", "airframe", "CFRP", "no", rotz(rw, thr), 8,
        (0, 1, 0), 120)
    add("press_line_fuel", "Pressurant line to fuel tank (1/4 in, in the raceway)", "pressurization", "316L", "no",
        press_line, 8, (0, 0, -1), 0, notes="three segments joined by bulkhead unions at the two wall pass-throughs")

    # ---- step 9: avionics bay
    zsb0, zsb1 = s["Z_PB1"], s["Z_PB1"] + 150
    av_b2, av_h2 = radial_bolts(6, zsb1 + 40, R_out, 30.0, length=8.0)
    cpl = cut(fuse(tube(zsb0 - 75, zsb1 + 75, R_in, R_in - 3), tube(zsb0, zsb1, R_out, R_in - 0.01)), av_h1, av_h2)
    add("avionics_coupler", "Avionics coupler + switch band", "avionics", "CFRP", "no", cpl, 9, (0, 0, -1), 250)
    av_bh = compound([cyl(R_in - 3, zsb0 - 75, zsb0 - 66), cyl(R_in - 3, zsb1 + 66, zsb1 + 75)])
    add("avionics_bulkheads", "Avionics bulkheads, 2x", "avionics", "Al 6061-T6", "possible", av_bh, 9, (0, 0, -1),
        250, qty=2)
    zsm = (zsb0 + zsb1) / 2
    sled = fuse(box(0, 0, zsm, 150, 4, 260), box(0, 6, zsm + 40, 100, 8, 80), box(0, 6, zsm - 60, 90, 8, 60),
                box(0, -14, zsm, 60, 24, 120), cyl(4.0, zsb0 - 66, zsb1 + 66, 85, 0),
                cyl(4.0, zsb0 - 66, zsb1 + 66, -85, 0))
    add("avionics_sled", "Avionics sled: flight computers, GPS, radio, batteries", "avionics", "Avionics", "no",
        sled, 9, (0, 0, -1), 250, mass_kg=2.2)
    add("avionics_bolts", "Avionics coupler bolts to the pressurant bay, 6x M6", "fasteners", "Steel fasteners",
        "no", av_b1, 9, (0, 0, 0), 0, qty=6)

    # ---- step 10: recovery and nose
    rec = cut(tube(s["Z_RB0"], s["Z_RB1"], R_out, R_in), av_h2)
    add("recovery_tube", "Recovery bay tube", "recovery", "Fiberglass (G10)", "no", rec, 10, (0, 0, -1), 300)
    add("recovery_bolts", "Recovery-bay coupler bolts, 6x M6", "fasteners", "Steel fasteners", "no", av_b2, 10,
        (0, 0, 0), 0, qty=6)
    zr_ = s["Z_RB0"]
    chutes = fuse(cyl(60.0, zr_ + 150, zr_ + 280), tube(zr_ + 285, zr_ + 305, 80, 40), cyl(85.0, zr_ + 310, zr_ + 500))
    add("parachutes", "Drogue + main parachutes, shock cord", "recovery", "Nylon soft goods", "no", chutes, 10,
        (0, 0, -1), 400, mass_kg=4.5)
    zu = zsb1 + 75
    ub = fuse(cyl(4.0, zu, zu + 35, 0, -15), cyl(4.0, zu, zu + 35, 0, 15),
              cq.Solid.makeTorus(15.0, 4.0, V(0, 0, zu + 35), V(1, 0, 0)).cut(cyl(30, zu, zu + 35)))
    add("recovery_ubolt", "Recovery U-bolt", "recovery", "316L", "no", ub, 9, (0, 0, -1), 0,
        notes="installed with the avionics bulkhead")
    outer = nose_profile(s)
    z_n0 = s["Z_RB1"]
    tip_len = 70.0
    z_tip0 = z_n0 + s["L_nose"] - tip_len
    r_tip0 = float(np.interp(z_tip0, [p[1] for p in outer[::-1]], [p[0] for p in outer[::-1]]))
    sh_out = [(r_tip0, z_tip0)] + [(rv, zv) for rv, zv in outer if zv < z_tip0 - 1e-6]
    sh_in = [(max(rv - 3.0, 0.5), zv) for rv, zv in sh_out[::-1]]
    nose = rev(sh_out + [(R_in, z_n0), (R_in, z_n0 - 100), (R_in - 3, z_n0 - 100), (R_in - 3, z_n0)] + sh_in)
    nose = fuse(nose, cyl(R_in - 3, z_n0 - 100, z_n0 - 92))
    add("nose_cone", "Nose cone shell (von Karman, 4.5:1) with shoulder and bulkhead", "nose", "Fiberglass (G10)",
        "no", nose, 10, (0, 0, -1), 400)
    tip_pts = [(0.0, z_n0 + s["L_nose"])] + [(rv, zv) for rv, zv in outer if z_tip0 < zv < z_n0 + s["L_nose"]] + \
        [(r_tip0, z_tip0), (r_tip0 - 4, z_tip0), (r_tip0 - 4, z_tip0 - 20), (0.0, z_tip0 - 20)]
    tip = cut(rev(tip_pts), cyl(r_tip0 - 10, z_tip0 - 20.1, z_tip0 + 30))
    add("nose_tip", "Nose tip (hollow, bonded into the shell)", "nose", "Ti-6Al-4V (LPBF+HIP)", "possible", tip, 10,
        (0, 0, -1), 150)
    rbs = []
    for zb in s["z_rail"]:
        rbs.append(fuse(cyl_axis(5.0, polar(R_out - 4, 90.0, zb), polar(R_out + 6, 90.0, zb)),
                        cyl_axis(9.5, polar(R_out + 6, 90.0, zb), polar(R_out + 10, 90.0, zb)),
                        cyl_axis(5.5, polar(R_out + 10, 90.0, zb), polar(R_out + 14, 90.0, zb)),
                        cyl_axis(8.0, polar(R_out + 14, 90.0, zb), polar(R_out + 18, 90.0, zb))))
    add("rail_buttons", "Rail buttons, 2x", "airframe", "Delrin", "no", compound(rbs), 10, (0, -1, 0), 60, qty=2)
    parts.sort(key=lambda p: p.step)
    return parts, s


if __name__ == "__main__":
    import time

    t = time.time()
    parts, s = build()
    print(f"{len(parts)} parts in {time.time() - t:.1f} s; tip at z = {s['Z_TIP']:.0f} mm")
    for p in parts:
        print(f"  {p.key:22s} valid={p.shape.isValid()} vol={p.shape.Volume() / 1e3:9.1f} cm3")
