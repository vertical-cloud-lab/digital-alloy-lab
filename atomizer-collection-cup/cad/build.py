"""Build every assembly, export STEP, and check it: interference, mass, room under the cone, removal.

    python cad/build.py            # writes cad/out/*.step, cad/out/checks.json and cad/out/checks.md

Interference: exact OpenCascade booleans between every pair of parts in an assembly, plus each part
against the machine's cone section. Anything above 1 mm3 is reported. The O-rings are drawn squashed
to their compressed height, so they touch the flanges without overlapping.
Removal: the cup has to drop straight down far enough for the centring ring to clear (ring
thickness + 3 mm), then slide out sideways, so the room under it must be at least that.
Room: the floor is at params.Z_FLOOR (the cone's sealing face measured 240 mm above it, 2026-12-04), and
each cup's lowest point must stay FLOOR_CLEARANCE_MIN above it.
Charge: for B and B', the puck plus an 816 g pile of shot (60 % dense, in the liner) against the pot's
depth under the tri-clamp gasket.
"""

import itertools
import json
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402
import parts as PT  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)

DENSITY = {"316L": 8000, "304": 8000, "A2": 8000, "weld": 8000, "borosilicate": 2230, "fused_quartz": 2200,
           "EPDM": 1150, "FKM": 1850, "plastic": 1200, "TC": 8000}

ASSEMBLIES = {
    "stock": lambda: PT.joint_hardware() + PT.stock_cup(),
    "option_a": lambda: PT.joint_hardware() + PT.option_a(),
    "option_b": lambda: PT.joint_hardware() + PT.option_b(),
    "option_c": lambda: PT.joint_hardware() + PT.option_c(),
    "option_b_adapter": lambda: PT.joint_hardware() + PT.option_b(adapter=True),     # B', the build
}


def charge_check(mass_g=816.0, frac=0.60):
    """Where an 816 g pile of shot stands in each B pot, against the tri-clamp gasket above it (mm, cm3)."""
    import math
    b = P.B
    out = {}
    for name, fn in (("B (welded upper part)", PT.b_split_profiles), ("B' (turned adapter)", PT.b_adapter_profiles)):
        _, _, _, z = fn(recess=False)
        r_l = b["liner_od"] / 2 - b["liner_wall"]
        z_puck_top = z["floor"] + 0.2 + b["puck_h"]
        h = mass_g * 1e-3 / (P.SHOT["rho"] * frac * math.pi * (r_l * 1e-3) ** 2) * 1e3
        z_gk = z["z_fB"]
        z_liner_top = z.get("z_liner_top", z["z_fB"] - b.get("liner_gap_top", 3.0))
        out[name] = {"pot_depth_under_gasket_mm": round(z_gk - z["floor"], 1),
                     "puck_plus_pile_mm": round(z_puck_top + h - z["floor"], 1),
                     "pile_top_to_gasket_mm": round(z_gk - (z_puck_top + h), 1),
                     "liner_volume_above_puck_cm3": round(math.pi * r_l ** 2 * (z_liner_top - z_puck_top) / 1e3),
                     "holds_816_g_in_liner": bool(z_puck_top + h <= z_liner_top)}
    return out

# pairs that are meant to touch along a face or a line (contact, not interference)
TOUCH_OK = ("weld bead", "thermocouple", "band clamp")


def overlap(a, b):
    bb = a.BoundingBox()
    cc = b.BoundingBox()
    if (bb.xmax < cc.xmin or cc.xmax < bb.xmin or bb.ymax < cc.ymin or cc.ymax < bb.ymin
            or bb.zmax < cc.zmin or cc.zmax < bb.zmin):
        return 0.0
    try:
        return a.intersect(b).Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


def check(name, parts, cone):
    rows = []
    for (n1, s1, _, _), (n2, s2, _, _) in itertools.combinations(parts, 2):
        if any(t in n1 or t in n2 for t in TOUCH_OK):
            continue
        v = overlap(s1, s2)
        if not v <= 1.0:
            rows.append({"a": n1, "b": n2, "mm3": round(v, 1)})
    for n1, s1, _, _ in parts:
        for n2, s2, _, _ in cone:
            v = overlap(s1, s2)
            if not v <= 1.0:
                rows.append({"a": n1, "b": "machine: " + n2, "mm3": round(v, 1)})
    return rows


