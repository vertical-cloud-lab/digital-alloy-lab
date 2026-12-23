#!/usr/bin/env python
"""MuJoCo recoat timing, one-sided vs two-sided (issue 558, stream recoat_control, part 3).

Plays FT-1's layer in feed-piston/mujoco/sequence.py (ftctl's trapezoid moves, kinematic playback in MuJoCo) for the
hopper recoater on the T3 and Ø40 beds, once as ftctl runs it (return, plate step, settle, vibrator lead/dose, spread,
host) and once two-sided (no return: the carriage stays where the last spread left it and spreads back the other way).
Writes mujoco_recoat.json in the cwd. ftctl and sequence.py are read from $ABL_CODE.
"""
import json
import os
import pathlib
import sys

CODE = pathlib.Path(os.environ.get("ABL_CODE", ".")) / "desktop-lpbf" / "fast-track"
sys.path.insert(0, str(CODE / "feed-piston" / "mujoco"))
import sequence as sq  # noqa: E402

# sequence.py puts feed-piston/ on sys.path, where the folder feed-piston/mujoco would shadow the real mujoco package
sys.path[:] = [p for p in sys.path if pathlib.Path(p).resolve() != (CODE / "feed-piston").resolve()]
sys.modules.pop("mujoco", None)


ORIG_PLAN = sq.layer_plan


def plan_two_sided(g, layer):
    """The layer without the return stroke; odd layers spread from the left park to the right, even layers back."""
    segs = [s for s in ORIG_PLAN(g) if s["name"] != "return"]
    t = 0.0
    out = []
    pl, pr = g["parks"]
    for s in segs:
        d = s["t1"] - s["t0"]
        mv = dict(s["moves"])
        if s["name"] == "spread":
            a, b, v, ac = mv["car"]
            mv["car"] = (b, a, v, ac) if layer % 2 else (a, b, v, ac)
        out.append(dict(s, t0=t, t1=t + d, moves=mv))
        t += d
    return out


res = {}
orig_plan = sq.layer_plan
for bed in ("t3", "d40"):
    g = sq.bed_geom(bed, False)
    one = sq.simulate(g)
    res[f"{bed}|one_sided"] = dict(recoat_s=one["T"], stroke_mm=g["stroke"],
                                   segments={s["name"]: round(s["t1"] - s["t0"], 4) for s in one["segs"]})
    for layer in (0, 1):          # alternate directions: both give the same time; both are played
        sq.layer_plan = lambda gg, L=layer: plan_two_sided(gg, L)
        two = sq.simulate(g)
        sq.layer_plan = orig_plan
        res[f"{bed}|two_sided_layer{layer}"] = dict(recoat_s=two["T"], stroke_mm=g["stroke"],
                                                    segments={s["name"]: round(s["t1"] - s["t0"], 4) for s in two["segs"]})
    r1, r2 = res[f"{bed}|one_sided"]["recoat_s"], res[f"{bed}|two_sided_layer0"]["recoat_s"]
    ret = res[f"{bed}|one_sided"]["segments"]["return"]
    res[f"{bed}|summary"] = dict(one_s=r1, two_s=r2, saved_s=r1 - r2, return_s=ret, return_share=ret / r1)
    print(bed, json.dumps(res[f"{bed}|summary"]), flush=True)
pathlib.Path("mujoco_recoat.json").write_text(json.dumps(res, indent=1))
