#!/usr/bin/env python3
"""Heat-source Pareto front for CuDED-1 (issue 522).

Reads this folder's options.csv, the fast track's melt-pool fusion powers and its cooling and safety rows, and the
design's power-budget model (custom-ded/design/power_budget.py, imported and not changed). For every heat source it
finds the cheapest CB 154 circuit scenario that carries it with the rest of CuDED-1 ("strict": every load at its
maximum; "managed": the heater held at its hold power while the source is on), adds the cooling, buck-boost and safety
kit the source forces, and scores four objectives:

  cost    expected $: source + circuit + buck-boost + safety kit (min). Cooling is not counted: CuDED-1's BOM
          already has the building-water loop (W01-W07, F01) for the head, so a water-cooled source adds load to it
          (gated at the fast track's 5.6 kW C-PHX capacity) and an air-cooled one puts its loss into the room
  lead    expected weeks to first power-on: the longer of the source's lead and the circuit's (min)
  margin  NAB pad (thick) on a 400 C plate: source power / fusion power at 10 mm/s (max)
  risk    1 - product of risk multipliers (min)

Gates: the source feeds the atomizer's powder; a Class 1 kit (lasers) or the arc kit; it fits a CB 154 scenario; a
water-cooled source's heat plus the head's fits the building-water loop.
Objectives are rounded before the dominance test ($500, 0.5 week, 0.05 margin, 0.01 risk).

Writes out/front.csv (every source), out/front.png, out/power_gate.csv (every source x scenario x heater mode) and
out/margin_sensitivity.csv (which sources make NAB and CuNi pads and walls at margins 1.0-1.5). Deterministic.
Usage: python3 front.py [--min-margin 1.1] [--max-risk 0.2]
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DED = HERE.parents[2]                                   # custom-ded/
OUT = HERE / "out"
sys.path.insert(0, str(DED / "design"))
import power_budget as pb                               # noqa: E402  (the design's model, read only)

# ---- the scenarios: power_budget.py's, plus a 50 A variant of (b') this study adds --------------------------------
SCEN = {s["key"]: s for s in pb.SCEN}
SCEN["b50"] = dict(key="b50", label="(b50) new 208 V 50 A two-pole circuit", v=208, breaker=50, kind="1ph", note="")
# scenario -> facility row that pays for it (options.csv); (b) 30 A, (b'') and (c'') have no priced row and are
# reported in power_gate.csv only
SCEN_ROW = {"a208": "FW-1PA35", "b40": "FW-NEW208", "b50": "FW-NEW208-50", "c30i": "FW-ATOMPANEL"}
SCEN_208 = {"a208", "b30", "b40", "b50", "b3ph"}        # 208 V supplies: a 220-240 V source may need the buck-boost
GATE_SCEN = ["a208", "b30", "b40", "b50", "b3ph", "c30", "c30i", "c45"]
V_SAG = 208 * 0.95                                      # 208 V less a 5 % sag (estimate): below a 220 V -10 % floor
HEAD_W = 1000.0                                         # cladding head, nozzle and window cooling on the loop (estimate)
LOOP_CAP_W = 5600.0                                     # the fast track's C-PHX capacity (building-water loop)

# ---- risk multipliers (fast-track pareto.py values where it has one; the rest are this study's estimates) -----------
RISK = dict(
    ir_cu=0.97,          # IR on Cu alloys, no back-reflection rating (fast track)
    ir_cu_protected=0.99,  # anti-HR option or a spare source on the shelf (fast track's anti-HR value)
    blue_green=0.98,     # blue or green (fast track)
    single_source=0.90,  # blue/green from one or two makers (fast track)
    quote_only=0.95,     # no public price (estimate)
    entity_list=0.90,    # maker on the BIS Entity List: export-control review, service returns, carriers (estimate)
    used=0.92,           # used source (fast track)
    input_unread=0.97,   # wall draw not read or two sources disagree (estimate)
    dc_supply=0.97,      # a DC supply the lab must buy and wire (estimate)
    new_circuit=0.92,    # a new circuit (fast track)
    atom_panel=0.90,     # the interlocked atomizer panel (fast track)
    near_limit=0.95,     # within 10 % of 1PA-3,5's limit (fast track)
    managed=0.97,        # fits only with the heater managed (estimate)
)


def num(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def load_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def fusion_table():
    mp = {}
    for r in load_rows(DED / "fast-track" / "inputs" / "meltpool_fusion_power.csv"):
        mp[(r["alloy"], r["source"], int(float(r["T0_C"])))] = (float(r["P_fusion_thick"]), float(r["P_fusion_wall"]))
    return mp


def compat(s):
    d = {}
    for part in (s or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def supply_floor_v(fm):
    """Lowest supply voltage the source's data sheet allows, or None when it is not stated."""
    s = str(fm.get("supply_v", ""))
    if "187-242" in s:
        return 187.0
    if "198-242" in s or "+/-10" in s:
        return 198.0
    if "200-240" in s:
        return 200.0
    return None


