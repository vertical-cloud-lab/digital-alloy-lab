"""The scatter of a continued default case: sample every written solution (as b3_full_machine_cfd.py's scatter does), with
post.py's own functions: the bed over Ø75, the bed shear, the beam axis (window_stats), the pressure drop, and (every `pstep`
iterations) the particle fates into the slide recess. None of the default-case runs converges (residuals level off at 2-7e-3),
so a single solution's numbers carry a scatter this measures (2026-12-09, PR 266: the Ø88 lid stack against the old one).

    default_scatter.py OUT.json LABEL=DIR [LABEL=DIR ...]     # sample each continued case DIR into OUT.json under LABEL
    default_scatter.py --table OUT.json                       # the ranges, one column per LABEL, as a markdown table"""
import importlib.util, json, pathlib, re, shutil, sys, tempfile, time
def table(d):
    def rng(vals, f="{:.2f}"):
        lo, hi = min(vals), max(vals)
        return f.format(lo) if f.format(lo) == f.format(hi) else f"{f.format(lo)}–{f.format(hi)}"
    rows = [
     ("Ø75 at 3 mm: mean", lambda s: s["d75_z3"]["mean"], "{:.2f}", False),
     ("Ø75 at 3 mm: min", lambda s: s["d75_z3"]["min"], "{:.2f}", False),
     ("Ø75 at 3 mm: max", lambda s: s["d75_z3"]["max"], "{:.2f}", False),
     ("Ø75 at 1 / 10 mm: mean", None, None, False),
     ("Ø75 share >= 2 m/s at 3 mm (%)", lambda s: 100 * s["d75_z3"]["frac_ge_2"], "{:.1f}", False),
     ("bed shear over Ø75: mean (Pa)", lambda s: s["shear_d75"]["mean"], "{:.3f}", False),
     ("bed shear over Ø75: max (Pa)", lambda s: s["shear_d75"]["max"], "{:.3f}", False),
     ("under the slide, z 121: mean speed", lambda s: s["window"]["z121"]["mean_speed"], "{:.2f}", False),
     ("z 121: mean Uy (+ = toward the back wall)", lambda s: s["window"]["z121"]["mean_uy"], "{:+.2f}", False),
     ("z 117: mean speed", lambda s: s["window"]["z117"]["mean_speed"], "{:.2f}", False),
     ("z 110: mean speed", lambda s: s["window"]["z110"]["mean_speed"], "{:.2f}", False),
     ("z 90: mean speed", lambda s: s["window"]["z90"]["mean_speed"], "{:.2f}", False),
     ("z 60: mean speed", lambda s: s["window"]["z60"]["mean_speed"], "{:.2f}", False),
     ("pressure drop (Pa)", lambda s: s["dp"], "{:.0f}", False),
     ("condensate from 1-10 mm into the slide recess (%)", lambda s: 100 * s["condensate"]["slide_recess"], "{:.1f}", True),
     ("condensate from 10-30 mm into the slide recess (%)", lambda s: 100 * s["condensate_10_30"]["slide_recess"], "{:.1f}", True),
     ("condensate from 1-10 / 10-30 mm near the window axis above z 105 (%)", None, None, True),
     ("spatter 100 um into the slide recess (%)", lambda s: 100 * s["spatter"]["100 um"]["slide_recess"], "{:.1f}", True),
     ("spatter 150 um into the slide recess (%)", lambda s: 100 * s["spatter"]["150 um"]["slide_recess"], "{:.1f}", True),
     ("spatter 150 um on the lid outside the recess (%)", lambda s: 100 * s["spatter"]["150 um"]["ceiling"], "{:.1f}", True),
     ("spatter 150 um, recess + lid (%)", lambda s: 100 * (s["spatter"]["150 um"]["ceiling"] + s["spatter"]["150 um"]["slide_recess"]), "{:.1f}", True),
    ]
    labs = list(d)
    print("| | " + " | ".join(f"{l} ({len(d[l]['snapshots'])} solutions, {d[l]['snapshots'][0]['iteration']:.0f}-{d[l]['snapshots'][-1]['iteration']:.0f})" for l in labs) + " |")
    print("|---|" + "---|" * len(labs))
    for name, f, fmt, part in rows:
        cells = []
        for l in labs:
            S = [s for s in d[l]["snapshots"] if (not part or "spatter" in s)]
            if f is None:
                if "1 / 10" in name:
                    cells.append(rng([s["d75_z1_mean"] for s in S]) + " / " + rng([s["d75_z10_mean"] for s in S]))
                else:
                    cells.append(rng([100 * s["condensate"]["passed_within_30mm_of_window_axis_above_z105"] for s in S], "{:.1f}") + " / " +
                                 rng([100 * s["condensate_10_30"]["passed_within_30mm_of_window_axis_above_z105"] for s in S], "{:.1f}"))
            else:
                cells.append(rng([f(s) for s in S], fmt))
        print(f"| {name} | " + " | ".join(cells) + " |")


