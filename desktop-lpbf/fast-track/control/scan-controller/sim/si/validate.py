"""Validate fieldsolve2d.py (issue 551): exact stripline, Hammerstad-Jensen microstrip, and atlc.

    python3 validate.py            # writes out/validation.json (atlc run only if /usr/bin/atlc exists, ~1 min)
"""
from __future__ import annotations

import json
import math
import pathlib
import shutil
import struct
import subprocess
import tempfile
import time

import fieldsolve2d as fs

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def stripline_check():
    b, w, er = 1.0, 0.3, 4.4
    rows = []
    for fine in (0.01, 0.005, 0.0025, 0.00125):
        S = fs.Section(-4, 4, 0, b)
        S.top_bc = "neumann"
        S.add_diel(-4, 4, 0, b, er)
        S.add_gnd(-4, 4, 0, 0)
        S.add_gnd(-4, 4, b, b)
        S.add_cond("s", -w / 2, w / 2, b / 2, b / 2)
        S.grid(fine=fine, coarse=0.05)
        p = fs.line_params(S.capacitance(), S.capacitance(air=True))
        rows.append(dict(fine_mm=fine, Z0_fd=p["Z0"], eps_eff=p["eps_eff"]))
    exact = fs.stripline_exact(w, b, er)
    for r in rows:
        r["err_pct"] = 100 * (r["Z0_fd"] - exact) / exact
    return dict(case="zero-thickness centered stripline, w 0.3, b 1.0 mm, er 4.4", Z0_exact=exact, rows=rows,
                note="the error falls with the grid step (the strip edges' field singularity); 0.5 % at 2.5 um")


def microstrip_check():
    h, t, er = fs.STACK["pp"], fs.STACK["t_out"], fs.STACK["er_pp"]
    rows = []
    for w in (0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.60, 1.00):
        S = fs.microstrip_section([("a", 0.0, w)], soldermask=False, top_air=4.0)
        S.grid(fine=0.0025, coarse=0.1)
        p = fs.line_params(S.capacitance(), S.capacitance(air=True))
        zhj, ehj = fs.hammerstad_jensen(w, h, t, er)
        rows.append(dict(w_mm=w, Z0_fd=p["Z0"], Z0_hj=zhj, err_pct=100 * (p["Z0"] - zhj) / zhj,
                         eps_eff_fd=p["eps_eff"], eps_eff_hj=ehj))
    return dict(case=f"L1 microstrip over L2, h {h} mm, t {t} mm, er {er}, no solder mask", rows=rows,
                note="Hammerstad-Jensen (1980) with the thickness correction is quoted to ~1 % in this range")


