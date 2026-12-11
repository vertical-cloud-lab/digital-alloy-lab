"""Plots for power and cooling (configuration comparison, PR 294): 1920 x 1080 px, one message each (cfgstyle.py).

    /tmp/venv/bin/python power_plots.py     # reads out/configurations/power/*.csv, writes out/configurations/plots/power-*.png
"""
from __future__ import annotations

import csv

import cfgstyle as st
import matplotlib.pyplot as plt  # noqa: F401  (cfgstyle sets the backend)
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

PW = st.OUT / "power"
SUB = "analysis/configurations/power_table.py: rated inputs at power factor 0.95; 80 % continuous rule"


def rows(name):
    with open(PW / name) as f:
        return list(csv.DictReader(f))


def short(name: str) -> str:
    for a, b in ((" (Laser Resale 7622)", ""), (" (OCO M6860)", ""), (" (Houston)", ""), (" (TruFiber 300 P compact)", ""),
                 (" (TruFiber 500 P compact)", ""), (", used (eBay, abroad)", ", used"), (", used (eBay)", ", used"),
                 (" + 48 V supply", ""), (" single-mode", ""), (" (Laser Resale 7955)", ""), ("redPOWER ", "")):
        name = name.replace(a, b)
    return name


def laser_current():
    """The 120 V lasers against the 120 V circuits, with the machine's own branch for scale."""
    L = [r for r in rows("power_by_laser.csv") if r["supply"] == "120 V"]
    L.sort(key=lambda r: float(r["laser_A"]))
    M = {r["config"]: r for r in rows("power_by_machine.csv")}
    fig, ax = st.fig()
    names = [f"{short(r['name'])}  ({r['power_W']} W)" for r in L]
    vals = [float(r["laser_A"]) for r in L]
    cols = [st.C["sky"] if r["cooling"].startswith("air") else st.C["orange"] for r in L]
    y = list(range(len(L)))
    ax.barh(y, vals, color=cols, height=0.62, zorder=3)
    for yi, v in zip(y, vals):
        ax.text(v - 0.25, yi, f"{v:.1f} A", va="center", ha="right", fontsize=st.TICK, color="white", fontweight="bold", zorder=4)
    ym = len(L) + 0.6
    mpk = float(M["FT-1T3"]["branch_peak_A"])
    ax.barh([ym], [mpk], color=st.C["gray"], height=0.62, zorder=3)
    ax.text(mpk - 0.25, ym, f"{mpk:.1f} A while warming up", va="center", ha="right", fontsize=st.TICK, color="white", fontweight="bold", zorder=4)
    ax.set_yticks(y + [ym])
    ax.set_yticklabels(names + ["The rest of the machine, on its own circuit"], fontsize=st.TICK)
    for lim, lab in ((16, "20 A circuit\ncarries 16 A"), (24, "30 A circuit\ncarries 24 A")):
        ax.axvline(lim, color=st.C["red"], lw=3, ls="--", zorder=2)
        ax.text(lim + 0.25, -0.75, lab, color=st.C["red"], fontsize=st.NOTE, va="top", ha="left")
    ax.set_xlim(0, 30)
    ax.set_ylim(-1.9, ym + 0.7)
    ax.set_xlabel("Current at 120 V, full output (A)")
    ax.set_title("A 120 V laser up to 400 W fits\nan ordinary 20 A circuit of its own")
    ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(color=st.C["sky"], label="air-cooled"), Patch(color=st.C["orange"], label="water-cooled: add a chiller circuit")],
              loc="center right", bbox_to_anchor=(1.0, 0.42))
    return st.save(fig, "power-120v-laser-current.png", sub=SUB)


PICK = [("L1", "Planned: used IPG 400 W"), ("L1b", "Backup: used IPG 200 W"), ("L1c", "Used IPG 500 W, air-cooled"),
        ("L1p1", "New PRC-made 500 W, water-cooled"), ("L1p2", "New PRC-made 500 W, air-cooled"),
        ("L1v1", "IPG 300 W, air-cooled, 120 V"), ("L1v5", "SPI 500 W, air-cooled, 120 V")]
NEEDS = ["Two-pole\n208/240 V\ncircuit", "120 V, 20 A\nlaser\ncircuit", "120 V, 30 A\nlaser\ncircuit",
         "Chiller\ncircuit\n(120 V)", "Machine\ncircuit\n(120 V)"]


