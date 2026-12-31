#!/usr/bin/env python3
"""FT-1's chiller loop, settled for the Dec 19 review (shop/rubber-duck-dec18.md section 5).

    python layouts.py      -> out/layouts.json and out/layouts.md

Four ways to plumb the laser, the scan head and the beam dump, each against the candidate chillers' pumps, with the
laser's own pressure drop swept (IPG publishes a pressure window at the laser, 1.5-3.5 bar, and a minimum flow,
3.5 L/min, but not the unit's drop):

  P   parallel, as cooling.py sizes the building loop: laser 4.5 + head 5 + dump 2 = 11.5 L/min at a 2 bar manifold
  S1  series: laser, then head, then dump (series.md, the plan of Dec 19)
  S2  series: head, then laser; the dump on its own supply (the review comment of Dec 19, 00:25-00:50 UTC)
  R   the laser alone on the chiller's line; the head on a needle-valved branch at 1 L/min; the dump on its own supply
      (tap water through a regulator to the drain); a back-pressure valve after the laser, so that the gauge at the
      laser's inlet reads at least 1.5 bar whatever the laser's own drop turns out to be (needed only on a chiller's
      own pump: behind the booster the inlet sits at 2.0-2.3 bar with the valve open)

The laser's inlet pressure is read on a gauge at the laser's INPUT fitting. IPG's 1.5 bar minimum is taken there.

Labels: vendor (a maker's sheet or page), repo (another repo script's value), estimate (no source; a judgment),
model (computed here). Standard library plus cooling.py (pipe_dp and water properties), as series.py does.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import cooling as C

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
T = 22.0                      # C, the set point (repo: cooling.py LOOP_SET_C; IPG's typical 22 C)

# ---- what each load needs ---------------------------------------------------------------------------------------
Q_MIN = 3.5                   # L/min at the laser (vendor: IPG YLR-500-WC sheet G22-15681 rev 05, "Water Flow 3.5 Min")
P_IN = (1.5, 3.5)             # bar gauge at the laser (vendor: same sheet, "Water Pressure 1.5 Min, 3.5 Max")
Q_TARGET = 4.0                # L/min: IPG's 3.5 with about 15 % margin (estimate)
LASER_DP = [0.6, 0.9, 1.2, 1.5, 2.0]   # bar across the laser at 3.5 L/min, swept (estimate; none published).
# 1.2 is cooling.py's dp_est. 1.5 is the most IPG's own window allows: an inlet at its 1.5 bar minimum, returning to
# an open tank, must still pass the 3.5 L/min minimum (inference from the sheet). 2.0 breaks that and is kept as the
# pessimistic case, since the YLR-400-SM-EOS has no sheet of its own.
HEAD_Q = 1.0                  # L/min on the head's branch in R (estimate: 60-190 W -> 0.9-2.7 K rise at 1 L/min)
HEAD_TUBE_ID = {"6 mm tube (4 mm bore)": 0.004, "8 mm tube (6 mm bore)": 0.006}
# The head's WATER push-ins were scaled from the listing photos to about +-1.5 mm (repo: cad/vendor/laser-optics/
# lo_parts.py draws Ø6 tubes). SCANLAB's "5 l/min at dp < 0.1 bar" fits an 8 mm or larger connection better.
DUMP_Q = 2.84                 # L/min (vendor, as series.py records it: Kentek 3/4 gpm for 201-500 W)
DUMP_P_MAX = 50 / 14.504      # bar (vendor: Kentek, 50 psi)

D38 = 0.0095                  # 3/8 in. ID Push-Lok (repo: cooling.py BRANCH_HOSE)
D10 = 0.0065                  # the Kentek's 10 mm OD tube, 6.5 mm bore (repo estimate in series.py)


def hose(q, d, length, k):
    """bar across a hose or tube at q L/min (Darcy-Weisbach, Haaland; k velocity heads of barbs and bends)."""
    return C.pipe_dp(q, d, length, T, k)[0] / 1e5 if q > 0 else 0.0


def sq(q, dp_ref, q_ref):
    return dp_ref * (q / q_ref) ** 2


def cv(q, cv_gpm):
    """bar across a valve or strainer of flow coefficient Cv (gpm at 1 psi)."""
    return (q / 3.785 / cv_gpm) ** 2 / 14.504


# Elements, bar at q L/min. Every number below is an estimate unless labeled.
E = dict(
    supply=lambda q: hose(q, D38, 2.5, 4.0),            # chiller to the loads, 2.5 m, two barbs, two bends (repo)
    strainer=lambda q: cv(q, 2.5),                      # 3/8 in. Y-strainer, 100 mesh, half clogged (Cv 2.5)
    switch=lambda q: sq(q, 0.10, 3.8),                  # piston flow switch near its set point
    laser=None,                                         # swept
    hose_lh=lambda q: hose(q, D38, 2.0, 4.0),           # laser to head (S1) or head to laser (S2)
    head=lambda q: sq(q, 0.10, 5.0),                    # vendor: SCANLAB "5 l/min at dp < 0.1 bar"
    hose_hd=lambda q: hose(q, D38, 2.0, 5.5),           # head to the box's glands and the dump, with a tee (repo)
    dump_tubes=lambda q: hose(q, D10, 0.8, 4.0),        # the Kentek's 10 mm tubes and push-ins (repo)
    dump=lambda q: sq(q, 0.30, 2.83),                   # Kentek's drop (repo estimate; not published)
    meter=lambda q: sq(q, 0.30, 5.0),                   # Gems FT-110 turbine meter near the top of its range (repo)
    ret=lambda q: hose(q, D38, 3.0, 4.0),               # back to the chiller, 3 m (repo)
)


def head_tubes(q, d):
    return hose(q, d, 0.6, 4.0)                         # 2 x 0.3 m into the head's push-ins (repo)


def laser(q, dp35):
    return sq(q, dp35, 3.5)


# ---- the layouts: for a laser flow q, (pressure the source must make, the laser's inlet pressure, source flow) ------
def s1(q, dp35, d_head, bypass=False):
    """series.md's line; bypass=True: a needle valve across the head takes all but 1.2 L/min round it."""
    qh = min(q, 1.2) if bypass else q
    after = (E["hose_lh"](q) + head_tubes(qh, d_head) + E["head"](qh) + E["hose_hd"](q) + E["dump_tubes"](q)
             + E["dump"](q) + E["meter"](q) + E["ret"](q))
    p_in = laser(q, dp35) + after
    return E["supply"](q) + E["strainer"](q) + E["switch"](q) + p_in, p_in, q