def atlc_check(w=0.25, s=0.20, g=1.0, h=fs.STACK["pp"], t=fs.STACK["t_out"], er=fs.STACK["er_pp"], b=7):
    """Same enclosed coupled microstrip in atlc (create_bmp_for_microstrip_coupler) and in fieldsolve2d."""
    if not shutil.which("atlc"):
        return dict(skipped="atlc not installed (apt install atlc)")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="atlc_"))
    bmp = tmp / "pair.bmp"
    subprocess.run(["create_bmp_for_microstrip_coupler", "-b", str(b), str(w), str(s), str(g), str(h), str(t), "1.0",
                    str(er), str(bmp)], check=True, capture_output=True)
    # the substrate's color is a custom one: find it (not white, not pure R/G/B)
    d = bmp.read_bytes()
    off = struct.unpack("<I", d[10:14])[0]
    W = struct.unpack("<i", d[18:22])[0]
    H = struct.unpack("<i", d[22:26])[0]
    row = (W * 3 + 3) // 4 * 4
    cols = set()
    for y in range(0, H, 3):
        for x in range(0, W, 11):
            i = off + y * row + x * 3
            cols.add("%02x%02x%02x" % (d[i + 2], d[i + 1], d[i]))
    sub = [c for c in cols if c not in ("ffffff", "00ff00", "ff0000", "0000ff")]
    sub_hex = list(sub)
    t0 = time.time()
    r = subprocess.run(["atlc", *sum([["-d", f"{c}={er}"] for c in sub_hex], []), str(bmp)], capture_output=True, text=True,
                       cwd=tmp, timeout=1200)
    txt = (r.stdout or "") + (r.stderr or "")
    line = [ln for ln in txt.splitlines() if "Zdiff" in ln]
    vals = {}
    if line:
        toks = line[-1].replace("=", " = ").split()
        for i, tok in enumerate(toks):
            if tok == "=" and i > 0:
                try:
                    vals[toks[i - 1]] = float(toks[i + 1])
                except ValueError:
                    pass
    # fieldsolve2d on atlc's own geometry, read off the bitmap pixel by pixel (the helper picks its own box: a
    # grounded enclosure much wider than the pair, its lid ~1.2 mm over the copper)
    import numpy as np
    a = np.frombuffer(d[off:off + row * H], dtype=np.uint8).reshape(H, row)[:, :W * 3].reshape(H, W, 3)
    rgb = (a[:, :, 2].astype(int) << 16) | (a[:, :, 1].astype(int) << 8) | a[:, :, 0]

    def ext(c):
        ys, xs = np.where(rgb == c)
        return ys.min(), ys.max(), xs.min(), xs.max()
    ry0, ry1, rx0, rx1 = ext(0xFF0000)
    by0, by1, bx0, bx1 = ext(0x0000FF)
    sub = [int(c, 16) for c in sub]
    sy0, sy1, sx0, sx1 = ext(sub[0])
    px = w / (rx1 - rx0 + 1)                       # mm per pixel
    yc = rgb[:, (rx0 + rx1) // 2]
    top = min(i for i in range(ry1, H) if yc[i] == 0x00FF00)      # the lid's first row
    rr = rgb[(ry0 + ry1) // 2]
    gl = max(i for i in range(0, rx0) if rr[i] == 0x00FF00)        # coplanar ground's inner edge, left
    gr = min(i for i in range(bx1, W) if rr[i] == 0x00FF00)        # and right
    X0, X1 = sx0 * px, (sx1 + 1) * px
    Y0 = sy0 * px
    yb = lambda r: r * px - Y0
    S = fs.Section(X0, X1, 0.0, yb(top))
    S.top_bc = "dirichlet"
    S.side_bc = "dirichlet"
    S.add_diel(X0, X1, 0.0, yb(sy1 + 1), er)
    S.add_gnd(X0, X1, 0.0, 0.0)
    S.add_gnd(X0, (gl + 1) * px, yb(ry0), yb(ry1 + 1))
    S.add_gnd(gr * px, X1, yb(ry0), yb(ry1 + 1))
    S.add_cond("p", rx0 * px, (rx1 + 1) * px, yb(ry0), yb(ry1 + 1))
    S.add_cond("n", bx0 * px, (bx1 + 1) * px, yb(by0), yb(by1 + 1))
    geom = dict(px_um=px * 1e3, box_mm=[round(X1 - X0, 3), round(yb(top), 3)], h_mm=round(yb(sy1 + 1), 4),
                t_mm=round(yb(ry1 + 1) - yb(ry0), 4), g_mm=round((rx0 - gl - 1) * px, 3))
    S.grid(fine=0.0025, coarse=0.05)
    p = fs.line_params(S.capacitance(), S.capacitance(air=True))
    mine = dict(Zodd=p["Zodd"], Zeven=p["Zeven"], Zdiff=p["Zdiff"], Er_odd=p["eps_eff_odd"], Er_even=p["eps_eff_even"])
    cmp_ = {k: dict(atlc=vals.get(k), fieldsolve2d=mine[k],
                    diff_pct=(100 * (mine[k] - vals[k]) / vals[k]) if vals.get(k) else None) for k in mine}
    return dict(case=f"enclosed coupled microstrip w {w}, s {s}, g {g}, h {h}, t {t} mm, er {er} (atlc's own geometry)",
                atlc_bitmap=f"{W} x {H} px (-b {b})", geometry_read_off_bitmap=geom, atlc_seconds=round(time.time() - t0, 1), compare=cmp_,
                atlc_line=line[-1] if line else txt[-400:])


if __name__ == "__main__":
    res = dict(stripline=stripline_check(), microstrip=microstrip_check(), atlc=atlc_check())
    (OUT / "validation.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1)[:4000])
