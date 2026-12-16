"""Animated build and use of B' (the turned adapter + welded pot), from the parts as ordered to a run and the pot's
removal, plus a collision check of every move against the machine.

    xvfb-run -a -s "-screen 0 1920x1080x24" python cad/build_gif.py          # ~4 min
    writes cad/img/build_b.gif (and build_b.mp4 if ffmpeg is present) and cad/out/build_collisions.json

Chapters: 1 what is ordered (with prices from bom/), 2 machining (stock -> part, the adapter turned from 4 in bar),
3 the pot welded (ferrule + tube in the V-block fixture, then the end cap), 4 leak test, 5 puck, liner and
thermocouples, 6 shields in the cone, the adapter on once, the pot on every run, 7 a run (the pile and the
temperatures from the thermal FEA), 8 the pot off: open the tri-clamp, drop, slide out and cap.
Every part is the model in parts.py / mill_cam.py; nothing is a stand-in except the floor (240 mm under the cone's
sealing face, as Gage measured) and the bench.
The collision check sweeps the adapter (with the centring ring and over-pressure ring) along its install and removal
paths, and the pot along its removal path every run, and intersects them exactly (OpenCascade) with the cone, its
flange and side port, the KF clamp and the top thermocouple.
"""

import json
import math
import sys
from pathlib import Path

import imageio.v2 as imageio
import numpy as np
import pyvista as pv

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "cam"))
sys.path.insert(0, str(ROOT / "analysis"))
import params as P  # noqa: E402
import parts as PT  # noqa: E402
import viz  # noqa: E402
from thermal_report import ALARM  # noqa: E402

IMG = HERE / "img"
OUT = HERE / "out"
IMG.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)
SIZE = (960, 720)
BENCH_Z = P.Z_FLOOR                  # draw the bench chapters on the floor plane, out of the machine's way
OPEN = 110.0                         # clamp opening angle for install and removal
DROP = P.JOINT.recess_depth + 3.0    # drop that frees the centring ring from the cone flange's recess
POT_DROP = 5.0                       # the pot's drop off the adapter once the tri-clamp is off
SLIDE = (0.0, -1.0)                  # slide direction (toward the operator), checked below


def mesh(shape, tol=0.3):
    return viz.to_mesh(shape, tol)


def cut(m):
    try:
        c = m.clip_closed_surface(normal=(0, 1, 0), origin=(0, 0.01, 0))
        if c.n_points:
            return c
    except Exception:  # noqa: BLE001
        pass
    return m.clip(normal=(0, 1, 0), origin=(0, 0, 0), invert=False)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * t)


