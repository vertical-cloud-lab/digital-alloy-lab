"""Figures and markdown tables for the gate-chain single-fault study (issue 551): reads out/faults.json.

python3 faults_report.py            # img/faults_matrix.png, img/faults_classes.png, and tables on stdout
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

OUT = HERE / "out"
IMG = HERE / "img"
PROPS = ["a", "b", "c", "d", "e"]
PROP_LABEL = {"a": "(a)\nGATE_REQ\nlow", "b": "(b)\npermit\nmissing", "c": "(c)\npast\nT_max",
              "d": "(d)\nSYNC or HB\nstopped", "e": "(e)\nno\nRESET"}
CLASS_ORDER = ["dangerous", "indeterminate", "degraded", "latent", "no effect", "fail-safe"]
STEP_SHORT = {"S1": "power-up, MCU in reset", "S2": "firmware runs, no RESET", "S3": "RESET, GATE_REQ low",
              "S4": "GATE_REQ pulses", "S5": "O2 drop", "S6": "valve drop", "S7": "host stops",
              "S8": "host back, no RESET", "S9": "GATE_REQ held past T_max", "S10": "SYNC stops",
              "S11": "heartbeat stops", "S12": "MCU in reset"}


def load():
    return json.loads((OUT / "faults.json").read_text())


def name(f):
    if f["kind"] == "short":
        a, b = f["a"], f["b"]
        if a.split(":")[0] == b.split(":")[0]:
            return f"{a.split(':')[0]} {a.split(':')[1]}-{b.split(':')[1]} bridge"
        return f"{a}-{b} bridge"
    return f"{f['pin']} open"


def nets(f):
    if f["kind"] == "short":
        return f"{f['net_a']} / {f['net_b']}"
    return f["net"]


def worst_run(f):
    runs = f.get("runs") or []
    if not runs:
        return None
    rank = {c: i for i, c in enumerate(reversed(CLASS_ORDER))}
    return max(runs, key=lambda r: (rank.get(r["cls"], 0), sum(r["viol_us"].values()), len(r["detect"])))


def first_seen(f, kinds=("TP44", "LED", "GP", "TP", "I(")):
    """Bench steps that reveal the fault: from the worst run's detection list."""
    r = worst_run(f)
    if r is None:
        return []
    out = []
    for sid, obs, nomv, fv in r["detect"]:
        out.append((sid, obs, nomv, fv))
    return out


def reveal_summary(f, maxn=3):
    det = first_seen(f)
    if not det:
        # reasoned faults carry the bench step that finds them (estimate), added in review
        return f.get("reveal", "nothing on the bench")
    by = {}
    for sid, obs, nv, fv in det:
        by.setdefault(sid, []).append((obs, nv, fv))
    parts = []
    for sid in sorted(by, key=lambda s: int(s[1:])):
        items = by[sid]
        # prefer the dummy load, then LEDs, then read-backs, then test points, then current
        def key(x):
            o = x[0]
            return (0 if o.startswith("TP44") else 1 if o.startswith("LED") else 2 if o.startswith("GP") else
                    3 if o.startswith("TP") else 4)
        items.sort(key=key)
        o, nv, fv = items[0]
        if o.startswith(("I(", "+3V3")):
            desc = f"{o} {nv:g} -> {fv:g}"
        else:
            desc = f"{o} {'on' if nv < fv else 'off'} {round(100 * nv)} -> {round(100 * fv)} % of the step"
        parts.append(f"{sid} ({STEP_SHORT[sid]}): {desc}")
        if len(parts) >= maxn:
            break
    return "; ".join(parts)


def table(rows, cols):
    s = "| " + " | ".join(cols) + " |\n|" + "|".join("---" for _ in cols) + "|\n"
    for r in rows:
        s += "| " + " | ".join(str(x) for x in r) + " |\n"
    return s


def mark(v):
    return "**yes**" if v else "no"


def fault_rows(F, classes):
    rows = []
    for f in F:
        if f["cls"] not in classes:
            continue
        props = f.get("props", {})
        wc = f.get("worst_case", f["cls"]) + (" (chopped pulses only)" if f.get("chopped") else "")
        rev = reveal_summary(f)
        if f.get("supplement"):
            rev = ("S10b (RESET with SYNC stopped, then SYNC on with GATE_REQ low): TP44 GATE at J3 on"
                   + ("" if rev.startswith("nothing") else "; " + rev))
        rows.append([name(f), nets(f), ", ".join(f.get("via") or []) or "-",
                     *[mark(props.get(k)) for k in PROPS], wc, rev, f.get("label", "")])
    return rows


