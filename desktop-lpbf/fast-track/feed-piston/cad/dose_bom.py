#!/usr/bin/env python
"""The dose chamber variant's BOM (issue 422): new and changed parts only, in parts.csv's columns.

    python dose_bom.py          # -> ../out/cad/bom.csv, and the totals for each bed

Columns as desktop-lpbf/fast-track/parts.csv. The variant is a bed option on FT-1, so FT0 and FT1V are 0 and FT1 is
the quantity; `group` says which bed a row is for: "Feed piston, both", "Feed piston, d40" or "Feed piston, t3". A
bed's total is the sum of unit x FT1 over its rows and the "both" rows. Rows with FT1 = 0 are alternatives, not counted.

Prices: the vendor's public list price as read (the URL and UTC time are in the row); "reused" rows carry a price
parts.csv already fetched for the same part; made parts are estimates: BYU shop hours at $65/h (parts.csv F2a-F2d)
plus stock, with the hours given in `basis`.
"""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "cad"
COLS = ["id", "group", "item", "vendor", "part_number", "condition", "unit_low", "unit_high", "FT0", "FT1", "FT1V",
        "availability_as_read", "read_utc", "basis", "url", "notes"]
SHOP = 65.0      # $/h, BYU shop (parts.csv F2a-F2d)


def made(h_lo, h_hi, stock_lo, stock_hi):
    """(low, high) for a made part: shop hours at SHOP plus stock."""
    return round(h_lo * SHOP + stock_lo, 2), round(h_hi * SHOP + stock_hi, 2)


ROWS = []


def row(id_, bed, item, vendor, pn, cond, lo, hi, qty, avail, read, basis, url, notes=""):
    ROWS.append(dict(id=id_, group=f"Feed piston, {bed}", item=item, vendor=vendor, part_number=pn, condition=cond,
                     unit_low=f"{lo:.2f}", unit_high=f"{hi:.2f}", FT0=0, FT1=qty, FT1V=0, availability_as_read=avail,
                     read_utc=read, basis=basis, url=url, notes=notes))


# ------------------------------------------------------------------ made parts (estimates)
lo, hi = made(4, 7, 40, 60)
row("FPV-04", "d40", "Ø40 well block with the dose pocket, 97 x 80 x 40 mm 6061: Ø40.00 bore, 30 x 42 R2 pocket 36 deep "
    "(4 mm floor), Ø12.7 bushing bore, overflow slot, 4 heater holes off the pocket (2 from -x at y +-30, 38 deep; 2 from "
    "+x, 21 deep), TC hole from the front", "BYU shop (made)", "(made)", "new", lo, hi, 1, "", "",
    "estimate: 4-7 shop h at $65/h + $40-60 of 2 x 4 x 4 in. 6061 (estimate)", "",
    "Replaces MK-03 for the dose route (MK-03 stays for the hopper route). The R2 corners 36 deep need a Ø4 end mill "
    "at 9 x D; R3 would take a Ø6.")
lo, hi = made(3, 5, 60, 90)
row("FPV-05", "t3", "T3 well block with the dose pocket, 161 x 91 x 40 mm 6061: as MK-24 grown 25 mm to -x, heater holes "
    "from -x drilled 46 deep, TC from the front, 4 x M3 taps for the sleeve's flange (milling only; the bore, slot and "
    "pocket are FPV-06)", "BYU shop (made)", "(made)", "new", lo, hi, 1, "", "",
    "estimate: 3-5 shop h at $65/h + $60-90 of 2 x 4 x 7 in. 6061 (estimate)", "", "Replaces MK-24 for the dose route.")
row("FPV-06", "t3", "Wire EDM of FPV-05: the 112.2 x 51.2 R5 bore, the 5 mm overflow slot and the 30 x 52 R2 pocket, "
    "through 40 mm (outside service)", "(not chosen)", "(quote)", "n/a", 480.0, 1710.0, 1, "", "",
    "estimate: parts.csv F1e's $350-1,250 for the bore and slot (440 mm of cut), scaled by the pocket's 164 mm more "
    "(x 1.37)", "", "No shop asked.")
lo, hi = made(1.5, 3, 10, 15)
row("FPV-07", "both", "Dose piston head, 6061: the pocket less 0.15 mm a side (29.7 x 41.7 x 9 for the Ø40, 29.7 x 51.7 x "
    "12 for the T3), R1.85, a 3 x 3 rope groove at mid-height, a socket and a blind M5 tap for the rod from below",
    "BYU shop (made)", "(made)", "new", lo, hi, 1, "", "", "estimate: 1.5-3 shop h at $65/h + $10-15 stock", "")
