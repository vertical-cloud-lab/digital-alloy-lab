"""Build options.csv: every ready-made safety option evaluated for the desktop LPBF Pareto study (issue #386).

    python desktop-lpbf/pareto/safety/options.py        # writes options.csv and out/bundles.csv next to this file

Prices are qty-1 list prices as read (source_url, read_utc). Costs add Provo sales tax at 7.45 % (lean/prices.csv,
Utah State Tax Commission; BYU's exemption is not assumed) and shipping where the seller showed it, else an
estimate. Lead days are calendar days from the order to the part at BYU. Rows read in earlier runs keep their own
read time; rows with status "estimate" have no price read.
"""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAX = 0.0745   # Provo UT 84602 combined rate, desktop-lpbf/fast-track/lean/prices.csv (read 2026-12-12T03:59Z)
COLUMNS = ["option_id", "area", "description", "vendor", "part_numbers", "qty", "cost_low_usd", "cost_exp_usd",
           "cost_high_usd", "lead_days_low", "lead_days_exp", "lead_days_high", "byu_hours", "safety_pass",
           "safety_notes", "function_metrics", "status", "source_url", "read_utc", "notes"]

# Each option: id, group (for bundles), description, vendor, parts, qty, unit price (low, exp, high) before tax,
# shipping (low, exp, high), taxable, lead days (low, exp, high), BYU hours, safety_pass, safety notes, metrics, status,
# url, read_utc, notes, and `role`: "baseline" (in the FT-1 baseline bundle), "fix" (a gate fix added to the
# baseline), "have" (the lab or room already has it), "alt" (an alternative), "service" (an approval or service).
OPTIONS: list[dict] = []


def opt(**k):
    k.setdefault("qty", 1)
    k.setdefault("ship", (0, 0, 0))
    k.setdefault("taxable", True)
    k.setdefault("byu_hours", 0)
    k.setdefault("metrics", {})
    k.setdefault("notes", "")
    k.setdefault("read_utc", "")
    k.setdefault("url", "")
    OPTIONS.append(k)


# ------------------------------------------------------------------ laser: interlock chain (FT-1 baseline) -----
opt(id="SAF-SW-D4NS", group="interlock", role="baseline",
    desc="Direct-opening tongue safety switches, 2NC/1NO, with operation keys: one on the lid, one on the beam tube",
    vendor="Digi-Key", parts="Omron D4NS-2CF + D4DS-K1 (x2)", qty=2, price=(110.84, 110.84, 110.84), ship=(8, 10, 15),
    lead=(3, 5, 9), byu_hours=3, safety_pass="yes",
    safety_notes="LAS-05/06: direct-opening (IEC 60947-5-1 Annex K); one lid switch + G9SE gives PL d with fault exclusion",
    metrics={"contacts": "2NC+1NO", "kind": "tongue direct-opening", "IP": "67"}, status="quote",
    url="https://www.digikey.com/en/products/detail/omron-automation-and-safety/D4DS-K1/2750290",
    read_utc="2026-12-11T16:46Z", notes="parts.csv S5: D4NS-2CF $96.91 (354 in stock), D4DS-K1 $13.93 (68 in stock), read through the lab Pi")
opt(id="SAF-INTERLOCK-STATION", group="interlock", role="baseline",
    desc="Safety relay and interlock station: Omron G9SE-201, IDEC box, E-stop, key switch, RESET, EMISSION lamp, stack light, wiring",
    vendor="Digi-Key / IDEC", parts="Omron G9SE-201 + IDEC FB3W-413Z, XW1E-BV403M-R, HW1K-2PB11 + lamp", price=(900, 1000, 1100),
    ship=(10, 15, 25), lead=(3, 5, 9), byu_hours=8, safety_pass="yes",
    safety_notes="LAS-07..12: G9SE-201 PL e/Cat 4, manual reset, 2 safety outputs into the YLR's two interlock loops; key, E-stop, emission lamp",
    metrics={"PL": "e (relay)", "outputs": "2 safety NO", "response_ms": 15}, status="quote",
    read_utc="2026-12-10", notes="parts.csv S1: G9SE-201 $275.29, 220 in stock (Digi-Key); the rest IDEC list prices; total rounded")
