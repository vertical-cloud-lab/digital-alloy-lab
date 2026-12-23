"""Re-run the fast track's Pareto model with the six subsystem studies' rows, in a scratch copy (issue 522).

    python custom-ded/pareto/subsystems/rerun/rerun.py            # all scenarios, about 2-3 minutes
    python custom-ded/pareto/subsystems/rerun/rerun.py --only reread

`custom-ded/fast-track/` is never written: its model, options, evidence and melt-pool inputs are copied to a
temporary folder, the studies' rows are dropped in, and `pareto.py --out <scenario>` runs there. The results go
to `rerun/out/<scenario>.json` and the table `rerun/out/rerun.md`.

Scenarios:
- baseline: the fast track as merged (a check that the copy reproduces its numbers);
- reread:   every fast-track row a study re-read live replaces the fast track's row (same option_id);
- options:  reread, plus the new options the studies found in the model's eight areas (heat source, feed, head,
            motion, enclosure, cooling, safety, preheat), so they can compete on the fronts;
- picks:    options, plus each study's pick for CuDED-1: rows that replace a derived line (X-CONTROLS, X-GAS, ...)
            are written into that line, and lines CuDED-1 lacks (monitoring, for example) are added to every
            laser configuration. CuDED-1 is then evaluated with the studies' picks in its eight slots.

What the model doesn't do: it has no lever for monitoring or controls beyond their cost, lead and build hours, so
a pick that lowers risk in its study's own terms (height control against z drift, for example) shows up here only
as cost and weeks. The roll-up README says where that matters.
"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SUBS = HERE.parent
CUSTOM = SUBS.parent.parent
FT = CUSTOM / "fast-track"
STUDIES = ["heat-source", "feeders", "atmosphere", "motion", "monitoring", "controls"]
AREAS8 = ["heat_source", "feed", "head", "motion", "enclosure", "cooling", "safety", "preheat"]
PREFIX = {"heat_source": "H-", "feed": "F-", "head": "D-", "motion": "M-", "enclosure": "E-", "cooling": "C-",
          "safety": "S-", "preheat": "P-"}
CUDED1_IDS = ["H-IR1000", "F-POW2CN", "D-CNCOAX", "M-LINKIT", "E-DIYBOX", "C-PHX", "S-LASER", "P-HEAT400"]
COLS = ["option_id", "area", "label", "cost_low", "cost_expected", "cost_high", "lead_weeks_low",
        "lead_weeks_expected", "lead_weeks_high", "build_hours", "wall_kw", "compat", "function_metrics",
        "safety_pass", "status", "source_url", "read_utc", "notes"]
NUM = ["cost_low", "cost_expected", "cost_high", "lead_weeks_low", "lead_weeks_expected", "lead_weeks_high",
       "build_hours"]


def load_ft():
    return pd.read_csv(FT / "options.csv", dtype=str, keep_default_na=False)


def load_study(name):
    p = SUBS / name / "options.csv"
    if not p.exists():
        return None
    df = pd.read_csv(p, dtype=str, keep_default_na=False)
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        raise SystemExit(f"{p}: missing columns {missing}")
    return df[COLS].assign(study=name)


def load_pick(name):
    p = SUBS / name / "pick.json"
    return json.loads(p.read_text()) if p.exists() else None


def fm_keys(ft, area):
    keys = set()
    for s in ft[ft.area == area].function_metrics:
        try:
            keys |= set(json.loads(s or "{}").keys())
        except json.JSONDecodeError:
            pass
    return keys


def check_row(r, ft, problems):
    """A row the model will read must parse and carry the keys evaluate() and the gates use."""
    try:
        fm = json.loads(r.function_metrics or "{}")
    except json.JSONDecodeError as e:
        problems.append(f"{r.study} {r.option_id}: function_metrics is not JSON ({e})")
        return False
    for c in NUM:
        try:
            float(r[c])
        except ValueError:
            problems.append(f"{r.study} {r.option_id}: {c} = {r[c]!r} is not a number")
            return False
    if r.area in AREAS8:
        if not r.option_id.startswith(PREFIX[r.area]):
            problems.append(f"{r.study} {r.option_id}: area {r.area} wants prefix {PREFIX[r.area]}")
            return False
        same = ft[ft.area == r.area]
        need = {"heat_source": {"kind", "melt_source", "p_max_w", "commission_weeks"},
                "feed": {"n_feeders", "powder"}, "head": set(), "motion": {"kind", "fits"},
                "enclosure": {"atmosphere", "class1", "fits_motion"}, "cooling": set(),
                "safety": {"covers"}, "preheat": {"t0_c"}}[r.area]
        if r.area == "heat_source" and fm.get("kind") == "arc":
            need = need | {"route_key", "eff_factor", "p_min_w"}
        miss = sorted(k for k in need if k not in fm)
        tags = dict(kv.split("=", 1) for kv in r.compat.split(";") if "=" in kv)
        ref_tags = set()
        for s in same.compat:
            ref_tags |= {kv.split("=", 1)[0] for kv in s.split(";") if "=" in kv}
        if r.area == "heat_source":
            miss += [f"compat:{k}" for k in ("family", "route", "phases", "cool") if k not in tags]
        if r.area == "cooling" and "capacity_kw" not in fm and r.option_id == "C-PHX":
            miss.append("capacity_kw")
        if miss:
            problems.append(f"{r.study} {r.option_id}: missing {', '.join(miss)} (kept out of the model)")
            return False
    return True


def overlay(ft, studies, scenario, picks, problems, log):
    """Return (options DataFrame, extra derived ids, CuDED-1 config ids) for one scenario."""
    opts = ft.copy().set_index("option_id", drop=False)
    extra, cfg_ids = [], list(CUDED1_IDS)
    if scenario == "baseline":
        return opts.reset_index(drop=True), extra, cfg_ids
    for df in studies:
        for _, r in df.iterrows():
            oid = r.option_id
            if oid in opts.index:
                if not check_row(r, ft, problems):
                    continue
                old = opts.loc[oid]
                opts.loc[oid, COLS] = r[COLS].values
                log.append(f"{r.study}: {oid} re-read: expected ${float(old.cost_expected):,.0f} -> "
                           f"${float(r.cost_expected):,.0f}, lead {old.lead_weeks_expected} -> {r.lead_weeks_expected} wk")
            elif scenario in ("options", "picks") and (r.area in AREAS8 or r.area in ("monitoring", "controls", "derived")):
                if not check_row(r, ft, problems):
                    continue
                opts.loc[oid] = r[COLS].values
                if r.area in AREAS8:
                    log.append(f"{r.study}: new option {oid} ({r.area}) added")
    if scenario == "picks":
        for name, pk in picks.items():
            if not pk:
                continue
            rep = pk.get("replaces_fast_track_rows") or {}
            for ft_id, new_id in rep.items():
                new_ids = new_id if isinstance(new_id, list) else [new_id]
                new_ids = [n for n in new_ids if n in opts.index]
                if not new_ids:
                    problems.append(f"{name}: pick row(s) {new_id} for {ft_id} not found in its options.csv")
                    continue
                if ft_id in cfg_ids and len(new_ids) == 1 and opts.loc[new_ids[0], "area"] in AREAS8:
                    cfg_ids[cfg_ids.index(ft_id)] = new_ids[0]
                    log.append(f"{name}: CuDED-1 slot {ft_id} -> {new_ids[0]}")
                elif ft_id in opts.index and ft_id.startswith("X-"):
                    # a derived line: write the pick's summed numbers into it, keep its id
                    for c in NUM:
                        opts.loc[ft_id, c] = str(sum(float(opts.loc[n, c]) for n in new_ids) if not c.startswith(
                            "lead") else max(float(opts.loc[n, c]) for n in new_ids))
                    wk = [opts.loc[n, "wall_kw"] for n in new_ids if opts.loc[n, "wall_kw"] not in ("", None)]
                    opts.loc[ft_id, "wall_kw"] = str(sum(float(w) for w in wk)) if wk else opts.loc[ft_id, "wall_kw"]
                    opts.loc[ft_id, "notes"] = f"rerun: replaced by {', '.join(new_ids)} ({name} study)"
                    log.append(f"{name}: derived line {ft_id} <- {', '.join(new_ids)}")
                elif ft_id in cfg_ids:
                    problems.append(f"{name}: {ft_id} -> {new_id}: not a single row in the model's areas")
            for a in pk.get("adds_rows") or []:
                if a in opts.index:
                    extra.append(a)
                    log.append(f"{name}: adds {a} to every laser configuration")
                else:
                    problems.append(f"{name}: adds_rows {a} not found in its options.csv")
    return opts.reset_index(drop=True), extra, cfg_ids


def short(oid):
    return oid.split("-", 1)[1] if oid[:2] in {p for p in PREFIX.values()} else oid


def patch_model(src, extra, cuded_cfg):
    s = src
    a1 = '    derived = [opts["X-CONTROLS"], opts["X-GAS"], opts["X-CONS-POWDER"] if powder else opts["X-CONS-WIRE"]]\n'
    assert s.count(a1) == 1, "anchor 1 moved in pareto.py"
    s = s.replace(a1, a1 + f'    derived += [opts[k] for k in {extra!r} if laser and k in opts]\n')
    a2 = '    der = ["X-CONTROLS", "X-GAS", "X-CONS-POWDER" if powder else "X-CONS-WIRE"]\n'
    assert s.count(a2) >= 1, "anchor 2 moved in pareto.py"
    s = s.replace(a2, a2 + f'    der += [k for k in {extra!r} if opts[p["heat_source"]].tags["family"] == "laser"]\n')
    a3 = 'CUDED1 = {"CuDED-1, commercial feeders": "IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400",\n'
    assert s.count(a3) == 1, "anchor 3 moved in pareto.py"
    s = s.replace(a3, 'CUDED1 = {"CuDED-1, subsystem picks": "' + cuded_cfg + '",\n          "CuDED-1, subsystem picks, atomizer panel": "'
                  + cuded_cfg + '@ATOM",\n' + a3.replace("CUDED1 = {", "          "))
    return s


def run_scenario(name, ft, studies, picks, args):
    problems, log = [], []
    opts, extra, cfg_ids = overlay(ft, studies, name, picks, problems, log)
    cfg = "/".join(short(o) for o in cfg_ids)
    tmp = Path(tempfile.mkdtemp(prefix=f"ft-rerun-{name}-"))
    dst = tmp / "fast-track"
    dst.mkdir()
    for f in ["evidence.csv"]:
        shutil.copy(FT / f, dst / f)
    shutil.copytree(FT / "inputs", dst / "inputs")
    opts[COLS].to_csv(dst / "options.csv", index=False)
    (dst / "pareto.py").write_text(patch_model((FT / "pareto.py").read_text(), extra, cfg))
    cmd = [sys.executable, str(dst / "pareto.py"), "--out", name]
    if Path("/tmp/dal-tools/heavy.py").exists() and not args.no_queue:
        cmd = [sys.executable, "/tmp/dal-tools/heavy.py", "--"] + cmd
    r = subprocess.run(cmd, cwd=dst, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"{name}: pareto.py failed:\n{r.stderr[-2000:]}")
    summ = json.loads((dst / "out" / name / "summary.json").read_text())
    front3 = pd.read_csv(dst / "out" / name / "front_goal3_powder_gradient.csv")
    res = dict(scenario=name, cuded1_config=cfg, extra_lines=extra, log=log, problems=problems,
               picks=summ.get("picks"), reference_configs=summ.get("reference_configs"),
               front_sizes=summ.get("front_sizes"),
               goal3_front_top=front3.head(12)[[c for c in front3.columns if c in (
                   "config", "cost_exp_cu_alloy", "cost_low_cu_alloy", "cost_high_cu_alloy", "weeks_exp_cu_alloy",
                   "density_cu_alloy", "risk_cu_alloy", "circuit_cu_alloy")]].to_dict("records"))
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / f"{name}.json").write_text(json.dumps(res, indent=1, default=float))
    shutil.rmtree(tmp, ignore_errors=True)
    return res


def money(x):
    return f"${round(float(x) / 500) * 500:,.0f}"


def table(results):
    out = ["| Scenario | CuDED-1 as configured | Expected (low-high) | Machine / facility + approvals | Weeks, expected (low-high) | Density, % | Risk | Goal 3 pick | Goal 3 pick, expected |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        refs = r["reference_configs"] or {}
        key = "CuDED-1, subsystem picks" if "CuDED-1, subsystem picks" in refs else "CuDED-1, commercial feeders"
        c = refs.get(key)
        g3 = (r["picks"] or {}).get("goal3_powder_gradient")
        if c:
            cell = (f"{money(c['cost_exp'])} ({money(c['cost_low'])}-{money(c['cost_high'])}) | "
                    f"{money(c['cost_machine_exp'])} / {money(c['cost_facility_exp'])} | "
                    f"{c['weeks_exp']:.1f} ({c['weeks_low']:.1f}-{c['weeks_high']:.1f}) | {c['density']:.1f} | {c['risk']:.2f}")
        else:
            cell = "not feasible in this scenario | | | |"
        g3c = f"`{g3['config']}` | {money(g3['cost_exp'])}" if g3 else "none | -"
        out.append(f"| {r['scenario']} | `{c['config'] if c else r['cuded1_config']}` | {cell} | {g3c} |")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", default=["baseline", "reread", "options", "picks"])
    ap.add_argument("--no-queue", action="store_true", help="don't use the session's two-slot heavy-job queue")
    args = ap.parse_args()
    ft = load_ft()
    studies = [d for d in (load_study(s) for s in STUDIES) if d is not None]
    picks = {s: load_pick(s) for s in STUDIES}
    results = [run_scenario(n, ft, studies, picks, args) for n in args.only]
    md = ["# Fast-track model re-run with the subsystem studies (generated by rerun.py)", "",
          f"Studies with an options.csv: {', '.join(sorted(set(d.study.iloc[0] for d in studies))) or 'none'}.", "",
          table(results), ""]
    for r in results:
        md += [f"## {r['scenario']}", ""]
        md += [f"- {x}" for x in r["log"]] or ["- no rows changed"]
        if r["problems"]:
            md += ["", "Rows kept out of the model:", ""] + [f"- {x}" for x in r["problems"]]
        md.append("")
    (HERE / "out" / "rerun.md").write_text("\n".join(md))
    print("\n".join(md[:8]))


if __name__ == "__main__":
    main()
