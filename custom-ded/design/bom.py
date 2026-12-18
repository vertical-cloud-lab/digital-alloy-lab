"""CuDED-1 bill of materials -> bom.csv and out/bom-totals.md (issue 469).

Run:  python custom-ded/design/bom.py      (standard library only, < 1 s)

Columns of bom.csv: the requested ones (line ... notes), then ext_low_usd and ext_high_usd, the line's cost in the
cheapest and the dearest credible version (a different part where the note says so). The expected total is the sum of
ext_price_usd. Prices: "list" = maker's own page, "listing" = a reseller or marketplace page (eBay, Digi-Key, LabX,
Cloudray ...), "estimate" = not read (basis in the note). Live reads were made 2026-12-16 from the runner or, for eBay,
Digi-Key, Thorlabs, LabX and Cloudray, through the lab Pi's tunnel (BYU network). Rows marked "read by PR 294" or
"read by PR 417" reuse the desktop LPBF's reads (branch claude/desktop-lpbf-fast-track) with their dates.
Facility work (Facilities' own jobs) is listed but kept out of the machine total, as the LPBF studies did.
"""
import csv
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
T = "2026-12-16T"
EB = "https://www.ebay.com/itm/"

# (subsystem, item, vendor, part_number, qty, unit_usd, price_type, url, read_utc, lead_time, notes, ext_low, ext_high)
R = [
    # ---------------- Laser ----------------
    ("Laser", "CW fiber laser, 1 kW, 1080 nm, QBH, 50 um core, water-cooled, 230 VAC",
     "Raycus (eBay listing, ships from China)", "RFL-C1000", 1, 4450.00, "listing", EB + "365783905821", T + "21:24Z",
     "2-4 weeks from China (estimate)",
     "$4,050 or best offer + $400 delivery, new. Low: MAX MFSC-1000 new, $2,900 + $200 (eBay 365806241736, same "
     "read). High: a new Western 1 kW laser with stated back-reflection protection (nLIGHT AFX-1000 or IPG YLR-1000), "
     "quote only: estimate $20,000 (used YLR-1000 asks $5,600-9,990 on eBay today). Raycus wants 230 V +/-10 %: on "
     "208 V add the buck-boost transformer (line C08)", 3100.00, 20000.00),
    ("Laser", "Import duty and brokerage allowance for a PRC-made laser", "(customs broker)", "", 1, 1100.00,
     "estimate", "", "", "", "25 % of the delivered laser price (estimate; tariff on HTS 9013.20 not checked). Low: "
     "seller ships duty paid", 0.00, 2200.00),
    ("Laser", "Laser power meter for 1-1.5 kW (water-cooled thermal head + display)", "Ophir or Thorlabs class", "",
     1, 3500.00, "estimate", "", "", "2-6 weeks (estimate)",
     "No price read: the search budget was spent, eBay's home page returned 403 through the lab Pi at 21:55Z, and "
     "Cloudray's power-meter search (read 21:56Z) lists only a 0-60 W meter at $1,099. Low: a handheld calorimetric "
     "puck meter rated 2 kW ($300, estimate). Doubles as the beam dump for power checks (cooling.md)", 300.00, 5000.00),
    ("Laser", "Protective windows (cover slides) for the head, pack of 20", "head maker", "to suit H01", 1, 300.00,
     "estimate", "", "", "with the head", "consumable; spatter from Cu alloys pits them", 200.00, 600.00),
    # ---------------- Head and powder ----------------
    ("Head and powder", "Coaxial powder cladding head: QBH receiver, collimator f 100, focus f 200-300, protective "
     "window drawer, 4-jet copper nozzle, water-cooled, about 4 kg", "Chinese maker (Alibaba / Made-in-China)", "",
     1, 4500.00, "estimate", "", "", "3-6 weeks (estimate)",
     "No price could be read: Made-in-China (403) and Alibaba (empty) blocked the runner and no eBay listing matched. "
     "Estimate from recalled 2024-25 listings ($2,500-8,000). High: Western head (Precitec YC52, Fraunhofer ILT COAX, "
     "Laser Mechanisms FiberWELD with coaxial nozzle), quote only: estimate $30,000", 2500.00, 30000.00),
    ("Head and powder", "Spare copper nozzle tips", "head maker", "to suit H01", 3, 150.00, "estimate", "", "",
     "with the head", "", 300.00, 1500.00),
    ("Head and powder", "Disc powder feeder, single hopper (0.5-1 L), Ar carrier, 0-10 V speed input",
     "Chinese maker (Alibaba / Made-in-China)", "", 2, 2500.00, "estimate", "", "", "3-6 weeks (estimate)",
     "Not read (pages blocked); estimate from recalled listings. Low: two lab-built stepper disc feeders "
     "(line H05, $500 each). High: Powder Motion Labs X3E (200/500 mL hopper, 0.01-15 g/min, 24 VDC; "
     "powdermotionlabs.com, quote only): estimate $12,000 each", 1000.00, 24000.00),
    ("Head and powder", "Powder splitter (1 to 4) and Y mixer before the nozzle", "head maker", "", 1, 200.00,
     "estimate", "", "", "with the head", "", 100.00, 400.00),
    ("Head and powder", "Lab-built small-lot feeder (development unit for the 0.5 kg atomizer lots): 5 kg load cell, "
     "NAU7802 amplifier, NEMA 17, driver, machined disc, 150 mL hopper, sealed housing",
     "SparkFun / Adafruit / Pololu + BYU shop", "TAL220B + 4538 + 2267", 1, 450.00, "estimate",
     "https://www.sparkfun.com/load-cell-5kg-straight-bar-tal220b.html", T + "21:22Z", "1-2 weeks",
     "Bought parts read live: load cell $15.50 (SparkFun), NAU7802 $5.95 (Adafruit 4538), NEMA 17 $35.12 "
     "(Pololu 2267, out of stock); the rest (driver, stock, seals, fittings) is an estimate", 300.00, 800.00),
    ("Head and powder", "Antistatic powder hose, 6 mm, 20 m, with push-in fittings and bulkheads", "", "", 1, 120.00,
     "estimate", "", "", "days", "", 80.00, 250.00),
    # ---------------- Motion ----------------
    ("Motion", "Ball-screw linear module, 300 mm stroke, 1610 screw, enclosed (X and Y of the cross table)",
     "Chinese maker (FUYU FSL120 class)", "", 2, 350.00, "estimate", "https://www.fuyumotion.com/", "",
     "2-4 weeks (estimate)", "FUYU shows no prices; estimate for a module rated for the 25 kg moving load. High: "
     "Zaber LRQ XY, from $6,713 list at short travel (zaber.com, read 2026-12-16T21:24Z): estimate $9,000 at 300 mm",
     400.00, 9000.00),
    ("Motion", "Ball-screw linear module, 200 mm stroke (Z, carries the head from outside the chamber)",
     "Chinese maker (FUYU class)", "", 1, 300.00, "estimate", "", "", "2-4 weeks (estimate)",
     "High: Zaber LSQ family from $1,845 list (zaber.com, read 21:22Z): estimate $2,500", 200.00, 2500.00),
    ("Motion", "Closed-loop stepper kit, NEMA 23 (2-3 N m) with driver; Z motor with 24 V brake",
     "StepperOnline", "CL57T kit", 3, 120.00, "estimate", "https://www.omc-stepperonline.com/closed-loop-stepper-kits",
     "", "1-2 weeks", "Blocked (403); estimate. High: Teknic ClearPath SDSK, from $199 (teknic.com, read 21:26Z); "
     "about $300 each in NEMA 23 (estimate)", 330.00, 900.00),
    ("Motion", "48 VDC 350 W supply for the drives", "Mean Well", "LRS-350-48", 1, 60.00, "estimate", "", "",
     "days", "Digi-Key does not list it (tunnel read 21:34Z)", 45.00, 90.00),
    ("Motion", "Bellows covers for the three screws, limit/home switches x 6, drag chain and motor cables", "", "",
     1, 360.00, "estimate", "", "", "days", "", 250.00, 600.00),
    # ---------------- Controls ----------------
    ("Controls", "LinuxCNC Ethernet step/dir + I/O card with isolated 0-10 V output (laser power command)",
     "Mesa Electronics", "7I96S", 1, 149.00, "list",
     "http://store.mesanet.com/index.php?route=product/product&path=83_85&product_id=374", T + "21:22Z", "days",
     "11 isolated inputs, 6 outputs; a second card or smart-serial I/O adds the rest of the I/O list", 149.00, 219.00),
    ("Controls", "Smart-serial I/O expansion for the remaining inputs and outputs", "Mesa Electronics", "7I84U class",
     1, 150.00, "estimate", "", "", "days", "", 100.00, 250.00),
    ("Controls", "PC for LinuxCNC (x86 mini PC, N100 class)", "various", "", 1, 250.00, "estimate", "", "", "days",
     "Low: Raspberry Pi 5 8 GB, $200 (Adafruit 5813, read 21:24Z)", 200.00, 600.00),
    ("Controls", "PWM-to-0-10 V converters for feeder and MFC set points", "generic", "", 4, 10.00, "estimate", "",
     "", "days", "", 40.00, 80.00),
    ("Controls", "24 VDC 240 W DIN-rail supply", "Mean Well", "NDR-240-24", 1, 50.00, "estimate",
     "https://www.trcelectronics.com/View/Mean-Well/NDR-240-24.shtml", "", "days", "TRC returned 429", 40.00, 80.00),
    ("Controls", "Electrical cabinet 600 x 600 x 200 mm with backplane", "", "", 1, 350.00, "estimate", "", "",
     "1-2 weeks", "", 200.00, 600.00),
    ("Controls", "Lockable main disconnect, branch breakers, laser contactor, line filter, DIN rail, terminals, "
     "glands, wire (lump)", "", "", 1, 750.00, "estimate", "", "", "days", "", 500.00, 1200.00),
    ("Controls", "Buck-boost transformer 208 -> 230 V, 1.5 kVA (needed only for a Raycus laser on 208 V)",
     "Acme / Hammond class", "", 1, 350.00, "estimate", "", "", "days",
     "Raycus asks for 230 VAC +/-10 % (RFL-C guide 2.6); 208 V sits 0.5 % above its floor. Not needed on the "
     "atomizer transformer's 231 V or with an IPG laser (200-240 V)", 0.00, 500.00),
    ("Controls", "Process camera (side view of the melt pool), USB, with ND/bandpass filter", "", "", 1, 200.00,
     "estimate", "", "", "days", "a coaxial camera port on the head is a later option", 100.00, 1500.00),
    # ---------------- Safety ----------------
    ("Safety", "Safety relay, dual channel (laser-enable chain; second unit for e-stop and drive power)", "Omron",
     "G9SE-201", 2, 275.29, "listing", "https://www.digikey.com/en/products/result?keywords=G9SE-201",
     T + "21:29Z", "215 in stock", "Digi-Key, read through the lab Pi's tunnel", 500.00, 900.00),
    ("Safety", "Door interlock switch, tongue type, 2 NC + 1 NO, slow action", "Omron", "D4NS-2CF", 2, 96.91,
     "listing", "https://www.digikey.com/en/products/result?keywords=D4NS-2CF", T + "21:33Z", "in stock",
     "two switches on the door, one per channel", 150.00, 400.00),
    ("Safety", "Emergency stop, 40 mm mushroom, twist release", "Schneider Electric", "XB5AS8442", 2, 91.51,
     "listing", "https://www.digikey.com/en/products/result?keywords=XB5AS8442", T + "21:33Z", "in stock",
     "Low: AutomationDirect GCX1131, $17.50 (automationdirect.com/pn/GCX1131, read 21:34Z)", 35.00, 250.00),
    ("Safety", "Key switch (laser key) and 'laser on' indicators", "", "", 1, 80.00, "estimate", "", "", "days", "",
     40.00, 150.00),
    ("Safety", "Illuminated 'laser in use' sign at the CB 154 strip doors", "Lasermet", "Slim Jim LED sign", 1,
     301.35, "listing", "https://www.lasermet.com/laser-safety-products/slim-jim-led-sign/", T + "21:33Z", "",
     "GBP 231.81 at an assumed 1.30 USD/GBP; low: a 24 V LED beacon (estimate)", 50.00, 400.00),
    ("Safety", "Laser-safety viewing window, OD 8+ at 1064-1075 nm, gold polycarbonate, about 8 x 12 in",
     "Laser Safety Industries", "P5P21", 1, 500.00, "listing", "https://lasersafety.com/product/p5p21-window/",
     T + "21:24Z", "", "Listed $109-2,499 by size; the 8 x 12 in price is an estimate inside that range. Low: P1L23 "
     "acrylic, OD 7+ at 1070 nm, from $109", 150.00, 1200.00),
    ("Safety", "Laser safety eyewear, OD 7+ at 1070 nm (first light, service)", "Thorlabs", "LG1", 3, 217.47,
     "list", "https://www.thorlabs.com/thorproduct.cfm?partnumber=LG1", T + "21:28Z",
     "3-4 weeks (out of stock locally)", "Low: Laser Safety Industries P5L15, $199 a pair (read 21:24Z)", 597.00,
     1304.82),
    ("Safety", "Room O2 deficiency monitor with relay (closes the argon supply) and horn/strobe", "Macurco via Kele",
     "OX-6", 1, 703.50, "listing", "", "2026-11-27", "days",
     "$553.50 read by PR 294 (parts.csv G6) + $150 horn/strobe (estimate). High: PureAire 99016, $2,255 maker's "
     "price (read 21:32Z). CB 154 may already have one (EHS asked)", 553.50, 2255.00),
    ("Safety", "Class D extinguisher, sodium chloride, 30 lb", "Amerex (WebstaurantStore)", "B570", 1, 849.00,
     "listing", "https://www.webstaurantstore.com/amerex-b570-30-lb-class-d-sodium-chlo.html", T + "21:28Z", "",
     "NAB powder carries Al; CB 154 may already have one (then $0)", 0.00, 849.00),
    ("Safety", "Glove ports x 2 (8 in. rings) with butyl gloves (optional)", "Global Lab Supply + estimate", "GB08",
     1, 500.00, "listing", "https://www.globallabsupply.com/butadyl-drybox-gloves-8-cuff-port/GB08", T + "21:33Z",
     "", "gloves $199.95-259.90 a pair; two port rings $150 each (estimate)", 0.00, 800.00),
    ("Safety", "Chamber overpressure relief (10-20 mbar) and exhaust check valve", "", "", 1, 130.00, "estimate", "",
     "", "days", "the chamber is not a pressure vessel", 80.00, 250.00),
    # ---------------- Return monitor (issue 514: analysis/back-reflection/README.md, "The return monitor") ----------
    ("Return monitor", "Return photodiode: InGaAs PIN, 1 mm, TO-18, about 0.6 A/W "
     "at 1,080 nm, in the head's camera port behind the filters (the coaxial-head CAD child's boss holds it). Now",
     "Hamamatsu", "G12180-010A", 1, 93.22, "listing", "https://www.findchips.com/search/G12180-010A",
     "2026-12-17T10:50Z", "weeks",
     "Newark $80.40-93.22, none in stock there (findchips.com's listing; Digi-Key's API was out of its day's quota). "
     "Low: Newark's low end; high: an amplified Si detector, PDA100A2 (Thorlabs, $439.90 read 09:21Z through the lab "
     "Pi's tunnel, https://www.thorlabs.com/item/PDA100A2)", 80.40, 439.90),
    ("Return monitor", "Longpass filter, 1,000 nm cut-on, 25 mm: passes 1,080 nm, blocks the process light. Now",
     "Thorlabs", "FELH1000", 1, 169.26, "list", "https://www.thorlabs.com/item/FELH1000", "2026-12-17T09:21Z",
     "available", "read through the lab Pi's tunnel", 169.26, 169.26),
    ("Return monitor", "Absorptive ND filter OD 2.0, 25 mm, NIR-coated: fitted only if the head's splitter leaks "
     "more than about 1 % at 1,080 nm. Now", "Thorlabs", "NE20B", 1, 43.55, "list", "https://www.thorlabs.com/item/NE20B",
     "2026-12-17T09:21Z", "available", "read through the lab Pi's tunnel; the OD is set from the head's real "
     "splitter leak at commissioning", 0.00, 87.10),
    ("Return monitor", "Ground-glass diffuser, 25 mm, 600 grit (makes the reading independent of where the return "
     "lands). Now", "Thorlabs", "DG10-600", 1, 18.95, "list", "https://www.thorlabs.com/item/DG10-600",
     "2026-12-17T09:22Z", "available", "read through the lab Pi's tunnel", 18.95, 18.95),
    ("Return monitor", "C-mount to SM1 adapter and an SM1 lens tube for the filter stack. Now", "Thorlabs",
     "SM1A9 + SM1L10", 1, 39.37, "list", "https://www.thorlabs.com/item/SM1A9", "2026-12-17T09:22Z", "available",
     "SM1A9 $22.88 + SM1L10 $16.49 (https://www.thorlabs.com/item/SM1L10, 09:21Z), read through the lab Pi's "
     "tunnel", 39.37, 60.00),
    ("Return monitor", "Trip board: photodiode amplifier, two comparator levels against set fractions of the "
     "laser's own 0-8 V output-power signal (50 % through a 10 ms filter for the core, 10 % through a 500 ms filter for the "
     "fiber end, the power signal filtered the same way; a probe check), latch, outputs to the laser's MOD and EN inputs, a relay contact in safety relay 1's chain. Now", "BYU-built (parts from Mouser)", "see analysis/back-reflection/trip_board.csv", 1, 164.37,
     "listing", "https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/main/custom-ded/analysis/"
     "back-reflection/trip_board.csv", "2026-12-18T06:09Z", "days",
     "21 lines in analysis/back-reflection/trip_board.csv: $110.37 of parts read from Mouser's API (OPA2376 TIA, "
     "LM339 comparators, 74HC4066 hold and preset switch, an OPA4376 buffer and gain, LM393 probe comparator, 74HC74 latch, 74HCT08 MOD gate, AQY212EH on EN, G6K-2F relay, trimmers, 24-to-5 V "
     "regulator, terminals, DB25, BNC and a 3 m RG58 cable, reset button, Bud DMB-4772 DIN-rail box) and $54 "
     "estimated (bare PCB, passives). Digi-Key's API rejected its client ID on 2026-12-18. Low: a 1.5 m cable and a "
     "plain button (estimate); high: a respin or a bought limit-alarm module (estimate)", 120.00, 400.00),
    ("Return monitor", "Bimetal thermostats, normally closed (open on rise), about 60 C, TO-220, one M3 screw each, "
     "on the QBH receiver and the nozzle holder, in the laser-enable chain. Now", "Sensata (Airpax)", "67L060", 2,
     8.68, "listing", "https://www.mouser.com/en/ProductDetail/AIRPAX/67L060", "2026-12-18T01:44Z", "days",
     "Mouser $8.68 each, 197 in stock (Mouser's API); Newark $8.29-9.68, 1,112 in stock (findchips.com's listing, "
     "2026-12-17). They catch slow heating the photodiode cannot "
     "see: on the CL100-class head a pool dish can put 850 W into the nozzle holder's bore at 10 deg, 700 W at 15 deg "
     "(analysis/back-reflection). Set point at commissioning, 20-30 K above each part's running temperature (the "
     "67L series comes in other set points; estimate). High: screw-on disc types with leads (estimate)", 16.58,
     80.00),
    ("Return monitor", "Monitor cube for a head without a camera port: 45 deg uncoated fused-silica plate between the "
     "collimator and focus modules, with a port for the same detector. Later", "", "", 1, 0.00, "estimate", "", "",
     "weeks", "only if the head bought has no camera port; 0 in the expected total (estimate $300-800)", 0.00,
     800.00),
    # ---------------- Enclosure and chamber (made parts: material and outside work) ----------------
    ("Enclosure (made)", "Frame: 40 x 40 x 3 mm steel square tube, about 30 m, cut and welded at BYU", "steel supplier",
     "", 1, 500.00, "estimate", "", "", "days", "about $5 per ft (estimate)", 350.00, 900.00),
    ("Enclosure (made)", "Chamber walls, door and lower-bay skins: 14 ga (2 mm) and 11 ga (3 mm) steel sheet, about "
     "9 m2", "Speedy Metals class", "", 1, 1300.00, "estimate",
     "https://www.speedymetals.com/pc-2682-8244-00747-cold-rolled-steel-sheet.aspx", T + "21:33Z", "days",
     "14 ga cold-rolled read at $25.78 per 12 x 24 in ($12.89 per sq ft) in small cuts; full sheets cost less "
     "(estimate)", 800.00, 2000.00),
    ("Enclosure (made)", "Chamber floor plate 10 mm and roof plate 6 mm (with the bellows ring), steel", "", "", 1,
     350.00, "estimate", "", "", "days", "", 250.00, 600.00),
    ("Enclosure (made)", "Outsourced laser cutting and bending (if the BYU shop can't)", "SendCutSend / OSH Cut class",
     "", 1, 1500.00, "estimate", "", "", "1-2 weeks", "Low: all cut and welded in the BYU shop ($0 of purchases)",
     0.00, 6000.00),
    ("Enclosure (made)", "Z tower plates, head bracket and arm (steel and aluminum plate), machined at BYU", "", "", 1,
     300.00, "estimate", "", "", "days", "", 200.00, 800.00),
    ("Enclosure (made)", "Fabric bellows, round, ID 220 / OD 300 mm, 200 mm stroke, silicone-coated glass fabric",
     "bellows maker", "", 1, 350.00, "estimate", "", "", "2-4 weeks (estimate)", "made to order", 150.00, 900.00),
    ("Enclosure (made)", "Door: hinges, latches, silicone sponge gasket (10 m), window frame", "", "", 1, 250.00,
     "estimate", "", "", "days", "", 150.00, 450.00),
    ("Enclosure (made)", "Bulkhead feedthroughs (gas, water, powder, electrical)", "", "", 1, 400.00, "estimate", "",
     "", "days", "", 250.00, 700.00),
    ("Enclosure (made)", "Gas diffuser plate and plenum, stainless floor tray, paint, levelers", "", "", 1, 350.00,
     "estimate", "", "", "days", "", 200.00, 600.00),
    ("Enclosure (made)", "Fasteners and consumables (screws, rivnuts, sealant, adhesive, ties, labels) (lump)", "", "",
     1, 400.00, "estimate", "", "", "days", "", 250.00, 700.00),
    # ---------------- Substrate heater ----------------
    ("Heater", "Cartridge heaters, 1/2 x 6 in., 250 W, 240 V", "generic", "", 6, 15.00, "estimate", "", "", "days",
     "High: Watlow FIREROD, about $70 each (estimate)", 72.00, 420.00),
    ("Heater", "PID controller, SSR, heat sink, two type-K thermocouples (one for an independent over-temperature "
     "trip)", "Auber Instruments", "SYL-2352 + SRDA40-LD + TC-K6 + WRNK-191", 1, 110.47, "list",
     "https://www.auberins.com/index.php?main_page=product_info&cPath=1&products_id=3", T + "21:20Z", "days",
     "$45.98 + $17.45 + $7.55 + $19.49 read live; heat sink $20 (estimate)", 110.47, 360.00),
    ("Heater", "Heater plate 200 x 200 x 25 mm steel, insulation board, water-cooled base plate (material)", "", "",
     1, 280.00, "estimate", "", "", "days", "", 180.00, 500.00),
    # ---------------- Gas ----------------
    ("Gas", "Two-stage argon regulator, CGA 580, high flow (purge up to 200 L/min)", "Harris / Victor class", "", 1,
     350.00, "estimate", "https://store.cyberweld.com/collections/gas-regulators", "", "days", "Cyberweld 429",
     250.00, 600.00),
    ("Gas", "Purge rotameter, 40-400 SCFH air scale, with needle valve", "Dwyer", "RMC-104 class", 1, 150.00,
     "estimate", "", "", "days", "", 74.00, 300.00),
    ("Gas", "Mass flow controllers: 2 x 0-10 L/min (carrier), 1 x 0-30 L/min (shield/center gas)", "Chinese thermal MFC",
     "", 3, 450.00, "estimate", "", "", "2-3 weeks", "Low: Dakota 6A0111BV-AB rotameters, $74 list each "
     "(dakotainstruments.com, read 21:29Z). High: Alicat MCR class, $2,425 'regular price' read by PR 294 "
     "(parts.csv G1c, 2026-12-11)", 222.00, 7275.00),
    ("Gas", "Solenoid valves, 24 VDC, NC (main argon, purge, carrier, shield)", "ASCO 8262 class", "", 4, 159.00,
     "listing", "", "2026-11-27", "days", "$159 a valve read by PR 294 (parts.csv G7). Low: generic $30 each", 120.00,
     700.00),
    ("Gas", "Chamber O2 analyzer, ppm range in argon", "Chinese maker", "", 1, 1200.00, "estimate", "", "",
     "2-4 weeks", "Low: used Alpha Omega Series 3000, $650 + $27.65 (eBay, read by PR 294 2026-12-11). High: "
     "Cambridge Sensotec Rapidox 2100 (quote only): estimate $4,000", 677.65, 4000.00),
    ("Gas", "O2 sample pump and lines", "", "", 1, 150.00, "estimate", "", "", "days",
     "may be unnecessary: the chamber runs a few pascals over the room", 0.00, 800.00),
    ("Gas", "Exhaust HEPA housing and element", "McMaster-Carr", "5169K72 + 9179K14", 1, 205.30, "listing",
     "https://www.mcmaster.com/5169K72/", "2026-11-17", "days",
     "read by PR 294 (parts.csv G4); McMaster blocked this run's tunnel read (bot check)", 156.57, 300.00),
    ("Gas", "Two-cylinder argon manifold with pigtails", "", "", 1, 600.00, "estimate", "", "", "days", "", 400.00,
     1500.00),
    ("Gas", "Gas tubing and fittings (6 mm PU/PTFE carrier lines, 3/8 in. purge line, push-in fittings)", "", "", 1,
     250.00, "estimate", "", "", "days", "", 150.00, 400.00),
    # ---------------- Cooling (building chilled water; parts from the LPBF's #411 loop) ----------------
    ("Cooling", "Brazed-plate heat exchanger, B3-12A, 60 plates, 3/4 in. NPT", "Duda Energy", "B3-12A 60 plate", 1,
     150.00, "estimate", "https://www.dudadiesel.com/choose_item.php?id=HX1240", "2026-12-12", "days",
     "40-plate HX1240 read at $108.96 by PR 417; 60 plates scaled (estimate); Duda blocked the runner today",
     110.00, 300.00),
    ("Cooling", "Rotary-vane pump 330 gph (20 L/min) on a 1/3 hp dual-voltage motor, bypass and relief valves",
     "Procon / Marathon", "115B330F31XX class", 1, 600.00, "estimate",
     "https://www.freshwatersystems.com/collections/procon", "2026-12-12", "days",
     "PR 417 read the 190 gph pump at $218.99 and its 1/4 hp motor at $155.99; bigger pump, 230 V motor, bypass "
     "($91.75) and relief ($90) scaled (estimate)", 450.00, 800.00),
    ("Cooling", "Building-side control valve (Cv 1.9 class) with 24 V 0-10 V actuator, PID controller and Pt100",
     "Belimo + AutomationDirect", "B211 + CQB24-SR-R + SL4848-LR", 1, 467.00, "listing",
     "https://voomisupply.com/products/belimo-cqb24-sr-r", "2026-12-12", "days",
     "read by PR 417: valve $73.35 (B209), actuator $205.59, SOLO $143, Pt100 $45 (estimate)", 400.00, 700.00),
    ("Cooling", "Building side: Y-strainer, NC 24 V solenoid, globe valve, rotameter, check valve, 10 ball valves",
     "Watts, Burkert, Dwyer, Wright", "", 1, 486.00, "listing", "https://tameson.com/products/267215-solenoid-valve-"
     "2-2-way-1-2-inch-brass-nbr-0-10-bar-24v-dc", "2026-12-12", "solenoid made to order (weeks)",
     "PR 417's lines W12-W17 ($48.95 + $204.05 + $30 + $95.15 + $20 + $87.50)", 450.00, 600.00),
    ("Cooling", "Loop side: 5 gal reservoir, level switch, 5 um filter, DI side-stream cartridge, 3 flow switches, "
     "4 needle valves, 3 rotameters, 2 gauges, QBH-branch regulator (under 2 bar)", "Peabody, Madison, Gems, Dwyer",
     "", 1, 1230.00, "listing", "https://spill911.com/products/peabody-engineering-01-30353", "2026-12-12", "days",
     "PR 417's W18-W25 scaled to three flow switches and a DI cartridge (Raycus asks DI water for the QBH); regulator "
     "$60 (estimate)", 1000.00, 1500.00),
    ("Cooling", "Leak and safety: drip tray, leak detector, force-guided relay (cooling string), dew-point sensor",
     "UltraTech, Dwyer, Omron, Sensirion", "", 1, 234.00, "listing", "https://www.usplastic.com/catalog/item.aspx?itemid=37174",
     "2026-12-12", "days", "PR 417's W26-W29", 200.00, 350.00),
    ("Cooling", "Lines, insulation, hoses, fittings, inhibitor, distilled water, skid board", "", "", 1, 750.00,
     "listing", "https://processhose.com/", "2026-12-12", "days",
     "PR 417's W30-W36 (PEX $150 and fittings $250 are estimates)", 600.00, 1000.00),
    # ---------------- First month: gas, powders, substrates ----------------
    ("First month", "Argon, size-300 cylinder refills (about 9.5 m3 each), welding grade 99.996 %, with rental",
     "local welding supply", "AR 300", 10, 160.00, "estimate", "https://www.airgas.com/product/Gases/Argon/p/AR%20UHP300",
     "", "days", "About 10 cylinders a month at 10 four-hour build days (gas_budget.py). Airgas price needs a login; "
     "estimate $90-160 a fill plus $5-15 rental. High: UHP at $300", 900.00, 3600.00),
    ("First month", "Gas-atomized CuNi 90/10, CuNi 70/30 and NAB powders, 45-150 um, 5 kg each", "powder maker", "",
     15, 80.00, "estimate", "https://www.ospreyatomiqs.com/", "", "2-6 weeks",
     "No public price found; estimate $45-120/kg. Atomizer lots cost argon and time, not purchases", 750.00, 1800.00),
    ("First month", "316L powder for first light and shakedown, 5 kg", "powder maker", "", 5, 40.00, "estimate", "",
     "", "days", "", 150.00, 300.00),
    ("First month", "Elemental powders for in-situ alloying (Cu, Ni, Al, Fe, Mn; 1-2 kg each)", "powder supplier",
     "", 1, 300.00, "estimate", "", "", "1-3 weeks", "Al and Mn powders are combustible: NFPA 484 handling",
     150.00, 600.00),
    ("First month", "Substrates: 316 stainless plate 1/4 x 12 x 12 in. (cut to 6 x 6 in.)", "Speedy Metals", "2597",
     2, 135.04, "listing", "https://www.speedymetals.com/pc-2597-8264-14-316-stainless-steel-hot-r.aspx",
     T + "21:27Z", "days", "", 270.08, 270.08),
    ("First month", "Substrate: aluminum bronze C954 flat bar 1/2 x 6 x 12 in. (closest stock to NAB found)",
     "Speedy Metals", "54f.5x6", 1, 430.01, "listing",
     "https://www.speedymetals.com/pc-1962-8381-12-x-6-ca-954-aluminum-bronz.aspx", T + "21:31Z", "days", "",
     430.01, 430.01),
    ("First month", "Substrate: CuNi 90/10 plate about 1/4 x 6 x 12 in.", "marine metals supplier", "", 1, 300.00,
     "estimate", "", "", "1-2 weeks", "no public price found; C110 copper 1/4 x 12 x 12 in. is $727.68 "
     "(Speedy Metals, read 21:27Z)", 200.00, 730.00),
    ("First month", "Shop consumables: sectioning and grinding discs, nitrile gloves, P100 cartridges", "", "", 1,
     300.00, "estimate", "", "", "days", "", 150.00, 500.00),
    # ---------------- Facility work (apart) ----------------
    ("Facility (apart)", "Chilled-water tie-in at the atomizer's branch (tee, ball valves, insulated PEX to the skid)",
     "BYU Facilities", "", 1, 1250.00, "estimate", "", "", "unknown",
     "$500-2,000 allowance, as the LPBF's cooling study (TIE_IN_USD)", 500.00, 2000.00),
    ("Facility (apart)", "New 208 V 40 A two-pole circuit with lockable disconnect (scenario b'), or a panel on the "
     "atomizer transformer (scenario c)", "BYU Facilities", "", 1, 2500.00, "estimate", "", "", "unknown",
     "low: a new 30 A circuit from panel 1PA (LPBF allowance $500-2,000 for a circuit); high: a small panel on the "
     "30 kVA transformer's secondary with feeder and interlock to the atomizer (estimate)", 1000.00, 8000.00),
    ("Facility (apart)", "Duct from the machine's HEPA exhaust to the building exhaust", "BYU Facilities", "", 1,
     1500.00, "estimate", "", "", "unknown", "the LPBF Pareto study lists 'the exhaust run' as an estimated facility "
     "line", 500.00, 3000.00),
]

