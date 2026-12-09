#!/usr/bin/env python3
"""Optics BOM for the desktop LPBF (issue #260): writes desktop-lpbf/optics-bom.csv and analysis/out/optics/optics_bom.md.

One row per optical element or instrument: part number, vendor, price with source URL and fetch time (UTC), the bom.csv
line it replaces or adds to, and the part in cad/lpbf_low.py that stands for it (or "not drawn"). The laser itself (L1)
is listed without a price: its rounded quote is already in bom.csv and is not repeated here.
Prices: 'fetched' = read on the vendor's page at fetched_utc; 'repo' = an earlier fetch recorded in this repo (file named);
'estimate' / 'quote' = not a listed price.
"""
from __future__ import annotations

import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = HERE.parent / "out" / "optics"

COLS = ["id", "group", "element", "part_number", "vendor", "qty", "unit_low_usd", "unit_high_usd", "price_basis", "url",
        "fetched_utc", "bom_line", "action", "in_model", "notes"]

R = []


def add(*row):
    assert len(row) == len(COLS), (len(row), row[0])
    R.append(dict(zip(COLS, row)))


# ---------------------------------------------------------------- source and beam delivery
add("O1", "source", "500 W single-mode CW fibre laser, 1070 nm, M2 <= 1.1, QBH output, 5 m fibre, red guide laser 0.1-1 mW",
    "YLR-500-U3-SM-AC", "IPG Photonics", 1, "", "", "quote (see bom.csv L1; not repeated here)", "quotes/ipg-ylr-500-u3-sm-ac.md", "2026-11-18",
    "L1", "keep", "Fiber laser source (YLR-500-U3, 4U) + Process fiber",
    "Ask IPG in writing: back-reflection tolerance and whether a back-reflection alarm output exists (wire it to the safety controller); mode-field diameter; minimum stable power. Fibre minimum bend radius 70 mm (the model draws >= 100 mm)")
add("O2", "beam delivery", "Collimator: IPG affixed 2.5 mm beam -> 96 um at f = 160 mm (z_R +/-6.1 mm); recommended 2026-11-25 (optics.md §9.1); drawn",
    "2.5 mm affixed collimator (YLR series option)", "IPG Photonics", 1, "", "", "quote (ask with the laser order: IPG publishes no collimator price)",
    "IPG YLR series datasheet rev 2/26; quotes/ipg-ylr-500-u3-sm-ac.md", "2026-11-25T00:44Z",
    "L3", "keep (2026-11-25: recommended, not a fallback)", "Collimator (IPG affixed, 2.5 mm beam ...) on V-mount",
    "Why (beam_path.md §I): its 96 um spot is the EOS M 290's ~100 um, so EOS Al windows carry over (keyhole number 1.09x EOS's at 350 W, 1.1 m/s); it uses ~320 W at the basiCube 20's 1.1 m/s marking speed without exceeding EOS's keyhole number (the 5 mm unit: ~113 W); +/-2.8 mm depth of focus (a 1 mm focus error +1 %); the smallest fibre-return zone (r < 2.6 mm). Cost: 2.0 kW/cm on every optic, twice the 5 mm's: get CW ratings. Ask IPG: is 2.5 mm standard for the U3 SM unit (the quote lists 5 and 7.5 mm); price, drawing, beam definition and divergence, lens material, coating and CW rating; also price the 5 mm unit and a custom 3.2 mm (f ~ 23 mm, 75 um) one. The model draws the 5 mm unit's housing (no 2.5 mm drawing published). Coherent and Laser Mechanisms list HLC-8 as fitting their QBH receptacles")
add("O2b", "beam delivery", "Option: 1.2x beam expander after the 2.5 mm collimator -> D 3.0 mm, ~80 um at f = 160 mm", "S6EXK0012-328", "Sill Optics", 0, "", "", "quote",
    "https://www.silloptics.de/fileadmin/user_upload/pdf/Katalog/Laser_Optics_Imaging_Optics_2026_10.03.26_Web_01.pdf", "2026-11-23T22:38Z",
    "L3", "option (needs a CW rating from Sill)", "not drawn",
    "Catalogued for 1030-1080 nm, clear aperture 12 mm in / 26 mm out, 44.7 mm long, M30x1 thread; the catalogue gives no power rating (catalogue PDF sha256 59dcee21...ecf65)")
