# CuDED-1: bought parts and layout for the CAD (issue 469)

Written 2026-12-16 for the parallel CadQuery worker (`custom-ded/cad/`), from the design worker (`custom-ded/design/`).
**v2, 21:52 UTC** (v1 21:25: v2 widens the laser envelope to cover every 1 kW candidate, adds the power-meter head, the buck-boost transformer and the 60-plate heat exchanger; the layout is unchanged). Each dimension is graded as in the LPBF's `FIDELITY.md` files: **B** = maker's datasheet (link),
**D** = envelope estimate (labeled "estimate"; replace when a datasheet is found). Check `architecture.md` and
`bom.csv` in this folder for later changes; this file is updated in place when a dimension changes.

## 0. Layout decisions the CAD should follow (and why)

Coordinates: origin at the front-left corner of the frame on the floor, **X to the right, Y to the back, Z up**, mm.

| Decision | Value | Why |
|---|---|---|
| Frame footprint | **1000 W x 850 D mm**, main frame **1600 mm** tall, plus a bolt-on Z tower/hood to about 2000 mm | 850 mm passes a 36 in. (914 mm) door sideways; the hood comes off so the frame passes an 80 in. door on a dolly (estimate: CB 154 door sizes are not recorded) |
| Lower bay | floor to Z = 800 mm: laser source, electrical cabinet, gas panel, cooling skid on a drip tray | heavy and wet parts low; the chamber floor at a working height |
| Inert chamber (inside dims) | **850 W x 750 D x 600 H mm = 0.38 m3**, floor at **Z = 850** (steel plate), walls 3 mm steel sheet on the frame, gasketed | holds the 300 x 300 mm XY travel with a 250 mm table; 0.38 m3 matches the provisional ~0.4 m3 |
| Motion | **bed moves in X and Y** inside the chamber (stacked ballscrew modules under bellows covers); **head moves in Z only, driven from outside**: the Z module sits on the chamber roof at the back, and the head passes through a Ø250 mm opening in the roof inside a **fabric bellows** (200 mm stroke) | keeps the Z drive, fiber, QBH and hoses out of the powder and argon, and the chamber 600 mm tall instead of ~1000 mm (a straight head with its fiber bend does not fit inside a 600 mm chamber) |
| Head position | fixed in XY at the chamber center (X = 500, Y = 425 at the frame), pointing straight down | the bed brings each point under it |
| Substrate top | about 242 mm above the chamber floor (Z = 1092 in frame coordinates) | XY stack 180 + heater stack 62 (below) |
| Nozzle tip | lowest Z = substrate top + 12 mm stand-off; Z stroke 200 mm | 200 mm build height |
| Door | front, side-hinged (hinge on the left), opening 750 W x 500 H mm, one 1070 nm laser-safety window and two glove ports in it | Class 1 with door interlocks; glove ports optional |
| Gas | Ar diffuser inlet low on the back wall (perforated plate, full width, 100 mm tall); outlet high on the right wall through a 1 in. port to the HEPA housing | flow purge sweeps from bottom-back to top-side |

## 1. Bought parts

