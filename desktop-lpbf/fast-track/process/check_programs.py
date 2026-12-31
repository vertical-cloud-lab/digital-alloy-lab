"""Do FT-1's scan programs pass the scan controller's rules? (audit 7 C-03; audit 1 C-21 and C-22)

    python desktop-lpbf/fast-track/process/check_programs.py                 # the programs a build runs, exit 0 or 1
    python desktop-lpbf/fast-track/process/check_programs.py --keepout 15    # the same at a 15 mm keep-out
    python desktop-lpbf/fast-track/process/check_programs.py out/x.npz ...   # these files only (bed from the name)
    python desktop-lpbf/fast-track/process/check_programs.py --json out/check_programs.json

Every layer of every program goes through:

1. The scan controller's list checks, under the built-in limits block (`control/ftctl/hw/xy2.py` default_limits for
   the program's bed: 300 W, 100 mm/s, and a 67.77 ms gate-on limit with the board taken as JP2 open), on the records
   the driver sends (`Xy2Scan.build_records`):
   - `check_list`, the Python reference of the firmware's rules, and
   - `xy2_check_list`, the firmware's own C (`control/xy2-100/firmware/core/xy2_core.c`, built for this host through
     `firmware/test/xy2core.py`; skipped with a note if there is no C compiler). The two must agree.
   Each layer is checked as stored, and as the supervisor hands it over (hatch turned toward the lens axis,
   `backref.inward_program`), each with the RTC-style laser delays and with sky-writing (the program's own setting,
   `meta["skywriting"]`, else scan_rules.SKYWRITING, the setting the programs now carry).
2. The controller's own back-reflection rules (`backref.check_layer` under `config.BackReflection`: no vector within
   r_min_mm = 15 mm of the lens axis, none slower than 100 mm/s, hatch scanned toward the axis), on the layers as
   handed over.
3. The process plan's keep-out (KEEPOUT_MM, 30 mm until IPG answers; process/README.md §2.2, "Until the head is
   tilted"): no vector above KEEPOUT_ABOVE_W within KEEPOUT_MM of the lens axis anywhere along its length
   (`backref.check_layer` with only that rule on). It is one setting, separate from the controller's r_min_mm, and
   the generators (scan_program.py, optics_t3.py) read the same one.

The programs a build runs must pass all of it: the coupons, rungs 1 and 2, and T3 (under the built-in block, and
under the block the bench writes for a board measured with JP2 fitted). The files of lines above 300 W
(`*_over300W.npz`) are run by nothing by default (who approves them is decision 16): each must be refused for POWER
alone, so here it is checked again with the power ceiling at the laser's 400 W, as a diagnosis only, and must then
pass. No limit is changed for any program a build runs.

Exit status: 0 if every program a build runs passes and every over-300 W file is refused for POWER alone; 1
otherwise. scan_program.py and optics_t3.py call check() on a program before they write it, and write nothing if it
fails.
"""
from __future__ import annotations

