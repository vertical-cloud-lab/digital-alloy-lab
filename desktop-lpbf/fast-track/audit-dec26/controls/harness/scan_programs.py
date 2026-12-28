"""Do the committed scan programs run on the scan controller? Every layer of every committed program, built into
records by the host driver the way the supervisor hands it over, then checked twice: by the driver's Python rules
(ftctl/hw/xy2.py check_list) and by the firmware's own C walk (xy2_core.c xy2_check_list, through rig.c).

    python scan_programs.py [--control <control folder>] [--process <process/out folder>]

Writes out/scan-programs.json and out/scan-programs.md.
"""
import argparse
import ctypes
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rig  # noqa: E402

CASES = [
    # program, state, bed, limits case, sky-writing
    ("build_first_coupons_15mm.npz", "FT-1", "d40"),
    ("build_t3_three_bars_11mm.npz", "FT-1", "t3"),
    ("rung1_bare_plate.npz", "FT-1", "d40"),
    ("rung2_single_tracks.npz", "FT-1", "d40"),
]
LIMITS = [("JP2 open, board at its shortest (75.3 ms): the default block", None),
          ("JP2 fitted, board at its shortest (323.6 ms)", 0.3236)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", default=None)
    ap.add_argument("--process", default="/tmp/wt/pr556/desktop-lpbf/fast-track/process/out")
    ap.add_argument("--out", default=str(HERE / "out"))
    a = ap.parse_args()
    rig.use_control(a.control)
    from ftctl import backref
    from ftctl.config import Config
    from ftctl.hw import xy2
    lib = rig.load_lib()
    rule_names = {v: k for k, v in vars(xy2).items() if k.startswith("R_") and isinstance(v, int) and k != "R_NAK"}
    rows = []
    for name, state, bed in CASES:
        prog0 = rig.load_program(str(pathlib.Path(a.process) / name))
        cfg = Config().for_state(state, bed)
        for turned in (True, False):
            prog = prog0
            if turned and cfg.backref.direction == "inward":
                prog, _ = backref.inward_program(prog0, backref.axis_xy(cfg.scan), cfg.backref.min_angle_deg)
            for lim_name, dwell in LIMITS:
                lim = xy2.default_limits(cfg) if dwell is None else xy2.default_limits(cfg, board_dwell_s=dwell)
                raw = lim.pack()
                names = [b["name"] for b in lim.beds]
                bi = names.index(bed)
                for sky in (None, dict(run_in_s=200e-6, run_out_s=200e-6)):   # the driver's own defaults
                    scan = xy2.Xy2Scan(cfg, prog.timing(), link=None, heartbeat_hz=0, bed=bi, skywriting=sky)
                    scan.limits = lim
                    py_rules, c_rules, disagree = {}, {}, 0
                    bad_layers = []
                    max_rec = max_gate_us = 0
                    max_list_s = 0.0
                    too_long = 0
                    for k in range(prog.n_layers):
                        blob, info = scan.build_records(prog.layer(k))
                        n = len(blob) // xy2.REC.size
                        max_rec = max(max_rec, n)
                        if n > xy2.MAX_RECORDS:
                            too_long += 1
                        py = xy2.check_list(blob, lim, bi)
                        idx = ctypes.c_uint32(0)
                        c = lib.rig_check_list(blob, n, raw, bi, ctypes.byref(idx))
                        py_rule = py[0] if py else 0
                        if py_rule != c or (py and py[1] != idx.value):
                            disagree += 1
                        if py_rule:
                            nm = rule_names.get(py_rule, str(py_rule))
                            py_rules[nm] = py_rules.get(nm, 0) + 1
                            bad_layers.append(k)
                        if c:
                            nm = rule_names.get(c, str(c))
                            c_rules[nm] = c_rules.get(nm, 0) + 1
                        if k % 25 == 0 or prog.n_layers < 5:      # the gate statistics cost a render: a sample
                            run = xy2.run_records(blob)
                            g = run.get("gates_us") or []
                            if g:
                                max_gate_us = max(max_gate_us, max((b - a_) for a_, b in g))
                            max_list_s = max(max_list_s, run["t_list"])
                    rows.append(dict(program=name, bed=bed, hatch_turned_inward=turned, limits=lim_name,
                                     skywriting=sky is not None, layers=prog.n_layers, refused_python=len(bad_layers),
                                     refused_c=sum(c_rules.values()), rules_python=py_rules, rules_c=c_rules,
                                     python_and_c_disagree=disagree, first_refused=bad_layers[0] if bad_layers else None,
                                     first_passing=[k for k in range(prog.n_layers) if k not in set(bad_layers)][:12],
                                     max_records=max_rec, over_max_records=too_long,
                                     longest_gate_ms_sampled=round(max_gate_us / 1000.0, 2),
                                     longest_list_s_sampled=round(max_list_s, 2),
                                     gate_on_max_ms=lim.beds[bi]["gate_on_max"] / 100.0,
                                     board_gate_max_ms=lim.board_gate_max / 100.0))
                    r = rows[-1]
                    print(f"{name:32s} {bed:4s} turned={turned!s:5s} sky={r['skywriting']!s:5s} {lim_name[:22]:22s} "
                          f"refused {r['refused_c']:3d}/{r['layers']:3d} {r['rules_c']} disagree={disagree} "
                          f"gate {r['longest_gate_ms_sampled']} ms", flush=True)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "scan-programs.json").write_text(json.dumps(rows, indent=1) + "\n")
    md = ["| Program | Bed | Hatch turned | Sky-writing | Limits block | Layers refused (C core) | Rules | Python = C | "
          "Longest gate on (sampled) | Limit in block |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| `{r['program']}` | {r['bed']} | {'yes' if r['hatch_turned_inward'] else 'no'} | "
                  f"{'on' if r['skywriting'] else 'off'} | {r['limits']} | {r['refused_c']} of {r['layers']} | "
                  f"{', '.join(f'{k} {v}' for k, v in sorted(r['rules_c'].items())) or 'none'} | "
                  f"{'yes' if not r['python_and_c_disagree'] else 'NO: ' + str(r['python_and_c_disagree'])} | "
                  f"{r['longest_gate_ms_sampled']} ms | {r['gate_on_max_ms']} ms |")
    (out / "scan-programs.md").write_text("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
