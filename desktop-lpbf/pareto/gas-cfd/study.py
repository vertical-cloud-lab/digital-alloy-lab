"""Three-mesh studies of the reported cases (issue 389): coarse from rest, medium mapped from the coarse solution, fine
mapped from the medium, each averaged over its last iterations; metrics, spatter on every mesh, and a GCI per metric.

  python study.py run NAME --spec spec.json [--np 2 2 4] [--iters 600 500 400]
  python study.py gci NAME             # out/studies/NAME.json from the three out/cases/NAME_{coarse,medium,fine}.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import batch  # noqa: E402
import gci as G  # noqa: E402

LEVELS = ("coarse", "medium", "fine")
OUT = HERE / "out" / "studies"


def metric_list(m: dict) -> dict:
    """The numbers a study reports, by name."""
    sh, sp = m["sheet"], m["shear"]["plate"]
    d = {
        "sheet_mean_3mm_m_s": sh["z3"]["mean"],
        "sheet_min_3mm_m_s": sh["z3"]["min"],
        "share_plate_ge_2p5_3mm": sh["z3"]["share_ge_2p5"],
        "sheet_mean_1mm_m_s": sh["z1"]["mean"],
        "sheet_mean_5mm_m_s": sh["z5"]["mean"],
        "tau_max_plate_Pa": sp["max"],
        "tau_p99_plate_Pa": sp["p99"],
        "tau_mean_plate_Pa": sp["mean"],
        "frac_plate_tau_gt_0p118": sp["frac_above_hi"],
        "fume_caught": m["fume"]["caught"],
        "p_exit_total_Pa": m["pressure"]["inlet_total_Pa"],
    }
    if "build_share_ge_2p5" in sh["z3"]:
        d["share_build_ge_2p5_3mm"] = sh["z3"]["build_share_ge_2p5"]
    if "build" in m["shear"]:
        d["tau_max_build_Pa"] = m["shear"]["build"]["max"]
        d["tau_mean_build_Pa"] = m["shear"]["build"]["mean"]
    if "gap_upstream" in m["shear"] and m["shear"]["gap_upstream"].get("max") is not None:
        d["tau_max_upstream_Pa"] = m["shear"]["gap_upstream"]["max"]
    if m["shear"].get("gap_upstream_2mm", {}).get("max") is not None:
        d["tau_max_upstream_2mm_Pa"] = m["shear"]["gap_upstream_2mm"]["max"]
    if "spatter" in m:
        for mat in ("AlSi10Mg", "316L"):
            d[f"spatter_back_on_build_{mat}"] = m["spatter"][mat]["mean_over_sizes"]["build"]
    return d


def run(name: str, spec: dict, nps=(2, 2, 2), iters=(600, 500, 400), avgs=(250, 200, 150), levels=LEVELS,
        mems=("3g", "5g", "8g")):
    """Three meshes in order (coarsest first); each level after the first starts from the one before (mapFields)."""
    prev = None
    for idx, lev in enumerate(levels):
        s = dict(spec, iters=iters[idx], avg=avgs[idx])
        m = batch.run_one(f"{name}_{lev}", s, lev, np_=nps[idx], mem=mems[idx], spatter=True, mapfrom=prev)
        prev = batch.SCR / f"{name}_{lev}"
        if "error" in m:
            print(name, lev, "ERROR", m["error"][:300], flush=True)
            return None
        sh, sp = m["sheet"]["z3"], m["shear"]["plate"]
        print(f"{name}_{lev}: {m['cells']} cells {m['clock_solve_s']:.0f}+{m['clock_post_s']:.0f} s; 3 mm {sh['mean']:.3f} "
              f"m/s, >=2.5 {sh['share_ge_2p5']:.3f}; tau max {sp['max']:.4f} mean {sp['mean']:.4f}; fume "
              f"{m['fume']['caught']:.3f}; spatter Al {m['spatter']['AlSi10Mg']['mean_over_sizes']['build']:.3f}", flush=True)
    return summarize(name)


ALL_LEVELS = ("xcoarse", "coarse", "medium", "fine")


def extend(name: str, spec: dict, lev: str = "fine", np_: int = 2, iters: int = 400, avg: int = 150, mem: str = "8g"):
    """One more mesh, started from the finest one run so far, for a case whose third mesh still moved."""
    done = [l for l in ALL_LEVELS if (batch.OUT / f"{name}_{l}.json").exists() and l != lev]
    m = batch.run_one(f"{name}_{lev}", dict(spec, iters=iters, avg=avg), lev, np_=np_, mem=mem, spatter=True,
                      mapfrom=batch.SCR / f"{name}_{done[-1]}")
    if "error" in m:
        print(name, lev, "ERROR", m["error"][:300], flush=True)
        return None
    return summarize(name)


def summarize(name: str):
    ms = {}
    for lev in ALL_LEVELS:
        p = batch.OUT / f"{name}_{lev}.json"
        if p.exists():
            ms[lev] = json.loads(p.read_text())
    out = dict(name=name, levels={k: dict(cells=v["cells"], metrics=metric_list(v), p_residual_last=v.get("p_residual_last"),
                                          yplus_floor_max=v.get("yplus_floor_max"), checkMesh_ok=v.get("checkMesh_ok"),
                                          clock_s=v.get("clock_solve_s")) for k, v in ms.items() if "error" not in v})
    have = [l for l in ALL_LEVELS if l in out["levels"]]
    if len(have) >= 3:
        c3, m2, f1 = have[-3:]              # the three finest meshes run
        L = out["levels"]
        out["gci_levels"] = [f1, m2, c3]
        dim = 2 if next(iter(ms.values()))["spec"].get("mode") == "2d" else 3
        out["gci"] = {}
        for k in L[f1]["metrics"]:
            if all(k in L[l]["metrics"] for l in (f1, m2, c3)):
                out["gci"][k] = G.gci(L[f1]["metrics"][k], L[m2]["metrics"][k], L[c3]["metrics"][k],
                                      L[f1]["cells"], L[m2]["cells"], L[c3]["cells"], dim=dim)
    spec = next(iter(ms.values()))["spec"] if ms else {}
    out["spec"] = spec
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1))
    return out


def repost_plate(src: str, dst: str, plate: str):
    """A smaller plate inside a case already run (the Ø25 sleeve in the Ø40 well uses the Ø40's nozzle and collector):
    the same flow fields, the metrics, fume and spatter taken over the new plate. The gaps grow so the nozzle and the
    collector stay where they were."""
    import families as F
    import gpost
    for lev in ALL_LEVELS:
        p = batch.OUT / f"{src}_{lev}.json"
        if not p.exists():
            continue
        m0 = json.loads(p.read_text())
        if "error" in m0:
            continue
        c = gpost.Case(m0["case"])
        s0 = c.s
        lay0 = __import__("gcfd").layout(s0)
        pl = F.PLATES[plate]
        s1 = json.loads(json.dumps(s0))
        s1["plate"], s1["build"], s1["plate_id"] = pl["plate"], pl["build"], plate
        l1 = __import__("gcfd").layout(dict(s1, noz=dict(s1["noz"], gap=0.0), col=dict(s1["col"], gap=0.0)))
        s1["noz"]["gap"] = round(l1["yn"] - lay0["yn"], 6)
        s1["col"]["gap"] = round(lay0["yc"] - l1["yc"], 6)
        c.s = s1
        c.lay = __import__("gcfd").layout(s1)
        m = dict(case=m0["case"], res=m0["res"], cells=m0["cells"], mode=m0["mode"], time=m0["time"], spec=s1,
                 checkMesh_ok=m0.get("checkMesh_ok"), p_residual_last=m0.get("p_residual_last"),
                 sheet=c.sheet(), shear=c.shear(), pressure=c.pressures(), fume=c.fume(),
                 yplus_floor_max=m0.get("yplus_floor_max"), yplus_floor_mean=m0.get("yplus_floor_mean"))
        m["spatter"] = c.spatter(True)
        m["name"], m["reposted_from"] = f"{dst}_{lev}", f"{src}_{lev}"
        m["clock_solve_s"], m["cells"] = m0.get("clock_solve_s"), m0["cells"]
        (batch.OUT / f"{dst}_{lev}.json").write_text(json.dumps(m, indent=1))
        print(dst, lev, "3 mm", round(m["sheet"]["z3"]["mean"], 3), "share", round(m["sheet"]["z3"]["share_ge_2p5"], 3),
              "tau max", round(m["shear"]["plate"]["max"], 4), flush=True)
    return summarize(dst)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("run", "gci"))
    ap.add_argument("name")
    ap.add_argument("--spec")
    ap.add_argument("--np", type=int, nargs=3, default=[2, 2, 4])
    ap.add_argument("--iters", type=int, nargs=3, default=[600, 500, 400])
    ap.add_argument("--levels", nargs="+", default=list(LEVELS))
    a = ap.parse_args()
    if a.what == "run":
        sp = json.loads(pathlib.Path(a.spec).read_text())
        r = run(a.name, sp, nps=tuple(a.np), iters=tuple(a.iters), levels=a.levels)
    else:
        r = summarize(a.name)
    if r and "gci" in r:
        for k, v in r["gci"].items():
            print(f"{k}: {v['f_coarse']:.4g} / {v['f_medium']:.4g} / {v['f_fine']:.4g}  {v['kind']}  p={v.get('p')}  "
                  f"GCI={v.get('gci_fine')}")
