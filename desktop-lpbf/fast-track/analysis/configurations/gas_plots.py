"""Gas flow for the configuration comparison: the plots for the decision video (PR 294, 2026-12-11).

Reads the solved cases under /tmp/cfg-gas (gas_post.py's gas_metrics.json, and the meshes themselves for the speed
profile), the spatter summaries (/tmp/cfg-gas/spatter/*.json) and analysis/out/cfd/ft1t3.json, and writes
out/configurations/plots/gas-*.png at 1920 x 1080 through cfgstyle.

    /tmp/venv/bin/python gas_plots.py
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np

SCR = pathlib.Path("/tmp/cfg-gas")
os.environ.setdefault("FT_CFD_SCR", str(SCR / "post"))
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cfd"))
import cfgstyle as st  # noqa: E402
import gas_results as R  # noqa: E402

LV = ("coarse", "medium", "fine", "xfine")
LVC = {"coarse": st.C["orange"], "medium": st.C["blue"], "fine": st.C["black"], "xfine": st.C["purple"]}


def load(name):
    f = SCR / name / "gas_metrics.json"
    return json.loads(f.read_text()) if f.exists() else None


def profile(case, z=3.0):
    """Speed along the flow (y) over the bed's center line, z mm up."""
    import post as PP

    cs = PP.Case(SCR / case)
    y = np.arange(-20.0, 20.01, 0.25)
    s = cs.sample(np.stack([np.zeros_like(y), y, np.full_like(y, cs.zb + z)], axis=1))
    sp = np.linalg.norm(s["U"], axis=1)
    sp[~s["valid"]] = np.nan
    return y, sp


def black(ax):
    """cfgstyle's black axes and tick labels, set explicitly."""
    ax.tick_params(colors="black", labelcolor="black")
    for sp in ax.spines.values():
        sp.set_color("black")
    ax.xaxis.label.set_color("black")
    ax.yaxis.label.set_color("black")


def mesh_title():
    """The change of the mean sheet speed between the two finest meshes of each case, in percent of the finer value:
    the same numbers as change_pct in convergence.csv for those pairs."""
    parts, big, ok = [], 0.0, []
    for which, nm in (("box", "box"), ("cube", "cube")):
        got = [(lv, load(f"{which}-{lv}")) for lv in LV]
        got = [(lv, g["speed_over_build_area"]["z3"]["mean"]) for lv, g in got if g]
        if len(got) >= 2:
            (la, a), (lb, b) = got[-2], got[-1]
            c = 100 * (b - a) / b
            big = max(big, abs(c))
            ok.append((nm, abs(c) <= 2))
            parts.append(f"{nm} {c:+.1f} % ({la} to {lb})".replace("xfine", "extra fine"))
    if not parts:
        return "Sheet speed over the bed"
    settled = [nm for nm, k in ok if k]
    head = ("Sheet speed settles with the mesh" if big <= 2 else
            f"Sheet speed settles in the {settled[0]} on its finest mesh, not yet in the {[nm for nm, k in ok if not k][0]}"
            if settled else "Sheet speed still rises with each finer mesh")
    return head + ":\n" + ", ".join(parts)


