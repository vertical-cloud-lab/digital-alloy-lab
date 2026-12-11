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
LEVELS = ("coarse", "medium", "fine")
HF = {"coarse": 1.6, "mid": 1.26, "medium": 1.0, "fine": 0.8}
SRC = "analysis/configurations/gas_post.py"


def monitors(case: pathlib.Path) -> dict:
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
        for i, lab in enumerate(("z1", "z3", "z5", "y-15 z3", "y+15 z3", "under slide")[:sp.shape[1]]):
            out[f"probe {lab} (m/s)"] = flat(u[:, 0], sp[:, i])
    p = rows("pIn", "surfaceFieldValue.dat")
    if p is not None:
        out["inlet pressure (Pa)"] = flat(p[:, 0], p[:, 1] * 1.65)
    q = rows("qOut", "surfaceFieldValue.dat")
    if q is not None:
        out["outlet flow (L/min)"] = flat(q[:, 0], q[:, 1] * 60000.0)
    return out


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


def metrics(case_dir: str, keep_cache=False) -> dict:
    import post as PP

    case = pathlib.Path(case_dir)
    if not keep_cache:
        for f in (SCR / "post").glob(f"{case.name}_*.npz"):
            f.unlink()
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
STUDY_KEYS = ("sheet_speed_3mm_mean", "sheet_speed_3mm_min", "sheet_speed_3mm_share_ge_2p5", "sheet_speed_1mm_mean", "bed_shear_max",
              "bed_shear_max_plate", "bed_shear_mean", "fume_caught", "fume_escaped", "box_pressure", "nozzle_pressure")


def load_case(name: str):
    f = SCR / name / "gas_metrics.json"
    return json.loads(f.read_text()) if f.exists() else None


def study():
    """results.json: one record per metric and mesh ('simulated'), and the mesh-convergence table."""
    from post_t3 import gci

    recs, conv, meshes, mon = [], [], {}, {}
    for which, cfg in CFG.items():
        got = {lv: load_case(f"{which}-{lv}") for lv in LEVELS + ("mid",)}
        got = {k: v for k, v in got.items() if v}
        if not got:
            continue
        finest = min(got, key=lambda k: got[k]["h_factor"])
        for lv, r in got.items():
            meshes[f"{cfg} {lv}"] = dict(cells=r["cells"], h_factor=r["h_factor"], background_h_mm=r["background_h_mm"],
                                         iterations=r["convergence"]["iterations"], **r["mesh"])
            mon[f"{cfg} {lv}"] = dict(final_initial_residuals=r["convergence"]["final_initial_residuals"],
                                      monitors_last_20pct=r["monitors"])
            kw = dict(variant=f"Ø40 bed in the {ENC[which]}, current CAD (PR 364's ft_model.py)", mesh=lv, cells=r["cells"],
                      flow_L_min=r["lpm"], headline=(lv == finest))
            recs.append(R.rec(cfg, "argon_flow", r["lpm"], "L/min", "simulated", SRC, "2.5 m/s mean in the 45 x 4 mm slot", **kw))
            for k, (fn, unit, note) in KEYS.items():
                recs.append(R.rec(cfg, k, float(fn(r)), unit, "simulated", SRC,
                                  f"{note}; k-omega SST, {lv} mesh ({r['cells']:,} cells), {int(r['convergence']['iterations'])} iterations", **kw))
        for k in STUDY_KEYS:
            fn, unit, _ = KEYS[k]
            row = dict(case=f"{cfg} cross-flow, Ø40 bed in the {ENC[which]}, 27 L/min", config=cfg, metric=k, unit=unit)
            for lv in LEVELS + ("mid",):
                if lv in got:
                    row[lv] = float(f"{float(fn(got[lv])):.5g}")
            def pct(a, b):
                return float(f"{100 * (row[b] - row[a]) / row[b]:.3g}") if (a in row and b in row and row[b]) else None
            row["change_pct_coarse_to_medium"] = pct("coarse", "medium")
            row["change_pct_medium_to_fine"] = pct("medium", "fine")
            row["change_pct"] = row["change_pct_medium_to_fine"] if row["change_pct_medium_to_fine"] is not None else row["change_pct_coarse_to_medium"]
            if all(lv in row for lv in LEVELS):
                g = gci(row["fine"], row["medium"], row["coarse"], HF["medium"] / HF["fine"], HF["coarse"] / HF["medium"])
                row["kind"] = g["kind"]
                for kk in ("p", "extrapolated", "gci_fine", "spread"):
                    if kk in g:
                        row[{"p": "observed_order", "gci_fine": "gci_fine_frac"}.get(kk, kk)] = float(f"{g[kk]:.4g}")
            conv.append({kk: vv for kk, vv in row.items() if vv is not None})
    R.put("mesh-study", records=recs, convergence=conv,
          meta={"openfoam": "v2406 (opencfd/openfoam-run:2406)", "model": "k-omega SST, simpleFoam, steady, isothermal argon (1.65 kg/m3, 22.6 uPa s)",
                "meshes": meshes, "monitors": mon,
                "mesh_study": "background cell size x 1.6 / 1.0 / 0.8 (make_case.py --res coarse / medium / fine); every refinement level scales with it"})
    for row in conv:
        print(f"{row['config']:9s} {row['metric']:30s} " + " ".join(f"{lv} {row.get(lv, float('nan')):.4g}" for lv in LEVELS) +
              f"  c>m {row.get('change_pct_coarse_to_medium')} %  m>f {row.get('change_pct_medium_to_fine')} %  {row.get('kind', '')}")
    return conv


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