def room_matrix():
    """What each laser option asks of the room: a dot per circuit."""
    by = {r["laser_id"]: r for r in rows("power_by_laser.csv")}
    fig, ax = st.fig()
    n = len(PICK)
    for i, (lid, label) in enumerate(PICK):
        r = by[lid]
        yy = n - 1 - i
        is120 = r["supply"] == "120 V"
        maybe = "if its label" in r["supply"]
        state = [
            "no" if is120 else ("maybe" if maybe else "yes"),
            ("yes" if r["breaker"].startswith("20") else "no") if is120 else ("maybe" if maybe else "no"),
            "yes" if (is120 and r["breaker"].startswith("30")) else "no",
            {"yes": "yes", "probably": "maybe", "no": "no"}[r["chiller"]],
            "yes",
        ]
        for j, s in enumerate(state):
            if s == "yes":
                ax.scatter([j * 1.5], [yy], s=1500, color=st.C["blue"], zorder=3)
            elif s == "maybe":
                ax.scatter([j * 1.5], [yy], s=1500, facecolors="white", edgecolors=st.C["blue"], linewidths=5, zorder=3)
            else:
                ax.scatter([j * 1.5], [yy], s=120, color="#C8C8C8", zorder=3)
        ax.text(len(NEEDS) * 1.5 - 0.55, yy, f"{r['circuits_total']} circuits", va="center", ha="left", fontsize=st.LABEL, fontweight="bold")
    ax.set_yticks(range(n))
    ax.set_yticklabels([lab for _, lab in PICK][::-1], fontsize=st.LABEL)
    ax.set_xticks([j * 1.5 for j in range(len(NEEDS))])
    ax.set_xticklabels(NEEDS, fontsize=st.TICK)
    ax.xaxis.tick_top()
    ax.tick_params(axis="both", length=0)
    ax.set_xlim(-0.7, len(NEEDS) * 1.5 + 0.75)
    ax.set_ylim(-1.25, n - 0.4)
    ax.grid(False)
    for s in ("left", "bottom", "top", "right"):
        ax.spines[s].set_visible(False)
    fig.suptitle("An air-cooled 120 V laser needs two ordinary circuits.\nThe planned laser needs three, one of them two-pole.",
                 fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=26, color=st.C["blue"], label="needed"),
                       Line2D([], [], marker="o", ls="", ms=26, mfc="white", mec=st.C["blue"], mew=4, label="depends on the unit's label or cooling")],
              loc="lower center", ncol=2, bbox_to_anchor=(0.45, -0.02), frameon=False)
    return st.save(fig, "power-circuits-by-laser.png", sub="power_table.py; CB 154's electrical sheet planned no two-pole circuit for a laser (day0/cb154-facility.md)")


def typical_draw():
    """Typical input while building, per laser option on FT-1 with the T3 bed: machine, laser, chiller."""
    by = {r["laser_id"]: r for r in rows("power_by_laser.csv")}
    M = {r["config"]: r for r in rows("power_by_machine.csv")}
    mW = float(M["FT-1T3"]["branch_typical_W"])
    fig, ax = st.fig()
    labels, a, b, c = [], [], [], []
    for lid, label in PICK:
        r = by[lid]
        lw = float(r["laser_typical_W"])
        tot = float(r["total_typical_W"])
        labels.append(label.replace(", ", ",\n", 1) if len(label) > 26 else label)
        a.append(mW)
        b.append(lw)
        c.append(max(0.0, tot - mW - lw))
    x = range(len(PICK))
    ax.bar(x, a, color=st.C["gray"], label="the rest of the machine", zorder=3, width=0.62)
    ax.bar(x, b, bottom=a, color=st.C["blue"], label="laser, beam on", zorder=3, width=0.62)
    ax.bar(x, c, bottom=[i + j for i, j in zip(a, b)], color=st.C["orange"], label="chiller", zorder=3, width=0.62)
    for xi, (i, j, k) in enumerate(zip(a, b, c)):
        ax.text(xi, i + j + k + 40, f"{int((i + j + k) / 100 + 0.5) / 10:.1f} kW", ha="center", va="bottom", fontsize=st.LABEL, fontweight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels([WRAP[lid] for lid, _ in PICK], fontsize=st.TICK)
    ax.set_ylabel("Electrical input while building (W)")
    ax.set_ylim(0, 3000)
    ax.grid(axis="x", visible=False)
    ax.set_title("Every option draws 1.4 to 2.2 kW while building.\nA chiller adds about 0.6 kW.")
    ax.legend(loc="upper right", ncol=3)
    return st.save(fig, "power-typical-draw-by-laser.png",
                   sub="FT-1 with the three-bar bed, AlSi10Mg at each laser's best point; estimates from control/power-budget.csv and each laser's rated input")


WRAP = {"L1": "Planned:\nused IPG\n400 W", "L1b": "Backup:\nused IPG\n200 W", "L1c": "Used IPG\n500 W,\nair-cooled",
        "L1p1": "New PRC\n500 W,\nwater-cooled", "L1p2": "New PRC\n500 W,\nair-cooled", "L1v1": "IPG 300 W,\nair-cooled,\n120 V",
        "L1v5": "SPI 500 W,\nair-cooled,\n120 V"}


if __name__ == "__main__":
    for f in (laser_current, room_matrix, typical_draw):
        print(f())
