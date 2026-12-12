"""Gas flow for the configuration comparison: numbers from the Ø40 cross-flow cases of the mesh study (PR 294).

For each solved case (gas_cases.py, gas_run_case.sh) this takes the same numbers as analysis/cfd/post.py's `cross`
(whose functions it imports, so the definitions are the repo's): speed 1, 3 and 5 mm over the Ø30 build area, wall
shear on the bed against the 63 um pick-up band, fume tracers from 0.5-3 mm, the pressures and the jet's flow. It adds
the share of the build area at 2.5 m/s or more, the mesh's checkMesh numbers, and how flat the run's monitors are at
its end (the six velocity probes, the inlet pressure and the outlet flow over the last 20 % of the iterations).
post.py's own `cross` is not called, because it writes cfd.json.

    PYTHONPATH=/tmp/cfg-gas/pylib /tmp/venv/bin/python gas_post.py case /tmp/cfg-gas/box-coarse     # -> <case>/gas_metrics.json
    PYTHONPATH=/tmp/cfg-gas/pylib /tmp/venv/bin/python gas_post.py study                             # -> results.json

pyvista (the repo's post.py needs it) is installed in /tmp/cfg-gas/pylib, not in the shared venv.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import sys

import numpy as np

SCR = pathlib.Path("/tmp/cfg-gas")
os.environ.setdefault("FT_CFD_SCR", str(SCR / "post"))
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cfd"))
import gas_results as R  # noqa: E402

CFG = {"box": "FT-1-d40", "cube": "FT-1V"}
ENC = {"box": "Saginaw box", "cube": "12 in. cube"}
LEVELS = ("coarse", "mid", "medium", "fine", "xfine")          # coarse to fine
HF = {"coarse": 1.6, "mid": 1.26, "medium": 1.0, "fine": 0.8, "xfine": 0.63}
SRC = "analysis/configurations/gas_post.py"


def monitors(case: pathlib.Path, labels=None) -> dict:
    """Flatness of the run's monitors over its last 20 %: mean, std, and the drift between the last two tenths."""
    out = {}

    def rows(fo, name):
        d = case / "postProcessing" / fo
        if not d.exists():
            return None
        acc = []
        for t in sorted(d.iterdir(), key=lambda p: float(p.name)):
            f = t / name
            if f.exists():
                acc += [[float(v.strip("()")) for v in ln.split()] for ln in f.read_text().splitlines()
                        if ln.strip() and not ln.startswith("#")]
        return np.array(acc) if acc else None

    def flat(t, y):
        last = t >= 0.8 * t[-1]
        a, b = (t >= 0.8 * t[-1]) & (t < 0.9 * t[-1]), t >= 0.9 * t[-1]
        m = float(y[last].mean())
        return dict(mean=m, std=float(y[last].std()), drift_pct=float(100 * (y[b].mean() - y[a].mean()) / m) if m else 0.0,
                    last=float(y[-1]))

    u = rows("probes", "U")
    if u is not None:
        sp = np.linalg.norm(u[:, 1:].reshape(len(u), -1, 3), axis=2)
        for i, lab in enumerate((labels or ("z1", "z3", "z5", "y-15 z3", "y+15 z3", "under slide"))[:min(6, sp.shape[1])]):
            out[f"probe {lab} (m/s)"] = flat(u[:, 0], sp[:, i])
    p = rows("pIn", "surfaceFieldValue.dat")
    if p is not None:
        out["inlet pressure (Pa)"] = flat(p[:, 0], p[:, 1] * 1.65)
    q = rows("qOut", "surfaceFieldValue.dat")
    if q is not None:
        out["outlet flow (L/min)"] = flat(q[:, 0], q[:, 1] * 60000.0)
    ql, qr = rows("qOut_l", "surfaceFieldValue.dat"), rows("qOut_r", "surfaceFieldValue.dat")      # T3's two ports
    if ql is not None and qr is not None:
        n = min(len(ql), len(qr))
        out["outlet flow (L/min)"] = flat(ql[:n, 0], (ql[:n, 1] + qr[:n, 1]) * 60000.0)
        out["left port share"] = flat(ql[:n, 0], ql[:n, 1] / (ql[:n, 1] + qr[:n, 1]))
    return out


# the level the table quotes for the Ø40 cases: both enclosures have it, so the box-against-cube comparison is on the
# same mesh; the box's x 0.63 level ('xfine') checks it (sheet speed +0.7 %, peak shear +3.7 % from fine to xfine)
HEADLINE = {"box": "fine", "cube": "fine"}