import argparse
import collections
import dataclasses
import json
import pathlib
import sys
import time
from typing import Dict, Iterable, List, Optional

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
CONTROL = HERE.parent / "control"
FW_TEST = CONTROL / "xy2-100" / "firmware" / "test"
for p in (str(CONTROL), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from ftctl import backref  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import Layer, ScanProgram, load_npz  # noqa: E402

from keepout import KEEPOUT_ABOVE_W, KEEPOUT_MM  # noqa: E402
from scan_rules import SKYWRITING  # noqa: E402

# For a program that doesn't carry its own sky-writing (the files before Dec 31): the one the programs now carry, so
# that before and after are timed alike. (The driver tests use 200 / 200 / 250 us, which sky_ends.py shows leave
# 0.25-0.31 mm short ends on these lines.)
SKY_DEFAULT = dict(SKYWRITING)
JP2_FITTED_S = 0.430          # a board measured at the nominal time with JP2 fitted (xy2.BOARD_DWELL_S)
P_LASER_MAX_W = 400.0         # the YLR-400's rated power: the ceiling the over-300 W files are diagnosed under

T3_GLOB = "build_t3_*_bars_11mm.npz"   # optics_t3.t3_npz names the T3 program for its number of bars


def programs_dir(keepout_mm: float) -> pathlib.Path:
    """Where the generators write the programs for a keep-out: out/ at KEEPOUT_MM, else out/at-keepout-<mm>/."""
    return OUT if abs(keepout_mm - KEEPOUT_MM) < 1e-9 else OUT / f"at-keepout-{keepout_mm:g}"


def t3_name(d: pathlib.Path, keepout_mm: float) -> str:
    """The T3 program written for this keep-out (meta["keepout_mm"]): two bars at 30 mm, three at 15. The file of
    Dec 11 (out/build_t3_three_bars_11mm.npz, no keep-out in its meta) is not it."""
    for f in sorted(d.glob(T3_GLOB)):
        k = load_npz(f).meta.get("keepout_mm")
        if k is not None and abs(float(k) - keepout_mm) < 1e-9:
            return f.name
    return T3_GLOB


def default_programs(d: pathlib.Path, keepout_mm: float):
    """(file, bed, board time in s or None for the built-in block, role): "run" files must pass; "over300" files must
    be refused for POWER alone."""
    t3 = t3_name(d, keepout_mm)
    return [
        ("build_first_coupons_15mm.npz", "d40", None, "run"),
        ("rung1_bare_plate.npz", "d40", None, "run"),
        ("rung2_single_tracks.npz", "d40", None, "run"),
        (t3, "t3", None, "run"),
        (t3, "t3", JP2_FITTED_S, "run"),
        ("rung1_bare_plate_over300W.npz", "d40", None, "over300"),
        ("rung2_single_tracks_over300W.npz", "d40", None, "over300"),
    ]


def bed_of(path: pathlib.Path) -> str:
    return "t3" if "t3" in path.name else "d40"


# ---------------------------------------------------------------------------------------------------- the C core
_C = None


def c_core():
    """The firmware's xy2_check_list through firmware/test/xy2core.py, or None (no C compiler, or no build)."""
    global _C
    if _C is None:
        try:
            if str(FW_TEST) not in sys.path:
                sys.path.insert(0, str(FW_TEST))
            import xy2core                                     # noqa: E402
            if not xy2core.available():
                raise RuntimeError("no C compiler")
            xy2core.lib()
            _C = xy2core
        except Exception as e:                                 # noqa: BLE001
            _C = False
            print(f"note: the firmware's C check is skipped ({type(e).__name__}: {e})", file=sys.stderr)
    return _C or None


# ---------------------------------------------------------------------------------------------------- one layer
def rules_keepout(cfg: Config, keepout_mm: float):
    """config.BackReflection with only the keep-out on, at keepout_mm."""
    return dataclasses.replace(cfg.backref, r_min_mm=float(keepout_mm), min_speed_mm_s=0.0, direction="off",
                               bare_max_W=None)


def keepout_layer(layer: Layer, above_W: float) -> Layer:
    """The layer's vectors above above_W: the keep-out holds for them."""
    m = np.asarray(layer.power_W, float) > above_W + 1e-9
    return Layer(layer.index, layer.z_mm, layer.segs[m], layer.power_W[m], layer.speed_mm_s[m], layer.kind[m],
                 layer.part[m])


def controller_check(card: xy2.Xy2Scan, layer: Layer, lim: xy2.Limits, bed: int, c=None) -> dict:
    """The list as the driver builds it: (refusal name or None, record, ticks, records, C answer agrees)."""
    if len(layer) == 0:
        return dict(rule=None, ticks=0, records=0, agree=True)
    try:
        blob, _ = card.build_records(layer)
    except Exception as e:                                     # noqa: BLE001  (a run-in leaving the field, ...)
        return dict(rule="driver: " + type(e).__name__, detail=str(e), ticks=0, records=0, agree=True)
    n = len(blob) // xy2.REC.size
    if n > xy2.MAX_RECORDS:
        return dict(rule="TOO_LONG", ticks=0, records=n, agree=True)
    bad = xy2.check_list(blob, lim, bed)
    agree = True
    if c is not None:
        agree = tuple(c.check_list(blob, lim, bed) or ()) == tuple(bad or ())
    if bad is not None:
        return dict(rule=xy2.RULE_NAMES.get(bad[0], str(bad[0])), record=int(bad[1]), ticks=0, records=n, agree=agree)
    ticks = xy2._walk(list(xy2.iter_records(blob)), (0, 0))["ticks"]
    return dict(rule=None, ticks=int(ticks), records=n, agree=agree)


# ---------------------------------------------------------------------------------------------------- one program
def check(prog: ScanProgram, bed: str, board_dwell_s: Optional[float] = None, keepout_mm: float = KEEPOUT_MM,
          keepout_above_W: float = KEEPOUT_ABOVE_W, sky: Optional[dict] = None, power_max_W: Optional[float] = None,
          layers: Optional[Iterable[int]] = None, use_c: bool = True) -> dict:
    """Every layer of one program through the controller's list checks (as stored and as handed over, RTC-style
    delays and sky-writing), the controller's back-reflection rules and the keep-out. power_max_W: a diagnosis of
    an over-300 W file only (the ceiling as a DAC code for that power); None keeps the built-in 300 W."""
    cfg = Config().for_bed(bed)
    lim = xy2.default_limits(cfg) if board_dwell_s is None else xy2.default_limits(cfg, board_dwell_s=board_dwell_s)
    if power_max_W is not None:
        lim.power_max = min(xy2.DAC_MAX, int(np.floor(cfg.laser.analog_V(power_max_W) / 10.0 * xy2.DAC_MAX)))
    b = [x["name"] for x in lim.beds].index(bed)
    axis = backref.axis_xy(cfg.scan)
    sky = dict(prog.meta.get("skywriting") or SKY_DEFAULT) if sky is None else sky
    c = c_core() if use_c else None
    cards = {mode: xy2.Xy2Scan(cfg, prog.timing(), link=None, bed=b, heartbeat_hz=0,
                               skywriting=(sky if mode == "sky" else None)) for mode in ("rtc", "sky")}
    for card in cards.values():
        card.limits = lim
    turned, n_turned = backref.inward_program(prog, axis, cfg.backref.min_angle_deg)
    ko_rules = rules_keepout(cfg, keepout_mm)
    ks = range(prog.n_layers) if layers is None else layers
    by = {f"{form}/{mode}": collections.Counter() for form in ("stored", "handed_over") for mode in ("rtc", "sky")}
    first = {k: {} for k in by}
    ticks = {k: 0 for k in by}
    disagree = []
    br, ko = collections.Counter(), collections.Counter()
    br_first, ko_first = {}, {}
    n_vec = n_vec_turned = 0
    for k in ks:
        lay, lay_t = prog.layer(k), turned.layer(k)
        n_vec += len(lay)
        n_vec_turned += len(lay_t)
        for form, L in (("stored", lay), ("handed_over", lay_t)):
            for mode, card in cards.items():
                key = f"{form}/{mode}"
                r = controller_check(card, L, lim, b, c)
                if not r["agree"]:
                    disagree.append((key, k))
                if r["rule"] is not None:
                    by[key][r["rule"]] += 1
                    first[key].setdefault(r["rule"], k)
                else:
                    ticks[key] += r["ticks"]
        e, _w = backref.check_layer(cfg.backref, axis, lay_t)
        for line in e:
            what = ("keep-out (r_min_mm)" if "keep-out" in line else "speed floor" if "slower" in line else
                    "direction" if "away from the lens axis" in line else "other")
            br[what] += 1
            br_first.setdefault(what, line)
        e, _w = backref.check_layer(ko_rules, axis, keepout_layer(lay, keepout_above_W))
        if e:
            ko["layers"] += 1
            ko_first.setdefault("first", e[0])
    n = len(list(range(prog.n_layers) if layers is None else layers))
    out = dict(bed=bed, board=("built-in block (JP2 open, 75.3 ms)" if board_dwell_s is None else
                               f"JP2 fitted, measured {board_dwell_s:g} s"),
               gate_on_max_ms=round(lim.beds[b]["gate_on_max"] * xy2.TICK * 1e3, 2),
               power_max_W=(300.0 if power_max_W is None else power_max_W), layers=n, vectors=n_vec,
               vectors_handed_over=n_vec_turned, hatch_vectors_turned=int(n_turned), skywriting=sky,
               keepout_mm=keepout_mm, keepout_above_W=keepout_above_W, c_core=bool(c))
    for key in by:
        out[key] = dict(refused=int(sum(by[key].values())), by_rule=dict(by[key]), first_layer=first[key],
                        list_s=round(ticks[key] * xy2.TICK, 2) if not by[key] else None)
    out["backref_rules"] = dict(layers_refused=int(sum(br.values())), by_rule=dict(br), first=br_first)
    out["keepout"] = dict(layers_inside=int(ko["layers"]), first=ko_first.get("first"))
    out["c_and_python_disagree"] = disagree[:20]
    out["passes"] = (all(out[k]["refused"] == 0 for k in by) and not br and not ko and not disagree)
    return out


FORMS = ("stored/rtc", "stored/sky", "handed_over/rtc", "handed_over/sky")


def power_alone(prog: ScanProgram, bed: str, r: dict, **kw) -> dict:
    """For an over-300 W file: is POWER the only reason it is refused? Every form must be refused, for POWER and
    nothing else, with the keep-out and the back-reflection rules clear; and with the ceiling at the laser's 400 W (a
    diagnosis only: no program a build runs is checked under it) every form must pass."""
    kw = {k: v for k, v in kw.items() if k != "power_max_W"}
    d = check(prog, bed, power_max_W=P_LASER_MAX_W, **kw)
    only = (all(r[k]["by_rule"] and set(r[k]["by_rule"]) <= {"POWER"} for k in FORMS)
            and not r["keepout"]["layers_inside"] and not r["backref_rules"]["by_rule"] and not r["c_and_python_disagree"])
    return dict(power_alone=bool(only and d["passes"]),
                at_400W_ceiling_diagnosis_only=dict(passes=d["passes"], **{k: d[k]["by_rule"] for k in FORMS}))


def check_or_raise(prog: ScanProgram, bed: str, name: str, expect_power_only: bool = False, **kw) -> dict:
    """check() for a generator: raise SystemExit with the refusals if the program fails, so nothing is written. With
    expect_power_only (an over-300 W file), it must instead be refused for POWER alone (power_alone)."""
    r = check(prog, bed, **kw)
    if expect_power_only:
        r.update(power_alone(prog, bed, r, **kw))
        if not r["power_alone"]:
            raise SystemExit(f"{name}: an over-300 W file must be refused for POWER alone, and this one is not, so it "
                             "is not written:\n" + json.dumps(dict(summary_row(name, r), **{
                                 "at_400W": r["at_400W_ceiling_diagnosis_only"]}), indent=1))
        return r
    if not r["passes"]:
        raise SystemExit(f"{name}: the scan controller or the keep-out refuses this program, so it is not written:\n"
                         + json.dumps(summary_row(name, r), indent=1))
    return r


def summary_row(name: str, r: dict) -> dict:
    keys = FORMS
    return dict(program=name, board=r["board"], layers=r["layers"],
                **{k: (r[k]["by_rule"] or "pass") for k in keys},
                backref=(r["backref_rules"]["by_rule"] or "pass"),
                keepout=(f"{r['keepout']['layers_inside']} layers inside {r['keepout_mm']:g} mm"
                         if r["keepout"]["layers_inside"] else f"clear of {r['keepout_mm']:g} mm"),
                list_s_rtc=r["handed_over/rtc"]["list_s"], list_s_sky=r["handed_over/sky"]["list_s"],
                hatch_vectors_the_supervisor_turns=r["hatch_vectors_turned"],
                c_core=("checked, agrees with Python" if r["c_core"] and not r["c_and_python_disagree"] else
                        "DISAGREES with Python" if r["c_and_python_disagree"] else "not run"))


# ---------------------------------------------------------------------------------------------------- main
def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="*", help="program files (default: the programs a build runs, and the over-300 W "
                                             "files)")
    ap.add_argument("--keepout", type=float, default=KEEPOUT_MM, help=f"keep-out radius, mm (default {KEEPOUT_MM:g})")
    ap.add_argument("--dir", help="where the default programs are (default process/out at the 30 mm keep-out, "
                                  "process/out/at-keepout-<mm> at another)")
    ap.add_argument("--json", help="write the full result here")
    ap.add_argument("--no-c", action="store_true", help="skip the firmware's C check")
    a = ap.parse_args(argv)
    if a.files:
        cases = [(pathlib.Path(f), bed_of(pathlib.Path(f)), None,
                  "over300" if "over300W" in pathlib.Path(f).name else "run") for f in a.files]
    else:
        d = pathlib.Path(a.dir) if a.dir else programs_dir(a.keepout)
        cases = [(d / f, bed, dw, role) for f, bed, dw, role in default_programs(d, a.keepout)]
    results, ok = [], True
    for path, bed, dwell, role in cases:
        t0 = time.time()
        if not path.exists():
            print(f"{path.name}: missing")
            results.append(dict(program=path.name, missing=True))
            ok = False
            continue
        prog = load_npz(path)
        r = check(prog, bed, dwell, keepout_mm=a.keepout, use_c=not a.no_c)
        r.update(program=path.name, role=role)
        if role == "over300":
            r.update(power_alone(prog, bed, r, board_dwell_s=dwell, keepout_mm=a.keepout, use_c=not a.no_c))
            good = r["power_alone"]
            if a.files:
                good = r["passes"]                             # named on the command line: refused is refused
        else:
            good = r["passes"]
        ok &= good
        results.append(r)
        row = summary_row(path.name, r)
        tag = ("PASS" if good and role == "run" else "REFUSED FOR POWER ALONE (as it must be)" if good else
               "REFUSED" if role == "run" or a.files else "REFUSED FOR MORE THAN POWER")
        print(f"{path.name} [{bed}, {r['board']}, keep-out {a.keepout:g} mm]: {tag} ({time.time() - t0:.0f} s)")
        for k, v in row.items():
            if k not in ("program", "board"):
                print(f"    {k}: {v}")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(results, indent=1) + "\n")
    print("exit", 0 if ok else 1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