add("O2c", "beam delivery", "Option: IPG 5 mm collimator + a 1.5x Galilean expander used backwards (5 -> 3.33 mm) -> 72 um at f = 160 mm", "73-122 (Jenoptik 1.5x, 1064 nm)",
    "Edmund Optics", 0, 790.00, 790.00, "fetched ($790 at 1-4, $710 at 5+)", "https://www.edmundoptics.com/search/?criteria=73-122", "2026-11-25T01:20Z",
    "L3", "option (only if no 3.2 mm collimator is offered)", "not drawn",
    "1030-1080 nm, T 99 %, apertures 16 / 40 mm, 93 mm long, M30x1 / M50x1; CW 5.0 MW/cm2, 5 J/cm2 pulsed: the only expander found with a CW figure. Two more lenses in the 500 W beam (~+0.2 z_R thermal shift each, Faas et al.). No room as drawn: the collimator ends 5 mm from the fold mirror's cube and its strain relief 33 mm inside the guard, so this unit would push it 60 mm through the guard's wall: re-route the beam line")
add("O2d", "beam delivery", "Option: as O2c with the Sill S6EXK0015-328 1.5x (shorter)", "70-164 (Sill S6EXK0015-328)", "Edmund Optics", 0, 1115.00, 1115.00,
    "fetched ($1,115 at 1-4)", "https://www.edmundoptics.com/search/?criteria=70-164", "2026-11-25T01:20Z", "L3", "option", "not drawn",
    "1030-1090 nm, fused silica, 44.7 mm long (it would push the collimator's strain relief 12 mm through the guard's wall as drawn), Ø44 housing, entrance aperture 12 mm, M30x1; 5.0 J/cm2 (1 ns) only: ask Sill for a CW rating. Edmund Vega 12-875 1.5x is $385 (85.8 mm, apertures 8 / 23 mm, pulsed rating only)")
add("O2e", "beam delivery", "Option: QBH collimator f = 30 mm -> D 4.2 mm, 57 um at f = 160 mm (laser ordered with its QBH-compatible end)", "COL-1070-D25-F30",
    "Wavelength Opto-Electronic", 0, "", "", "quote (quote form only)", "https://wavelength-oe.com/laser-collimators/", "2026-11-25T00:45Z", "L3", "dropped D8 (2026-12-09): Nanjing Wavelength's brand, likely PRC-made (decisions.md item 3)", "not drawn",
    "'< 1000W for 25mm Lens Diameter', 1030-1080 nm, QBH/SMA; single-mode use not stated; no F20 or F25 (next is F41.5). Keyhole number 2.4x EOS's at 350 W: needs ~147 W at 1.1 m/s to match EOS")
add("O2f", "beam delivery", "Option: custom collimator f ~ 23 mm -> D 3.2 mm, 75 um at f = 160 mm", "custom (IPG 'other diameters on request', or Wavelength)", "IPG Photonics", 0, "", "",
    "quote", "quotes/ipg-ylr-500-u3-sm-ac.md", "2026-11-25", "L3", "ask with the laser order; take it only if it doesn't delay the laser", "not drawn",
    "Matches Renishaw (70-80 um), TRUMPF and Aconity (80 um); keyhole number 1.6x EOS's at 350 W, ~221 W at 1.1 m/s to match EOS; +/-1.72 mm depth of focus")
add("O3", "beam delivery", "Safety shutter, >= 500 W CW at 1070 nm, normally closed, position feedback to the safety controller",
    "industrial fibre-laser shutter", "TBD (quote)", 1, 1500, 2000, "estimate", "", "", "L4", "keep (still no product)",
    "Safety shutter + beam dump (envelope)", "nmLaser LST800-20mm is rated 300 W (with a chiller plate), too low; EOPC, Kentek, LaserMech not priced (fetched 2026-11-22T05:55Z). Make its dump port the power head (O14)")
add("O4", "beam delivery", "Commissioning beam dump, 500 W at 1 L/min, water-cooled (graphite)", "LB2L", "Thorlabs", 1, 507.50, 507.50, "fetched",
    "https://www.thorlabs.com/beam-blocks-and-traps?pn=BT610", "2026-11-22T05:48Z", "L4", "keep, commissioning only",
    "not drawn", "Needs tap water and a flow switch: the machine has no chiller (L2 = $0). No fan-cooled >= 500 W dump was found (Gentec BD series is water-cooled); the fan-cooled power head (O14, rated 600 W continuous) serves as the dump")
add("O5", "beam delivery", "45 deg short-pass dichroic: HR 1070 nm (laser reflected into the galvo), HT 520-985 nm to the coaxial photodiode",
    "DMSP1000 (Ø1 in.)", "Thorlabs", 1, 331.76, 331.76, "fetched", "https://www.thorlabs.com/shortpass-dichroic-mirrors-beamsplitters?pn=DMSP1000",
    "2026-11-22T05:44Z", "T2", "add (drawn 2026-11-23)", "Coaxial-monitoring dichroic (Thorlabs DMSP1000 ...) in a 30 mm cage cube",
    "Drawn on the galvo's input line at x -155, between the shutter and the galvo; the collimator lies along x on a line 120 mm behind it and O5b folds the beam onto it (a Z-fold), so the laser only reflects off HR coats. T 520-985 nm, R 1020-1550 nm (Rabs > 90 %), IBS on UV fused silica, 45 deg. Pulsed LIDT only (9.5 J/cm2, 1064 nm, 12 ns): no CW rating. Our load is 1.6-2.0 kW/cm: ask Thorlabs, or buy a high-power HR1070/HT-VIS laser mirror (quote)")
