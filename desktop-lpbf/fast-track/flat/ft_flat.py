"""FT-1's made parts as flat parts (#260, PR 294, 2026-12-11): the runner.

Sterling asked on PR 294 (2026-12-11) for FT-1 making parts within 3 weeks: every made part MK-01 to MK-30 that can
become a flat part (laser-cut, waterjet-cut or bent sheet and plate, tapped, countersunk, with press-in hardware;
slot-and-tab or stacked plates instead of pockets) redesigned on OSH Cut's rules first and SendCutSend's second; the
ones that stay machined in their simplest version; the CAD checked; the hours saved; and real quotes.

  flat_a.py       the frame, optics and enclosure pieces (MK-01, MK-02a-e, MK-07, MK-09, MK-10a/c, MK-12, MK-15,
                  MK-17b, MK-18, MK-19, MK-20, MK-22)
  flat_b.py       the bed, gas and hopper pieces (MK-03 to MK-06, MK-08, MK-11, MK-16, MK-17, MK-24 to MK-30)
  hours_flat.py   shop hours with the flat parts, PR 266's allowances as fab/hours.py applies them
  plan_flat.py    the shop calendar and the progression network's milestones with the flat parts (fab/plan.py's model)

Each flat part is built in its machined piece's own part frame (fab/parts.py), so the first fit check is containment:
the flat part's volume outside the machined piece. A flat part with none takes no space the machined piece didn't, so
cad/ft_checks.py's results carry over to it. The parts that do stick out (thicker stock, a bent flange, a cover plate)
are placed in ft_model's world frame by flat_a.world_parts() and flat_b.world_parts(), and `checks` below re-runs
cad/ft_checks.py's full run with them swapped in for the made parts they replace: ft_model.build() is wrapped so every
state, bed and pose the checks build (the recoater's and the piston's sweeps, the door's swing) carries the flat
parts, moved with the made part's own translation. Its outputs go to flat/out/checks/, not cad/out/.

    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/ft_flat.py export   # flat_a, flat_b: out/dxf, out/step, out/flat_*.json
    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/ft_flat.py checks   # cad/ft_checks.py's full run, flat parts in
    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/ft_flat.py hours    # out/hours_flat.*
    /tmp/venv/bin/python desktop-lpbf/fast-track/flat/ft_flat.py plan     # out/plan_flat.*
"""
from __future__ import annotations

import importlib
import json
import pathlib
import runpy
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parent
OUT = HERE / "out"
for p in (HERE, FT / "cad", FT / "fab"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def export():
    for m in ("flat_a", "flat_b"):
        t0 = time.time()
        runpy.run_path(str(HERE / (m + ".py")), run_name="__main__")
        print(f"{m}: exported in {time.time() - t0:.0f} s", flush=True)


def _center(bb):
    return ((bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2, (bb.zmin + bb.zmax) / 2)


def _dims(bb):
    return (bb.xmax - bb.xmin, bb.ymax - bb.ymin, bb.zmax - bb.zmin)


STUDY_STATES = ("S1", "S2", "FT-0", "FT-1")   # FT-1 covers both beds, both pistons and every pose the checks build


def install_swaps(M, log):
    """Wrap ft_model.build so every assembly the checks build carries the flat parts that stick out of their machined
    pieces (flat_a / flat_b world_parts(state, bed) -> [(pid or part name, world solid at the nominal pose), ...]).
    A key naming one Part replaces its shape; a pid shared by several Parts (e.g. four angle brackets drawn as four
    Parts) replaces the first with the whole replacement and drops the others. A moved part (the recoater's x, the
    piston's z) takes the original part's translation from its nominal pose; a part whose box changes shape between
    poses (turned, as on the door) keeps the made part's shape at that pose, and the log says so."""
    import cadquery as cq

    mods = []
    for m in ("flat_a", "flat_b"):
        try:
            mods.append(importlib.import_module(m))
        except Exception as e:  # noqa: BLE001  (reported, not hidden)
            log.append(dict(module=m, error=repr(e)))
    orig = M.build
    cache = {}

    def swaps_for(state, bed, piston, monitoring):
        key = (state, bed, piston, monitoring)
        if key in cache:
            return cache[key]
        if state not in STUDY_STATES:      # FT-1V has its own head, stage and shield: not in this study, built as drawn
            cache[key] = ({}, {})
            return cache[key]
        sw = {}
        M.build = orig           # world_parts() reads the made assembly: give it the unwrapped build (no recursion)
        try:
            for mod in mods:
                f = getattr(mod, "world_parts", None)
                if f is None:
                    continue
                for k, s in f(state, bed):
                    sw.setdefault(k, []).append(s)
        finally:
            M.build = build
        nominal = orig(state, piston=piston, monitoring=monitoring, bed=bed)
        nom = {}
        for p in nominal:
            for k in (p.pid, p.name):
                if k in sw and k not in nom:
                    bb = p.shape.BoundingBox()
                    nom[k] = (_center(bb), _dims(bb))
        missing = sorted(k for k in sw if k not in nom)
        if missing:
            log.append(dict(state=state, bed=bed, note="swap keys not found in the model", keys=missing))
        cache[key] = (sw, nom)
        return cache[key]

    def build(state="FT-1", pz=0.0, hx=None, lid_open=False, piston="zaber", monitoring=True, bed=None):
        parts = orig(state, pz=pz, hx=hx, lid_open=lid_open, piston=piston, monitoring=monitoring, bed=bed)
        sw, nom = swaps_for(state, bed, piston, monitoring)
        if not sw:
            return parts
        out, done = [], set()
        for p in parts:
            k = p.pid if p.pid in sw else (p.name if p.name in sw else None)
            if k is None or k not in nom:
                out.append(p)
                continue
            if k in done:          # a pid drawn as several Parts: the first carries the whole replacement
                continue
            bb = p.shape.BoundingBox()
            c, d = _center(bb), _dims(bb)
            c0, d0 = nom[k]
            if max(abs(a - b) for a, b in zip(d, d0)) > 0.5:
                log.append(dict(state=state, bed=bed, key=k, pz=pz, hx=hx, lid_open=lid_open,
                                note="pose turns the part: made part kept at this pose"))
                out.append(p)
                continue
            shape = cq.Compound.makeCompound(sw[k]).translate(cq.Vector(c[0] - c0[0], c[1] - c0[1], c[2] - c0[2]))
            p.shape = shape          # the name stays: the checks find some parts by name
            out.append(p)
            done.add(k)
            swapped.add((state, bed, k))
        return out

    swapped = set()
    log.append(dict(note="swapped (state, bed, key)", items=swapped))

    M.build = build
    return mods


def checks():
    import ft_model as M
    import ft_checks as C
    log = []
    install_swaps(M, log)
    C.OUT = OUT / "checks"
    C.OUT.mkdir(parents=True, exist_ok=True)
    sys.argv = [sys.argv[0]]
    C.main()
    res = json.loads((C.OUT / "checks.json").read_text())
    for e in log:
        if isinstance(e.get("items"), set):
            e["items"] = sorted((list(x) for x in e["items"]), key=str)
    res["flat_swaps_log"] = log
    (C.OUT / "checks.json").write_text(json.dumps(res, indent=1, default=str))
    print("swap log:", json.dumps(log, indent=1, default=str)[:4000])


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "export"
    if cmd == "export":
        export()
    elif cmd == "checks":
        checks()
    elif cmd == "hours":
        runpy.run_path(str(HERE / "hours_flat.py"), run_name="__main__")
    elif cmd == "plan":
        runpy.run_path(str(HERE / "plan_flat.py"), run_name="__main__")
    else:
        sys.exit(__doc__)