def run_converged(r) -> tuple[bool, str]:
    """Is the run itself settled? The monitors' drift between the last two tenths of the iterations (speed probes
    over the bed and the outlet flow) must be under DRIFT_OK % each."""
    bad = []
    avg = r.get("kind") == "t3"
    for k, v in r.get("monitors", {}).items():
        if not (k.startswith(("probe z", "probe y", "probe blank", "probe plate")) or k.startswith("outlet")):
            continue
        # T3's iterates oscillate (the distributor's jets) and its fields are averaged over the last 300 iterations:
        # there the drift must stay under twice the iterates' own scatter, if that is larger than DRIFT_OK
        lim = max(DRIFT_OK, 200 * v["std"] / abs(v["mean"])) if (avg and v["mean"]) else DRIFT_OK
        if abs(v["drift_pct"]) >= lim:
            bad.append(f"{k} drifts {v['drift_pct']:+.2f} %")
    rule = f"drift under {DRIFT_OK:g} %" + (" or twice the iterates' scatter" if avg else "")
    return (not bad), ("; ".join(bad) if bad else f"monitors flat ({rule} over the last 20 %)")


DRIFT_OK = 1.0


def check_mesh(case: pathlib.Path) -> dict:
    out = {}
    f = case / "log.checkMesh"
    if f.exists():
        t = f.read_text(errors="replace")
        for key, pat in (("cells", r"cells:\s+(\d+)"), ("hexahedra", r"hexahedra:\s+(\d+)"),
                         ("max_non_orthogonality_deg", r"Mesh non-orthogonality Max: ([0-9.]+)"),
                         ("max_skewness", r"Max skewness = ([0-9.]+)"), ("max_aspect_ratio", r"Max aspect ratio = ([0-9.]+)"),
                         ("skew_faces", r"(\d+) highly skew faces")):
            m = re.search(pat, t)
            if m:
                out[key] = float(m.group(1)) if "." in m.group(1) else int(m.group(1))
        m = re.search(r"Failed (\d+) mesh checks", t)
        out["failed_checks"] = int(m.group(1)) if m else 0
    f = case / "log.snappyHexMesh"
    if f.exists():
        t = f.read_text(errors="replace")
        # the last layer table: patch, faces, layers asked, layers meshed (mean), thickness [m], thickness reached [%]
        m = re.findall(r"^bed\s+(\d+)\s+(\d+)\s+([0-9.]+)\s+([0-9.eE+-]+)\s+([0-9.]+)\s*$", t, re.M)
        if m:
            out["bed_layers"] = dict(faces=int(m[-1][0]), asked=int(m[-1][1]), meshed_mean=float(m[-1][2]),
                                     thickness_mm=1e3 * float(m[-1][3]), thickness_reached_pct=float(m[-1][4]))
        m = re.search(r"Finished meshing in = ([0-9.]+) s", t)
        if m:
            out["snappy_s"] = float(m.group(1))
    f = case / "log.simpleFoam"
    if f.exists():
        m = re.findall(r"ExecutionTime = ([0-9.]+) s", f.read_text(errors="replace"))
        if m:
            out["solve_s"] = float(m[-1])
    return out


def metrics_t3(case: pathlib.Path) -> dict:
    """FT-1T3: analysis/cfd/post_t3.py's case_metrics() (the function only: its 'metrics' command writes ft1t3.json),
    plus this file's monitors and checkMesh numbers. Fields are the fieldAverage means over the case's last iterations."""
    import post_t3 as PT

    cs, res = PT.case_metrics(case, case.name)
    res.update(h_factor=HF.get(res["res"]), time=res["iterations"], background_h_mm=cs.meta.get("background_h_mm"),
               zb=cs.zb, kind="t3")
    # T3's first six probes are over the blanks and the plate (make_case.t3_probes), not the Ø40's
    res["monitors"] = monitors(case, [lab for _, lab in PT.MC.t3_probes(cs.g)][:6])
    res["mesh"] = check_mesh(case)
    (case / "gas_metrics.json").write_text(json.dumps(res, indent=1, default=float))
    return res