FIELDS = ["line", "subsystem", "item", "vendor", "part_number", "qty", "unit_price_usd", "ext_price_usd",
          "price_type", "url", "read_utc", "lead_time", "notes", "ext_low_usd", "ext_high_usd"]
PREFIX = OrderedDict([("Laser", "L"), ("Head and powder", "H"), ("Motion", "M"), ("Controls", "C"), ("Safety", "S"),
                      ("Return monitor", "R"), ("Enclosure (made)", "E"), ("Heater", "T"), ("Gas", "G"), ("Cooling", "W"),
                      ("First month", "P"), ("Facility (apart)", "F")])


def build():
    rows, count = [], {}
    for sub, item, ven, pn, q, unit, pt, url, read, lead, notes, lo, hi in R:
        count[sub] = count.get(sub, 0) + 1
        ext = round(q * unit, 2)
        rows.append(dict(line=f"{PREFIX[sub]}{count[sub]:02d}", subsystem=sub, item=item, vendor=ven, part_number=pn,
                         qty=q, unit_price_usd=f"{unit:.2f}", ext_price_usd=f"{ext:.2f}", price_type=pt, url=url,
                         read_utc=read, lead_time=lead, notes=notes, ext_low_usd=f"{lo:.2f}",
                         ext_high_usd=f"{hi:.2f}"))
    return rows