def s2(q, dp35, d_head):
    """head first, then the laser; a back-pressure valve after the laser if its inlet would read under 1.5 bar."""
    p_in = max(P_IN[0], laser(q, dp35) + E["ret"](q))
    up = E["supply"](q) + E["strainer"](q) + E["switch"](q) + head_tubes(q, d_head) + E["head"](q) + E["hose_lh"](q)
    return up + p_in, p_in, q


def r(q, dp35, d_head=None, q_head=HEAD_Q):
    """the laser alone on the line; the head's branch (q_head, set by its needle valve) tees off after the strainer
    and rejoins the return; a back-pressure valve after the laser holds its inlet at 1.5 bar or more."""
    qs = q + q_head
    p_in = max(P_IN[0], laser(q, dp35) + E["ret"](qs))
    return E["supply"](qs) + E["strainer"](qs) + E["switch"](q) + p_in, p_in, qs


def p_parallel():
    """cooling.py's parallel loop moved onto a chiller: what the source has to make (2.0 bar at the manifold)."""
    qs = 4.5 + 5.0 + 2.0
    return dict(source_lpm=qs, source_bar=round(2.0 + E["supply"](qs) + E["strainer"](qs), 2))


# ---- the sources: pressure (bar) at the chiller's outlet against source flow (L/min) ------------------------------
def straight(p0, qmax):
    return lambda q: max(0.0, p0 * (1 - q / qmax))


def parabola(p0, qmax):
    return lambda q: max(0.0, p0 * (1 - (q / qmax) ** 2))


def relief(p_crack, q_pump, rise=0.10):
    """a positive-displacement pump behind a relief valve: the relief cracks at p_crack and rises by `rise` (a
    fraction) at full bypass (estimate: small direct-acting reliefs rise 10-25 % from cracking to full flow)."""
    return lambda q: 0.0 if q > q_pump else p_crack * (1 + rise * (q_pump - q) / q_pump)


