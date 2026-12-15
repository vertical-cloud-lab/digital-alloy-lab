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
        "title": "Furnace casting kit: what the furnace needs to melt and cast 10-30 g Al buttons",
        "lines": [
            ("est", "Alumina crucibles, about 25 mm OD, to sit in the graphite susceptor (10)", 100, 300,
             "estimate; or cast in-house from the RTC-60 alumina castable the furnace project already bought (its BOM CONS-4)"),
            ("est", "Boron nitride coating spray for graphite and tools", 50, 120, "estimate"),
            ("est", "Type K thermocouple, 1/16 in. Inconel sheath, ungrounded, with a KF40 thermocouple feedthrough", 150, 400,
             "estimate; reads the solidus and liquidus arrests and the 150-450 C aging range below the pyrometer's ~700 C floor"),
            ("est", "Copper chill block under the crucible (bar stock), and a lowering rod clamp", 50, 200, "estimate"),
            ("est", "Master alloys and pure metals for the first 10-20 compositions (Al 99.99, Al-Zr, Al-Ce, Al-Mn, Mg, Si)", 300, 1000,
             "estimate; prices vary with the vendor and the lot size"),
            ("est", "Metallography consumables: mounts, SiC papers, diamond and oxide polishes", 300, 800,
             "estimate; the lab owns no microscope, so imaging and hardness go to BYU's shared facilities (fees not priced)"),
        ],
    },
    "hot_block": {
        "title": "Resistive hot block to 300-500 C under the laser, in argon",
        "lines": [
            ("est", "High-temperature cartridge heaters (4; stainless sheath, rated to 650-760 C)", 120, 320,
             "estimate; H1's 24 V 50 W printer cartridges ($20-30 each) are the repo's low-temperature equivalent"),
            ("H2", 1), ("H3", 1), ("H4b", 1),
            ("est", "Block: 60 x 60 x 20 mm 304 stainless or copper, drilled for the heaters, with a radiation shield", 50, 150,
             "estimate; shop time not priced"),
        ],
    },
    "thin_layers": {
        "title": "Thin pre-placed powder layers (adds to the station and the hot block)",
        "lines": [
            ("est", "Doctor blade and feeler-gauge shims for 30-100 um layers, and a recessed sample holder", 50, 150, "estimate"),
            ("S13", 1), ("S14", 2), ("S15", 1), ("S16", 1), ("S17", 1), ("S18", 1), ("S19", 1), ("S21", 1),
        ],
    },
    "induction_preheat": {
        "title": "Induction preheat under the laser (the furnace's generator; instead of the hot block)",
        "lines": [
            ("est", "Pancake coil, 4 turns of 1/4 in. copper tube, with fittings and a ceramic standoff plate", 50, 150,
             "estimate; shop time not priced"),
            ("est", "Short-wavelength pyrometer for 150-1000 C (or gated thermocouple readout)", 1000, 3000,
             "estimate; not quoted"),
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
        return dict(id="estimate", item=label, qty=1, low=float(lo), high=float(hi), basis=reason, url="")
    pid, qty = line
    r = ROWS[pid]
    lo = float(r["unit_low"] or 0) * qty
    hi = float(r["unit_high"] or 0) * qty
    return dict(id=pid, item=r["item"], qty=qty, low=lo, high=hi, basis=r["basis"], url=r["url"])


def round500(x):
    return int(500 * round(x / 500.0))


def main():
    out = {}
    for key, b in BUNDLES.items():
        lines = [line_cost(l) for l in b["lines"]]
        lo = sum(l["low"] for l in lines)
        hi = sum(l["high"] for l in lines)
        is_est = [l["id"] == "estimate" or l["basis"].lower().startswith("estimate") for l in lines]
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
