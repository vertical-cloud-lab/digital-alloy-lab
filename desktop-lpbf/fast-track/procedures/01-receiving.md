# P-01 Receiving and inspection

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 0:19:53 (beat 1.0101): "No receiving procedure in the repo yet".
> Reviewers: EHS (the cylinders, the powder and the other hazardous receipts, §6), the LSO (the laser's arrival, §5.1),
> and whoever places the orders (claims and returns, §4).

Labels: every number says where it comes from: *source* (a file or page, named), *model* (a calculation in the repo)
or *estimate* (a judgment, to be checked).

## 1. Scope

Every delivery for FT-1 and the states before it (S1, S2, FT-0), from the order list the every-step video's chapter 1
walks through ([`../video/every-step/ch1/order-path.csv`](../video/every-step/ch1/order-path.csv): 407 lines,
*source*) and [`../parts.csv`](../parts.csv). It builds on the winter-break plan's receiving rows
([`../shop/break-plan.md`](../shop/break-plan.md), "Work that needs no shop"): a receiving shelf with bins labeled by
`parts.csv` id, pick-up and freight points, photos and a point-of-view video of each delivery, and the used one-offs
unboxed the day they land.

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
   - argon cylinders: strapped on the S22 wall brackets in CB 154 until the gas stand (G10b) is up (§6.1);
   - the laser: in its crate until S1's bench is up, unpowered until the LSO's registration (§5.1);
   - powder: not ordered; stored as EHS says (§6.2).
5. Pick-up points, as the break plan has them (*source*, 2026-12-16): packages at 350 EB; freight over 70 lb (the
   laser, the bench) at the ELLB freight dock. Whether 350 EB takes packages on Dec 21-23 and Dec 28-30 is still an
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
   one-offs' windows are 30 days (*source*: parts.csv L1, L3, L4, L5b and G5, read 2026-12-11).

## 5. Checks beyond the count, by part

### 5.1 The used one-offs: unbox the day they land, test inside the window

The laser, the scan head, the f-theta lens, the scan card and the trace O₂ analyzer are used, and each has a 30-day
window (*source*: parts.csv, read 2026-12-11; for the card, "buyer pays return shipping"). Unbox each the day it lands
and check it while it can still go back (break plan). The checks below are the chapter 1 video's (its
`build_storyboard.py`, `CHECKS`), with the source each names.

| Line | Part | Check on arrival | Label | Then |
|---|---|---|---|---|
| L1 | IPG YLR-400-SM-EOS fiber laser, used, about 100 lb crate (*source*: execution-plan.md) | The rating label: maker, date, 200-240 VAC 10 A; the IPG warranty seals in place | source (parts.csv L1) | Leave it crated until S1's bench is up. **No power until the LSO has registered the laser and the laser's own 208/240 V circuit exists** (beat 1.0119; the circuit is open with Facilities) |
| L1 | (same) | Hours and any test record, read over RS-232 | source (sourcing 2026-12-11 §7) | Needs the laser powered: it waits for the LSO and the circuit, so it may fall outside the window. Ask the seller to send the hours and a test log before shipping (day0 README §4) |
| L1 | (same) | The collimator on the fiber: measure its diameter before MK-22b's bore is cut. Drawn Ø27.4 mm, +2.1/−1.8 | source / model (laser-optics FIDELITY) | Keep the fiber's end cap on; don't uncoil the fiber. Bend radius no tighter than 200 mm (*source*: maintenance plan, weekly checks) |
| L1 | (same) | Rear plugs (interlock, modulation, analog) and front features, which the CAD scaled from photos | source (README §3.10a) | Photograph each connector straight on, with a ruler in frame |
| L1 | (same) | Full power into the dump at S2, inside the 30-day guarantee | source (order-now.md §1a) | That is commissioning (chapter 6), and it needs the LSO and the circuit first. If they can't happen inside 30 days, tell the orderer now: the window may need extending with the seller |
| L3 | SCANLAB hurrySCAN 25, used | Aperture 25 mm, water cooling, the input stack (turret, 45° mirror block) | source (day0 §4) | Handle the mirrors' housing closed; cap the aperture |
| L3 | (same) | The correction table or calibration sheet: does it come with the head? | gap (day0 §4) | If not, log it and tell the orderer |
| L3 + L5b | the head and the card | Test them as a pair, inside both return windows | source (order-now.md §1a) | Bench test on the PC with the guide laser only, or no laser (chapter 6, S1) |
| L4 | f-theta lens, f = 254 mm, 1064 nm, used | f = 254 mm, 1064 nm, M85 x 1 thread to the head | source (order-now.md §1a) | Gloves, by the edges, caps on both faces |
| L4 | (same) | 30-day warranty: measure the head's own objective with the guide laser first | source (order-now.md §1a) | Needs S1's guide-laser check inside 30 days |
| L5b | SCANLAB RTC4 PCIe, used | The card's revision; the D-subs' heights on the bracket | source (electronics FIDELITY) | ESD mat and strap; back in its bag |
| L5b | (same) | PCIe, not PCI; driver package and `.ctb` files with it? | gap (day0 §4) | Log what came; SCANLAB's public RTC4 package has the 64-bit DLL (day0 §4) |
| G5 | Alpha Omega Series 3000 trace O₂ analyzer, used | The chapter 1 video's checks give none ("no arrival check is written yet"). Proposed here: the model and range on its label; the cell's part number and any install date (cells last 3-4 to 24 months, *source*: chapter 8, beat 8.0055); power it on the bench in room air and see that it reads over-range and shows no cell fault | estimate (this draft) | A cell that reads low in room air is spent: log it before the window closes. Zeroing on dry argon is commissioning |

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
| G10b | the Justrite 35306 stand | the panel's height and holes, the bracket's height and depth |
| G1b and the header | the Harris 9103310 header, its 9103308 bracket, the 25GX regulator and the outlet's three Harris parts | the valve's CGA 580 height over the pipe, the bracket's legs and holes, the bodies' and fittings' lengths |
| G8 | the Alpha Omega PMP-24 sample pump | its outline, unless the maker sends a drawing |
| C1 | the Dell tower | the slot plane's depth behind the panel; the board's face |
| L5b | the used RTC4 | its revision; the D-subs' heights |
| C5 | the Zaber PS14S-48V37 supply | the label's model code, the feet, the DC boot; both cords' lengths (1.8 m drawn, *estimate*) |
| MON8 | the PicoScope 4824A | the depth, the bumpers, the frames' depth, the recess, the BNC necks, the grooves |
| MON8b | the L-com CA3A-90UB-1M cable | which way "up" is, against the scope's port |
| MON6 | one Labfacility XE-3450-001 patch thermocouple | its outline |