add("O5b", "beam delivery", "45 deg fold mirror, Ø1 in. Nd:YAG laser line (R > 99.5 % at 1047-1064 nm; typ. 99.80 % s / 99.41 % p at 1070 nm)",
    "NB1-K14", "Thorlabs", 1, 172.87, 172.87, "fetched", "https://www.thorlabs.com/ndyag-laser-line-mirrors?pn=NB1-K14", "2026-11-23T22:41Z",
    "T2", "add (drawn 2026-11-23)", "Fold mirror (Thorlabs NB1-K14 ...) in a 30 mm cage cube",
    "CW 20 kW/cm at 1070 nm (Thorlabs certification measurement, Ø0.974 mm): 10x our 1.6-2.0 kW/cm. 1070 nm is just outside the guaranteed band: the p-polarised 0.6 % loss heats the mirror ~3 W at 500 W")
add("O5c", "beam delivery", "30 mm cage cubes for the dichroic and the fold mirror (CM1-DCH/M class), with SM1 tube adapters", "CM1-DCH/M class", "Thorlabs", 2, 100, 200,
    "estimate", "", "", "T2", "add", "the two cage cubes (envelope 41.9 mm assumed)", "Not priced this round")
# 2026-11-25 (monitoring/optics.md, monitoring/fabrication.md): the DMSP1000 passes 0.06-0.12 % of the forward beam (0.3-0.6 W at
# 500 W) out of its cube's far (-y) port, so that port needs a trap with or without the monitoring.
add("O5d", "beam delivery", "Beam trap on the DMSP1000 cube's far (-y) port, 30 mm cage, 5 W CW (0.3-0.6 W of the forward beam leaks through the dichroic)",
    "BTC30", "Thorlabs", 1, 258.03, 258.03, "fetched", "https://www.thorlabs.com/item/BTC30", "2026-11-25T07:53Z", "T2", "add now (2026-11-25)", "",
    "Needed with or without the monitoring: a Class 4 stray beam leaves cube 1's -y face today (11 in US stock on 2026-11-25)")
add("O6", "scanner", "2-axis galvo, 20 mm aperture, 1000 W at 1064 nm without cooling, XY2-100", "basiCube 20", "SCANLAB", 1, "", 12000,
    "quote (bom.csv L5)", "https://www.scanlab.de/en/print-product/1061", "", "L5", "keep", "2-axis galvo scan head (SCANLAB basiCube 20) + Galvo riser plate (F5)",
    "Datasheet (fetched 2026-11-22T05:41Z): 1000 W @ 1064 nm (standard systems, 100 % duty), no water or air cooling; coatings 532/1064/1080/10600 nm; +/-0.35 rad optical; drift offset < 30 urad/K, gain < 160 ppm/K; its 60 x 60 mm field at f = 160 mm is for SCANLAB's own objective. Ask: 1080 nm coating, mirror positions (Thorlabs wants the 2nd mirror 7.5 mm from the FTH160), camera/detector adapter")
add("O7", "scanner", "f-theta lens, EFL 160 mm, 110.6 x 110.6 mm field, max beam 12 mm, WD 182.5 mm, AR 1020-1080 nm", "FTH160-1064", "Thorlabs", 1,
    1011.78, 1011.78, "fetched", "https://www.thorlabs.com/f-theta-scan-lenses", "2026-11-22T05:36Z",
    "L6", "replace text (f = 254 mm -> 160 mm; FTH254-1064 -> FTH160-1064)", "f-theta lens, f = 160 mm (Thorlabs FTH160-1064)",
    "3 air-spaced elements + an N-BK7 protective window; AR 1020-1080 nm Ravg < 0.3 %/surface; f-theta distortion < 0.1 %; +/-28 deg max; designed for the 2nd galvo mirror A1 = 7.5 mm from the lens (20 mm mirror spacing). Pulsed damage threshold only (5 J/cm2, 10 ns); element glass, CW rating and telecentricity not published: ask, with the Zemax black box")
