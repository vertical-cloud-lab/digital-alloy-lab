"""Cross-flow CFD for the tensile-bar plates (issue #338): the chamber of PR #266 with a larger or longer build plate.

Design study only. The model (cad/lpbf_low.py, cad/module_params.py) is NOT changed: this script loads
analysis/cfd/make_case.py as it is, reads the model's numbers the same way, and changes them in memory for each variant
before the case is written. Everything else (mesh rules, solver, the screened "fix" layout of gas-flow.md section 5, the
upper slot) is make_case.py's.

Variants (all on the screened layout, `--variant fix`, with the upper slot):
  base     the chamber as in the model (280 x 190 x 120 inside, 120 x 8 mm inlet slot, 124 x 8 mm floor slot).
           The plate is flush with the floor, so a 110 x 30 mm rectangular plate along x needs no change to the gas
           volume: this case is option B as it stands, and the control against gas-flow.md's fix200 (2.94 m/s mean at
           3 mm over the Ø75 plate).
  wide140  option B with the inlet slot widened to 140 mm (x +/-70) and the floor slot to 144 mm, the inlet plenum and
           the under-floor channel widened with them; the flow scaled with the slot width.
  r120     option A, a Ø120 round module: the chamber 44 mm deeper (234 mm inside, y +/-117) so a +/-72 mm dose line
           and blade clear the recoater drive as the +/-50 mm one does today (modules.md section 2), a 160 mm inlet slot
           (x +/-80) and a 164 mm floor slot, the plenum and under-floor channel widened by 20 mm a side and moved out
           with the walls; the flow scaled with the slot width.

Run (writes the case to --out; nothing in the repo):
    /tmp/venv/bin/python desktop-lpbf/analysis/tensile/cfd_cases.py --case r120 --res coarse --iters 800 --out /tmp/cfd/r120
    desktop-lpbf/analysis/cfd/run_case.sh /tmp/cfd/r120
then post-process with cfd_post.py.
"""
from __future__ import annotations

import argparse
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CFD = HERE.parent / "cfd"

spec = importlib.util.spec_from_file_location("make_case", CFD / "make_case.py")
MC = importlib.util.module_from_spec(spec)
sys.modules["make_case"] = MC
spec.loader.exec_module(MC)

# bed-slot and upper-slot flows (L/min). base keeps gas-flow.md's fix200 (200 + 40); the others scale both with the
# inlet slot's width, so the mean slot velocity (3.47 m/s at 200 L/min through 120 x 8 mm) stays the same.
CASES = {
    "base": dict(dy=0.0, dx=0.0, q=200.0, q_up=40.0),
    "wide140": dict(dy=0.0, dx=10.0, q=200.0 * 140 / 120, q_up=40.0 * 140 / 120),
    "r120": dict(dy=22.0, dx=20.0, q=200.0 * 160 / 120, q_up=40.0 * 160 / 120, dose_half=72.0),
}

_orig_load = MC.load_params
_orig_geom = MC.geometry
_STATE = {}


def load_variant(cad_dir):
    """The model's MP and P, then the variant's changes, in memory only."""
    MP, P = _orig_load(cad_dir)
    c = _STATE["case"]
    dy, dx = c["dy"], c["dx"]
    if dy or dx:
        MP.INLET_HALF = MP.INLET_HALF + dx            # 60 -> 70 / 80
        MP.OUTLET_HALF = MP.OUTLET_HALF + dx          # 62 -> 72 / 82
        MP.OUTLET_Y = (MP.OUTLET_Y[0] - dy, MP.OUTLET_Y[1] - dy)
        P["ch_y"] = P["ch_y"] + 2 * dy                # 190 -> 234 for r120
        P["rc_screw_y"] = P["rc_screw_y"] + dy        # the recoater drive moves back with the back wall
        if "dose_half" in c:
            MP.DOSE_HALF = c["dose_half"]
            P["dose_y"] = c["dose_half"]
        cav = P["_cav"]
        x0, x1, y0, y1, z0, z1 = cav["inlet_cavity"]
        cav["inlet_cavity"] = (x0 - dx, x1 + dx, y0 + dy, y1 + dy, z0, z1)
        x0, x1, y0, y1, z0, z1 = cav["channel"]
        cav["channel"] = (x0 - dx, x1 + dx, y0 - dy, y1 - dy, z0, z1)
        for key in ("link", "boot"):                  # at the left end: move them out with the channel's end
            x0, x1, y0, y1, z0, z1 = cav[key]
            cav[key] = (x0 - dx, x1 - dx, y0 - dy, y1 - dy, z0, z1)
        cav["xb_o"] = cav["xb_o"] - dx
    _STATE["MP"], _STATE["P"] = MP, P
    return MP, P


def geom_variant(MP, P, variant="baseline", floor_slot_w=0.0):
    fluid, solid = _orig_geom(MP, P, variant, floor_slot_w)
    dy = _STATE["case"]["dy"]
    if variant == "fix" and dy:
        # make_case.py's fix layout ends the 35 mm under-floor channel at y = -60 (clear of the Ø96 port). It moves
        # forward with the front wall; the Ø120 module's port (about Ø140) ends at y = -70, so -82 is still clear.
        for k in ("outlet channel", "outlet link", "outlet boot"):
            b = fluid[k]
            fluid[k] = b[:3] + (-60.0 - dy,) + b[4:]
    return fluid, solid


MC.load_params = load_variant
MC.geometry = geom_variant


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--case", choices=sorted(CASES), required=True)
    ap.add_argument("--res", choices=("coarse", "fine"), default="coarse")
    ap.add_argument("--iters", type=int, default=800)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    c = CASES[a.case]
    _STATE["case"] = c
    args = argparse.Namespace(res=a.res, q_lpm=c["q"], iters=a.iters, variant="fix", upper_lpm=c["q_up"],
                              floor_slot_width=0.0, slide_purge_lpm=0.0, outlet_end="model",
                              cad_dir=str(HERE.parents[1] / "cad"), out=a.out)
    MC.build(args)
    meta = pathlib.Path(a.out) / "case_meta.json"
    import json
    m = json.loads(meta.read_text())
    m.update(tensile_case=a.case, inlet_half=_STATE["MP"].INLET_HALF, outlet_half=_STATE["MP"].OUTLET_HALF,
             outlet_y=list(_STATE["MP"].OUTLET_Y), ch_y=_STATE["P"]["ch_y"], dose_half=_STATE["MP"].DOSE_HALF)
    meta.write_text(json.dumps(m, indent=1))
    print(f"{a.case}: bed slot {c['q']:.0f} L/min + upper slot {c['q_up']:.0f} L/min; chamber y {m['ch_y']:.0f} mm, "
          f"inlet slot {2 * m['inlet_half']:.0f} mm, floor slot {2 * m['outlet_half']:.0f} mm")


if __name__ == "__main__":
    main()