### 5.3 Everything else, by kind

| Kind | Check | Label |
|---|---|---|
| Optics: window L8b, cover slides L8bp1, filters | Nitrile gloves, by the edges. Hold to a light: no chips at the edge, no scratches in the clear aperture. Mark which side is coated if it isn't marked. Back in its own packing until fitted | estimate |
| Electronics: PC, Pi, HATs, supplies, the opto board, the scope | On the ESD mat. The model code on the label against the order; no bent pins. Back in its anti-static bag | estimate |
| Stages (Zaber M1d, M2) | Model code, travel and cables against the order. Keep any shipping lock in until it is mounted; don't force a carriage by hand | estimate |
| The box (E1) | The door, the latches and the walls before any hole is cut (chapter 2) | estimate |
| 80/20 lengths (E4) | Every length against the cut list. Ordered cut only, their ends are untapped: they go to the shop to be tapped | estimate / source (order-now.md §9) |
| Raw stock | Alloy, temper and size on the label or the cert against the order; to the shop, 117 EB | estimate |
| Made pieces from outside (SendCutSend, OSH Cut, Xometry) | Deburr and check each piece against its drawing; tap MK-09g's three M5 holes by hand (break plan, bench work) | source (break plan) |
| Fasteners | Count bags, not screws: the bag label against the order. Bags stay sealed | source (beat 1.0101) |

## 6. Hazardous receipts

**Ask EHS first** where each of these may go (questions EHS-R1 to EHS-R3 in [`questions-ehs-lso.md`](questions-ehs-lso.md)).
Until EHS answers, cylinders and powder wait for EHS's review, as the chapter 1 video says (beat 1.0119).

### 6.1 Compressed gas cylinders (argon G2, G2b; the 17 % O₂ bump-test cylinder S23)

1. Check the label (argon, the grade ordered; for S23, 17.0 % O₂ in nitrogen as listed), the valve's protective cap,
   and the cylinder's test-date stamp. Refuse a cylinder with no cap, a damaged valve or no label.
2. Move cylinders only on a cylinder cart, capped.
3. **Strap each argon cylinder to the wall at once**, twice, at about 1/3 and 2/3 of its height, on the S22 brackets
   (*source*: README §3.7a; BYU's lab safety program as cited there). Never leave one free-standing, even for a minute.
4. Log the cylinder's serial number in the receiving log, so the gas supplier's rental can be traced.
5. Keep the safety data sheet (SDS) for each gas with the lab's SDS file (§6.3).

### 6.2 Aluminum powder (when it is ordered)

1. **Do not open the can.** Check that its seal is intact and the label names the alloy, the lot, the size cut, the net
   weight and the maker; check that a certificate of analysis came with it. Photograph the label.
2. Log the lot number and the net weight. The lot record (PR 266's `powder-spec.md` §8, not on this branch) starts here.
3. Put the can, sealed, in the powder storage EHS names (parts.csv S21's steel cabinet is the plan; EHS picks the
   final one, *source*: README §3.7). Away from water, acids and oxidizers (*source*: PR 266's `safety.md` §7.3).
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
- Whether the laser's 30-day guarantee can cover a full-power test, which needs the LSO's registration and the
  circuit first (§5.1). Ask the seller before shipping (day0 README §4).
- Where hazardous receipts go, and the SDS file (EHS-R1 to EHS-R3).
