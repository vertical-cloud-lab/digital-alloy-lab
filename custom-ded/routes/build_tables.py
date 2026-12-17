"""Build routes.csv from the route records in routes_data.py (issue 469).

Run:  /tmp/venv312/bin/python custom-ded/routes/build_tables.py
Wall-power figures marked "model" come from wall_power.csv (run wall_power.py first);
everything else is typed in routes_data.py with its source. "estimate" marks my inference.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
DENS = {"Cu": 8.94, "CuNi": 8.9, "NAB": 7.6}  # g/cm3, handbook values (estimate)

COLUMNS = [
    "route_id", "route", "heat_source", "feedstock", "uses_atomizer_powder",
    "rel_density_pure_Cu", "rel_density_CuNi_NAB", "conductivity_pure_Cu_IACS",
    "bead_width_mm", "layer_height_mm", "min_wall_mm",
    "deposition_rate_kg_h", "deposition_rate_cm3_h",
    "atmosphere", "cost_heat_source_feed_head_usd", "motion_enclosure_note",
    "wall_kVA_pure_Cu", "wall_kVA_CuNi_NAB", "fits_2p5kVA_1ph_231V", "fits_7p6kVA_3ph_400V",
    "cooling", "safety", "evidence_Cu", "evidence_CuNi_NAB",
    "src_density", "src_conductivity", "src_resolution_rate", "src_cost_power", "notes",
]


def check(routes):
    for kw in routes:
        missing = [c for c in COLUMNS if c not in kw]
        extra = [c for c in kw if c not in COLUMNS]
        if missing or extra:
            raise ValueError(f"{kw.get('route_id')}: missing {missing}, unknown {extra}")


def load_wall_power():
    p = HERE / "wall_power.csv"
    out = {}
    if p.exists():
        with p.open() as f:
            for r in csv.DictReader(f):
                out[r["route_id"]] = r
    return out


def main():
    from routes_data import ROUTES
    check(ROUTES)
    wp = load_wall_power()
    for r in ROUTES:
        w = wp.get(r["route_id"])
        if w and r["wall_kVA_pure_Cu"] == "model":
            r["wall_kVA_pure_Cu"] = w["wall_kVA_pure_Cu"]
            r["wall_kVA_CuNi_NAB"] = w["wall_kVA_CuNi_NAB"]
            r["fits_2p5kVA_1ph_231V"] = (
                f"Cu {w['Cu_fits_1ph_231V_11A']}; CuNi/NAB {w['CuNi_NAB_fits_1ph_231V_11A']}")
            r["fits_7p6kVA_3ph_400V"] = (
                f"Cu {w['Cu_fits_3ph_400V_11A']}; CuNi/NAB {w['CuNi_NAB_fits_3ph_400V_11A']}")
    for r in ROUTES:
        for c in COLUMNS:
            if c.startswith("src_") and not str(r[c]).strip():
                r[c] = "n/a (no value reported, nothing to source)"
    with (HERE / "routes.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(ROUTES)
    print(f"wrote routes.csv ({len(ROUTES)} rows)")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    main()
