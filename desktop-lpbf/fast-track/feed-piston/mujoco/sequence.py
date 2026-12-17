#!/usr/bin/env python
"""FT-1's recoat mechanism in MuJoCo, today's hopper against a rising dose chamber (issue 422).

The model holds what moves in a layer: the recoater carriage on the Zaber X-LSM150B (the cord, its clamp and the
bracket; today also the hopper and its vibration motor), the bed piston (the plate on the X-VSR20A) and, in the
variant, the dose piston with its powder column. Each axis is a slide joint that plays ftctl's own trapezoid moves (control/ftctl: Motion speeds, accelerations and settle; trapezoid_time), in
the order ftctl's Supervisor.build() runs a layer:

    today:   return to the left park -> plate down one layer, settle -> vibrator pulse (and choke, Ø40) -> spread
    piston:  return behind the chamber -> plate down one layer AND dose piston up one dose, together, settle -> spread

The dose piston may rise only once the cord is back behind the chamber's back lip: if it rose with the cord over the
pocket, the dose would push into the cord, and if it rose with the cord in front of the pocket, the cord's next
stroke would start in the middle of the raised dose. The script checks this with MuJoCo's geometry distance
(mj_geomDistance) between the cord and the raised powder column, at the start position and over the pocket.

Geometry (mm; machine frame of cad/ft_model.py, powder plane z = 0) from the CAD bounding boxes of FT-1 (T3 plate,
carriage at the right park: cord x 58-61, clamp, MK-28 bracket and arm, hopper 30 x 57 x 95, X-LSM carriage) and
ftctl's parks; the chamber from layout_time.py (a 4 mm land, the pocket, a 3 mm back wall; the cord starts 1.5 mm
behind the back lip and ends 1.5 mm into the overflow slot). The parts are boxes: this is a sequencing and timing
model, not a clearance model of the carriage (cad/ft_checks.py does that for today's parts).

    python sequence.py            # out/mujoco/sequence.json, sequence.md, sequence_timeline.png
    python sequence.py --render   # + sequence_t3_piston.gif (MUJOCO_GL=egl)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FP = HERE.parent                      # feed-piston/
FT = FP.parent                        # fast-track/
OUT = FP / "out" / "mujoco"
sys.path.insert(0, str(FT / "control"))
sys.path.insert(0, str(FP))
from ftctl.config import Config  # noqa: E402
from ftctl.supervisor import trapezoid_time  # noqa: E402
import layout_time as LT  # noqa: E402

MM = 1e-3
HOST_S = LT.lt.HOST_S                 # PR 425: host overhead a layer (estimate)


# ------------------------------------------------------------------------------------------------ geometry
def bed_geom(bed, piston, L_c=30.0, df=2.0):
    """Positions along x (mm) for a bed, today or with the chamber (layout_time's rules)."""
    b = LT.BEDS[bed]
    mo = Config().for_state("FT-1", bed).motion
    g = dict(bed=bed, piston=piston, p=b["p"], x_end=b["x_end"], cord_r=LT.CORD_R, w_ch=b["w_ch"])
    if bed == "t3":
        g.update(yc=8.5, plate=(112.0, 51.0), block=(-68.0, 68.0, -37.0, 54.0), cord_y=(-20.0, 37.0),
                 hopper=(30.0, 57.0, 95.0), hop_y=(-20.8, 37.8))
    else:
        g.update(yc=0.0, plate=(39.8, 39.8), block=(-40.0, 40.0, -40.0, 40.0), cord_y=(-23.0, 23.0),
                 hopper=(20.0, 46.0, 35.0), hop_y=(-23.0, 23.0))
    park_l, park_r = b["parks"]
    if not piston:
        g.update(cord_off=b["cord_off"], x_start=park_l + b["cord_off"], parks=(park_l, park_r))
    else:
        x_c1 = -(b["p"] + LT.LAND)                 # front lip
        x_c0 = x_c1 - L_c                          # back lip
        x_start = x_c0 - LT.S_BACK
        build = "t3" if bed == "t3" else "d40_10"
        ch = LT.chamber(bed, L_c, build, df)
        g.update(L_c=L_c, x_c0=x_c0, x_c1=x_c1, x_start=x_start, delta=ch["delta_mm"], depth=ch["depth_mm"],
                 cord_off=b["cord_off"] - (6.0 if bed == "t3" else 0.0))   # T3: cord re-clamped 6 mm further back
        g["parks"] = (x_start - g["cord_off"], b["x_end"] - g["cord_off"])  # carriage (hopper-frame) coordinates
        if bed == "t3":
            block = list(g["block"])
            block[0] = x_c0 - LT.WALL
            g["block"] = tuple(block)
    g["stroke"] = g["parks"][1] - g["parks"][0]
    g["motion"] = dict(spread=mo.spread_speed, ret=mo.return_speed, acc=mo.recoater_accel, layer=mo.layer_mm,
                       step_v=mo.piston_step_speed, step_a=mo.piston_accel, settle=mo.settle_s,
                       dose_s=mo.dose_s, choke_s=mo.choke_s, dose_lead_s=mo.dose_lead_s)
    return g


def box_xml(name, lo, hi, rgba, extra=""):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    c, s = (lo + hi) / 2 * MM, np.maximum((hi - lo) / 2 * MM, 1e-6)
    return (f'<geom name="{name}" type="box" pos="{c[0]:.6f} {c[1]:.6f} {c[2]:.6f}" '
            f'size="{s[0]:.6f} {s[1]:.6f} {s[2]:.6f}" rgba="{rgba}" {extra}/>')


STEEL, ALU, DARK, POWDER, CORD, PEEK = ("0.72 0.73 0.75 1", "0.80 0.82 0.85 1", "0.25 0.27 0.30 1",
                                        "0.62 0.60 0.56 1", "0.85 0.25 0.20 1", "0.80 0.65 0.40 0.3")


def model_xml(g):
    x0b, x1b, y0b, y1b = g["block"]
    px, py = g["plate"]
    yc = g["yc"]
    pl = (-px / 2, px / 2, yc - py / 2, yc + py / 2)
    static = []
    # well block (top at z 0) around the plate bore and, with the piston, the chamber pocket
    holes = [pl]
    if g["piston"]:
        holes.append((g["x_c0"], g["x_c1"], yc - g["w_ch"] / 2, yc + g["w_ch"] / 2))
    xs = sorted({x0b, x1b, *[h[0] for h in holes], *[h[1] for h in holes]})
    ys = sorted({y0b, y1b, *[h[2] for h in holes], *[h[3] for h in holes]})
    k = 0
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes):
                continue
            static.append(box_xml(f"block{k}", (xs[i], ys[j], -40.0), (xs[i + 1], ys[j + 1], 0.0), ALU))
            k += 1
    static.append(box_xml("deck", (-181.0, -77.5, -62.7), (125.0, 167.5, -52.7), "0.55 0.57 0.60 1"))
    static.append(box_xml("stage", (-157.9, 83.5, -52.7), (117.0, 158.8, -32.0), DARK))
    if g["bed"] == "t3":
        static.append(box_xml("nozzle", (-67.5, -60.0, 0.0), (67.5, -24.0, 14.0), PEEK))
        static.append(box_xml("collector", (-73.5, 41.0, 0.0), (73.5, 61.0, 15.0), PEEK))
        static.append(box_xml("exhaust_union", (-123.0, 43.1, -3.7), (-74.5, 65.4, 20.7), STEEL))
    # bed piston
    if g["bed"] == "t3":
        bed_geom_xml = box_xml("plate", (pl[0], pl[2], -30.0), (pl[1], pl[3], 0.0), STEEL)
    else:
        bed_geom_xml = (f'<geom name="plate" type="cylinder" pos="0 {yc * MM:.6f} {-15 * MM:.6f}" '
                        f'size="{px / 2 * MM:.6f} {15 * MM:.6f}" rgba="{STEEL}"/>')
    bodies = [f'<body name="bed" pos="0 0 0"><joint name="bed_z" type="slide" axis="0 0 1" damping="5"/>'
              f'<inertial pos="0 0 -0.015" mass="0.4" diaginertia="1e-4 1e-4 1e-4"/>{bed_geom_xml}</body>']
    if g["piston"]:
        c0, c1, w = g["x_c0"] + 0.2, g["x_c1"] - 0.2, g["w_ch"] / 2 - 0.2
        col = box_xml("powder", (c0, yc - w, -g["depth"] + 5.0), (c1, yc + w, 0.0), POWDER)
        head = box_xml("dose_head", (c0, yc - w, -g["depth"] - 5.0), (c1, yc + w, -g["depth"] + 5.0), STEEL)
        bodies.append(f'<body name="dose" pos="0 0 0"><joint name="dose_z" type="slide" axis="0 0 1" damping="5"/>'
                      f'<inertial pos="0 0 -0.03" mass="0.4" diaginertia="1e-4 1e-4 1e-4"/>{head}{col}</body>')
    # carriage, in the hopper frame h (ftctl's park coordinates): the cord at h + cord_off
    co = g["cord_off"]
    y0c, y1c = g["cord_y"]
    car = [box_xml("xlsm_carriage", (-23.0, 84.0, -48.9), (26.8, 128.0, -31.7), DARK),
           box_xml("bracket", (-20.0, 110.0, -31.7), (20.0, 124.0, 95.0), "0.72 0.73 0.75 0.25"),
           f'<geom name="cord" type="capsule" fromto="{co * MM:.6f} {y0c * MM:.6f} {(1.5 + 0.01) * MM:.6f} '
           f'{co * MM:.6f} {y1c * MM:.6f} {(1.5 + 0.01) * MM:.6f}" size="{1.5 * MM:.6f}" rgba="{CORD}"/>',
           box_xml("clamp", (co - 2.0, y0c, 3.2), (co + 2.0, y1c, 42.0 if not g["piston"] else 95.0),
                   "0.72 0.73 0.75 0.45")]
    if not g["piston"]:
        hx, hy, hz = g["hopper"]
        car.append(box_xml("hopper", (-hx / 2, g["hop_y"][0], 1.0), (hx / 2, g["hop_y"][1], hz), STEEL))
        car.append(box_xml("arm", (-20.0, g["hop_y"][1], hz - 14.0), (20.0, 124.0, hz), STEEL))
        car.append(box_xml("vib_motor", (-10.0, 39.0, hz + 2.7), (10.0, 76.0, hz + 19.4), DARK))
    else:
        car.append(box_xml("arm", (co - 2.0, y0c, 81.0), (20.0, 124.0, 95.0), "0.72 0.73 0.75 0.25"))
    bodies.append(f'<body name="carriage" pos="0 0 0"><joint name="car_x" type="slide" axis="1 0 0" damping="20"/>'
                  f'<inertial pos="0 0.08 0" mass="0.6" diaginertia="1e-3 1e-3 1e-3"/>{"".join(car)}</body>')
    return f"""<mujoco model="ft1_recoat_{g['bed']}_{'piston' if g['piston'] else 'hopper'}">
  <option timestep="0.0005" gravity="0 0 -9.81"><flag contact="disable"/></option>
  <asset><texture name="sky" type="skybox" builtin="gradient" rgb1="1 1 1" rgb2="0.86 0.88 0.91" width="64" height="64"/></asset>
  <visual><global offwidth="960" offheight="540"/><quality shadowsize="2048"/>
    <headlight ambient="0.45 0.45 0.45" diffuse="0.5 0.5 0.5"/></visual>
  <worldbody>
    <light pos="0 -0.25 0.45" dir="0 0.4 -1" diffuse="0.6 0.6 0.6"/>
    {''.join(static)}
    {''.join(bodies)}
  </worldbody>
</mujoco>"""


