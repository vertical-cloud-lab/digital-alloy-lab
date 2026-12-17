"""Waist, focus and catchment from a finished DPMFoam stream case (make_case.py). Standard library only.

    python post.py <case dir>  > post.json

Reads the particleCollector rings (postProcessing/lagrangian/kinematicCloud/coll_z*/<time>/particleCollector.dat,
last row = mass collected since the start of injection) and log.DPMFoam (mass injected). For every plane: the
D86 diameter (smallest circle holding 86 % of the mass that crossed the plane inside r = 10 mm) and the mass
fraction inside pool diameters of 1, 2 and 3 mm. The focus is the plane with the smallest D86 (parabolic
refinement). Planes above the substrate stand in for a substrate placed that much closer to the nozzle
(standoff error -z); runs S08/S09 cover the other sign. Compare with ../../stream-gas/out/stream_results.json.
"""
import glob
import json
import os
import re
import sys


def plane_profile(path, radii):
    """Rows are 'time bin mass massFlowRate' (one per bin and write time); keep the latest time."""
    rows = []
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        v = line.split()
        if len(v) >= 3:
            rows.append((float(v[0]), int(float(v[1])), float(v[2])))
    if not rows:
        return None
    t = max(r[0] for r in rows)
    last = {b: m for tt, b, m in rows if tt == t}
    nb = max(last) + 1
    nsec = max(1, nb // len(radii))
    ring = [sum(last.get(b, 0.0) for b in range(r * nsec, (r + 1) * nsec)) for r in range(len(radii))]
    return t, ring


def radius_holding(frac, radii, ring):
    tot = sum(ring)
    if tot <= 0:
        return float("nan")
    c, prev_r, prev_c = 0.0, 0.0, 0.0
    for r, m in zip(radii, ring):
        c += m
        if c >= frac * tot:
            return prev_r + (r - prev_r) * (frac * tot - prev_c) / max(c - prev_c, 1e-300)
        prev_r, prev_c = r, c
    return radii[-1]


def inside(rp, radii, ring):
    c, prev_r = 0.0, 0.0
    for r, m in zip(radii, ring):
        if r <= rp + 1e-12:
            c += m
        elif prev_r < rp:
            c += m * (rp ** 2 - prev_r ** 2) / (r ** 2 - prev_r ** 2)  # uniform flux inside the ring
        prev_r = r
    return c


def injected_mass(log):
    if not os.path.exists(log):
        return float("nan")
    last = {}
    cur = None
    for line in open(log):
        m = re.match(r"\s+Injector (\S+):", line)
        if m:
            cur = m.group(1)
        m = re.match(r"\s+- mass introduced\s+=\s+(\S+)", line)
        if m and cur:
            last[cur] = float(m.group(1))
    return sum(last.values()) if last else float("nan")


def main(case):
    info = json.load(open(os.path.join(case, "case_info.json")))
    radii = info["collector_radii_m"]
    m_inj = injected_mass(os.path.join(case, "log.DPMFoam"))
    planes = []
    for z in info["planes_mm"]:
        tag = "coll_z" + str(z).replace(".", "p")
        files = sorted(glob.glob(os.path.join(case, "postProcessing", "lagrangian", "*", tag, "*",
                                              "particleCollector.dat")), key=lambda f: float(f.split(os.sep)[-2]))
        if not files:
            continue
        pr = plane_profile(files[-1], radii)
        if not pr:
            continue
        t, ring = pr
        tot = sum(ring)
        planes.append(dict(z_mm=z, t=t, mass_in_10mm=tot, D86_mm=2e3 * radius_holding(0.86, radii, ring),
                           catch_of_injected={f"{d}mm": inside(d * 5e-4, radii, ring) / m_inj for d in (1, 2, 3)},
                           catch_of_crossing={f"{d}mm": inside(d * 5e-4, radii, ring) / tot if tot else float("nan")
                                              for d in (1, 2, 3)}))
    focus = None
    good = [p for p in planes if p["D86_mm"] == p["D86_mm"]]
    if len(good) >= 3:
        i = min(range(len(good)), key=lambda k: good[k]["D86_mm"])
        i = min(max(i, 1), len(good) - 2)
        (z0, d0), (z1, d1), (z2, d2) = [(good[k]["z_mm"], good[k]["D86_mm"]) for k in (i - 1, i, i + 1)]
        den = (z0 - z1) * (z0 - z2) * (z1 - z2)
        a = (z2 * (d1 - d0) + z1 * (d0 - d2) + z0 * (d2 - d1)) / den
        b = (z2 ** 2 * (d0 - d1) + z1 ** 2 * (d2 - d0) + z0 ** 2 * (d1 - d2)) / den
        zf = -b / (2 * a) if a > 0 else z1
        focus = dict(z_above_substrate_mm=zf, below_exit_mm=info["standoff_m"] * 1e3 - zf,
                     D86_min_mm=min(p["D86_mm"] for p in good))
    out = dict(id=info["id"], kind=info["kind"], mesh=info["mesh"], carrier_lpm=info["carrier_lpm_std"],
               shield_lpm=info["shield_lpm_std"], mass_injected_kg=m_inj, focus=focus, planes=planes)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
