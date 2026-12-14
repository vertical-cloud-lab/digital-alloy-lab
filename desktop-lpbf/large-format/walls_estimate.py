"""What local dosing's containment walls cost in lasing time (issue 441).

Dosing powder only inside printed walls (powder_gas.py) needs those walls lased every layer. For the thin
shells where local dosing pays, the walls are a large share of the metal: two 1.5 mm walls beside a 3.5 mm
nozzle wall are 86 % of the part's own metal. This script reruns timing_model.build() for the ring and the
nozzle with the walls added to every layer (15 mm off the part on each side, as in powder_gas.py), for wall
thicknesses of 0.5 and 1.5 mm (estimates), and compares with no walls (a full bed, or powder heaps) and with
the fixed array and the rotary bed, which keep their own powder arrangements.

    python desktop-lpbf/large-format/walls_estimate.py
Writes out/timing/walls.md and walls.json.
"""
import json
import math
from pathlib import Path

import numpy as np

import timing_model as tm

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "timing"
GAP = 15.0                  # mm, powder_gas.py
WALLS = (0.0, 0.5, 1.5)     # mm; 1.5 is powder_gas.py's, 0.5 a thinner option (estimates)


class WalledPart(tm.Part):
    """A ring or nozzle with a printed containment wall GAP mm outside it, and one GAP mm inside it where the
    bore leaves room, both lased every layer."""

    def __init__(self, kind, D, wall):
        super().__init__(kind, D)
        self.wall_t = wall
        pad = 2 * (GAP + wall) if wall > 0 else 0.0
        self.bx = self.by = D + pad

    def layer(self, z, xs, ys, dx, dy, ss=4):
        a, perim = super().layer(z, xs, ys, dx, dy, ss)
        t = self.wall_t
        if t <= 0:
            return a, perim
        ro, ri = self.radii(z)
        bands = [(ro + GAP, ro + GAP + t)]
        if ri - GAP - t > 0:
            bands.append((ri - GAP - t, ri - GAP))
        off = (np.arange(ss) + 0.5) / ss - 0.5
        X = xs[:, None, None, None] + off[None, None, :, None] * dx
        Y = ys[None, :, None, None] + off[None, None, None, :] * dy
        r = np.hypot(X, Y)
        aw = np.zeros_like(a)
        for r0, r1 in bands:
            aw += ((r >= r0) & (r <= r1)).mean(axis=(2, 3)) * dx * dy
        return a + aw, perim + aw * 2.0 / t   # two contours per wall


def wall_share(kind, D, t):
    """Volume of the containment walls over the part's own solid volume (analytic, like Part.solid_volume_mm3)."""
    part = tm.Part(kind, D)
    zs = np.linspace(0, part.h, 2001)
    a = []
    for z in zs:
        ro, ri = part.radii(z)
        w = math.pi * ((ro + GAP + t) ** 2 - (ro + GAP) ** 2)
        if ri - GAP - t > 0:
            w += math.pi * ((ri - GAP) ** 2 - (ri - GAP - t) ** 2)
        a.append(w)
    return float(np.trapezoid(a, zs)) / part.solid_volume_mm3()


def main():
    V, _ = tm.read_kv(HERE / "timing_inputs.csv")
    machines = {m["id"]: m for m in tm.read_machines(HERE / "machines.csv")}
    rows = []
    for kind in ("ring", "nozzle"):
        for D in (1000, 2000):
            pix = max(4.0, D / 160)
            row = {"part": kind, "D_mm": D}
            for mid in ("array", "rotary8"):
                r = tm.build(tm.Part(kind, D), "in", machines[mid], V, 16, pix)
                row[f"{mid}_h"] = round(r["hours"], 2)
                row[f"{mid}_lasers"] = int(r["n_lasers"])
            for mid in ("gantry8", "headxy4"):
                for w in WALLS:
                    part = WalledPart(kind, D, w)
                    r = tm.build(part, "in", machines[mid], V, 16, pix)
                    row[f"{mid}_walls{w}_h"] = round(r["hours"], 2)
            for w in WALLS[1:]:
                row[f"wall_share{w}"] = round(wall_share(kind, D, w), 3)
            vol_cm3 = tm.Part(kind, D).solid_volume_mm3() / 1e3
            row["part_cm3"] = round(vol_cm3)
            for w in WALLS:  # the part's own metal per hour (walls not counted)
                row[f"gantry8_walls{w}_part_cm3_h"] = round(vol_cm3 / row[f"gantry8_walls{w}_h"], 1)
            rows.append(row)
            print(row)
    OUT.mkdir(parents=True, exist_ok=True)
    json.dump({"gap_mm": GAP, "walls_mm": WALLS, "rows": rows}, open(OUT / "walls.json", "w"), indent=1)
    L = ["# Containment walls for local dosing: build time with the walls lased (IN718, 100 mm/s, model)", "",
         f"Walls {GAP:.0f} mm off the part on each side (outside, and inside where the bore leaves room), lased every "
         "layer like the part. 0 mm = no walls (a full bed or powder heaps).", "",
         "| part | fixed array (lasers) | rotary bed, 8 | gantry, 8 heads: no walls / 0.5 mm / 1.5 mm walls | "
         "roaming heads, 4: no walls / 0.5 mm / 1.5 mm walls | wall metal over part metal, 0.5 / 1.5 mm | "
         "gantry, part metal per hour: no walls / 0.5 / 1.5 mm |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['part']}, {r['D_mm'] / 1000:g} m | {r['array_h']:.0f} h ({r['array_lasers']}) | {r['rotary8_h']:.0f} h | "
                 + " / ".join(f"{r[f'gantry8_walls{w}_h']:.0f}" for w in WALLS) + " h | "
                 + " / ".join(f"{r[f'headxy4_walls{w}_h']:.0f}" for w in WALLS) + " h | "
                 + " / ".join(f"{100 * r[f'wall_share{w}']:.0f}" for w in WALLS[1:]) + " % | "
                 + " / ".join(f"{r[f'gantry8_walls{w}_part_cm3_h']:.0f}" for w in WALLS) + " cm³/h |")
    (OUT / "walls.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
