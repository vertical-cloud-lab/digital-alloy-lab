"""What fixturing's bench FEA would do to the front: a what-if, not a level of the design space.

The frame sub-score and R-FRAME-60HZ read each frame's first mode with the full head on a rigid base (`space.py`'s
frame levels: g3 43.1, g4b 55.4, welded 74.7 Hz). Fixturing (#409, PR 421, merged 2026-12-12 20:48 UTC) re-ran the
gantry on the anchored bench (`desktop-lpbf/fast-track/analysis/out/fea/fixturing.md`): the
design as drawn (T-slot g4b with B10's knee braces) moves the head against the bed at 33.7 Hz on the bench, against
46.5 Hz on a rigid base, and "nothing on this bench passes" 60 Hz.

This script puts the bench in series with each frame (1/f^2 = 1/f_frame^2 + 1/f_bench^2), with f_bench fitted to that
one pair (46.5 -> 33.7 Hz gives f_bench = 48.9 Hz). Check against a case the fit didn't use: B10 with every base and
back-post joint doubled is 50.1 Hz rigid, so the model gives 35.0 Hz on the bench; fixturing's FEA gives 35.6 Hz.
Each frame's rigid first mode is fixturing's where it has one (g4b 46.5, welded steel 70.1 Hz) and otherwise the
level's own number times fixturing's base-frame correction (46.5 / 55.43: round 3 fixed the back posts at the
support rail, which the real base frame isn't). Then it re-scores the function (frame weight 0.10 in the geometric
mean), rebuilds the front from `pareto.csv.gz` with the same objectives and the same knee rule, and re-applies the
requirements check's picks. It does this twice: on fixturing's 12/25 mm mesh (above) and on its 9/18 mm mesh, where
the design as drawn is 47.8 Hz rigid and its first half-motion mode on the bench is 38.8 Hz (fixturing.md's mesh
table: the 33.7 Hz mode moves the spot by 0.43 there), which gives f_bench = 66.4 Hz.

    python bench_frames.py      # after run_front.py: writes bench_frames.md and bench_frames.json
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pandas as pd

import evaluate as E
import requirements_check as RQ
import run_front as RF
import space as S

HERE = pathlib.Path(__file__).resolve().parent
SRC = "desktop-lpbf/fast-track/analysis/out/fea/fixturing.md (PR 421, merged 2026-12-12 20:48 UTC)"
RIGID_AS_DRAWN, BENCH_AS_DRAWN = 46.5, 33.7          # fixturing.md gantry table: rigid bench top / anchored bench, + B10
FINE_RIGID, FINE_BENCH = 47.8, 38.8                  # fixturing.md mesh table, 9/18 mm: rigid / first half-motion mode


def fit(rigid, bench):
    return (1.0 / bench ** 2 - 1.0 / rigid ** 2) ** -0.5


def rigid_table(as_drawn):
    corr = as_drawn / S.LEVELS["frame"]["g4b"].meta["f1_Hz"]
    out = {"g4b": (as_drawn, "fixturing's rigid-base run of the design as drawn"),
           "welded": (70.1, "fixturing's welded steel frame on a rigid base")}
    for k in ("g3", "portal", "portal_steel"):
        out[k] = (S.LEVELS["frame"][k].meta["f1_Hz"] * corr,
                  f"the level's {S.LEVELS['frame'][k].meta['f1_Hz']:.1f} Hz times {corr:.3f}")
    return out


F_BENCH = fit(RIGID_AS_DRAWN, BENCH_AS_DRAWN)
F_BENCH_FINE = fit(FINE_RIGID, FINE_BENCH)
BASE_CORR = RIGID_AS_DRAWN / S.LEVELS["frame"]["g4b"].meta["f1_Hz"]
RIGID = rigid_table(RIGID_AS_DRAWN)
RIGID_FINE = rigid_table(FINE_RIGID)


def series(f, fb=None):
    return (1.0 / f ** 2 + 1.0 / (fb or F_BENCH) ** 2) ** -0.5


def s_frame(hz):
    return min(1.0, max(0.0, 0.5 + 0.5 * (hz - 40.0) / 20.0))      # evaluate.py: 0.5 at 40 Hz, 1 at 60 Hz


def main():
    d = pd.read_csv(HERE / "pareto.csv.gz", low_memory=False)
    d = d[(d["safety_pass"] == "yes") & (d["byu_assembles"] == "yes")].copy()
    bench = {k: series(v[0]) for k, v in RIGID.items()}
    s_new = d["frame"].map(lambda k: s_frame(bench[k]) if k in bench else np.nan)
    ok = s_new.notna() & (d["s_frame"] > 0)
    d.loc[ok, "function_bench"] = d.loc[ok, "function_score"] * (s_new[ok] / d.loc[ok, "s_frame"]) ** E.WEIGHTS["frame"]
    d.loc[~ok, "function_bench"] = d.loc[~ok, "function_score"]
    d["s_frame_bench"] = s_new.where(ok, d["s_frame"])
    obj = lambda col: np.c_[-d[col], d["weeks_expected"],  # noqa: E731
                            d["price_ex_facility_expected_usd"] + 1e-6 * d["price_expected_usd"]]
    plan_front = RF.nondominated(obj("function_score"))
    new_front = RF.nondominated(obj("function_bench"))
    assert plan_front.sum() == (d["dominated"] == "no").sum(), "pareto.csv.gz's front isn't the plan's front"

    def knee(mask, col):
        f = d[mask]
        F = obj(col)[mask]
        lo, hi = F.min(0), F.max(0)
        span = np.where(hi - lo > 1e-9, hi - lo, 1.0)
        cand = (f["weeks_expected"] <= RF.TARGET_WEEKS[1]).to_numpy()
        cand = cand if cand.any() else np.ones(len(f), bool)
        Z = (F[cand] - lo) / span
        return f[cand].iloc[int(np.argmin(np.sqrt((Z ** 2).sum(1))))]["id"]

    def req_picks(mask, col):
        f = d[mask].copy()
        f["function_score"] = f[col]
        f["s_frame"] = f[{"function_bench": "s_frame_bench", "function_bench_fine": "s_frame_bench_fine"}.get(
            col, "s_frame")]
        rows = []
        for _, r in f.iterrows():
            row = {k: (str(v) if not isinstance(v, str) else v) for k, v in r.items()}
            row["sub_scores"] = " ".join(f"{k}={r['s_' + k]}" for k in E.WEIGHTS)
            rows.append(row)
        out = []
        for row in rows:
            T, oq, three, od = RQ.check(row)
            hard = [k for k, (s, _) in T.items() if RQ.KINDS[k] == "hard" and s == "fail"]
            out.append(dict(hard_fails=" ".join(hard), **{k: f"{s}: {t}" for k, (s, t) in T.items()}))
        return RQ.pick_with_requirements(rows, out)["picks"]

    plan_picks, new_picks = req_picks(plan_front, "function_score"), req_picks(new_front, "function_bench")
    res = dict(source=SRC, f_bench_Hz=round(F_BENCH, 1),
               frames={k: dict(rigid_Hz=round(RIGID[k][0], 1), rigid_basis=RIGID[k][1], bench_Hz=round(bench[k], 1),
                               s_frame_plan=round(s_frame(S.LEVELS["frame"][k].meta["f1_Hz"]), 3),
                               s_frame_bench=round(s_frame(bench[k]), 3)) for k in RIGID},
               plan=dict(front=int(plan_front.sum()), knee=knee(plan_front, "function_score"), picks=plan_picks),
               bench=dict(front=int(new_front.sum()), knee=knee(new_front, "function_bench"), picks=new_picks,
                          frames=d[new_front]["frame"].value_counts().to_dict()))
    drop = (d["function_score"] - d["function_bench"])[plan_front]
    res["front_drop"] = dict(min=round(float(drop.min()), 3), max=round(float(drop.max()), 3),
                             by_frame={k: [round(float(v.min()), 3), round(float(v.max()), 3)]
                                       for k, v in drop.groupby(d[plan_front]["frame"])})
    left = sorted(set(d[plan_front]["id"]) - set(d[new_front]["id"]))
    joined = sorted(set(d[new_front]["id"]) - set(d[plan_front]["id"]))
    res["left_front"], res["joined_front"] = left, joined

    # the same on fixturing's finer mesh (9/18 mm)
    bench2 = {k: series(v[0], F_BENCH_FINE) for k, v in RIGID_FINE.items()}
    s2 = d["frame"].map(lambda k: s_frame(bench2[k]) if k in bench2 else np.nan)
    ok2 = s2.notna() & (d["s_frame"] > 0)
    # its own columns: the 12/25 mm case's "function_bench" stays for the tables below (reviewer finding, 2026-12-12)
    d["function_bench_fine"] = d["function_score"]
    d.loc[ok2, "function_bench_fine"] = (d.loc[ok2, "function_score"]
                                         * (s2[ok2] / d.loc[ok2, "s_frame"]) ** E.WEIGHTS["frame"])
    d["s_frame_bench_fine"] = s2.where(ok2, d["s_frame"])
    fine_front = RF.nondominated(obj("function_bench_fine"))
    fine_picks = req_picks(fine_front, "function_bench_fine")
    drop2 = (d["function_score"] - d["function_bench_fine"])[plan_front]
    res["fine_mesh"] = dict(
        f_bench_Hz=round(F_BENCH_FINE, 1), rigid_as_drawn_Hz=FINE_RIGID, bench_as_drawn_Hz=FINE_BENCH,
        frames={k: dict(rigid_Hz=round(RIGID_FINE[k][0], 1), bench_Hz=round(bench2[k], 1),
                        s_frame_bench=round(s_frame(bench2[k]), 3)) for k in RIGID_FINE},
        front=int(fine_front.sum()), knee=knee(fine_front, "function_bench_fine"), picks=fine_picks,
        front_drop=dict(min=round(float(drop2.min()), 3), max=round(float(drop2.max()), 3)),
        left_front=sorted(set(d[plan_front]["id"]) - set(d[fine_front]["id"])),
        joined_front=sorted(set(d[fine_front]["id"]) - set(d[plan_front]["id"])),
        pick_function=dict(zip(d[plan_front]["id"], d[plan_front]["function_bench_fine"].round(3))))
    (HERE / "bench_frames.json").write_text(json.dumps(res, indent=1))

    by_id = d.set_index("id")
    r500 = lambda x: int(round(x / 500.0)) * 500  # noqa: E731

    def fmt(pid, col):
        r = by_id.loc[pid]
        return (f"`{RF.short(pid) if hasattr(RF, 'short') else pid}`: function {r[col]:.3f}, "
                f"{r['weeks_expected']:.1f} weeks, ${r500(r['price_ex_facility_expected_usd']):,} all-in")

    L = ["# If the bench sets the frame's stiffness (fixturing's FEA, a what-if)", "",
         "Generated by `bench_frames.py` from `pareto.csv.gz`. Source: " + SRC + ". The bench in series with each "
         f"frame, f_bench = {F_BENCH:.1f} Hz fitted to the design as drawn ({RIGID_AS_DRAWN} Hz rigid, "
         f"{BENCH_AS_DRAWN} Hz anchored on the bench); check: B10 with the joints doubled, 50.1 Hz rigid, comes out at "
         f"{series(50.1):.1f} Hz against fixturing's 35.6. The frame sub-score is evaluate.py's (0.5 at 40 Hz, 1 at "
         "60 Hz), weight 0.10 in the function's geometric mean. Weeks and prices don't change.", "",
         "| Frame | Rigid first mode (Hz) | Basis | On the bench (Hz) | Frame sub-score, plan | On the bench |",
         "|---|---:|---|---:|---:|---:|"]
    for k, v in res["frames"].items():
        L.append(f"| {k} | {v['rigid_Hz']} | {v['rigid_basis']} | {v['bench_Hz']} | {v['s_frame_plan']} | "
                 f"{v['s_frame_bench']} |")
    L += ["", f"**R-FRAME-60HZ** misses on every frame (at most {max(bench.values()):.1f} Hz on the bench).", "",
          f"**The function** of the {res['plan']['front']} points on the front as run falls by "
          f"{res['front_drop']['min']:.3f}-{res['front_drop']['max']:.3f} ("
          + ", ".join(f"{k} {v[0]:.3f}-{v[1]:.3f}" for k, v in res["front_drop"]["by_frame"].items()) + ").", "",
          f"**The front:** {res['plan']['front']} points as run, {res['bench']['front']} on the bench "
          f"({', '.join(f'{k} {v}' for k, v in res['bench']['frames'].items())}); {len(left)} leave, "
          f"{len(joined)} join.", "",
          "| Pick | As run | On the bench |", "|---|---|---|",
          f"| Optimizer knee | {fmt(res['plan']['knee'], 'function_score')} | "
          f"{fmt(res['bench']['knee'], 'function_bench')} |"]
    for role in plan_picks:
        a = plan_picks[role]
        b = new_picks.get(role)
        L.append(f"| {role} | {fmt(a, 'function_score')} | {fmt(b, 'function_bench') if b else 'none'} |")
    fm = res["fine_mesh"]
    same = all(fm["picks"].get(k) == v for k, v in plan_picks.items()) and fm["knee"] == res["plan"]["knee"]
    L += ["", f"**On fixturing's finer mesh** (9/18 mm: the design as drawn {FINE_RIGID} Hz rigid, {FINE_BENCH} Hz on "
          f"the bench, so f_bench = {F_BENCH_FINE:.1f} Hz): "
          + ", ".join(f"{k} {v['bench_Hz']} Hz" for k, v in fm["frames"].items())
          + f" on the bench. R-FRAME-60HZ still misses on every frame (at most "
          f"{max(v['bench_Hz'] for v in fm['frames'].values()):.1f} Hz). The function falls by "
          f"{fm['front_drop']['min']:.3f}-{fm['front_drop']['max']:.3f}; the front has {fm['front']} points "
          f"({len(fm['left_front'])} leave, {len(fm['joined_front'])} join); "
          + ("the knee and the picks are the same as run." if same else
             "the knee or a pick changes: " + json.dumps(fm["picks"]) + ".")]
    if joined:
        L += ["", "Joined the front (12/25 mm mesh): " + ", ".join(f"`{x}`" for x in joined)]
    if left:
        L += ["", "Left the front (12/25 mm mesh): " + ", ".join(f"`{x}`" for x in left)]
    (HERE / "bench_frames.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