opt(id="SAF-BIMETAL", group="interlock", role="baseline",
    desc="Stray-beam backstop: 4 bimetal NC 75 °C switches on the beam tube and window ring, in the safety chain",
    vendor="Digi-Key", parts="Sensata-Airpax 67L075 x 4", price=(32.44, 32.44, 32.44), ship=(0, 5, 8), lead=(3, 5, 9), byu_hours=1,
    safety_pass="yes", safety_notes="LAS-13 active guard on the tube and ring", metrics={"trip_C": 75},
    status="quote", url="https://www.digikey.com/en/products/detail/sensata-airpax/67L075/1631974", read_utc="2026-12-11T16:47Z")
# ------------------------------------------------------------------ laser: gate fixes ---------------------------
opt(id="SAF-BEAMCATCH", group="beam", role="fix",
    desc="Beam-catch strip: 1/4 in. 6061 over the box floor and the argon feed tube in front of the deck (y -77.5 to the wall), "
         "plus one more 67L075 on it, if the CAD's full-field beam-hit check finds them reachable",
    vendor="McMaster / Speedy Metals", parts="6061 plate 1/4 x 3 x 12 in. + 67L075", price=(25, 45, 90), ship=(0, 10, 20),
    lead=(2, 4, 7), byu_hours=2, safety_pass="yes",
    safety_notes="LAS-13: nhz.py §B puts the stalled-beam reach 96-105 mm in front of the lens axis at deck level, past the "
                 "deck's edge (y -77.5) onto the feed tube (0.9 mm wall) and the 1.9 mm floor, which melt at cold absorptance",
    metrics={"thickness_mm": 6.35}, status="estimate", notes="estimate; minor machining (cut to size, two holes)")
opt(id="SAF-WIN-CAM", group="beam", role="fix",
    desc="Camera-port window with OD >= 6 at 1070 nm behind a baffle so it sees no specular beam",
    vendor="(laser-safety window maker)", parts="(chosen from the window reads)", price=(60, 150, 420), ship=(10, 15, 25),
    lead=(3, 7, 14), byu_hours=2, safety_pass="yes", safety_notes="LAS-03: OD for Class 1 behind a window seeing the full beam is 5.2",
    metrics={"od_1070_needed": 5.2}, status="estimate", notes="replaced by a live read below when one is found")
opt(id="SAF-EYEWEAR", group="ppe", role="baseline",
    desc="Laser safety glasses for service and alignment (2 pairs)", vendor="Thorlabs", parts="LG1 x 2", qty=2,
    price=(217.47, 217.47, 217.47), ship=(0, 0, 15), lead=(2, 4, 7), safety_pass="na",
    safety_notes="LAS-14: OD at 1070 nm must be >= 4.2 for 30 W alignment, >= 5.2 for the full beam; LG1's OD to be confirmed",
    status="quote", url="https://www.thorlabs.com/thorproduct.cfm?partnumber=LG1", read_utc="2026-12-11T15:38Z",
    notes="parts.csv S2: $217.47, 'Available Today'")
opt(id="SAF-SIGNS", group="signs", role="fix",
    desc="Class 4 danger sign for the area entry and invisible-radiation labels on the machine", vendor="Safetysign.com",
    parts="A0043-FK sign + 3 x 50101 labels", price=(71.78, 71.78, 71.78), ship=(8, 10, 15), lead=(4, 7, 10), byu_hours=0.5,
    safety_pass="yes", safety_notes="LAS-16", status="quote",
    url="https://www.safetysign.com/products/50842/danger-class-4-laser-sign", read_utc="2026-11-20T22:28Z",
    notes="PR 266 safety-parts.csv SP11 $24.65 + SP12 3 x $15.71")
# ------------------------------------------------------------------ gas -----------------------------------------
opt(id="SAF-O2-ROOM", group="o2", role="baseline",
    desc="Fixed room O2-deficiency monitor, 0-25 %, two relays (one closes the argon supply), LED and buzzer",
    vendor="Kele", parts="Macurco OX-6", price=(663, 663, 1275), ship=(15, 20, 30), lead=(5, 12, 17), byu_hours=3,
    safety_pass="yes", safety_notes="GAS-01/02: alarm at 19.5 %; its relay holds K4, which feeds both argon valves",
    metrics={"range": "0-25 % O2", "relays": 2, "output": "4-20 mA"}, status="quote",
    url="https://www.kele.com/product/sku?kid=OX6", read_utc="2026-11-20T22:26Z",
    notes="PR 266 SP1: $663 from a search extract (Kele hides the price), list $1,275")