# ------------------------------------------------------------------------------------------- the parts
def b_parts():
    """B' as built: the turned adapter (stays on the cone) and the welded pot, each piece as bought and as made."""
    import cadquery as cq
    kf, b, tc3 = P.JOINT, P.B, P.TC3
    up, pot, gk, z = PT.b_adapter_profiles()
    out = {}
    R_o, R_i = z["R_o"], z["R_i"]
    fr = b["bottom_fillet"]
    arc = [(R_i - fr + fr * math.cos(math.radians(a)), z["floor"] + fr + fr * math.sin(math.radians(a)))
           for a in np.linspace(0, -90, 10)]
    out["disc"] = PT.revolve([(0, z["z_bot"]), (R_o - 0.5, z["z_bot"]), (R_o, z["z_bot"] + 0.5), (R_o, z["z_cap"]),
                              (R_i, z["z_cap"])] + arc + [(0, z["floor"])])          # the turned end cap
    parts = {n: s for n, s, c, m in PT.option_b(adapter=True)}
    for key, tag in (("puck", "puck"), ("liner", "liner"), ("tc_top", "thermocouple (top)"),
                     ("tc_bot", "thermocouple (bottom)"), ("band_top", "band clamp (top)"),
                     ("band_bot", "band clamp (bottom)")):
        out[key] = next(s for n, s in parts.items() if tag in n)
    out["upper"], out["pot"], out["gasket3"] = PT.revolve(up), PT.revolve(pot), PT.revolve(gk)
    out["vessel"] = out["pot"]
    out["clamp3"] = PT.kf_clamp(tc3, z["z_joint"])
    out["cap3"] = PT.tube(tc3.flange_od / 2, 0, z["z_fB"] + b["gasket_t"], z["z_fB"] + b["gasket_t"] + 6.0)
    out["ferB"] = PT.revolve(PT.kf_flange_profile(tc3, z["z_fB"], down=True, tube_len=b["ferrule_len"], recess=False))
    out["tube"] = PT.tube(R_o, R_i, z["z_cap"], z["z_tt"])
    ring, oring = PT.kf_centring_ring(kf, 0.0)
    out["ring"], out["oring"], out["opr"] = ring, oring, PT.kf_overpressure_ring(0.0)
    # stock as bought (the BOM's cut lengths)
    out["stock_bar_adapter"] = PT.tube(4.0 * 25.4 / 2, 0, 0, 2.5 * 25.4)
    out["stock_ferrule"] = out["ferB"]
    out["stock_tube"] = PT.tube(R_o, R_i, 0, 304.8)
    out["stock_bar_disc"] = PT.tube(3.25 * 25.4 / 2, 0, 0, 1.5 * 25.4)
    out["stock_bar_puck"] = PT.tube(3.0 * 25.4 / 2, 0, 0, 1.5 * 25.4)
    out["stock_liner"] = PT.tube(b["liner_od"] / 2, b["liner_od"] / 2 - b["liner_wall"], 0, 304.8)
    import mill_cam as MC
    out["fixture"] = MC.fixture_solid()
    out["fixture_stock"] = cq.Workplane("XY").box(MC.L + 5, MC.W, MC.STOCK_H, centered=(False, True, False)).val() \
        .translate((-2.5, 0, -MC.STOCK_H + 3.5))

    def bead(r, zz):
        return (cq.Workplane("XZ").center(r + 0.3, zz).circle(1.4)
                .revolve(360, (-(r + 0.3), 0, 0), (-(r + 0.3), 1, 0)).val())
    out["w2b"] = bead(R_o, z["z_tt"])      # the ferrule's weld end meets the tube
    out["w3"] = bead(R_o, z["z_cap"])      # the tube meets the end cap
    shield_r = P.CONE_TOP_D / 2 - 6.0
    out["shield"] = PT.tube(shield_r, 0.0, 0, 1.5)
    return out, z


def price_lines():
    """Running cost from bom/vendor-lookups.csv: the same picks and cut lengths as BOM.md (bom/make_bom.py)."""
    import csv
    picks = [("Speedy Metals", "p-2649", "4 in 316 bar", 2.5), ("OnlineMetals", "4256", "3 in x 0.065 tube", 1),
             ("Speedy Metals", "p-2646", "3-1/4 in 316 bar", 1.5), ("McMaster-Carr", "11116N864", "liner tube", 1),
             ("Speedy Metals", "p-1872", "3 in 304 bar", 1.5),
             ("A&N Corporation (ANCORP)", "4000076", "over-pressure ring", 1),
             ("Auber Instruments", "TC-K-WS", "2 x thermocouple", 2), ("Auber Instruments", "SYL-2813AC", "2-ch meter", 1)]
    rows = list(csv.DictReader(open(ROOT / "bom" / "vendor-lookups.csv")))
    out = []
    for vendor, pn, label, k in picks:
        r = next((r for r in rows if r["vendor"].startswith(vendor.split(" (")[0]) and pn in r["part_number"]), None)
        try:
            price = float(r["price_usd"]) * k if r else float("nan")
        except ValueError:
            price = float("nan")
        out.append((label, price))
    return out


