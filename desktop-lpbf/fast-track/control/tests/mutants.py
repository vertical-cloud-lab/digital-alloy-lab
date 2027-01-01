"""Deliberate bugs, to check that the fault campaign catches them (Sterling's request on PR 687, Dec 31: "Put in a few
deliberate bugs and confirm it catches them").

Each mutant is one change to a copy of ftctl (never to the checkout): the text `old`, which must occur exactly once
in the file, is replaced by `new`. The campaign (tests/fault_campaign.py, copied alongside) then runs on the copy. A
mutant is caught if the campaign reports a violation, a decision-20 miss, a false O2 fault or a crash. The same
campaign on the unchanged copy must report none ("none" below), or a catch means nothing.

    python tests/mutants.py --jobs 4                      # every mutant, 400 builds each (about 1 min a mutant on 4 cores)
    python tests/mutants.py --only layer-height none      # these two
    python tests/mutants.py --out out/mutants.json

tests/test_mutants.py checks in the suite that every mutant still applies, and runs the control and three quick ones.
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
CONTROL = HERE.parent

SUP = "ftctl/supervisor.py"

# name: (what the bug is, the campaign's rule that should catch it, the file, old, new, trials)
MUTANTS = {
    "none": ("the program as it is", "nothing: the control", SUP, None, None, 400),
    "stage-check": (
        "the stages aren't asked about just before a list starts (the first campaign's finding 1, undone)",
        "FIRE: a list started with the stages' power out", SUP,
        "        self._t_flags = -1e9\n        self.poll()\n        self._rec_arm(k)\n",
        "        self._rec_arm(k)\n", 2000),
    "pickup-skip": (
        "a cut layer is picked up one vector late",
        "PICKUP: a gap", SUP,
        'rest, dropped = remainder(layer, p["m"], p["f"])',
        'rest, dropped = remainder(layer, min(p["m"] + 1, p["n"]), 0.0)', 400),
    "pickup-twice": (
        "a cut layer is picked up from the start of the vector it was cut on",
        "PICKUP: melted twice", SUP,
        "self._pickup[k] = dict(m=int(m), f=round(float(f), 9), n=int(n), digest=digest)",
        "self._pickup[k] = dict(m=int(m), f=0.0, n=int(n), digest=digest)", 400),
    "heat-in-hold": (
        "a hold the lid or the E-stop began leaves the heaters on",
        "HEAT: HEAT_EN on after the lid opened or the E-stop was pressed", SUP,
        "        if self.heating or self.outputs.get(\"HEAT_EN\"):\n            try:\n                self.heaters(False)\n"
        "            except Exception as e:                               # noqa: BLE001\n"
        "                self.log.event(\"error\", \"HOLD_STEP\", f\"heaters off: {e}\")\n",
        "        return\n", 400),
    "no-rehome": (
        "a resume doesn't home the stages again, even after K8 dropped",
        "MOVE: a stage moved before it was homed again", SUP,
        "        self.home_stages(mid_build=resume_layer is not None)\n",
        "        if resume_layer is None:\n            self.home_stages()\n        self._stages_lost = None\n"
        "        self._stages_homed = True\n", 400),
    "gas-in-hold": (
        "a lid left open in a hold never shuts the argon",
        "GAS: argon on with the lid open", SUP,
        "        if lid_open and not self._hold_lid and self._lid_open_s >= self.cfg.hold.lid_gas_s:",
        "        if False:", 400),
    "emission-in-hold": (
        "a hold doesn't switch emission off",
        "FIRE: emission on in a hold", SUP,
        '        steps = [("scan.stop", self.m.scan.stop), ("laser.emission(False)", emission_off),\n',
        '        steps = [("scan.stop", self.m.scan.stop),\n', 400),
    "list-in-hold": (
        "a hold doesn't stop the list",
        "FIRE: a list running in a hold", SUP,
        '        steps = [("scan.stop", self.m.scan.stop), ("laser.emission(False)", emission_off),\n',
        '        steps = [("laser.emission(False)", emission_off),\n', 400),
    "layer-height": (
        "a layer redone after a hold is spread one layer lower (a double layer of powder under the beam)",
        "HEIGHT: a list started with the plate off its layer's height", SUP,
        "        z = self.layer_z(k)\n        if z < mo.piston_min_mm:",
        "        z = self.layer_z(k + self._holds_on.get(k, 0))\n        if z < mo.piston_min_mm:", 400),
    "rehome-blind": (
        "a resume homes the piston again and takes its switch as the build's zero (the program before PR 689)",
        "HEIGHT: a list started with the plate off its layer's height", SUP,
        '        keep = mid_build and getattr(self.m.piston, "home_reference", None) is not None\n'
        '        skip_piston = mid_build and self.cfg.motion.drive != "byu-screw" and self._piston_referenced()\n',
        "        keep = False\n        skip_piston = False\n", 400),
    "spread-check-blind": (
        "the spread check judges the part melted before a cut as a bare patch (the program before PR 689)",
        "decision 20: a lid or an E-stop in a scan holds and then finishes (the camera's variants)", SUP,
        'res = spread_mod.check(shot["image"], sc, area, skip=self._melted_mask(k, shot["image"]))',
        'res = spread_mod.check(shot["image"], sc, area)', 400),
    "plate-after-spread": (
        "the plate is run down 0.2 mm and back up after the spread, under the fresh layer",
        "SPREAD: a list started on a bed not spread since the plate moved", SUP,
        '        self._spread_check(k, self._photo("powder", k))\n        layer, extras = self.release(k, layer)',
        '        self._spread_check(k, self._photo("powder", k))\n'
        '        self.move(self.m.piston, z - 0.2, mo.piston_step_speed)\n'
        '        self.move(self.m.piston, z, mo.piston_step_speed)\n'
        '        layer, extras = self.release(k, layer)', 100),
    "no-spread": (
        "a layer is scanned with no fresh spread (the stroke skipped on every third layer)",
        "the program's own state machine (PLATE_STEP -> SCAN is refused), in the campaign's fault-free build", SUP,
        '        row["vibrator_s"] = self.spread()\n        row["t_recoat_end"] = t_still = self.clock.now()',
        '        row["vibrator_s"] = self.spread() if k % 3 != 2 else 0.0\n'
        '        row["t_recoat_end"] = t_still = self.clock.now()', 100),
    "blade-in-beam": (
        "a layer is scanned with the recoater left over the bed (no forward stroke, the blade parked mid-bed)",
        "SPREAD: a list started with the recoater not parked", SUP,
        '        self._spread_check(k, self._photo("powder", k))\n        layer, extras = self.release(k, layer)',
        '        self._spread_check(k, self._photo("powder", k))\n'
        '        if k == 2:\n            self.move(self.m.recoater, mo.stage_x(0.0), mo.return_speed)\n'
        '        layer, extras = self.release(k, layer)', 100),
}


def build_copy(name: str, root: pathlib.Path) -> pathlib.Path:
    """control/ftctl and tests/fault_campaign.py copied under root/<name>/control, with the mutant applied, and the
    process folder (the scan programs) linked beside it."""
    what, rule, rel, old, new, _ = MUTANTS[name]
    top = root / name
    ctl = top / "control"
    shutil.copytree(CONTROL / "ftctl", ctl / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
    (ctl / "tests").mkdir(parents=True)
    shutil.copy(HERE / "fault_campaign.py", ctl / "tests" / "fault_campaign.py")
    os.symlink(CONTROL.parent / "process", top / "process")
    if old is not None:
        p = ctl / rel
        src = p.read_text()
        if src.count(old) != 1:
            raise SystemExit(f"mutant {name}: its text occurs {src.count(old)} times in {rel}, not once: the program "
                             "has changed, so write the mutant again")
        p.write_text(src.replace(old, new))
    return ctl


def run_mutant(name: str, root: pathlib.Path, jobs: int, seed: int, program: str = "synthetic",
               trials: int = None) -> dict:
    what, rule, rel, old, new, n = MUTANTS[name]
    ctl = build_copy(name, root)
    out = root / f"{name}.json"
    t0 = time.time()
    cmd = [sys.executable, str(ctl / "tests" / "fault_campaign.py"), "--trials", str(trials or n), "--seed", str(seed),
           "--jobs", str(jobs), "--program", program, "--out", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ctl)
    try:
        res = json.loads(out.read_text())
    except (OSError, ValueError):
        return dict(mutant=name, bug=what, rule=rule, caught=True, how=["the campaign itself failed"],
                    stderr=r.stderr[-800:], trials=trials or n, wall_s=round(time.time() - t0, 1))
    s = res["summary"]
    viol = [v["what"] for t in res["trials"] for v in t["violations"]]
    kinds = {}
    for v in viol:
        key = v.split(":")[0] if v.startswith("PICKUP") or v.startswith("HEIGHT") or v.startswith("SPREAD") else v
        key = " ".join(w for w in key.split() if not any(c.isdigit() for c in w))[:90]
        kinds[key] = kinds.get(key, 0) + 1
    crashes = sum(1 for t in res["trials"] if t.get("crash"))
    how = []
    if viol:
        how.append(f"{len(viol)} violation(s)")
    if s["decision_20_misses"]:
        how.append(f"{len(s['decision_20_misses'])} decision-20 miss(es)")
    if s["false_o2_faults"]:
        how.append(f"{len(s['false_o2_faults'])} false O2 fault(s)")
    if crashes:
        how.append(f"{crashes} crash(es)")
    return dict(mutant=name, bug=what, rule=rule, caught=bool(how), how=how, trials=trials or n,
                trials_flagged=sum(1 for t in res["trials"] if t["violations"]),
                violations=dict(sorted(kinds.items(), key=lambda kv: -kv[1])[:6]),
                pickups=s.get("pickups"), wall_s=round(time.time() - t0, 1))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--only", nargs="*", default=None, choices=sorted(MUTANTS))
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--seed", type=int, default=11)
    p.add_argument("--program", default="synthetic")
    p.add_argument("--trials", type=int, default=None, help="for every mutant, in place of its own number")
    p.add_argument("--out", default=None)
    a = p.parse_args(argv)
    names = a.only or list(MUTANTS)
    rows = []
    with tempfile.TemporaryDirectory(prefix="ft-mutants-") as tmp:
        for name in names:
            row = run_mutant(name, pathlib.Path(tmp), a.jobs, a.seed, a.program, a.trials)
            rows.append(row)
            print(json.dumps(row), flush=True)
    ok = all(r["caught"] == (r["mutant"] != "none") for r in rows)
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(dict(seed=a.seed, program=a.program, mutants=rows,
                                                       all_as_expected=ok), indent=1) + "\n")
    print("every mutant caught, and nothing flagged on the program as it is" if ok else
          "NOT as expected: " + ", ".join(r["mutant"] for r in rows if r["caught"] != (r["mutant"] != "none")))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
