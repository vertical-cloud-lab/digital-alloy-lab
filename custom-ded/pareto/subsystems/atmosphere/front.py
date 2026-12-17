"""Small Pareto front for CuDED-1's atmosphere (issue 522).

    python front.py      # < 10 s; reads options.csv, writes out/front.csv and out/front.png only

Ranks the enclosure-and-atmosphere packages (area "enclosure") on five objectives, all minimized:
  1. expected capital cost, USD, as installed (options.csv);
  2. expected lead, weeks (options.csv);
  3. O2 at the melt pool for an NAB run, ppm (atmos.py: stream-gas entrainment model plus the carrier's own O2,
     carrier path sealed and purged);
  4. argon per four-hour build day, std m3, expected (atmos.py);
  5. risk = 1 - P(dense) x the product of the option's risk multipliers (all estimates, README).
Hard gates (fail closed): Class 1 for the laser, Ni fume capture, the room O2 monitor (S-LASER carries it for every
option), CB 154 power (the option's continuous draw on top of CuDED-1's 5.8 kW must fit the 40 A circuit's 6.66 kW;
regeneration heaters interlocked off while lasing) and fit with CuDED-1's 300 x 300 mm table.
"""
from __future__ import annotations

import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
CUDED1_KW, CIRCUIT_KW, BASE_ENCL_KW = 5.8, 6.66, 0.3   # fast track / design power budget; E-DIYBOX's 0.3 kW is in the 5.8
# fast track's laser evidence for Cu alloys at 700-1300 W: 99.5 +/- 0.5 %, shifted by the atmosphere (pareto.py ATM_LASER)
DENS, SD = 99.5, 0.5
ATM_SHIFT = {"local": -0.3, "purge": 0.0, "sealed": 0.1, "glovebox": 0.2}
MULT = {  # risk multipliers on the chance of success (estimates; README "Front")
    "gloves": (0.95, "glove ports near the beam (fast track)"),
    "purifier_fume": (0.95, "DED fume and overspray load the purifier's filters and catalyst"),
    "purifier_tight": (0.95, "a made chamber must be purifier-tight (door, feedthroughs, metal bellows)"),
    "import": (0.95, "long-lead import from a marketplace seller"),
    "power_interlock": (0.98, "1.5 kW regeneration must be interlocked off while lasing"),
    "layout": (0.97, "2.0 x 1.0 m footprint, plates through a 360 mm antechamber, CAD rework"),
    "tent_fire": (0.85, "fabric within reach of a 0.8-1 kW specular return"),
    "o2_pickup": (0.90, "150-1,500 ppm O picked up in open air (stream-gas)"),
}
APPLY = {"E-DIYCHAMBER": ["gloves"], "E-SSGLOVEBOX": ["gloves"],
         "E-GLOVEBOX": ["gloves", "purifier_fume", "power_interlock", "layout"],
         "E-PURIFCN": ["purifier_fume", "purifier_tight", "import", "power_interlock"],
         "E-PURIFUS": ["purifier_fume", "purifier_tight", "power_interlock"],
         "E-TENTBOX": ["tent_fire"], "E-LOCAL": ["o2_pickup"]}
OBJ = ["cost_expected", "lead_weeks_expected", "o2_pool_ppm", "argon_m3_day", "risk"]


def phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def load():
    df = pd.read_csv(os.path.join(HERE, "options.csv"))
    df = df[df.area == "enclosure"].copy()
    fm = df.function_metrics.apply(json.loads)
    df["atm"] = fm.apply(lambda d: d.get("atmosphere"))
    df["o2_pool_ppm"] = fm.apply(lambda d: d.get("o2_pool_ppm", float("nan")))
    df["argon_m3_day"] = fm.apply(lambda d: (d.get("argon_m3_per_day") or [float("nan")])[0])
    df["minutes_to_100ppm"] = fm.apply(lambda d: (d.get("minutes_to_100ppm") or [float("nan")])[0])
    df["class1"] = fm.apply(lambda d: bool(d.get("class1")))
    df["fume"] = fm.apply(lambda d: bool(d.get("fume")))
    df["fits"] = fm.apply(lambda d: bool(d.get("fits_cuded1", False)))
    p = df.atm.map(lambda a: phi((DENS + ATM_SHIFT.get(a, -9) - 99.0) / SD))
    m = df.option_id.map(lambda o: math.prod(MULT[k][0] for k in APPLY.get(o, [])))
    df["p_dense"], df["risk"] = p, 1 - p * m
    df["risk_why"] = df.option_id.map(lambda o: "; ".join(MULT[k][1] for k in APPLY.get(o, [])))
    kw_ok = CUDED1_KW - BASE_ENCL_KW + df.wall_kw <= CIRCUIT_KW
    gate = []
    for r, k in zip(df.itertuples(), kw_ok):
        fails = [n for n, ok in (("Class 1", r.class1), ("fume capture", r.fume), ("power", k),
                                 ("fit with CuDED-1", r.fits)) if not ok]
        gate.append("; ".join(fails))
    df["gate_fail"] = gate
    df["meets_nab_target"] = df.o2_pool_ppm <= 100.0
    return df