def source_va(row, fm, cp):
    """VA the source draws at its maximum (power factor 0.95 with PFC, as power_budget.py)."""
    if fm.get("kind") == "arc":
        if "i1eff_208_a" in fm:                         # welder: nameplate I1eff, NEC 630.11, as fast-track pareto.py
            return float(fm["i1eff_208_a"]) * 208 / 1.25, "I1eff x 208 V / 1.25 (fast-track rule)"
        return fm.get("p_max_w", 0) / 0.8 / 0.9, "p_max / 0.8 / 0.9 (estimate)"
    return num(row["wall_kw"]) * 1000 / 0.95, "wall_kw / 0.95"


def fits(scen, va, phases, mode):
    """Does the source (VA) fit the scenario with the rest of CuDED-1? Uses power_budget.check for single-phase loads;
    a three-phase source is split evenly over the three phases."""
    if phases == 1:
        r = pb.check(scen, {"wall": va * 0.95}, mode)
        return r["fits"], r["worst_a"], r["limit_a"]
    other = {}
    for ld in pb.LOADS:
        w = ld["max_w"]
        if mode == "managed" and ld.get("managed"):
            w = ld["typ_w"] * 1.15
        other[ld["key"]] = w / ld["pf"]
    heater = other.pop("heater")
    rest = sum(other.values())
    if scen["kind"] == "3ph_ln":
        ph = va / 3 / scen["v"]
        legs = (ph, ph + heater / scen["v"], ph + rest / scen["v"])
        lim = scen["per_phase_a"]
        return max(legs) <= lim, max(legs), lim
    return False, float("nan"), float("nan")            # the 400 V three-phase sources here do not run on 208 V


