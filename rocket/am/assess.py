"""Metal-AM candidate scoring for every part, with a build-envelope check on its minimum oriented bounding box.

    python am/assess.py      # writes out/am_candidates.json, out/am_candidates.md, img/am_scores.png

Score (0-100) = 100/3 * (0.30 G + 0.25 C + 0.30 B + 0.15 M) - 5 * X, each criterion 0-3:
  G  geometry conventional machining can't make (internal channels, manifolds, lattices)
  C  consolidation (parts, joints and seals one print replaces)
  B  performance pay-off (mass, heat transfer, flow, leak paths)
  M  alloy readiness (qualified AM powder and published properties for this service)
  X  penalty: post-processing / qualification burden (powder removal, sealing faces, LOX compatibility, CT)
Verdict: >= 60 strong candidate, >= 30 worth a trade study ("possible"), else keep conventional.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

W = dict(G=0.30, C=0.25, B=0.30, M=0.15)

# key: (process, alloy, G, C, B, M, X, conventional baseline, why)
TABLE = {
    "chamber": ("LPBF (or LPBF liner + DED jacket)", "GRCop-42; alt. CuCrZr, IN718", 3, 3, 3, 2, 2,
                "milled-slot liner + electroformed or brazed jacket, separate manifold and fittings",
                "48 internal coolant channels that narrow through the throat, the inlet manifold and the fuel elbow "
                "print as one part. With these channels GRCop-42 runs the hot wall at 511 K, IN718 at 770 K (both "
                "under 1000 K; copper sees ~9x less thermal strain), the lab's AlSi10Mg goes past its ~500 K limit "
                "(analysis/regen.py)"),
    "injector": ("LPBF", "Inconel 718; alt. 316L", 3, 3, 2, 3, 2,
                 "machined body, faceplate, manifold rings, brazed or welded",
                 "LOX dome, fuel ring manifold, faceplate and bolting flange in one body; print orifices undersize, "
                 "then drill/EDM and water-flow to final"),
    "igniter": ("LPBF", "Inconel 718", 3, 2, 1, 3, 1, "machined body with drilled cross-ports",
                "small part with internal mixing passages and spark-plug port; cheap to print several"),
    "thrust_structure": ("LPBF", "AlSi10Mg; alt. Scalmalloy, Ti-6Al-4V", 2, 2, 3, 3, 1,
                         "machined rings + tube struts + clevis fittings, 30+ fasteners",
                         "truss nodes and coupler ring in one part; at 5.1 kN the FEA gives 27 MPa peak, so the "
                         "lab's own AlSi10Mg is enough (MS +5.8 on yield) and the struts can be slimmed further"),
    "press_manifold": ("LPBF", "316L; alt. Ti-6Al-4V", 3, 3, 2, 3, 2,
                       "regulator + 2 check valves + tees + fill, relief and transducer fittings (~15 joints)",
                       "internal passages replace a fitting tree: fewer leak paths and less volume; oxygen-service "
                       "cleaning of internal passages needs a plan. (The CAD block is an envelope; a printed body "
                       "would be a fraction of its 2.3 kg)"),
    "fuel_aft_bulkhead": ("LPBF", "AlSi10Mg; alt. Scalmalloy", 1, 1, 2, 2, 2, "machined 6061 plug",
                          "rib-stiffened web and integral port bosses could save ~30-40 % mass; O-ring lands must "
                          "be machined after printing"),
    "fuel_fwd_bulkhead": ("LPBF", "AlSi10Mg; alt. Scalmalloy", 1, 1, 2, 2, 2, "machined 6061 plug",
                          "as the aft bulkhead"),
    "lox_aft_bulkhead": ("LPBF", "AlSi10Mg; alt. Scalmalloy", 1, 1, 2, 2, 2,
                         "machined 6061 plug + welded anti-vortex baffle",
                         "anti-vortex baffle prints integral; needs cryogenic tensile and LOX-compatibility "
                         "(impact) testing of the printed alloy first (see #254)"),
    "lox_fwd_bulkhead": ("LPBF", "AlSi10Mg; alt. Scalmalloy", 1, 1, 2, 2, 2, "machined 6061 plug",
                         "as the LOX aft bulkhead"),
    "mov": ("LPBF", "316L", 2, 2, 1, 3, 2, "bought ball valve + actuator bracket",
            "printed body with integral actuator mount and line bosses; ball and seats stay conventional"),
    "mfv": ("LPBF", "316L", 2, 2, 1, 3, 2, "bought ball valve + actuator bracket", "as the MOV"),
    "valve_bracket": ("LPBF", "AlSi10Mg", 1, 1, 1, 3, 0, "machined ring + bolted arms", "topology-optimised arms"),
    "copv_cradles": ("LPBF", "AlSi10Mg", 1, 1, 1, 3, 0, "machined rings + clamp straps", "lattice spokes"),
    "fin_brackets": ("LPBF", "AlSi10Mg", 1, 2, 1, 3, 0, "8 angle brackets + 32 fasteners",
                     "4 printed root fittings would replace 8 brackets"),
    "avionics_bulkheads": ("LPBF (or polymer)", "AlSi10Mg", 1, 1, 1, 3, 0, "machined plates",
                           "polymer AM usually wins here"),
    "nose_tip": ("LPBF", "Ti-6Al-4V", 1, 0, 1, 3, 0, "turned aluminium or steel tip",
                 "small, heat-tolerant; low value"),
}
CONVENTIONAL_WHY = {
    "airframe": "tube or plate stock, or composite layup, is cheaper and lighter",
    "fuel tank": "tube stock; printing an 8 in tube is slower and heavier than buying it",
    "LOX tank": "tube stock; printing an 8 in tube is slower and heavier than buying it",
    "feed system": "tube, bellows and fittings are catalogue parts",
    "pressurization": "bought (COPV, vent valve) or tube",
    "fasteners": "catalogue fasteners",
    "recovery": "soft goods and catalogue hardware",
    "avionics": "electronics and composite",
    "nose": "composite shell",
    "structure": "catalogue or machined",
}


def obb_extents(stl):
    m = trimesh.load(stl, force="mesh")
    try:
        _, ext = trimesh.bounds.oriented_bounds(m)
    except Exception:  # noqa: BLE001
        ext = m.bounding_box_oriented.primitive.extents
    return sorted(float(e) for e in ext)


def fits(ext, pr):
    a, b, c = ext
    if pr["kind"] == "box":
        dims = sorted([pr["x"], pr["y"], pr["z"]])
        return a <= dims[0] and b <= dims[1] and c <= dims[2]
    # round plate: some face of the box within the circle, remaining edge within the height
    for (u, v, w) in ((a, b, c), (a, c, b), (b, c, a)):
        if np.hypot(u, v) <= pr["d"] and w <= pr["h"]:
            return True
    return False


def score(G, C, B, M, X):
    return 100.0 / 3.0 * (W["G"] * G + W["C"] * C + W["B"] * B + W["M"] * M) - 5.0 * X


def verdict(s):
    return "strong" if s >= 60 else ("possible" if s >= 30 else "no")


def main():
    meta = json.loads((P.OUT / "parts.json").read_text())
    rows = []
    for m in meta:
        k = m["key"]
        ext = obb_extents(P.OUT / "cache" / f"{k}.stl")
        if k in TABLE:
            proc, alloy, G, C, B, Mv, X, base, why = TABLE[k]
        else:
            proc, alloy, G, C, B, Mv, X, base, why = ("conventional", m["material"], 0, 0, 0, 2, 0, "-",
                                                      CONVENTIONAL_WHY.get(m["subsystem"], "conventional"))
        sc = score(G, C, B, Mv, X)
        v = verdict(sc)
        f = {name: fits(ext, pr) for name, pr in P.PRINTERS.items()} if k in TABLE else {}
        rows.append(dict(key=k, name=m["name"], subsystem=m["subsystem"], verdict=v, model_verdict=m["am"],
                         score=round(sc, 1), G=G, C=C, B=B, M=Mv, X=X, process=proc, alloy=alloy, baseline=base,
                         why=why, mass_kg=m["mass_kg"], obb_mm=[round(e, 1) for e in ext], fits=f, qty=m["qty"]))
    mismatch = [r["key"] for r in rows if r["verdict"] != r["model_verdict"]]
    rows.sort(key=lambda r: -r["score"])
    (P.OUT / "am_candidates.json").write_text(json.dumps(dict(rows=rows, weights=W, mismatch=mismatch), indent=1))

    pr_short = {"AconityMINI (U of Utah, Ø140 plate)": "MINI", "AconityMIDI (U of Utah, Ø170 plate)": "MIDI",
                "Concept Laser M2 (BYU)": "M2", "EOS M 290 class": "M290", "EOS M 400 class": "M400",
                "Large-format DED (blown powder / wire)": "DED"}
    L = ["# Metal-AM candidates", "",
         "Score = 100/3 × (0.30 G + 0.25 C + 0.30 B + 0.15 M) − 5 X, criteria 0–3 (see `am/assess.py`). "
         "≥ 60 strong, ≥ 30 trade study, else conventional. Build envelopes: "
         + ", ".join(f"{v} = {k}" for k, v in pr_short.items()) + ".", "",
         "| Part | Verdict | Score | Process | Alloy | Mass (kg) | Min. bounding box (mm) | Fits | Why |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["key"] not in TABLE:
            continue
        fit = " ".join(pr_short[n] for n, ok in r["fits"].items() if ok) or "none"
        L.append(f"| {r['name']} | {r['verdict']} | {r['score']:.0f} | {r['process']} | {r['alloy']} | "
                 f"{r['mass_kg']:.2f} | {' × '.join(f'{e:.0f}' for e in r['obb_mm'])} | {fit} | {r['why']} |")
    L += ["", "Conventional parts (score < 30):", ""]
    L += [f"- {r['name']}: {r['why']}" for r in rows if r["key"] not in TABLE]
    if mismatch:
        L += ["", f"Verdict differs from the model's colour tag for: {', '.join(mismatch)}"]
    (P.OUT / "am_candidates.md").write_text("\n".join(L) + "\n")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    P.mpl_style()
    cand = [r for r in rows if r["key"] in TABLE][::-1]
    fig, ax = plt.subplots(figsize=(8.6, 0.34 * len(cand) + 1.3))
    lab = {"strong": "strong candidate (≥ 60)", "possible": "trade study (30–60)", "no": "conventional"}
    seen = set()
    for i, r in enumerate(cand):
        c = P.AM_COLORS[r["verdict"]]
        ax.barh(i, r["score"], color=c, height=0.62, label=None if r["verdict"] in seen else lab[r["verdict"]])
        seen.add(r["verdict"])
        ax.text(r["score"] + 1, i, f"{r['score']:.0f}", va="center", fontsize=8.5, color=P.INK)
    ax.set_yticks(range(len(cand)))
    ax.set_yticklabels([r["name"].split(" (")[0].split(",")[0].split(":")[0] for r in cand], fontsize=9)
    ax.set_axisbelow(True)
    for x0 in (30, 60):
        ax.axvline(x0, color=P.AXIS, lw=1, ls="--")
    ax.set_xlim(0, 100)
    ax.set_xlabel("metal-AM score")
    ax.grid(axis="y", visible=False)
    ax.set_title("Which parts to print in metal", loc="left")
    ax.legend(loc="lower right", fontsize=8.5)
    fig.savefig(P.IMG / "am_scores.png")
    plt.close(fig)
    n_strong = sum(r["verdict"] == "strong" for r in rows)
    print(f"{n_strong} strong, {sum(r['verdict'] == 'possible' for r in rows)} possible; mismatch {mismatch}")


if __name__ == "__main__":
    main()