def front(df):
    g = df[df.gate_fail == ""].copy()
    keep = []
    for i, a in g.iterrows():
        dom = any(all(b[o] <= a[o] for o in OBJ) and any(b[o] < a[o] for o in OBJ)
                  for j, b in g.iterrows() if j != i)
        keep.append(not dom)
    g["on_front"] = keep
    # pick: among gated options that meet NAB's target, the lowest risk tier (within 0.02 of the best), cheapest
    ok = g[g.meets_nab_target]
    tier = ok[ok.risk <= ok.risk.min() + 0.02]
    pick = tier.sort_values(["cost_expected", "lead_weeks_expected"]).iloc[0].option_id
    g["pick"] = g.option_id == pick
    return g, pick


def plot(df, g, pick):
    fig, ax = plt.subplots(figsize=(8.2, 5.2), dpi=150)
    gated_out = df[df.gate_fail != ""]
    ax.scatter(gated_out.cost_expected / 1e3, gated_out.argon_m3_day.fillna(0), marker="x", color="#9a9a9a",
               label="fails a gate (arc only, robot cell, or does not fit)")
    off = g[~g.on_front]
    ax.scatter(off.cost_expected / 1e3, off.argon_m3_day, s=40, facecolor="white", edgecolor="#4a6fa5",
               label="passes the gates, dominated")
    on = g[g.on_front]
    sc = ax.scatter(on.cost_expected / 1e3, on.argon_m3_day, s=40 + 400 * on.risk, color="#4a6fa5",
                    label="on the front (marker area grows with risk)")
    for r in df.itertuples():
        if r.option_id in set(g.option_id) or r.option_id in ("E-SSGLOVEBOX",):
            y = r.argon_m3_day if r.argon_m3_day == r.argon_m3_day else 0
            txt = f"{r.option_id}\n{r.lead_weeks_expected:g} wk, pool {r.o2_pool_ppm:,.0f} ppm"
            ax.annotate(txt, (r.cost_expected / 1e3, y), xytext=(6, 4), textcoords="offset points", fontsize=7,
                        color="#222222")
    p = g[g.option_id == pick].iloc[0]
    ax.scatter([p.cost_expected / 1e3], [p.argon_m3_day], s=260, facecolor="none", edgecolor="#d55e00", lw=2,
               label=f"pick: {pick}")
    ax.set_xlabel("Expected capital cost, thousand USD (as installed, with the ppm O2 analyzer)")
    ax.set_ylabel("Argon per four-hour build day, std m3")
    ax.set_title("CuDED-1 atmosphere options: cost against argon use", fontsize=10)
    ax.grid(True, color="#e5e5e5", lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "front.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    df = load()
    g, pick = front(df)
    cols = ["option_id", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_expected", "o2_pool_ppm",
            "argon_m3_day", "minutes_to_100ppm", "p_dense", "risk", "risk_why", "gate_fail", "meets_nab_target"]
    res = df[cols].merge(g[["option_id", "on_front", "pick"]], on="option_id", how="left")
    res["on_front"] = res.on_front.fillna(False).astype(bool)
    res["pick"] = res.pick.fillna(False).astype(bool)
    res = res.sort_values(["gate_fail", "cost_expected"])
    res.to_csv(os.path.join(OUT, "front.csv"), index=False, float_format="%.4g")
    plot(df, g, pick)
    print(res[["option_id", "cost_expected", "lead_weeks_expected", "o2_pool_ppm", "argon_m3_day", "risk", "gate_fail",
               "on_front", "pick"]].to_string(index=False))


if __name__ == "__main__":
    main()