# ------------------------------------------------------------------------------------------- collisions
def collision_check(pt, z):
    kf = P.JOINT
    cone = PT.cone_section()
    static = [(n, s) for n, s, c, m in cone if "flange" in n or "funnel" in n or "port" in n]
    clamp_open = PT.kf_clamp(kf, 0.0, open_deg=OPEN)
    moving = [("adapter", pt["upper"]), ("centring ring", pt["ring"]), ("over-pressure ring", pt["opr"])]
    path = []
    for zz in np.arange(-120.0, 0.01, 4.0):            # rise straight up into the flange
        path.append(("rise", 0.0, zz))
    for zz in np.arange(0.0, -DROP - 0.01, -0.5):       # drop
        path.append(("drop", 0.0, zz))
    for s in np.arange(0.0, 160.01, 10.0):              # slide toward the operator
        path.append(("slide", s, -DROP))
    results = {}
    for state, extra in (("adapter, clamp off", []),
                         ("adapter, clamp left on, open %.0f deg" % OPEN, [("KF clamp, open", clamp_open)])):
        hits = _sweep(path, moving, static + extra)
        results[state] = dict(hits=len(hits), detail=hits[:40])
    # every run: the pot (with its gasket) drops off the adapter and slides out under what stays on the cone
    pot_path = [("drop", 0.0, zz) for zz in np.arange(0.0, -POT_DROP - 0.01, -0.5)]
    pot_path += [("slide", s, -POT_DROP) for s in np.arange(0.0, 160.01, 10.0)]
    stay = static + [("adapter", pt["upper"]), ("KF clamp, closed", PT.kf_clamp(kf, 0.0)), ("centring ring", pt["ring"]),
                     ("top thermocouple", pt["tc_top"]), ("top band", pt["band_top"])]
    hits = _sweep(pot_path, [("pot", pt["pot"]), ("gasket", pt["gasket3"])], stay)
    results["pot off (every run)"] = dict(hits=len(hits), detail=hits[:40])
    gap = z["z_bot"] - P.Z_FLOOR
    res = dict(open_deg=OPEN, drop_mm=DROP, pot_drop_mm=POT_DROP, slide_dir=SLIDE, floor_gap_mm=round(gap, 1),
               positions=len(path) + len(pot_path), states=results,
               note="rise: the adapter alone (the ring is laid on its flange afterwards); drop and slide: adapter + ring + "
                    "over-pressure ring together (only when the adapter comes off, not every run). The pot (with its "
                    f"gasket) drops {POT_DROP:.0f} mm off the adapter and slides out every run, {gap:.0f} mm above the "
                    "floor. Overlaps under 1 mm3 are contact, not interference.")
    (OUT / "build_collisions.json").write_text(json.dumps(res, indent=1) + "\n")
    return res


def _sweep(path, moving, static):
    hits = []
    for phase, s, zz in path:
        dx, dy = SLIDE[0] * s, SLIDE[1] * s
        for mn, ms in moving:
            if mn != "adapter" and phase == "rise":
                continue                                # the ring is placed on the adapter's flange after it rises
            m2 = ms.translate((dx, dy, zz))
            bb = m2.BoundingBox()
            for sn, ss in static:
                b2 = ss.BoundingBox()
                if (bb.xmax < b2.xmin or b2.xmax < bb.xmin or bb.ymax < b2.ymin or b2.ymax < bb.ymin
                        or bb.zmax < b2.zmin or b2.zmax < bb.zmin):
                    continue
                v = m2.intersect(ss).Volume()
                if v > 1.0:
                    hits.append(dict(phase=phase, slide=float(s), dz=float(zz), moving=mn, static=sn, mm3=round(v, 1)))
    return hits


