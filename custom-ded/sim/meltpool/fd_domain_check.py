"""Domain-size check for the Cu thick-plate FV run (finite adiabatic block heats up)."""
import json
import os

import fd3d
from materials import ALLOYS

HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    out = []
    for L in (8e-3, 20e-3):
        r = fd3d.run(ALLOYS["Cu"], 1300.0, 0.010, 0.25e-3, 1.0, 1.0, Ly=L, Lz=L, growth=1.18)
        out.append(dict(L_mm=L * 1e3, depth_mm=r["depth"] * 1e3, width_mm=r["width"] * 1e3, cells=r["cells"],
                        seconds=r["seconds"]))
        print(out[-1], flush=True)
    json.dump(out, open(os.path.join(HERE, "out", "fd_domain_check.json"), "w"), indent=1)
