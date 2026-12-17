"""Time-step check for the nonlinear Cu thick-plate FV run (1300 W absorbed, 10 mm/s)."""
import json
import os

import fd3d
from materials import ALLOYS

HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    out = []
    for f in (0.25,):
        r = fd3d.run(ALLOYS["Cu"], 1300.0, 0.010, 0.25e-3, 1.0, 1.0, dt_factor=f, travel=6e-3)
        out.append(dict(dt_factor=f, depth_mm=r["depth"] * 1e3, width_mm=r["width"] * 1e3, seconds=r["seconds"]))
        print(out[-1], flush=True)
    json.dump(out, open(os.path.join(HERE, "out", "fd_dt_check.json"), "w"), indent=1)