def metrics(case_dir: str, keep_cache=False) -> dict:
    import post as PP

    case = pathlib.Path(case_dir)
    if not keep_cache:
        for f in (SCR / "post").glob(f"{case.name}_*.npz"):
            f.unlink()
    if json.loads((case / "case_meta.json").read_text()).get("geom", {}).get("bed") == "t3":
        return metrics_t3(case)
    cs = PP.Case(case)
    near = PP.Field(cs.grid("near", *PP.near_axes(cs)))
    boxf = PP.Field(cs.grid("box", *PP.box_axes(cs)))
    res = dict(case=str(case), res=cs.meta["res"], h_factor=HF.get(cs.meta["res"]), lpm=cs.meta["nozzle_lpm"],
               cells=int(cs.mesh.n_cells), time=float(cs.time), background_h_mm=cs.meta["background_h_mm"],
               gas_L=cs.g.get("gas_L"), zb=cs.zb)
    res["convergence"] = PP.convergence(cs)
    res["monitors"] = monitors(case)
    res["mesh"] = check_mesh(case)
    sp = PP.bed_speed(cs)
    s = cs.sample(PP.disc(15.0, cs.zb + 3.0))
    v3 = np.linalg.norm(s["U"][s["valid"]], axis=1)
    sp["z3"]["share_ge_2p5"] = float((v3 >= 2.5).mean())
    sp["z3"]["p5"] = float(np.percentile(v3, 5))
    res["speed_over_build_area"] = sp
    sh, _ = PP.bed_shear(cs)
    res["bed_shear_Pa"] = sh
    res["pressure"] = PP.pressure(cs)
    res["jet_flow"] = PP.spill(cs, near)
    cap, _ = PP.capture(cs, near, boxf)
    res["capture"] = cap
    ss = cs.sample(PP.disc(19.0, cs.g["z_slide"] - 2.0, n=10) + np.array(list(cs.g.get("slide_c", (0.0, 0.0))) + [0.0]))
    vs = np.linalg.norm(ss["U"][ss["valid"]], axis=1)
    res["speed_2mm_under_slide"] = dict(mean=float(vs.mean()), max=float(vs.max()))
    (case / "gas_metrics.json").write_text(json.dumps(res, indent=1, default=float))
    return res