if sys.argv[1] == "--table":
    table(json.loads(pathlib.Path(sys.argv[2]).read_text()))
    sys.exit(0)
spec = importlib.util.spec_from_file_location("pb", pathlib.Path(__file__).with_name("post.py"))
PB = importlib.util.module_from_spec(spec); spec.loader.exec_module(PB)
out = pathlib.Path(sys.argv[1]); pstep = 100
res = json.loads(out.read_text()) if out.exists() else {}
with tempfile.TemporaryDirectory() as tmp:
    for arg in sys.argv[2:]:
        label, d = arg.split("=", 1)
        d = pathlib.Path(d).resolve()
        times = sorted((p for p in d.iterdir() if p.is_dir() and re.fullmatch(r"[0-9.]+", p.name) and float(p.name) > 0), key=lambda p: float(p.name))
        snaps = []
        t_first = float(times[0].name)
        for t in times:
            v = pathlib.Path(tmp) / f"{label}_{t.name}"; v.mkdir()
            for n in ("constant", "system"):
                (v / n).symlink_to(d / n)
            (v / t.name).symlink_to(t); (v / "case.foam").write_text(""); shutil.copy(d / "case_meta.json", v / "case_meta.json")
            cs = PB.Case(v)
            sh, _, _ = PB.floor_shear(cs)
            pr = PB.pressure(cs)
            bed = PB.bed_stats(cs)
            s = dict(iteration=float(cs.time), d75_z3=bed["z3_d75"], d75_z1_mean=bed["z1_d75"]["mean"], d75_z10_mean=bed["z10_d75"]["mean"],
                     shear_d75=sh["d75"], window=PB.window_stats(cs), dp=pr["inlet port"] - pr["outlet port"])
            if (float(t.name) - t_first) % pstep == 0:
                t0 = time.time()
                sp, _ = PB.track_spatter(cs)
                cd, _ = PB.track_condensate(cs)
                cd2, _ = PB.track_condensate(cs, zr=(10.0, 30.0), seed=3)
                s["spatter"] = {k: dict(slide_recess=v["slide_recess"], ceiling=v["ceiling"], back_on_d75_plate=v["back_on_d75_plate"]) for k, v in sp.items()}
                s["condensate"] = {k: cd[k] for k in ("slide_recess", "outlet", "passed_within_30mm_of_window_axis_above_z105", "rose_above_z60")}
                s["condensate_10_30"] = {k: cd2[k] for k in ("slide_recess", "outlet", "passed_within_30mm_of_window_axis_above_z105", "rose_above_z60")}
                s["particle_s"] = time.time() - t0
            snaps.append(s)
            print(label, t.name, f"z3 {s['d75_z3']['mean']:.3f} z121 {s['window']['z121']['mean_speed']:.3f} dp {s['dp']:.1f}",
                  (f"cond {100*s['condensate']['slide_recess']:.1f}/{100*s['condensate_10_30']['slide_recess']:.1f} %, spatter150 {100*s['spatter']['150 um']['slide_recess']:.1f} %" if "spatter" in s else ""), flush=True)
        res[label] = dict(case=str(d), snapshots=snaps)
        out.write_text(json.dumps(res, indent=1))
