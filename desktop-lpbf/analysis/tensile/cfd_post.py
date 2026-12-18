"""Post-process the tensile-bar cross-flow cases written by cfd_cases.py (issue #338). Design study only.

Uses analysis/cfd/post.py's reader (Case) and its disc sampler, and samples the plates and bar blanks of tensile-bars.md:
  base, wide140  the chamber as drawn (and with a 140 mm inlet slot): the Ø75 plate (the control against gas-flow.md's
                 fix200), option B's 112 x 34 mm rectangular plate along x, and its two 104 x 13 mm bar blanks
  r120           option A: the Ø110 and Ø120 plates and three 104 x 13 mm bar blanks on the Ø120 plate
Speeds at 1, 3 and 10 mm above the powder, the share at >= 2.5 m/s, bed shear, the speed along the flow, the gas under
the cover slide, the return flow over the plate and the pressure drop flange to flange.

Run: /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_post.py /tmp/cfd/base /tmp/cfd/wide140 /tmp/cfd/r120
Writes analysis/out/tensile/cfd.json, cfd.md and cfd_planes.png. The fine-mesh check of the base case:
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case base --res fine --iters 600 --out /tmp/cfd/base_fine
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd/base_fine map /tmp/cfd/base
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_post.py --suffix=_fine /tmp/cfd/base_fine
which writes cfd_fine.json, cfd_fine.md and cfd_planes_fine.png.
"""
from __future__ import annotations

import importlib.util
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parents[0] / "out" / "tensile"
spec = importlib.util.spec_from_file_location("cfd_post_base", HERE.parent / "cfd" / "post.py")
PB = importlib.util.module_from_spec(spec)
sys.modules["cfd_post_base"] = PB
spec.loader.exec_module(PB)
import matplotlib.pyplot as plt  # noqa: E402  (post.py has set the Agg backend and the style)

RHO = PB.RHO


def rect(x0, x1, y0, y1, z, h=1.0):
    xs = np.arange(x0 + h / 2, x1, h)
    ys = np.arange(y0 + h / 2, y1, h)
    X, Y = np.meshgrid(xs, ys)
    return np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, z)])


def union(*parts):
    return np.vstack(parts)


# regions: name -> function(z) giving sample points; and a 2-D membership test for the floor shear
def regions(case):
    if case == "r120":
        bars = [(-52.0, 52.0, yc - 6.5, yc + 6.5) for yc in (-15.0, 0.0, 15.0)]   # plates.py's layout: 13 wide, 2 apart
        return {
            "Ø75 (today's L75)": (lambda z: PB.disc(37.5, z), lambda x, y: np.hypot(x, y) < 37.5),
            "Ø110 plate": (lambda z: PB.disc(55.0, z), lambda x, y: np.hypot(x, y) < 55.0),
            "Ø120 plate": (lambda z: PB.disc(60.0, z), lambda x, y: np.hypot(x, y) < 60.0),
            "3 bar blanks 104 x 13 on Ø120": (lambda z: union(*[rect(*b, z) for b in bars]),
                                              lambda x, y: np.any([(x > b[0]) & (x < b[1]) & (y > b[2]) & (y < b[3]) for b in bars], axis=0)),
        }
    bars = [(-52.0, 52.0, yc - 6.5, yc + 6.5) for yc in (-7.5, 7.5)]
    return {
        "Ø75 (today's L75)": (lambda z: PB.disc(37.5, z), lambda x, y: np.hypot(x, y) < 37.5),
        "rectangle 112 x 34 along x": (lambda z: rect(-56, 56, -17, 17, z), lambda x, y: (np.abs(x) < 56) & (np.abs(y) < 17)),
        "2 bar blanks 104 x 13 on it": (lambda z: union(*[rect(*b, z) for b in bars]),
                                        lambda x, y: np.any([(x > b[0]) & (x < b[1]) & (y > b[2]) & (y < b[3]) for b in bars], axis=0)),
    }


def speed_stats(cs, pts):
    u = cs.U(pts)
    sp = np.hypot(u[:, 0], u[:, 1])
    return dict(mean=float(sp.mean()), min=float(sp.min()), max=float(sp.max()), cov=float(sp.std() / sp.mean()),
                frac_ge_2p5=float((sp >= 2.5).mean()), frac_ge_2=float((sp >= 2.0).mean()), frac_reversed=float((u[:, 1] > 0).mean()))


def along_flow(cs, x0, half_y, z=3.0):
    ys = np.linspace(half_y, -half_y, 3)
    u = cs.U(np.column_stack([np.full(3, x0), ys, np.full(3, z)]))
    return dict(upstream=float(np.hypot(*u[0, :2])), center=float(np.hypot(*u[1, :2])), downstream=float(np.hypot(*u[2, :2])))


