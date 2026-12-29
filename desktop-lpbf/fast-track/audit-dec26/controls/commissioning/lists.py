"""Every scan list the commissioning and bench steps would send to the scan controller, through the host driver's
build_records and both list checks: the driver's Python rules (ftctl/hw/xy2.py check_list) and the firmware's own C
walk (xy2_core.c xy2_check_list, through the audit rig's librig.so). Audit 7 of 8 (issue 666), part: commissioning.

    /tmp/venv/bin/python lists.py

Writes lists-results.json, lists-results.csv and lists-results.md next to this file. Changes nothing else.

How the branches are joined (nothing is copied or edited):
- The driver, the rules, config, scanprog, backref, field and fieldcal are PR 556's (6b4855a), imported as the package
  `ftctl` from /tmp/wt/pr556/.../control (rig.use_control()).
- PR 508's commission.py (c7437d4) and PR 510's commission.py (bda5bdc) are each loaded from their own work tree as an
  extra module of that package (ftctl.commission_pr508, ftctl.commission_pr510), so their relative imports
  (.backref, .field, .config, .faults, .scanprog) resolve to PR 556's files. backref.py, field.py and scanprog.py are
  byte-identical on PR 508 and PR 556; config.py differs only in two Gas comments and one Gas field.
- As a cross-check, every PR 508 and PR 510 list is also generated in a separate process that imports that branch's
  whole `ftctl`, and the two sets of vectors, powers and speeds must be equal (native_equal in the results).
"""
import csv
import ctypes
import importlib.util
import inspect
import json
import math
import pathlib
import pickle
import subprocess
import sys
import tempfile

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import rig  # noqa: E402

CONTROL = {"pr556": "/tmp/wt/pr556/desktop-lpbf/fast-track/control",
           "pr508": "/tmp/wt/pr508/desktop-lpbf/fast-track/control",
           "pr510": "/tmp/wt/pr510/desktop-lpbf/fast-track/control"}
PROCESS = "/tmp/wt/pr556/desktop-lpbf/fast-track/process/out"

rig.use_control(CONTROL["pr556"])
from ftctl import backref, fieldcal, scanprog  # noqa: E402,F401
from ftctl import commission as c556  # noqa: E402,F401
from ftctl import field as fieldcheck  # noqa: E402
from ftctl.config import Config, scan_field  # noqa: E402
from ftctl.hw import xy2  # noqa: E402