# ---------------------------------------------------------------------------------------------- frames
class Scene:
    def __init__(self):
        self.pt, self.z = b_parts()
        self.M = {}
        for k, s in self.pt.items():
            self.M[k] = mesh(s)
        self.cone = [(mesh(s), c) for n, s, c, m in PT.cone_section()]
        self.clamp = {}
        self.prices = price_lines()

    def clamp_mesh(self, od):
        k = int(round(od / 5.0) * 5)
        if k not in self.clamp:
            self.clamp[k] = mesh(PT.kf_clamp(P.JOINT, 0.0, open_deg=k))
        return self.clamp[k]

    def plotter(self):
        pl = pv.Plotter(off_screen=True, window_size=SIZE)
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        pl.remove_all_lights()
        pl.enable_lightkit()
        return pl


def add(pl, m, color, offset=(0, 0, 0), rot=None, section=False, opacity=1.0):
    if m is None:
        return
    mm = m.copy()
    if rot is not None:
        axis, ang, centre = rot
        mm = mm.rotate_vector(axis, ang, point=centre, inplace=False)
    mm = mm.translate(offset, inplace=False)
    if section:
        mm = cut(mm)
    pl.add_mesh(mm, color=color, smooth_shading=True, specular=0.35, specular_power=15, opacity=opacity)


def caption(pl, title, sub=""):
    import textwrap
    pl.add_text(title, position="upper_left", font_size=13, color="black")
    if sub:
        wrapped = "\n".join(textwrap.fill(line, 105) for line in sub.split("\n"))
        pl.add_text(wrapped, position=(12, 34 if "\n" in wrapped else 14), font_size=8, color=(0.2, 0.2, 0.2))


def scale_bar(pl, x, y, z, length=100.0):
    line = pv.Line((x, y, z), (x + length, y, z))
    pl.add_mesh(line, color="black", line_width=3)
    pl.add_point_labels([(x + length / 2, y, z + 6)], [f"{length:.0f} mm"], font_size=11, text_color="black",
                        shape_opacity=0.0, show_points=False, always_visible=True)