def floor_shear(cs, inside):
    fl = cs.bnd["floor"]
    c = np.asarray(fl.cell_centers().points) * 1000.0
    tau = np.linalg.norm(np.asarray(fl.cell_data["wallShearStress"]), axis=1) * RHO
    s = inside(c[:, 0], c[:, 1])
    return dict(mean=float(tau[s].mean()), max=float(tau[s].max()))


def upstream_strip(cs, y_plate_edge, half_x):
    fl = cs.bnd["floor"]
    c = np.asarray(fl.cell_centers().points) * 1000.0
    tau = np.linalg.norm(np.asarray(fl.cell_data["wallShearStress"]), axis=1) * RHO
    s = (np.abs(c[:, 0]) < half_x) & (c[:, 1] > y_plate_edge + 1) & (c[:, 1] < y_plate_edge + 15)
    return dict(mean=float(tau[s].mean()), max=float(tau[s].max()))


def pressure_drop(cs):
    fl = cs.meta["fluid"]
    ip, bt = fl["inlet port"], fl["outlet boot"]
    p_in = float(cs("p", [(0.5 * (ip[0] + ip[1]), 0.5 * (ip[2] + ip[3]), 0.5 * (ip[4] + ip[5]))])[0])
    p_out = float(cs("p", [(0.5 * (bt[0] + bt[1]), 0.5 * (bt[2] + bt[3]), bt[4] + 1.0)])[0])
    return p_in - p_out


def return_flow(cs, half_x, half_y):
    X, Y, Z = np.meshgrid(*cs.ax, indexing="ij")
    s = (np.abs(X) < half_x) & (np.abs(Y) < half_y) & (Z >= 30) & (Z < 120) & cs.fluid
    return float((cs.f["Uy"][s] > 0).mean())


def plane(cs, z, ch_y, h=1.0):
    x = np.arange(-139.5, 140, h)
    y = np.arange(-ch_y / 2 + 0.5, ch_y / 2, h)
    X, Y = np.meshgrid(x, y)
    P = np.column_stack([X.ravel(), Y.ravel(), np.full(X.size, z)])
    u = cs.U(P)
    m = cs.is_fluid(P)
    return x, y, np.where(m, np.hypot(u[:, 0], u[:, 1]), np.nan).reshape(X.shape)