opt(id="SAF-O2-STROBE", group="o2", role="fix",
    desc="Horn/strobe at the area entry on the O2 monitor's alarm relay (24 VDC)", vendor="(fire/industrial signal maker)",
    parts="24 VDC horn/strobe", price=(40, 80, 160), ship=(8, 12, 20), lead=(3, 6, 10), byu_hours=2, safety_pass="yes",
    safety_notes="GAS-01: the alarm is seen and heard before entering", status="estimate")
opt(id="SAF-O2-TRACE", group="o2", role="baseline",
    desc="Trace O2 analyzer (ppm) on the chamber exhaust for the laser's O2 permissive", vendor="eBay",
    parts="Alpha Omega Instruments Series 3000 (used)", price=(650, 650, 780), ship=(27.65, 27.65, 40), lead=(5, 8, 12),
    byu_hours=3, safety_pass="yes", safety_notes="GAS-06 (software permissive)", metrics={"range": "ppm to 10,000 ppm"},
    status="quote", url="https://www.ebay.com/itm/327057111430", read_utc="2026-12-11T15:42Z",
    notes="parts.csv G5: $650 or best offer + $27.65 shipping, last item")
opt(id="SAF-O2-PCT-EXH", group="o2", role="baseline",
    desc="Percent-range O2 transmitter on the exhaust: the lid opens only when it reads air", vendor="Kele",
    parts="Macurco OX-6 (second unit)", price=(553.5, 608.25, 663), ship=(15, 20, 30), lead=(5, 12, 17), byu_hours=2,
    safety_pass="yes", safety_notes="NIST AMMT practice (README §3.7)", status="quote", read_utc="2026-11-27",
    notes="parts.csv G6")
opt(id="SAF-AR-REG", group="argon", role="baseline",
    desc="Argon regulator (CGA 580, 0-145 psig) and an 86 L/min rotameter", vendor="Baker's Gas + Global Test Supply",
    parts="Harris 25GX 3000540 + Dwyer RMC-104", price=(389.85, 428.55, 467.25), ship=(10, 20, 30), lead=(5, 10, 16),
    byu_hours=1, safety_pass="yes", safety_notes="GAS-04: rated for the cylinder and argon",
    status="quote", url="https://www.globaltestsupply.com/product/dwyer-rmc-104-10-inch-scale-flow-meter-40-400-scf",
    read_utc="2026-12-11T15:37Z", notes="parts.csv G1b; RMC-104 '1 to 2 Weeks'")
opt(id="SAF-AR-STAND", group="argon", role="baseline", desc="Gas-cylinder process stand, 2 cylinders, strapped",
    vendor="Justrite", parts="35306", price=(522, 522, 522), ship=(40, 80, 120), lead=(5, 10, 15), byu_hours=1,
    safety_pass="yes", safety_notes="GAS-04: secured cylinders", status="quote",
    url="https://www.justrite.com/gas-cylinder-process-stand-2-cylinder-capacity-steel-35306", read_utc="2026-12-11")
opt(id="SAF-AR-ORIFICE", group="argon", role="alt",
    desc="Flow-limiting orifice in the argon supply, sized above the 86 L/min purge", vendor="(orifice maker)",
    parts="critical-flow orifice", price=(30, 55, 80), ship=(8, 10, 15), lead=(5, 10, 20), byu_hours=1, safety_pass="yes",
    safety_notes="GAS-02: caps a regulator failure (alternative to one-cylinder-at-a-time)", status="estimate",
    notes="PR 266 SP5 estimate")
opt(id="SAF-RELIEF", group="argon", role="baseline",
    desc="Passive relief below +20 mbar on the box (relief valve or oil bubbler) and two door toggle clamps",
    vendor="McMaster", parts="(not chosen)", price=(60, 130, 200), ship=(0, 10, 20), lead=(1, 2, 4), byu_hours=1,
    safety_pass="yes", safety_notes="GAS-05: blocked exhaust takes the box to +22 mbar in 0.23 s", status="estimate",
    notes="parts.csv E6 (McMaster needs a login for prices)")