# the numbers the comparison quotes: name -> (function of a case's metrics, unit, note)
KEYS = {
    "sheet_speed_3mm_mean": (lambda r: r["speed_over_build_area"]["z3"]["mean"], "m/s", "3 mm above the bed, over the Ø30 build area"),
    "sheet_speed_3mm_min": (lambda r: r["speed_over_build_area"]["z3"]["min"], "m/s", "3 mm above the bed, over the Ø30 build area"),
    "sheet_speed_3mm_max": (lambda r: r["speed_over_build_area"]["z3"]["max"], "m/s", "3 mm above the bed, over the Ø30 build area"),
    "sheet_speed_3mm_share_ge_2p5": (lambda r: 100 * r["speed_over_build_area"]["z3"]["share_ge_2p5"], "%",
                                     "share of the Ø30 build area at 2.5 m/s or more, 3 mm up (5,030 equal-area points)"),
    "sheet_speed_1mm_mean": (lambda r: r["speed_over_build_area"]["z1"]["mean"], "m/s", "1 mm above the bed, over the Ø30 build area"),
    "sheet_speed_5mm_mean": (lambda r: r["speed_over_build_area"]["z5"]["mean"], "m/s", "5 mm above the bed, over the Ø30 build area"),
    "bed_shear_max": (lambda r: r["bed_shear_Pa"]["build_area_d30"]["max"], "Pa",
                      f"over the Ø30 build area; the 63 um pick-up band is {R.PICKUP_LO:.3f}-{R.PICKUP_HI:.3f} Pa"),
    "bed_shear_max_plate": (lambda r: r["bed_shear_Pa"]["plate_d40"]["max"], "Pa", "over the whole Ø40 plate"),
    "bed_shear_mean": (lambda r: r["bed_shear_Pa"]["build_area_d30"]["mean"], "Pa", "over the Ø30 build area"),
    "bed_shear_share_above_pickup_low": (lambda r: 100 * r["bed_shear_Pa"]["build_area_d30"]["frac_area_above_63um_low"], "%",
                                         f"share of the build area over {R.PICKUP_LO:.3f} Pa"),
    "bed_shear_share_above_pickup_high": (lambda r: 100 * r["bed_shear_Pa"]["build_area_d30"]["frac_area_above_63um_high"], "%",
                                          f"share of the build area over {R.PICKUP_HI:.3f} Pa"),
    "fume_caught": (lambda r: 100 * r["capture"]["captured"], "%", "2,730 tracers from 0.5-3 mm over the build area that enter the collector on the first pass"),
    "fume_escaped": (lambda r: 100 * r["capture"]["escaped"], "%", "tracers that leave the jet into the enclosure"),
    "fume_stalled": (lambda r: 100 * r["capture"]["stalled"], "%", "tracers that stop before the collector (at its lower lip)"),
    "box_pressure": (lambda r: r["pressure"]["box_under_slide_minus_outlet_Pa"], "Pa", "enclosure over the collector's port (hose and filter not included)"),
    "nozzle_pressure": (lambda r: r["pressure"]["inlet_minus_outlet_Pa"], "Pa", "slot channel's inlet over the collector's port"),
}
_B = lambda r: r["horizontal_speed_m_s"]["blanks_all"]["z3"]          # noqa: E731
_S = lambda r: r["bed_shear_Pa"]["blanks_all"]                         # noqa: E731
_F = lambda r: r["fume_tracers_plate_0p5_3mm"]                         # noqa: E731
# FT-1T3, the same names as gas_table.t3_rows (post_t3.py's definitions: horizontal speed, the three blanks)
KEYS_T3 = {
    "sheet_speed_3mm_mean": (lambda r: _B(r)["mean"], "m/s", "horizontal speed 3 mm above the bed over the three 104 x 13 mm blanks"),
    "sheet_speed_3mm_min": (lambda r: _B(r)["min"], "m/s", "over the three blanks"),
    "sheet_speed_3mm_max": (lambda r: _B(r)["max"], "m/s", "over the three blanks"),
    "sheet_speed_3mm_share_ge_2p5": (lambda r: 100 * _B(r)["share_ge_2p5"], "%", "share of the three blanks' area at 2.5 m/s or more, 3 mm up"),
    "sheet_speed_3mm_mean_plate": (lambda r: r["horizontal_speed_m_s"]["plate"]["z3"]["mean"], "m/s", "over the 112 x 51 mm plate"),
    "sheet_speed_1mm_mean": (lambda r: r["horizontal_speed_m_s"]["blanks_all"]["z1"]["mean"], "m/s", "1 mm above the bed over the three blanks"),
    "bed_shear_max": (lambda r: _S(r)["max"], "Pa", f"over the three blanks; the 63 um pick-up band is {R.PICKUP_LO:.3f}-{R.PICKUP_HI:.3f} Pa"),
    "bed_shear_max_plate": (lambda r: r["bed_shear_Pa"]["plate"]["max"], "Pa", "over the 112 x 51 mm plate"),
    "bed_shear_mean": (lambda r: _S(r)["mean"], "Pa", "over the three blanks"),
    "bed_shear_share_above_pickup_low": (lambda r: 100 * _S(r)["frac_area_above_0p053"], "%", f"share of the blanks' area over {R.PICKUP_LO:.3f} Pa"),
    "bed_shear_share_above_pickup_high": (lambda r: 100 * _S(r)["frac_area_above_0p118"], "%", f"share of the blanks' area over {R.PICKUP_HI:.3f} Pa"),
    "fume_caught": (lambda r: 100 * _F(r)["caught"], "%", "tracers from 0.5-3 mm over the plate that enter the collector on the first pass"),
    "fume_escaped": (lambda r: 100 * _F(r)["escaped"], "%", "tracers that leave the jet into the box"),
    "fume_stalled": (lambda r: 100 * _F(r)["stalled"], "%", "tracers that stop before the collector"),
    "box_pressure": (lambda r: r["pressure_Pa"]["box"], "Pa", "box over the collector's two port ends"),
    "nozzle_pressure": (lambda r: r["pressure_Pa"]["inlet_static"], "Pa", "static pressure in the feed bore over the port ends"),
}
STUDY_KEYS_T3 = ("sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_3mm_share_ge_2p5", "sheet_speed_1mm_mean",
                 "bed_shear_max", "bed_shear_max_plate", "bed_shear_mean", "fume_caught", "fume_escaped", "box_pressure", "nozzle_pressure")
T3_VARIANT = "fix: 3 screens + pin, current CAD (PR 364's ft_model.py)"
STUDY_KEYS = ("sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_3mm_share_ge_2p5", "sheet_speed_1mm_mean", "bed_shear_max",
              "bed_shear_max_plate", "bed_shear_mean", "fume_caught", "fume_escaped", "box_pressure", "nozzle_pressure")


def load_case(name: str):
    f = SCR / name / "gas_metrics.json"
    return json.loads(f.read_text()) if f.exists() else None


def verdict(row, unit, finer_ok=True):
    """A plain verdict on the change between the two finest meshes in hand: percent of the finer value, or for shares
    (unit %) the change in percentage points, since a share near zero makes a relative change meaningless."""
    lv = [k for k in LEVELS[::-1] if k in row]
    if len(lv) < 2:
        return "one mesh only: no mesh check"
    a, b = row[lv[1]], row[lv[0]]
    if unit == "%":
        d = abs(b - a)
        v = ("settled (within 1 point)" if d <= 1 else "settled within 3 points" if d <= 3 else
             f"not settled ({d:.1f} points between {lv[1]} and {lv[0]})")
    else:
        d = abs(100 * (b - a) / b) if b else float("inf")
        v = ("settled (within 2 %)" if d <= 2 else "settled within 5 %" if d <= 5 else "within 10 %: use with care" if d <= 10
             else f"not settled ({d:.0f} % between {lv[1]} and {lv[0]})")
    if not finer_ok:
        v += f"; the {lv[0]} run was still drifting at its last iteration"
    return v