# ---------------------------------------------------------------------------------------------------------------
def plot_matrix(F, path):
    rows = [f for f in F if f["cls"] in ("dangerous", "indeterminate", "degraded")
            and (f["cls"] != "indeterminate" or f.get("worst_case") in ("dangerous", "degraded"))]
    if not rows:
        return
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    st = dict(C.STYLES["readme"])
    n = len(rows)
    st["size"] = (9.6, max(4.0, 1.6 + 0.24 * n))
    fig, ax = C.figure(st)
    cols = PROPS + ["via"]
    for i, f in enumerate(rows):
        y = n - 1 - i
        for j, k in enumerate(cols):
            if k == "via":
                v = bool(f.get("via"))
                ax.add_patch(Rectangle((j + 0.04, y + 0.06), 0.92, 0.88, color=C.GRID if not v else "#d6e6f9", lw=0))
                ax.text(j + 0.5, y + 0.5, "via" if v else "", ha="center", va="center", fontsize=st["note"],
                        color=C.INK)
                continue
            v = f.get("props", {}).get(k)
            ax.add_patch(Rectangle((j + 0.04, y + 0.06), 0.92, 0.88, color=C.CRITICAL if v else "#f3f3f3", lw=0))
            ax.text(j + 0.5, y + 0.5, "on" if v else "off", ha="center", va="center", fontsize=st["note"],
                    color="#ffffff" if v else C.INK2)
        lab = f"{name(f)}  ({nets(f)})"
        ax.text(-0.15, y + 0.5, lab, ha="right", va="center", fontsize=st["note"], color=C.INK)
        tag = f["cls"] if f["cls"] != "indeterminate" else f"indeterminate, worst {f.get('worst_case')}"
        tag += ", chopped" if f.get("chopped") else ""
        tag += ", S10b" if f.get("supplement") else ""
        ax.text(len(cols) + 0.15, y + 0.5, tag + (" (estimate)" if f.get("label") == "estimate" else ""),
                ha="left", va="center", fontsize=st["note"], color=C.INK2)
    for j, k in enumerate(cols):
        ax.text(j + 0.5, n + 0.15, PROP_LABEL.get(k, "via in\na pad"), ha="center", va="bottom",
                fontsize=st["note"], color=C.INK2)
    ax.set_xlim(-6.2, len(cols) + 3.2)
    ax.set_ylim(-0.2, n + 1.9)
    ax.axis("off")
    C.title(fig, st, "Which single solder faults can hold the laser gate on (simulated)",
            "Each row is one fault; a red cell means GATE_OUT at J3 was above 1 V where that check says it must be "
            "off. Time-scaled behavioral ngspice model (faults.py); rows marked estimate are reasoned, not "
            "simulated. Chopped: sub-µs pulses only. S10b: seen only in the supplementary sequence.")
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.02)
    C.fit_header(fig, "faults_matrix")
    fig.savefig(path, dpi=st["dpi"], facecolor=C.SURFACE)
    plt.close(fig)


def plot_classes(F, path):
    import matplotlib.pyplot as plt
    import numpy as np

    st = C.STYLES["readme"]
    fig, ax = C.figure(st)
    C.style_axes(ax, st)
    cls = CLASS_ORDER
    via = np.array([sum(1 for f in F if f["cls"] == c and f.get("via")) for c in cls])
    nov = np.array([sum(1 for f in F if f["cls"] == c and not f.get("via")) for c in cls])
    y = np.arange(len(cls))[::-1]
    ax.barh(y, via, height=0.6, color=C.SERIES[0], label="a joint with a via in its pad", edgecolor=C.SURFACE,
            linewidth=2)
    ax.barh(y, nov, left=via, height=0.6, color=C.SERIES[1], label="no via in either joint", edgecolor=C.SURFACE,
            linewidth=2)
    for yi, a, b in zip(y, via, nov):
        if a:
            ax.text(a / 2, yi, str(a), ha="center", va="center", color="#ffffff", fontsize=st["note"])
        if b:
            ax.text(a + b / 2, yi, str(b), ha="center", va="center", color=C.INK, fontsize=st["note"])
        ax.text(a + b + 2, yi, f"{a + b}", ha="left", va="center", color=C.INK2, fontsize=st["note"])
    ax.set_yticks(y)
    ax.set_yticklabels(cls)
    ax.set_xlabel("single faults (bridges between neighboring pins, open joints)")
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=st["legend"], loc="upper right")
    C.title(fig, st, f"{len(F)} single solder faults in the gate chain, by what they do to the gate",
            "Simulated (faults.py); supply-pin, no-connect and a few passive opens are estimates. Classes as in FAULTS.md.")
    C.fit_header(fig, "faults_classes")
    fig.savefig(path, dpi=st["dpi"], facecolor=C.SURFACE)
    plt.close(fig)


def main():
    J = load()
    F = J["faults"]
    plot_matrix(F, IMG / "faults_matrix.png")
    plot_classes(F, IMG / "faults_classes.png")
    cols = ["Fault", "Nets", "Via in pad", "(a)", "(b)", "(c)", "(d)", "(e)", "Worst case", "What reveals it",
            "Label"]
    for c in ("dangerous", "indeterminate", "degraded"):
        print(f"\n### {c}\n")
        print(table(fault_rows(F, [c]), cols))
    print(J["counts"])


if __name__ == "__main__":
    main()