def render(n_scale=1.0):
    S = Scene()
    M, z = S.M, S.z
    frames = []
    steel, dark, hot = PT.STEEL, PT.STEEL_DK, PT.STEEL_HOT
    kf = P.JOINT
    # ---- 1. what is ordered
    layout = [("stock_bar_adapter", (0, 0, 0)), ("stock_ferrule", (115, 0, 0)), ("stock_tube", (230, 0, 0)),
              ("stock_bar_disc", (350, 0, 0)), ("stock_liner", (450, 0, 0)), ("stock_bar_puck", (560, 0, 0)),
              ("ring", (660, 0, 0)), ("opr", (660, 0, 0)), ("oring", (660, 0, 0))]
    labels = ["4 in bar", "3 in ferrule", "3 in tube", "3-1/4 bar", "2-3/4 tube", "3 in bar", "ring + OP ring"]
    total = 0.0
    n1 = int(20 * n_scale)
    for f in range(n1):
        t = f / max(n1 - 1, 1)
        k_show = int(round(t * (len(S.prices) - 1)))
        total = sum(p for _, p in S.prices[:k_show + 1] if not math.isnan(p))
        pl = S.plotter()
        for key, off in layout:
            m = M[key]
            # stand each part on the bench: shift so its lowest point sits on z = 0
            dz = -m.bounds[4]
            add(pl, m, steel if key not in ("oring",) else PT.FKM, (off[0], off[1], dz))
        for i, (lab, x) in enumerate(zip(labels, (0, 115, 230, 350, 450, 560, 660))):
            pl.add_point_labels([(x, -60, -12)], [lab], font_size=10, text_color="black", shape_opacity=0.0,
                                show_points=False, always_visible=True)
        lines = "\n".join(f"{lab:<20s} ${p:7.2f}" for lab, p in S.prices[:k_show + 1])
        pl.add_text(lines + f"\n{'running total':<20s} ${total:7.2f}", position="upper_right", font_size=8,
                    color="black", font="courier")
        scale_bar(pl, 0, -90, 0)
        caption(pl, "1  Order: bar, tube and a few catalogue parts", "prices: public catalogue, 2026-11-27 (bom/; the "
                "3 in ferrule, tri-clamp and gaskets had no public price)")
        pl.camera_position = [(340, -1150, 520), (340, 0, 80), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 2. machining: stock -> parts
    lb = M["liner"].bounds
    pairs = [("stock_bar_adapter", "upper", (-20, 0, 0), "turn: the adapter"),
             ("stock_tube", "tube", (110, 0, 0), "saw + face to %.1f" % (z["z_tt"] - z["z_cap"])),
             ("stock_bar_disc", "disc", (230, 0, 0), "turn: end cap, R6 inside"),
             ("stock_bar_puck", "puck", (340, 0, 0), "turn: catch puck"),
             ("stock_liner", "liner", (450, 0, 0), "saw + face liner to %.1f" % (lb[5] - lb[4])),
             ("fixture_stock", "fixture", (620, 0, 0), "mill: V-block fixture")]
    n2 = int(24 * n_scale)
    for f in range(n2):
        t = f / max(n2 - 1, 1)
        pl = S.plotter()
        for a, b_, off, lab in pairs:
            ma, mb = M[a], M[b_]
            dza, dzb = -ma.bounds[4], -mb.bounds[4]
            ca = (ma.bounds[0] + ma.bounds[1]) / 2, (ma.bounds[2] + ma.bounds[3]) / 2
            cb = (mb.bounds[0] + mb.bounds[1]) / 2, (mb.bounds[2] + mb.bounds[3]) / 2
            if t < 0.5:
                add(pl, ma, (0.68, 0.70, 0.74), (off[0] - ca[0], -ca[1], dza), opacity=1.0 - 0.8 * ease(t / 0.5))
            add(pl, mb, steel if b_ != "fixture" else (0.80, 0.82, 0.86), (off[0] - cb[0], -cb[1], dzb),
                opacity=ease((t - 0.3) / 0.5))
            pl.add_point_labels([(off[0], -70, -12)], [lab], font_size=9, text_color="black", shape_opacity=0.0,
                                show_points=False, always_visible=True)
        scale_bar(pl, -40, -110, 0)
        caption(pl, "2  Machine: lathe and mill programs in cam/gcode/", "all checked by stock-removal simulation"
                " (lathe) and CAMotics (mill); the adapter needs a chuck that holds 4 in bar")
        pl.camera_position = [(310, -1500, 720), (310, 0, 40), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 3. the pot: the ferrule + tube in the V-block (W2b), then the end cap upright (W3)
    import mill_cam as MC
    ax_h = MC.axis_height()
    rot = ((0, 1, 0), -90.0, (0, 0, 0))     # part axis (z) -> fixture -x
    ref = z["z_tt"] - 2.0                     # W2b 2 mm past the block's x = 0 end, the ferrule overhanging it

    def in_fixture(key, extra=(0, 0, 0)):
        return M[key], (extra[0] + ref, extra[1], ax_h + extra[2])
    n3 = int(30 * n_scale)
    for f in range(n3):
        t = f / max(n3 - 1, 1)
        pl = S.plotter()
        add(pl, M["fixture"], (0.80, 0.82, 0.86))
        lift = 120 * (1 - ease(t / 0.35))
        for key in ("ferB", "tube"):
            m, off = in_fixture(key, (0, 0, lift))
            add(pl, m, steel, off, rot=rot)
        if t > 0.45:
            m, off = in_fixture("w2b")
            add(pl, m, hot, off, rot=rot, opacity=ease((t - 0.45) / 0.3))
        sub = ("the 3 in tube in the 90 deg V, the ferrule past the block's end" if t < 0.45 else
               "tack x3, then W2b: TIG, argon back-purge, a chill ring on the ferrule's flange")
        caption(pl, "3  Weld the pot: ferrule + tube in the V-block fixture", sub)
        pl.camera_position = [(-420, -760, 520), (110, 0, 0), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # upright: the disc goes on and W3
    n3b = int(14 * n_scale)
    for f in range(n3b):
        t = f / max(n3b - 1, 1)
        pl = S.plotter()
        for key in ("ferB", "tube", "w2b"):
            add(pl, M[key], steel if not key.startswith("w") else hot, (0, 0, 0), section=True)
        add(pl, M["disc"], steel, (0, 0, -80 * (1 - ease(t / 0.5))), section=True)
        if t > 0.55:
            add(pl, M["w3"], hot, section=True, opacity=ease((t - 0.55) / 0.3))
        caption(pl, "3  The pot: the end cap on, W3 (20 mm up, clear of the R6 corner)",
                "section view; the adapter is one piece of bar, with no welds")
        pl.camera_position = [(260, -900, -80), (0, 0, -130), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 4. leak test
    n4 = int(12 * n_scale)
    for f in range(n4):
        t = f / max(n4 - 1, 1)
        pl = S.plotter()
        add(pl, M["pot"], steel, section=True)
        add(pl, M["gasket3"], PT.FKM, section=True)
        add(pl, M["cap3"], dark, (0, 0, 60 * (1 - ease(t / 0.5))), section=True)
        if t > 0.6:
            add(pl, M["clamp3"], steel, section=True)
        caption(pl, "4  The pot: hydro proof 1.2 bar, then soap at +0.3 bar",
                "3 in tri-clamp cap with a port; later the assembled cup gets a soap test with a KF blank on the adapter")
        pl.camera_position = [(260, -900, -80), (0, 0, -120), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 5. puck, liner, thermocouples
    n5 = int(18 * n_scale)
    for f in range(n5):
        t = f / max(n5 - 1, 1)
        pl = S.plotter()
        add(pl, M["vessel"], steel, section=True)
        add(pl, M["puck"], hot, (0, 0, 300 * (1 - ease(t / 0.35))), section=True)
        add(pl, M["liner"], (0.70, 0.72, 0.76), (0, 0, 320 * (1 - ease((t - 0.3) / 0.35))), section=True)
        if t > 0.65:
            for k in ("band_bot", "tc_bot"):
                add(pl, M[k], dark if "band" in k else PT.BRASS_TC, opacity=ease((t - 0.65) / 0.3))
        caption(pl, "5  Fit out the pot: puck, liner, bottom thermocouple",
                f"the puck and liner pass the pot's 72.9 mm opening; alarms {ALARM['TC_TOP']:.0f} C top, "
                f"{ALARM['TC_BOTTOM']:.0f} C bottom")
        pl.camera_position = [(260, -900, -80), (0, 0, -120), (0, 0, 1)]
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 6. shields in the cone, then the cup goes on and the clamp closes
    up_keys = ["upper", "band_top", "tc_top"]
    cup_keys = ["pot", "puck", "liner", "band_bot", "tc_bot"]
    cup_cols = {"pot": steel, "upper": steel, "puck": hot, "liner": (0.70, 0.72, 0.76), "band_top": dark,
                "band_bot": dark, "tc_top": PT.BRASS_TC, "tc_bot": PT.BRASS_TC}
    z_shield = kf.ring_thk / 2 + P.CONE_OUTLET_LEN + P.CONE_H - 4.0
    n6 = int(40 * n_scale)
    th = load_thermal()
    for f in range(n6):
        t = f / max(n6 - 1, 1)
        pl = S.plotter()
        for m, c in S.cone:
            add(pl, m, c, section=True)
        add(pl, M["shield"], (0.88, 0.88, 0.9), (0, 0, z_shield + 200 * (1 - ease(t / 0.2))), section=True)
        rise_u = -40 * (1 - ease((t - 0.2) / 0.2))          # the adapter, once
        for k in up_keys:
            add(pl, M[k], cup_cols[k], (0, 0, rise_u), section=True)
        if t > 0.4:
            add(pl, M["ring"], dark, section=True)
            add(pl, M["oring"], PT.FKM, section=True)
            add(pl, M["opr"], dark, section=True)
        away = 170.0 * (1 - ease((t - 0.42) / 0.08))     # the KF clamp is off until the ring is seated
        od = OPEN if t < 0.5 else OPEN * (1 - ease((t - 0.5) / 0.1))
        add(pl, S.clamp_mesh(od), steel, (away, 0, 0), section=True)
        rise_p = -60 * (1 - ease((t - 0.62) / 0.25))        # then the pot, every run
        if t > 0.6:
            for k in cup_keys:
                add(pl, M[k], cup_cols[k], (0, 0, rise_p), section=True)
        if t > 0.88:
            add(pl, M["gasket3"], PT.FKM, section=True)
            add(pl, M["clamp3"], steel, section=True)
        floor_plane(pl)
        sub = ("AMAZEMET's shields go in the cone's mouth (always, and more than one for copper alloys)" if t < 0.2
               else "once: KF clamp OFF, lift the adapter on, ring + O-ring + over-pressure ring, clamp finger-tight"
               if t < 0.6 else "every run: the pot goes on with a PTFE gasket and the 3 in tri-clamp; plug in its thermocouple")
        caption(pl, "6  Install under the cone", sub)
        pl.camera_position = [(420, -1100, 60), (0, -60, -110), (0, 0, 1)]
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = 250
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 7. run: the pile, coloured by the thermal FEA, with the probe readings
    n7 = int(16 * n_scale)
    pile = pile_mesh(z)
    for f in range(n7):
        t = f / max(n7 - 1, 1)
        tt = 10 ** (1 + 2.5 * t)                      # 10 s .. ~3000 s on a log clock
        pl = S.plotter()
        for m, c in S.cone:
            add(pl, m, c, section=True)
        for k in cup_keys + up_keys:
            add(pl, M[k], cup_cols[k], section=True)
        for k in ("ring", "opr"):
            add(pl, M[k], dark, section=True)
        add(pl, M["oring"], PT.FKM, section=True)
        add(pl, M["gasket3"], PT.FKM, section=True)
        add(pl, M["clamp3"], steel, section=True)
        add(pl, S.clamp_mesh(0), steel, section=True)
        Tp = np.interp(tt, th["t"], th["pile"])
        col = glow(Tp)
        add(pl, pile, col, section=True)
        floor_plane(pl)
        txt = (f"t = {tt:5.0f} s after 816 g of shot lands at 1050 C (thermal FEA case B_816_adapter)\n"
               f"pile (mean) {Tp:5.0f} C   floor {np.interp(tt, th['t'], th['bottom']):4.0f} C   "
               f"TC top {np.interp(tt, th['t'], th['tc_top']):3.0f} C   O-ring {np.interp(tt, th['t'], th['oring']):3.0f} C")
        caption(pl, "7  A bad run: the whole charge as shot", txt)
        pl.camera_position = [(420, -1100, 60), (0, -60, -110), (0, 0, 1)]
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = 250
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    # ---- 8. remove: open, drop, slide out, cap
    n8 = int(30 * n_scale)
    for f in range(n8):
        t = f / max(n8 - 1, 1)
        pl = S.plotter()
        for m, c in S.cone:
            add(pl, m, c, section=True)
        for k in up_keys:                                     # the adapter stays on the cone
            add(pl, M[k], cup_cols[k], section=True)
        for k in ("ring", "opr"):
            add(pl, M[k], dark, section=True)
        add(pl, M["oring"], PT.FKM, section=True)
        add(pl, S.clamp_mesh(0), steel, section=True)
        if t < 0.15:
            add(pl, M["clamp3"], steel, (0, 0, 0), section=True, opacity=1 - ease(t / 0.15))
        drop = -POT_DROP * ease((t - 0.15) / 0.15)
        s = 260 * ease((t - 0.3) / 0.4)
        off = (SLIDE[0] * s, SLIDE[1] * s, drop)
        for k in cup_keys:
            add(pl, M[k], cup_cols[k], off, section=True)
        add(pl, M["gasket3"], PT.FKM, off, section=True)
        if t > 0.75:
            add(pl, M["cap3"], dark, (off[0], off[1], off[2] + 60 * (1 - ease((t - 0.75) / 0.2))), section=True)
        floor_plane(pl)
        sub = ("open the 3 in tri-clamp, lower the pot a few mm, slide it out; the adapter stays on the cone"
               if t < 0.75 else "3 in cap on the pot to carry it under argon; cool below 60 C before opening")
        caption(pl, "8  Remove", sub)
        pl.camera_position = [(420, -1100, 60), (0, -60, -110), (0, 0, 1)]
        pl.camera.parallel_projection = True
        pl.camera.parallel_scale = 250
        frames.append(pl.screenshot(return_img=True))
        pl.close()
    return frames


def floor_plane(pl):
    # in front of the section plane only: a floor running on behind it would hide the pot's gap to the floor
    plane = pv.Plane(center=(0, -200, P.Z_FLOOR), direction=(0, 0, 1), i_size=520, j_size=400)
    pl.add_mesh(plane, color=(0.80, 0.81, 0.83))



def pile_mesh(z):
    b = P.B
    r = b["liner_od"] / 2 - b["liner_wall"] - 0.2
    zz = z["floor"] + 0.2 + b["puck_h"] + 0.2
    h = 816e-3 / (P.SHOT["rho"] * 0.6 * math.pi * (r * 1e-3) ** 2) * 1e3
    return viz.to_mesh(PT.tube(r, 0, zz, zz + h), 0.4)


def glow(T):
    """Rough blackbody-ish colour of hot metal by temperature (C), for the animation only."""
    stops = [(25, (0.45, 0.40, 0.38)), (450, (0.45, 0.30, 0.25)), (600, (0.55, 0.12, 0.05)), (750, (0.85, 0.20, 0.04)),
             (900, (1.0, 0.45, 0.08)), (1050, (1.0, 0.75, 0.30))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if T <= t1:
            k = (T - t0) / (t1 - t0)
            return tuple(a + max(0.0, k) * (b - a) for a, b in zip(c0, c1))
    return stops[-1][1]


def load_thermal():
    p = ROOT / "analysis" / "out" / "thermal" / "B_816_adapter" / "result.json"
    r = json.loads(p.read_text())
    s = r["series"]
    t = np.array(s["N_PILE"]["t"])
    return {"t": t, "pile": np.array(s["N_PILE"]["T"]), "bottom": np.interp(t, s["BOTTOM_CENTRE"]["t"], s["BOTTOM_CENTRE"]["T"]),
            "tc_top": np.interp(t, s["TC_TOP"]["t"], s["TC_TOP"]["T"]), "oring": np.interp(t, s["N_ORING"]["t"], s["N_ORING"]["T"])}


def main(argv):
    n_scale = float(argv[0]) if argv else 1.0
    pt, z = b_parts()
    col = collision_check(pt, z)
    print("collision check:", {k: v["hits"] for k, v in col["states"].items()}, "over", col["positions"], "positions",
          flush=True)
    frames = render(n_scale)
    small = [f[::1, ::1] for f in frames]
    imageio.mimsave(IMG / "build_b.gif", [f[::2, ::2] for f in small], duration=0.11, loop=0)
    try:
        imageio.mimsave(IMG / "build_b.mp4", small, fps=10, codec="libx264", quality=7, macro_block_size=8)
    except Exception as ex:  # noqa: BLE001
        print("mp4 skipped:", ex)
    print("frames", len(frames))


if __name__ == "__main__":
    main(sys.argv[1:])