def gci_statement(g, r21, r32, unit):
    """Celik et al. (2008) in plain words, from post_t3.gci()'s result on the three finest meshes."""
    if g["kind"] == "monotone":
        out = (f"Richardson: observed order {g['p']:.2f}, extrapolated value {g['extrapolated']:.4g} {unit}, GCI on the finest mesh "
               f"{100 * g['gci_fine']:.2g} % (band {g['fine'] * (1 - g['gci_fine']):.4g} to {g['fine'] * (1 + g['gci_fine']):.4g} {unit})")
        if g["p"] > 2.0:
            # an order above the schemes' 2 is not credible: Roache's GCI with the order set to 2 instead
            gc = 1.25 * g["ea21"] / (r21 ** 2 - 1)
            out += (f"; the order is above the schemes' 2 and not credible, so with the order set to 2: GCI {100 * gc:.2g} % "
                    f"(band {g['fine'] * (1 - gc):.4g} to {g['fine'] * (1 + gc):.4g} {unit})")
        elif g["p"] < 1.0:
            out += "; an order this far below 2 means the meshes are not in the asymptotic range, so the band is only nominal"
        return out
    e21, e32 = g["medium"] - g["fine"], g["coarse"] - g["medium"]
    if g["kind"] == "divergent":
        return (f"not in the asymptotic range: the change from the middle to the finest of the three meshes ({-e21:+.3g} {unit}) is "
                f"larger than from the coarsest to the middle ({-e32:+.3g} {unit}) although the refinement step is smaller "
                f"(h ratio {r21:.2f} against {r32:.2f}); no observed order, no extrapolation, no GCI")
    if g["kind"] == "oscillatory":
        return (f"oscillatory: the value goes {'up then down' if e32 < 0 < e21 else 'down then up'} over the three meshes; "
                f"no extrapolation; spread {g.get('spread', 0):.3g} {unit}")
    return f"{g['kind']}; no extrapolation" + (f"; spread {g['spread']:.3g} {unit}" if "spread" in g else "")


def _conv_row(row, unit, got, finer_ok):
    from post_t3 import gci

    lv = [k for k in LEVELS if k in row]
    for a, b in zip(lv, lv[1:]):
        if row[b]:
            row[f"change_pct_{a}_to_{b}"] = float(f"{100 * (row[b] - row[a]) / row[b]:.3g}")
    row["change_pct"] = row.get(f"change_pct_{lv[-2]}_to_{lv[-1]}") if len(lv) >= 2 else None
    if unit == "%" and len(lv) >= 2:
        row["change_points"] = float(f"{row[lv[-1]] - row[lv[-2]]:.3g}")
    if len(lv) >= 3:
        c, m, f = lv[-3:]
        r21, r32 = HF[m] / HF[f], HF[c] / HF[m]
        g = gci(row[f], row[m], row[c], r21, r32)
        row["gci_meshes"] = [c, m, f]
        row["kind"] = g["kind"]
        for kk in ("p", "extrapolated", "gci_fine", "spread"):
            if kk in g:
                row[{"p": "observed_order", "gci_fine": "gci_fine_frac"}.get(kk, kk)] = float(f"{g[kk]:.4g}")
        row["richardson"] = gci_statement(g, r21, r32, unit)
        if g["kind"] == "monotone" and g["p"] > 2.0:
            row["gci_fine_frac_order2"] = float(f"{1.25 * g['ea21'] / (r21 ** 2 - 1):.4g}")
    row["verdict"] = verdict(row, unit, finer_ok)
    small = row["verdict"].startswith("settled")
    k = row.get("kind")
    if k == "divergent":
        row["verdict"] = (row["verdict"] + "; the small changes do not shrink, so no extrapolation") if small else \
            ("NOT converged: " + row["verdict"].replace("within 10 %: use with care", "last change within 10 %") +
             "; the change grows with each refinement, so no Richardson estimate")
    elif k == "oscillatory":
        row["verdict"] += "; it goes back and forth over the three meshes, so no extrapolation"
    elif k == "monotone" and "gci_fine_frac" in row:
        p_ = row.get("observed_order", 0)
        row["verdict"] += (f"; GCI {100 * row['gci_fine_frac_order2']:.2g} % (order set to 2; observed {p_:.1f} is not credible)"
                           if "gci_fine_frac_order2" in row else f"; GCI {100 * row['gci_fine_frac']:.2g} %" if p_ >= 1 else
                           f"; observed order {p_:.2f} (expected 2): not in the asymptotic range, GCI {100 * row['gci_fine_frac']:.2g} % only nominal")
    return {kk: vv for kk, vv in row.items() if vv is not None}


