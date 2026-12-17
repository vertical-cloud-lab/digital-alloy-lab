"""Part-scale distortion of FT-1T3's build (issue 503): the three 104 x 13 x 11 mm AlSi10Mg bars on the 112 x 51 x 6 mm
6061 substrate, thermo-elasto-plastic FE with layer activation in CalculiX.

Model (model; inputs labeled):
  - geometry: ft_model.T3 (repo): substrate 112 x 51 x 6, the bars at plate-local y -22.5..-9.5, -6.5..6.5, 9.5..22.5,
    x -52..52, 11 tall. A quarter model (x >= 0, y >= 0) with symmetry planes; hexahedra (C3D8I) of --h mm.
  - supports: during the build the substrate's bottom face is held in z (on the heater platen, screwed down at
    T3['sub_screws']). The bars' shrinkage bends the plate concave up, which the platen stops under the center and
    the four M3 screws stop at the ends, so a flat-held bottom is the right limit for the build (a first run with only
    the screw footprints held let the center sink 2.3 mm through the platen). The screw nodes' reactions are the
    screws' load. At the end the part is cooled to 25 C and released onto 3 point supports.
  - layers: the bars grow in lumps of --lump mm (each lump stands for lump / 0.03 layers of 30 um). Step 2k-1 adds lump k
    strain free (*MODEL CHANGE, ADD=STRAIN FREE) at the activation temperature T_act (the alloy's solidus: it carries
    no stress above it); step 2k cools it to the plate temperature. The rest of the part sits at the plate temperature
    (the heater's setpoint): the conduction time through 11 mm of aluminum (~2 s) is shorter than a layer (~5 s).
  - after the last lump: cool to 25 C (end of build), then release the screws (only 3 point supports left).
  - materials: temperature-dependent E, yield and secant expansion (AlSi10Mg as built by LPBF, 6061-T6), perfectly
    plastic with a small hardening (tables in MAT below; lit trends, est at the high end).
Outputs: the bar ends' lift during the build (the recoater's question: does the top of a finished layer rise above the
next layer's height?), the plate's bow, and the distortion after cooling and release.

    python make_distortion.py --T-plate 200 --h 1.0 --lump 1.0 --out case-T200
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib

import numpy as np

# T (C): E (GPa), yield (MPa), secant CTE (1/K, from 25 C); AlSi10Mg as-built LPBF (lit trends: Uzan 2017-type
# hot tensile data; E and yield above 400 C est), 6061-T6 (lit: ASM hot properties; above 300 C est)
MAT = {
    "AlSi10Mg": dict(T=[25, 100, 200, 300, 400, 500, 563, 600], E=[70, 68, 64, 57, 45, 25, 8, 2],
                     Y=[260, 240, 190, 120, 50, 15, 4, 1], A=[20.5e-6, 21.0e-6, 21.8e-6, 22.6e-6, 23.4e-6, 24.2e-6, 24.6e-6, 24.8e-6],
                     nu=0.33, solidus=563.0),
    "6061": dict(T=[25, 100, 200, 300, 400, 500, 582, 650], E=[69, 66, 61, 54, 43, 28, 10, 2],
                 Y=[275, 260, 215, 130, 50, 20, 5, 1], A=[22.5e-6, 23.0e-6, 23.8e-6, 24.6e-6, 25.4e-6, 26.2e-6, 26.8e-6, 27.0e-6],
                 nu=0.33, solidus=582.0),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--T-plate", type=float, default=200.0, help="C, the heater's setpoint")
    ap.add_argument("--h", type=float, default=1.0, help="element size, mm")
    ap.add_argument("--lump", type=float, default=1.0, help="layer lump, mm")
    ap.add_argument("--alloy", default="AlSi10Mg")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    h = a.h
    # quarter model coordinates (mm): x 0..56, y 0..25.5, substrate z -6..0, bars z 0..11
    def axis(breaks, h):
        pts = [breaks[0]]
        for b0, b1 in zip(breaks[:-1], breaks[1:]):
            n = max(1, math.ceil(round((b1 - b0) / h, 6)))
            pts += list(np.linspace(b0, b1, n + 1)[1:])
        return np.array(pts)
    xs = axis([0.0, 47.0, 52.0, 53.0, 56.0], h)          # bar end at 52; screw at 50 (47..53 holds Ø6)
    ys = axis([0.0, 6.5, 9.5, 16.0, 22.0, 22.5, 25.5], h)  # bars 0..6.5 and 9.5..22.5; screw y 19 (16..22)
    zs = axis([-6.0, 0.0], h)
    nl = round(11.0 / a.lump)
    zb = np.linspace(0.0, 11.0, nl + 1)
    zall = np.concatenate([zs, zb[1:]])
    nx, ny, nz = len(xs), len(ys), len(zall)
    nid = np.arange(1, nx * ny * nz + 1).reshape(nx, ny, nz)
    lines = ["*HEADING", f"FT-1T3 bars on the substrate, quarter model, T_plate {a.T_plate} C (issue 503)"]
    nsub = len(zs) - 1

    def in_bar(xc, yc):
        return xc < 52.0 and (yc < 6.5 or 9.5 < yc < 22.5)
    sub, lumps = [], [[] for _ in range(nl)]
    eid = 0
    elines = ["*ELEMENT, TYPE=C3D8I, ELSET=ALL"]
    for i in range(nx - 1):
        for j in range(ny - 1):
            xc, yc = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            for k in range(nz - 1):
                if k >= nsub and not in_bar(xc, yc):
                    continue
                eid += 1
                n = [nid[i, j, k], nid[i + 1, j, k], nid[i + 1, j + 1, k], nid[i, j + 1, k],
                     nid[i, j, k + 1], nid[i + 1, j, k + 1], nid[i + 1, j + 1, k + 1], nid[i, j + 1, k + 1]]
                elines.append(f"{eid}, " + ", ".join(map(str, n)))
                (sub if k < nsub else lumps[k - nsub]).append(eid)
    # only nodes used by elements are written
    used = set()
    for ln in elines[1:]:
        used.update(int(v) for v in ln.split(",")[1:])
    lines.append("*NODE, NSET=ALL_N")
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            for k, z in enumerate(zall):
                if nid[i, j, k] in used:
                    lines.append(f"{nid[i, j, k]}, {x:.6g}, {y:.6g}, {z:.6g}")
    lines += elines

    def nset(name, mask_fn):
        ids = [nid[i, j, k] for i in range(nx) for j in range(ny) for k in range(nz) if mask_fn(i, j, k) and nid[i, j, k] in used]
        out_ = [f"*NSET, NSET={name}"]
        for c in range(0, len(ids), 12):
            out_.append(", ".join(map(str, ids[c:c + 12])))
        return out_, ids

    def eset(name, ids):
        out_ = [f"*ELSET, ELSET={name}"]
        for c in range(0, len(ids), 12):
            out_.append(", ".join(map(str, ids[c:c + 12])))
        return out_
    lines += eset("SUB", sub)
    for k, l in enumerate(lumps):
        lines += eset(f"L{k + 1}", l)
    lines += eset("BARS", [e for l in lumps for e in l])
    s, _ = nset("XSYM", lambda i, j, k: i == 0); lines += s
    s, _ = nset("YSYM", lambda i, j, k: j == 0); lines += s
    s, scr = nset("SCREW", lambda i, j, k: k == 0 and (xs[i] - 50) ** 2 + (ys[j] - 19) ** 2 <= 3.0 ** 2 + 1e-9); lines += s
    s, _ = nset("SUBN", lambda i, j, k: k <= nsub); lines += s
    def foot(i, j):      # node inside or on the edge of a bar's footprint
        x, y = xs[i], ys[j]
        return x <= 52.0 + 1e-9 and (y <= 6.5 + 1e-9 or 9.5 - 1e-9 <= y <= 22.5 + 1e-9)
    for k in range(nl):  # lump k's nodes: its top face and its bottom face (the previous lump's top, reheated)
        s, _ = nset(f"N{k + 1}", lambda i, j, kk, k=k: kk in (nsub + k, nsub + k + 1) and foot(i, j)); lines += s
    # top-surface monitor nodes: bar end (x 52) and bar center (x 0) of the center bar (y 0) and the outer bar (y 16)
    def node_at(x, y, z):
        i, j, k = np.argmin(abs(xs - x)), np.argmin(abs(ys - y)), np.argmin(abs(zall - z))
        return int(nid[i, j, k])
    mon = {}
    for k in range(nl + 1):
        z = zb[k]
        mon[f"z{z:.2f}"] = dict(c_end=node_at(52, 0, z), c_mid=node_at(0, 0, z), o_end=node_at(52, 16, z), o_mid=node_at(0, 16, z))
    mon["plate"] = dict(corner=node_at(56, 25.5, 0), center=node_at(0, 0, -6.0), end_mid=node_at(56, 0, -6.0), screw=node_at(50, 19, -6.0))
    allmon = sorted({v for d in mon.values() for v in d.values()})
    lines += ["*NSET, NSET=MON"] + [", ".join(map(str, allmon[c:c + 12])) for c in range(0, len(allmon), 12)]
    # materials
    for name in ("AlSi10Mg", "6061"):
        m = MAT[name]
        lines += [f"*MATERIAL, NAME={name.upper()}", "*ELASTIC"]
        lines += [f"{E * 1e3:.6g}, {m['nu']}, {T}" for T, E in zip(m["T"], m["E"])]
        lines += [f"*EXPANSION, ZERO={m['solidus'] if name == a.alloy else a.T_plate}"]
        # secant CTE re-referenced: alpha_zero(T) = (alpha25(T)(T-25) - alpha25(T0)(T0-25)) / (T - T0)
        T0 = m["solidus"] if name == a.alloy else a.T_plate
        a0 = float(np.interp(T0, m["T"], m["A"]))
        for T, al in zip(m["T"], m["A"]):
            if abs(T - T0) < 1e-6:
                continue
            lines.append(f"{(al * (T - 25) - a0 * (T0 - 25)) / (T - T0):.6g}, {T}")
        lines.append("*PLASTIC")
        for T, Y in zip(m["T"], m["Y"]):
            lines += [f"{Y:.6g}, 0.0, {T}", f"{Y * 1.02 + 0.5:.6g}, 0.05, {T}"]
    lines += ["*SOLID SECTION, ELSET=SUB, MATERIAL=6061", f"*SOLID SECTION, ELSET=BARS, MATERIAL={a.alloy.upper()}"]
    s_, _ = nset("BOTTOM", lambda i, j, k: k == 0); lines += s_
    lines += ["*BOUNDARY", "XSYM, 1, 1", "YSYM, 2, 2", "BOTTOM, 3, 3"]
    Tp, Tact = a.T_plate, MAT[a.alloy]["solidus"]
    lines += ["*INITIAL CONDITIONS, TYPE=TEMPERATURE", f"ALL_N, {Tp}"]
    out_req = ["*NODE PRINT, NSET=MON", "U", "*EL PRINT, ELSET=SUB, TOTALS=ONLY", "ELSE"]
    steps = []
    # step 1: remove all bars (they are added lump by lump)
    steps += ["*STEP, INC=100", "*STATIC", "1.0, 1.0", "*MODEL CHANGE, TYPE=ELEMENT, REMOVE", "BARS", "*TEMPERATURE", f"ALL_N, {Tp}"] + out_req + ["*END STEP"]
    for k in range(1, nl + 1):
        steps += ["*STEP, INC=200", "*STATIC", "0.25, 1.0, 1e-5, 0.5", "*MODEL CHANGE, TYPE=ELEMENT, ADD=STRAIN FREE", f"L{k}",
                  "*TEMPERATURE", f"N{k}, {Tact}"] + out_req + ["*END STEP"]
        steps += ["*STEP, INC=200", "*STATIC", "0.1, 1.0, 1e-5, 0.25", "*TEMPERATURE", f"ALL_N, {Tp}"] + out_req + ["*END STEP"]
    steps += ["*STEP, INC=200", "*STATIC", "0.1, 1.0, 1e-5, 0.25", "*TEMPERATURE", "ALL_N, 25.0"] + out_req + ["*END STEP"]
    # release: keep three supports (the plate's center node and one corner pair) instead of the screws
    steps += ["*STEP, INC=200", "*STATIC", "0.25, 1.0, 1e-5, 0.5", "*BOUNDARY, OP=NEW", "XSYM, 1, 1", "YSYM, 2, 2",
              f"{mon['plate']['center']}, 3, 3"] + out_req + ["*NODE FILE", "U", "*EL FILE", "S, PEEQ", "*END STEP"]
    (out / "model.inp").write_text("\n".join(lines + steps) + "\n")
    meta = dict(T_plate_C=Tp, T_act_C=Tact, h_mm=h, lump_mm=a.lump, lumps=nl, elements=eid, nodes=len(used),
                alloy=a.alloy, monitors=mon, issue=503, kind="model (thermo-elasto-plastic FE, layer-lumped activation)")
    (out / "case_meta.json").write_text(json.dumps(meta, indent=1) + "\n")
    print(f"{out.name}: T_plate {Tp} C, {eid} elements, {nl} lumps of {a.lump} mm, h {h} mm")


if __name__ == "__main__":
    main()