| # | Part (pick, alternates) | Outline W x D x H (or Ø x L), mm | Mass, kg | Mounting / connections | Grade, source |
|---|---|---|---|---|---|
| P1 | **Fiber laser, 1 kW CW, 1080 nm, QBH** (Raycus RFL-C1000 expected; MAX, IPG YLR-1000, nLIGHT AFX-1000 alternatives) | **envelope 485 W x 760 D x 240 H** covering: Raycus single-module family 485 x 727 x 172 (W x D x H, with handle, under 55 kg); RECI FSC 1000 483 x 754 x 147, under 55 kg; nLIGHT AFX 445 x 677 x 177; IPG YLR 448 mm wide 19 in. box, under 50 kg; Raycus RFL-C 750 W 485 x 663 x 237 | 55 | lies flat on a shelf in the lower bay, front panel to the front; rear: water in/out (10 mm OD tube), AC inlet, DB25 control, RS-232; 10 m armored fiber (min bend radius 200 mm, estimate) | **B**: [Raycus RFL-C3000S page](https://en.raycuslaser.com/products/3000w-single-module-cw-fiber-laser.html); [RECI FSC via Fortune Laser](https://www.fortunelaser.com/laser-source-for-laser-cutting-welding-machine-product/); [nLIGHT AFX sheet](https://www.nlight.net/s/nLIGHT_AFX_Series_Product_Sheet.pdf); [IPG YLR data sheet](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf); [Raycus RFL-C guide, table 4](https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf). The 1 kW Raycus's own sheet was not read |
| P2 | **QBH connector** on the fiber end | Ø32 x 110 (estimate) plus a Ø12 armored cable | 0.5 | plugs into the head's QBH receiver; two interlock pins; its own water (6 mm OD tube, 0.5 L/min, under 2 bar) | D (estimate); water rule B: Raycus guide p. 18 |
| P3 | **Coaxial powder cladding head**, straight type: QBH receiver, collimator f 100, focus lens f 200-300, protective window drawer, 4-jet nozzle | body about **90 x 90 mm square**, **420 mm** long from QBH receiver top to nozzle tip; nozzle tip Ø40 tapering to Ø16 over the last 60 mm | 4 (estimate) | clamps to the Z carriage with a side bracket (two M6 rows, estimate); on its side: 4 powder inlets (6 mm hose barbs) about 120 mm above the tip, nozzle water in/out (6 mm), shield/center gas (6 mm), collimator water (6 mm) | D (estimate) until a datasheet is read |
| P4 | **Z axis**: ballscrew linear module, 200 mm stroke, 10 mm lead, closed-loop NEMA 23 with a 24 V brake | 120 W x 90 H profile x **480 L** (estimate) | 6 | bolted vertically to a steel column plate on the chamber roof, behind the head; carriage carries a 300 mm arm to the head | D (estimate) |
| P5 | **XY cross table**: two ballscrew modules, 300 mm stroke each, 5 or 10 mm lead, closed-loop NEMA 23, table top 250 x 250 mm | lower (Y) module **710 L** x 120 W x 80 H along Y; upper (X) module 710 L x 120 W x 80 H along X on the lower carriage; stack height 180 including a 20 mm base plate | 25 | base plate bolted to the chamber floor; bellows covers on both screws; motor cables leave through a gland in the floor | D (estimate) |
| P6 | **Substrate heater stack** (made + bought): 25 mm calcium-silicate or mica insulation, 200 x 200 x 25 mm steel heater plate with 6 x 250 W cartridge heaters (Ø12.7 x 150), type-K thermocouple, 150 x 150 x 12 mm substrate clamped with 4 toe clamps | 250 x 250 x 62 | 12 | bolted to the X carriage's table top on 4 ceramic standoffs | D (estimate) |
| P7 | **Powder feeders x 2** (room for 4): disc feeders with about 0.5-1 L hoppers, Ar carrier | each **300 x 400 x 550** H (estimate) | 20 each | stand on a shelf on the right side of the frame, outside the chamber at Z = 1450-2000; 6 mm powder hoses to a Y mixer, then into the bellows to the head | D (estimate); PMLabs publishes no dimensions |
| P8 | **Fabric bellows**, round, ID 220 / OD 300, 200 mm stroke (compressed 60, extended 260) | Ø300 x 60-260 | 1 | lower flange bolted to the roof ring (Ø250 opening); upper flange to the head's Z bracket; all hoses and cables run inside it | D (estimate) |
| P9 | **Laser-safety window**, 1070 nm, OD 7+, about 300 x 200 x 6 mm in a steel frame | 300 x 200 x 6 | 1 | in the door, gasketed frame with 8 M5 screws | D (estimate) |
| P10 | **Glove ports** x 2, 8 in. (Ø200) with butyl gloves | flange Ø260 x 40 | 1 each | bolt through the door below the window | D (estimate) |
| P11 | **Door interlock switches** x 2 (tongue type, Omron D4NS class) | 30 x 30 x 95 each | 0.1 | on the frame at the door's latch side | B class (Omron D4NS family), D position |
| P12 | **Electrical cabinet** (PC, Mesa card, drives, PSUs, safety relay, contactor) | 600 W x 200 D x 600 H (estimate) | 25 | inside the lower bay's left side, door to the front | D (estimate) |
| P13 | **Gas panel**: Ar regulator, 4 flow controllers or rotameters, 3 solenoids | 400 x 120 x 400 (estimate) | 5 | on the right side panel of the lower bay | D (estimate) |
| P14 | **Cooling skid** (from the LPBF's #411 design): brazed-plate HX, pump, 5 gal reservoir, filter, flow switches | 600 x 400 x 450 on a 24 x 36 in. drip tray | 35 wet | lower bay floor, back right | B for the HX (see P20), D for the rest |
| P15 | **HEPA exhaust housing** on the chamber outlet, then building exhaust | 250 x 250 x 350 (estimate) | 6 | back of the frame, upper right; 1 in. hose from the chamber outlet | D (estimate) |
| P16 | **O2 analyzer** (ppm, in argon) and sample pump | 200 x 150 x 100 panel box (estimate) | 2 | front right of the frame at eye height; 1/8 in. sample line from mid-height on the chamber's back wall | D (estimate) |
| P17 | **Ar cylinders**, size 300 (Ø235 x 1400) on a wall rack, outside the frame | Ø235 x 1400 | 60 full | not on the machine | B (common US size-300 cylinder) |
| P18 | **Power-meter head** (water-cooled, 1-1.5 kW) for power checks | Ø100 x 70 (estimate) | 2 | on a bracket at the XY table's front-left corner, top 10 mm below the substrate top; the bed brings it under the nozzle; 3 L/min water | D (estimate) |
| P19 | **Buck-boost transformer** 208 -> 230 V, 1.5 kVA (only with a Raycus laser on 208 V) | 200 x 150 x 250 (estimate) | 15 | lower bay, beside the electrical cabinet | D (estimate) |
| P20 | **Brazed-plate heat exchanger**, Duda B3-12A, 60 plates (part of P14) | 199 x 85 mm outline; pack about 150 thick (40-plate HX1240 is 199 x 85 x 107 in Duda's table; plus 2.2 mm per added plate, estimate); four 3/4 in. male NPT ports on one face | 4 | on the cooling skid, ports up, insulated | B for the 40-plate outline (Duda's table, as used by the LPBF CAD `desktop-lpbf/fast-track/cad/ft_cooling.py` on PR 417), D for the 60-plate thickness |

## 2. Made parts (design intent; the design worker will cost them)

- M1 frame: 40 x 40 mm steel square tube, 3 mm wall (or 40 x 40 T-slot), 1000 x 850 x 1600.
- M2 chamber: 3 mm steel sheet walls on the frame, 10 mm steel floor plate, 6 mm steel roof plate with the Ø250 bellows ring, all seams welded or gasketed (silicone), front door 3 mm steel on a 25 x 25 tube frame with a compression gasket.
- M3 Z tower: 10 mm steel plate column 200 W x 500 H on the roof at the back, gusseted; a 300 mm cantilever arm (25 mm aluminum or steel) from the Z carriage to the head clamp.
- M4 hood: 1.5 mm sheet cover over the Z tower and head top, bolt-on, 500 W x 600 D x 500 H, with a cable/fiber exit at the back.
- M5 floor tray: removable 2 mm stainless tray on the chamber floor to catch overspray.
- M6 gas diffuser: perforated plate (3 mm holes, 30 % open, estimate) 800 x 100 mm over a plenum on the back wall.