# ------------------------------------------------------------------------------------------------ motion
def trap_profile(d, v, a):
    """A trapezoid (or triangle) move of length d: returns (T, s(t)) with ftctl's trapezoid_time as the duration."""
    d = abs(d)
    if d == 0:
        return 0.0, lambda t: 0.0
    if d >= v * v / a:
        t1 = v / a
        T = d / v + v / a

        def s(t):
            t = min(max(t, 0.0), T)
            if t < t1:
                return 0.5 * a * t * t
            if t < T - t1:
                return 0.5 * a * t1 * t1 + v * (t - t1)
            return d - 0.5 * a * (T - t) ** 2
    else:
        t1 = math.sqrt(d / a)
        T = 2 * t1

        def s(t):
            t = min(max(t, 0.0), T)
            return 0.5 * a * t * t if t < t1 else d - 0.5 * a * (T - t) ** 2
    assert abs(T - trapezoid_time(d, v, a)) < 1e-9, (T, trapezoid_time(d, v, a))
    return T, s


def layer_plan(g):
    """The layer as a list of segments: (name, t0, t1, {axis: (from, to, v, a)}) in ftctl's order."""
    m = g["motion"]
    pl, pr = g["parks"]
    segs, t = [], 0.0

    def add(name, dur, moves=None, note=""):
        nonlocal t
        segs.append(dict(name=name, t0=t, t1=t + dur, moves=moves or {}, note=note))
        t += dur

    T, _ = trap_profile(pr - pl, m["ret"], m["acc"])
    add("return", T, {"car": (pr, pl, m["ret"], m["acc"])})
    Tb, _ = trap_profile(m["layer"], m["step_v"], m["step_a"])
    if g["piston"]:
        Td, _ = trap_profile(g["delta"], m["step_v"], m["step_a"])
        add("plate down + dose up", max(Tb, Td), {"bed": (0.0, -m["layer"], m["step_v"], m["step_a"]),
                                                   "dose": (0.0, g["delta"], m["step_v"], m["step_a"])})
    else:
        add("plate down", Tb, {"bed": (0.0, -m["layer"], m["step_v"], m["step_a"])})
    add("settle", m["settle"])
    if not g["piston"]:
        parked = m["choke_s"] is not None and m["dose_s"] is not None
        lead = (m["dose_s"] + m["choke_s"]) if parked else m["dose_lead_s"]
        add("vibrator pulse + choke" if parked else "vibrator lead", lead,
            note=f"vibrator on {m['dose_s']} s")
    T, _ = trap_profile(pr - pl, m["spread"], m["acc"])
    add("spread", T, {"car": (pl, pr, m["spread"], m["acc"])})
    add("host", HOST_S)
    return segs


