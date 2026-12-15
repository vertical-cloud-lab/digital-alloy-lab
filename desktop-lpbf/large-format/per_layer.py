"""Average time per layer, from the timing model's builds (issue 441).

Reads out/timing/builds.csv (timing_model.py) and out/timing/walls.json (walls_estimate.py), and writes
out/timing/per_layer.md and per_layer.json: the seconds a layer takes, averaged over the build, and how much
of that is powder (spreading time that the lasing does not hide), for IN718 rings, nozzles and blocks at
1 and 2 m. Model, like its inputs: 80 um layers, spreading at 100 mm/s.

Run after timing_model.py and walls_estimate.py:  python per_layer.py
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "timing"
SETUPS = [("array", "fixed array"), ("gantry8", "gantry, 8 heads"), ("rotary8", "rotary bed, 8"),
          ("headxy4", "roaming heads, 4")]
PARTS = [("ring", 1000), ("ring", 2000), ("nozzle", 1000), ("nozzle", 2000), ("block", 1000), ("block", 2000)]


def main():
    rows = [r for r in csv.DictReader(open(OUT / "builds.csv")) if r["material"] == "in"]
    by = {(r["part"], int(float(r["D_mm"])), r["machine"]): r for r in rows}
    walls_path = OUT / "walls.json"
    walls = {(w["part"], int(w["D_mm"])): w for w in json.load(open(walls_path))["rows"]} if walls_path.exists() else {}
    res = []
    for part, D in PARTS:
        ref = by.get((part, D, "array"))
        if ref is None:
            continue
        layers = float(ref["layers"])
        row = {"part": part, "D_mm": D, "layers": int(layers), "layer_mm": float(ref["t_mm"])}
        for mid, _ in SETUPS:
            r = by.get((part, D, mid))
            if r is None:
                continue
            row[f"{mid}_s"] = float(r["wall"]) / layers
            row[f"{mid}_powder_s"] = float(r["powder"]) / layers
            row[f"{mid}_lasers"] = int(float(r["n_lasers"]))
        w = walls.get((part, D))
        if w:
            for t in ("0.5", "1.5"):
                row[f"gantry8_walls{t}_s"] = w[f"gantry8_walls{t}_h"] * 3600 / layers
        res.append(row)
    json.dump(res, open(OUT / "per_layer.json", "w"), indent=1)

    def cell(r, mid, lasers=False):
        if f"{mid}_s" not in r:
            return "-"
        txt = f"{r[f'{mid}_s']:,.0f} s ({r[f'{mid}_powder_s']:.0f})"
        return txt + (f", {r[f'{mid}_lasers']} lasers" if lasers else "")

    L = ["# Time per layer (model)", "",
         "Seconds per 80 um layer, averaged over the build, for IN718 at 100 mm/s spreading; in brackets, the "
         "seconds of it that are powder (spreading the lasing does not hide). From timing_model.py's builds.csv and "
         "walls_estimate.py's walls.json.", "",
         "| IN718 part | layers | fixed array (lasers) | gantry, 8 heads: full bed | gantry: 0.5 / 1.5 mm lased walls | "
         "rotary bed, 8 | roaming heads, 4 |", "|---|---|---|---|---|---|---|"]
    for r in res:
        wl = (f"{r['gantry8_walls0.5_s']:.0f} / {r['gantry8_walls1.5_s']:.0f} s" if "gantry8_walls0.5_s" in r else "-")
        L.append(f"| {r['part']}, {r['D_mm'] / 1000:g} m | {r['layers']:,} | {cell(r, 'array', True)} | {cell(r, 'gantry8')} | "
                 f"{wl} | {cell(r, 'rotary8')} | {cell(r, 'headxy4')} |")
    (OUT / "per_layer.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
