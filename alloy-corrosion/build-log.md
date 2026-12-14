# Building and troubleshooting the corrosion setup: the log

Started 2026-11-16 for Ben's request on
[#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6929931012):
a PR of its own, [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264), for building the
copper corrosion setup on the CubXL and fixing what goes wrong.
The plan is in [`build-guide.md`](build-guide.md) and the parts are in
[`bom/README.md`](bom/README.md). This file records what actually happens: what arrived, what
printed, what fit, every bench measurement, and each problem with its fix.

**How to add to it.** Add a dated entry under [Log](#log), newest first: what was done, what was
measured (with units), and anything that didn't match the plan. Give a problem its own entry:
what happened, why, the fix, and which file changed. Put photos in `build-photos/` next to this
file, and keep people's faces and any screen showing a login out of them, since this repo is
public. Or comment on the PR with `@claude`, the result and a photo, and ask for it to be logged.

## Where things stand on 2026-12-14

**Nothing has been assembled or tested yet.** The H2D plate has printed, and most of it came out
well. The electrode caps, carriers, coupon tray and all seven lids went back on with a 0.2 mm nozzle
and supports on 2026-12-03. **The printer has trouble with the carrier's legs, so P02 is redrawn as v2**
(2026-12-07, log below). **Four v2 carriers printed on 2026-12-10,** legs up, with supports under the
flange; check their legs by hand (log below). **21 of the 22 ordered lines have arrived; only the
graphite rods (B22) are still to come.** The tubes (B36), the sodium sulfide (B39), the 1 µm diamond (B30)
and the seawater (B38) are in too (below, and log, 2026-12-11 and 2026-12-14). Keep the
sulfide in a fridge at 2–8 °C, and fill the Ossila reference with 3 M KCl before using it.
**The replacement reference (B19) came on 2026-12-14, bent again, with a 16 mm tip leg and a 6.7 mm
wire leg** (Ben). **Its cap, `electrode_cap_bent90`, is redrawn for those legs: print two** from
[`bom/h2d/bent-cap/`](bom/h2d/bent-cap/) (log, 2026-12-14, later). The first one, with a 9 mm tip leg
and a 16 mm wire leg, fits no cap. The coil goes on the carrier
with its bottom end twisted round its lead, so it can't stretch down (log, 2026-12-09, later). The stir modules are
byu-vcl#348's under-deck ones since 2026-12-01 ([`stirrers/README.md`](stirrers/README.md)).

### Orders

Ben's order list (`Items to Order.txt`, posted on
[#180](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6753391753))
has 21 lines, in ME orders 13669 (2026-11-09) and 13688 (2026-11-11, the magnets, approved by
Sterling that day). ME order 13760 (2026-11-20) added the reference electrode. Ben, please correct
this table if the ME orders differ from the list. **Arrived** is from Ben's photos of
[2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7394378040),
2026-12-09 ([1](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7566653037),
[2](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7566728711)) and
[2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7635880321) and
[2026-12-14](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7713837645),
copied to [`build-photos/`](build-photos/); tick a row when its parcel comes.

| ME order | Line | BOM | Item | Vendor | Qty | Arrived |
| --- | --- | --- | --- | --- | --- | --- |
| 13669 | 1 | B21 | Platinum wire, 0.25 mm, 0.2 m (PT543404) | Advent Research Materials | 1 | ✅ 2026-12-02. **Hard temper:** anneal it before winding (log, 2026-12-03) |
| 13669 | 2 | B20 | Master reference, fritted Ag/AgCl, 6 mm glass body | Ossila | 1 | ✅ by 2026-12-11, C2015B1, in an amber tube labelled "RE" and "PTFE". **It comes without its KCl: fill it with 3 M KCl before use.** Ossila's page describes a glass tube under a white cap, so the PTFE is probably the cap: check it goes through the bench cell cover's 6.5 mm hole (log, 2026-12-11) |
| 13669 | 3 | B01 | O-rings AS568-006, FDA brown FKM 75 | The O-Ring Store | 100 | ✅ by 2026-12-14, FDABV75006, "AS568-006 FDA 3A Sanitary Brown Viton FKM 75 Duro", 1/8 in ID × 1/4 in OD × 1/16 in CS, PO ME13669 |
| 13669 | 4 | B02 | O-rings AS568-008 | The O-Ring Store | 100 | ✅ by 2026-12-14, FDABV75008, the same brown FKM 75, 3/16 × 5/16 × 1/16 in |
| 13669 | 5 | B03 | O-rings AS568-010 | The O-Ring Store | 100 | ✅ by 2026-12-14, FDABV75010, the same brown FKM 75, 1/4 × 3/8 × 1/16 in |
| 13669 | 6 | B04 | O-rings AS568-013 | The O-Ring Store | 100 | ✅ by 2026-12-14, FDABV75013, the same brown FKM 75, 7/16 × 9/16 × 1/16 in |
| 13669 | 7 | B06 | Spring pins CPG-37-TH-TR | Digi-Key | 10 | ✅ by 2026-12-03, 10 on tape. Each looks to sit in a black sleeve (log, 2026-12-03) |
| 13669 | 8 | B11 | Copper foil tape 3M 1181, 1/4 in | Digi-Key | 1 | ✅ by 2026-12-03, 54 ft (18 yd) |
| 13669 | 9 | B26 | Resistor, 10 kΩ, 0.1 % (MFP-25BRD52-10K) | Digi-Key | 1 | ✅ by 2026-12-03 |
| 13669 | 10 | B26 | Film capacitor, 1 µF (ECQ-E1105KF) | Digi-Key | 1 | ✅ by 2026-12-03 |
| 13669 | 11 | B07 | Pogo pins P75-B1, 10-pack | Adafruit | 2 | ✅ by 2026-12-09, two bags of Adafruit 2430, "Needle Head" |
| 13669 | 12 | B15 | Wire-wrap wire, 30 AWG, 200 m | Adafruit | 1 | ✅ by 2026-12-09, Adafruit 1446, blue |
| 13669 | 13 | B16 | Silicone wire, 26 AWG, 25 ft | Adafruit | 1 | ✅ by 2026-12-09, Adafruit 2517 |
| 13669 | 14 | B17 | Shielded cable, Belden 9534 | ShowMeCables | 3 ft | ✅ by 2026-12-03, 3 ft, cut 2026-11-25 |
| 13669 | 15 | B22 | Graphite rod, 10 × 100 mm | ChemicalStore | 2 | |
| 13669 | 16 | B10 | O1 drill rod, 3 mm × 3 ft | McMaster-Carr | 1 | ✅ by 2026-12-11, 88625K62, "Tight-Tolerance Oil-Hardening O1 Tool Steel Rod, 3 mm Diameter, 3 Feet Long", line 2 of McMaster's order |
| 13669 | 17 | B14 | M3 × 8 socket head screws, 18-8 | McMaster-Carr | 1 pack | ✅ by 2026-12-09, 100, labelled M3X8 912-A2 (DIN 912 socket head, A2 is 18-8) |
| 13669 | 18 | B46 | PTFE rod, 3/4 in | McMaster-Carr | 1 | ✅ by 2026-12-09, 8546K15, 3/4 in × 1 ft |
| 13669 | 19 | B12 | Brass rod, 1/16 in × 12 in, 3-pack | Ace Hardware | 1 | ✅ by 2026-12-09, K&S 8162, 3 rods. **A second pack of 3 came by 2026-12-11** (Ben), so 6 rods in all; the 14 lid pins, 6 mm each, take about 90 mm of one |
| 13669 | 20 | B40 | CHEMets sulfide kit K-9510 | AquaPhoenix Scientific | 1 | ✅ by 2026-12-14 (Ben; no photo). Check that the box says K-9510 (0–1 and 1–10 ppm), not the high-range K-9520A, and note its expiry date. Store its activator, which is mostly hydrochloric acid, away from the sodium sulfide (log, 2026-12-14). Ben: from AquaPhoenix or Selectum (log, 2026-12-05)? |
| 13688 | 21 | B08 | Magnets, 4 × 2 mm N52, 250 | totalElement | 1 | ✅ (Ben, 2026-12-11): the magnets for the printed parts |
| 13760 | | B19 | Leak-free Ag/AgCl reference, custom, $235 plus $15 shipping (quoted 2026-11-19) | Innovative Instruments | 1 | ✅ by 2026-12-09. **The bent one, with the wrong legs:** labelled LF-2-22-BENT, 2 mm OD, 22 mm barrel. Tip leg 9 mm, wire leg 16 mm (Ben); we asked for 17.0 ± 0.5 and 6. **It fits no cap: ask the vendor** (below, and log, 2026-12-09, later). **Innovative Instruments shipped a replacement on 2026-12-10** (Ben, [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7599997557)). **The replacement came by 2026-12-14, bent again:** labelled *LF-2-22. BENT, 2 mm OD, 22 mm Barrel*, its red-capped tip leg now the long one. **Tip leg 16 mm, wire leg 6.7 mm** (Ben). `electrode_cap_bent90` is redrawn for it (log, 2026-12-14, later) |
| ? | | B36 | 0.5 mL Safe-Lock tubes, colorless, 500 | ? | 1 | ✅ by 2026-12-09, Eppendorf 022363611 ("natural"), lot P227810L, use by 2034-06-28. It was under "Not ordered yet" here: Ben, which order was it on? |
| ? | | B39 | Sodium sulfide nonahydrate, ACS ≥ 98.0 %, 100 g | Sigma-Aldrich | 1 | ✅ by 2026-12-11, 208043-100G, lot MKCZ7109: sulfide, as ordered (Ben's list says "sulfites"). **Its label says store at 2–8 °C,** and that it is sensitive to light and moisture: keep it in a fridge, away from acids (log, 2026-12-11). Ben, which order was it on? |
| ? | | B30 | DIAMAT 1 µm diamond suspension, water based | PACE Technologies | 1 | ✅ by 2026-12-11, lot G120726, with a spray trigger. Its part number and size are on the side the photo doesn't show (the BOM's WMA-1001 is 250 mL). Ben, which order was it on? |
| ? | | B38 | Substitute ocean water, ASTM D1141, without heavy metals, 4 L | ? | 1 | ✅ by 2026-12-14, Ricca 8363-1, lot 16111304, expires November 2027: the bottle protocol §3 asks for, with the bicarbonate and boric acid in its ingredient list (log, 2026-12-14). Ben, which vendor, order and price? |

**B19 is the bent one.** Its bag is labelled *LF-2-22-BENT, 2 mm OD, 22 mm Barrel*
([photo](build-photos/2026-12-09-b19-reference.jpg)), and the electrode in it is bent 90° with a bare
silver wire, no strain relief or pin. Every cap printed so far is `electrode_cap.stl`, for the straight
15.5 mm barrel, so none of them takes it. It needs
[`electrode_cap_bent90.stl`](copper/cad/electrode_cap_bent90.stl)
([`copper/cad/README.md`](copper/cad/README.md#a-bent-reference-the-vendors-lf-2-bent90-checked-2026-11-11)),
and that cap only works if the legs are as asked for:
- **the tip leg,** the one under the red cap, from the tip to the top of the other leg: **17.0 ± 0.5 mm.**
  The other leg seats on the slot's floor, so this length sets the tip 2.5–3.5 mm above the metal;
- **the other leg,** from the outside of the tip leg to where the silver wire leaves it: **6 mm**, and
  7 mm at most, the slot's length.

**Measure both before printing the cap** (a new row under [After the print](#after-the-print-build-guidemd-1)).
In Ben's second photo, scaled by the PTFE rod's 19.05 mm, the leg the wire leaves from looks about 17 mm
long, and only about 5 mm of the tip leg shows below the red cap. A 22 mm barrel fits 17 and 6 mm legs
either way round, so the legs may have been made the other way round. If the tip leg is only about 6 mm, the tip
would sit about 14 mm above the metal, well above the liquid's 5.2 mm, and the long leg would stick out
past the cap's 28 mm flange. Then ask Innovative Instruments before printing anything. This is read from
a photo through a bag, so only calipers can settle it.

**Measured, 2026-12-09:** the wire leg is **16 mm** and the tip leg **9 mm**, each to the other leg's outer
edge (Ben). In the bent cap, the tip would sit 11 mm above the metal, 5.8 mm above the liquid; with the
tip at 3.0 mm, the leg would run through the carrier's plug and 2.5 mm out of the cap's side
([`copper/cad/README.md`](copper/cad/README.md#the-reference-as-it-arrived-and-what-holds-the-coil-2026-12-09)).
**So ask Innovative Instruments for one made to the drawing** (log, 2026-12-09, later, has a message to send).
Ben did, and **Innovative Instruments shipped a replacement on 2026-12-10**
([#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7599997557)). Measure it when it comes, before printing a cap for it: the straight
15.5 mm barrel fits the caps already printed, and a bent one needs two `electrode_cap_bent90` and the legs above.

**The replacement came by 2026-12-14, and it is bent too** ([photo](build-photos/2026-12-14-b19-replacement.jpg),
[zoomed](build-photos/2026-12-14-b19-replacement-zoom.jpg)), with the same label. The red cap is on the long
leg this time, so the legs are the right way round. But in the photo the wire leg looks about 8–10 mm, longer
than the slot's 7 mm, so **measure both legs before printing its cap** (log, 2026-12-14).

**O-rings:** B01–B04 stay with The O-Ring Store's 100-packs. Filters4You's quote for its 10-packs
came to $157 on 2026-11-13, not the $23.96 its pages list.

### Not ordered yet

| BOM | Item | What's needed |
| --- | --- | --- |
| B45 | C95800 bar | A quote, with the mill cert |
| B43, B44 | C71500 and C70600 bars | Ben's question: does the lab already have Cu–Ni stock? |
| B41 | Trace-metal nitric acid, 500 mL | **From BYU Chem Stores**, $119.66 (Ben, 2026-11-16), against $193 shipped as hazmat |
| B34 | Filament | **In use:** the H2D's white Bambu PETG Basic, AMS slot A3 (2026-12-01). The plate takes **372 g** |

**On hand, so not ordered** (Ben, [2026-11-16](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6930927185)
and 2026-11-17: [the cloths](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6962338430)
and [the liquids](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6963040371)):

| BOM | Item | Where from |
| --- | --- | --- |
| B09 | Steel discs, 1 in | The capper's. The electrode cap's Ø25.4 × 0.5 mm recess is the one in PANDA-BEAR's `VialCap16mm.step`, so they fit. Measure the thickness (below) |
| B13, B18 | M3 heat-set inserts, JST-XH pairs | ME order 13518 (the stirrer order): the same ruthex M3 × 5.7 insert, for the same Ø4.0 mm holes |
| B47, B48 | #46 drill (2.06 mm), end mill for facing | BYU's Prototyping lab |
| B31, B33 | Polishing pads for the 1 µm diamond and the final polish | The lab's Mark V MCR12 micro rayon cloths, 12 in PSA, 10 a pack. Copper takes 6, one per alloy and abrasive (below) |
| H12, in place of B32 | 0.1 µm diamond suspension | The polishing lab. Copper's last step, on a second cloth. The lab's 1 µm alumina is the SOP's, for aluminium only |

### Printing

| What | File | Status |
| --- | --- | --- |
| Every part the lab doesn't have, 42 pieces with 14 clip-in deck keys, **in Bambu PETG Basic**, 15.2 h, 372 g, left nozzle, 70 °C textured PEI, pauses at 4.9 h (14 magnets) and 12.7 h (6 magnets) | [`bom/h2d/h2d-corrosion-all.gcode.3mf`](bom/h2d/h2d-corrosion-all.gcode.3mf) | **sent 2026-12-01 04:32 UTC, printing** ([`bom/h2d/print-2026-12-01/`](bom/h2d/print-2026-12-01/README.md)) |
| P02 v2, the electrode carrier: four, left nozzle. Without supports: 0.4 mm nozzle 25 min, 0.2 mm nozzle 37 min (log, 2026-12-07). With supports under the flange, 0.2 mm nozzle: 43 min | [`bom/h2d/carrier-v2/`](bom/h2d/carrier-v2/) | **printed 2026-12-10**, all four legs up, with supports ([`bom/h2d/print-2026-12-10b/`](bom/h2d/print-2026-12-10b/README.md)). Standing two on their legs failed: they came off the plate (log, 2026-12-10) |
| P01 for the bent reference (B19): `electrode_cap_bent90`, **redrawn 2026-12-14 for the replacement's 16 mm tip leg and 6.7 mm wire leg**, two. Left nozzle, tree supports: 0.2 mm nozzle 4 h 52 min, 16.1 g; 0.4 mm nozzle 2 h 31 min, 15.5 g | [`bom/h2d/bent-cap/`](bom/h2d/bent-cap/) ([`h2d-bent-cap-0.2.gcode.3mf`](bom/h2d/bent-cap/h2d-bent-cap-0.2.gcode.3mf), [`h2d-bent-cap-0.4.gcode.3mf`](bom/h2d/bent-cap/h2d-bent-cap-0.4.gcode.3mf)) | **ready to print** (log, 2026-12-14, later). The first B19 (9 and 16 mm legs) fits no cap |
| Tip rack 2, if the deck's second rack isn't a copy of rack 1 | [`bom/cad/tip_rack_1_20ul.step`](bom/cad/tip_rack_1_20ul.step) | not needed yet |

The H2D plate was re-sliced for the left nozzle on 2026-11-17, with the clip-in deck keys on
2026-11-30, and in PETG, with four keys under the tray and the cup block, on 2026-12-01 (log,
below). A single-filament
print goes on the left nozzle by default, and every nozzle a print uses must be 0.2 or 0.4 mm.
A `@claude-print` run reads the installed nozzles first. The file is sliced for a 0.4 mm
standard nozzle.

## Measurements to make

Fill in the **Measured** column and log the entry. Each one replaces an estimate in the design.

### Before the 15 h print

| Check | Expect | Measured |
| --- | --- | --- |
| A magnet (B08) in a Ø4.1 × 2.1 mm pocket | 4.00 × 2.00 ± 0.10 mm, slides in | |

### After the print ([`build-guide.md` §1](build-guide.md#1-print))

| Check | Expect | Measured |
| --- | --- | --- |
| Electrode cap over the lid's 16 mm boss | slides by hand with slight play (0.12 mm clearance) | |
| Deck key (P19, one dimple at the barb end) in a part's pocket | presses in by thumb, sits flat and stays in when the part is lifted: 0.05 mm a side, 0.047–0.050 in the sliced G-code. If it won't go in, a line-to-line key (no dimple there) with a drop of CA. **The keys are PETG now; Ben's tested ones were PLA,** so check the grip on more than one pocket | |
| A deck key alone in a deck slot | drops in without rocking (10.4 mm pill, about 0.1 mm of clearance), clips under the deck, comes out when pushed up from below. In PETG the latch clips with less force than the PLA keys did | |
| The tray and the cup block with all four keys clipped in | the back pair (deck y 270) drops into its slots at the same time as the front pair: the slot pitch is 45 mm, and the pockets are 45.00 mm apart in the model | |
| A lid's magnets after the print, on a steel disc, against a loose magnet from the bag | about the same pull. The PETG bed is 70 °C and the lids' magnets sit 3.6–5.6 mm above it for 10 h; N52 is the most heat-sensitive grade | |
| A CPG-37 pin (B06) off its tape: does the black sleeve come off? Then its free height above the flange | the bare pin: Ø2.00 flange, 2.20 mm free (datasheet). The cap's Ø2.1 counterbore is for the bare pin, not the Ø2.30 housing the datasheet lists | |
| B19, the bent reference: the tip leg (under the red cap), tip to the top of the other leg; the other leg, outside of the tip leg to where the wire leaves; the wire's diameter | 17.0 ± 0.5 mm; 6 mm (7 at most, the slot's length); 0.5 mm drawn. If the tip leg is the short one, stop and ask the vendor (log, 2026-12-09) | **tip leg 9 mm, wire leg 16 mm**, each to the other leg's outer edge (Ben, 2026-12-09). Fits no cap: ask the vendor |
| The replacement B19 (shipped 2026-12-10): straight or bent, then its barrel, or its two legs as in the row above | straight: 15.5 ± 0.5 mm including the top seal, no wider than 2.0 mm anywhere; it fits the caps already printed. Bent: a 17.0 ± 0.5 mm tip leg and a 6 mm wire leg, in two `electrode_cap_bent90` | **bent**, by its label (2026-12-14). **Tip leg 16 mm, wire leg 6.7 mm** (Ben, 2026-12-14): the wire leg fits the slot; the tip leg is 1 mm short, so `electrode_cap_bent90` is redrawn with its seat 1 mm lower (log, 2026-12-14, later). The wire's diameter: still to measure |
| B19 fitted in `electrode_cap_bent90`, its leg pressed onto the seat: the tip below the skirt's underside, by a caliper's depth rod | 3.0 mm (2.5–3.5), which puts the tip 3.0 mm above the metal and 2.2 mm under the liquid. Less than 2.5: the tip leg is under 15.5 mm, so post it, and the seat is redrawn lower (build guide §2, step 5) | |
| The master reference (B20, Ossila C2015B1): its body's diameter and length below the cap, then through the bench cell cover's 6.5 mm hole | Ø6 glass, 72 mm below a 25 mm cap, in Ossila's drawing; slides through and hangs from its cap. Its tube's label says PTFE: if the body is wider than 6.4 mm, drill the hole out | |
| Carrier into the cap | presses in and stays | |
| P02 v2: its legs, and a coil wound on the 5.0 mm mandrel slid up between them | all three legs whole and straight to their tips; the coil slides in (Ø5.6 between the legs, coil OD about 5.5), sits level on all three 45° seats when pushed up, and stays there with its lead taut. With the cap assembled, the bottom turn is level with the legs' ends; if it hangs below them, the lead has slipped (build guide §2, step 4, since 2026-12-09) | |
| Tube fit strip | the 8.2 mm hole holds a real 0.5 mL tube by its rim | |
| O-ring in the lid's counterbore | loose (OD 6.46 mm in Ø7.30): set it on the coupon first | |
| Brass rod (B12) in the lid's pin holes | 1.588 mm in 1.6 mm holes | |
| -006 O-ring cross-section, three rings | 1.70–1.85 mm | |
| A steel disc (B09, the capper's) in the cap's Ø25.4 × 0.5 recess; its thickness | drops in, as on a vial cap; 1.0 mm assumed (a 0.5 mm disc still lifts the cap, with a margin of 2.3) | |
| Facing the counterbore ceiling with the end mill (B48), only if it's rough | 0.05 mm off at most | |

### Polishing the first piece of each alloy ([`copper/protocol.md` §1](copper/protocol.md#1-specimen))

| Check | Expect | Measured |
| --- | --- | --- |
| The lab's 0.1 µm diamond | a suspension, not the SOP's 0.1 µm film; enough for a few mL a piece | |
| Unused Mark V MCR12 cloths in the pack | 6 for copper: C71500, C95800 and C70600, one for the 1 µm and one for the 0.1 µm diamond | |
| 1 µm diamond (B30) on a cloth, after the SiC papers | SiC scratches gone in about 2 min (PACE's copper procedure) | |
| Ultrasonic clean, then the 0.1 µm diamond on a second cloth, in 1 min runs | 1 µm scratches gone in a few minutes (SOP Step 7); on NAB, no pulled-out κ | |

### Bench tests ([`build-guide.md` §3](build-guide.md#3-bench-tests-before-the-cap-goes-on-the-deck))

| # | Test | Estimate | Measured |
| --- | --- | --- | --- |
| 1 | Force to lift the cap off a lid; electromagnet pull on the real disc at 0–0.4 mm | 2.4 N; 22.8 N at contact | |
| 2 | Water lost from a filled, capped well over 2 h | 1.6 µL/h | |
| 3 | Spring force of the cap's pins at 0.93 mm stroke; contact resistance on the foil pads | 30 gf each | |
| 4 | Wetted area under the squeezed O-ring on a polished coupon | 0.101–0.126 cm² | |
| 5 | Face-seal leak check on each alloy's finish | no leak | |
| 6 | Whether the capper's IR beam sees the electrode cap; the decap height that touches the disc | to be found | |

### On the deck ([`build-guide.md` §4–5](build-guide.md#4-on-the-deck))

| Check | Expect | Measured |
| --- | --- | --- |
| Slot grid from two jogged slot centres | X = 12.45 + 25n, Y = 43.13 + 45m ([`bom/tip-rack-1.md`](bom/tip-rack-1.md)) | |
| Decap height on the electrode cap's disc | within ±0.15 mm of the top of the disc (z 44 planned) | |
| Upward pull on the tray and cup block when the cap lifts | 1.0–1.7 N; tape them down until the keys alone are shown to hold them | |
| Each key's top against its part, the day after fitting | still tight. The latch pulls each key down about 5 N on a 10 mm deck. If one has crept, a drop of gel CA in the pocket | |
| Dummy cell (10 kΩ, 1 µF) at the end of the bus, steppers energised | noise low enough to trust nanoamps | |
| EZstat-Pro checks C1–C6 | [byu-vcl PR #291 runbook §7](https://github.com/vertical-cloud-lab/byu-vcl/blob/9280485/potentiostat/ezstat-pro/README.md#7-corrosion-checks-for-the-alloy-work) | |
| Two tube blanks on the first night: B36 tubes straight from the bag, not acid-leached, each with 300 µL of DI water and step 12's 20 µL of 1 M acid, open in the rack all night | Cu, Ni, Fe and Mn below the ICP-MS limit (Eppendorf's values give under 0.05 ng of Cu a tube). If so, skip the pre-leach in [`copper/protocol.md` §6](copper/protocol.md#6-icp-ms-the-sample-and-its-blanks) | |
| The deck's front slot row, at y 0, for under-deck stirrer A, and nothing under the deck's front edge | slots there ([`stirrers/README.md`](stirrers/README.md#what-the-new-module-changes)). Without them the column holds three | |
| A tipped pipette jogged slowly at travel height over a capped stirred vial | about 34 mm of gap in the model (16 mm over the holder's caps). If so, drop the staging move ([`stirrers/BUILD.md` §8](stirrers/BUILD.md#8-the-rules-every-protocol-follows)) | |
| Each under-deck stirrer from rest at 300 rpm, three times in a row, and again after a decap and recap | starts every time; the first module started hands-off once in nine on 2026-11-24 | |

## Problems found before building

Found by drawing every part at its vendor's size, or by later checks. Each is already fixed in
the files named; check it on the real part.

| # | Problem | Fix | Where |
| --- | --- | --- | --- |
| 1 | The O-ring in the first well lid seals on a 0.2 mm printed ledge: about 200 MPa, four times PETG's yield | Print the v2 lid (0.6 mm ceiling, about 24 MPa) | [`bom/README.md`](bom/README.md#read-this-before-printing) |
| 2 | The cap's CPG-37 pins (B06) would bottom out in a 1.3 mm hole and hold the cap 1 mm off the lid | From below: Ø2.1 counterbore 1.57 mm deep, then Ø1.6 × 1.1 mm for the tail | [`build-guide.md` §2](build-guide.md#the-electrode-cap-p01-and-p02); B06's CSV note fixed on this PR |
| 3 | The P75-B1 pins (B07) are 16 mm long, not 11 mm | Tray 2 mm taller, coupon face at z 22; the bench cell stands on 15 mm feet | [`bom/deck-keys.md`](bom/deck-keys.md) |
| 4 | A slice of 1 in bar doesn't fit the 20.6 mm pocket | Mill four flats 20 mm across, or turn it to Ø20 | [`build-animation/parts-check.md`](build-animation/parts-check.md) |
| 5 | The sulfide kit needs 25 mL; a deck stock is 20 mL | Test the bottle each vial is filled from | same |
| 6 | Nothing sets the bench cell's graphite rod depth | Hang it on a collar | same |
| 7 | Keys locate a part but don't hold it; the cap's magnets pull the tray and cup block up 1.0–1.7 N | Thin double-sided tape under those two | [`bom/deck-keys.md`](bom/deck-keys.md) |
| 8 | The slot grid is 1.87 mm in front of the first estimate | Keyed parts land 1.87 mm forward of their planned y; teach every position | [`bom/tip-rack-1.md`](bom/tip-rack-1.md) |
| 9 | The cap seats at 0° or 180°, and 180° swaps the reference and counter pads | Mark an index; the OCP check at cap-on catches a backwards cap | [`build-guide.md` §2](build-guide.md#the-electrode-cap-p01-and-p02) |
| 10 | A tube lid standing at 90° reaches z 50, above the capper's path | Open every tube lid fully, over the rack's edge | [`build-guide.md` §4](build-guide.md#4-on-the-deck) |
| 11 | The Pt wire is hard temper (its label says so too, 2026-12-03) | Anneal it before winding the coil | [`build-guide.md` §2](build-guide.md#the-electrode-cap-p01-and-p02), [`build-animation/parts-check.md`](build-animation/parts-check.md) |
| 12 | Dissolved copper may plate onto the counter during the anodic hold, so ICP-MS would read low | Compare on the bench; nobody has measured it | [Edison c2-01](copper-ded-edison/batch2/c2-01-graphite-counter-in-well.md) |

Still open in the design: one well per lid (no offset lid drawn), and the copper well simulation
not rerun for the v2 lid's neck.

## Log

### 2026-12-14, later: B19's legs measured, and its cap redrawn to fit

**Ben measured the replacement B19** ([#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264)):
the reference end is **16 mm** and the end the silver wire leaves from is **6.7 mm**, each to the other
leg's outer edge, as asked. Ben asked for a cap he can print for it.

| Leg | `electrode_cap_bent90` of 2026-11-11 wanted | Measured | In that cap |
| --- | --- | --- | --- |
| Tip leg, tip to the wire leg's outer edge | 17.0 ± 0.5 mm | **16 mm** | the tip 4.0 mm above the metal, only 1.2 mm under the liquid |
| Wire leg, the tip leg's outer edge to where the wire leaves | 6 mm, 7 at most (the slot) | **6.7 mm** | fits |

**So `electrode_cap_bent90` is redrawn for this electrode**
([`copper/cad/ref_b19_cap.py`](copper/cad/ref_b19_cap.py), [`ref_b19_cap.json`](copper/cad/ref_b19_cap.json);
[`copper/cad/README.md`](copper/cad/README.md#the-cap-for-b19s-replacement-2026-12-14)):

- **The leg's seat is 1.0 mm lower** (C z 11.0), so the 16 mm tip leg puts the tip **3.0 mm above the
  metal, 2.2 mm under the liquid.** A tip leg of 15.5 or 16.5 mm would put it at 3.5 or 2.5 mm.
- **The slot takes a wire leg up to 7.7 mm.** The silver wire runs 4.5 mm along the −x groove to the
  −x pin's hole.
- **The slot is 1.5 mm deeper under the bend,** so a bend looser than drawn still seats (checked from a
  sharp corner to a 2.5 mm centreline radius). **Past the seat its floor drops 0.5 mm,** so a leg bent a
  few degrees short of 90° rests on its root.
- **No overlap** with the cap, carrier, coil, disc or lid. Walls: 1.23 mm to the coil's lead hole and
  3.5 mm to the −x pin's hole.

**The print files, two caps on the left nozzle,** with the 3 Dec reprint's settings for the caps (white
PETG Basic, skirt down, 100 % infill, tree supports): [`bom/h2d/bent-cap/`](bom/h2d/bent-cap/), by
[`make_h2d_bentcap.py`](bom/h2d/make_h2d_bentcap.py).

| Nozzle | File to print | Time | PETG | The seat's top layer (CAD: z 11.0) |
| --- | --- | --- | --- | --- |
| 0.2 mm | [`h2d-bent-cap-0.2.gcode.3mf`](bom/h2d/bent-cap/h2d-bent-cap-0.2.gcode.3mf) | 4 h 52 min | 16.1 g | z 11.0 |
| 0.4 mm | [`h2d-bent-cap-0.4.gcode.3mf`](bom/h2d/bent-cap/h2d-bent-cap-0.4.gcode.3mf) | 2 h 31 min | 15.5 g | z 10.88: the tip 0.12 mm lower |

In both, nothing is printed in the slot, supports included.

**Fitting it** ([build guide §2, step 5](build-guide.md#the-electrode-cap-p01-and-p02), rewritten for the
bent cap): slide the red cap off, push the tip leg down the bore, press the wire leg onto its seat,
**check that the tip stands 3.0 mm (2.5–3.5) below the skirt's underside**, lay the silver wire to the
−x pin's hole, and fill the slot round the leg with RTV silicone, no higher than the recess floor.

**Assumed:** the red cap was off when the tip leg was measured. If it was on, the leg is shorter and
the tip sits higher: the depth check above catches that.

**Changed:** `copper/cad/electrode_cap_bent90.step/.stl` and `ag_agcl_ref_bent90.step/.stl` (redrawn);
`ref_b19_cap.py` (new) and its JSON and figure; `ref_bent90.py` no longer writes the cap; the build
guide's print table and §2 steps 5–6; `bom/h2d/README.md`; `copper/cad/README.md`; this log's status,
Orders, Printing and checks.

### 2026-12-14: the O-rings, the replacement reference, the sulfide kit and the seawater arrived

Ben [listed](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7713837645)
what came, with three photos, copied here shrunk to 1600 px with their metadata removed:
[the O-rings](build-photos/2026-12-14-b01-b04-o-rings.jpg) (the vendor's customer number pixelated),
[the replacement reference](build-photos/2026-12-14-b19-replacement.jpg) (and
[the electrode, zoomed](build-photos/2026-12-14-b19-replacement-zoom.jpg)) and
[the seawater](build-photos/2026-12-14-b38-seawater.jpg) (cropped to the bottle). The sulfide kit has no photo.

| BOM | What came | Against the BOM |
| --- | --- | --- |
| B01–B04 | The O-Ring Store, four bags of 100, "AS568-0xx FDA 3A Sanitary Brown Viton FKM 75 Duro O-Rings": FDABV75006, FDABV75008, FDABV75010 and FDABV75013, all 1/16 in cross-section, on PO ME13669 | ✅ the BOM's rings: FDA brown FKM, 75 durometer, in all four sizes |
| B19 | Innovative Instruments, *LF-2-22. BENT, 2 mm OD, 22 mm Barrel, Leak-Free Reference Electrode*: the replacement, shipped 2026-12-10 | bent again, so it needs `electrode_cap_bent90`, and only if its legs are right (below) |
| B40 | the CHEMets sulfide kit (Ben; no photo) | check that the box says K-9510 (0–1 and 1–10 ppm). K-9520A, the high-range kit, can't read our stocks (log, 2026-12-05) |
| B38 | Ricca 8363-1, *Synthetic Seawater, ASTM D 1141, Substitute Ocean Water without Heavy Metals*, 4 L, lot 16111304, expires November 2027 | ✅ the bottle protocol §3 asks for (log, 2026-12-05). Its label lists sodium bicarbonate and boric acid, seawater's pH buffer, so it isn't the variant without bicarbonate, and gives pH 8.200–8.250 at 25 °C |

**That makes 21 of the 22 ordered lines.** Only the graphite rods (B22) are still to come, and the bench
cell needs one as its counter for the calibration. The seawater wasn't ordered yet as of 2026-12-11 here:
Ben, which vendor and order was it on, and at what price? And was the sulfide kit AquaPhoenix's line, or
Selectum's? **Not ordered yet:** the alloy bars (B43, B44, and B45 by quote) and the nitric acid (B41), about
$446 plus the C95800 quote (it was $581). With the seawater in, the calibration waits on the C71500 and
C95800 bars, the nitric acid, B22, and a reference that fits the cap.

**B19's replacement is bent again: measure its legs before printing its cap.**
- **The legs are the right way round this time.** The red cap, over the tip, is on the long leg, and the
  silver wire leaves the short one. The first one was the other way round.
- **But they may not be the lengths we asked for.** Scaled from the photo by the 2 mm barrel, the wire leg,
  from where the wire leaves to the tip leg's outer edge, looks about 8–10 mm: longer than the bent cap's
  7 mm slot. The tip leg's white part, from the wire leg's outer edge to the red cap, looks about 12–14 mm,
  and the photo can't show how much more is under the cap. For a 22 mm barrel that would make the tip leg
  about 15–16 mm, short of 17. This is read through a bag, at an angle, so only calipers can settle it.
- **What to measure** (the row under [After the print](#after-the-print-build-guidemd-1)). Hold the body,
  slide the red cap off without pulling on the wire, and put it back on afterwards:
  - the tip leg, from the tip to the outer edge of the wire leg: **17.0 ± 0.5 mm** puts the tip 2.5–3.5 mm
    above the metal. Each mm shorter raises the tip 1 mm, and the liquid's top is 5.2 mm above the metal;
  - the wire leg, from the outer edge of the tip leg to where the wire leaves: **6 mm, 7 at most,** the
    slot's length;
  - the silver wire's diameter (0.5 mm drawn).
- **If both are in range,** print two `electrode_cap_bent90`. **If not, post the numbers before printing.**
  The bent cap hasn't been printed, so its slot can be redrawn to the measured legs if the cap has room:
  the slot's floor has 4.7 mm of plastic under it, to the top of the carrier's socket, and its end is
  4.2 mm from the −x pin's hole ([`copper/cad/ref_bent90.json`](copper/cad/ref_bent90.json)).

**The sulfide kit (B40).** Check the box says K-9510, and note the expiry date on it. Its activator is
mostly hydrochloric acid, so store the kit with the acids, away from the sodium sulfide in the fridge
(log, 2026-12-11). It isn't needed until the first sulfide night.

**The seawater (B38).** Write the date on the label's *Date Opened* line when the bottle is first opened,
and keep it capped between uses.

**The O-rings (B01–B04)** make two fit checks under [After the print](#after-the-print-build-guidemd-1)
possible now: a -006 ring in a lid's counterbore, and the -006 cross-section on three rings.

**Files:** this entry; the status, the Orders table (B01–B04, B19, B40 and a new B38 row), "Not ordered
yet" (B38 off), the bent cap's Printing row, the replacement B19's row under After the print; and the
three photos, plus a crop of the electrode.

### 2026-12-11: the drill rod, the Ossila reference, the sulfide, the 1 µm diamond and the magnets arrived

Ben [listed](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7635880321)
what came, with four photos, copied here shrunk to 1600 px with their metadata removed:
[the 1 µm diamond](build-photos/2026-12-11-diamat-1um.jpg),
[the Ossila reference](build-photos/2026-12-11-ossila-reference.jpg) (cropped to the bench),
[the sulfide](build-photos/2026-12-11-sodium-sulfide.jpg) (cropped to the bag) and
[the drill rod and brass rods](build-photos/2026-12-11-drill-rod-brass-rod.jpg).

| BOM | What came | Against the BOM |
| --- | --- | --- |
| B10 | McMaster 88625K62, "Tight-Tolerance Oil-Hardening O1 Tool Steel Rod, 3 mm Diameter, 3 Feet Long", line 2 of McMaster's order | ✅ the BOM's part. It gets cut into 2 mm slugs, two per electrode cap |
| B12 | a second K&S pack of three brass rods | one 3-pack was ordered, and it came by 2026-12-09. Six rods is plenty: the 14 lid pins, 6 mm each, take about 90 mm of one. Check that the pack says 1/16 in |
| B20 | Ossila C2015B1, "Ag/AgCl Electrode", in an amber tube labelled "RE" and "PTFE" | ✅ the BOM's part number (below) |
| B39 | Sigma-Aldrich 208043-100G, sodium sulfide nonahydrate, ACS reagent, ≥ 98.0 %, lot MKCZ7109 | ✅ the BOM's part. Ben's list says "sulfites", but the label says sulfide, which is right. Sodium sulfite is a different salt, and it interferes with the sulfide kit |
| B30 | PACE Technologies 1 µm diamond (DIAMAT), lot G120726, with a spray trigger | ✅ as far as the photo shows: the part number and size are on the side it doesn't show |
| B08 | the magnets for the printed parts (Ben) | ✅ ME order 13688 is in |

**That makes 16 of the 22 ordered lines.** Still to come: the four O-ring lines (B01–B04), the graphite
rods (B22), and the sulfide kit (B40), if its line was placed. B39 and B30 weren't on the order list here,
nor were the tubes (B36): Ben, which orders were they on? **Not ordered yet:** the alloy bars (B43, B44, and
B45 by quote), the seawater (B38) and the nitric acid (B41), about $581 plus the C95800 quote (it was $694).
With B30 in, copper's polish has everything but the alloy.

**The sulfide (B39): keep it in a fridge.**
- Sigma's label says the "product is sensitive to light and moisture" and to "store at +2°C to +8°C".
  The protocol hadn't said how to store it; [§9](copper/protocol.md#9-safety) does now.
- Keep it sealed in its foil bag, in a fridge for chemicals, away from acids: the nitric acid (B41) and
  the sulfide kit's activator, which is mostly hydrochloric acid. With acid it gives off H₂S.
- Let the bag warm to room temperature before opening it, so water doesn't condense on the crystals.
- The label: toxic in contact with skin, causes severe skin burns and eye damage, and the environment
  symbol. So gloves, eye protection and the fume hood (protocol §9), and its waste goes to chemical
  waste, not the drain.
- It isn't needed until the sulfide nights. The first experiment, the calibration, is in plain seawater.

**The Ossila reference (B20): fill it before using it.**
- **It comes without its KCl.** Ossila's page says it is used with "saturated potassium chloride,
  typically 3.0-3.5 M to saturated concentration in distilled water (not included)". The BOM has no KCl:
  Ben, does the lab have some? If not, Chem Stores. 3 M KCl is 22.4 g of KCl made up to 100 mL with DI water.
- **Use the same fill every time.** The offset logged against the working reference each night depends
  on it: Ag/AgCl sits about 13 mV higher in 3 M KCl than in saturated KCl.
- **To fill it,** Ossila says to hold the glass tube, twist the white cap gently and pull it off; the
  wire comes out with the cap. Fill the tube with a pipette, tap out any bubble over the frit, and put
  the cap back.
- **Keep it in the dark, with its frit wet.** Ossila: "AgCl is light sensitive, store it in the dark when
  it is not in use." Its amber tube with a little 3 M KCl in the bottom does both.
- **Its tube's label says PTFE, and the BOM says 6 mm glass.** Ossila's page still describes a glass tube
  under a white cap, so the PTFE is probably the cap. The bench cell cover (P17, on the 2026-12-01 plate)
  has a 6.5 mm hole for it: check that the body slides through (a new row under
  [After the print](#after-the-print-build-guidemd-1)).

**B19.** Ben wrote on [2026-12-10](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7599997557)
that Innovative Instruments has shipped another one. Measure it when it comes, before printing a cap for
it (a new row under After the print). Ben: is it straight or bent?

**Files:** this entry; the status, the Orders and "Not ordered yet" tables, and two rows under After the
print; the four photos; and [`copper/protocol.md` §9](copper/protocol.md#9-safety), on storing the sulfide.

### 2026-12-10: four P02 v2 carriers printed, legs up, with supports

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7600021576)
for the v2 carriers to be printed with supports, on the H2D's left 0.2 mm nozzle, in white PETG.
- **Two carriers standing on their legs didn't work.** At Ben's request two of the four were turned
  legs-down ([`h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf`](bom/h2d/carrier-v2/h2d-carrier-v2-supports-2-legs-down-0.2.gcode.3mf)).
  It was tried twice and cancelled at the printer both times
  ([`bom/h2d/print-2026-12-10/`](bom/h2d/print-2026-12-10/README.md)). On the first try the printer's
  AI paused it for nozzle clumping at layer 39. On the second, Ben stopped it at layer 57 because the
  legs-down pair "were not staying on the plate (the connection point was too small)": they stand on
  three 0.5 × 2.7 mm arcs, about 4 mm² a carrier.
- **All four legs up worked.** [`h2d-carrier-v2-supports-0.2.gcode.3mf`](bom/h2d/carrier-v2/h2d-carrier-v2-supports-0.2.gcode.3mf),
  with supports only under the flange's ring (to z 2.8), was sent at 22:58:44 UTC and finished at
  23:48:13, with no dialog, HMS alert or clumping. No strings landed on the plate during the supports,
  and all four carriers came out standing, legs up and straight as far as the camera shows
  ([`bom/h2d/print-2026-12-10b/`](bom/h2d/print-2026-12-10b/README.md)).
- **Next, by hand** ([After the print](#after-the-print-build-guidemd-1)): break the supports off the
  flange's plug side, check each leg to its tip, and seat a coil, with its bottom end twisted round its
  lead (build guide §2, step 4). The support marks are on the flange face that seats on the cap's
  ceiling, so check that face sits flat.

### 2026-12-09, later: B19's legs are 9 and 16 mm, so it fits no cap; and what holds the Pt coil

**B19's legs.** Ben [measured them](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7567320663),
each from its end to the outer edge of the other leg: **the leg the silver wire leaves from is 16 mm, and
the tip leg, under the red cap, 9 mm.** We asked for a 17.0 ± 0.5 mm tip leg and a 6 mm wire leg
(5–7 mm), so the legs are about the other way round. The barrel is also about 2 mm longer than asked for.
The new [`copper/cad/ref_received.py`](copper/cad/ref_received.py) puts it in the cap
([`copper/cad/README.md`](copper/cad/README.md#the-reference-as-it-arrived-and-what-holds-the-coil-2026-12-09)):
- **In the bent cap,** its leg sits on the slot's floor and the tip ends up **11 mm above the metal, 5.8 mm
  above the liquid.** The leg also runs 9 mm past the slot, through the cap and 1 mm past the flange.
- **With its tip 3.0 mm above the metal,** where it belongs, the leg lies right on the lid's boss top. It
  runs through the carrier's plug and ends 2.5 mm outside the cap's Ø25 body.
- **The highest the tip can be with the leg clear of the carrier's plug** is 6.3 mm above the metal,
  still 1.1 mm above the liquid.
- **A cap could be drawn around it, but not a good one.** It would need a slot through the carrier's plug,
  a tunnel through the cap just above the boss, which lets the well's vapour out past the skirt unless
  it's sealed with silicone, a lobe on the cap over the 2.5 mm that sticks out, and the silver wire led
  back in to the −x pin.

**What to do:**
1. **Check what ME order 13760 and the quote asked for.** If they gave the 17 mm and 6 mm legs, the
   vendor made it wrong, and a replacement should be on them.
2. **Ask Innovative Instruments for a replacement made to the drawing,** and ask whether to send this one
   back. A message to send:
   > Hello,
   >
   > The LF-2-22-BENT electrode for our order arrived on 9 December, thank you. Its legs don't match the
   > lengths we asked for, and it won't fit our holder: its tip would sit about 6 mm above the solution.
   > Measured from each leg's end to the outer edge of the other leg:
   >
   > - Tip leg (under the red cap): we asked for 17.0 ± 0.5 mm. It measures 9 mm.
   > - Second leg (where the silver wire comes out): we asked for 6 mm (5 to 7 mm is fine). It measures 16 mm.
   >
   > Everything else is right: 2 mm OD, a 90° bend, a bare silver wire and no strain relief or pin.
   > Could you make one with the legs above? If a 17 mm tip leg can't be made, a straight electrode would
   > also work: a 15.5 mm barrel with the silver wire straight out of the top, no wider than 2.0 mm
   > anywhere. Should we send this one back? And what is the silver wire's diameter?
   >
   > Thank you,
3. **Print no cap for it yet.** A bent replacement needs two `electrode_cap_bent90`. A straight one fits
   the four caps already printed.
4. **There's no hurry.** The first run also needs the seawater and the C71500 and C95800 bars, and none of
   them is ordered. B19 took 19 days from order to arrival.

**What holds the Pt coil on the carrier.** Ben asked the same day: the coil is wound and sits inside the
legs, so what keeps it there? On v2, **only the lead stops it sliding down.**
- The three 45° seats stop it going up, and the legs stop it moving sideways (0.05 mm a side). The lead
  is pulled taut through the carrier's and the cap's 0.6 mm holes and soldered at the recess floor, so
  the coil hangs from it, pressed up onto the seats. Nothing is under the coil.
- **That is enough in use.** The turns weigh 0.087 g (0.85 mN), and the liquid pulls a few mN as the coil
  leaves a well; hanging from its lead alone, the coil gives about 0.024 mm per mN.
- **The risks are a slack lead and a knock.** The coil is a loose slide between the legs and only 2.3 mm
  above the metal, and annealed Pt is soft.
- **The build guide's fallback was wrong:** "tie its bottom tail to the −x leg" can't be done on v2. A
  0.25 mm wire can't pass inside a leg (0.05 mm) or under one (0.2 mm above the v2 lid's ledge).
- **The fix, with the v2 carrier as printed** ([`build-guide.md`](build-guide.md) §2, step 4): wind exactly
  five turns, bring the bottom end up the outside of the coil, and twist it round the lead just above the
  top turn, so the coil can't stretch. Bend the lead flat into the +x groove as soon as it's through the
  cap, so it holds before it's soldered. Then check that the bottom turn is level with the ends of the
  legs.

**Files:** `copper/cad/ref_received.py` (new), `ref_received.json` and `ref-received.png`; the CAD README
(a new section, the assembly bullet, and the v2 section's fallback corrected); the build guide §2, steps
4 and 5; this log (status, Orders, the B19 note, Printing, and two checks).

### 2026-12-09: more parts arrived, and the reference is the bent one

From Ben's photos ([1](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7566653037),
[2](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7566728711)), copied to
[`build-photos/`](build-photos/). **7 more ordered lines are here, so 13 of the 22 have arrived,** and so have
the tubes (B36), which this log had as not ordered yet. They're ticked in [Orders](#orders).

| Photo | What it shows |
| --- | --- |
| [`2026-12-09-arrivals.jpg`](build-photos/2026-12-09-arrivals.jpg) | **B07:** two bags of Adafruit 2430, pogo pins "Needle Head", 10 each. **B15:** Adafruit 1446, wire-wrap wire, 30 AWG, 200 m, blue. **B16:** Adafruit 2517, silicone-covered stranded wire. **B14:** 100 × M3X8 912-A2, a DIN 912 socket head screw in A2 (18-8) stainless. **B12:** K&S 8162, three 1/16 in brass rods. **B36:** Eppendorf 022363611, 500 Safe-Lock tubes, 0.5 mL, "natural" (colorless), lot P227810L, use by 2034-06-28. **B19**, below |
| [`2026-12-09-b19-reference.jpg`](build-photos/2026-12-09-b19-reference.jpg) | **B19:** Innovative Instruments, *LF-2-22-BENT, 2 mm OD, 22 mm Barrel, Leak-Free Reference Electrode*. Bent 90°, a red cap over the tip, a bare silver wire |
| Ben's second photo, [on the PR](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7566728711) | **B46:** McMaster-Carr 8546K15, PTFE rod, 3/4 in × 1 ft, 1 ordered, 1 shipped |

Every part number matches the BOM. B19 is the bent form, where the BOM describes the straight 15.5 mm
barrel. What to act on:
- **The reference is the bent one, so it needs the bent cap.** All four caps printed so far, two on the
  H2D plate and two in the reprint, are for the straight barrel. Before printing
  [`electrode_cap_bent90.stl`](copper/cad/electrode_cap_bent90.stl), measure the legs: the tip leg must be
  17.0 ± 0.5 mm to the top of the other leg, and the other leg 6 mm, 7 at most
  ([Orders](#orders), "B19 is the bent one"). The photos suggest the leg the wire leaves from may be the
  17 mm one. If so, ask the vendor first.
- **Don't pull on the reference's wire.** Its unpacking card says to hold the electrode's body and slide the
  red cap off.
- **The tubes are the colorless ones** ("natural"), not a colored grade, as the BOM asks. Two of them go
  to ICP-MS as tube blanks on the first night ([On the deck](#on-the-deck-build-guidemd-45)).
- **B10, the drill rod, didn't show up** with McMaster's other two lines. The PTFE rod is line 3 on
  McMaster's order, so the drill rod is probably line 1. A 3 ft rod may come in a long box of its own.

**Still to come** (9 ordered lines): the O-rings (B01–B04), the Ossila reference (B20), the graphite rods
(B22), the drill rod (B10), the sulfide kit (B40, if AquaPhoenix's line was placed), and the magnets (B08)
unless the print's came from that bag. **Not ordered yet:** the alloy bars (B43–B45), the seawater (B38),
the nitric acid (B41), the sodium sulfide (B39) and the 1 µm diamond (B30).

### 2026-12-07: P02's legs are too thin to print well, so the carrier is redrawn (v2); SLA isn't needed

[Ben reported](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7498039895)
that the printer has trouble with P02, the electrode carrier: "The prongs that the platinum wire wind around
are too long and thin." He asked whether to redesign them or switch to SLA.

**What was wrong with v1.** Its three legs were 0.5 × 0.8 mm posts, 7.5 mm long, joined to nothing but the
flange. Printed upright, each was a post one extrusion line thick. In PETG, a 0.1 N side load at a leg's tip
bends it 0.84 mm, so the nozzle can push it about while it prints.

**v2** ([`copper/cad/carrier-v2.png`](copper/cad/carrier-v2.png),
[`cad_cu_cell.py`](copper/cad/cad_cu_cell.py) `electrode_carrier()`) keeps every interface: the Ø5.95
plug, the flange, the sleeve, the Ø2.05 reference bore, the 0.6 mm lead hole at +x, the coil where
`sim_well.py` has it, and the legs' bottom 2.2 mm above the metal.
- **Each leg is a 50° arc,** out to r 3.3 mm (v1's reached 3.25), so 0.7 mm inside the Ø8 bore.
- **0.5 mm thick along the coil** (1.8 mm), **0.9 mm above it** (2.1 mm), and **merged into the sleeve** over
  the top 3.2 mm. So 4.3 mm stands free, not 7.5.
- **A 45° seat over the coil** holds its top turn at the drawn height, 4.0 mm above the metal, and centres
  it. Push the coil up level onto the three seats and draw its lead taut; it no longer has to be tied on.
  The lead pulls at +x only, so check the −x side is still on its seat (build guide §2, step 4).
- **The legs are centred at 60°, 180° and 300°** (v1: 30°, 150°, 270°), so the lead at +x runs up the middle
  of a 70° gap.

| | v1 | v2 |
| --- | --- | --- |
| A leg's tip under a 0.1 N side load, toward the axis | 0.84 mm | 0.012 mm (68 times less) |
| The same, sideways | 0.33 mm | 0.0014 mm (235 times less) |
| Free length of a leg | 7.5 mm | 4.3 mm |
| Thinnest wall | 0.5 mm, its whole length | 0.5 mm, for the 1.8 mm along the coil |
| Plastic in each layer of the three free legs | 1.2 mm² | 4.0–6.7 mm² |
| Gap to the bore wall | 0.75 mm | 0.7 mm |
| PETG under the liquid, cap seated on 150 µL | 3.3 mm³ | 14.6 mm³ |
| Top of the liquid, cap seated on 150 µL | 4.94 mm | 5.18 mm |
| Mass | 0.17 g | 0.23 g |

- **Checks** ([`carrier_check.py`](copper/cad/carrier_check.py) →
  [`carrier_check.json`](copper/cad/carrier_check.json)):
  - no overlap with the cap, the bent-reference cap, the v2 lid, the coil or the reference;
  - 0.2 mm above the v2 lid's ledge, as v1;
  - 0.05 mm of clearance round the coil along the legs;
  - no new overhang when printed turned over. The flange's 0.8 mm overhang is the same as v1's.
- **The simulations** (`sim_well.py`, `sim_well_hf.py`) never drew the legs. v2's extra plastic is outside the
  coil and above it, out of the path from the coil to the throat, so they weren't rerun.
- The cap's mass in `cad_check.json` goes from 13.46 to 13.51 g. The lift the electromagnet needs is
  unchanged, 2.44 N.

**Print it from [`bom/h2d/carrier-v2/`](bom/h2d/carrier-v2/)** (`make_h2d_carrier.py`). Four carriers, the left
nozzle, white PETG Basic, 100 % infill, no supports, turned over as before (plug on the bed, legs up):

| Nozzle | File | Layers | Time | PETG |
| --- | --- | --- | --- | --- |
| 0.4 mm | [`h2d-carrier-v2-0.4.gcode.3mf`](bom/h2d/carrier-v2/h2d-carrier-v2-0.4.gcode.3mf) | 0.12 mm | 25 min | 0.86 g |
| 0.2 mm | [`h2d-carrier-v2-0.2.gcode.3mf`](bom/h2d/carrier-v2/h2d-carrier-v2-0.2.gcode.3mf) | 0.10 mm | 37 min | 0.86 g |

Read back from the G-code, all 12 legs print to their full height on both, and the toolpaths fill each
leg's section at every height ([`sliced.png`](bom/h2d/carrier-v2/sliced.png)).

**SLA isn't needed, and wouldn't be the better fix:**
- A resin printer would print v1's legs, but they would still be 0.5 mm posts in use, and standard resins are
  more brittle than PETG.
- The carrier sits in every 150 µL sample and every rinse cup. Photopolymer parts leach leftover monomer and
  photoinitiator into water. [Oskui et al. (2016)](https://doi.org/10.1021/acs.estlett.5b00249) found parts
  from a Formlabs SLA printer far more toxic to zebrafish embryos than FDM parts, until treated with UV.
  Organics that adsorb on copper inhibit its corrosion, so a new material in the well would need its own
  blanks first. Every wetted printed part is PETG now.
- The plug's press fit in the cap's socket was sized for FDM PETG.
- If v2 still prints badly, try SLA then: post-cure the part fully, and soak one in ASW overnight as a leach
  blank for ICP-MS before using it.

**Not changed:** the full H2D plate (`h2d-corrosion-all`), the 0.2 mm reprint (`reprint-0.2`), the A1 mini
plates, the Onshape document "Electrode cap", the walkthrough video and the build animation still have v1.
The plates pick up v2 the next time they're sliced. A v1 carrier whose legs came out whole and straight still
works, tied on as before.

### 2026-12-05: the seawater (B38): Thomas Scientific's is the same Ricca bottle

[Ben reported](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7444318947)
that Government Scientific needs the buyer to have an approved account, which the ME office is
working on, and quotes 2–3 weeks. Thomas Scientific needs an account too, but opens one at once,
and charges $182 for 4 L against $135. He asked whether Thomas's product would work, and for other
sources.

**It would work: it is the same product.** Thomas's "Synthetic Sea Water, ASTM D1141" is item
C998Y82, Ricca Chemical's 8363-1 in a 4 L bottle, the part Government Scientific sells
(Thomas's page blocks the runner, so this is from search results). What Ricca's own documents say
about 8363:

- **The salts are D1141's, and none of its heavy-metal stock.** Ricca's product specification
  (v1.3) lists NaCl, MgCl₂·6H₂O, Na₂SO₄, CaCl₂·2H₂O, KCl, NaHCO₃, KBr, SrCl₂·6H₂O, H₃BO₃ and NaF,
  all ACS grade apart from the strontium chloride, plus NaOH for the pH. There's no barium,
  manganese, copper, zinc, lead or silver, the metals of D1141's stock No. 3. The safety data
  sheet's weights (NaCl 2.39 %, MgCl₂·6H₂O 1.08 %, Na₂SO₄ 0.40 %, CaCl₂·2H₂O 0.15 %, density 1.03)
  come to 24.6, 11.1, 4.1 and 1.5 g/L, D1141's 24.53, 11.1, 4.09 and 1.54.
- **pH 8.200–8.250 at 25 °C,** measured against NIST buffers. D1141 asks for 8.2. pH and
  appearance are the only tests, so metals aren't certified: the nightly stock blank
  ([`copper/protocol.md` §6](copper/protocol.md#6-icp-ms-the-sample-and-its-blanks)) still
  measures what the water brings.
- **12 months unopened,** stored at 15–30 °C. Check the expiry when it comes.
- **Not regulated for shipping** by DOT or IATA, so no hazmat charge.

**Order 8363-1 (R8363000-4A), not a variant.** Ricca also makes D1141 water without bicarbonate
(R8363500), and Fisher Canada lists one without magnesium and boron. The bicarbonate and borate
are seawater's pH buffer, and the well simulation counts on them
([`copper/sim_well_hf.md`](copper/sim_well_hf.md)). The D1141 water *with* heavy metals adds
about 10 µg/L of Cu ([`copper/protocol.md` §3](copper/protocol.md#3-electrolyte)).

**Other sources** (prices seen 2026-12-05):

| Source | What | Size | Price | Account, lead time |
| --- | --- | --- | --- | --- |
| Government Scientific Source | Ricca 8363-1 | 4 L | $135 | approved account; 2–3 weeks |
| [Thomas Scientific](https://www.thomassci.com/p/synthetic-sea-water-astm-d1141) C998Y82 | Ricca 8363-1 | 4 L | $182 (Ben) | business account, opened at once; ship date not seen from here |
| [Zoro](https://www.zoro.com/ricca-chemical-synthetic-sea-water-astm-d1141-substitut-r8363000-4a/i/G303562516/) | Ricca R8363000-4A, the same part | 4 L | $102.99, free shipping, by a search result (the page blocks the runner) | ship date not seen |
| [CP Lab Safety](https://www.cplabsafety.com/synthetic-seawater-4-liter/rcc-r8363000-4a) | Ricca R8363000-4A | 4 L | $136.61, free shipping over $50 | 1–3 weeks; ships only to a lab or industrial address |
| [Ricca](https://www.riccachemical.com/products/compendial-reagents/epa-reagents/8363-(-r8363000-)) | 8363-1 | 4 L | $140.84 list | buying direct not checked |
| VWR | Ricca RC8363-1 | 4 L | $176, by a search result | |
| Fisher, through Chem Stores | Ricca 8363-1 | 4 L | not seen: Fisher's site blocks the runner | ask Chem Stores |
| [Lake Products](https://lakeproductscompanyshop.com/artificial-seawater-astm-d1141-98-1-gallon/), ready-made | its own D1141-98, formula a; "does not include any heavy metals" | 1 gal (3.7 L) | $99, plus shipping | online shop; pH and shelf life not stated |
| [Lake Products](https://lakeproductscompanyshop.com/sea-salt-astm-d1141-98-17oz-bottle/), dry salt | D1141-98 sea salt, 41.953 g/L | 17 oz, about 11 L | $93, plus shipping | mix it, take it to pH 8.2, filter; lasts 3 years dry |

- **The cheapest bottle that is certainly the same is Zoro's,** if its price holds at checkout.
- **Lake Products' ready-made water** would also do. It is another maker's D1141 water, also
  without heavy metals, but its page gives no pH range or shelf life. Nothing has run in Ricca's
  yet, so changing maker now costs nothing.
- **Lake's dry salt** is the cheapest per litre, but it means mixing, a pH adjustment and filtering
  (protocol §3 warns that an overshoot precipitates Ca and Mg). Its salts are USP and commercial
  grade, with a little insoluble residue. Better kept for later, larger volumes.
- **Not these:** aquarium salts, which aren't made to D1141 and vary by brand and batch; and making
  it from reagents, which takes ten ACS salts for 4 L.

**How far 4 L goes.** Protocol §5 runs 8 bench-cell runs of 200 mL per alloy, in the same batch
as that alloy's wells, plus about 0.1 L on the deck. So 4 L covers C71500 and C95800, and C70600
needs a second bottle. Lake's 3.7 L just covers the same.

**Is it urgent?** The seawater is first needed for the calibration, which also needs the C71500
and C95800 bars (B43, B45). Neither is ordered yet, and the C95800 is sold by quote. So a 2–3 week
lead time only delays the first run if the bars come sooner, but an account approval of unknown
length might.

Changed: B38's row in `bom/bom.csv` (Thomas as the alternative link, and the note),
`bom/README.md`, `stirrers/BOM.md`, and `stirrers/order-list.csv` from `order_list.py`. B38
stays at Government Scientific's $135 until the vendor changes, so no totals moved.

### 2026-12-05: a cheaper source for the sulfide kit (B40)?

[Ben found](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7444174847)
that AquaPhoenix charges a lot to ship the CHEMets kit, and asked whether either of two Selectum
listings with free shipping would do.

| | AquaPhoenix K-9510 (ME order 13669) | [Selectum K-9510](https://selectumllc.com/i/chemetrics-k-9510) | [Selectum K-9520A](https://selectumllc.com/i/chemetrics-k-9520a) |
| --- | --- | --- | --- |
| Range | 0–1 and 1–10 ppm S, detection limit 0.05 ppm | the same kit | 25–250 ppm S, detection limit 25 ppm |
| In the box | 30 tests: ampoules, both comparators, activator, 25 mL cup | the same | 30 tests: ampoules, one flat comparator, cup, 1.0 mL syringe, activator |
| The 10 mg/L stock | reads, on the top step of the 1–10 comparator | reads | below its lowest reading |
| The 0.1 mg/L stock | reads, on the first step of the 0–1 comparator | reads | 250 times below its lowest reading |
| Price | $92.43, plus hazmat shipping | $108.93, free ground shipping | $88.95, under Selectum's $100 minimum for CHEMetrics |

- **Selectum's K-9510 is the kit we ordered,** with the same part number and contents. It costs
  less delivered whenever AquaPhoenix's shipping is over $16.50.
- **K-9520A can't check our stocks.** It is CHEMetrics' high-range sulfide kit, and its scale
  starts at 25 ppm. Our two stocks are 10 and 0.1 mg/L
  ([`copper/protocol.md` §3](copper/protocol.md#3-electrolyte)). The 1 and 0.01 mg/L wells are mixed from those
  stocks on the deck and never tested.
- **Why the shipping is high:** the kit's activator is mostly hydrochloric acid, with ferric
  chloride. Its safety data sheet (A-9500, v10.2, 2020-12-16; the 2025 instructions call it
  S-9500) classes it as UN 1760, a corrosive liquid (class 8). CHEMetrics ships it in excepted quantities, or ships the whole kit as UN 3316,
  a chemical kit (class 9). AquaPhoenix marks both kits hazardous.
- **The catch with Selectum:** its
  [shipping policy](https://selectumllc.com/help-section/shipping-policy) says "We don't ship
  hazardous materials. Orders containing restricted items will be canceled and refunded. Any
  carrier charges for special handling are the customer's responsibility."
  - It also says some items are drop-shipped by the manufacturer, which would get round that, but
    the K-9510 page doesn't say whether this one is.
  - The policy promises to ask first if freight comes to much more than checkout said. So the worst
    case is a delay and a refund, or a charge to agree to.
  - Opened chemicals can't be returned, and other returns cost up to 30 %.
- **So ask Selectum before ordering** (*Send Request* on its K-9510 page): will it ship K-9510 to
  Provo free by ground, with no hazmat or special-handling charge, and what is the lot's expiry
  date? If yes, order there. If not, keep AquaPhoenix.
- **There's no hurry.** The calibration runs in plain seawater, so the kit isn't needed until the
  first sulfide night. The reagents age, so buying later also means a fresher lot.
- **Handling:** the activator is a strong acid. Wear gloves and eye protection, as its safety data
  sheet says.

Changed: B40's row in `bom/bom.csv` (Selectum as the alternative link, and the note),
`bom/README.md`, `stirrers/BOM.md`, and `stirrers/order-list.csv` from `order_list.py`. B40
stays at AquaPhoenix's $92.43 until the vendor changes, so no totals moved.

### 2026-12-03: a walkthrough video of the whole setup

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264) for "a video walking me
through the entire setup". **[`walkthrough/walkthrough.mp4`](walkthrough/README.md) (5 min 35 s) draws the
setup as this PR has it today**, from the current CAD and build guides. It has 13 chapters:

- the deck from above, and what one spot does;
- the H2D plate, and the parts going back on with the 0.2 mm nozzle;
- the well lid, the electrode cap, the tray, the deck keys and the stir modules;
- setting up the deck, and wiring the EZstat-Pro;
- one spot step by step (copper protocol §4, no EIS);
- the bench cell, and what's next.

- **Each side card gives its part's state on 3 Dec.** Printed; being reprinted; arrived (the four Digi-Key
  lines, the Pt wire and the Belden cable); shipped (the custom reference, ME order 13760); ordered; or not
  ordered yet. Nothing is assembled yet.
- **It replaces two videos as the overview.** `build-animation/build-from-scratch.mp4` (9 Nov) and
  `copper/cubxl-cu-spot.mp4` (28 Oct) predate the deck keys, the deeper tray, the under-deck stir modules and
  the custom reference.
- **Some of it is schematic:** the deck positions (proposals, all to be re-jogged), the head's tool offsets,
  the spot chapter's timing (52 min of measurement in 9 s), and the EZstat-Pro and cable routes.
  [`walkthrough/README.md`](walkthrough/README.md) lists what's drawn from CAD and what isn't.

### 2026-12-03: the first parts arrived

From [Ben's photos](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7394378040),
copied to [`build-photos/`](build-photos/). **6 of the 22 ordered lines are here:** all four
Digi-Key lines, the Pt wire and the Belden cable. They're ticked in [Orders](#orders).
[Ben also wrote](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7387828918)
that the custom reference (B19) has shipped and that some of the hardware has come; only what the
photos show is ticked.

| Photo | What it shows |
| --- | --- |
| [`2026-12-03-b21-pt-wire.jpg`](build-photos/2026-12-03-b21-pt-wire.jpg) | **B21:** Advent PT543404, Pt 99.95 %, 0.25 mm, 0.2 m, temper hard |
| [`2026-12-03-b11-copper-tape.jpg`](build-photos/2026-12-03-b11-copper-tape.jpg) | **B11:** Digi-Key 3M1181A-ND, 3M 1181, 1/4 in × 54 ft, quantity 1 |
| [`2026-12-03-b17-belden-9534.jpg`](build-photos/2026-12-03-b17-belden-9534.jpg) | **B17:** Belden 9534, 4 × 24 AWG with a foil shield, 3 ft, cut 2026-11-25 |
| [`2026-12-03-b06-b26-digikey.jpg`](build-photos/2026-12-03-b06-b26-digikey.jpg) | **B06:** CPG-37-TH-TR, 10 on tape. **B26:** the Yageo 10 kΩ 0.1 % resistor and the Panasonic 1 µF film capacitor, one each |

Every part number and quantity matches the order list. Three things to act on:
- **The Pt wire is hard temper,** as [`parts-check.md`](build-animation/parts-check.md) found from
  Advent's page (problem 11). Hard wire springs open off the mandrel, so anneal it before winding
  the coil. The build guide's step now says so
  ([§2, step 4](build-guide.md#the-electrode-cap-p01-and-p02)).
- **Each CPG-37 pin looks to sit in a black sleeve,** probably the plastic housing that the
  datasheet lists with the pin (Ø2.30 × 4.10). The cap's Ø2.1 counterbore is drawn for the bare
  pin. Take one pin off the tape and check that the sleeve comes off before cutting the
  counterbores (a new row under [After the print](#after-the-print-build-guidemd-1)). Digi-Key's
  label gives 28 gf initial force, which matches the datasheet's 28 gf at 1.60 mm.
- **Belden 9534's foil is aluminium,** by Belden's data sheet. Solder the drain wire, not the
  foil, to the potentiostat's ground ([`parts-check.md`](build-animation/parts-check.md)).

**Still to come** (not in the photos): the O-rings (B01–B04), the Adafruit pins and wire (B07, B15,
B16), the graphite rods (B22), the McMaster drill rod, screws and PTFE rod (B10, B14, B46), the brass
rod (B12), the sulfide kit (B40), the Ossila reference (B20), the magnets (B08) and the custom
reference (B19, shipped). If the 20 magnets in the H2D print came from B08, it's here too.

### 2026-12-02: every printed part in the lab's Onshape

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264) for every printed part
in a new "corrosion setup" folder inside the CubXL folder, with parts that go together in one document and
assembled. **They're in Vertical Cloud Lab > vcl-shared > CubXL > corrosion setup: 8 documents, 26 Part
Studios and 8 assemblies.** The links and checks are in [`bom/onshape/`](bom/onshape/README.md).

- **The documents:** Electrode cap, Coupon tray, Cup block, Tube rack, Tip waste cup, Tip rack 2 x 15, Bench
  cell and Deck keys. Each keyed part's document has the clip-in key too, and its assembly has the key in
  every pocket.
- **Each assembly holds its parts where the repo's CAD puts them,** in the repo's frames (CubOS deck
  coordinates for the deck parts): the base part fixed, and one Group mate holding the rest to it.
- **Checked against the STL files:** every Part Studio holds one solid, within 0.53 % of the STL's volume and
  0.07 mm of its bounding box. All 29 assembly instances are where the plan puts them. Onshape's own
  renders are in [`bom/onshape/onshape-assemblies.png`](bom/onshape/onshape-assemblies.png).
- **The bench cell clamp (P16) first came in as a surface.** Imported again with "join adjacent surfaces",
  it's a solid of 13,282 mm³, as `build_parts.json` has.
- **Not imported:** the vial caps and the vial holder (P13, P14, PANDA-BEAR's), a second rack 1 (Ben's
  "20uL tip rack" is already in CubXL), the stir modules (already there), and the bought parts.

### 2026-12-01: the H2D plate sent, in white PETG Basic

Ben asked on [#264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7300400141)
for the plate to be printed on the H2D in white PETG, and to be told when to come in for the magnets.
A `@claude-print` run sent it at **04:32:41 UTC** (21:32 in Provo). The record is in
[`bom/h2d/print-2026-12-01/`](bom/h2d/print-2026-12-01/README.md).

- **Before Send:** the H2D was idle, with only maintenance notices (lubricate the rails and the
  threaded rods). Nozzles, read from the printer: left 0.4 mm standard, right 0.6 mm TPU high flow;
  the file prints on the left. The plate was clear in two frames, 15 min apart. Its four rectangular
  outlines are marks in the PEI, there since at least 8 Oct.
- **The spool is Bambu PETG Basic, not PETG HF** (its RFID tag, AMS slot A3). The plate was re-sliced
  for it with `make_h2d_plate.py`: 250 °C and 18 mm³/s instead of HF's 245 °C and 25 mm³/s. Same
  layout and pause layers; **15.2 h, 372 g**. The G-code checks pass as before.
- **Studio wanted to slice the file again,** after asking which nozzle to use. So the run sent a
  G-code-only copy ([`bom/h2d/gcode_only_3mf.py`](bom/h2d/gcode_only_3mf.py)), which Studio uploads
  unchanged.
- **Layer 1 started at 04:45:22 UTC** and went down clean and flat.
- **The pauses**, from the G-code's timing: pause 1 (14 magnets in the lids) about 4 h 49 min after
  layer 1 starts, so about 09:35–10:05 UTC (02:35–03:05 in Provo); pause 2 (6 magnets in the cup
  block) 7 h 48 min after pause 1 is resumed; the end 2 h 29 min after pause 2 is resumed.

### 2026-12-01: the stirrer deck remade for the under-deck module; six modules?

From [Ben's request](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7299512266) ([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7299526156)): remake the deck
layout for the new stir module of [byu-vcl PR #348](https://github.com/vertical-cloud-lab/byu-vcl/pull/348#issuecomment-7147372403),
and look into six stir modules on the Arduino: would it help, and would it all fit on the deck?
- **The module** hangs its fan, magnets and Hall sensor under the deck, so the deck is the spacer.
  Its vial stands on the deck in a 37 × 44 mm collar, midway between two slot columns and two slot
  rows. The frame and drive, 49 × 44 mm, hang 23.8 mm under the deck. The collar and the frame
  clamp the deck between them with two M3 × 12 screws, through the half of each of four slots
  nearest the vial.
- **The new deck:** stirrers A–D at **x 75, y 22.5, 67.5, 112.5 and 157.5** (were x 76, y 45–180,
  standing on the deck). A fifth would sit on the cup block. Nothing else moves: both tip racks,
  the holder and every corrosion part stay put. Neighbours share the slots between them, and no
  corrosion part's key is in any of the module's slots. A uses the front slot row, at y 0, which
  needs checking on the deck.
- **Checks** (`stirrers/deck_stir.py`): no problems in 124 tool-down events, or in the slot,
  footprint and low-head checks. The low-head check looks, in plan, at the two places the head
  comes lowest: the tipped pipette over vial + (55, 11) while the capper decaps, and the capper over
  vial − (55, 11) while the pipette draws deep. Nothing stands within 28.4 mm of either.
- **The staging move isn't needed for clearance any more.** Each stirred vial stands 18 mm lower
  than the 9-vial holder's, and the tipped pipette's end passes 34 mm over its cap at travel height
  (16 mm over the holder's caps, and 4.4 mm over the old module's, which wasn't enough). Drop the
  rule once a slow jog confirms the gap.
- **Six modules: they fit, and no more, but they wouldn't help the corrosion runs.**
  - Fit: E and F at x 175, y 112.5 and 157.5, with every check passing (130 events). A search of
    all 72 grid places that both tools reach finds no set of seven. At x 150 (75 mm from the first
    column) the capper lands on the first column's capped vials when the pipette draws deep.
  - Help: a night uses at most four stirred stocks (three for the sulfide series, or FeSO₄), and
    the Uno stirs one at a time, between runs.
  - The Uno: the four-stirrer plan already takes every free pin. Six would need a pair of 74HC4051
    multiplexers (D10, D2 and three select pins, up to eight modules, one at a time), or a second
    board on its own USB.
- **The BOM:** the under-deck print set (frame v2, collar, base, carrier: one more for D), 6 inserts
  and 2 + 2 screws per module. The second M3 screw kit (ST3, $9.99) is off the list, so the stirrer
  order list is **$1,760.72** (was $1,770.71).
- **Figures:** `stirrers/deck-stir.png` (four and six), `bom/cad/deck-keys.png` and
  `bom/cad/deck-keys-3d.png` draw the new modules.
- **Files:** `stirrers/deck_stir.py` and its outputs, `stirrers/README.md`, `BUILD.md`, `BOM.md`,
  `order_list.py` and its outputs, `bom/cad/plot_deck_keys.py`, `bom/cad/render_deck_keys.py`, this
  log, `build-guide.md` and the folder README. `bom/cad/tip_rack_1.py` reran its deck check with the
  new modules on rack 1's grid (no problems; `tip_rack_1.json`, `bom/tip-rack-1.md`). The build video's
  script now takes the 2026-11-06 deck it was drawn with from `deck_stir.OLD_ONDECK`; it wasn't re-rendered.

### 2026-12-01: four keys under the tray and the cup block, the tip waste centred, the plate in PETG

From [Ben's request](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7298976198) ([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7298985721)): centre the tip
waste cup's key, make P08 and P06 wider in y so they have 4 keys and print the extra keys, check it
still prints on the H2D, show it on the deck, and print it all in PETG.
- **The tip waste cup (P09) is centred on its key.** A key can only sit at a slot centre, so the cup
  moved to it: (387.5, 135) on the copper deck (was (385, 150), 15.2 mm off the key) and (337.5, 45) on
  the aluminium deck (was (335, 60)). The pocket is under the cup's 3.0 mm floor, with 0.9 mm over it.
- **The tray (P06) and the cup block (P08) reach back to deck y 275,** over the y 270 slot row, with a
  second pair of pockets there: the tray is 15 mm deeper (y 220–275, the full 21.5 mm height; the bus
  channel still leaves at the back), and the cup block's 3.2 mm base 16 mm deeper (y 216–275). Their
  back pockets turn a flat toward the back edge. The next slot row forward, y 180, would have needed
  about 46 mm more.
- **All 13 pockets pass `deck_keys.py`:** A 6.85 / B 7.57 mm, 2.1 mm deep, walled and roofed, and a
  key put into each overlaps the part only in its 2.0 mm³ press band.
- **The deck checks still pass** with the deeper tray and the moved tip waste: no problems in 118
  tool-down events on the copper deck, 99 on the aluminium deck and 124 on the stirrer deck, and all
  24 staged fills. (The stirrer deck was remade for the under-deck module later the same day, above.)
- **The H2D plate, re-laid out, in PETG** (the *Bambu PETG HF* profile, 245 °C, 70 °C textured PEI):
  42 pieces, at least 5.1 mm apart, with 14 keys: 12 with the 0.05 mm nub (11 to fit and a spare) and
  the 2 line-to-line keys. **14.9 h, 381 g** (was 12.6 h, 361 g of PLA). Pauses before z 5.8 at 4.8 h
  and z 44.8 at 12.45 h, the same layers. Left nozzle; the right one gives the same plate.
- **The fit in the PETG G-code is the PLA slice's:** nubs A 6.944 / B 7.665 mm, the 11 pockets
  A 6.843–6.850 / B 7.564–7.569 mm, a 0.047–0.050 mm press a side. The 20 magnet pockets are open
  before their pause and covered after it, and the 11 key pockets are open and roofed.
- **What PETG changes:** the keys are untested in PETG (Ben's were PLA), and PETG is less stiff, so
  the press and the latch hold with less force; the magnets sit over a 70 °C bed instead of 55 °C;
  PETG oozes during a pause, so wipe the nozzle before resuming. Measurements for each are above.
- **The deck, rendered:** `bom/cad/render_deck_keys.py` → `bom/cad/deck-keys-3d.png`.
- **Files:** `bom/cad/deck_keys.py` (pockets; PETG density in the hold-down estimate), `cad_build_parts.py`,
  `copper/cad/cad_cu_cell.py` and their STEP/STL/JSON outputs; `copper/deck_cu.py`, `plot_deck_layout.py`
  and the three deck checks; `bom/h2d/make_h2d_plate.py` and its outputs; the READMEs, `bom.csv` and
  the guides.

### 2026-11-30: the clip-in deck keys on the H2D plate

From [Ben's request](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7294155975)
([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7294170690)): rebuild the
H2D plate with the new deck keys from
[byu-vcl#354](https://github.com/vertical-cloud-lab/byu-vcl/issues/354), and make sure they fit each
part with the 0.05 mm press (his comment says 0.5 mm; #354 and the stir modules use 0.05 mm a side).
- **The key** is byu-vcl's clip-in key, ported into `bom/cad/deck_keys.py`. It has the 10.4 mm pill
  Ben found fitted the deck's slots best, latch arms that clip under the deck, and the nub 0.05 mm a
  side over the parts' pockets. It is the same solid as byu-vcl's
  `deck_clip_key_v2_1_tri_w10.4_c0.1.step` (0.000 mm³ apart).
- **The pockets didn't change.** Measured from each part's STL, all 9 are A 6.85 / B 7.57 mm and
  2.1 mm deep. Put into each in the model, a key overlaps the part only in the 2.0 mm³ press band
  round its nub.
- **The plate:** the 10 old keys are replaced by 8 clip-in keys with the 0.05 mm nub (7 to fit and a
  spare) and 2 line to line, in case a pocket prints tight, as the lab's original vial holder's did
  in #354. They print latch end down, with three walls and 20 % infill, as Ben's tested keys did.
  38 pieces, 12.6 h, 361 g (was 12.3 h, 362 g), both pauses at the same layers, left nozzle.
- **The fit in the sliced G-code:** the 0.05 mm nubs come out A 6.944 / B 7.665 mm, the 7 pockets
  A 6.848–6.850 / B 7.564–7.569 mm, so the press is 0.047–0.050 mm a side in every pocket. The pills
  are 10.40 mm wide. The magnet and key pocket checks pass as before.
- **Still the tape under the tray and the cup block,** until bench test 1 shows the keys hold them.
  The keys now clip under the deck, but only each nub's 2 mm press holds a part to its keys.
- **Files:** `bom/cad/deck_keys.py`, `deck_keys.json`, `deck_clip_key.step/.stl`,
  `deck_clip_key_0.00.step/.stl` (the old `deck_key*.step/.stl` are gone), `plot_deck_keys.py` and
  `deck-keys.png`; `bom/h2d/make_h2d_plate.py`, both `.3mf` files, `plate.json` and `plate.png`;
  `bom/a1-mini/make_plates.py`; and the READMEs, `bom.csv` and the build guide.

### 2026-11-19: a stock reference instead of the custom one?

From [Ben's question](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7023569457) ([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7023578178)): could the cap take a standard
reference if the steel disc moved to a platform beside it, with the electrode standing out of the
top? Would that save money? The vendor quoted the custom one at $235 plus $15 shipping, with no
charge for the customization. **It would fit, but it saves nothing, so keep the current cap.**
- **The concept** is in [`copper/cad/README.md`](copper/cad/README.md#a-stock-reference-with-the-disc-on-a-side-platform-concept-2026-11-19),
  drawn by `copper/cad/ref_stock_concept.py` around the stock LF-2 (2.0 mm PEEK, 63 mm with a
  1 mm gold pin) under the PAW-V2 mount's STEP file.
  - With the cap 24 mm off the magnet's axis, the electrode clears the mount by 6.6 mm.
  - The electrode stands 44 mm above the magnet face, and the cap grows to 28 × 52 mm.
  - The lift is 24 mm off the magnet's axis.
  - The gold pin needs a socket and a jumper.
- **No saving.** A stock LF-2 costs the same as the custom one. The cheaper stock 2 mm references,
  WPI's Dri-Refs ($158–219), are by WPI's manuals not meant for measurements longer than a few
  minutes, and a spot holds the reference in seawater for about an hour.
- **B19 is now $235** in the BOM, with $15 of shipping not counted, as for every other row.
  - Still to get: $1,077.10 plus the C95800 quote (was $1,103.10).
  - The stirrer order list: $1,770.71 (was $1,796.71).
  - The BOM's "electrodes, both alloys": $616 (was $642).
  - "Aluminium, running, with option 1": $1,580 (was $1,606).
- **Files:** `copper/cad/ref_stock_concept.py`, `ref_stock_concept.json`, `ref-stock-concept.png`
  and `README.md`. Also `bom/bom.csv` (B19), `bom/README.md`, `bom/totals.json`,
  `stirrers/order_list.py`, `order-list.csv`, `order-totals.json` and `stirrers/BOM.md`.

### 2026-11-17: the polishing liquids on hand (1 µm alumina, 0.1 µm diamond)

From [Ben's question](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6963040371)
([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6963046774)):
the lab has 1 µm alumina and 0.1 µm diamond. Are B30 and B32 still needed? **B30 is, B32 isn't.**
- **B30, the 1 µm diamond ($35): still to buy.** Neither liquid can do its step.
  - The alumina is the SOP's Step 5 abrasive, for aluminium. On copper its residue is Al, which
    EDS and the NAB tubes measure, and no blank catches grains pressed into the face. NIST's
    microprobe lab avoids alumina for the same reason
    ([Geller and Engle 2002](https://doi.org/10.6028/jres.107.051)).
  - The 0.1 µm diamond is too fine to follow the SiC papers. The SOP already warns that even
    1 µm to 0.1 µm may be too big a step.
- **B32, the colloidal silica ($29): optional now.** Copper's polish ends on the lab's 0.1 µm
  diamond instead, on a second Mark V cloth.
  - That is the size NIST asks for on copper ("requiring 0.1 µm to finish"), and the SOP's own
    last step for aluminium, so one finish serves EDS on both.
  - c1-05's baseline ended on colloidal silica, but c1-05 found no study that compared finishes on
    these alloys. Silica also takes off the last smeared layer chemically. Diamond leaves it
    thinner but doesn't remove it. That is for the finish arms to test (protocol §5), with B32 if
    a silica arm is wanted.
- **If the 0.1 µm diamond is the SOP's film,** not a liquid, it still works. Give each copper alloy
  an unused film, and run it as SOP Step 7 does. Aluminium's films stay with aluminium.
- **Totals** (from the scripts: Python ran this time). Still to get: $1,103.10 plus the C95800
  quote, down from $1,132.10. The stirrer order list is $1,796.71, down from $1,825.71. In the
  BOM, "copper adds" is $838 (was $867) and "copper, optional" $813 (was $784).
- **The scripts confirm the hand edits.** Before this change, `bom_totals.py` reproduced
  `totals.json` exactly, and `order_list.py` reproduced `order-list.csv` apart from the line
  endings of two rows.
- **Files:** `copper/protocol.md` §1 and §5, `copper/test-matrix.csv` (F1), `bom/bom.csv` (B29–B33,
  H07, and a new H12), `bom/README.md`, `bom/totals.json`, `stirrers/order_list.py`,
  `order-list.csv`, `order-totals.json` and `stirrers/BOM.md`.

### 2026-11-17: the H2D print file, re-sliced for the left nozzle

From [Ben's request](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6962590447)
to bring the H2D print file over to this PR.
- **The files were already on this branch.** This PR is stacked on #180, so it has every file #180
  has. GitHub's *Files changed* tab lists only what this PR changes. Re-slicing puts the plate's
  files in this PR's diff.
- **What changed:** the print now goes on the left nozzle, the default for a single-filament print.
  The project's plate is set to the left nozzle as well. Under Bambu Studio's "Auto For Flush"
  setting, it went back to the right nozzle whenever the project was sliced again.
- **What didn't:**
  - the parts, the layout and the settings;
  - 12.3 h and 362.49 g (119.6 m);
  - the pauses: before z 5.8, 4.2 h in, and before z 44.8, 10.4 h in with 1.9 h left.
- **Checks:** Python was blocked, so an awk script made them. On the 9 November file it gives the same
  numbers as `make_h2d_plate.py`. On the new file:
  - every extrusion is inside x 49.2–313.7 and y 20.2–295.6 mm, within the left nozzle's reach
    (x 0–325);
  - the 20 magnet pockets are 2.26 mm from the nearest plastic before their pause, and 0.17–0.19 mm
    after it;
  - the 7 key pockets are open at mid-depth and roofed above, as before.
- **Still no preview picture in the sliced file.** The slicer renders it with OpenGL, and that
  failed both under a virtual X display and under a headless Wayland compositor.
- **Files:** in `bom/h2d/`, `h2d-corrosion-all.gcode.3mf`, `h2d-corrosion-all.3mf`, `plate.json`,
  `make_h2d_plate.py` (`PRINT_WITH = 1`, and the plate's own setting) and the README.

### 2026-11-17: the polishing cloths on hand (Mark V MCR12)

From [Ben's question](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6962338430)
([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6962345645)):
the lab has Mark V MCR12 cloths (micro rayon, white, 12 in PSA, 10 a pack). Are they enough for
the copper tests? **Yes, as the cloths. Copper still needs two liquids for them.**
- **What they are.** Mark V calls them a ["final polish white color low nap cloth used with
  Diamond or Alumina for soft materials"](https://markvlab.com/polishing-cloths/product/1143-micro-rayon-white-cloth-12-psa-10-pkg).
  They do the job of both PACE pads in the BOM: ATLANTIS (B31), a low-nap pad for 1 µm diamond,
  and NAPPAD (B33), a high-nap final pad.
- **What goes on them: 1 µm diamond (B30, $35), then colloidal silica (B32, $29).** That is the
  protocol's baseline (§1, from Edison's c1-05). So the 0.1 µm film (B29, $265) is now optional.
- **No alumina on copper.** That rules out both the SOP's 1 µm alumina and the 0.05 µm alumina
  that ends [PACE's copper procedure](https://metallographic.com/guides/copper-and-copper-alloys-preparation).
  - Its residue is Al, which EDS and the NAB tubes measure, and the cathodic series is read from
    where Al release stops.
  - Grains pressed into the face reach no blank: S4's fixture blank is PTFE.
  - Diamond leaves carbon and silica leaves Si, and copper's measurements include neither.
  - Cu–Ni gets the same polish, because the finish and the alloy never change together.
- **Six cloths:** one per alloy and abrasive, as the SOP does with its pads. Count the unused ones.
  Cloths already used on aluminium stay with aluminium. Another 10 are $94 from Mark V.
- **Ask the polishing lab first** whether it has 1 µm diamond or colloidal silica. The SOP's EBSD
  polish uses colloidal silica on the vibratory polisher.
- **Totals.** Still to get: $1,132.10 plus the C95800 quote, down from $1,333.10. The stirrer order
  list is $1,825.71, down from $2,026.71. In the BOM, "copper adds" is $867 (was $1,068) and
  "copper, optional" $784 (was $788).
- **Files:** `copper/protocol.md` §1, `bom/bom.csv`, `bom/README.md`, `bom/totals.json`,
  `stirrers/BOM.md`, `stirrers/order_list.py`, `order-list.csv` and `order-totals.json`. Python
  still couldn't run, so the outputs were edited by hand and the sums checked with awk.

### 2026-11-16: which grade of tube (B36)

From [Ben's question](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6931531023)
([the reply](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6931538613)):
Fisher's 500-packs of the 0.5 mL Safe-Lock tube are $147.84 in Eppendorf Quality, $188 in Forensic
DNA Grade and $193 in PCR clean. **Buy Eppendorf Quality, colorless (05-402-18).**
- **The dearer grades don't help ICP-MS.** In
  [Eppendorf's purity-grade guide](https://usascientific.com/cms/files/Epp_Purity.pdf), PCR clean and
  Forensic DNA Grade lots are certified free of human DNA, DNase, RNase and PCR inhibitors. No grade
  is tested for metals.
- **Eppendorf's metal numbers.** Its
  [certificate 0012602500-04](https://cdn.shopify.com/s/files/1/2245/7875/files/Eppendorf_Consumables_Certificate-Quality-Conformity-Eppendorf-Tubes-Trace-metal.pdf)
  (2020, a distributor's copy) gives typical values, not lot by lot. Safe-Lock tubes were filled with
  concentrated nitric acid for 1 h. For the 0.5 mL tube: Cu below 0.1 µg/L; Ni, Mn, Cr and Pb below
  0.05 µg/L; Zn below 1 µg/L; Al 3 µg/L. A full tube would then hold under 0.05 ng of Cu.
  - The ICP-MS needs about 0.42 ng of Cu in one of our tubes to see it: 0.13 µg/L in 3.2 mL after the
    10× dilution.
  - A fresh spot puts 290–580 ng of Cu in its tube ([`copper/protocol.md` §6](copper/protocol.md#6-icp-ms-the-sample-and-its-blanks)).
  - Al is the one metal it found, up to 1.5 ng a tube. That matters only for Al on NAB, and the
    fixture blank measures it.
- **Colorless, not colored.** Blue and green plastics are usually tinted with copper phthalocyanine.
- **The price.** $147.84, not the $108.90 the BOM had from a 2026-10-19 search snippet (Fisher's
  site blocks the runner). Still the 500: $0.30 a tube, against $0.44 for Chem Stores' 100.
- **The pre-leach** in protocol §6 may not be needed. Run the two tube blanks (Measurements, on the
  deck) and decide from them. The protocol now says so.
- **Totals.** Still to get: $1,333.10 plus the C95800 quote, up from $1,294.16. The stirrer order
  list is $2,026.71, up from $1,987.77. In the BOM, the aluminium shakedown is $371 and option 1
  running $1,606. "Copper adds" stays $1,068, since B36 counts under both alloys.
- **Files:** `bom/bom.csv`, `bom/README.md`, `bom/totals.json`, `stirrers/BOM.md`,
  `stirrers/order_list.py`, `order-list.csv` and `order-totals.json`, and `copper/protocol.md` §6.
  Python still couldn't run, so the outputs were edited by hand and the sums checked with awk.

### 2026-11-16: what the lab has, and Chem Stores' prices

From [Ben's comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-6930927185).
**No print file changes.**
- **On hand:**
  - **B09:** the capper's steel discs. PANDA-BEAR's `VialCap16mm.step` has a Ø25.4 × 0.5 mm recess on top,
    and the electrode cap's recess copies it, so a disc that fits a vial cap fits the electrode
    cap. *Correction:* the entry below said the capper's discs were cut smaller, for the vial caps.
    They aren't. The cap's pull numbers assume a 1.0 mm disc, so measure one. At 0.5 mm the
    electromagnet still pulls about 5.7 N, 2.3 times the 2.44 N the cap needs out to a 0.18 mm gap
    (`cad_check.py`'s model).
  - **B13 and B18:** the inserts and JST pairs from ME order 13518.
  - **B47 and B48:** the #46 drill and an end mill, at BYU's Prototyping lab. Use a 7 mm or 1/4 in
    end mill, and take 0.05 mm at most off the counterbore's ceiling. Each 0.1 mm cuts the
    O-ring's squeeze from 21 % to about 16 %.
- **Chem Stores' prices:**
  - **B41:** the nitric acid comes from Chem Stores, at $119.66 against $193.
  - **B39:** Sigma's 100 g ($78.10) rather than Chem Stores' 500 g ($102.82), unless shipping
    closes the gap.
  - **B36:** the 500 ($108.90) rather than Chem Stores' 100 ($43.86). A night takes about 9 tubes,
    so the R1–R3 calibration alone uses about 108.
- **Totals:** the stirrer order list comes to $1,987.77, down from $2,072.79. The BOM's "copper
  adds" is now $1,068 and the aluminium shakedown $332.
- **Files:** `bom/bom.csv`, `bom/README.md`, `bom/bom_totals.py` → `totals.json`,
  `stirrers/BOM.md`, `stirrers/order_list.py` → `order-list.csv` and `order-totals.json`, and
  `build-guide.md`. Python couldn't run in that session, so the two JSON files and the order list
  were edited by hand and the sums checked with awk. Rerun both scripts to confirm.

### 2026-11-16: the build PR opened

Opened from #180's branch, with the status above. Two changes to the BOM came with it:
- B01–B04: the Filters4You substitute is marked not used, after the $157 quote (Ben, 2026-11-13).
- B06: the CSV's note and the README's table row still said to open the cap's pin holes to
  1.3 mm, which the 2026-11-09 datasheet check had corrected. Both now give the counterbore.