SOURCES = {
    # TEYU publishes the pumps' shut-off lift and maximum flow, not a curve (vendor: CW-5300 spec table and manual, as
    # series.py records them: H 12 m and 13 L/min, I 25 m and 16 L/min). The two shapes bracket the real curve: a
    # straight line for a peripheral (vortex) pump, a parabola for a centrifugal one (estimate).
    "CW-5300DI alone (I pump), straight line": straight(2.45, 16.0),
    "CW-5300DI alone (I pump), parabola": parabola(2.45, 16.0),
    # TEYU's current table gives the I pump 0.09 kW, 2.5 bar and a "rated flow" of 10 L/min (vendor, read Dec 19 02:16
    # UTC); a seller's copy calls the 10 L/min "Maximum Flow". Read that way, the line ends at 10 L/min (pessimistic).
    "CW-5300DI alone (I pump), straight line to 10 L/min": straight(2.5, 10.0),
    "CW-5200, CW-5300 or CW-6000 with the H pump alone, straight line": straight(1.18, 13.0),
    # The booster of series.md: Procon 113A140F31BA, 9.0 L/min at 3.45 bar (vendor: Procon catalog via series.md).
    # Any TEYU unit's pump feeds the booster's suction; the booster sets the pressure. series.md's relief: 3.1 bar.
    "TEYU chiller + Procon booster, relief cracking at 3.1 bar": relief(3.1, 8.8),
    "TEYU chiller + Procon booster, relief cracking at 2.4 bar": relief(2.4, 8.8),
    # A used ThermoFlex 1400 with the P1 (positive-displacement) pump: 60 psig (vendor via cooling.py), its bypass set
    # down to 2.4 bar; 8 L/min (repo: cooling.py's CHILLERS row).
    "ThermoFlex 1400 P1, bypass set to 2.4 bar": relief(2.4, 8.0),
}


def max_flow(layout, src, dp35, **kw):
    """The largest laser flow at which the source still makes what the layout needs (with the laser's inlet at 1.5 bar
    or more). Returns (laser L/min, laser inlet bar, source bar), or zeros if none."""
    lo, hi = 0.0, 12.0
    ok = lambda q: src(layout(q, dp35, **kw)[2]) >= layout(q, dp35, **kw)[0]
    if not ok(0.05):
        return 0.0, 0.0, 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    need, p_in, qs = layout(lo, dp35, **kw)
    return lo, p_in, src(qs)


def natural_inlet(layout, src, dp35, **kw):
    """With the back-pressure valve wide open: the flow, and the inlet pressure the laser's own drop gives."""
    def need_open(q):
        if layout is r:
            qs = q + kw.get("q_head", HEAD_Q)
            p_in = laser(q, dp35) + E["ret"](qs)
            return E["supply"](qs) + E["strainer"](qs) + E["switch"](q) + p_in, p_in, qs
        p_in = laser(q, dp35) + E["ret"](q)
        up = (E["supply"](q) + E["strainer"](q) + E["switch"](q) + head_tubes(q, kw["d_head"]) + E["head"](q)
              + E["hose_lh"](q))
        return up + p_in, p_in, q
    lo, hi = 0.0, 14.0
    for _ in range(60):
        mid = (lo + hi) / 2
        n, p_in, qs = need_open(mid)
        lo, hi = (mid, hi) if src(qs) >= n else (lo, mid)
    return lo, need_open(lo)[1]


def requirement(layout, dp35, q, **kw):
    need, p_in, qs = layout(q, dp35, **kw)
    return dict(source_lpm=round(qs, 2), source_bar=round(need, 2), laser_inlet_bar=round(p_in, 2),
                over_max=p_in > P_IN[1])


def dump_on_tap():
    """The dump on tap water to the drain: regulator -> ball valve -> FT-110 -> tee -> dump -> tee -> drain hose."""
    q = DUMP_Q
    parts = dict(hose_in=hose(q, D38, 3.0, 6.0), meter=E["meter"](q), dump_tubes=E["dump_tubes"](q), dump=E["dump"](q),
                 hose_out=hose(q, D38, 3.0, 4.0))
    total = sum(parts.values())
    w = C.water(12.0)                                   # winter tap water, about 12 C (estimate)
    mcp = q / 60e3 * w["rho"] * w["cp"]
    return dict(lpm=q, parts_bar={k: round(v, 3) for k, v in parts.items()}, total_bar=round(total, 2),
                total_bar_x1_5=round(1.5 * total, 2), regulator_set_bar=1.4, kentek_max_bar=round(DUMP_P_MAX, 2),
                rise_K_at_400W=round(400 / mcp, 2), rise_K_at_255W=round(255 / mcp, 2),
                liters_per_10_min=round(q * 10, 0))


