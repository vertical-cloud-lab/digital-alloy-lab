"""What the procedures tell a person to do with `ftctl`, against what `ftctl` can do on PR 556, PR 510 and PR 508.

    /tmp/venv/bin/python commands.py

Writes commands-results.json next to this file. Reads the three work trees and runs `python -m ftctl --help` in each
(with PYTHONDONTWRITEBYTECODE=1, so nothing is written there). Each procedure line quoted below is checked to be at
the line number given, so a moved line fails here and not in the report.
"""
import json
import os
import pathlib
import re
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
WT = {"pr556": "/tmp/wt/pr556", "pr510": "/tmp/wt/pr510", "pr508": "/tmp/wt/pr508", "pr505": "/tmp/wt/pr505"}
FT = "desktop-lpbf/fast-track"
PROC = f"{WT['pr505']}/{FT}/procedures"
COMM = f"{WT['pr508']}/{FT}/commissioning/README.md"

# (file, line, words that must be on that line, what the person is told to do, what it needs from ftctl)
STEPS = [
    (f"{PROC}/06a-operating-sop.md", 89, "`chain_proof_test` asks you", "daily proof test of the interlock chain",
     "function:chain_proof_test"),
    (f"{PROC}/06b-service.md", 90, "`chain_proof_test`", "proof test after service", "function:chain_proof_test"),
    (f"{PROC}/06a-operating-sop.md", 121, "Start the build in `ftctl`", "start a build on the machine", "cli:build"),
    (f"{PROC}/06a-operating-sop.md", 200, "has no command that runs the cool-down and vent",
     "vent after a safe stop (the procedure says: no command, by hand)", "cli:vent"),
    (f"{PROC}/06a-operating-sop.md", 291, "resume from its state file", "resume a build after a power cut",
     "cli:resume"),
    (f"{PROC}/06d-alignment.md", 149, "guide-beam squares and cali", "A4: guide-beam squares and calibration grid",
     "cli:lists"),
    (f"{PROC}/06d-alignment.md", 193, "run the routine from `ftctl`", "A7 to A16: run a commissioning routine",
     "cli:commission"),
    (f"{PROC}/06d-alignment.md", 211, "`ftctl` has no command for it yet", "guide laser on and off (the procedure "
     "says: no command, use a serial terminal)", "cli:guide"),
    (f"{PROC}/06e-emission-light-signs.md", 89, "stop the build from `ftctl`", "stop a build before its first layer",
     "cli:stop"),
    (f"{PROC}/06f-lockout-tagout.md", 123, "recoater parked, from `ftctl`", "lower the piston, park the recoater",
     "cli:jog"),
    (f"{PROC}/07a-hopper-fill.md", 124, "with `ftctl`", "move the hopper to its fill position", "cli:jog"),
    (f"{PROC}/07c-cup-overflow-refill.md", 76, "from `ftctl`'s console", "a manual dosing stroke", "cli:jog"),
    (f"{PROC}/07d-substrate-disc.md", 56, "raise the piston** with `ftctl`", "raise the piston", "cli:jog"),
    (f"{PROC}/07d-substrate-disc.md", 85, "with `ftctl`", "bring the disc level with the well top", "cli:jog"),
    (f"{PROC}/07e-depowder.md", 83, "with `ftctl`", "raise the piston to the top of its travel", "cli:jog"),
    (f"{PROC}/08a-hepa-change.md", 145, "has no command yet to open a valve by hand",
     "open one argon valve to bleed the line (the procedure says: no command)", "cli:valve"),
    (COMM, 130, "commission.chain_proof_test", "chain proof", "function:chain_proof_test"),
    (COMM, 166, "thermostat_proof_test(sup, operate, read_probe_C)", "check 3", "function:thermostat_proof_test"),
    (COMM, 288, "power_ladder(sup, read_dT, flow_Lpm)", "check 5", "function:power_ladder"),
    (COMM, 31, "`power_recheck`", "check 5, the monthly re-check", "function:power_recheck"),
    (COMM, 341, "Run it with ftctl in S2", "check 7, the burned grid", "function:burned_grid_layer"),
    (COMM, 614, "heater_cutout_test(sup, operate, test_C=100)", "check 12", "function:heater_cutout_test"),
    (COMM, 656, "first_heat_stages(sup)", "check 12a", "function:first_heat_stages"),
    (COMM, 790, "pad_layer(cfg)", "check 15", "function:pad_layer"),
    (COMM, 857, "python bom_full.py && python reconcile.py && python orders.py && python report.py",
     "the one literal command line in the two documents (the BOM, not the machine)", "files:bom-full"),
]


def cli(branch):
    cwd = f"{WT[branch]}/{FT}/control"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    out = subprocess.run([sys.executable, "-m", "ftctl", "--help"], cwd=cwd, env=env, capture_output=True, text=True)
    subs = re.search(r"\{([a-z,\-]+)\}", out.stdout).group(1).split(",")
    flags = {}
    for s in subs:
        h = subprocess.run([sys.executable, "-m", "ftctl", s, "--help"], cwd=cwd, env=env, capture_output=True,
                           text=True).stdout
        flags[s] = sorted(set(re.findall(r"(--[a-z0-9\-]+)", h)) - {"--help"})
    return subs, flags