def plot_mesh():
    f, axs = st.fig(1, 2, sharey=True)
    for ax, which, title in zip(axs, ("box", "cube"), ("Ø40 bed in the Saginaw box", "Ø40 bed in the 12 in. cube")):
        for lv in LV:
            r = load(f"{which}-{lv}")
            if r is None or not (SCR / f"{which}-{lv}" / "log.simpleFoam").exists():
                continue
            y, sp = profile(f"{which}-{lv}")
            ax.plot(y, sp, color=LVC[lv], lw=st.LW, label=f"{'extra fine' if lv == 'xfine' else lv}: {r['cells'] / 1000:.0f}k cells, mean {r['speed_over_build_area']['z3']['mean']:.2f} m/s")
        ax.axhline(2.5, color=st.C["gray"], ls="--", lw=2.5)
        ax.text(19.5, 2.53, "target 2.5 m/s", ha="right", va="bottom", fontsize=st.NOTE, color=st.C["gray"])
        ax.axvspan(-15, 15, color=st.C["sky"], alpha=0.08, lw=0)
        ax.set_title(title, fontsize=st.LABEL, fontweight="bold")
        ax.set_xlabel("Distance along the flow over the bed (mm)")
        black(ax)
        ax.set_xlim(-20, 20)
        ax.set_ylim(1.6, 3.0)
        ax.legend(loc="lower center", fontsize=st.NOTE)
    axs[0].set_ylabel("Argon speed 3 mm above the bed (m/s)")
    f.suptitle(mesh_title(), fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    return st.save(f, "gas-mesh-check-sheet-speed.png", rect=(0, 0.03, 1, 0.88),
                   sub="OpenFOAM simpleFoam, k-omega SST, 27 L/min; center line of the bed; shaded: the Ø30 build area")


def plot_shear():
    rows = []
    for which, lab in (("box", "Ø40 bed,\nSaginaw box"), ("cube", "Ø40 bed,\n12 in. cube")):
        got = [load(f"{which}-{lv}") for lv in LV if lv != "xfine"]     # the headline level (fine) for both
        got = [g for g in got if g]
        if got:
            r = got[-1]
            sh = r["bed_shear_Pa"]["build_area_d30"]
            rows.append((lab + f"\n{r['cells'] / 1000:.0f}k cells", sh["mean"], sh["max"]))
    t3lv = next((lv for lv in ("fine", "medium", "coarse") if load(f"t3-{lv}")), None)
    t3 = load(f"t3-{t3lv}") if t3lv else None
    t3r = json.loads((R.FT / "analysis" / "out" / "cfd" / "ft1t3.json").read_text())["cases"]["fix2_fine"]
    rows.append((f"three-bar bed,\nSaginaw box\n{t3r['cells'] / 1000:.0f}k cells", t3r["bed_shear_Pa"]["blanks_all"]["mean"], t3r["bed_shear_Pa"]["blanks_all"]["max"]))
    if t3:
        rows.append((f"three-bar bed,\ntoday's drawing\n{t3['cells'] / 1000:.0f}k cells", t3["bed_shear_Pa"]["blanks_all"]["mean"], t3["bed_shear_Pa"]["blanks_all"]["max"]))
    f, ax = st.fig()
    x = np.arange(len(rows))
    ax.axhspan(R.PICKUP_LO, R.PICKUP_HI, color=st.C["red"], alpha=0.12, lw=0)
    ax.bar(x - 0.18, [r[1] for r in rows], 0.34, color=st.C["sky"], label="average on the build area")
    ax.bar(x + 0.18, [r[2] for r in rows], 0.34, color=st.C["blue"], label="highest on the build area")
    for i, r in enumerate(rows):
        ax.text(i + 0.18, r[2] + 0.002, f"{r[2]:.3f}", ha="center", va="bottom", fontsize=st.NOTE)
    ax.set_xticks(x, [r[0] for r in rows], fontsize=st.NOTE)
    ax.set_ylabel("Gas shear on the powder (Pa)")
    black(ax)
    ax.set_ylim(0, 0.16)
    ax.grid(axis="x", visible=False)
    from matplotlib.patches import Patch
    h, _ = ax.get_legend_handles_labels()
    h.append(Patch(color=st.C["red"], alpha=0.12, lw=0,
                   label=f"63 µm powder can start to lift in this range ({R.PICKUP_LO + 1e-9:.3f} to {R.PICKUP_HI:.3f} Pa)"))
    ax.legend(handles=h, loc="upper left")
    t3p = sorted(r[2] for r in rows if r[0].startswith("three-bar"))
    span = f"{t3p[0]:.3f} Pa" if len(t3p) == 1 else f"{t3p[0]:.3f} to {t3p[-1]:.3f} Pa"
    if t3p[-1] < R.PICKUP_HI:
        ttl = ("Gas shear on every bed is in the range where powder can start to lift.\n"
               f"The three-bar bed is near its top: {span} against {R.PICKUP_HI:.3f} Pa.")
    else:
        ttl = ("Gas shear on the Ø40 beds is inside the powder lift range.\n"
               f"The three-bar bed peaks at {span}; the top is {R.PICKUP_HI:.3f} Pa.")
    f.suptitle(ttl,
               fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    xf = [(nm, load(f"{w}-xfine")) for w, nm in (("box", "box"), ("cube", "cube"))]
    xf = "; ".join(f"{nm} {r['bed_shear_Pa']['build_area_d30']['max']:.3f} Pa" for nm, r in xf if r)
    xf = f"\nHighest on the x 0.63 mesh check: {xf}." if xf else ""
    return st.save(f, "gas-bed-shear-vs-pickup.png",
                   sub=f"Ø40: 27 L/min, fine meshes; three-bar bed: 86 L/min, the fix's fine mesh (ft1t3.json) and today's drawing ({t3lv} mesh)."
                       + xf + " Range: Shao & Lu (2000) for 63 µm AlSi10Mg, 0.053 to 0.118 Pa")


def plot_spatter(field, alloy, name, where):
    f_ = SCR / "spatter" / f"{field}.json"
    if not f_.exists():
        return None
    d = json.loads(f_.read_text())
    rows = [r for r in d["by_size"] if r["alloy"] == alloy]
    sizes = [f"{r['d_um']}" for r in rows]
    cats = [("back on the build area", lambda r: r["build"], st.C["red"]),
            ("rest of the plate", lambda r: r["bed"], st.C["orange"]),
            ("reaches the outlet side", lambda r: r["collector"] + r["downstream"], st.C["green"]),
            ("cover slide", lambda r: r["slide"], st.C["purple"]),
            ("walls, roof, upstream", lambda r: r["elsewhere"] + r["airborne"], st.C["gray"])]
    f, axs = st.fig(1, 2, sharey=True)
    for ax, still, ttl in ((axs[0], True, "argon still"), (axs[1], False, "argon flowing")):
        x = np.arange(len(rows))
        b = np.zeros(len(rows))
        for lab, fn, col in cats:
            v = np.array([fn(r["still"] | {"airborne": r["still"].get("airborne", 0.0)}) if still else fn(r) for r in rows])
            ax.bar(x, v, 0.7, bottom=b, color=col, label=lab, edgecolor="white", linewidth=2)
            b += v
        ax.set_xticks(x, sizes)
        ax.set_title(ttl, fontsize=st.LABEL, fontweight="bold")
        ax.set_xlabel("Droplet size (µm)")
        black(ax)
        ax.set_ylim(0, 100)
        ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("Share of droplets (%)")
    h, lab = axs[1].get_legend_handles_labels()
    f.legend(h, lab, loc="lower center", ncol=3, fontsize=st.NOTE, frameon=False, bbox_to_anchor=(0.5, 0.045))
    back_on = np.mean([r["build"] for r in rows])
    back_off = np.mean([r["still"]["build"] for r in rows])
    bed = "Three-bar bed" if where.lower().startswith("three-bar") else "Ø40 bed"
    f.suptitle(f"{bed}: {back_on:.0f} % of {alloy} spatter falls back on the part\n"
               f"with the gas on, against {back_off:.0f} % in still argon",
               fontsize=st.TITLE, fontweight="bold", x=0.5, y=0.975)
    return st.save(f, name, rect=(0, 0.15, 1, 0.93),
                   sub=f"{where}; {d['n'] // 2} {alloy} droplets launched at 1, 3 and 10 m/s, 30-90 deg, from the build area; seed 20261211.\nOutlet side: into the collector, or onto any surface past the plate's downstream edge (in still argon only by the launch itself)")


if __name__ == "__main__":
    print(plot_mesh())
    print(plot_shear())
    for fld, where in (("box-fine", "Ø40 bed in the Saginaw box, 27 L/min, fine mesh"),):
        print(plot_spatter(fld, "AlSi10Mg", "gas-spatter-alsi10mg-d40.png", where))
        print(plot_spatter(fld, "316L", "gas-spatter-316l-d40.png", where))
    print(plot_spatter("t3-medium", "AlSi10Mg", "gas-spatter-alsi10mg-t3.png", "three-bar bed, 86 L/min, medium mesh, today's drawing"))