def run():
    res = dict(inputs=dict(q_min=Q_MIN, p_in=P_IN, q_target=Q_TARGET, laser_dp_sweep=LASER_DP, head_q=HEAD_Q,
                           head_tube_id_m=HEAD_TUBE_ID, dump_q=DUMP_Q, set_point_C=T))
    res["parallel"] = p_parallel()
    res["parallel"]["sources_at_11_5"] = {k: round(s(11.5), 2) for k, s in SOURCES.items()}
    q = Q_TARGET
    res["drops_at_4"] = {k: round(f(q), 3) for k, f in E.items() if f}
    res["drops_at_4"].update({f"head tubes, {k}": round(head_tubes(q, d), 3) for k, d in HEAD_TUBE_ID.items()})
    res["drops_at_1"] = {f"head tubes, {k}": round(head_tubes(1.0, d), 3) for k, d in HEAD_TUBE_ID.items()}
    res["drops_at_1"]["head"] = round(E["head"](1.0), 3)
    lays = [("S1 laser-head-dump", s1, d, dict(d_head=d)) for d in HEAD_TUBE_ID.values()]
    lays += [("S1 with the head's bypass", s1, d, dict(d_head=d, bypass=True)) for d in HEAD_TUBE_ID.values()]
    lays += [("S2 head-laser, dump apart", s2, d, dict(d_head=d)) for d in HEAD_TUBE_ID.values()]
    lays += [("R laser alone, head on a 1 L/min branch, dump apart", r, None, {})]
    name_d = {v: k for k, v in HEAD_TUBE_ID.items()}
    res["need"] = []
    for name, fn, d, kw in lays:
        for dp in LASER_DP:
            res["need"].append(dict(layout=name, head=name_d.get(d, "any"), laser_dp35=dp,
                                    at_3_5=requirement(fn, dp, 3.5, **kw), at_4_0=requirement(fn, dp, 4.0, **kw)))
    res["run"] = []
    for sname, src in SOURCES.items():
        for name, fn, d, kw in lays:
            for dp in LASER_DP:
                qq, p_in, ps = max_flow(fn, src, dp, **kw)
                row = dict(source=sname, layout=name, head=name_d.get(d, "any"), laser_dp35=dp, laser_lpm=round(qq, 2),
                           laser_inlet_bar=round(p_in, 2), source_bar=round(ps, 2),
                           meets=qq >= Q_MIN and P_IN[0] <= p_in <= P_IN[1] + 1e-9,
                           meets_target=qq >= Q_TARGET and P_IN[0] <= p_in <= P_IN[1] + 1e-9)
                if fn in (r, s2):
                    qn, pn = natural_inlet(fn, src, dp, **kw)
                    row.update(valve_open_lpm=round(qn, 2), valve_open_inlet_bar=round(pn, 2),
                               needs_back_pressure=pn < P_IN[0])
                res["run"].append(row)
    # the I pump with the dump teed onto the chiller as well (head closed during the check): can it hold the laser?
    res["dump_on_chiller"] = []
    for sname in ("CW-5300DI alone (I pump), straight line", "CW-5300DI alone (I pump), parabola"):
        for dp in LASER_DP:
            qq, p_in, ps = max_flow(r, SOURCES[sname], dp, q_head=DUMP_Q)
            res["dump_on_chiller"].append(dict(source=sname + " (head's branch closed)", laser_dp35=dp,
                                               laser_lpm=round(qq, 2),
                                               laser_inlet_bar=round(p_in, 2), meets=qq >= Q_MIN))
    # the dump teed onto the booster's line as a third branch during power checks (head still on): can the laser hold?
    for sname in ("TEYU chiller + Procon booster, relief cracking at 2.4 bar",):
        for dp in LASER_DP:
            qq, p_in, ps = max_flow(r, SOURCES[sname], dp, q_head=HEAD_Q + DUMP_Q)
            res["dump_on_chiller"].append(dict(source=sname + " (head on as well)", laser_dp35=dp, laser_lpm=round(qq, 2),
                                               laser_inlet_bar=round(p_in, 2), meets=qq >= Q_MIN))
    # the relief's rise: the laser's inlet if its line is blocked (dead-headed: all the booster's flow through the relief)
    res["deadhead_bar"] = {f"crack {c:g} bar, rise {int(100 * k)} %": round(c * (1 + k), 2)
                           for c in (2.4, 3.1) for k in (0.10, 0.20)}
    res["dump_on_tap"] = dump_on_tap()
    OUT.mkdir(exist_ok=True)
    (OUT / "layouts.json").write_text(json.dumps(res, indent=1) + "\n")
    (OUT / "layouts.md").write_text(md(res))
    return res