def setpoints(g, segs, t):
    """Axis setpoints (mm) at time t: the carriage starts at the right park, the pistons at 0."""
    sp = dict(car=g["parks"][1], bed=0.0, dose=0.0)
    for s in segs:
        for ax, (a0, a1, v, a) in s["moves"].items():
            if t <= s["t0"]:
                continue
            T, f = trap_profile(a1 - a0, v, a)
            frac = f(t - s["t0"]) / abs(a1 - a0) if a1 != a0 else 1.0
            sp[ax] = a0 + (a1 - a0) * frac
    return sp


def simulate(g, render=None, fps=20):
    """Plays the layer: every axis follows its planned trapezoid exactly (kinematic playback: the Zaber
    controllers' own servo error is not modeled), the geometry is MuJoCo's, and frames are rendered offscreen."""
    import mujoco
    m = mujoco.MjModel.from_xml_string(model_xml(g))
    d = mujoco.MjData(m)
    segs = layer_plan(g)
    T = segs[-1]["t1"]
    jid = {ax: m.joint(n).qposadr[0] for ax, n in (("car", "car_x"), ("bed", "bed_z"), ("dose", "dose_z"))
           if (n != "dose_z" or g["piston"])}
    log, frames = [], []
    renderer = cam = None
    if render:
        renderer = mujoco.Renderer(m, 540, 960)
        cam = mujoco.MjvCamera()
        cam.lookat[:] = [(-40 if g["bed"] == "t3" else -15) * MM, 10 * MM, 0.0]
        cam.distance, cam.azimuth, cam.elevation = 0.30, 90.0, -42.0
    for t in np.arange(0.0, T + 0.2, 0.002):
        sp = setpoints(g, segs, t)
        for ax in jid:
            d.qpos[jid[ax]] = sp[ax] * MM
        d.time = t
        mujoco.mj_forward(m, d)
        log.append(dict(t=round(float(t), 4), **{ax: round(sp[ax], 5) for ax in jid}))
        if renderer is not None and abs(t * fps - round(t * fps)) < 1e-6:
            renderer.update_scene(d, camera=cam)
            phase = next((x["name"] for x in segs if x["t0"] <= t < x["t1"]), "done")
            frames.append((renderer.render().copy(), f"t = {t:4.2f} s   {phase}"))
    return dict(segs=segs, T=T, log=log, frames=frames)


