"""Build the model once, cache every part (BREP + STL), export STEP/STL, and compute mass properties.

    python cad/build.py      # ~3-4 min; writes out/cache/*, out/parts.json, out/mass_properties.json,
                             # out/rocket.step, out/stl/<subsystem>.stl

Downstream scripts (interference.py, am/assess.py, analysis/*, viz/*) read the cache instead of rebuilding.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import cadquery as cq
import numpy as np
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import params as P  # noqa: E402
from model import STEPS, build  # noqa: E402

CACHE = P.OUT / "cache"
STL = P.OUT / "stl"


def vol_props(shape):
    pr = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape.wrapped, pr)
    c = pr.CentreOfMass()
    m = pr.MatrixOfInertia()                       # about the centre of mass, unit density (mm^5)
    inertia = np.array([[m.Value(i, j) for j in (1, 2, 3)] for i in (1, 2, 3)])
    return pr.Mass(), np.array([c.X(), c.Y(), c.Z()]), inertia


def load_parts():
    """Metadata + cached shapes, in assembly order."""
    meta = json.loads((P.OUT / "parts.json").read_text())
    for m in meta:
        m["shape"] = cq.Shape.importBrep(str(CACHE / f"{m['key']}.brep"))
    return meta


def main():
    t0 = time.time()
    parts, s = build()
    print(f"built {len(parts)} parts in {time.time() - t0:.0f} s")
    CACHE.mkdir(parents=True, exist_ok=True)
    STL.mkdir(parents=True, exist_ok=True)
    meta, rows = [], []
    tot_m, tot_mz = 0.0, np.zeros(3)
    for p in parts:
        sh = p.shape
        sh.exportBrep(str(CACHE / f"{p.key}.brep"))
        cq.exporters.export(sh, str(CACHE / f"{p.key}.stl"), tolerance=0.08, angularTolerance=0.15)
        v, c, I1 = vol_props(sh)                       # mm3, mm, mm5
        rho = P.MATERIALS[p.material]["rho"]           # kg/m3
        m_geo = v * 1e-9 * rho
        m = p.mass_kg if p.mass_kg is not None else m_geo
        scale = (m / m_geo) if m_geo > 0 else 0.0
        inertia = I1 * 1e-9 * rho * scale * 1e-6       # kg m2 about own CG
        bb = sh.BoundingBox()
        meta.append(dict(key=p.key, name=p.name, subsystem=p.subsystem, material=p.material, am=p.am, step=p.step,
                         step_label=STEPS[p.step], insert=list(p.insert), explode=p.explode, qty=p.qty,
                         notes=p.notes, volume_cm3=v / 1e3, mass_kg=m, cg_mm=c.tolist(),
                         inertia_kgm2=inertia.tolist(),
                         bbox_mm=[bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax]))
        tot_m += m
        tot_mz += m * c
    cg = tot_mz / tot_m
    I = np.zeros((3, 3))
    for d in meta:
        r = (np.array(d["cg_mm"]) - cg) * 1e-3
        I += np.array(d["inertia_kgm2"]) + d["mass_kg"] * (np.dot(r, r) * np.eye(3) - np.outer(r, r))
    (P.OUT / "parts.json").write_text(json.dumps(meta, indent=1))
    st = {k: (v if not isinstance(v, (np.ndarray, dict, tuple)) else None) for k, v in s.items()}
    st = {k: v for k, v in st.items() if v is not None}
    by_sub = {}
    for d in meta:
        by_sub[d["subsystem"]] = by_sub.get(d["subsystem"], 0.0) + d["mass_kg"]
    am_mass = {k: sum(d["mass_kg"] for d in meta if d["am"] == k) for k in ("strong", "possible", "no")}
    E = P.engine_result()
    mp = dict(dry_mass_kg=tot_m, dry_cg_mm=cg.tolist(), dry_inertia_kgm2_about_cg=I.tolist(),
              by_subsystem_kg=by_sub, by_am_verdict_kg=am_mass,
              propellant_kg=dict(lox=E["propellant"]["m_ox"], fuel=E["propellant"]["m_fuel"]),
              length_mm=s["Z_TIP"], stations_mm=st)
    (P.OUT / "mass_properties.json").write_text(json.dumps(mp, indent=1))

    # STEP of the whole assembly (one solid per part, named) and per-subsystem STLs for GitHub's 3-D viewer
    asm = cq.Assembly(name="sounding_rocket")
    for p in parts:
        asm.add(p.shape, name=p.key, color=cq.Color(P.MATERIALS[p.material]["color"]))
    asm.export(str(P.OUT / "cache" / "rocket.step"))
    subs = {}
    for p in parts:
        subs.setdefault(p.subsystem, []).append(p.shape)
    for sub, shapes in subs.items():
        cq.exporters.export(cq.Compound.makeCompound(shapes), str(STL / f"{sub.replace(' ', '_')}.stl"),
                            tolerance=0.3, angularTolerance=0.4)
    print(f"dry mass {tot_m:.1f} kg, CG {cg[2]:.0f} mm from the nozzle exit; length {s['Z_TIP']:.0f} mm; "
          f"{time.time() - t0:.0f} s")
    for k, v in sorted(by_sub.items(), key=lambda kv: -kv[1]):
        print(f"  {k:16s} {v:6.2f} kg")


if __name__ == "__main__":
    main()