def study():
    """results.json: one record per metric and mesh ('simulated'), and the mesh-convergence table.

    headline: the finest mesh whose run settled (run_converged), else the finest run, said so in the note. FT-0 gets
    FT-1-d40's records (the same box, nozzle, collector, plate and flow; gas_table.FT0_NOTE). FT-1T3's new case is on
    today's CAD but coarse only; its mesh study is the repo's (ft1t3.json fix2_coarse / medium / fine, headline there),
    so its rows are not headline and its convergence row carries the repo's three values beside it."""
    import gas_table as GT

    recs, conv, meshes, mon = [], [], {}, {}
    t3repo = json.loads((GT.CFD / "ft1t3.json").read_text())["cases"]
    for which, cfg in (("box", "FT-1-d40"), ("cube", "FT-1V"), ("t3", "FT-1T3")):
        t3 = which == "t3"
        keys, skeys = (KEYS_T3, STUDY_KEYS_T3) if t3 else (KEYS, STUDY_KEYS)
        got = {lv: load_case(f"{which}-{lv}") for lv in LEVELS}
        got = {k: v for k, v in got.items() if v}
        extra = {p.name: load_case(p.name) for p in sorted(SCR.glob(f"{which}-*-*")) if (p / "gas_metrics.json").exists()}
        if not got and not extra:
            continue
        ok = {lv: run_converged(r) for lv, r in got.items()}
        settled = [lv for lv in got if ok[lv][0]]
        finest = min(settled or list(got), key=lambda k: got[k]["h_factor"]) if got else None
        if HEADLINE.get(which) in settled:          # like for like: the box and the cube quote the same mesh level
            finest = HEADLINE[which]
        variant = T3_VARIANT if t3 else f"Ø40 bed in the {ENC[which]}, current CAD (PR 364's ft_model.py)"
        runs = [(lv, r, variant, lv == finest and not t3) for lv, r in got.items()]
        runs += [(nm.split("-", 1)[1], r, f"{variant}, {r['lpm']:g} L/min", False) for nm, r in extra.items()]
        for lv, r, var, head in runs:
            its = int(r["convergence"]["iterations"])
            settled_txt = run_converged(r)[1]
            meshes[f"{cfg} {lv}"] = dict(r["mesh"], cells=r["cells"], h_factor=r["h_factor"], background_h_mm=r.get("background_h_mm"),
                                         iterations=its)
            mon[f"{cfg} {lv}"] = dict(final_initial_residuals=r["convergence"]["final_initial_residuals"],
                                      monitors_last_20pct=r["monitors"], run_settled=run_converged(r)[0], run_note=settled_txt)
            mesh = lv.split("-")[0]
            kw = dict(variant=var, mesh=mesh, cells=r["cells"], flow_L_min=r["lpm"], headline=head)
            avg = (f", fields averaged over iterations {int(r['averaged_from_iteration'])} to {its}" +
                   ("; the coarse and medium cases averaged over 500 to 800" if its < 800 else "")) if t3 and r.get("averaged_from_iteration") else ""
            tail = f"; k-omega SST, {mesh} mesh ({r['cells']:,} cells), {its} iterations{avg}; run: {settled_txt}"
            if lv == finest and not ok[lv][0]:
                tail += "; NOT settled: no mesh of this case settled"
            out = [R.rec(cfg, "argon_flow", r["lpm"], "L/min", "simulated", SRC,
                         "2.99 m/s mean in the 120 x 4 mm slot" if t3 else "2.5 m/s mean in the 45 x 4 mm slot", **kw)]
            for k, (fn, unit, note) in keys.items():
                out.append(R.rec(cfg, k, float(fn(r)), unit, "simulated", SRC, note + tail, **kw))
            recs += out
            if which == "box":
                for x in out:
                    y = dict(x, config="FT-0", variant=x["variant"] + ": FT-1-d40's case")
                    y["note"] = y["note"] + ". " + GT.FT0_NOTE
                    recs.append(y)
        for k in skeys:
            fn, unit, _ = keys[k]
            if t3:
                row = dict(case="FT-1T3 cross-flow, T3 bed with the fix (3 screens + pin), current CAD, 86 L/min", config=cfg, metric=k, unit=unit)
            else:
                row = dict(case=f"{cfg} cross-flow, Ø40 bed in the {ENC[which]}, 27 L/min", config=cfg, metric=k, unit=unit)
            for lv in LEVELS:
                if lv in got:
                    row[lv] = float(f"{float(fn(got[lv])):.5g}")
                    row[f"cells_{lv}"] = got[lv]["cells"]
                    row[f"run_settled_{lv}"] = ok[lv][0]
            fl = min(got, key=lambda q: got[q]["h_factor"]) if got else None
            row = _conv_row(row, unit, got, ok[fl][0] if fl else True)
            if t3:
                rr = {lv: float(f"{float(fn(t3repo['fix2_' + lv])):.5g}") for lv in LEVELS if f"fix2_{lv}" in t3repo}
                rrow = _conv_row(dict(rr), unit, None, True)
                row["repo_fix2"] = dict(rr, change_pct_medium_to_fine=rrow.get("change_pct_medium_to_fine"),
                                        kind=rrow.get("kind"), verdict=rrow["verdict"],
                                        cells={lv: t3repo["fix2_" + lv]["cells"] for lv in rr})
                if "coarse" in row and "coarse" in rr and rr["coarse"]:
                    row["today_vs_repo_coarse_pct"] = float(f"{100 * (row['coarse'] - rr['coarse']) / rr['coarse']:.3g}")
                today = [q for q in LEVELS if q in got]
                row["verdict"] = (("today's CAD, " + " to ".join(today[-2:]) + ": " + row["verdict"] + ". ") if len(today) >= 2 else
                                  "today's CAD was run on the coarse mesh only. ") + \
                                 "The repo's three-mesh study of the same fix (ft1t3.json): " + rrow["verdict"]
                for q in today:
                    if q in rr and rr[q]:
                        row[f"today_vs_repo_{q}_pct"] = float(f"{100 * (row[q] - rr[q]) / rr[q]:.3g}")
            conv.append(row)
            if which == "box":
                conv.append(dict(row, config="FT-0", case=row["case"] + " (FT-1-d40's case: FT-0 has the same box, nozzle and plate)"))
    R.put("mesh-study", records=recs, convergence=conv,
          meta={"openfoam": "v2406 (opencfd/openfoam-run:2406)", "model": "k-omega SST, simpleFoam, steady, isothermal argon (1.65 kg/m3, 22.6 uPa s)",
                "meshes": meshes, "monitors": mon, "run_settled_rule": f"speed probes over the bed and the outlet flow drift under {DRIFT_OK:g} % between the last two tenths of the iterations",
                "mesh_study": "background cell size x 1.6 / 1.0 / 0.8 (make_case.py --res coarse / medium / fine); every refinement level scales with it"})
    write_csv()
    for row in conv:
        if row["config"] == "FT-0":
            continue
        print(f"{row['config']:9s} {row['metric']:30s} " + " ".join(f"{lv} {row[lv]:.4g}" for lv in LEVELS if lv in row) +
              f"  change {row.get('change_pct')} %  {row.get('kind', '')} | {row['verdict'][:90]}" +
              (f"\n      {row['richardson']}" if row.get("richardson") and row["metric"] in ("sheet_speed_3mm_mean", "bed_shear_max") else ""))
    return conv


