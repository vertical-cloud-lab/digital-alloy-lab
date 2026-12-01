"""Fetch Materials Project structures and DFT stability data without an API key.

Uses MP's public OPTIMADE endpoint (https://optimade.materialsproject.org), which
returns each structure plus `_mp_stability` (formation energy per atom and energy
above hull for the GGA/GGA+U and r2SCAN hulls).

Usage: python fetch_mp_optimade.py Al Zr Mn Cr Sc Cu --max-elements 3 -o results/mp_reference.json
"""
import argparse
import itertools
import json
import time

import requests

BASE = "https://optimade.materialsproject.org/v1/structures"
FIELDS = (
    "chemical_formula_reduced,nsites,nelements,elements,lattice_vectors,"
    "cartesian_site_positions,species_at_sites,space_group_symbol_hermann_mauguin,"
    "space_group_it_number,_mp_stability,_mp_chemical_system"
)


def fetch_system(elements: tuple[str, ...]) -> list[dict]:
    system = "-".join(sorted(elements))
    url = BASE
    params = {
        "filter": f'_mp_chemical_system="{system}"',
        "page_limit": 100,
        "response_fields": FIELDS,
    }
    out = []
    while url:
        for attempt in range(5):
            r = requests.get(url, params=params, timeout=120)
            if r.status_code == 200:
                break
            time.sleep(5 * (attempt + 1))
        r.raise_for_status()
        d = r.json()
        for e in d["data"]:
            a = e["attributes"]
            stab = a.get("_mp_stability") or {}
            out.append(
                {
                    "mp_id": e["id"],
                    "system": system,
                    "formula": a["chemical_formula_reduced"],
                    "nsites": a["nsites"],
                    "spacegroup": a.get("space_group_symbol_hermann_mauguin"),
                    "spacegroup_number": a.get("space_group_it_number"),
                    "lattice": a["lattice_vectors"],
                    "species": a["species_at_sites"],
                    "cart_coords": a["cartesian_site_positions"],
                    "stability": {
                        k: {
                            "formation_energy_per_atom": v.get("formation_energy_per_atom"),
                            "energy_above_hull": v.get("energy_above_hull"),
                        }
                        for k, v in stab.items()
                    },
                }
            )
        nxt = d.get("links", {}).get("next")
        url = nxt["href"] if isinstance(nxt, dict) else nxt
        params = None  # the next link carries its own query string
    return out


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("elements", nargs="+")
    p.add_argument("--max-elements", type=int, default=3)
    p.add_argument("-o", "--output", required=True)
    args = p.parse_args()

    entries = []
    for n in range(1, args.max_elements + 1):
        for combo in itertools.combinations(sorted(args.elements), n):
            got = fetch_system(combo)
            print(f"{'-'.join(combo):12s} {len(got):4d}", flush=True)
            entries.extend(got)
    with open(args.output, "w") as fh:
        json.dump(entries, fh)
    print("total", len(entries))


if __name__ == "__main__":
    main()