add("O8", "scanner", "Alternative: industrial fused-silica f-theta qualified for >= 500 W CW (Sill S4LFT class)", "S4LFT-series, f ~ 160 mm", "Sill Optics", 0,
    2500, 6000, "estimate (quote needed)", "", "", "L6", "alternative if Thorlabs can't give a CW rating", "-", "Edison r5-optics-review recommends this class when the catalogue lens has no CW data")
add("O9", "scanner", "Spare protective window for the f-theta (Ø75 x 2 mm)", "FTHW75-1064", "Thorlabs", 2, 122.03, 122.03, "fetched",
    "https://www.thorlabs.com/f-theta-scan-lenses", "2026-11-22T05:36Z", "L6", "add", "inside the lens envelope",
    "N-BK7, not fused silica (absorbs more at 1070 nm: a thermal-lens source at 500 W). A fused-silica Ø75 x 2 mm AR-1064 replacement is worth quoting")
add("O10", "scanner", "Focus adjustment for the f-theta: 13 mm adapter ring (was 16) + a 2.83 mm stack of ring shims (ID 85.5, OD 105; was 3 mm) cut from 18-8 shim stock: 0-6 mm moves the lens 2.83 mm up to 3.17 mm down",
    "95055K25 (0.5 mm) + 95055K19 (0.25 mm) + 95055K13 (0.1 mm), 150 x 1250 mm rolls", "McMaster-Carr", 1, 117.43, 200, "fetched (rolls $48.20 + $36.75 + $32.48) + estimate (cutting the rings)",
    "https://www.mcmaster.com/95055K25/", "2026-11-23T22:44Z", "F5", "drawn 2026-11-23; stack 2.83 mm since 2026-11-25",
    "f-theta focus shims (85.5 x 105 rings ...) + f-theta adapter ring (6061, 13 mm ...)",
    "The lens is drawn 3.58 mm higher (the 9.53 mm window + 2 mm slide, drawn since 2026-11-25; it was 3.41 mm for 8 + 3 mm) on 2.83 mm of shims, so the bridge didn't move; 5 x 0.5 + 0.25 + 0.1 = 2.85 mm. The galvo riser's bore is Ø56 (was Ø40) so the lens's Ø53 nose can rise over the range. McMaster has no ring shim over 80 mm ID (metric steel stops at 80 x 100, stainless at 70 x 90), so the rings are cut from stock. Thread engagement 6.5-12.5 mm over the range")
add("O11", "chamber optics", "Chamber window, fused silica (Corning 7980), Ø100 x 8 mm, 1λ, YAG-BBAR coat (Rabs <= 0.25 % at 532 and 1064 nm, Ravg <= 1.0 % at 500-1100 nm), 90 mm clear", "29-631",
    "Edmund Optics", 1, 635.00, 635.00, "fetched (Edmund US list price, 2026-12-09)",
    "https://www.edmundoptics.com/p/100mm-dia-8mm-thick-yag-bbar-1-fused-silica-window/55523/", "2026-12-09",
    "L7", "replace (D8: #29-606 Ø100 x 5 mm, $905, SF 4.9 at 1 atm -> #29-631 Ø100 x 8 mm, SF 12; decisions.md, D8 item 1)",
    "Ø100 x 8 mm fused-silica window, YAG-BBAR coat (500-1100 nm), 90 mm clear (Edmund #29-631): drawn D8 in the Ø107 flange, seat 3 mm deeper",
    "Sterling's answer on PR 266 (2026-12-09): thicker, to a safety factor of 6. fea.py case 7: 3.99 MPa (Roark, simply supported on the "
    "Ø92.2 O-ring line), SF 12.5 against 52.4 MPa; 5.6 mm would make 6, and no 5.6-7 mm Ø100 stock window was found. 1λ flatness and "
    "< 5 arcmin parallelism are no loss here: the beam's footprint on the window is 2.9-4.8 mm, and the wedge's 0.65 mrad deviation is a "
    "fixed offset the galvo calibration takes out. Its coat reflects <= 0.25 % a face at 1064 nm (the NIR II coat <= 1 %) and passes the "
    "monitoring's 520-985 nm bands. Surface quality 60-40. Alternatives: #29-629 (the same with the NIR II coat, $625); #29-508 (Ø100 x 10 mm, "
    "λ/10, uncoated, $715: 3.4 % a face). 8 J/cm2 at 1064 nm, 10 ns (pulsed rating only)")