opt(id="SAF-HEPA", group="argon", role="baseline", desc="Exhaust HEPA housing and element", vendor="McMaster",
    parts="5169K72 + 9179K14", price=(156.57, 180.94, 205.30), ship=(0, 10, 20), lead=(1, 2, 4), byu_hours=1,
    safety_pass="yes", safety_notes="GAS-07", status="quote", read_utc="2026-11-17", notes="parts.csv G4")
# ------------------------------------------------------------------ powder ------------------------------------
opt(id="SAF-GLOVEBOX-LAB", group="powder", role="have",
    desc="The lab's LC Technology single-user glovebox in CB 154 (inert gas >= 99.995 % at 60 psi)", vendor="(in CB 154)",
    parts="LC Technology glovebox", price=(0, 0, 0), lead=(0, 0, 0), byu_hours=0, safety_pass="yes",
    safety_notes="POW-03: powder loading and unloading", status="datasheet",
    notes="day0/cb154-facility.md; check it is free for this machine's powder")
opt(id="SAF-GLOVEBOX-CLEATECH", group="powder", role="alt",
    desc="Inert glovebox for powder loading, if the lab's is not free", vendor="Cleatech", parts="2100-2-E",
    price=(2730, 2730, 2730), ship=(150, 250, 400), lead=(10, 21, 35), byu_hours=3, safety_pass="yes", safety_notes="POW-03",
    status="quote", url="https://www.cleatech.com/product/isolation-laboratory-gloveboxes/", read_utc="2026-12-11T15:39Z",
    notes="parts.csv P1")
opt(id="SAF-VAC-LAB", group="powder", role="have",
    desc="CB 154's explosion-proof vacuum on its own 1PA-4 circuit and a 35 CFM air line", vendor="(in CB 154)",
    parts="(installed under R4939)", price=(0, 0, 0), lead=(0, 0, 0), safety_pass="yes",
    safety_notes="POW-05 if it is listed Class II Div 1 Group E (check its label)", status="datasheet",
    notes="day0/cb154-facility.md")
opt(id="SAF-VAC-5572N116", group="powder", role="alt",
    desc="Air-powered vacuum listed Class II Div 1 Groups E, F, G", vendor="McMaster", parts="5572N116",
    price=(3189.78, 3189.78, 3189.78), ship=(0, 40, 80), lead=(1, 3, 7), byu_hours=1, safety_pass="yes", safety_notes="POW-05",
    status="quote", read_utc="2026-11-17", notes="PR 266 SP23")
opt(id="SAF-CLASSD", group="powder", role="baseline", desc="Class D extinguisher, sodium chloride, 30 lb", vendor="McMaster",
    parts="6435T23", price=(920.22, 920.22, 920.22), ship=(0, 30, 60), lead=(1, 3, 5), byu_hours=0.5, safety_pass="yes",
    safety_notes="POW-06: within 75 ft", status="quote", url="https://www.mcmaster.com/6435T23/",
    read_utc="2026-12-11T15:38Z", notes="parts.csv S3: 'Delivers Tuesday'")
opt(id="SAF-SAND", group="powder", role="baseline", desc="Covered steel pail of dry sand by the machine", vendor="local",
    parts="steel pail + sand", price=(60, 80, 100), lead=(1, 2, 4), byu_hours=0.5, safety_pass="yes", safety_notes="POW-06",
    status="estimate", notes="PR 266 SP21")
opt(id="SAF-BOND", group="powder", role="baseline",
    desc="Bonding and grounding: static ground wires with clamps, a bus bar, and a continuity tester", vendor="McMaster / Fluke",
    parts="static grounding wires + 1-ohm continuity tester", price=(200, 350, 550), ship=(0, 15, 30), lead=(1, 3, 7),
    byu_hours=3, safety_pass="yes", safety_notes="POW-04", status="estimate", notes="PR 266 SP25 + SP26")