def load_as(name, path):
    spec = importlib.util.spec_from_file_location(f"ftctl.{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


c508 = load_as("commission_pr508", CONTROL["pr508"] + "/ftctl/commission.py")
c510 = load_as("commission_pr510", CONTROL["pr510"] + "/ftctl/commission.py")

# ----------------------------------------------------------------------------------------------------- the lists
# id: (branch, module variable `c`, expression giving a list of Layers, state, natural bed, the step, the place)
GEN = {
    "508 focus ladder (5 lines)": (
        "pr508", "c508", "[c.ladder_layer(50.0, 500.0, 8.0, (i - 2) * 1.5, index=i) for i in range(5)]", "S2", "s2cal",
        "first light, A9 / README 8", "control/ftctl/commission.py:31-59 (ladder_layer, focus_ladder defaults)"),
    "508 burned grid 9x9": (
        "pr508", "c508", "[c.burned_grid_layer(Config().for_state('S2'))]", "S2", "s2cal",
        "check 7, A11", "control/ftctl/commission.py:343-367 (burned_grid_layer)"),
    "508 burned grid 8x8 (check grid)": (
        "pr508", "c508", "[c.burned_grid_layer(Config().for_state('S2'), n=8)]", "S2", "s2cal",
        "check 7, A11", "control/ftctl/commission.py:343-367 (burned_grid_layer, n=8)"),
    "508 dump circle, generator default (1 s), 40 W": (
        "pr508", "c508", "[c.dump_circle_layer(40.0)]", "S2", "s2cal",
        "A7 first emission into the dump", "control/ftctl/commission.py:540-549 (dump_circle_layer)"),
    "508 power ladder (13 steps, 5 s lists)": (
        "pr508", "c508",
        "[c.dump_circle_layer(c._table_W(Config().laser, s), seconds=5.0, index=i) "
        "for i, s in enumerate(c.MARKS.ladder_up_pct + c.MARKS.ladder_down_pct)]", "S2", "s2cal",
        "checks 4 and 5, A8", "control/ftctl/commission.py:614-699 (power_ladder: line 679 makes the list)"),
    "508 single-layer pads": (
        "pr508", "c508", "[c.pad_layer(Config())]", "FT-1", "d40",
        "check 15", "control/ftctl/commission.py:1029-1058 (pad_layer)"),
    "510 monthly power check raster (100, 200, 350 W)": (
        "pr510", "c510", "[c.dump_layer(P, index=i) for i, P in enumerate((100.0, 200.0, 350.0))]", "S2", "s2cal",
        "monthly laser power check", "control/ftctl/commission.py:210-254 (dump_layer, laser_power_check)"),
    "556 focus ladder (5 lines)": (
        "pr556", "c556", "[c.ladder_layer(50.0, 500.0, 8.0, (i - 2) * 1.5, index=i) for i in range(5)]", "S2", "s2cal",
        "first light, control README 5 step 6", "control/ftctl/commission.py:28-56"),
    "556 field calibration grid, 5 mm, 113 crosses": (
        "pr556", "c556", "[fieldcal.grid_layer(fieldcal.grid_points(5.0, 60.0))]", "S2", "s2cal",
        "calibration.md 2 step 2", "control/ftctl/fieldcal.py:28-55 (grid_points, grid_layer)"),
    "556 field calibration grid, 10 mm, 29 crosses": (
        "pr556", "c556", "[fieldcal.grid_layer(fieldcal.grid_points(10.0, 60.0))]", "S2", "s2cal",
        "calibration.md (the minimum grid)", "control/ftctl/fieldcal.py:28-55"),
    "556 field calibration check grid (half a pitch off)": (
        "pr556", "c556", "[fieldcal.grid_layer(fieldcal.grid_points(5.0, 55.0) + 2.5)]", "S2", "s2cal",
        "calibration.md 2 step 5 (as fieldcal.simulate makes it, line 221)", "control/ftctl/fieldcal.py:221"),
    "556 synthetic square (20 layers; the 'guide-beam squares')": (
        "pr556", "c556", "[scanprog.synthetic().layer(k) for k in range(20)]", "FT-1", "d40",
        "xy2-100/README 7, A4 (guide beam)", "control/ftctl/scanprog.py:83-123 (synthetic)"),
}


def layers_joined(key):
    _, modname, expr, *_ = GEN[key]
    return eval(expr, dict(c=globals()[modname], Config=Config, fieldcal=fieldcal, scanprog=scanprog, np=np))


def layers_native(branch, exprs):
    """The same expressions in a process that imports that branch's own ftctl only."""
    code = ("import sys, pickle\nsys.path.insert(0, %r)\nimport numpy as np\nimport ftctl.commission as c\n"
            "from ftctl.config import Config\nfrom ftctl import scanprog\n"
            "try:\n    from ftctl import fieldcal\nexcept ImportError:\n    fieldcal = None\n"
            "out = {}\nfor k, e in %r.items():\n"
            "    out[k] = [(np.asarray(l.segs, float), np.asarray(l.power_W, float), np.asarray(l.speed_mm_s, float),"
            " np.asarray(l.kind)) for l in eval(e)]\n"
            "pickle.dump(out, open(sys.argv[1], 'wb'))\n") % (CONTROL[branch], exprs)
    with tempfile.NamedTemporaryFile(suffix=".pkl") as f:
        subprocess.run([sys.executable, "-c", code, f.name], check=True)
        return pickle.load(open(f.name, "rb"))


# ----------------------------------------------------------------------------- the audit's own what-if lists (B)
def chopped_circle_layer(P_W, d_mm=10.0, v_mm_s=1000.0, seconds=5.0, center=(0.0, 0.0), n_seg=36, index=0):
    """PR 508's dump circle with the smallest change that makes each loop its own gate: every loop starts one
    segment (10 degrees) further round than the last ended, so polylines() splits the loops into separate runs."""
    loops = max(1, int(round(seconds * v_mm_s / (math.pi * d_mm))))
    rows = []
    for j in range(loops):
        a = np.linspace(0.0, 2 * math.pi, n_seg + 1) + 2 * math.pi * j / n_seg
        x, y = center[0] + d_mm / 2 * np.cos(a), center[1] + d_mm / 2 * np.sin(a)
        rows.append(np.c_[x[:-1], y[:-1], x[1:], y[1:]])
    segs = np.vstack(rows)
    k = len(segs)
    return scanprog.Layer(index, 0.0, segs, np.full(k, float(P_W)), np.full(k, float(v_mm_s)), np.ones(k, np.uint8),
                          np.zeros(k, np.uint8))


def grid_outside_keepout(pitch=5.0, field_d=60.0, arm=0.6, cfg=None):
    """PR 556's calibration grid less the crosses whose arms reach into the back-reflection keep-out, the L moved to
    the corner cross farthest from the lens axis."""
    cfg = cfg or Config().for_state("S2")
    axis = backref.axis_xy(cfg.scan)
    pts = fieldcal.grid_points(pitch, field_d)
    keep = np.hypot(pts[:, 0] - axis[0], pts[:, 1] - axis[1]) >= cfg.backref.r_min_mm + arm
    return fieldcal.grid_layer(pts[keep], mark_origin=False), int(keep.sum()), int((~keep).sum())


WHATIF = {
    "what-if: dump circle, one loop a gate, 5 s, 40 W": (lambda: [chopped_circle_layer(40.0)], "S2", "s2cal"),
    "what-if: dump circle, one loop a gate, 5 s, 300 W": (lambda: [chopped_circle_layer(300.0)], "S2", "s2cal"),
    "what-if: dump circle, one loop a gate, 5 s, 400 W": (lambda: [chopped_circle_layer(400.0)], "S2", "s2cal"),
    "what-if: 556 grid less the keep-out crosses, no L": (lambda: [grid_outside_keepout()[0]], "S2", "s2cal"),
}

# ------------------------------------------------------------------------------------------------------ the checks
TIMINGS = {"scanprog default": dict(scanprog.DEFAULT_TIMING),
           "committed programs": scanprog.load_npz(PROCESS + "/build_first_coupons_15mm.npz").timing()}
SKY = {"off": None, "on": dict(run_in_s=200e-6, run_out_s=200e-6)}
LIMITS = {"default block (JP2 open, 75.3 ms board)": None, "JP2 fitted, short corner (323.6 ms board)": 0.3236}

_src = inspect.getsource(xy2._walk).replace("def _walk(", "def _walk_census(").replace(
    "raise _Fail(rule, k)", "FAILS.append((rule, k))")
assert "FAILS.append" in _src
_ns = dict(vars(xy2))
_ns["FAILS"] = []
exec(_src, _ns)


def census(blob, lim, bed):
    """Every check the driver's own walk fails on this list, not only the first: the walk's source with its raise
    turned into a note (nothing in the driver is changed). Returns [(rule, record index), ...] in walk order."""
    if lim.beds[bed]["gate_on_max"] >= lim.board_gate_max:
        return [(xy2.R_GATE_BOARD, bed)]
    _ns["FAILS"].clear()
    try:
        _ns["_walk_census"](list(xy2.iter_records(blob)), (0, 0), lim, bed)
    except xy2.Xy2Error:
        pass
    seen, out = set(), []
    for f in _ns["FAILS"]:
        if f not in seen:
            seen.add(f)
            out.append(f)
    return out


def stretches_us(gates_us):
    """Gate windows (us) merged where they touch or overlap: the single gate-on times the board's timer sees."""
    out = []
    for a, b in sorted(gates_us):
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def run_case(lib, name, layers, state, natural_bed, extra=None):
    rows = []
    cfg = Config().for_state(state) if state == "S2" else Config().for_state(state, natural_bed)
    axis = backref.axis_xy(cfg.scan)
    fld = scan_field(state) if state == "S2" else scan_field(state, natural_bed)
    # what the supervisor's recipe checks would say (commissioning routines call scan.load_layer directly)
    field_err = sum(len(fieldcheck.check_layer(fld, l)) for l in layers)
    br = [backref.check_layer(cfg.backref, axis, l)[0] for l in layers]
    segs = np.vstack([np.asarray(l.segs, float).reshape(-1, 4) for l in layers])
    d_axis = backref.axis_distance(segs, axis)
    L = np.hypot(segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1])
    geo = dict(vectors=int(len(segs)), layers=len(layers), min_axis_distance_mm=round(float(d_axis.min()), 3),
               vectors_inside_keepout=int((d_axis < cfg.backref.r_min_mm - 1e-6).sum()),
               field_check_errors=field_err, backref_errors=[e for es in br for e in es][:4],
               shortest_vector_mm=round(float(L.min()), 4), longest_vector_mm=round(float(L.max()), 3),
               peak_power_W=float(max(np.max(l.power_W) for l in layers)),
               slowest_mm_s=float(min(np.min(l.speed_mm_s) for l in layers)),
               r_max_from_bed_center_mm=round(float(np.hypot(segs[:, [0, 2]], segs[:, [1, 3]]).max()), 3))
    for tname, timing in TIMINGS.items():
        for sname, sky in SKY.items():
            for lname, dwell in LIMITS.items():
                lim = xy2.default_limits(cfg) if dwell is None else xy2.default_limits(cfg, board_dwell_s=dwell)
                raw = lim.pack()
                for bi, B in enumerate(lim.beds):
                    scan = xy2.Xy2Scan(cfg, timing, link=None, heartbeat_hz=0, bed=bi, skywriting=sky)
                    scan.limits = lim
                    py_first, c_first, rules, disagree, n_ref = {}, {}, {}, 0, 0
                    max_rec = 0
                    longest = 0.0
                    t_on = t_list = t_on_planned = t_list_planned = 0.0
                    n_gates, min_gap = 0, None
                    peak_code = 0
                    first_text = None
                    build_error = None
                    for lay in layers:
                        try:
                            blob, info = scan.build_records(lay)
                        except xy2.Xy2Error as e:
                            build_error = str(e)
                            n_ref += 1
                            continue
                        n = len(blob) // xy2.REC.size
                        max_rec = max(max_rec, n)
                        py = xy2.check_list(blob, lim, bi)
                        idx = ctypes.c_uint32(0)
                        c = lib.rig_check_list(blob, n, raw, bi, ctypes.byref(idx))
                        py_rule = py[0] if py else 0
                        if py_rule != c or (py and py[1] != idx.value):
                            disagree += 1
                        cs = census(blob, lim, bi)
                        assert (cs[0] if cs else None) == py, (name, cs[:1], py)
                        if py:
                            n_ref += 1
                            nm = xy2.RULE_NAMES.get(py_rule, str(py_rule))
                            py_first[nm] = py_first.get(nm, 0) + 1
                            if first_text is None:
                                first_text = f"{nm} at record {py[1]} of {n}"
                        if c:
                            nm = xy2.RULE_NAMES.get(c, str(c))
                            c_first[nm] = c_first.get(nm, 0) + 1
                        for r, _k in cs:
                            nm = xy2.RULE_NAMES.get(r, str(r))
                            rules[nm] = rules.get(nm, 0) + 1
                        run = xy2.run_records(blob)
                        st = stretches_us(run["gates_us"])
                        if st:
                            longest = max(longest, max(b - a for a, b in st))
                            n_gates += len(st)
                            gaps = [b[0] - a[1] for a, b in zip(st, st[1:])]
                            if gaps:
                                min_gap = min(gaps) if min_gap is None else min(min_gap, min(gaps))
                        t_on += run["t_laser_on"]
                        t_list += run["t_list"]
                        lt = scanprog.layer_time(lay, timing)
                        t_on_planned += lt["t_laser_on"]
                        t_list_planned += max(lt["t_list"], run["t_list"])
                        peak_code = max(peak_code, max(p for _t, p in run["power"]))
                    row = dict(list=name, state=state, natural_bed=natural_bed, bed=B["name"], limits=lname,
                               timing=tname, skywriting=sname, lists=len(layers), refused=n_ref,
                               accepted=len(layers) - n_ref, first_refusal=first_text, first_rule_python=py_first,
                               first_rule_c=c_first, python_and_c_disagree=disagree, checks_failed_by_rule=rules,
                               max_records=max_rec, firmware_max_records=xy2.MAX_RECORDS,
                               over_max_records=max_rec > xy2.MAX_RECORDS,
                               longest_gate_on_ms=round(longest / 1000.0, 3),
                               bed_gate_on_max_ms=B["gate_on_max"] / 100.0, board_gate_max_ms=lim.board_gate_max / 100.0,
                               peak_power_code=int(peak_code), power_max_code=lim.power_max,
                               gate_on_s=round(t_on, 4), list_s=round(t_list, 4),
                               duty_gate=round(t_on / t_list, 4) if t_list else None,
                               duty_as_layer_time_plans=round(t_on_planned / t_list_planned, 4) if t_list_planned
                               else None, gate_on_planned_s=round(t_on_planned, 4),
                               gate_on_over_planned=round(t_on / t_on_planned, 4) if t_on_planned else None,
                               gates=n_gates, shortest_gate_off_us=None if min_gap is None else round(min_gap, 1),
                               build_error=build_error)
                    row.update(geo)
                    if extra:
                        row.update(extra)
                    rows.append(row)
    return rows