def md(res):
    L = ["# FT-1's chiller loop: four layouts against the candidate pumps (generated by `layouts.py`)", "",
         "Every pressure is bar gauge; the laser's inlet is read on a gauge at its INPUT fitting. The laser's own drop "
         "is swept (estimate), with 1.5 bar at 3.5 L/min the most IPG's window allows (inference). Pump curves: TEYU's "
         "published shut-off lift and maximum flow, joined by a straight line or a parabola (estimate).", ""]
    p = res["parallel"]
    L += [f"**P, cooling.py's parallel loop on a chiller:** the source must make {p['source_lpm']:g} L/min at about "
          f"{p['source_bar']:.2f} bar (model). At {p['source_lpm']:g} L/min the candidates make: " +
          "; ".join(f"{k} {v:.2f} bar" for k, v in p["sources_at_11_5"].items()) + ".", ""]
    L += ["## Drops at 4 L/min (model from estimated geometry)", "", "| element | bar |", "|---|---:|"]
    L += [f"| {k} | {v:.3f} |" for k, v in res["drops_at_4"].items()]
    L += ["", "At the head's 1 L/min branch: " + "; ".join(f"{k} {v:.3f} bar" for k, v in res["drops_at_1"].items())
          + ".", ""]
    L += ["## What the source must make (bar at the chiller's outlet) for 3.5 and 4.0 L/min through the laser", "",
          "| layout | head's tubes | laser's drop at 3.5 L/min | 3.5 L/min: source bar / laser inlet | "
          "4.0 L/min: source bar / laser inlet |", "|---|---|---:|---:|---:|"]
    for n in res["need"]:
        a, b = n["at_3_5"], n["at_4_0"]
        f = lambda x: f"{x['source_bar']:.2f} / {x['laser_inlet_bar']:.2f}" + (" (over 3.5)" if x["over_max"] else "")
        L.append(f"| {n['layout']} | {n['head']} | {n['laser_dp35']:g} | {f(a)} | {f(b)} |")
    L += ["", "## Where each source runs the laser: L/min at the laser @ bar at its inlet (x: under 3.5 L/min)", ""]
    dps = res["inputs"]["laser_dp_sweep"]
    L += ["| source | layout | head's tubes | " + " | ".join(f"drop {d:g}" for d in dps) + " |",
          "|---|---|---|" + "---:|" * len(dps)]
    rows = {}
    for x in res["run"]:
        rows.setdefault((x["source"], x["layout"], x["head"]), []).append(x)
    for (s, lay, h), xs in rows.items():
        cells = [f"{x['laser_lpm']:.1f} @ {x['laser_inlet_bar']:.1f}" + ("" if x["meets"] else " x") for x in xs]
        L.append(f"| {s} | {lay} | {h} | " + " | ".join(cells) + " |")
    L += ["", "In R and S2 a back-pressure valve after the laser raises its inlet to 1.5 bar when the laser's own drop "
          "is lower; the flows above are with the valve set that way. With the valve wide open, R runs at "
          "(L/min at the laser @ bar at its inlet; b: the valve is needed to reach 1.5 bar):", "",
          "| source | " + " | ".join(f"drop {d:g}" for d in dps) + " |", "|---|" + "---:|" * len(dps)]
    for s in SOURCES:
        xs = [x for x in res["run"] if x["source"] == s and x["layout"].startswith("R")]
        L.append(f"| {s} | " + " | ".join(f"{x['valve_open_lpm']:.1f} @ {x['valve_open_inlet_bar']:.2f}"
                                           + (" b" if x["needs_back_pressure"] else "") for x in xs) + " |")
    L += [""]
    L += ["## The dump teed onto the chiller as well, during power checks", "",
          "| pump curve | laser's drop | laser L/min @ inlet bar |", "|---|---:|---:|"]
    L += [f"| {x['source']} | {x['laser_dp35']:g} | {x['laser_lpm']:.1f} @ {x['laser_inlet_bar']:.2f}"
          + ("" if x["meets"] else " x") + " |" for x in res["dump_on_chiller"]]
    L += ["", "Dead-headed (the laser's line blocked, all the booster's 8.8 L/min through the relief): " +
          "; ".join(f"{k}: {v:.2f} bar at the laser" for k, v in res["deadhead_bar"].items()) + ".", ""]
    t = res["dump_on_tap"]
    L += ["", "## The dump on tap water to the drain", "",
          f"At {t['lpm']:g} L/min: " + ", ".join(f"{k} {v:.3f}" for k, v in t["parts_bar"].items()) +
          f" bar; total {t['total_bar']:.2f} bar ({t['total_bar_x1_5']:.2f} with the estimates 1.5 x). An adjustable "
          f"regulator set to {t['regulator_set_bar']:g} bar (20 psi) covers it, and a blocked drain then puts at most "
          f"that on the Kentek, under its {t['kentek_max_bar']:.2f} bar. 400 W warms the water {t['rise_K_at_400W']:.2f} K (255 W: "
          f"{t['rise_K_at_255W']:.2f} K); a 10 min check uses about {t['liters_per_10_min']:g} L.", ""]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    res = run()
    print((OUT / "layouts.md").read_text())