opt(id="SAF-BAGOUT", group="powder", role="baseline", desc="Filter-change bag-out kit: grounded transfer can, bags, sand",
    vendor="local", parts="(kit)", price=(150, 225, 300), lead=(1, 4, 7), byu_hours=1, safety_pass="yes",
    safety_notes="POW-08", status="estimate", notes="PR 266 SP27")
opt(id="SAF-RESP", group="ppe", role="baseline", desc="Full-facepiece respirator with P100 filters", vendor="Uline",
    parts="3M 6800 + 2091", price=(157.49, 220, 295), ship=(0, 10, 15), lead=(2, 3, 5), safety_pass="yes", safety_notes="POW-09",
    status="quote", url="https://www.uline.com/Product/Detail/H-1471/Reusable-Respirators/3M-6800-Full-Fa",
    read_utc="2026-11-20T22:29Z", notes="PR 266 SP28")
opt(id="SAF-FR", group="ppe", role="baseline", desc="Flame-resistant coveralls and heat-resistant gloves", vendor="local",
    parts="(Nomex class)", price=(150, 200, 250), lead=(2, 5, 7), safety_pass="yes", safety_notes="POW-08 change-outs",
    status="estimate", notes="PR 266 SP29")
# ------------------------------------------------------------------ approvals and services --------------------
opt(id="SAF-FIELD-EVAL", group="approval", role="fix",
    desc="Field evaluation of the assembled machine by an approved agency (IFC 2024 §319.3.2), on site, after assembly",
    vendor="(an NRTL's field-evaluation service)", parts="(service)", price=(2000, 4000, 8000), taxable=False,
    lead=(14, 28, 56), byu_hours=8, safety_pass="yes", safety_notes="POW-11, ELE-08",
    status="estimate", notes="estimate; days counted from assembly, not from the order")
opt(id="SAF-CIRCUIT-NEW", group="approval", role="fix",
    desc="A new 120 V 20 A branch circuit in CB 154 by Facilities (revision to R4939), for the non-laser loads",
    vendor="BYU Physical Facilities", parts="(work order)", price=(800, 1500, 3000), taxable=False, lead=(14, 28, 56),
    byu_hours=1, safety_pass="yes", safety_notes="ELE-01/02", status="estimate", notes="estimate")


def _row(o: dict) -> dict:
    q = o["qty"]
    lo, ex, hi = (p * q for p in o["price"])
    t = (1 + TAX) if o["taxable"] else 1.0
    sl, se, sh = o["ship"]
    return {
        "option_id": o["id"], "area": "safety", "description": o["desc"], "vendor": o["vendor"], "part_numbers": o["parts"],
        "qty": q, "cost_low_usd": round(lo * t + sl, 2), "cost_exp_usd": round(ex * t + se, 2),
        "cost_high_usd": round(hi * t + sh, 2), "lead_days_low": o["lead"][0], "lead_days_exp": o["lead"][1],
        "lead_days_high": o["lead"][2], "byu_hours": o["byu_hours"], "safety_pass": o["safety_pass"],
        "safety_notes": o["safety_notes"],
        "function_metrics": json.dumps(dict(o["metrics"], group=o["group"], role=o["role"]), ensure_ascii=False),
        "status": o["status"], "source_url": o["url"], "read_utc": o["read_utc"], "notes": o["notes"],
    }


def main():
    rows = [_row(o) for o in OPTIONS]
    with open(HERE / "options.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    # Bundles: what the FT-1 baseline's safety parts cost, with and without the gate's fixes
    out = HERE / "out"
    os.makedirs(out, exist_ok=True)
    sums = {}
    for name, roles in (("as_drawn", {"baseline"}), ("baseline_with_fixes", {"baseline", "fix"})):
        sel = [r for r, o in zip(rows, OPTIONS) if o["role"] in roles]
        sums[name] = [round(sum(float(r[c]) for r in sel), 2) for c in ("cost_low_usd", "cost_exp_usd", "cost_high_usd")]
        sums[name + "_lead_days_max"] = [max(int(r[c]) for r in sel) for c in ("lead_days_low", "lead_days_exp", "lead_days_high")]
        sums[name + "_byu_hours"] = round(sum(float(r["byu_hours"]) for r in sel), 1)
    with open(out / "bundles.json", "w") as fh:
        json.dump(sums, fh, indent=1)
    print(f"{len(rows)} options -> options.csv")
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()