lo, hi = made(0.5, 1, 5, 10)
row("FPV-08b", "both", "Rod top plug with an M5 stud, 304, welded into the rod's top; 2 x Ø1.5 cross holes in the rod "
    "under the head", "BYU shop (made)", "(made)", "new", lo, hi, 1, "", "", "estimate: 0.5-1 shop h + $5-10 stock",
    "")
lo, hi = made(1.5, 2.5, 15, 20)
row("FPV-10", "d40", "Dose rod gland, 304, 24 x 44 x 12: rod bore, two O-ring grooves, 2 x M4 counterbored, on the box "
    "floor's underside at (-45, 0), its screws into deck taps (as MK-07)", "BYU shop (made)", "(made)", "new", lo, hi, 1,
    "", "", "estimate: 1.5-2.5 shop h + $15-20 stock", "",
    "Its own gland: a 3 mm gap to MK-07 (x -30), so MK-07 is unchanged.")
lo, hi = made(1.5, 2.5, 15, 25)
row("FPV-11", "both", "Dose arm and rod clamp, 6061: Ø40: 83 x 32 x 25 on the dose stage's platform (4 x M6), a slit "
    "clamp on the rod 45 mm out; T3: clamp block with the argon port and an arm to the stage's carriage",
    "BYU shop (made)", "(made)", "new", lo, hi, 1, "", "", "estimate: 1.5-2.5 shop h + $15-25 stock", "")
lo, hi = made(1.5, 3, 40, 60)
row("FPV-12", "both", "Bracket plate extension 80 x 297 x 10 mm 6061, bolted to MK-15's -x edge and resting on both base "
    "rails; a 64 x 64 x 35 riser for the dose X-VSR20A (Ø40) or the vertical stage's foot (T3)", "BYU shop (made)",
    "(made)", "new", lo, hi, 1, "", "", "estimate: 1.5-3 shop h + $40-60 of 3/8 in. plate and 1-1/2 in. bar", "")
lo, hi = made(1, 2, 8, 12)
row("FPV-13", "both", "Cord clamp bar, 304 4 mm, hung from the carriage arm (MK-08's or MK-28's arm re-cut, the hopper "
    "off): the cord 12 mm (Ø40) or 22 mm (T3) -x of the carriage's center", "BYU shop (made)", "(made)", "new", lo, hi,
    1, "", "", "estimate: 1-2 shop h + $8-12 stock", "",
    "T3: the cord's 151 mm stroke uses all but 1.4 mm of the X-LSM150B's 152.4 (dose_chamber.py fit).")
row("FPV-14", "t3", "Chamber sleeve, 304: 30 x 52 inside (R2), 1.5 wall, 60 long, a 3-sided top flange to the block "
    "(4 x M3, graphite gasket), welded; its 6 mm bottom plate with the rod gland's boss and two O-ring grooves",
    "(not chosen)", "(made, outside)", "new", 400.0, 900.0, 1, "", "",
    "estimate: formed and welded 304 or wire-EDM'd from bar, plus the bottom plate (about 2 shop h)", "")
lo, hi = made(1, 2, 15, 50)
row("FPV-15", "t3", "Floor flange, 304 3 mm, 59 x 81 R8, O-ring face groove against the box floor, 8 x M5 into deck "
    "taps", "OSH Cut / SendCutSend class + BYU shop", "(made)", "new", lo, hi, 1, "", "",
    "estimate: a laser-cut blank ($15-50) + 1-2 shop h for the groove", "")
row("FPV-16", "t3", "Silicone boot, floor flange to sleeve (a short rectangular bellows, band-clamped on the sleeve)",
    "(not chosen)", "(custom)", "new", 60.0, 250.0, 1, "", "",
    "estimate: bonded from 1/16 in. silicone sheet (low) or a molded part (high)", "",
    "The block's growth (about 0.4 mm at the sleeve, 6061 at 200 C) moves the sleeve, so the floor seal can't be rigid.")
