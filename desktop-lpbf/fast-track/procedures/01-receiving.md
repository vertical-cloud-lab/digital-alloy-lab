# P-01 Receiving and inspection

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 0:19:53 (beat 1.0101): "No receiving procedure in the repo yet".
> Reviewers: EHS (the cylinders, the powder and the other hazardous receipts, §6), the LSO (the laser's arrival, §5.1),
> and whoever places the orders (claims and returns, §4).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: every number says where it comes from: *source* (a file or page, named), *model* (a calculation in the repo)
or *estimate* (a judgment, to be checked).

## 1. Scope

Every delivery for FT-1 and the states before it (S1, S2, FT-0), from the order list the every-step video's chapter 1
walks through ([`../video/every-step/ch1/order-path.csv`](../video/every-step/ch1/order-path.csv): 407 lines,
*source*) and [`../parts.csv`](../parts.csv). It builds on the winter-break plan's receiving rows
([`../shop/break-plan.md`](../shop/break-plan.md), "Work that needs no shop"): a receiving shelf with bins labeled by
`parts.csv` id, pick-up and freight points, photos and a point-of-view video of each delivery, and the used one-offs
unboxed the day they land.

Under the $35,000 hardware cap (issue 544), what comes first is parts.csv's `now` rows and the lines bought in place
of cut ones ([`../budget-35k/adds.csv`](../budget-35k/adds.csv)); parts.csv's `phase` column says which. A `later`
row comes through this same procedure when it is bought.

Not in this procedure (other threads own them):

- **The receiving address and the storage plan** for each kind of part: the remaining-gaps run for ordering
  (issue 476's follow-ups). Until it lands, §3 uses the break plan's pick-up points and the chapter 1 video's
  "where it goes" list (beat 1.0119).
- **What to buy, and when:** the order list (PR 466, [`../shop/order-now.md`](../shop/order-now.md)).
- **The build powder:** it isn't on any order list yet (GAPS.md, chapter 1, 0:17:36). §6.2 says how a can of powder is
  received once someone orders one.

## 2. Roles

| Role | Who | Does |
|---|---|---|
| Receiving lead | the person the break plan assigns to receiving on that day | picks up, opens, counts, checks, logs and shelves every box (§3-§5) |
| Orderer | whoever placed the order (on the card, or through ME Orders) | answers for shortages, damage claims and returns (§4) |
| Part owner | the person whose subsystem the part belongs to (the CAD owner for a measure-on-arrival part) | takes the measurements in §5.2 and redraws the part |
| EHS | BYU's EHS office | says where cylinders, powder and other hazardous receipts may go, and when (§6) |
| LSO | BYU's laser safety officer | registers the laser; nothing powers it until then (§5.1) |

## 3. Before the first box

1. Set up the receiving shelf in CB 154 with bins labeled by `parts.csv` id (break plan, "CB 154 prep").
2. Print or open the receiving log ([`forms/receiving-log.csv`](forms/receiving-log.csv)). One row per order line.
3. Have to hand: a box cutter with a retracting blade; calipers (0-150 mm, 0.01 mm); a phone camera; masking tape and a
   marker for labels; nitrile gloves and lens tissue for optics; an ESD mat and wrist strap for boards; zip bags.
4. Know where each kind of part goes (beat 1.0119, *estimate* until the storage plan lands):
   - raw stock, gauges and the 80/20 ends to be tapped: the shop, 117 EB;
   - everything else: CB 154, sorted by the state that first needs it (S1, S2, FT-0, FT-1);
   - the argon cylinder (one rented size 300, G2): strapped in S22's wall bracket in CB 154 (§6.1). The gas stand
     (G10b) is `later`, bought only if EHS wants the cylinders on a stand (`budget-35k/README.md` cut 21);
   - the laser: in its crate until S1's bench is up, unpowered until the LSO's registration (§5.1);
   - powder: not ordered yet; when it comes, sealed, in the atomizer's powder storage in CB 154 (§6.2).
5. Pick-up points, as the break plan has them (*source*, 2026-12-16): packages at 350 EB; freight over 70 lb (the
   laser, the bench, and probably the chiller: 30-40 kg, *estimate* in `budget-35k/adds.csv` A21) at the ELLB freight
   dock. Whether 350 EB takes packages on Dec 21-23 and Dec 28-30 is still an
   open question in the break plan.

## 4. Every box

1. **Before signing for freight,** walk round the crate or pallet. Note any crushed corner, hole, wet patch or tipped
   tilt indicator on the carrier's delivery receipt **before** signing it, and photograph it with the label in frame.
   A claim for damage the receipt doesn't mention is hard to make afterwards (common carrier practice, *estimate*).
2. **Photograph the outside** with the shipping label legible, then start the point-of-view video (break plan).
3. **Open with the box cutter,** blade shallow, cutting away from yourself, along the tape only.
4. **Count every line** against the packing slip **and** against the order (the vendor's part number in
   `order-path.csv`). A part number that differs is a wrong part, even if it looks the same.
5. **Look for damage:** dents, bent pins, cracked housings, chipped glass, loose parts rattling in a sealed unit.
   Photograph any damage with the label in frame. Keep all the packing until a claim or return is settled.
6. **Log it:** one row per order line in the receiving log (date, vendor, order, carrier and tracking, `parts.csv` id,
   part number, quantity ordered and received, condition, photo file names, where it went, who).
7. **Label and shelve:** tape a label with the `parts.csv` id on each part, or on its bag, and put it in its bin.
   **Fasteners stay in their bags until they are used** (beat 1.0101, *source*).
8. **The same day, tell the orderer** of any shortage, wrong part or damage, with the log row and the photos. The
   orderer opens the claim or the return.
9. **Return windows start at delivery.** Write the last day of each window in the log's `return_by` column. The used
   one-offs' windows are 30 days (*source*: parts.csv L1, L3, L4, L5b and G5, read 2026-12-11; for the used Zaber
   recoater, `budget-35k/adds.csv` A17).

## 5. Checks beyond the count, by part

### 5.1 The used one-offs: unbox the day they land, test inside the window

The laser, the scan head, the f-theta lens, the scan card and the trace O₂ analyzer are used, and each has a 30-day
window (*source*: parts.csv, read 2026-12-11; for the card, "buyer pays return shipping"). Under the $35,000 plan the
recoater is used too: a Zaber X-LSM150A from eBay, the last unit, 30-day returns with the buyer paying the return
shipping (*source*: `budget-35k/adds.csv` A17). Unbox each the day it lands and check it while it can still go back
(break plan). The checks below are the chapter 1 video's (its
`build_storyboard.py`, `CHECKS`), with the source each names.