add("O12", "chamber optics", "Cover slides, fused quartz, Ø50.0 x 2.0 mm, 1064 nm V-coat both faces (Rabs < 0.25 %)", "36-299 (laser debris shield)",
    "Edmund Optics", 12, 103.00, 121.00, "fetched (qty 6-25 tier $103; single $121)", "https://www.edmundoptics.com/p/50mm-dia-1064nm-laser-debris-shield/33156/",
    "2026-11-22T05:48Z", "A2", "replace Edmund 25-250 (uncoated, 3.37 % per face: 34 W back up the beam)", "Cover slide (Ø50 x 2 mm ..., Edmund 36-299): drawn 2026-11-25 on a 1.7 mm seat in a Ø50.4 pocket",
    "Re-checked 2026-11-25T00:50Z: $121 at 1-5, $103 at 6-25, $92 at 26-49; Ø50.00 +/- 0.1 x 2.00 +0.15/-0.00 mm (focus up to 0.05 mm lower per slide); clear aperture Ø42.5, which limits L75 once a field-stop insert opens the stop (k >~ 0.60, optics.md §9.3). 12 = one per build for ~2 weeks. No CW LIDT listed")
add("O12b", "chamber optics", "Trial consumable: fibre-laser protective windows, JGS1 fused silica, Ø50 x 2 mm", "PW02FS50X2 (Cloudray HC) / PW02FYZ50X2 (Raytools, '0-6kW')",
    "Cloudray", 0, 12.00, 16.00, "fetched (Shopify product JSON)", "https://www.cloudraylaser.com/products/cloudray-hc-jgs1-fused-silica-fiber-laser-protective-windows",
    "2026-11-22T05:46Z", "A2", "dropped D8 (2026-12-09): likely PRC-made (Cloudray of Nanjing; JGS1 is a Chinese glass grade), decisions.md item 3; was a trial of 10", "Cover slide", "Coating and reflectance not stated: measure transmission and reflection at 50 W against an Edmund 36-299 before adopting; if AR-coated as cutting-head windows usually are, ~1/8 the cost per build")
add("O12c", "chamber optics", "Upgrade: sapphire cover slide (C-axis, AR 1000-1100 nm), tenfold smaller thermal lens", "15-808", "Edmund Optics", 0, 950.00, 950.00,
    "fetched (Edmund 15-808: Ø50.8 x 3.18 mm C-axis sapphire, BBAR 1000-1100 nm, $950; uncoated Ø50 x 1 mm 25-384 $457)",
    "https://www.edmundoptics.com/f/laser-grade-c-axis-sapphire-windows/39685/", "2026-11-22T06:05Z", "A2", "option (only if slides can be cleaned and reused)", "Cover slide",
    "Raises the 'clean enough' limit from ~0.03 % to ~0.3 % absorption (thermal_lens.md). n = 1.77: a 3.18 mm slide shifts focus 1.38 mm")
add("O12d", "chamber optics", "Cover slides for B3 builds, fused silica, Ø100 x 2 mm, λ/4, NIR II coat (Rabs <= 1.0 % at 800-1550 nm), 90 mm clear", "29-621",
    "Edmund Optics", 6, 605.00, 605.00, "fetched (Edmund US list price at 6-25, 2026-12-09; $755 at 1-5)",
    "https://www.edmundoptics.com/p/100mm-dia-2mm-thick-nir-ii-4-fused-silica-window/55539/", "2026-12-09", "A2",
    "add (2026-12-09: the drawer takes a Ø100 slide for B3's opening)", "Cover slide (Ø100 x 2 mm fused silica, NIR II coat, Edmund #29-621)",
    "The nearest stock part to the Ø100 opening; no 1064 nm laser-line Ø100 x 2 mm was found. Six, one per B3 build for about two weeks. Round-module "
    "builds keep the Ø50 slides (O12) in a 6061 adapter ring in the same drawer (not drawn). At $605 each, cleaning and reusing them (O12c's "
    "argument) matters more than for the Ø50s. 2.00 ±0.10 mm, 40-20 (D8: US page read; it was $600-750 estimated from the UK page)")
add("O13", "chamber optics", "Field-stop inserts, one per module (S25 / M50 and M50C / L75 / B3's 80 x 37 slot), sized from the measured chief-ray angle", "custom 6061, black anodized",
    "in-house", 4, 15, 40, "estimate", "", "", "F5", "change the drawn part (one fixed Ø36 stop)",
    "Field-stop aperture, M50 insert (Ø41): drawn in M50 builds 2026-11-25; S25 and L75 builds keep the Ø36 stop",
    "At k = 0.3-0.5 the Ø36 stop passes plates only to r 20-27 mm (L75 is 38.1). 2026-11-25 (optics.md §9.3): the M50 insert (Ø41, drawn) passes the M50 edge at any k in the drawn 0.33-0.63 with the 2.5 mm beam (Ø42 for a 3.2 mm beam); the L75 one helps only for k >~ 0.60 (the slide's Ø42.5 clear aperture is next): size it after k is measured; S25 keeps the Ø36 stop")