lo, hi = made(0.5, 1, 0, 0)
row("FPV-24", "d40", "Holes in FT-1's box floor (E1) and deck (MK-01) at (-45, 0): Ø14 through both, 2 x M4 clearance in "
    "the floor, 2 x M4 taps in the deck", "BYU shop (made)", "(labor)", "n/a", lo, hi, 1, "", "",
    "estimate: 0.5-1 shop h", "")
lo, hi = made(1.5, 3, 0, 0)
row("FPV-24t", "t3", "Cut-outs in FT-1's box floor (E1) and deck (MK-01) for the sleeve: 39 x 61 R5 through both, 8 x M5 "
    "clearance in the floor, 8 x M5 taps in the deck", "BYU shop (made)", "(labor)", "n/a", lo, hi, 1, "", "",
    "estimate: 1.5-3 shop h", "")

# ------------------------------------------------------------------ reused prices (parts.csv)
row("FPV-21", "both", "Cartridge heaters for the new block, 24 V 50 W, Ø6 x 20 (as H1: each block keeps its own)",
    "LulzBot (3D-printer heater cartridge)", "KT-CP0013", "new", 20.0, 30.0, 4,
    "'Sale price $20.00' (parts.csv H1, 2026-12-11)", "2026-12-11T15:36Z", "reused (parts.csv H1)",
    "https://buy.lulzbot.com/products/24v-50w-heater-cartridge-215mm")
row("FPV-22", "both", "Block thermocouple, 1/16 in. sheathed type K (as MON6's well-block TC), from the front face",
    "(not chosen)", "(not chosen)", "new", 30.0, 60.0, 1, "", "", "estimate (omega.com and McMaster block the runner, "
    "parts.csv MON6)", "")
row("FPV-23", "both", "Two more Macor standoffs under the block's new end, cut from H4b's spare rod", "McMaster",
    "8489K75", "new", 0.0, 0.0, 2, "H4b leaves spares (parts.csv)", "2026-12-11T15:36Z", "reused (parts.csv H4b)",
    "https://www.mcmaster.com/8489K75/", "No new purchase.")
row("FPV-18", "both", "Fiberglass rope wiper for the head, 3 mm: 143 mm (Ø40) or 163 mm (T3) from H4's rope", "McMaster",
    "(H4's rope)", "new", 0.0, 0.0, 1, "", "2026-11-17", "reused (parts.csv H4)", "", "No new purchase.")
row("FPV-03", "both", "M8 daisy-chain cable from the bed X-VSR20A to the dose stage: right-angle M8 female cordset cut "
    "to length with a field-wireable M8 male (as M1e)", "Tameson + DigiKey",
    "Murrelektronik 7000-08101-6310500 + 7000-08611-0000000", "new", 61.10, 61.10, 1,
    "Tameson $19.82 excl. VAT 'In stock'; DigiKey $41.28 'In-Stock: 0', 8 weeks (parts.csv M1e)", "2026-12-10T16:00Z",
    "reused (parts.csv M1e)", "https://www.digikey.com/en/products/detail/murrelektronik-inc/7000-08611-0000000/23625670")
row("FPV-27", "both", "Fasteners: M3, M4, M5, M6 socket heads, 2 bonded seals, a band clamp (T3)", "McMaster",
    "(various)", "new", 20.0, 50.0, 1, "", "", "estimate", "")

# ------------------------------------------------------------------ bought, read 2026-12-16 (UTC times per row)
ZB = "https://www.zaber.com/products"
row("FPV-01", "d40", "Dose stage: Zaber X-VSR20A-E01, 20 mm vertical lift, 100 N continuous thrust, 3 N·m moment (a "
    "second M2), 45 mm out to -x of the dose rod with an arm", "Zaber", "X-VSR20A-E01", "new", 3025.0, 3025.0, 1,
    "'Starting price' $3,025, 'Lead Time: 1-5 Days'", "2026-12-16T22:38Z", "fetched (Zaber)",
    f"{ZB}/vertical-stages/X-VSR-E/details/X-VSR20A-E01",
    "Same as M2, so ftctl drives it as a third axis on the Zaber chain. Its 20 mm cover the 10 mm coupon build at DF 2 "
    "(19.6 mm, feed-piston/out/layout.md). The arm's moment, 20 N of seal drag (estimate) at 45 mm, is 0.9 N·m of the "
    "stage's 3 N·m (parts.csv M2). Check C5's 48 V 3.75 A supply with a third axis.")