def main():
    cone = PT.cone_section()
    report = {"joint": P.JOINT.name, "z_joint_face_mm": P.Z_JOINT_FACE, "assemblies": {}}
    for name, fn in ASSEMBLIES.items():
        parts = fn()
        mass = sum(s.Volume() * 1e-9 * DENSITY.get(mat, 8000) for _, s, _, mat in parts)
        zmin = min(s.BoundingBox().zmin for _, s, _, _ in parts)
        rmax = max(max(abs(s.BoundingBox().xmax), abs(s.BoundingBox().xmin), abs(s.BoundingBox().ymax),
                       abs(s.BoundingBox().ymin)) for _, s, _, _ in parts)
        room = zmin - P.Z_FLOOR                # gap between the cup's lowest point and the floor
        need = P.JOINT.ring_thk + 3.0          # the drop that frees the centring ring
        # new builds keep FLOOR_CLEARANCE_MIN; the stock cup and C (the stock cup's height) are existing hardware,
        # judged by the drop alone
        rule = need if name in ("stock", "option_c") else max(P.FLOOR_CLEARANCE_MIN, need)
        inter = check(name, parts, cone)
        asm = cq.Assembly(name=name)
        for i, (n, s, col, mat) in enumerate(parts):
            asm.add(s, name=f"{i:02d}_{n}".replace(" ", "_").replace(":", "")[:60], color=cq.Color(*col))
        asm.save(str(OUT / f"{name}.step"))
        report["assemblies"][name] = {
            "parts": len(parts), "mass_kg": round(mass, 2), "lowest_point_z_mm": round(zmin, 1),
            "length_below_joint_mm": round(-zmin, 1), "max_radius_mm": round(rmax, 1),
            "gap_to_floor_mm": round(room, 1), "drop_needed_to_remove_mm": need, "fit_rule_mm": rule,
            "fits": room >= rule, "interferences": inter,
        }
        print(name, report["assemblies"][name]["mass_kg"], "kg", len(inter), "interferences", flush=True)
    full = cq.Assembly(name="machine_cone")
    for i, (n, s, col, mat) in enumerate(cone):
        full.add(s, name=f"{i:02d}_{n}".replace(" ", "_")[:60], color=cq.Color(*col))
    full.save(str(OUT / "machine_cone_section.step"))
    report["capacity_cm3"] = {k: round(v) for k, v in P.option_capacity_cm3().items()}
    report["charge_816g"] = charge_check()
    (OUT / "checks.json").write_text(json.dumps(report, indent=2) + "\n")
    lines = [f"# CAD checks ({P.JOINT.name} joint, cone's sealing face {P.Z_JOINT_FACE:.0f} mm above the floor)\n",
             f"Room measured 2026-12-04 (Gage's safe value; the photo reads {P.Z_JOINT_FACE_PHOTO:.0f}). A new cup (A, B, "
             f"B') fits if its lowest point stays at least {P.FLOOR_CLEARANCE_MIN:.0f} mm above the floor. The stock cup "
             f"and C, which keeps the stock cup's height, are judged by the {P.JOINT.ring_thk + 3.0:.0f} mm drop that "
             "frees the centring ring. The stock cup's 234 mm is a photo estimate (params.STOCK): it does come off the "
             "machine, so it is shorter than that or the face sits nearer the photo's reading.\n",
             "| Assembly | Parts | Mass (kg) | Length below joint (mm) | Gap to floor (mm) | Needs (mm) | Fits | "
             "Interferences |",
             "|---|---:|---:|---:|---:|---:|---|---|"]
    for n, r in report["assemblies"].items():
        it = "none" if not r["interferences"] else "; ".join(f"{x['a']} / {x['b']} {x['mm3']} mm3"
                                                           for x in r["interferences"])
        lines.append(f"| {n} | {r['parts']} | {r['mass_kg']} | {r['length_below_joint_mm']} | "
                     f"{r['gap_to_floor_mm']} | {r['fit_rule_mm']:.0f} | {'yes' if r['fits'] else '**no**'} | {it} |")
    lines.append("\nUsable volume (cm3): " + ", ".join(f"{k} {v}" for k, v in report["capacity_cm3"].items()))
    lines += ["\n## An 816 g charge of shot in each B pot\n",
              "Puck on the floor, the pile 60 % dense inside the liner. The gasket is the pot's ferrule face.\n",
              "| Design | Pot depth under the gasket (mm) | Puck + pile (mm) | Pile top to gasket (mm) | Liner volume above "
              "the puck (cm3) | Holds 816 g in the liner |", "|---|---:|---:|---:|---:|---|"]
    for n, r in report["charge_816g"].items():
        lines.append(f"| {n} | {r['pot_depth_under_gasket_mm']} | {r['puck_plus_pile_mm']} | {r['pile_top_to_gasket_mm']} | "
                     f"{r['liner_volume_above_puck_cm3']} | {'yes' if r['holds_816_g_in_liner'] else '**no**'} |")
    (OUT / "checks.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
