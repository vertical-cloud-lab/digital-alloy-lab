"""FT-1T with three sub-size E8 bars a build (issue #338, 2026-12-09): FT-1's cross-flow over a 112 x 51 mm plate.

Design study only. Like ft1_long_plate.py (the two-bar FT-1T runs, whose functions this script re-uses), it re-runs PR 294's
cross-flow CFD (desktop-lpbf/fast-track/analysis/cfd on claude/desktop-lpbf-fast-track, 555a01d) with the model's
parameters and the scripts' hard-coded numbers changed in memory. No file of PR 294's and no earlier file here is edited.

FT-1T3, against FT-1T (ft1_long_plate.py's run 4, the even-draw collector):
  plate          112 x 34 -> 112 x 51 mm: three 104 x 13 blanks 3 mm apart, 3 mm from the plate's edge, at y -22.5..-9.5,
                 -6.5..6.5 and 9.5..22.5 (the plate centered at the origin, as the case's own regions are)
  well block     132 x 80 -> 132 x 91 x 40 mm, still centered: the nozzle and the collector each move 5.5 mm out
  slot nozzle    120 x 4 mm at 72 L/min (0.6 L/min per mm of slot, FT-1's own), its exit at y -27 -> -32.5
  collector      125 x 6 mm opening, face at y +27 -> +32.5, its port as wide as its plenum (120 x 6 mm: the even draw that
                 ft1_long_plate.py's run 4 found FT-1T needs)
  hopper, blade  46 -> 57 mm along y (the plate's 51 + 3 a side, FT-1's own overlap on the Ø40), parked at x 73.5
  overflow slot  y +-22 -> +-28.5, x 58..65
So the jet crosses 65 mm of bed from the slot's exit to the collector's face, against FT-1's and FT-1T's 54 mm.
In the machine the plate's center sits 38.5 mm behind the lens axis instead of 30 (the blanks keep PR 294's 16 mm off it);
the case is drawn about the plate, so the window stack above it (the cover-slide holder at z 130) is left where the model
draws it, 8.5 mm closer to the plate's center than it would be. It is 130 mm above the jet.

Commands (FT_SRC and PY as in ft1_long_plate.py's docstring):
    W=desktop-lpbf/analysis/tensile/ft1_cfd/ft1_three_bars.py; D=$FT_SRC/desktop-lpbf/fast-track/analysis/cfd
    $PY $W geom --out /tmp/ft1_cfd/geom/ft1t3                                                       # ~10 s
    $PY $W case --geom /tmp/ft1_cfd/geom/ft1t3 --nozzle-lpm 72 --out /tmp/ft1_cfd/ft1t3
    bash $D/run_case.sh /tmp/ft1_cfd/ft1t3 mesh solve
    $PY $W case --geom /tmp/ft1_cfd/geom/ft1t3 --nozzle-lpm 86 --out /tmp/ft1_cfd/ft1t3_q86          # 1.2 x the flow
    bash $D/run_case.sh /tmp/ft1_cfd/ft1t3_q86 copymesh /tmp/ft1_cfd/ft1t3 solve
    $PY $W metrics --out /tmp/ft1_cfd --cases "FT-1T3=/tmp/ft1_cfd/ft1t3=ft1t3" "FT-1T3, 1.2 x flow=/tmp/ft1_cfd/ft1t3_q86=ft1t3_q86"
FT-1T (two bars) at the same 86 L/min, for a like-for-like comparison, with ft1_long_plate.py (W2) and its own
post-processing cache:
    W2=desktop-lpbf/analysis/tensile/ft1_cfd/ft1_long_plate.py
    $PY $W2 geom --out /tmp/ft1_cfd/geom/ft1b_port120 --port-w 120
    $PY $W2 case --geom /tmp/ft1_cfd/geom/ft1b_port120 --nozzle-lpm 86 --out /tmp/ft1_cfd/ft1b_port120_q86
    bash $D/run_case.sh /tmp/ft1_cfd/ft1b_port120_q86 mesh solve                             # 90 s mesh, 543 s solve
    FT_CFD_SCR=/tmp/ft1_cfd/post_two $PY $W2 metrics --out /tmp/ft1_cfd/two \
        --cases "FT-1T, 120 mm port, 1.2 x flow=/tmp/ft1_cfd/ft1b_port120_q86=ft1b_port120_q86"
The repo keeps that run's results.json and speed_3mm_ft1b_port120_q86.png as analysis/out/tensile/ft1_cfd_two_q86.json
and ft1_cfd_speed_3mm_ft1b_port120_q86.png; report() adds it to results_three.md when the json is there.
'metrics' writes results_three.json, results_three.md and speed_3mm_<name>.png in --out; the repo keeps them as
analysis/out/tensile/ft1_cfd_three.json, ft1_cfd_three.md and ft1_cfd_speed_3mm_<name>.png.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ft1_long_plate as LP  # noqa: E402  (puts PR 294's cfd folder on sys.path)

PLATE = (112.0, 51.0)
GAP = 3.0
BARS = {"bar_y-16": (-52.0, 52.0, -22.5, -9.5), "bar_y0": (-52.0, 52.0, -6.5, 6.5), "bar_y+16": (-52.0, 52.0, 9.5, 22.5)}
SHIFT = 5.5                       # the nozzle moves this far to -y, the collector to +y
BLOCK = (132.0, 91.0)
HOPPER_W = 57.0
OVF_Y = 28.5


def cmd_geom(a):
    import geom as G
    M = G.M
    M.P["well"] = (a.block[0], a.block[1], M.P["well"][2])
    M.P["nozzle_slot"] = (a.slot_w, M.P["nozzle_slot"][1])
    plate_x = a.plate[0] / 2
    M.P["ovf_x"] = (plate_x + 2.0, plate_x + 9.0)
    M.P["ovf_y"] = a.ovf_y
    hl, _, hh = M.P["hopper"]
    M.P["hopper"] = (hl, a.hopper_w, hh)
    hx = plate_x + 17.5
    G._W_PORT_W, G._W_DN, G._W_DC = a.port_w, a.shift, a.shift
    LP.patch(G.cfd_solids, [
        ("nz = box(-nzh, nzh, -46.0, -27.0, zb, zb + nz_top)", "nz = box(-nzh, nzh, -46.0 - _W_DN, -27.0 - _W_DN, zb, zb + nz_top)"),
        ("nz = nz.cut(box(-sw / 2, sw / 2, -27.0 - chan, -26.0, zb + slot_z0, zb + slot_z0 + sh))",
         "nz = nz.cut(box(-sw / 2, sw / 2, -27.0 - _W_DN - chan, -26.0 - _W_DN, zb + slot_z0, zb + slot_z0 + sh))"),
        ('S.append(("nozzle", cyl(5, (0, -46, zb + 4), "-y", 6)))', 'S.append(("nozzle", cyl(5, (0, -46 - _W_DN, zb + 4), "-y", 6)))'),
        ("col = box(-ch, ch, 27.0, 40.0, zb, zb + c_top)", "col = box(-ch, ch, 27.0 + _W_DC, 40.0 + _W_DC, zb, zb + c_top)"),
        ("col = col.cut(box(-col_w / 2, col_w / 2, 26.0, 38.0, zb + col_z0, zb + col_z1))",
         "col = col.cut(box(-col_w / 2, col_w / 2, 26.0 + _W_DC, 38.0 + _W_DC, zb + col_z0, zb + col_z1))"),
        ("col = col.cut(box(-5.0, 5.0, 37.9, 39.5, pz0, pz0 + 6.0))",
         "col = col.cut(box(-_W_PORT_W / 2, _W_PORT_W / 2, 37.9 + _W_DC, 39.5 + _W_DC, pz0, pz0 + 6.0))"),
        ("y_exit=-27.0, y_inlet=-27.0 - chan", "y_exit=-27.0 - _W_DN, y_inlet=-27.0 - _W_DN - chan"),
        ("y_face=27.0, port=(-5.0, 5.0, pz0, pz0 + 6.0)", "y_face=27.0 + _W_DC, port=(-_W_PORT_W / 2, _W_PORT_W / 2, pz0, pz0 + 6.0)"),
        ("y_outlet=39.5, lip=lip", "y_outlet=39.5 + _W_DC, lip=lip"),
        # the feed tube and the exhaust hose are drawn by the model at the nozzle's and collector's own positions; move
        # them with the nozzle and collector, or the hose (Ø12 along y 47) fills the collector's back half at x >= 0
        ('S.append(("pipes", pick("Argon feed tube to the nozzle")))',
         'S.append(("pipes", pick("Argon feed tube to the nozzle").translate(V(0, -_W_DN, 0))))'),
        ('S.append(("pipes", pick("Exhaust hose to the HEPA")))',
         'S.append(("pipes", pick("Exhaust hose to the HEPA").translate(V(0, _W_DC, 0))))'),
    ])
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    S, meta = G.cfd_solids("FT-1", hx=hx, col_w=a.col_w)
    solid = G.fuse_all(S)
    info = G.write_stl(solid, S, meta, out / "ft.stl")
    e = meta["enclosure"]
    v_enc = (e[1] - e[0]) * (e[3] - e[2]) * (e[5] - e[4])
    v_sol = G.box(*e).intersect(solid).Volume()
    meta.update(regions=info, solid_volume_in_enclosure_L=round(v_sol / 1e6, 3), enclosure_L=round(v_enc / 1e6, 3),
                gas_L=round((v_enc - v_sol) / 1e6, 3), n_solids=len(solid.Solids()),
                variant=dict(name="FT-1T3", plate_rect=list(a.plate), well=list(M.P["well"]), nozzle_slot=list(M.P["nozzle_slot"]),
                             ovf_x=list(M.P["ovf_x"]), ovf_y=a.ovf_y, hopper=list(M.P["hopper"]), hx=hx, col_w=a.col_w,
                             port_w=a.port_w, shift_out=a.shift,
                             model="ft_model.P and geom.cfd_solids patched in memory by ft1_three_bars.py"))
    (out / "geom.json").write_text(json.dumps(meta, indent=1, default=float))
    print(json.dumps({k: meta[k] for k in ("state", "gas_L", "enclosure_L", "n_solids")}),
          {k: v["triangles"] for k, v in info.items()}, "slot", meta["slot"], "collector", meta["collector"])


def patch_post():
    """post.py's own helpers with the block's width and the moved nozzle and collector (one patch per function, made on the
    original source: patch() re-reads the file, so a function can't be patched twice)."""
    import post as PO
    LP.patch(PO.near_axes, [("xs = np.arange(-45.0, 45.01, 0.5)",
                             "xs = np.arange(-(cs.g['block'][0] / 2 + 5), cs.g['block'][0] / 2 + 5 + 0.01, 0.5)")])
    LP.patch(PO.trace, [("nb = (np.abs(q[li, 0]) < 30) & (q[li, 1] > -27) & (q[li, 1] < 27)",
                         "nb = (np.abs(q[li, 0]) < cs.g['block'][0] / 2 - 10) & (q[li, 1] > cs.g['slot']['y_exit']) & "
                         "(q[li, 1] < cs.g['collector']['y_face'])")])
    return PO


def patch_metrics():
    """ft1_long_plate's case_metrics and fig_speed with three bars and the moved nozzle and collector."""
    LP.PLATE, LP.BARS = PLATE, BARS
    LP.patch(LP.case_metrics, [
        ('zones["bars_both"] = zones["bar_y+7.5"] | zones["bar_y-7.5"]',
         'zones["bars_both"] = np.any([zones[k] for k in BARS], axis=0)'),
        ("ys = np.arange(-27.0, 27.01, 1.0)", "ys = np.arange(-32.0, 32.01, 1.0)"),
    ])
    LP.patch(LP.fig_speed, [
        ("ys = np.arange(-30.0, 30.01, 0.5)", "ys = np.arange(-36.0, 36.01, 0.5)"),
        ("ax.plot([-sw / 2, sw / 2], [-27.6, -27.6]", "ax.plot([-sw / 2, sw / 2], [g['slot']['y_exit'] - 0.6] * 2"),
        ("ax.plot([-cw / 2, cw / 2], [27.6, 27.6]", "ax.plot([-cw / 2, cw / 2], [g['collector']['y_face'] + 0.6] * 2"),
        ("ax.text(0, -30.6,", "ax.text(0, g['slot']['y_exit'] - 3.6,"),
        ("ax.text(0, 29.4,", "ax.text(0, g['collector']['y_face'] + 2.4,"),
        ("ax.add_patch(Rectangle((hx - 14, -23), 4, 46,", "ax.add_patch(Rectangle((hx - 14, -_HW / 2), 4, _HW,"),
        ("ax.add_patch(Rectangle((hx - 10, -23), 20, 46,", "ax.add_patch(Rectangle((hx - 10, -_HW / 2), 20, _HW,"),
        ('ax.text(hx, 20.0, "hopper, 6 mm up"', 'ax.text(hx, 0.0, "hopper, 6 mm up"'),
        ('ax.text(hx - 12, 24.5, "blade"', 'ax.text(hx - 12, _HW / 2 + 1.5, "blade"'),
        ('"112 x 34 plate"', '"112 x 51 plate"'),
        ('f"112 x 34 plate: mean', 'f"112 x 51 plate: mean'),
        ("ax.set_ylim(-36, 33)", "ax.set_ylim(-42, 40)"),
        ("fig, ax = plt.subplots(figsize=(10.0, 4.0), dpi=150)", "fig, ax = plt.subplots(figsize=(10.0, 4.6), dpi=150)"),
        ("fig.savefig(fname)", "fig.savefig(fname, bbox_inches='tight')"),
    ])
    LP._HW = HOPPER_W


def cmd_metrics(a):
    PO = patch_post()
    if a.post_out:
        PO.OUT = pathlib.Path(a.post_out)
    patch_metrics()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    resf = out / "results_three.json"
    allres = json.loads(resf.read_text()) if resf.exists() else {}
    runs = allres.setdefault("runs", {})
    for spec in a.cases:
        label, path, name = spec.split("=")
        cs, res = LP.case_metrics(PO, label, path, name, a.post_out or "/nonexistent", not a.no_tracers)
        runs[name] = res
        LP.fig_speed(cs, res, out / f"speed_3mm_{name}.png", a.vmax)
        r = res["horizontal_speed_m_s"]
        print(f"{name}: plate z3 {r['rect_112x34']['z3']['mean']:.3f} ({r['rect_112x34']['z3']['min']:.2f}-"
              f"{r['rect_112x34']['z3']['max']:.2f}) share {r['rect_112x34']['z3']['share_ge_2p5']:.3f}; bars "
              + "; ".join(f"{k} {r[k]['z3']['mean']:.3f} ({r[k]['z3']['min']:.2f}) {r[k]['z3']['share_ge_2p5']:.3f}" for k in BARS)
              + f"; dp {res['pressure'].get('inlet_minus_outlet_Pa')}")
    allres["notes"] = dict(regions=dict(rect_112x34="the 112 x 51 plate, |x| <= 56, |y| <= 25.5 (the key keeps ft1_long_plate's name)",
                                        bars_both="all three blanks (the key keeps ft1_long_plate's name)",
                                        **{"bar_y-16": "y -22.5..-9.5, nearest the nozzle (upstream: the gas flows in +y on FT-1, "
                                                       "from the nozzle at -y)",
                                           "bar_y0": "y -6.5..6.5",
                                           "bar_y+16": "y 9.5..22.5, nearest the collector (downstream)"}),
                           layout="FT-1T3: plate 112 x 51 centered; nozzle exit y -32.5, collector face y +32.5; see the docstring")
    resf.write_text(json.dumps(allres, indent=1, default=float))
    (out / "results_three.md").write_text(report(allres))


def report(allres):
    """A short markdown table of each run, with FT-1T's even-draw run (ft1_cfd.json's ft1b_port120) for reference."""
    outdir = HERE.parents[1] / "out" / "tensile"
    two = json.loads((outdir / "ft1_cfd.json").read_text())["runs"].get("ft1b_port120")
    q86f = outdir / "ft1_cfd_two_q86.json"       # FT-1T at 86 L/min, run by ft1_long_plate.py for this comparison
    two86 = json.loads(q86f.read_text())["runs"].get("ft1b_port120_q86") if q86f.exists() else None
    L = ["# FT-1T3: FT-1's cross-flow over a 112 x 51 mm plate with three blanks", "",
         "Written by `analysis/tensile/ft1_cfd/ft1_three_bars.py` (issue #338, 2026-12-09): PR 294's purge case, k-omega SST, "
         "600 iterations, with the plate, well block, nozzle, collector, hopper and their hoses changed in memory (see the "
         "script's docstring). Gas flows in +y, from the slot nozzle at y -32.5 to the collector at y +32.5. Horizontal speed "
         "(m/s) 1, 3 and 5 mm above the bed; bed shear (Pa) against the 63 um powder's pick-up band (0.053-0.118 Pa); "
         "tracers released 0.5-3 mm over the plate.", ""]
    L += ["| Run | Region | 3 mm: mean (min-max) | share >= 2.5 m/s | 1 mm mean | 5 mm mean | bed shear mean / max / area over 0.118 Pa |",
          "|---|---|---|---|---|---|---|"]
    names = {"rect_112x34": "plate", "bars_both": "all blanks", "bar_y-16": "blank nearest the nozzle (y -16)",
             "bar_y0": "middle blank (y 0)", "bar_y+16": "blank nearest the collector (y +16)",
             "bar_y-7.5": "blank nearest the nozzle (y -7.5)", "bar_y+7.5": "blank nearest the collector (y +7.5)"}
    rows = [(v.get("label", k), v) for k, v in allres["runs"].items()] + ([("FT-1T, two bars, for reference", two)] if two else []) \
        + ([("FT-1T, two bars, 1.2 x flow, for reference", two86)] if two86 else [])
    for run, r in rows:
        h, b = r["horizontal_speed_m_s"], r.get("bed_shear_Pa", {})
        for k in [k for k in names if k in h]:
            z = h[k]
            sh = (f"{b[k]['mean']:.3f} / {b[k]['max']:.3f} / {b[k]['frac_area_above_0p118'] * 100:.1f} %"
                  if k in b and "frac_area_above_0p118" in b[k] else "-")
            L.append(f"| {run} | {names[k]} | {z['z3']['mean']:.2f} ({z['z3']['min']:.2f}-{z['z3']['max']:.2f}) | "
                     f"{z['z3']['share_ge_2p5'] * 100:.0f} % | {z['z1']['mean']:.2f} | {z['z5']['mean']:.2f} | {sh} |")
    L += ["", "| Run | Cells | Pressure drop | Fume caught / escaped / stalled | Caught, by blank (nozzle, middle, collector) |",
          "|---|---|---|---|---|"]
    for run, r in rows:
        t = r.get("tracers_rect_0p5_3mm", {})
        bys = [t.get(f"captured_{k}") for k in ("bar_y-16", "bar_y0", "bar_y+16")]
        by = ", ".join(f"{v * 100:.0f} %" for v in bys if v is not None) or "-"
        L.append(f"| {run} | {r.get('cells', '-')} | {r['pressure'].get('inlet_minus_outlet_Pa', float('nan')):.1f} Pa | "
                 f"{t.get('captured', float('nan')) * 100:.0f} % / {t.get('escaped', float('nan')) * 100:.1f} % / "
                 f"{t.get('stalled', float('nan')) * 100:.1f} % | {by} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("geom")
    p.add_argument("--out", required=True)
    p.add_argument("--plate", type=float, nargs=2, default=list(PLATE))
    p.add_argument("--block", type=float, nargs=2, default=list(BLOCK))
    p.add_argument("--slot-w", type=float, default=120.0)
    p.add_argument("--col-w", type=float, default=125.0)
    p.add_argument("--port-w", type=float, default=120.0, help="collector port width (120 = the even draw)")
    p.add_argument("--shift", type=float, default=SHIFT, help="nozzle and collector each moved out this far (mm)")
    p.add_argument("--hopper-w", type=float, default=HOPPER_W)
    p.add_argument("--ovf-y", type=float, default=OVF_Y)
    p = sub.add_parser("case")
    p.add_argument("--geom", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--nozzle-lpm", type=float, default=72.0)
    p.add_argument("--model", default="sst", choices=("laminar", "sst"))
    p.add_argument("--res", default="medium", choices=("coarse", "medium", "fine"))
    p.add_argument("--iters", type=int, default=600)
    p = sub.add_parser("metrics")
    p.add_argument("--cases", nargs="+", required=True, help="label=case_path=post_name ...")
    p.add_argument("--out", default="/tmp/ft1_cfd")
    p.add_argument("--vmax", type=float, default=4.0)
    p.add_argument("--no-tracers", action="store_true")
    p.add_argument("--post-out", default=None)
    a = ap.parse_args()
    {"geom": cmd_geom, "case": LP.cmd_case, "metrics": cmd_metrics}[a.cmd](a)


if __name__ == "__main__":
    main()