row("FPV-01b", "d40", "Option, not counted: Zaber X-VSR40A, 40 mm vertical lift (home sensor, no encoder), for a 15 mm "
    "build or DF 2.5 with the same 30 x 42 pocket (pocket then 46+ deep)", "Zaber", "X-VSR40A", "new", 3015.0, 3015.0,
    0, "'Starting price' $3,015, 1-5 days; no X-VSR40A-E01 exists (its URL returns 404)", "2026-12-16T22:38Z",
    "fetched (Zaber)", f"{ZB}/vertical-stages/X-VSR/details/X-VSR40A")
row("FPV-01c", "d40", "Option, not counted: a captive-style NEMA 11 linear actuator (Zaber NA11B30-T4A, 30 mm, 58 N "
    "continuous) + Zaber X-MCA-S controller ('Controls any bipolar stepper motor or actuator') + a miniature guide for "
    "the arm's moment (estimate $100-200)", "Zaber", "NA11B30-T4A + X-MCA-S", "new", 1236.0, 1336.0, 0,
    "NA11B30-T4A 'starting price' $599, 1-5 days; X-MCA-S $537, 1-5 days", "2026-12-16T22:41Z",
    "fetched (Zaber) + estimate (guide)", f"{ZB}/linear-actuators/NA/details/NA11B30-T4A",
    "About $1,500-2,000 less than FPV-01, but it still can't stand on the dose axis (the bed stage is there), so it "
    "needs the same arm plus its own guide, a second controller and a home routine; the X-VSR20A has the guide built in.")
row("FPV-02", "t3", "Drive for the T3 chamber: Zaber X-LRQ150AL-E01, 150 mm, 100 N continuous thrust (no 100 mm "
    "X-LRQ-E; the 75 mm one is too short for 80 mm)", "Zaber", "X-LRQ150AL-E01", "new", 3515.0, 3515.0, 1,
    "'Starting price' $3,515, 1-5 days", "2026-12-16T22:38Z", "fetched (Zaber)",
    f"{ZB}/linear-stages/X-LRQ-E/details/X-LRQ150AL-E01",
    "Zaber's page gives no vertical-load or brake rating: ask before buying. Its body (travel + stage ends, length not "
    "read) is longer than the 168 mm between MK-15's bracket plate and the box's underside, so it can't stand under "
    "the box as the CAD's 162 mm envelope does: it hangs beside the bench or the bracket plate drops (README). "
    "X-LRM100A-E03 ($3,739, 4-7 days) has 100 mm but only 25 N continuous thrust.")
row("FPV-08", "both", "Dose rod: 3/8 in. OD x 0.035 in. wall 304 tube, 1 ft (cut to 110 mm for the Ø40, 122 mm for the "
    "T3)", "McMaster", "(89785K class)", "new", 15.0, 35.0, 1, "not read: McMaster returned an empty page",
    "2026-12-16T22:41Z", "estimate (McMaster, Online Metals and Metals Depot not readable from the runner)",
    "https://www.mcmaster.com/89785K/", "The same tube as MK-06 (1/2 in. there): a hollow rod, so the argon bleed "
    "runs inside it.")
row("FPV-09", "d40", "Flanged PTFE bushing, 3/8 in. bore, pressed into the pocket's floor from below (the plenum's vent "
    "as well as a guide)", "McMaster", "(not read)", "new", 5.0, 15.0, 1, "not read: McMaster returned an empty page",
    "2026-12-16T22:48Z", "estimate (or turned from PTFE rod in 0.3 shop h)", "")
row("FPV-17", "both", "FKM O-rings, AS568-110 (0.362 in. ID x 0.103 in.), 75A, -29 to 204 C: 2 in the rod gland, spares",
    "Digi-Key (Boyd Laconia)", "V708-75/2-110", "new", 0.35, 0.35, 6,
    "$0.35 each at 1, $0.27 at 10; '300 in stock', marked discontinued", "2026-12-16T22:47Z", "fetched (Digi-Key)",
    "https://www.digikey.com/en/products/result?keywords=V708-75%2F2-110",
    "T3: also the floor flange's face seal, cut from FKM cord stock (in FPV-15's estimate).")
row("FPV-18b", "both", "Option, not counted: PTFE braided packing 1/8 in. square, in place of the fiberglass rope (to "
    "260 C)", "McMaster", "(not read)", "new", 15.0, 40.0, 0, "not read: McMaster returned an empty page",
    "2026-12-16T22:48Z", "estimate", "")