# ---------------------------------------------------------------- instruments
add("O14", "instrument", "Thermal power head on the plate (calibration fixture): 500 W continuous, water-cooled, Ø55 mm, H12 absorber (45 kW/cm2), 89 x 89 x 43 mm",
    "UP55M-500W-H12-D0", "Gentec-EO", 1, 1969.00, 1969.00, "fetched", "https://www.gentec-eo.com/products/up55m-500w-h12-d0", "2026-11-23T22:38Z",
    "T1", "replace UP55G-600F (it doesn't fit in the chamber)", "Calibration power head on the plate (Gentec-EO UP55M-500W-H12-D0 ...) + its stand",
    "Drawn on a stand on the plate with its aperture at z 95 (31 mm under the slide). With the drawn 2.5 mm collimator the beam there is 1.5 mm across: 57 kW/cm2 peak, 29 kW/cm2 over the 1/e2 area at 500 W against a 45 kW/cm2 rating, so measure through the train at 50 W (5.7 kW/cm2 peak) and ask Gentec before going higher. 1.5 L/min of water at <= 22 C through 1/8 NPT fittings for 1/4 in. tube: tap water through the open chamber door during calibration only. Price excludes shipping and import fees")
add("O14c", "instrument", "Alternative: fan-cooled 600 W head (no water), 120 x 120 x 135 mm, 2.75 kg", "UP55G-600F-HD-D0 (201878B)", "Gentec-EO", 0, 3033.00, 3033.00, "fetched",
    "https://www.gentec-eo.com/products/up55g-600f-hd-d0", "2026-11-23T22:37Z", "T1", "alternative (no place to mount it)", "not drawn",
    "Taller (135 mm) than the 120 mm chamber, so it can't sit on the plate; there is no room for it at the shutter's dump port in the folded beam line either. The fan-cooled 300 W UP55N-300F-H12-D0 (92 x 92 x 117 mm, $1,931) is also too tall with the gas knife at z 106")
add("O14a", "instrument", "USB interface for the power head", "U-LINK (203510)", "Gentec-EO", 1, 816.00, 816.00, "fetched", "https://www.gentec-eo.com/products/u-link-usb",
    "2026-11-22T05:51Z", "T1", "add", "not drawn", "INTEGRA (built-in USB) is a detector option, not priced")
add("O14b", "instrument", "Alternative head: Ophir FL600A-LP2-65 (600 W, fan, LP2 coating 11 kW/cm2 at 600 W) + Juno USB ($752) + fan supply 7E05029 ($52)", "7Z02779",
    "Ophir (MKS)", 0, 4106.00, 4106.00, "fetched (sum of three listed prices)", "https://www.ophiropt.com/en/f/fl600a-lp2-65-thermopile-sensor", "2026-11-22T05:46Z",
    "T1", "alternative", "-", "FL600A-BB-65 is $3,183 (7 kW/cm2 at 600 W)")
add("O15", "instrument", "Coaxial melt-pool photodiode, Si 350-1100 nm, switchable gain", "PDA36A2", "Thorlabs", 1, 400.01, 400.01, "repo (vendor-lookups.csv)",
    "https://www.thorlabs.com/item/PDA36A2", "2026-11-13T23:47Z", "T2", "keep", "Coaxial photodiode chain (... Thorlabs PDA36A2)", "Set the gain for >= 100 kHz bandwidth")
# 2026-11-25 (monitoring/optics.md): dropped. The NF1064-44 also blocks 520-720 nm (OD 4.2-4.6), which would cut the two-colour
# pair's 700 nm band; the FESH1000 (O17) after the dichroic is the shared 1070 nm blocker (OD 6.0 at 1070 nm). qty 0 keeps it out of the total.
add("O16", "instrument", "Notch filter for the photodiode, 1064 nm, 44 nm FWHM, OD > 6 (1070 nm inside the band)", "NF1064-44", "Thorlabs", 0, 635.55, 635.55,
    "fetched", "https://www.thorlabs.com/notch-filters?pn=NF1064-44", "2026-11-22T05:43Z", "T2", "drop (2026-11-25)", "Coaxial photodiode chain (SM1 tube ...)",
    "Dropped 2026-11-25 (monitoring/optics.md): it also blocks 520-720 nm, which cuts the two-colour pair's 700 nm band; O17 (FESH1000) is the shared blocker")
add("O17", "instrument", "Short-pass filter for the photodiode, 1000 nm edge (OD > 4, 1013-1500 nm)", "FESH1000", "Thorlabs", 1, 169.26, 169.26, "fetched",
    "https://www.thorlabs.com/hard-coated-edgepass-filters?pn=FESH1000", "2026-11-22T05:44Z", "T2", "add", "Coaxial photodiode chain (SM1 tube ...)", "")