def interlock_check(g):
    """Cord against the raised dose (mj_geomDistance): at the start position, and if the piston rose with the cord
    over the pocket's middle or just in front of it."""
    import mujoco
    m = mujoco.MjModel.from_xml_string(model_xml(g))
    d = mujoco.MjData(m)
    cord, powder = m.geom("cord").id, m.geom("powder").id
    jc, jd = m.joint("car_x").qposadr[0], m.joint("dose_z").qposadr[0]
    out = {}
    fromto = np.zeros(6)
    for name, x_cord in (("cord at the start, 1.5 mm behind the back lip", g["x_start"]),
                         ("cord over the pocket's middle", (g["x_c0"] + g["x_c1"]) / 2),
                         ("cord 1 mm in front of the front lip", g["x_c1"] + 1.0)):
        d.qpos[jc] = (x_cord - g["cord_off"]) * MM
        d.qpos[jd] = g["delta"] * MM
        mujoco.mj_forward(m, d)
        dist = mujoco.mj_geomDistance(m, d, cord, powder, 0.01, fromto) / MM
        out[name] = round(dist, 3)
    return out


# ------------------------------------------------------------------------------------------------ outputs
def timeline_png(results, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    BLUE, ORANGE = "#257de0", "#f47230"
    TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
    for ax, bed, title in ((axes[0], "t3", "T3 plate (112 x 51): today's hopper against a 30 mm chamber"),
                           (axes[1], "d40", "Ø40 bed: today's hopper (parked dose) against a 30 mm chamber")):
        rows = [("hopper", results[f"{bed}_hopper"], ORANGE), ("dose chamber", results[f"{bed}_piston"], BLUE)]
        for k, (lab, r, col) in enumerate(rows):
            y = 1 - k
            for s in r["segs"]:
                w = s["t1"] - s["t0"]
                if w <= 0:
                    continue
                shade = {"return": 0.45, "spread": 1.0, "host": 0.18}.get(s["name"], 0.7)
                ax.barh(y, w, left=s["t0"], height=0.62, color=col, alpha=shade, edgecolor="white", linewidth=2)
                if w > 0.45:
                    ax.text(s["t0"] + w / 2, y, s["name"].replace("plate down + dose up", "steps"),
                            ha="center", va="center", fontsize=8, color=TXT)
            ax.text(r["T"] + 0.08, y, f"{r['T']:.2f} s", va="center", fontsize=9, color=TXT)
        ax.set_yticks([1, 0], ["hopper", "dose chamber"], color=TXT)
        ax.set_title(title, loc="left", fontsize=10, color=TXT)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for sp_ in ("top", "right", "left"):
            ax.spines[sp_].set_visible(False)
        ax.tick_params(colors=TXT2)
    axes[1].set_xlabel("time in the recoat, s (MuJoCo on ftctl's moves; scan and dwell not shown)", color=TXT2)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def gif(frames, path, fps=20):
    from PIL import Image, ImageDraw
    ims = []
    for f, cap in frames[::2]:
        im = Image.fromarray(f)
        dr = ImageDraw.Draw(im)
        dr.text((16, 12), "FT-1 T3 with a 30 mm dose chamber (MuJoCo, ftctl's moves): " + cap, fill=(25, 25, 25))
        dr.text((16, 30), "return behind the chamber, plate down 30 um and dose up 219 um together, settle, spread",
                fill=(102, 102, 102))
        ims.append(im.convert("P", palette=Image.ADAPTIVE, colors=128))
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=int(2000 / fps), loop=0, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    res, summary = {}, {}
    for bed in ("t3", "d40"):
        for piston in (False, True):
            g = bed_geom(bed, piston)
            key = f"{bed}_{'piston' if piston else 'hopper'}"
            r = simulate(g, render=(args.render and key == "t3_piston"))
            res[key] = r
            s = dict(bed=bed, feed="dose chamber" if piston else "hopper", stroke_mm=round(g["stroke"], 1),
                     recoat_s=round(r["T"], 3), segments={x["name"]: round(x["t1"] - x["t0"], 3) for x in r["segs"]},
                     carriage_range=[round(p, 2) for p in g["parks"]])
            if piston:
                s.update(chamber_mm=[g["L_c"], g["w_ch"]], delta_mm=round(g["delta"], 4), depth_mm=round(g["depth"], 1),
                         cord_vs_raised_dose_mm=interlock_check(g))
            summary[key] = s
            if args.render and key == "t3_piston" and r["frames"]:
                gif(r["frames"], OUT / "sequence_t3_piston.gif")
    # the analytic recoat (layout_time.py, which adds the two piston steps in series) for comparison
    for bed in ("t3", "d40"):
        summary[f"{bed}_piston"]["recoat_s_minus_hopper"] = round(summary[f"{bed}_piston"]["recoat_s"]
                                                                  - summary[f"{bed}_hopper"]["recoat_s"], 3)
    (OUT / "sequence.json").write_text(json.dumps(summary, indent=1))
    timeline_png(res, OUT / "sequence_timeline.png")
    L = ["# FT-1's recoat in MuJoCo: today's hopper against a dose chamber", "",
         "Written by `mujoco/sequence.py`: each axis a slide joint playing ftctl's trapezoid moves "
         "(Motion: return 104 mm/s, spread 40 mm/s, 1000 mm/s2; pistons 5 mm/s, 200 mm/s2, 0.10 s settle), in "
         "Supervisor.build()'s order. Chamber 30 mm along the stroke, dose factor 2 (layout_time.py).", "",
         "| Bed | Feed | Stroke (mm) | Return | Steps | Settle | Dose | Spread | Host | Recoat (s) |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, s in summary.items():
        sg = s["segments"]
        steps = sg.get("plate down + dose up", sg.get("plate down", 0.0))
        dose = sg.get("vibrator pulse + choke", sg.get("vibrator lead", 0.0))
        L.append(f"| {s['bed']} | {s['feed']} | {s['stroke_mm']} | {sg['return']:.2f} | {steps:.3f} | {sg['settle']:.2f} | "
                 f"{dose:.2f} | {sg['spread']:.2f} | {sg['host']:.2f} | **{s['recoat_s']:.2f}** |")
    L += ["", "Cord against the raised dose (MuJoCo mj_geomDistance; negative = the dose would push into the cord):", ""]
    for bed in ("t3", "d40"):
        s = summary[f"{bed}_piston"]
        L.append(f"- {bed}, dose {s['delta_mm']:.3f} mm: " + "; ".join(f"{k}: {v:+.2f} mm"
                                                                       for k, v in s["cord_vs_raised_dose_mm"].items()))
    (OUT / "sequence.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