def risk_of(row, fm, cp, scen_key, mode):
    m = 1.0
    why = []
    status = row["status"].lower()
    kind = fm.get("kind")
    route = cp.get("route", "")
    if kind == "laser" and route == "ir":
        if fm.get("anti_hr") or fm.get("spare"):
            m *= RISK["ir_cu_protected"]
            why.append("IR, protected or spare")
        else:
            m *= RISK["ir_cu"]
            why.append("IR back reflection")
    if route in ("blue", "green"):
        m *= RISK["blue_green"] * RISK["single_source"]
        why.append("blue/green, one or two makers")
    if "quote only" in status:
        m *= RISK["quote_only"]
        why.append("quote only")
    if fm.get("entity_list"):
        m *= RISK["entity_list"]
        why.append("maker on the Entity List")
    if fm.get("used"):
        m *= RISK["used"]
        why.append("used")
    if "estimate (input)" in status or fm.get("wall_w_typ_manual") or (kind == "laser" and not fm.get("wall_w_max")):
        m *= RISK["input_unread"]
        why.append("wall draw unread or disputed")
    if "VDC" in str(fm.get("supply_v", "")):
        m *= RISK["dc_supply"]
        why.append("DC supply bought apart")
    if scen_key in ("b40", "b50"):
        m *= RISK["new_circuit"]
        why.append("new circuit")
    elif scen_key == "c30i":
        m *= RISK["atom_panel"]
        why.append("atomizer panel")
    if mode == "managed":
        m *= RISK["managed"]
        why.append("heater managed")
    return 1 - m, "; ".join(why)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--min-margin", type=float, default=1.1, help="NAB-pad margin the pick must reach (default 1.1)")
    ap.add_argument("--max-risk", type=float, default=0.20, help="risk the pick may carry (default 0.20)")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)

    rows = load_rows(HERE / "options.csv")
    byid = {r["option_id"]: r for r in rows}
    ft = {r["option_id"]: r for r in load_rows(DED / "fast-track" / "options.csv")}
    mp = fusion_table()

    def cost3(r):
        return num(r["cost_low"]), num(r["cost_expected"]), num(r["cost_high"])

    def lead3(r):
        return num(r["lead_weeks_low"]), num(r["lead_weeks_expected"]), num(r["lead_weeks_high"])

    gate_rows, front_rows = [], []
    for r in rows:
        if r["area"] != "heat_source":
            continue
        fm = json.loads(r["function_metrics"] or "{}")
        cp = compat(r["compat"])
        phases = int(cp.get("phases", "1"))
        kind = fm.get("kind")
        laser = kind == "laser"
        powder = "powder" in cp.get("feed", "")
        va, va_rule = source_va(r, fm, cp)
        floor = supply_floor_v(fm)
        needs_bb = laser and (floor is None or floor > V_SAG)
        # every scenario x heater mode, for the power-gate table
        feas = []
        for key in GATE_SCEN:
            sc = SCEN[key]
            for mode in ("strict", "managed"):
                if phases == 3 and key in SCEN_208:
                    ok, amps, lim = False, float("nan"), float("nan")
                else:
                    ok, amps, lim = fits(sc, va, phases, mode)
                gate_rows.append(dict(option_id=r["option_id"], scenario=key, heater=mode, source_kva=round(va / 1000, 2),
                                      worst_amps=None if math.isnan(amps) else round(amps, 1),
                                      limit_amps=None if math.isnan(lim) else round(lim, 1), fits=ok,
                                      priced_by=SCEN_ROW.get(key, "")))
                if ok and key in SCEN_ROW:
                    feas.append((key, mode))
        # the circuit option: the cheapest priced scenario that fits (strict before managed on a tie)
        best = None
        for key, mode in feas:
            fw = byid[SCEN_ROW[key]]
            c = cost3(fw)
            bb = (0.0, 0.0, 0.0)
            if needs_bb and key in SCEN_208:
                bb = cost3(byid["X-BUCKBOOST"])
            total = c[1] + bb[1]
            rk, _ = risk_of(r, fm, cp, key, mode)
            cand = (total, mode != "strict", rk, key, mode, c, bb)
            if best is None or cand[:3] < best[:3]:
                best = cand
        # safety kit the source forces (fast-track rows); cooling as heat on the loop or into the room
        safety = ["S-LASER"] if laser else ["S-ARC"]
        if cp.get("route") in ("blue", "green"):
            safety.append("X-EYEWEAR-VIS")
        ex = [sum(num(ft[i][k]) for i in safety) for k in ("cost_low", "cost_expected", "cost_high")]
        wall_w = num(r["wall_kw"]) * 1000
        loss_w = float(fm.get("cooling_w", max(wall_w - float(fm.get("p_max_w", 0)), 0)))
        water = cp.get("cool") == "water"
        loop_w = (loss_w + HEAD_W) if water else HEAD_W
        src = cost3(r)
        # margins
        melt = fm.get("melt_source", "IR1070")
        ef = float(fm.get("eff_factor", 1.0))
        pmax = float(fm.get("p_max_w", 0))
        thick400, wall400 = mp[("NAB", melt, 400)]
        margin = pmax / (thick400 * ef) if pmax else 0.0
        gates = []
        if not powder:
            gates.append("wire only: cannot feed the atomizer's powder")
        if best is None:
            gates.append("fits no priced CB 154 scenario")
        if water and loop_w > LOOP_CAP_W:
            gates.append(f"loop heat {loop_w / 1000:.1f} kW over the {LOOP_CAP_W / 1000:.1f} kW loop: needs a chiller")
        rec = dict(option_id=r["option_id"], label=r["label"], family=("IR fiber" if cp.get("route") == "ir" else
                                                                          "blue or green" if laser else "arc"),
                   p_max_w=pmax, wall_kw=r["wall_kw"], source_kva=round(va / 1000, 2), va_rule=va_rule,
                   supply_floor_v=floor, buck_boost=bool(best and best[6][1] > 0),
                   circuit=(f"{best[3]} {best[4]}" if best else ""), circuit_row=(SCEN_ROW[best[3]] if best else ""),
                   cooling=("building-water loop" if water else "air (loss into the room)" if laser else "torch loop"),
                   loop_heat_kw=round(loop_w / 1000, 2), room_heat_kw=(0.0 if water or not laser else
                                                                     round(loss_w / 1000, 2)),
                   safety_rows="+".join(safety), source_lead_weeks=lead3(r)[1],
                   source_cost_expected=src[1],
                   cost_low=round(src[0] + (best[5][0] + best[6][0] if best else 0) + ex[0]),
                   cost_expected=round(src[1] + (best[0] if best else 0) + ex[1]),
                   cost_high=round(src[2] + (best[5][2] + best[6][2] if best else 0) + ex[2]),
                   lead_weeks=max(lead3(r)[1], lead3(byid[SCEN_ROW[best[3]]])[1] if best else 0),
                   margin_nab_pad_400=round(margin, 3),
                   margin_nab_wall_25=round(pmax / (mp[("NAB", melt, 25)][1] * ef), 3) if pmax else 0.0,
                   risk=round(best[2] if best else risk_of(r, fm, cp, "", "strict")[0], 3),
                   risk_why=(risk_of(r, fm, cp, best[3], best[4])[1] if best else ""),
                   gate_pass=not gates, gate_fail="; ".join(gates), status=r["status"])
        front_rows.append(rec)

    # ---- Pareto front over the gated survivors (rounded objectives) --------------------------------------------------
    def key(o):
        return (round(o["cost_expected"] / 500) * 500, round(o["lead_weeks"] * 2) / 2,
                -round(o["margin_nab_pad_400"] * 20) / 20, round(o["risk"], 2))

    alive = [o for o in front_rows if o["gate_pass"]]
    for o in front_rows:
        o["on_front"] = False
    for o in alive:
        ko = key(o)
        dominated = any(all(a <= b for a, b in zip(key(p), ko)) and key(p) != ko for p in alive if p is not o)
        o["on_front"] = not dominated
    picks = [o for o in alive if o["on_front"] and o["margin_nab_pad_400"] >= args.min_margin
             and o["risk"] <= args.max_risk]
    picks.sort(key=lambda o: (o["cost_expected"], o["risk"], o["lead_weeks"]))
    for o in front_rows:
        o["pick_rank"] = (picks.index(o) + 1) if o in picks else ""

    cols = ["option_id", "family", "label", "p_max_w", "wall_kw", "source_kva", "supply_floor_v", "circuit",
            "circuit_row", "buck_boost", "cooling", "loop_heat_kw", "room_heat_kw", "safety_rows",
            "source_cost_expected", "cost_low", "cost_expected", "cost_high", "source_lead_weeks", "lead_weeks",
            "margin_nab_pad_400", "margin_nab_wall_25", "risk",
            "risk_why", "gate_pass", "gate_fail", "on_front", "pick_rank", "va_rule", "status"]
    front_rows.sort(key=lambda o: (not o["gate_pass"], not o["on_front"], o["cost_expected"]))
    with open(OUT / "front.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(front_rows)
    with open(OUT / "power_gate.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(gate_rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(gate_rows)

    # ---- margin sensitivity: which sources make each pad and wall at margins 1.0-1.5 --------------------------------
    sens = []
    for o in front_rows:
        r = byid[o["option_id"]]
        fm = json.loads(r["function_metrics"] or "{}")
        melt = fm.get("melt_source", "IR1070")
        ef = float(fm.get("eff_factor", 1.0))
        pmax = float(fm.get("p_max_w", 0))
        for alloy in ("NAB", "CuNi90", "CuNi70"):
            for t0 in (25, 400):
                thick, wall = mp[(alloy, melt, t0)]
                for geom, p in (("pad", thick), ("wall", wall)):
                    m = pmax / (p * ef) if pmax else 0.0
                    sens.append(dict(option_id=o["option_id"], p_max_w=pmax, alloy=alloy, plate_c=t0, geometry=geom,
                                     fusion_w=p, margin=round(m, 3), at_1_0=m >= 1.0, at_1_1=m >= 1.1,
                                     at_1_3=m >= 1.3, at_1_5=m >= 1.5))
    with open(OUT / "margin_sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(sens)

    plot(front_rows, args.min_margin)
    print(f"{len(front_rows)} sources, {len(alive)} pass the gates, {sum(o['on_front'] for o in front_rows)} on the "
          f"front; pick: {picks[0]['option_id'] if picks else 'none'}")
    for o in front_rows:
        if o["on_front"]:
            print(f"  {o['option_id']:14s} ${o['cost_expected']:>8,.0f}  {o['lead_weeks']:>4} wk  "
                  f"margin {o['margin_nab_pad_400']:.2f}  risk {o['risk']:.2f}  {o['circuit']}")


def plot(front_rows, min_margin):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullFormatter
    fam_color = {"IR fiber": "#257de0", "blue or green": "#f47230", "arc": "#00b894"}   # categorical slots 1-3
    ink, ink2, grid, gray = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
    y_top = 2.8
    fig, ax = plt.subplots(figsize=(10.5, 6.4), dpi=150)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(ink2)
    ax.grid(True, color=grid, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for y, txt, va in ((1.0, "margin 1.0", "top"), (min_margin, f"pick floor {min_margin:g}", "bottom"),
                       (1.3, "fast track's margin 1.3", "bottom")):
        ax.axhline(y, color=ink2, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
        ax.text(0.995, y, txt, transform=ax.get_yaxis_transform(), va=va, ha="right", fontsize=8, color=ink2)
    gated = [o for o in front_rows if not o["gate_pass"] and o["margin_nab_pad_400"] <= y_top]
    ax.scatter([o["cost_expected"] for o in gated], [o["margin_nab_pad_400"] for o in gated], marker="x", s=48,
               color=gray, linewidths=1.6, zorder=2)
    for fam, col in fam_color.items():
        pts = [o for o in front_rows if o["gate_pass"] and o["family"] == fam]
        off = [o for o in pts if not o["on_front"]]
        on = [o for o in pts if o["on_front"]]
        ax.scatter([o["cost_expected"] for o in off], [o["margin_nab_pad_400"] for o in off], s=64,
                   facecolors="white", edgecolors=col, linewidths=1.8, zorder=3)
        ax.scatter([o["cost_expected"] for o in on], [o["margin_nab_pad_400"] for o in on], s=90, color=col,
                   edgecolors="white", linewidths=1.5, zorder=4)
    # front members: a number beside each point and a key in the empty lower right (no leader lines)
    labs = sorted([o for o in front_rows if o["on_front"]], key=lambda o: o["cost_expected"])
    scen_name = {"a208": "1PA-3,5", "b40": "new 40 A", "b50": "new 50 A", "c30i": "atomizer panel"}
    key_lines = []
    placed = []
    for k, o in enumerate(labs, 1):
        x, y = o["cost_expected"], o["margin_nab_pad_400"]
        below = any(abs(math.log10(px) - math.log10(x)) < 0.05 and abs(py - y) < 0.1 for px, py in placed)
        placed.append((x, y))
        ax.annotate(str(k), (x, y), xytext=(0, -13 if below else 11), textcoords="offset points", ha="center",
                    va="center", fontsize=8.5, fontweight="bold", color=ink)
        sc, mode = o["circuit"].split()
        key_lines.append(f"{k}  {o['option_id']:<14s} {'$' + format(o['cost_expected'] / 1000, '.1f') + 'k':>6s}  {o['lead_weeks']:>3g} wk  "
                         f"risk {o['risk']:.2f}  {scen_name.get(sc, sc)}{' (heater managed)' if mode == 'managed' else ''}")
    ax.text(0.5, 0.05, "Pareto front (cost, lead, margin, risk)\n" + "\n".join(key_lines), transform=ax.transAxes,
            va="bottom", ha="left", fontsize=7.8, color=ink, family="DejaVu Sans Mono", linespacing=1.5)
    ax.set_xscale("log")
    ax.set_xlim(12000, 320000)
    ax.set_ylim(0, y_top)
    ax.xaxis.set_major_locator(FixedLocator([12000, 15000, 20000, 30000, 50000, 100000, 200000, 300000]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"${v / 1000:,.0f}k"))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_xlabel("Expected cost: source + circuit + buck-boost + safety kit (USD, log scale)", color=ink)
    ax.set_ylabel("NAB pad on a 400 °C plate: power / fusion power", color=ink)
    ax.tick_params(colors=ink2)
    ax.set_title("CuDED-1 heat sources: cost against NAB-pad margin; numbered points are the Pareto front",
                 fontsize=10, color=ink, loc="left")
    handles = [Line2D([], [], marker="o", linestyle="", markersize=8, color=c, label=f) for f, c in fam_color.items()]
    handles += [Line2D([], [], marker="o", linestyle="", markersize=8, markerfacecolor="white", markeredgecolor=ink2,
                       label="hollow: dominated"),
                Line2D([], [], marker="x", linestyle="", markersize=8, color=gray,
                       label="fails a gate (wire only, or needs a chiller)")]
    ax.legend(handles=handles, loc="upper left", fontsize=8, frameon=False)
    off_chart = [o["option_id"] for o in front_rows if o["margin_nab_pad_400"] > y_top]
    if off_chart:
        ax.text(0.995, 0.985, "Above the chart (wire only, gated): " + ", ".join(off_chart), transform=ax.transAxes,
                fontsize=7.5, color=ink2, ha="right", va="top")
    fig.tight_layout()
    fig.savefig(OUT / "front.png")
    plt.close(fig)


if __name__ == "__main__":
    main()