def r500(x):
    return int(round(x / 500.0)) * 500


def run():
    rows = build()
    with (HERE / "bom.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    tot = OrderedDict()
    for r in rows:
        t = tot.setdefault(r["subsystem"], [0.0, 0.0, 0.0, 0])
        t[0] += float(r["ext_low_usd"]); t[1] += float(r["ext_price_usd"]); t[2] += float(r["ext_high_usd"]); t[3] += 1
    mach = [sum(v[i] for k, v in tot.items() if k != "Facility (apart)") for i in range(3)]
    fac = tot["Facility (apart)"][:3]
    cont = [0.10 * m for m in mach]
    # an estimate line with a partial read (one component priced live) counts as an estimate only
    priced = [r for r in rows if r["price_type"] != "estimate"]
    live = sum(1 for r in priced if r["read_utc"].startswith(("2026-12-16", "2026-12-17")))
    reused = sum(1 for r in priced if r["read_utc"] and not r["read_utc"].startswith(("2026-12-16", "2026-12-17")))
    est = sum(1 for r in rows if r["price_type"] == "estimate")
    L = ["# CuDED-1 BOM totals (generated by `bom.py` from `bom.csv`; do not edit by hand)\n",
         f"{len(rows)} lines: {live} read live on 2026-12-16 or 17, {reused} reused from the desktop LPBF's reads "
         f"(2026-11-17 to 2026-12-12), {est} estimates. Low and high take each line's cheapest and dearest credible "
         "version independently, so they bound the total rather than describe one machine.\n",
         "| Subsystem | Lines | Low, $ | Expected, $ | High, $ |", "|---|---|---|---|---|"]
    for k, v in tot.items():
        L.append(f"| {k} | {v[3]} | {v[0]:,.0f} | {v[1]:,.0f} | {v[2]:,.0f} |")
    L.append(f"| **Machine, first month included** | | **{mach[0]:,.0f}** | **{mach[1]:,.0f}** | **{mach[2]:,.0f}** |")
    L.append(f"| Contingency 10 % of the machine | | {cont[0]:,.0f} | {cont[1]:,.0f} | {cont[2]:,.0f} |")
    L.append(f"| **Machine with contingency** | | **{mach[0] + cont[0]:,.0f}** | **{mach[1] + cont[1]:,.0f}** | "
             f"**{mach[2] + cont[2]:,.0f}** |")
    L.append(f"| **With facility work** | | **{mach[0] + cont[0] + fac[0]:,.0f}** | **{mach[1] + cont[1] + fac[1]:,.0f}** | "
             f"**{mach[2] + cont[2] + fac[2]:,.0f}** |\n")
    L.append(f"Rounded to the nearest $500: machine with contingency **${r500(mach[0] + cont[0]):,} / "
             f"${r500(mach[1] + cont[1]):,} / ${r500(mach[2] + cont[2]):,}** (low / expected / high); with facility "
             f"work ${r500(mach[0] + cont[0] + fac[0]):,} / ${r500(mach[1] + cont[1] + fac[1]):,} / "
             f"${r500(mach[2] + cont[2] + fac[2]):,}. Labor (BYU shop and students) is not costed.\n")
    top = sorted(rows, key=lambda r: -float(r["ext_price_usd"]))[:8]
    L.append("Largest expected lines:\n")
    L.append("| Line | Item | Expected, $ | Type | Source |")
    L.append("|---|---|---|---|---|")
    for r in top:
        L.append(f"| {r['line']} | {r['item'][:70]} | {float(r['ext_price_usd']):,.0f} | {r['price_type']} | "
                 f"{r['url'] or '-'} |")
    OUT.mkdir(exist_ok=True)
    (OUT / "bom-totals.md").write_text("\n".join(L) + "\n")
    # the cost table in architecture.md (between the markers)
    names = {"Laser": "Laser (source, duty allowance, power meter, windows)",
             "Enclosure (made)": "Enclosure (made: material and outside work)",
             "First month": "First month (argon, powders, substrates)"}
    def usd(x):  # prose rule: amounts over $1,000 to the nearest $500 (exact sums stay in out/bom-totals.md)
        return f"${x:,.0f}" if x < 1000 else f"${r500(x):,}"

    A = ["| Subsystem | Low | Expected | High |", "|---|---|---|---|"]
    for k, v in tot.items():
        if k == "Facility (apart)":
            continue
        A.append(f"| {names.get(k, k)} | {usd(v[0])} | {usd(v[1])} | {usd(v[2])} |")
    A.append(f"| **Machine, first month included** | **{usd(mach[0])}** | **{usd(mach[1])}** | **{usd(mach[2])}** |")
    A.append(f"| **With 10 % contingency** | **{usd(mach[0] + cont[0])}** | **{usd(mach[1] + cont[1])}** | "
             f"**{usd(mach[2] + cont[2])}** |")
    A.append(f"| Facility work (apart) | {usd(fac[0])} | {usd(fac[1])} | {usd(fac[2])} |")
    A.append(f"| **With contingency and facility work** | **{usd(mach[0] + cont[0] + fac[0])}** | "
             f"**{usd(mach[1] + cont[1] + fac[1])}** | **{usd(mach[2] + cont[2] + fac[2])}** |")
    arch = HERE / "architecture.md"
    if arch.exists():
        t = arch.read_text()
        b, e = "<!-- BEGIN bom-totals -->", "<!-- END bom-totals -->"
        if b in t and e in t:
            t = t[:t.index(b) + len(b)] + "\n" + "\n".join(A) + "\n" + t[t.index(e):]
            arch.write_text(t)
    print("\n".join(L))


if __name__ == "__main__":
    run()