row("FPV-19", "both", "Argon bleed meter: Dwyer RMA-150-SSV rotameter with stainless needle valve, 10-100 cc/min air "
    "(about 8.5-85 mL/min of argon), on the gas panel", "Digi-Key (Dwyer)", "RMA-150-SSV", "new", 124.28, 124.28, 1,
    "$124.28, not stocked by Digi-Key, maker's lead time 2 weeks", "2026-12-16T22:42Z", "fetched (Digi-Key)",
    "https://www.digikey.com/en/products/detail/dwyer/RMA-150-SSV/26803284",
    "The Ø40 bleed is 9-33 mL/min (dose_chamber.py purge), inside its range; the T3 needs 41-121. The argon scale "
    "factor sqrt(1.204/1.661) = 0.85 (densities at 20 C) is an estimate: Dwyer's argon chart not read.")
row("FPV-19b", "both", "Bleed tap fittings (S-LOK, Swagelok-compatible): a 1/4 in. union tee on the gas panel's supply "
    "ahead of the solenoids (G10), a 1/4 x 1/8 in. reducing union, two 1/8 in. tube x 1/8 NPT male connectors at the "
    "rotameter", "Digi-Key "
    "(S-LOK)", "ST-4-S6 + SUR-4-2-S6 + 2 x SMC-2-2N-S6", "new", 83.81, 83.81, 1,
    "ST-4-S6 $35.93, 1,334 in stock; SUR-4-2-S6 $19.20, 451 in stock; SMC-2-2N-S6 $14.34, 1,015 in stock",
    "2026-12-16T22:45Z", "fetched (Digi-Key)", "https://www.digikey.com/en/products/detail/s-lok-na/ST-4-S6/28551011",
    "Swagelok's own SS-400-3 and SS-400-6-2 show 'Log in or Register to view price'. S-LOK's grade (316) not stated.")
row("FPV-20", "both", "Bleed line: 1/8 in. OD PFA tube (50 ft, the shortest sold) for the service loop to the moving rod, "
    "and a 3/8 x 1/8 in. reducing union on the rod's lower end (Ø40) or a 1/8 in. push-in on the clamp (T3)",
    "Fluorostore + Digi-Key (S-LOK)", "F015211 + (S-LOK SUR-6-2-S6 class)", "new", 105.20, 136.50, 1,
    "F015211 $2.33/ft, 'No stock'; PTFE F015082 $0.86/ft (100 ft minimum), 'Limited'", "2026-12-16T22:43Z",
    "fetched (Fluorostore) + estimate (the 3/8 x 1/8 union as SUR-4-2-S6's $19.20; not read)",
    "https://www.fluorostore.com/products/metric-fractional-pfa-fluoropolymer-tubing",
    "Low: PTFE (100 ft, $86.00) + the union; high: PFA (50 ft, $116.50) + $20.")
row("FPV-25", "both", "Refill tools: a 4 in. stainless funnel, a stainless spatula (scoop), a 150 mm stainless rule as "
    "the leveling blade", "WebstaurantStore + Digi-Key", "Choice 4074SSFNLSBX + Ideal-tek MPTSS2 + Hoffmann 461770 150",
    "new", 14.14, 14.14, 1, "funnel $4.69 each (stock not shown); MPTSS2 $5.44, 19 in stock; 461770 150 $4.01, 28 in "
    "stock", "2026-12-16T22:48Z", "fetched (WebstaurantStore, Digi-Key)",
    "https://www.webstaurantstore.com/choice-4-stainless-steel-funnel-with-handle/4074SSFNLSBX.html",
    "The funnel's 4 in. top is bigger than the 30 x 42 pocket: pour slowly, or fold a paper cone. A recoat stroke "
    "levels the fill (the cord strikes it flush); the rule scrapes the block's top clean.")


def write(rows=ROWS):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "bom.csv", "w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(rows)
    tot = {}
    for bed in ("d40", "t3"):
        lo_ = sum(float(r["unit_low"]) * int(r["FT1"]) for r in rows if r["group"].endswith((bed, "both")))
        hi_ = sum(float(r["unit_high"]) * int(r["FT1"]) for r in rows if r["group"].endswith((bed, "both")))
        tot[bed] = (round(lo_, 2), round(hi_, 2))
    print("bom.csv:", len(rows), "rows; totals (low, high):", tot)
    return tot


if __name__ == "__main__":
    write()