def main():
    lib = rig.load_lib()
    native = {}
    for br in ("pr508", "pr510"):
        native.update(layers_native(br, {k: v[2] for k, v in GEN.items() if v[0] == br}))
    rows = []
    for key, (branch, _m, _e, state, bed, step, place) in GEN.items():
        layers = layers_joined(key)
        same = None
        if key in native:
            same = len(native[key]) == len(layers) and all(
                np.array_equal(a[0], np.asarray(l.segs, float)) and np.array_equal(a[1], np.asarray(l.power_W, float))
                and np.array_equal(a[2], np.asarray(l.speed_mm_s, float)) and np.array_equal(a[3], np.asarray(l.kind))
                for a, l in zip(native[key], layers))
        rows += run_case(lib, key, layers, state, bed, dict(branch=branch, step=step, place=place, native_equal=same))
        print(f"{key}: {len(layers)} list(s), native_equal={same}", flush=True)
    for key, (fn, state, bed) in WHATIF.items():
        rows += run_case(lib, key, fn(), state, bed, dict(branch="audit", step="what-if", place="lists.py",
                                                          native_equal=None))
        print(key, flush=True)
    (HERE / "lists-results.json").write_text(json.dumps(rows, indent=1, default=str) + "\n")
    keys = [k for k in rows[0] if k not in ("backref_errors",)]
    with open(HERE / "lists-results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()})
    # the headline table: each list on its natural bed, sky-writing off (the driver's default), both timings and blocks
    md = ["| List | Bed | Timing | Limits block | Accepted | First rule broken (Python = C) | Checks failed, by rule | "
          "Longest gate on | Bed limit | Peak power | Records (max 16,384) | Gate duty | Duty as planned |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["bed"] != r["natural_bed"] or r["skywriting"] != "off":
            continue
        agree = "yes" if not r["python_and_c_disagree"] else f"NO ({r['python_and_c_disagree']})"
        md.append(f"| {r['list']} | {r['bed']} | {r['timing']} | {r['limits'].split(' (')[0]} | "
                  f"{r['accepted']} of {r['lists']} | {r['first_refusal'] or 'none'} ({agree}) | "
                  f"{', '.join(f'{k} {v}' for k, v in sorted(r['checks_failed_by_rule'].items())) or 'none'} | "
                  f"{r['longest_gate_on_ms']} ms | {r['bed_gate_on_max_ms']} ms | {r['peak_power_W']:.0f} W "
                  f"(code {r['peak_power_code']} of {r['power_max_code']}) | {r['max_records']} | {r['duty_gate']} | "
                  f"{r['duty_as_layer_time_plans']} |")
    (HERE / "lists-results.md").write_text("\n".join(md) + "\n")
    print(f"{len(rows)} rows")


if __name__ == "__main__":
    main()