def main(paths, suffix=""):
    OUT.mkdir(parents=True, exist_ok=True)
    res = {}
    cases = []
    for p in paths:
        cs = PB.Case(p)
        name = cs.meta.get("tensile_case", pathlib.Path(p).name)
        ch_y = cs.meta.get("ch_y", 190.0)
        rec = dict(q_bed_lpm=cs.meta["q_lpm"], q_upper_lpm=cs.meta["upper_lpm"], cells=cs.ncells, iterations=float(cs.time),
                   ch_y_mm=ch_y, inlet_slot_mm=2 * cs.meta.get("inlet_half", 60.0), regions={})
        for rname, (pts, inside) in regions(name).items():
            r = {f"z{z:g}": speed_stats(cs, pts(z)) for z in (1.0, 3.0, 10.0)}
            r["bed_shear"] = floor_shear(cs, inside)
            rec["regions"][rname] = r
        if name == "r120":
            rec["along_flow_x0_d120"] = along_flow(cs, 0.0, 60.0)
            rec["along_flow_x50_bars"] = along_flow(cs, 50.0, 21.5)
            rec["upstream_strip"] = upstream_strip(cs, 60.0, 50.0)
            rec["return_flow_over_plate_z30_120"] = return_flow(cs, 60.0, 60.0)
        else:
            rec["along_flow_x0_rect"] = along_flow(cs, 0.0, 17.0)
            rec["along_flow_x50_rect"] = along_flow(cs, 50.0, 17.0)
            rec["along_flow_x0_d75"] = along_flow(cs, 0.0, 37.5)
            rec["upstream_strip"] = upstream_strip(cs, 37.5, 50.0)
            rec["upstream_strip_rect"] = upstream_strip(cs, 17.0, 56.0)
            rec["return_flow_over_plate_z30_120"] = return_flow(cs, 56.0, 17.0)
        rec["under_slide_z121"] = PB.window_stats(cs)["z121"]
        rec["pressure_drop_Pa"] = pressure_drop(cs)
        res[name] = rec
        cases.append((name, cs, ch_y))
        print(name, json.dumps({k: rec["regions"][k]["z3"] for k in rec["regions"]}, indent=0)[:900])
    (OUT / f"cfd{suffix}.json").write_text(json.dumps(res, indent=1))

    # markdown
    mesh = " and ".join(sorted({cs.meta.get("res", "coarse") for _, cs, _ in cases}))
    L = [f"# Cross-flow over the tensile-bar plates ({mesh} mesh, screened layout with the upper slot)", "",
         "Written by `analysis/tensile/cfd_post.py` from the cases of `analysis/tensile/cfd_cases.py` (issue #338). "
         "Horizontal gas speed (m/s) sampled 1, 3 and 10 mm above the powder; bed shear on the floor (Pa).", ""]
    for name, rec in res.items():
        L += [f"## {name}: {rec['q_bed_lpm']:.0f} + {rec['q_upper_lpm']:.0f} L/min, chamber {rec['ch_y_mm']:.0f} mm deep, "
              f"inlet slot {rec['inlet_slot_mm']:.0f} mm, {rec['cells']} cells, {rec['iterations']:.0f} iterations", "",
              "| Region | 1 mm mean | 3 mm mean (min–max), CoV | share ≥ 2.5 m/s at 3 mm | 10 mm mean (min–max) | bed shear mean / max |",
              "|---|---|---|---|---|---|"]
        for rname, r in rec["regions"].items():
            L.append(f"| {rname} | {r['z1']['mean']:.2f} | {r['z3']['mean']:.2f} ({r['z3']['min']:.2f}–{r['z3']['max']:.2f}), "
                     f"{100 * r['z3']['cov']:.0f} % | {100 * r['z3']['frac_ge_2p5']:.0f} % | {r['z10']['mean']:.2f} "
                     f"({r['z10']['min']:.2f}–{r['z10']['max']:.2f}) | {r['bed_shear']['mean']:.3f} / {r['bed_shear']['max']:.3f} |")
        extra = {k: v for k, v in rec.items() if k.startswith("along") or k.startswith("upstream") or k.startswith("return") or k.startswith("under") or k.startswith("pressure")}
        L += ["", "```", json.dumps(extra, indent=1), "```", ""]
    (OUT / f"cfd{suffix}.md").write_text("\n".join(L) + "\n")

    # figure: speed at 3 mm, one panel a case, with the plates and blanks drawn
    fig, axs = plt.subplots(1, len(cases), figsize=(5.2 * len(cases), 4.6), squeeze=False)
    for ax, (name, cs, ch_y) in zip(axs[0], cases):
        x, y, S = plane(cs, 3.0, ch_y)
        im = ax.pcolormesh(x, y, S, vmin=0, vmax=4.0, cmap="viridis", shading="auto")
        t = np.linspace(0, 2 * math.pi, 200)
        if name == "r120":
            for r_ in (55.0, 60.0):
                ax.plot(r_ * np.cos(t), r_ * np.sin(t), color="w", lw=1.0, ls="--" if r_ == 55 else "-")
            for yc in (-15.0, 0.0, 15.0):
                ax.add_patch(plt.Rectangle((-52, yc - 6.5), 104, 13, fill=False, ec="#eb6834", lw=1.2))
        else:
            ax.plot(37.5 * np.cos(t), 37.5 * np.sin(t), color="w", lw=0.8, ls=":")
            ax.add_patch(plt.Rectangle((-56, -17), 112, 34, fill=False, ec="w", lw=1.0))
            for yc in (-7.5, 7.5):
                ax.add_patch(plt.Rectangle((-52, yc - 6.5), 104, 13, fill=False, ec="#eb6834", lw=1.2))
        rec = res[name]
        ax.set_title(f"{name}, {cs.meta.get('res', 'coarse')} mesh\n{rec['q_bed_lpm']:.0f} + {rec['q_upper_lpm']:.0f} L/min, "
                     "3 mm above the powder", fontsize=9)
        ax.set_aspect("equal")
        ax.set_xlabel("x (mm), recoat direction")
        ax.set_ylabel("y (mm); gas flows in -y")
    fig.colorbar(im, ax=axs[0].tolist(), label="horizontal speed (m/s)", shrink=0.8)
    fig.savefig(OUT / f"cfd_planes{suffix}.png", dpi=130, bbox_inches="tight")
    print("wrote", OUT / f"cfd{suffix}.json", OUT / f"cfd{suffix}.md", OUT / f"cfd_planes{suffix}.png")


if __name__ == "__main__":
    # --suffix=_fine writes cfd_fine.json, cfd_fine.md and cfd_planes_fine.png, leaving the coarse results alone
    _args = sys.argv[1:]
    _suffix = next((a.split("=", 1)[1] for a in _args if a.startswith("--suffix=")), "")
    main([a for a in _args if not a.startswith("--suffix=")], _suffix)