CSV_KEYS = ("sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_1mm_mean", "bed_shear_max", "bed_shear_mean",
            "fume_caught", "box_pressure")


def h_mm(bg):
    """One base cell size for a mesh: the geometric mean of the background cell's three edges (mm)."""
    return float(f"{float(np.prod(bg)) ** (1 / 3):.3g}") if bg else None


def write_csv():
    """out/configurations/gas/convergence.csv: one line per quantity, case and pair of neighbouring mesh levels. Cases
    with one mesh only are left out. FT-1T3's lines are the repo's fix2 study (ft1t3.json), copied, not re-run."""
    import csv

    import gas_table as GT

    lines = []
    conv = {(r["config"], r["metric"]): r for r in R.load().get("convergence", []) if r.get("tag") == "mesh-study"}
    for which, cfg in (("box", "FT-1-d40"), ("cube", "FT-1V"), ("t3", "FT-1T3")):
        keys = KEYS_T3 if which == "t3" else KEYS
        got = {lv: load_case(f"{which}-{lv}") for lv in LEVELS}
        got = {k: v for k, v in got.items() if v}
        lv = [k for k in LEVELS if k in got]
        title = ("T3 bed, fix (3 screens + pin), 86 L/min, current CAD" if which == "t3" else f"Ø40 bed in the {ENC[which]}, 27 L/min, current CAD")
        for a, b in zip(lv, lv[1:]):
            ra, rb = got[a], got[b]
            for k in CSV_KEYS:
                fn, unit, _ = keys[k]
                va, vb = float(fn(ra)), float(fn(rb))
                note = "re-run today; nodes = cells; h = geometric mean of the background cell"
                if which == "t3":
                    note += "; fields averaged over iterations " + ", ".join(
                        f"{int(x.get('averaged_from_iteration') or 0)} to {int(x['convergence']['iterations'])} ({q})" for q, x in ((a, ra), (b, rb)))
                cr = conv.get((cfg, k), {})
                if b == lv[-1] and cr.get("richardson"):
                    note += f"; three finest meshes ({', '.join(cr['gci_meshes'])}): {cr['richardson']}"
                lines.append(dict(case=f"{cfg}: {title} ({a} to {b})", metric=f"{k} ({unit})",
                                  coarse_h_mm=h_mm(ra["background_h_mm"]), fine_h_mm=h_mm(rb["background_h_mm"]),
                                  coarse=float(f"{va:.5g}"), fine=float(f"{vb:.5g}"),
                                  change_pct=float(f"{100 * (vb - va) / vb:.3g}") if vb else "",
                                  coarse_nodes=ra["cells"], fine_nodes=rb["cells"], note=note))
            # spatter on the two fields: share into the collector, mean over the five sizes, per alloy
            fa, fb = SCR / "spatter" / f"{which}-{a}.json", SCR / "spatter" / f"{which}-{b}.json"
            if fa.exists() and fb.exists():
                sa, sb = json.loads(fa.read_text()), json.loads(fb.read_text())
                for al in ("AlSi10Mg", "316L"):
                    for what, ks in (("spatter_into_collector", ("collector",)), ("spatter_carried_off", ("collector", "downstream")),
                                     ("spatter_back_on_build_area", ("build",))):
                        va = float(np.mean([sum(r[x] for x in ks) for r in sa["by_size"] if r["alloy"] == al]))
                        vb = float(np.mean([sum(r[x] for x in ks) for r in sb["by_size"] if r["alloy"] == al]))
                        lines.append(dict(case=f"{cfg}: spatter through the {a} and the {b} flow", metric=f"{what}, {al}, mean of 10-150 um (%)",
                                          coarse_h_mm=h_mm(ra["background_h_mm"]), fine_h_mm=h_mm(rb["background_h_mm"]),
                                          coarse=float(f"{va:.4g}"), fine=float(f"{vb:.4g}"),
                                          change_pct=float(f"{100 * (vb - va) / vb:.3g}") if vb else "",
                                          coarse_nodes=ra["cells"], fine_nodes=rb["cells"],
                                          note=f"same {sa['n']} launches on both fields (seed 20261211); change in points {vb - va:+.2f}"))
    t3 = json.loads((GT.CFD / "ft1t3.json").read_text())["cases"]
    hb = (8.0 * 12.0 * 4.0) ** (1 / 3)
    for a, b in (("coarse", "medium"), ("medium", "fine")):
        ra, rb = t3[f"fix2_{a}"], t3[f"fix2_{b}"]
        for k in ("sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_1mm_mean", "bed_shear_max", "bed_shear_mean", "fume_caught", "box_pressure"):
            fn, unit, _ = KEYS_T3[k]
            va, vb = float(fn(ra)), float(fn(rb))
            lines.append(dict(case=f"FT-1T3: T3 bed, fix (3 screens + pin), 86 L/min ({a} to {b})", metric=f"{k} ({unit})",
                              coarse_h_mm=float(f"{hb * HF[a]:.3g}"), fine_h_mm=float(f"{hb * HF[b]:.3g}"),
                              coarse=float(f"{va:.5g}"), fine=float(f"{vb:.5g}"),
                              change_pct=float(f"{100 * (vb - va) / vb:.3g}") if vb else "",
                              coarse_nodes=ra["cells"], fine_nodes=rb["cells"],
                              note="copied from analysis/out/cfd/ft1t3.json (fix2_*), not re-run today; fields averaged over the last 250 of 500 iterations"))
    R.OUT.mkdir(parents=True, exist_ok=True)
    tmp = R.OUT / "convergence.csv.tmp"
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["case", "metric", "coarse_h_mm", "fine_h_mm", "coarse", "fine", "change_pct",
                                           "coarse_nodes", "fine_nodes", "note"])
        w.writeheader()
        w.writerows(lines)
    os.replace(tmp, R.OUT / "convergence.csv")
    return lines




if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    c = sub.add_parser("case")
    c.add_argument("case")
    c.add_argument("--keep-cache", action="store_true")
    sub.add_parser("study")
    a = ap.parse_args()
    if a.what == "case":
        r = metrics(a.case, a.keep_cache)
        print(json.dumps({k: r[k] for k in ("cells", "time", "mesh", "pressure")}, default=float))
        print(json.dumps({k: (round(float(fn(r)), 4)) for k, (fn, _, _) in KEYS.items()}))
        print(json.dumps(r["monitors"], default=float))
        print(json.dumps(r["convergence"]["final_initial_residuals"]))
    else:
        study()