add("O18", "instrument", "Photodiode lens and mounts (f ~ 30-50 mm achromat, SM1 tubes, 45 deg mirror mount)", "AC254-050-B + SM1 parts", "Thorlabs", 1, 150, 300,
    "estimate", "", "", "T2", "add", "Coaxial photodiode chain (SM1 tube ...)", "")
add("O19", "camera", "Layer camera, 12.3 MP IMX477, 1.55 um pixels, C/CS mount", "Adafruit 4561 (Raspberry Pi SC0261)", "Adafruit", 1, 55.00, 55.00, "fetched",
    "https://www.adafruit.com/product/4561", "2026-11-22T05:45Z", "M6", "price (was a $100-300 estimate)", "Layer camera (Pi HQ + C-mount lens)", "Out of stock at Adafruit and PiShop at fetch time")
# 2026-12-05 (the fold of PR 281 into PR 266): O20, O23 and O23b are qty 0. monitoring-bom.csv prices the parts that replace them
# (M3-01, M3-02, M0-03 + M0-14), and bom.csv counts those in T4, so counting these estimates in M6 as well would count them twice.
add("O20", "camera", "12 mm C-mount lens (26 um per pixel; all three plates fit the frame)", "TBD (12 mm C-mount, f/1.4-16)", "Arducam / reseller", 0, 30, 80,
    "estimate (Arducam pages not reached)", "", "", "M6", "superseded 2026-12-05 by monitoring-bom.csv M3-01 (Edmund 58-001, $397, in bom.csv T4)",
    "Layer camera (Pi HQ + C-mount lens)", "")
add("O20a", "camera", "16 mm C-mount lens, f/1.4-16 (19 um per pixel; S25 and M50 only)", "Adafruit 4562 (Raspberry Pi 16 mm telephoto)", "Adafruit", 0, 77.50, 77.50,
    "fetched", "https://www.adafruit.com/product/4562", "2026-11-22T05:45Z", "M6", "alternative", "Layer camera", "6 mm CS lens (Adafruit 4563) is $49.30: 54 um per pixel")
add("O21", "camera", "1070 nm blocking filter for the camera, Ø25 mm short-pass 950 nm (rejects 970-1500 nm), behind a plain window", "FESH0950", "Thorlabs", 1,
    169.26, 169.26, "fetched", "https://www.thorlabs.com/hard-coated-edgepass-filters?pn=FESH0950", "2026-11-22T05:44Z", "M6", "add (replaces the drawn 'blocking coating')",
    "Camera window (Ø1 in. x 3 mm fused silica; FESH0950 ...)", "")
add("O22", "camera", "Scheimpflug wedge, 2.2 deg, between lens and sensor", "custom (aluminium)", "in-house", 1, 10, 30, "estimate", "", "", "M6", "add", "not drawn", "")
add("O23", "camera", "LED bar outside the chamber, behind a new window low in the back wall left of the inlet plenum (x ~ -105, z ~ 25): 8-14 deg light across the recoater streaks (optics.md §9.2)",
    "TBD (12/24 V LED bar)", "TBD", 0, 20, 60, "estimate", "", "", "M6",
    "superseded 2026-12-05 by monitoring-bom.csv M3-02 (then the Machine Vision Direct LC300-WHI, $513; since 2026-12-09 the drawn white LED, estimate $150-450; in bom.csv T4); it replaces the in-chamber bar (2026-11-25)",
    "not drawn: the model's in-chamber bar is gone since 2026-12-09; the light behind the back-wall window is drawn and priced as monitoring-bom.csv M3-02 (decisions.md item 7)", "Outside: no feedthrough, no electronics, heat or outgassing in the argon. A 100 um step casts a 16-27 px shadow the camera sees (2-3 px from the lid as drawn); fused metal stays dark (layer_light.md)")
add("O23b", "camera", "Window for the back-wall light: KF40 viewport (Kodial; fused silica $280), or a Ø1 in. window bolted on like the camera's", "QF40-150-VP",
    "Kurt J. Lesker", 0, 180.00, 280.00, "fetched (by a research agent; QF40-150-VPQ fused silica $280, in stock)",
    "https://www.lesker.com/viewports/viewports-kf-flanged-kodial-glass.cfm", "2026-11-25", "M6",
    "superseded 2026-12-05 by monitoring-bom.csv M0-03 + M0-14 (the BW window and its clamp frame, $49.28-129.28, in bom.csv T4; drawn in cad/monitoring_parts.py)", "not drawn",
    "A KF40 flange (Ø55) at x -100 overlaps the inlet plenum's flange (x +/-78): put it at x <= -106, or use a Ø1 in. window. If the LSO wants the wall to stay a 1070 nm barrier, use a 950 nm short-pass glass (FESH0950 class)")