def machine_sites(branch):
    """Where a Machine (hw/interfaces.py) is put together, and where a real backend class is instantiated, outside
    the tests."""
    root = pathlib.Path(f"{WT[branch]}/{FT}/control/ftctl")
    made, real = [], []
    for p in sorted(root.rglob("*.py")):
        for i, line in enumerate(p.read_text().splitlines(), 1):
            if re.search(r"(?<![A-Za-z_])Machine\(", line) and "class " not in line:
                made.append(f"{p.relative_to(root)}:{i}")
            if re.search(r"(?<![A-Za-z_.\"'`])(Xy2Scan|Rtc4Scan|Rtc5Scan|IpgYlr|ZaberAxis|SoloPid|PiIoNode|RemoteIoNode)"
                         r"\((?!ScanCard|Laser|Axis|PidZone|IoNode|\))", line) and not line.lstrip().startswith(
                    ("class ", "#", '"', "-")):
                real.append(f"{p.relative_to(root)}:{i}: {line.strip()[:90]}")
    return made, real


def functions(branch):
    src = pathlib.Path(f"{WT[branch]}/{FT}/control/ftctl/commission.py").read_text()
    return set(re.findall(r"^def ([a-z_0-9A-Z]+)\(", src, re.M))


def grid_facts():
    """PR 556's calibration grid against the back-reflection keep-out (config.BackReflection.r_min_mm about the lens
    axis), by cross."""
    sys.path.insert(0, f"{WT['pr556']}/{FT}/control")
    from ftctl import backref, fieldcal
    from ftctl.config import Config
    cfg = Config().for_state("S2")
    axis = np.array(backref.axis_xy(cfg.scan))
    out = {}
    for name, pts in (("5 mm, 113", fieldcal.grid_points(5.0, 60.0)), ("10 mm, 29", fieldcal.grid_points(10.0, 60.0)),
                      ("check grid", fieldcal.grid_points(5.0, 55.0) + 2.5)):
        d = np.hypot(*(pts - axis).T)
        lay = fieldcal.grid_layer(pts)
        L = np.asarray(lay.segs)[-2:]
        out[name] = dict(crosses=len(pts), cross_on_the_axis=bool((d < 1e-9).any()),
                         crosses_with_center_inside_15mm=int((d < cfg.backref.r_min_mm).sum()),
                         crosses_whose_arms_reach_inside_15mm=int((d < cfg.backref.r_min_mm + 0.6).sum()),
                         nearest_cross_center_mm=round(float(d.min()), 3),
                         L_mark_legs=[[round(float(v), 2) for v in s] for s in L],
                         L_mark_distance_from_axis_mm=round(float(backref.axis_distance(L, tuple(axis)).min()), 3),
                         power_W=float(lay.power_W[0]), speed_mm_s=float(lay.speed_mm_s[0]))
    return out


def main():
    res = dict(branches={}, steps=[], grid=grid_facts())
    for b in ("pr556", "pr510", "pr508"):
        subs, flags = cli(b)
        made, real = machine_sites(b)
        res["branches"][b] = dict(subcommands=subs, flags=flags, machine_put_together_in=made,
                                  real_backends_instantiated_in=real, commission_functions=sorted(functions(b)))
    for path, line, words, what, needs in STEPS:
        text = pathlib.Path(path).read_text().splitlines()[line - 1]
        assert words in text, (path, line, words, text[:120])
        kind, name = needs.split(":")
        avail = {}
        for b in ("pr556", "pr510", "pr508"):
            br = res["branches"][b]
            if kind == "function":
                avail[b] = "function exists; no command runs it" if name in br["commission_functions"] else "missing"
            elif kind == "cli":
                avail[b] = ("subcommand exists" if name in br["subcommands"] else "no such subcommand")
            else:
                avail[b] = "scripts exist" if all(pathlib.Path(f"{WT['pr508']}/{FT}/bom-full/{f}").exists() for f in (
                    "bom_full.py", "reconcile.py", "orders.py", "report.py")) else "missing"
        res["steps"].append(dict(file=path.replace("/tmp/wt/", ""), line=line, quoted=words, asks=what, needs=needs,
                                 **avail))
    (HERE / "commands-results.json").write_text(json.dumps(res, indent=1) + "\n")
    for b, v in res["branches"].items():
        print(b, v["subcommands"], "| Machine put together in", v["machine_put_together_in"], "| real backends:",
              v["real_backends_instantiated_in"])
    for s in res["steps"]:
        print(f"{s['file'].split('/')[-1]}:{s['line']:4d} {s['needs']:34s} 556: {s['pr556']:38s} 510: {s['pr510']:38s} "
              f"508: {s['pr508']}")
    print(json.dumps(res["grid"], indent=1))


if __name__ == "__main__":
    main()
