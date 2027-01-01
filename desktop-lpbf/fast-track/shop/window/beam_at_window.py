"""Decision 21: the beam's size and power density at the chamber window (#29-608, Ø100 x 5 mm fused silica) on the
Wiegmann box's lid, for the question to Edmund about its YAG-BBAR coat at 1,070 nm CW.

The window's lower face sits 2 mm above the lid's top (the window ring's seat, as cad/ft_model.py draws it on the
Saginaw's door and shop/mk-10c/asm_check.py moves it onto the Wiegmann lid); the lid's top comes from the maker's
STEP placed by shop/box-feet/feet_geom.py. The beam converges from the lens to the focus on the powder plane (z = 0):
its 1/e2 diameter at height h is the collimated beam's diameter times h / EFL (the lens's 254.4 mm), with the glass
below (the 1 mm cover slide) counted at t/n, as process/README.md and ft_model.air_height() do. Peak = 2P/(pi w^2),
mean = P/(pi w^2) over the 1/e2 circle, linear = P / (2w), which is how CW damage thresholds are often quoted.

    python beam_at_window.py      ->  out/beam_at_window.json
"""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "shop" / "box-feet"))

import numpy as np  # noqa: E402

import feet_geom as G  # noqa: E402
import ft_model as M  # noqa: E402

P_W = 400.0
S = G.read_step_solids(G.box_step())
v, _ = G.to_mesh(S[G.SOLIDS["lid"]], tol=0.2)
lid_top = float(v[:, 2].max() + G.UNDER + G.FOOT["t"])
t_win = M.P["win_t3"]["window"][1]
faces = {"lower face": lid_top + 2.0, "upper face": lid_top + 2.0 + t_win}
out = dict(laser_W=P_W, wavelength_nm=1070, efl_mm=M.P["efl"], lid_top_z_mm=round(lid_top, 2), window_t_mm=t_win,
           rows=[])
for d_in in (4.5, 5.0, 5.5):                  # the collimated beam: the model's 5.0 mm, and +- 0.5 mm
    for lab, h in faces.items():
        ha = M.air_height("FT-1", h)
        w = d_in / 2 * ha / M.P["efl"]        # 1/e2 radius, mm
        a = math.pi * (w / 10) ** 2           # cm2
        out["rows"].append(dict(beam_in_mm=d_in, face=lab, height_mm=round(h, 1), beam_1e2_dia_mm=round(2 * w, 2),
                                peak_kW_cm2=round(2 * P_W / a / 1e3, 2), mean_kW_cm2=round(P_W / a / 1e3, 2),
                                linear_kW_cm=round(P_W / (2 * w / 10) / 1e3, 2)))
(HERE / "out").mkdir(exist_ok=True)
json.dump(out, open(HERE / "out" / "beam_at_window.json", "w"), indent=1)
for r in out["rows"]:
    print(r)