add("O24", "calibration", "Black-anodized 6061 coupons for scan-field grids and Z-scan burns (one sheet, cut)", "TBD (McMaster anodized sheet)", "McMaster-Carr", 1, 40, 120,
    "estimate", "", "", "T3 (new)", "add", "-", "Read the grids with a 2400 dpi flatbed scanner or a measuring microscope")
add("O25", "calibration", "Glass dot-grid distortion target, 50 x 50 mm, 1.0 mm pitch (layer-camera calibration)", "57-983", "Edmund Optics", 1, 670.00, 670.00, "fetched",
    "https://www.edmundoptics.com/f/fixed-frequency-grid-distortion-targets/13033/", "2026-11-22T05:48Z", "T3 (new)", "add (optional: a laser-marked coupon read on a flatbed does most of it)", "-",
    "Reflective white-ivory version 59-211 is $955")
add("O26", "calibration", "IR detector card (alignment at low power)", "VRC2", "Thorlabs", 1, 100.63, 100.63, "fetched", "https://www.thorlabs.com/laser-viewing-cards?pn=VRC2",
    "2026-11-22T06:03Z", "T3 (new)", "add", "-", "Absorbs 400-640 nm and 800-1700 nm (needs visible charging), so it shows 1070 nm. VRC4 is discontinued; VRC5 (700-1400 nm) is $157.02")
add("O27", "calibration", "Camera beam profiler (350-1100 nm, 20 um-7 mm) + Ø2 in. UVFS beam sampler (BSF20-C, $155.15)", "BC207VIS/M + BSF20-C", "Thorlabs", 0,
    5558.40, 5558.40, "fetched", "https://www.thorlabs.com/cmos-camera-beam-profilers?pn=BC207VIS/M", "2026-11-22T05:49Z", "T3 (new)", "optional",
    "-", "Measures the collimated beam's D and M2; profiling the 75 um focus at 500 W needs a focus monitor (PRIMES, Ophir BeamWatch AM): borrow")
add("O28", "safety", "Laser-safety eyewear", "LG1", "Thorlabs", 2, 217.47, 217.47, "fetched", "https://www.thorlabs.com/certified-laser-safety-glasses?pn=LG1", "2026-11-22T06:02Z", "S6", "keep: OD 7+ at 950-1080 nm confirmed", "-", "EN 207 D LB6 at 950-1080 nm: survives 100 W/cm2 for 10 s. The collimated 500 W beam is 2.5-6 kW/cm2, so the eyewear is for diffuse light and low-power alignment only")
add("O29", "safety", "Guard viewing panel", "LW1P1/M", "Thorlabs", 1, 411.95, 411.95, "fetched", "https://www.thorlabs.com/certified-laser-safety-panels?pn=LW1P1/M", "2026-11-22T06:02Z", "S5", "keep: OD 7+ at 1060-1100 nm confirmed (EN 207 D AB4, 3.2 mm acrylic)",
    "OD 7+ viewing window (1070 nm, polycarbonate)", "Never in a direct or specular path (safety.md)")
add("O30", "safety", "Free-space isolator, 500 W, random polarisation, 1070 nm", "TBD", "TBD (quote)", 0, "", "", "quote", "", "", "L1", "only if IPG's back-reflection limit is too low",
    "-", "Specialist part; Edison r5: add only if IPG and the scanner integrator approve its thermal load")


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def main():
    with open(ROOT / "optics-bom.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        for r in R:
            w.writerow(r)
    lo = hi = 0.0
    lines = {}
    unpriced = []
    for r in R:
        q = float(r["qty"] or 0)
        a, b = num(r["unit_low_usd"]), num(r["unit_high_usd"])
        if not q:
            continue                       # alternatives and optional rows (qty 0) are not in the total
        if a is None and b is None:
            unpriced.append(r["id"])
            continue
        a = a if a is not None else b
        b = b if b is not None else a
        lo += q * a
        hi += q * b
        lines.setdefault(r["bom_line"], [0.0, 0.0])
        lines[r["bom_line"]][0] += q * a
        lines[r["bom_line"]][1] += q * b
    L = ["# Optics BOM totals (`analysis/optics/optics_bom.py`)", "",
         f"{len(R)} rows; priced rows with qty > 0 total **${lo:,.0f}–{hi:,.0f}** (the laser, L1, excluded). Unpriced: {', '.join(unpriced) or 'none'}.", "",
         "| bom.csv line | low (USD) | high (USD) |", "|---|---|---|"] + [f"| {k} | {v[0]:,.2f} | {v[1]:,.2f} |" for k, v in sorted(lines.items())]
    (OUT / "optics_bom.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
