"""Cost roll-up for the options in ../README.md (issue 450).

Every line is either a row of desktop-lpbf/fast-track/parts.csv (price, source and fetch time are in that
row) or an explicit estimate written here with its reason. Totals are sums of low and high unit prices times
quantity; the README rounds totals over $1,000 to the nearest $500.

Run: python models/costs.py  (writes out/costs.json and prints Markdown tables)
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, "..", "..", "fast-track", "parts.csv")
OUT = os.path.join(HERE, "..", "out", "costs.json")

ROWS = {r["id"]: r for r in csv.DictReader(open(PARTS, encoding="utf-8"))}

# Bundles: (parts.csv id, quantity) or ("est", label, low, high, reason)
BUNDLES = {
    "laser_station_200w": {
        "title": "200 W laser station: FT-0's laser chain, box and interlocks, no powder, no stages",
        "lines": [
            ("L1b", 1), ("L3", 1), ("L4", 1), ("L5b", 1), ("L6", 1), ("L7", 1), ("L8", 1), ("L9", 1),
            ("L10", 1), ("L11", 1), ("C1", 1), ("C2", 1), ("C3", 1), ("C4", 2),
            ("E1", 1), ("S1", 1), ("S2", 3), ("S5", 1), ("S6", 1), ("S10", 1), ("S25", 1),
            ("G1", 1), ("G2", 1), ("G3", 1), ("G4", 1),
            ("est", "Sample fixture: a ground 6061 base plate with clamps for 20-25 mm buttons, made in the lab's shop",
             50, 150, "estimate: stock and fasteners; shop time not priced"),
        ],
    },
    "furnace_casting_kit": {
        "title": "Furnace casting kit: what the furnace needs to melt and cast 10-20 g Al buttons, with its safety items",
        "lines": [
            ("est", "Graphite rod, fine grain, 1.25-1.5 in. diameter, for new cups (the furnace's own cup holds about 2 g of Al)",
             18.99, 30.00,
             "search results 2026-12-15: 1-1/4 x 6 in. fine-grain rod $18.99 (https://www.ebay.com/itm/205222336861); "
             "1.500 x 12 in. fine-grain rod $30.00 (https://www.ebay.de/itm/390050108569); shop time not priced"),
            ("est", "Alumina crucibles, 25 mm OD x 25 mm, for slow melts in a new graphite susceptor cup (10)", 109.50, 300,
             "search result and MTI listing 2026-12-15: variant CA25D25H (formerly EQ-CA-D25H25) $10.95 each, Al2O3 > 99.5 %, heating and cooling "
             "no faster than 5 C/min (https://mtixtl.com/products/cylindrical-high-purity-alumina-crucible-for-thermal-analysis); "
             "high end allows another size or vendor (estimate); or cast in-house from the RTC-60 castable (furnace BOM CONS-4)"),
            ("est", "Boron nitride aerosol for graphite and tools (2 cans)", 97.90, 154,
             "search results 2026-12-15: ZYP BN Lubricoat $48.95 at Bullseye Glass (can size not shown); 12 oz BN aerosol $77.00 at Romanoff "
             "(https://www.romanoff.com/boron-nitrate-aerosol-spray-12oz.html)"),
            ("est", "Type K thermocouple, 1/16 in. Super OMEGACLAD XL sheath, ungrounded (Omega KMQXL-062U-12), and a KF40 thermocouple feedthrough", 455.67, 525.05,
             "search results 2026-12-15: KMQXL-062U-12 $78.67 (Newark/DigiKey via an aggregator) to $99.05 (Zoro); "
             "AccuGlass 4-pair type K feedthrough on KF40 $377-426 (https://accuglassproducts.com/thermocouple/iso-kf-lf-feedthroughs)"),
            ("est", "Low-pass filter for the thermocouple against 30-60 kHz pickup (RC network or a filtered input module)",
             20, 100, "estimate"),
            ("est", "Copper chill block under the crucible (bar stock), and a lowering rod clamp", 50, 200, "estimate"),
            ("est", "Alumina catch dish under the cup, so a failed cup can't put molten Al on the quartz", 10, 40, "estimate"),
            ("est", "Polycarbonate bench shield outside the quartz tube", 181.50, 549.00,
             "search results 2026-12-15: Eisco 3-panel polycarbonate shield $181.50 at Ward's "
             "(https://www.wardsci.com/us/en/product/33456170/eisco-safety-shield-3-panel-polycarbonate); "
             "Flinn steel-base shields $349-549 (https://www.flinnsci.com/safety-shield-30-x-16/se225)"),
            ("est", "Face shield with ratcheting headgear, polycarbonate, ANSI Z87.1+ (Uvex Bionic)", 64.00, 64.00,
             "search result 2026-12-15: Uline S-20755 $64 (https://www.uline.com/Product/Detail/S-20755/Safety-Glasses/Uvex-Bionic-Face-Shield)"),
            ("S15", 1), ("S24", 1),
            ("est", "Master alloys and pure metals for the first 10-20 compositions (Al 99.99, Al-Zr, Al-Ce, Al-Mn, Mg, Si)", 300, 1000,
             "estimate; no published small-lot price found (American Elements and Heeger Materials quote Al-Zr on request, 2026-12-15)"),
            ("est", "Metallography consumables: mounts, SiC papers, diamond and oxide polishes", 300, 800,
             "estimate; the lab owns no microscope, so imaging and hardness go to BYU's shared facilities (fees not priced)"),
        ],
    },
    "hot_block": {
        "title": "Resistive hot block to 300-500 C under the laser, in argon",
        "lines": [
            ("est", "Cartridge heaters, 3/8 in. x 2 in., 120 V (4)", 113.16, 404,
             "search results 2026-12-15: Tempco LDC01951 (60 W) $28.29 each at Zoro; Omega CIR high-watt-density 3/8 in. from about $101 "
             "(https://in.omega.com/pptst/CIR_38.html); confirm the sheath rating for 450-500 C"),
            ("H2", 1), ("H3", 1), ("H4b", 1),
            ("est", "Block: 60 x 60 x 20 mm 304 stainless or copper, drilled for the heaters, with a radiation shield", 50, 150,
             "estimate; shop time not priced"),
        ],
    },
    "thin_layers": {
        "title": "Thin pre-placed powder layers (adds to the station and the hot block)",
        "lines": [
            ("est", "Doctor blade and feeler-gauge shims for 30-100 um layers, and a recessed sample holder", 50, 150, "estimate"),
            ("S13", 1), ("S14", 2), ("S15", 1), ("S16", 1), ("S17", 1), ("S18", 1), ("S19", 1), ("S20", 1), ("S21", 1),
        ],
    },
    "powder_layer_kit": {
        "title": "Atomizer powder on the hot block: a pocket and shim frames for single layers and few-layer pads, a 45 um sieve, "
                 "and the powder-safety items (adds to the station and the hot block)",
        "lines": [
            ("est", "Pocketed top plate for the hot block (20 x 20 mm and 10 mm pockets, 1-2 mm deep to match the "
             "same-melt substrate slices), made in the lab's shop", 50, 150, "estimate; stock only, shop time not priced"),
            ("est", "Stainless shim frames with 20 x 20 mm windows cut out: 50 and 63 um (0.002 and 0.0025 in.) for "
             "single layers, and 25 um (0.001 in.) to add one a layer in pads; 10 of each, and a straight-edge blade", 50, 150,
             "estimate"),
            ("est", "3 in all-stainless sieve, No. 325 (45 um), for an under-45 um cut alongside the 63 and 250 um cuts "
             "the lab already makes", 74.50, 74.50,
             "search result 2026-10-07 in byu-vcl docs/sieve-order.md: Gilson V3SF #325 $74.50 "
             "(https://www.globalgilson.com/3-inch-sieve-all-stainless-full-height-number-325)"),
            ("est", "Powder calorimetry cup: a 10 mm alumina or 6061 cup on fine thermocouples, after Boley et al. 2016",
             50, 150, "estimate"),
            ("S13", 1), ("S14", 2), ("S15", 1), ("S16", 1), ("S17", 1), ("S18", 1), ("S19", 1), ("S20", 1), ("S21", 1),
        ],
    },
    "repowder_casting_kit": {
        "title": "Casting in the rePOWDER without atomizing: a blank for the cone while the cup is off, a copper chill mold "
                 "in the catch bowl's place, BN (AMAZEMET consumables not priced here)",
        "lines": [
            ("est", "KF-50 blank flange, centering ring and clamp, to close the cone for a melt that freezes in the "
             "crucible while the collection cup is off", 40, 100, "estimate"),
            ("est", "Copper chill mold for a whole 100-150 g charge (30-40 mm cavity), BN-coated, on a stand in the catch "
             "bowl's place, with a funnel", 150, 400, "estimate; C110 bar stock, shop time not priced"),
            ("est", "Boron nitride aerosol for the mold and tools (2 cans)", 97.90, 154,
             "search results 2026-12-15: ZYP BN Lubricoat $48.95 at Bullseye Glass (can size not shown); 12 oz BN aerosol "
             "$77.00 at Romanoff (https://www.romanoff.com/boron-nitrate-aerosol-spray-12oz.html)"),
            ("est", "Metallography consumables: mounts, SiC papers, diamond and oxide polishes", 300, 800,
             "estimate; imaging and hardness go to BYU's shared facilities (fees not priced)"),
            ("S24", 1),
        ],
    },
    "induction_preheat": {
        "title": "Induction preheat under the laser (the furnace's generator; instead of the hot block)",
        "lines": [
            ("est", "Pancake coil, two layers of 4 turns (8 turns, about 1.1 uH, so it tunes in band; README 5.4) of 1/4 in. "
             "copper tube, with fittings and a ceramic standoff plate", 75, 200, "estimate; shop time not priced"),
            ("est", "Short-wavelength pyrometer, 2.3 um (Optris CTlaser 3M class; the 3ML covers 50-800 C)", 1080, 3000,
             "search result 2026-12-15: Instrumart lists the CTlaser 3M from $1,080.00 "
             "(https://www.instrumart.com/products/45103/optris-ctlaser-3m-infrared-temperature-sensor); high end estimate"),
            ("est", "EMI measures: ferrite chokes, shielded thermocouple and scan-head cables, line filter", 50, 200, "estimate"),
            ("est", "Laser-opaque, non-conducting sleeve around the quartz tube and a scan-head mount over the top window (if the beam goes into the furnace)",
             200, 600, "estimate; shop time not priced"),
        ],
    },
}

# For the procurement path (README section 5): the larger lasers in parts.csv
LARGER = ["L1d", "L1e", "L1g"]


def line_cost(line):
    if line[0] == "est":
        _, label, lo, hi, reason = line
        return dict(id="search" if reason.startswith("search") else "estimate", item=label, qty=1, low=float(lo),
                    high=float(hi), basis=reason, url="")
    pid, qty = line
    r = ROWS[pid]
    lo = float(r["unit_low"] or 0) * qty
    hi = float(r["unit_high"] or 0) * qty
    return dict(id=pid, item=r["item"], qty=qty, low=lo, high=hi, basis=r["basis"], url=r["url"])


def round500(x):
    """Prose rounding: to the nearest $500 at $1,000 and over, to the nearest $10 under it."""
    return int(500 * round(x / 500.0)) if x >= 1000 else int(10 * round(x / 10.0))


def main():
    out = {}
    for key, b in BUNDLES.items():
        lines = [line_cost(l) for l in b["lines"]]
        lo = sum(l["low"] for l in lines)
        hi = sum(l["high"] for l in lines)
        is_est = [l["basis"].lower().startswith("estimate") for l in lines]
        est_lo = sum(l["low"] for l, e in zip(lines, is_est) if e)
        est_hi = sum(l["high"] for l, e in zip(lines, is_est) if e)
        out[key] = dict(title=b["title"], low=lo, high=hi, low_rounded=round500(lo), high_rounded=round500(hi),
                        estimate_share_low=est_lo, estimate_share_high=est_hi, lines=lines)
    out["larger_lasers"] = [line_cost((pid, 1)) for pid in LARGER]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    for key, b in out.items():
        if key == "larger_lasers":
            continue
        print(f"\n### {b['title']}\n")
        print("| Line | Qty | Low | High | Basis |\n|---|---:|---:|---:|---|")
        for l in b["lines"]:
            print(f"| {l['id']}: {l['item'][:80]} | {l['qty']} | {l['low']:,.0f} | {l['high']:,.0f} | {l['basis'][:60]} |")
        print(f"| **Total** | | **{b['low']:,.0f}** | **{b['high']:,.0f}** | rounded ${b['low_rounded']:,}-{b['high_rounded']:,}; "
              f"estimates are ${b['estimate_share_low']:,.0f}-{b['estimate_share_high']:,.0f} of it |")
    print("\nLarger lasers:")
    for l in out["larger_lasers"]:
        print(f"  {l['id']}: {l['item'][:70]}  ${l['low']:,.0f}-{l['high']:,.0f}")


if __name__ == "__main__":
    main()
