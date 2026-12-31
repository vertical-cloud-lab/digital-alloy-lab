#!/usr/bin/env python3
"""A chiller on a series loop: the laser, then the scan head, then the beam dump (Sterling's follow-up of Dec 19, PR 294).

    python series.py      -> out/series.json and series.md (the tables between the BEGIN/END markers)

cooling.py sizes the building loop (L10w, now on the later list), which feeds the three loads in parallel from a
manifold at 11.5 L/min and 2 bar. A chiller on the room's 120 V / 20 A circuit feeds them in series instead: one line,
one flow, the laser first because it has the tightest inlet window (IPG: 21-25 C, 1.5-3.5 bar). This file takes the
loads and hoses from cooling.py, adds the Kentek dump bought on Dec 18, computes the line's pressure drop against flow,
and finds where each candidate's pump curve meets it.

Every pressure drop marked "estimate" is one: IPG, SCANLAB and Kentek don't publish one for these units. The
commissioning check is a gauge at the laser's inlet and the loop's own flowmeter (L9's Gems FT-110).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import cooling as C

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
T_LOOP = 22.0  # C, the set point (cooling.py LOOP_SET_C)

D38 = 0.0095    # 3/8 in. ID hose (Parker Push-Lok 801-6, L9's hose; cooling.py BRANCH_HOSE)
D6MM = 0.004    # 6 mm OD tube, 4 mm ID: the head's WATER push-ins take a 6 mm tube (cad/vendor/laser-optics/lo_parts.py)
D10MM = 0.0065  # 10 mm OD tube, 6.5 mm ID (estimate): the Kentek's water tubes

# One line, in the order the water meets it. kind "device": dp_bar at q_ref L/min, scaled with the square of flow;
# kind "hose": Darcy-Weisbach (cooling.pipe_dp) over length_m, plus k velocity heads for barbs, bends and tees.
LINE = [
    dict(key="supply", name="Hose, chiller to the laser: 3/8 in. ID, 2.5 m", kind="hose", d=D38, length_m=2.5, k=4.0,
         basis="estimate: the bench's layout, two barbs and two bends"),
    dict(key="laser", name="Laser, IPG YLR-400-SM-EOS (L1)", kind="device", dp_bar=C.DEVICES["ylr400smeos"]["dp_est"],
         q_ref=3.5, basis="estimate (cooling.py DEVICES): IPG publishes 1.5-3.5 bar at the inlet and 3.5 L/min, "
                          "not the unit's own drop"),
    dict(key="laser_head", name="Hose, laser to the scan head: 3/8 in. ID, 2.0 m", kind="hose", d=D38, length_m=2.0,
         k=4.0, basis="estimate"),
    dict(key="head_tubes", name="The head's 6 mm tubes into its WATER push-ins, 2 x 0.3 m", kind="hose", d=D6MM,
         length_m=0.6, k=4.0, basis="estimate: Ø6 tube (the CAD), the push-in elbows and the step down from 3/8 in."),
    dict(key="head", name="Scan head, SCANLAB hurrySCAN 25 (L3)", kind="device",
         dp_bar=C.DEVICES["hurryscan25"]["dp_est"], q_ref=5.0,
         basis="SCANLAB's datasheet: 'typical water requirements 5 l/min at dp < 0.1 bar'"),
    dict(key="head_dump", name="Hose, head to the box's glands and the dump: 3/8 in. ID, 2.0 m, with a tee", kind="hose",
         d=D38, length_m=2.0, k=5.5, basis="estimate: the thermocouple tee, a 126HBL-6-4 barb, bends"),
    dict(key="dump_tubes", name="The Kentek's 10 mm tubes and push-to-connects (MS10M-14N-B), 2 x 0.4 m", kind="hose",
         d=D10MM, length_m=0.8, k=4.0, basis="estimate: the tube's ID isn't published; 6.5 mm assumed"),
    dict(key="dump", name="Beam dump, Kentek TRAP-IT ABD-2CNP (L9)", kind="device", dp_bar=0.3, q_ref=2.83,
         basis="estimate: Kentek publishes the flow (3/4 gpm for 201-500 W) and 50 psi at most, not the drop"),
    dict(key="meter", name="Flowmeter, Gems FT-110 173931, and the outlet tee", kind="device", dp_bar=0.3, q_ref=5.0,
         basis="estimate: a 0.5-5 L/min turbine meter near the top of its range"),
    dict(key="return", name="Hose, back to the chiller: 3/8 in. ID, 3.0 m", kind="hose", d=D38, length_m=3.0, k=4.0,
         basis="estimate"),
]

LASER_P = (1.5, 3.5)   # bar at the laser's inlet (IPG)
DUMP_P_MAX = 50 / 14.504  # 50 psi (Kentek)
RELIEF_BAR = 3.1       # the chiller's bypass or a relief valve, under IPG's 3.5 bar (cooling.py's secondary relief)
Q_MIN = 3.5            # L/min: IPG's flow
Q_DESIGN = 4.0         # L/min: IPG's 3.5 with margin; the Kentek wants 2.8 L/min at 201-500 W, the head 5 "typical"
# The head's two Ø6 mm push-ins are the line's bottleneck at 4 L/min. A 3/8 in. needle valve across the head (a
# bypass) lets the head take about 1.2 L/min, which carries its 60-190 W with a 1-2.3 K rise, and the rest go round it.
HEAD_BYPASS_LPM = 1.2


def element_dp(e, q):
    if e["kind"] == "device":
        return e["dp_bar"] * (q / e["q_ref"]) ** 2
    dp, _ = C.pipe_dp(q, e["d"], e["length_m"], T_LOOP, e["k"])
    return dp / 1e5


def loop(q, high=1.0, bypass=False):
    """Pressure drop of the whole line at q L/min, in bar. high scales the estimated devices (the laser, the dump, the
    meter) for a pessimistic case. bypass: a needle valve across the head, set so the head takes HEAD_BYPASS_LPM."""
    parts = []
    for e in LINE:
        qe = min(q, HEAD_BYPASS_LPM) if bypass and e["key"] in ("head_tubes", "head") else q
        dp = element_dp(e, qe) * (high if e["kind"] == "device" and e["key"] != "head" else 1.0)
        parts.append((e["key"], dp))
    total = sum(dp for _, dp in parts)
    supply = parts[0][1]
    laser_in = total - supply
    # the dump's inlet: what is downstream of it, plus its own drop
    keys = [k for k, _ in parts]
    i = keys.index("dump_tubes")
    dump_in = sum(dp for _, dp in parts[i:])
    return dict(q=q, total=total, laser_in=laser_in, dump_in=dump_in, parts=dict(parts))


def interp(curve, q):
    """Pump pressure (bar) at q L/min from (L/min, bar) points; 0 past the last point."""
    pts = sorted(curve)
    if q <= pts[0][0]:
        return pts[0][1]
    for (q0, p0), (q1, p1) in zip(pts, pts[1:]):
        if q0 <= q <= q1:
            return p0 + (p1 - p0) * (q - q0) / (q1 - q0)
    return 0.0


def operating_point(curve, high=1.0, bypass=False):
    """Where the pump's curve meets the line's: the flow at which pump pressure = line drop."""
    lo, hi = 0.0, max(q for q, _ in curve)
    if interp(curve, 0.01) <= loop(0.01, high, bypass)["total"]:
        return None
    for _ in range(60):
        mid = (lo + hi) / 2
        if interp(curve, mid) > loop(mid, high, bypass)["total"]:
            lo = mid
        else:
            hi = mid
    r = loop(lo, high, bypass)
    r["pump_bar"] = interp(curve, lo)
    return r


# Candidates, filled from the Dec 19 search (reads in CANDIDATE notes). curve: (L/min, bar) points of the pump as
# published, or as read from a published curve (marked).
# A positive-displacement or turbine pump behind a relief valve holds the relief's pressure at any flow it can make, so
# its curve here is flat at the setting. Search of Dec 19, 00:27-00:41 UTC (pages and snippets as marked).
RELIEF_FLAT = lambda bar, q_max: [(0.0, bar), (q_max, bar), (q_max + 0.01, 0.0)]
CANDIDATES: list[dict] = [
    dict(key="cw5300dh_procon", name="**CW-5300DH + Procon booster** (relief set to 3.1 bar)",
         curve=RELIEF_FLAT(RELIEF_BAR, 8.8),
         volts="110-120 V", amps="10.2 + 5.0 = 15.2 A at most", capacity_W="2,130-2,400 (TEYU)",
         usd="about 2,000 ($1,731) with fittings and freight", stock="US stock (Boss Laser, Dec 18; GovETS, Electric Motor "
         "Warehouse, Dec 19)", note="Procon 113A140F31BA 250: 9.0 L/min at 3.45 bar, 8.9 at 6.89 bar (catalog); "
         "the Aquatrol 55B-50 relief returns the rest to the chiller"),
    dict(key="tsc16_t1", name="Thermo Scientific TSC16-AS-T1-B (T1 turbine, its relief set to 3.1 bar)",
         curve=RELIEF_FLAT(RELIEF_BAR, 12.5), volts="100/115 V", amps="not published", capacity_W="1,550 at 20 C",
         usd="by quote", stock="no stock text", note="T1: 12.5 L/min at 4.14 bar (Thermo); 1,550 W is thin"),
    dict(key="mcm3531k15", name="McMaster 3531K15 / Koolant Koolers JHI-500-M (4 gpm at 50 psi)",
         curve=RELIEF_FLAT(3.45, 15.1), volts="120 V", amps="15.5 A", capacity_W="1,260 at 18 C water, 35 C room",
         usd="not readable", stock="not readable", note="its 3.45 bar sits at IPG's 3.5 bar maximum: add a relief"),
    dict(key="cw5300di", name="TEYU CW-5300DI alone (I pump: 25 m, 16 L/min)", curve=[(0.0, 2.45), (16.0, 0.0)],
         volts="110 V", amps="10.7 A", capacity_W="2,130-2,400", usd="1,499 (US stock listing)",
         stock="'Arrival in 4-6 weeks' (Sign-In Global)", note="curve: straight from shut-off to free flow (estimate)"),
    dict(key="cw5300dh", name="CW-5200 or CW-5300DH alone (H pump: 12 m, 13 L/min)", curve=[(0.0, 1.18), (13.0, 0.0)],
         volts="110 V", amps="8.9-10.2 A", capacity_W="1,430-2,400", usd="530-747 (Dec 18)", stock="US stock",
         note="curve: straight from shut-off to free flow (estimate)"),
    dict(key="cwfl500dn", name="TEYU CWFL-500DN (110 V; 45 m pump)", curve=[(0.0, 4.4), (10.0, 3.0), (20.0, 0.0)],
         volts="110 V", amps="8.8-25.1 A: over the 16 A limit", capacity_W="1,800-2,450", usd="by quote; no US seller found",
         stock="none found", note="curve: estimate from 45 m and its 2 + 8 L/min rated flows; needs a 30 A circuit"),
]


def run():
    res = dict(line=[{k: v for k, v in e.items()} for e in LINE], design_lpm=Q_DESIGN, min_lpm=Q_MIN,
               laser_p=LASER_P, dump_p_max=round(DUMP_P_MAX, 2), relief_bar=RELIEF_BAR)
    res["curve"] = []
    for q in (2.0, 2.83, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0):
        a, b, c_, d_ = loop(q), loop(q, high=1.5), loop(q, bypass=True), loop(q, high=1.5, bypass=True)
        res["curve"].append(dict(lpm=q, line_bar=round(a["total"], 2), line_bar_high=round(b["total"], 2),
                                 laser_in_bar=round(a["laser_in"], 2), laser_in_bar_high=round(b["laser_in"], 2),
                                 dump_in_bar=round(a["dump_in"], 2),
                                 bypass_bar=round(c_["total"], 2), bypass_bar_high=round(d_["total"], 2),
                                 bypass_laser_in_bar=round(c_["laser_in"], 2),
                                 parts={k: round(v, 3) for k, v in a["parts"].items()},
                                 parts_bypass={k: round(v, 3) for k, v in c_["parts"].items()}))
    res["candidates"] = []
    for c in CANDIDATES:
        op, op_hi = operating_point(c["curve"]), operating_point(c["curve"], high=1.5)
        bp, bp_hi = operating_point(c["curve"], bypass=True), operating_point(c["curve"], high=1.5, bypass=True)
        f = lambda r, k: None if r is None else round(r[k], 2)
        res["candidates"].append(dict(
            key=c["key"], name=c["name"], pump_at_design_bar=round(interp(c["curve"], Q_DESIGN), 2),
            line_at_design_bar=round(loop(Q_DESIGN)["total"], 2),
            bypass_at_design_bar=round(loop(Q_DESIGN, bypass=True)["total"], 2),
            lpm=f(op, "q"), laser_in_bar=f(op, "laser_in"), lpm_high=f(op_hi, "q"),
            lpm_bypass=f(bp, "q"), laser_in_bar_bypass=f(bp, "laser_in"), lpm_bypass_high=f(bp_hi, "q"),
            laser_in_bypass_high=f(bp_hi, "laser_in"),
            meets=bool(bp and bp["q"] >= Q_DESIGN and LASER_P[0] <= bp["laser_in"] <= LASER_P[1]),
            meets_high=bool(bp_hi and round(bp_hi["q"], 1) >= Q_MIN),
            **{k: c[k] for k in c if k not in ("curve", "key", "name")}))
    OUT.mkdir(exist_ok=True)
    (OUT / "series.json").write_text(json.dumps(res, indent=1) + "\n")
    write_md(res)
    return res


def md_curve(res):
    L = ["| flow, L/min | line as drawn, bar | as drawn, drops 1.5 x | with the head's bypass, bar | bypass, drops 1.5 x | "
         "laser's inlet, as drawn / bypass, bar | dump's inlet, bar |",
         "|---:|---:|---:|---:|---:|---:|---:|"]
    for r in res["curve"]:
        L.append(f"| {r['lpm']:g} | {r['line_bar']:.2f} | {r['line_bar_high']:.2f} | {r['bypass_bar']:.2f} | "
                 f"{r['bypass_bar_high']:.2f} | {r['laser_in_bar']:.2f} / {r['bypass_laser_in_bar']:.2f} | "
                 f"{r['dump_in_bar']:.2f} |")
    return "\n".join(L)


def md_parts(res):
    at = next(r for r in res["curve"] if r["lpm"] == Q_DESIGN)
    L = [f"| element | drop at {Q_DESIGN:g} L/min, bar | with the head's bypass, bar | basis |", "|---|---:|---:|---|"]
    for e in LINE:
        L.append(f"| {e['name']} | {at['parts'][e['key']]:.2f} | {at['parts_bypass'][e['key']]:.2f} | {e['basis']} |")
    L.append(f"| **the whole line** | **{at['line_bar']:.2f}** | **{at['bypass_bar']:.2f}** | |")
    return "\n".join(L)


def md_candidates(res):
    n = lambda x: "none" if x is None else f"{x:.1f}"
    L = [f"| chiller (and pump) | pump at {Q_DESIGN:g} L/min, bar | as drawn: runs at, L/min | with the head's bypass: "
         "runs at, L/min (laser's inlet, bar) | bypass, drops 1.5 x: runs at, L/min | meets the line? |",
         "|---|---:|---:|---:|---:|---|"]
    for c in res["candidates"]:
        L.append(f"| {c['name']} | {c['pump_at_design_bar']:.2f} | {n(c['lpm'])} | {n(c['lpm_bypass'])} "
                 f"({n(c['laser_in_bar_bypass'])}) | {n(c['lpm_bypass_high'])} | "
                 f"{'yes' if c['meets'] else 'no'}{'' if c['meets_high'] else '; under 3.5 L/min if the drops run high'} |")
    return "\n".join(L)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- BEGIN {name} -->\n)(.*?)(<!-- END {name} -->)", re.S)
    return pat.sub(lambda m: m.group(1) + body.rstrip() + "\n" + m.group(3), text) if pat.search(text) else text


def write_md(res):
    p = HERE / "series.md"
    if not p.exists():
        return
    t = p.read_text()
    t = replace_block(t, "curve", md_curve(res))
    t = replace_block(t, "parts", md_parts(res))
    t = replace_block(t, "candidates", md_candidates(res))
    p.write_text(t)


if __name__ == "__main__":
    r = run()
    for row in r["curve"]:
        print(row["lpm"], row["line_bar"], row["line_bar_high"], row["laser_in_bar"], row["dump_in_bar"])
    for c in r["candidates"]:
        print(c["name"], c["pump_at_design_bar"], c["lpm"], c["laser_in_bar"], c["lpm_high"], c["meets"])
