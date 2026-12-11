"""Mass and center of gravity of what the head plate (MK-09) carries, for #350's gantry FEA (#348, extension E5).

    python desktop-lpbf/fast-track/cad/vendor/laser-optics/lo_mass.py [state ...]     (default: FT-1 FT-1V)

The structural FEA (analysis/fea/ft_struct.py) hangs two masses on MK-09: the hurrySCAN at its housing's center (5.8 kg)
and the LINOS lens (1.34 kg). #348's reconstruction adds what the L3 unit really carries: its input stack (turret,
45 deg mirror block, kinematic mount, input plate), the collimator in its adapter (MK-22b), the beam tube's collar
(MK-10) on the lens, and MON4's photodiode branch on the mirror block (#353). Masses come from the makers' data where
they give one, otherwise from the drawn solid's volume times a density (marked est.; the solids are drawn full, so
these are upper bounds for hollow parts). Each part's center is its drawn solid's centroid in the model's frame
(machine x, y, z in mm; z = 0 on the substrate's top face).

Writes out/mass.json and out/mass.md next to this file.
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path.insert(0, str(CAD))
import ft_model as M  # noqa: E402

OUT = HERE / "out"
RHO = dict(al=2.70, ss=7.95, brass=8.50, rubber=1.20, sm1=1.0, glass=2.20)   # g/cm3; sm1: Thorlabs lens tubes, about 1 g/cm3 drawn full (est.)

# (name prefix, the mass: ("maker", kg), ("est.", kg) or a density key, owner, note)
ITEMS = [
    ("SCANLAB hurrySCAN 25", ("maker", 5.8), "L3", "SCANLAB hurrySCAN 25 page: 5.8 kg (without objective); its sockets, push-ins "
                                        "and labels are inside that figure"),
    ("LINOS F-Theta-Ronar", ("maker", 1.34), "L4", "LINOS datasheet: 1340 g"),
    ("hurrySCAN input turret", "al", "L3", "aluminum, drawn full (est.); the brass focus ring included as aluminum"),
    ("hurrySCAN 45 deg input-mirror block", "al", "L3", "aluminum, drawn full (est.)"),
    ("hurrySCAN input-mirror mount", "ss", "L3", "steel kinematic plate and screws (est.)"),
    ("hurrySCAN input plate's rail", "al", "L3", "aluminum (est.; #363)"),
    ("hurrySCAN input plate", "al", "L3", "aluminum (est.)"),
    ("hurrySCAN turret's lens cell", "al", "L3", "aluminum with its lens, drawn full (est.; #363)"),
    ("hurrySCAN input mirror", "glass", "L3", "fused silica Ø38 x 6 (est.; #363)"),
    ("Collimator adapter", "al", "MK-22b", "6061, as drawn"),
    ("Collimator (IPG", "ss", "L1", "stainless, drawn full (est.; IPG gives no mass)"),
    ("Collimator strain relief", "rubber", "L1", "rubber (est.)"),
    ("Beam-tube lens collar", "al", "MK-10", "6061, as drawn"),
    ("Beam-tube interlock switch", ("maker", 0.096), "S5", "Omron D4NS datasheet p. 4: approx. 96 g (D4NS-1CF, the same body as "
                                    "the -2CF); at the envelope's place on the collar (where it goes is open)"),
    ("Photodiode branch", "sm1", "MON4", "#353's: SM1 tubes, filters, lens, photodiode (est.); since #363's merge, all of "
                                         "its parts (MK-22a plate, standoffs, fold cube, cage, detector) at this density"),
]
FEA = ("SCANLAB hurrySCAN 25", "LINOS F-Theta-Ronar")            # what the FEA carries now


def measure(state):
    parts = M.build(state)
    rows, taken = [], set()
    for pre, src, owner, note in ITEMS:   # #363: every part a prefix names, each counted once (longer prefixes first)
        hit = [p for p in parts if p.name.startswith(pre) and id(p) not in taken]
        if not hit:
            continue
        taken.update(id(p) for p in hit)
        p = hit[0]
        vs = [h.shape.Volume() / 1000.0 for h in hit]                     # cm3
        vol = sum(vs)
        c = sum((h.shape.Center() * v for h, v in zip(hit, vs)), M.cq.Vector()) * (1.0 / vol)
        kg = src[1] if isinstance(src, tuple) else vol * RHO[src] / 1000.0
        rows.append(dict(part=p.name if len(hit) == 1 else f"{pre} ({len(hit)} parts)", owner=owner,
                         volume_cm3=round(vol, 1), mass_kg=round(kg, 3),
                         basis=src[0] if isinstance(src, tuple) else f"{src} {RHO[src]} g/cm3 x volume (est.)",
                         cg_mm=[round(c.x, 1), round(c.y, 1), round(c.z, 1)], note=note))

    def total(sel):
        m = sum(r["mass_kg"] for r in sel)
        cg = [sum(r["mass_kg"] * r["cg_mm"][i] for r in sel) / m for i in range(3)]
        return dict(mass_kg=round(m, 2), cg_mm=[round(v, 1) for v in cg])

    fea = total([r for r in rows if r["part"].startswith(FEA)])
    ours = total([r for r in rows if r["owner"] != "MON4"])
    allm = total(rows)
    return dict(state=state, parts=rows, fea_now=fea, with_348=ours, with_348_and_mon4=allm)


def write(res):
    OUT.mkdir(exist_ok=True)
    (OUT / "mass.json").write_text(json.dumps(res, indent=1))
    L = ["# What the head plate (MK-09) carries: mass and center of gravity (#348, for #350)", "",
         "Written by `lo_mass.py`. Frame: the model's (mm; z = 0 on the substrate's top face, +y to the back). Masses "
         "from the makers where given, else drawn volume x density (est.; full solids, so upper bounds for hollow parts).",
         ""]
    for r in res:
        L += [f"## {r['state']}", "", "| Part | Owner | Mass (kg) | Basis | CG x, y, z (mm) |", "|---|---|---:|---|---|"]
        for p in r["parts"]:
            L.append(f"| {p['part'][:70]} | {p['owner']} | {p['mass_kg']:.3f} | {p['basis']} | "
                     f"{p['cg_mm'][0]:.1f}, {p['cg_mm'][1]:.1f}, {p['cg_mm'][2]:.1f} |")
        for k, lab in (("fea_now", "the FEA's two masses (head + lens)"), ("with_348", "with #348's parts"),
                       ("with_348_and_mon4", "with #348's parts and MON4")):
            t = r[k]
            L.append(f"| **{lab}** | | **{t['mass_kg']:.2f}** | | **{t['cg_mm'][0]:.1f}, {t['cg_mm'][1]:.1f}, "
                     f"{t['cg_mm'][2]:.1f}** |")
        a, b = r["fea_now"], r["with_348_and_mon4"]
        d = [b["cg_mm"][i] - a["cg_mm"][i] for i in range(3)]
        L += ["", f"#348's parts and MON4 add {b['mass_kg'] - a['mass_kg']:.2f} kg "
                  f"({100 * (b['mass_kg'] - a['mass_kg']) / a['mass_kg']:.0f} %) and move the center by "
                  f"{d[0]:+.1f}, {d[1]:+.1f}, {d[2]:+.1f} mm (x, y, z). Not counted: the process fiber's weight below "
                  "its last support, and the head's cables and hoses (#352's).", ""]
    (OUT / "mass.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    states = sys.argv[1:] or ["FT-1", "FT-1V"]
    res = [measure(s) for s in states]
    write(res)
    for r in res:
        print(r["state"], "FEA now", r["fea_now"], "| with #348", r["with_348"], "| + MON4", r["with_348_and_mon4"], flush=True)