| Line | Part | Check on arrival | Label | Then |
|---|---|---|---|---|
| L1 | IPG YLR-400-SM-EOS fiber laser, used, about 100 lb crate (*source*: execution-plan.md) | The rating label: maker, date, 200-240 VAC 10 A; the IPG warranty seals in place | source (parts.csv L1) | Leave it crated until S1's bench is up. **No power until the LSO has registered the laser and the laser's own 208/240 V circuit exists** (beat 1.0119; the circuit is open with Facilities) |
| L1 | (same) | Hours and any test record, read over RS-232 | source (sourcing 2026-12-11 §7) | Needs the laser powered: it waits for the LSO and the circuit, so it may fall outside the window. Ask the seller to send the hours and a test log before shipping (day0 README §4) |
| L1 | (same) | The collimator on the fiber: measure its diameter before MK-22b's bore is cut. Drawn Ø27.4 mm, +2.1/−1.8 | source / model (laser-optics FIDELITY) | Keep the fiber's end cap on; don't uncoil the fiber. Bend radius no tighter than 200 mm (*source*: maintenance plan, weekly checks) |
| L1 | (same) | Rear plugs (interlock, modulation, analog) and front features, which the CAD scaled from photos | source (README §3.10a) | Photograph each connector straight on, with a ruler in frame |
| L1 | (same) | Full power into the dump at S2, inside the 30-day guarantee | source (order-now.md §1a) | That is commissioning (chapter 6), and it needs the LSO, the laser's circuit and the chiller first. The chiller (a TEYU CW-6000DN in the `now` set, `budget-35k/adds.csv` A06, in place of L10w) runs on its own 120 V 20 A circuit, which is Facilities' work too (*source*: `budget-35k/README.md`, "Cooling"). If they can't happen inside 30 days, tell the orderer now: the window may need extending with the seller |
| L3 | SCANLAB hurrySCAN 25, used | Aperture 25 mm, water cooling, the input stack (turret, 45° mirror block) | source (day0 §4) | Handle the mirrors' housing closed; cap the aperture |
| L3 | (same) | The correction table or calibration sheet: does it come with the head? | gap (day0 §4) | If not, log it and tell the orderer |
| L3 + L5b | the head and the card | Test them as a pair, inside both return windows | source (order-now.md §1a) | Bench test on the PC with the guide laser only, or no laser (chapter 6, S1) |
| L4 | f-theta lens, f = 254 mm, 1064 nm, used | f = 254 mm, 1064 nm, M85 x 1 thread to the head | source (order-now.md §1a) | Gloves, by the edges, caps on both faces |
| L4 | (same) | 30-day warranty: measure the head's own objective with the guide laser first | source (order-now.md §1a) | Needs S1's guide-laser check inside 30 days |
| L5b | SCANLAB RTC4 PCIe, used | The card's revision; the D-subs' heights on the bracket | source (electronics FIDELITY) | ESD mat and strap; back in its bag |
| L5b | (same) | PCIe, not PCI; driver package and `.ctb` files with it? | gap (day0 §4) | Log what came; SCANLAB's public RTC4 package has the 64-bit DLL (day0 §4) |
| G5 | Alpha Omega Series 3000 trace O₂ analyzer, used | The chapter 1 video's checks give none ("no arrival check is written yet"). Proposed here: the model and range on its label; the cell's part number and any install date (cells last 3-4 to 24 months, *source*: chapter 8, beat 8.0055); power it on the bench in room air and see that it reads over-range and shows no cell fault | estimate (this draft) | A cell that reads low in room air is spent: log it before the window closes. Zeroing on dry argon is commissioning. In service the cell must never see air ([README](README.md) §4 finding 10): read the manual on air exposure before this check (*gap*: not read yet) |
| A17 (M1d's substitute) | Zaber X-LSM150A linear stage, used, eBay 257294464067 (*source*: `budget-35k/adds.csv` A17) | The label's model code; 152.4 mm travel; the built-in controller. Home it and run it end to end from Zaber Launcher, on its 48 V supply (C5) and the X-USBDC (M1e) | source (adds.csv A17) / estimate (the run test) | No encoder and 26 mm/s at most are known (*source*: `budget-35k/README.md`, "Motion"). A carriage that sticks, grinds or won't home goes back. The import fee is due before delivery (A19): the orderer pays it |

### 5.2 Measure on arrival (README §3.10a, issue 364)

The parts the CAD drew from photos or estimates are measured when they arrive, **before anything is cut to fit
them**. The list is README §3.10a's (*source*); the chapter 1 video shows it at 0:20:08. Record each measurement in
the part's `FIDELITY.md` and in the receiving log's `notes`, and tell the part owner, who redraws it (grade C to B).

| Line | What | Measure |
|---|---|---|
| L1 | the collimator on the fiber | its diameter, before MK-22b's bore is cut (drawn Ø27.4) |
| L1 | the laser's chassis | rear plugs and front features |
| L9 | the beam dump's banjos | the eye, the bolt's head, the hose's outside over the barb |
| H1 | the KT-CP0013 cartridges' leads | the sleeve's and the braid's diameters, the sleeve's length (they set the 7.0 × 3.5 lead groove) |
| G10b | the Justrite 35306 stand (`later`: only if EHS wants the cylinders on a stand, `budget-35k/README.md` cut 21) | the panel's height and holes, the bracket's height and depth |
| G1b and the header | the Harris 9103310 header, its 9103308 bracket, the 25GX regulator and the outlet's three Harris parts (the header, its bracket and its pigtails are G2b's: they wait for the College of Engineering's industrial hygienist, §6.1) | the valve's CGA 580 height over the pipe, the bracket's legs and holes, the bodies' and fittings' lengths |
| G8 | the Alpha Omega PMP-24 sample pump (`later`: only if the box can't push the trace analyzer's sample, cut 15) | its outline, unless the maker sends a drawing |
| C1 | the refurbished Dell OptiPlex 7060 tower (`budget-35k/adds.csv` A20, in place of C1's new Dell) | the slot plane's depth behind the panel; the board's face |
| L5b | the used RTC4 | its revision; the D-subs' heights |
| C5 | the Zaber PS14S-48V37 supply | the label's model code, the feet, the DC boot; both cords' lengths (1.8 m drawn, *estimate*) |
| A17 (M1d's substitute) | the used Zaber X-LSM150A | its envelope and mounting holes against the drawn X-LSM150B-E03, before the deck's brackets are fitted (PR 484 found the two STEP envelopes the same, *source*: `budget-35k/README.md`, "Motion") |
| A07-A16 (M2's substitute) | the BYU-built screw piston's bought parts | the ball screw's length and end machining, the nut housing, the rails' and blocks' holes, the motor's flange: before the piston's base plate, carrier, motor bracket and rail base are made at BYU in January (*source*: `budget-35k/README.md`, "Motion") |
| MON8 | the PicoScope 4824A (`later`: after first coupons) | the depth, the bumpers, the frames' depth, the recess, the BNC necks, the grooves |
| MON8b | the L-com CA3A-90UB-1M cable (`later`, with MON8) | which way "up" is, against the scope's port |
| MON6 | one Labfacility XE-3450-001 patch thermocouple (`later`: after first coupons) | its outline |

### 5.3 Everything else, by kind

| Kind | Check | Label |
|---|---|---|
| Optics: window L8b and its two cover slides, filters | Nitrile gloves, by the edges. Hold to a light: no chips at the edge, no scratches in the clear aperture. Mark which side is coated if it isn't marked. Back in its own packing until fitted | estimate |
| Electronics: PC, Pi, HATs, supplies, the opto board, the piston's Teensy 4.1 and AS5311 board | On the ESD mat. The model code on the label against the order; no bent pins. Back in its anti-static bag | estimate |
| Stages: the used Zaber X-LSM150A recoater (A17; the X-LSM150B, M1d, is `later`) | Model code, travel and cables against the order; then §5.1's run test. Keep any shipping lock in until it is mounted; don't force a carriage by hand | estimate |
| The screw piston's bought parts (A07-A16; the Zaber X-VSR20A, M2, is `later`) | Each against the order, the ball screw kit's 200 mm length included (A07's note says to check it). Leave the MGN12 blocks on their rails: a block slid off can shed its balls | source (adds.csv) / estimate |
| The chiller (TEYU CW-6000DN, 110 V 60 Hz: `budget-35k/adds.csv` A06, in place of L10w) | The label's model and voltage against the order; no dents or leaks; keep it upright. No power until its own 120 V 20 A circuit exists (Facilities' work, `budget-35k/README.md`, "Cooling") | estimate / source |
| The box (E1) | The door, the latches and the walls before any hole is cut (chapter 2) | estimate |
| 80/20 lengths (E4) | Every length against the cut list. Ordered cut only, their ends are untapped: they go to the shop to be tapped | estimate / source (order-now.md §9) |
| Raw stock | Alloy, temper and size on the label or the cert against the order; to the shop, 117 EB | estimate |
| Made pieces from outside (SendCutSend, OSH Cut, Xometry) | Deburr and check each piece against its drawing; tap MK-09g's three M5 holes by hand (break plan, bench work). Xometry's T3 block (MK-24-S, `budget-35k/adds.csv` A22): the bore and the overflow slot against the drawing, before BYU drills its heater and thermocouple holes | source (break plan; adds.csv A22) |
| Fasteners | Count bags, not screws: the bag label against the order. Bags stay sealed | source (beat 1.0101) |

## 6. Hazardous receipts

**Ask EHS first** where each of these may go (questions EHS-R1 to EHS-R3 in [`questions-ehs-lso.md`](questions-ehs-lso.md)).
Until EHS answers, cylinders and powder wait for EHS's review, as the chapter 1 video says (beat 1.0119).

### 6.1 Compressed gas cylinders (argon G2; G2b and the 17 % O₂ bump-test cylinder S23 when they come)

The `now` set rents one size-300 argon cylinder (G2), for the Ø40 bed. The T3 bed's second cylinder and its
two-cylinder header (G2b) wait until the College of Engineering's industrial hygienist clears a second cylinder on a
manifold. The bump-test kit (S23) is `later`, bought before the room O₂ monitor's first scheduled bump test (within
the first month); until then, borrow EHS's test gas (question EHS-O1). (*Source*: `budget-35k/README.md` and
parts.csv's `phase_when`.)

1. Check the label (argon, the grade ordered; for S23, 17.0 % O₂ in nitrogen as listed), the valve's protective cap,
   and the cylinder's test-date stamp. Refuse a cylinder with no cap, a damaged valve or no label.
2. Move cylinders only on a cylinder cart, capped.
3. **Strap each argon cylinder to the wall at once**, twice, at about 1/3 and 2/3 of its height, on the S22 brackets
   (*source*: README §3.7a; BYU's lab safety program as cited there). Never leave one free-standing, even for a minute.
4. Log the cylinder's serial number in the receiving log, so the gas supplier's rental can be traced.
5. Keep the safety data sheet (SDS) for each gas with the lab's SDS file (§6.3).
6. **If it goes in the inert-gas booth,** count first: the booth takes at most two argon or nitrogen cylinders, not
   manifolded, and no dewar, or ask first, and FT-1's count toward the atomizer's two (*source*: the College of
   Engineering's industrial hygienist, Oct 8, issue 190, as `budget-35k/README.md` "Kept" quotes it).

### 6.2 Aluminum powder (when it is ordered)

1. **Do not open the can.** Check that its seal is intact and the label names the alloy, the lot, the size cut, the net
   weight and the maker; check that a certificate of analysis came with it. Photograph the label.
2. Log the lot number and the net weight. The lot record (PR 266's `powder-spec.md` §8, not on this branch) starts here.
3. Put it, sealed, in the atomizer's powder storage in CB 154 (*source*: `budget-35k/README.md` cut 17: "the 1 kg
   bottle stays sealed in the atomizer's powder storage"). S21's own cabinet isn't bought: it comes only if EHS asks
   for a cabinet of the machine's own (question EHS-R2); S21's steel cans are still bought, for spent powder. Away
   from water, acids and oxidizers (*source*: PR 266's `safety.md` §7.3).
4. **The room's inventory counts from here:** anyone storing 5 lb or more of the powder notifies the local emergency
   response agency and keeps a written emergency plan (*source*: NFPA 660 22.10.1.1, as README §3.7 cites it). Add
   the can's net weight to the powder inventory ([`forms/powder-log.csv`](forms/powder-log.csv), P-07f §2).
5. A damaged or open can: don't move it more than needed. Treat it as a spill ([P-07b](07b-spill-response.md)) and tell EHS.

### 6.3 Other hazardous materials

Isopropanol (for the cover slides), the Class D agent (S19, Met-L-X: not reactive, but keep its SDS), and any
cleaner: log the SDS with the lab's SDS file and store each as BYU's chemical hygiene plan says. Where the lab's SDS
file lives is a question for EHS (EHS-R3).

## 7. Records

- The receiving log ([`forms/receiving-log.csv`](forms/receiving-log.csv)): one row per order line, kept with the
  machine's records ([P-06c](06c-training-records.md) §4).
- Photos and the point-of-view videos: named `<date>_<vendor>_<parts.csv id>_<n>.jpg`, kept where the team keeps the
  build videos (the break plan's "photos and a POV video of each").
- Measurements: in the part's `FIDELITY.md`, and a note in the log.

## 8. What this draft doesn't settle

- The receiving address and storage plan (the remaining-gaps run for ordering).
- Whether CB 154's building is open to the team over the break, and whether 350 EB takes packages (break plan,
  open questions).
- Whether the laser's 30-day guarantee can cover a full-power test, which needs the LSO's registration and two
  circuits first, the laser's and the chiller's (§5.1). Ask the seller before shipping (day0 README §4).
- Where hazardous receipts go, and the SDS file (EHS-R1 to EHS-R3).
- Whether the T3 bed's second cylinder and its header (G2b) may come: the College of Engineering's industrial
  hygienist (§6.1).
