# Rubber-duck of the Dec 18 buys (FT-1), Sat Dec 19, 2026

Sterling placed twelve orders on Fri Dec 18 ([`../budget-35k/bought.csv`](../budget-35k/bought.csv)), and four more
were pending that evening. Purchasing over the break is by card only and the card is nearly used up, so the next
chance to buy is ME Orders on Mon Jan 4. This file takes each buying decision in turn, as if it had to be defended to
a reviewer who doubts it, and checks it against the repo, the open PRs and the vendors' pages.

- Each section ends in **keep** (nothing to do), **change** (do something different, with its cost) or **watch**
  (the decision stands, with a check and a date).
- Every figure is labeled **measured** (read off a file or a part in this run), **vendor** (a vendor's page or
  document), **model** (arithmetic from stated inputs), **simulated** (a solver's output) or **estimate**.
- Nothing here was ordered, booked or sent. No vendor was contacted.

<!-- BEGIN top -->
Sections 1, 2 and 5 to 9 are being written (Dec 19, 02:00 UTC).
<!-- END top -->

## 3. Xometry part data

**The question.** MK-05's quote note says the STEP is the flat study's Ø39.60 version while the drawing says Ø39.80
0/−0.025. Which will Xometry machine to, and do the other pieces' STEP files match their drawings?

**What was checked.** Each STEP file the Dec 17 re-quote uploaded was measured with CadQuery
([`step_measure.py`](step_measure.py): bounding box, every cylindrical and conical face) and compared with its drawing's
text. The re-quote's own record
([`../fab/out/xometry/results/10-dec17-requote.json`](../fab/out/xometry/results/10-dec17-requote.json)) gives what
Xometry measured from each upload and what was typed into each part's notes.

| Piece | Uploaded STEP (measured) | Drawing | Same? |
|---|---|---|---|
| MK-02a window ring | Ø120.00 × 7.50; seat Ø100.50 from z 2.00 to 7.50 (5.50 deep); aperture Ø90.00; 8 × Ø3.40 through at r 55.0 | the same | yes |
| MK-02b window flange | Ø120.00 × 6.00 with a Ø91.00 × 3.00 spigot and a Ø88.00 bore, both about (0, −3.5); recess Ø100.50 × 0.70; 8 × Ø3.40 with 90° countersinks to Ø6.90 | the same | yes |
| MK-03 well block | 80 × 80 × 40.00; bore Ø40.000 through; 4 × Ø6.10 × 21 heater holes from −x; Ø2.00 × 15 thermocouple hole; 7 × 44 slot; 11 M3 tap drills (4 on top, 7 underneath) | the same, 11 × M3 | yes |
| MK-04 heater plate | Ø39.80 × 24.00; rope groove Ø33.80 × 3; socket Ø12.95 × 8; 2 × Ø6.10 × 21; 3 × M2 tap drills at r 17.1 (90°, 210°, 330°); one M3 set-screw hole | the same | yes |
| **MK-05 discs (10)** | **39.60 across, a many-sided outline (the laser-cut blank); 3 × Ø2.40 plain holes at r 17.1; no countersinks** | **Ø39.80 0/−0.025; 3 × Ø2.4 with 90° countersinks to Ø4.4; top face glass-bead blasted** | **no: three differences** |
| MK-24-S T3 block | 136 × 91 × 40.00; bore 112.20 × 51.20 with R5 corners about (0, 8.5); the 5 × 57 slot (from the volume); 4 × M3 and 4 × M2 tap drills; no heater or thermocouple holes (BYU drills them) | the same | yes |

- **MK-02b's "8 threads" is a misread, and nothing can go wrong from it.** Xometry's drawing reader counted the eight
  countersunk M3 clearance holes as threads. The quote has 0 threads and the note says clearance. A Ø3.4 hole is
  larger than an M3 thread's 3.0 mm major diameter, so there is nothing to tap.
- **MK-05 has three differences, not one:**
  1. **Diameter.** The uploaded model is 39.60 (Xometry's own measurement: 39.60 × 39.60 × 6.00 mm). The drawing and
     the typed note say Ø39.80 0/−0.025.
  2. **Countersinks.** The model's three holes are plain. The drawing and the note call for M2 countersinks.
  3. **Top face.** The drawing in the tree on Dec 17 was the Dec 15 version (commit `d5959d7e`), which asks for a
     glass-bead blasted top face (issue 451, back reflection). The quote's finish is "Standard", and the typed note
     says "top face flatness 0.02, Ra 1.6" and "as machined".
- **Which one Xometry machines to** (vendor:
  [Model, Drawing, and Quote Discrepancies](https://community.xometry.com/kb/articles/690-model-drawing-and-quote-discrepancies),
  read Dec 19, 01:40 UTC):
  - "Xometry is a model-based company, but there are times when a drawing may supersede what is derived from the CAD
    model."
  - "In instances where a discrepancy is intentional, please make note of this in the part notes section while
    building your quote." The MK-05 note does that for the diameter and names the countersinks.
  - "If we do not receive your feedback within the requested timeframe, Xometry will proceed according to our
    standard process and manufacture the part using the 3D CAD model as the primary reference."

  So the expected result is Ø39.80 with countersinks and an as-machined top. If Xometry's engineers put the order on
  hold to ask, and the question sits unanswered over the break, the fallback is the model: 39.60 across, plain
  holes. A hold also stops the lead-time clock, and the order is due about Jan 6, the day it is needed.
- **Either diameter fits MK-03's bore and the heater plate** (model, from the drawings' limits):

  | | Ø39.80 0/−0.025 (drawing) | 39.60 (model) |
  |---|---|---|
  | diametral clearance in the 40.000 to 40.025 bore | 0.200 to 0.250 mm, the heater plate's own fit | 0.375 to 0.450 mm at ±0.013 mm |
  | on MK-04 (Ø39.80, 3 × M2 at r 17.1, 90°/210°/330°) | flush with the plate; same hole pattern (measured in both files) | 0.10 mm inside the plate all round; same hole pattern |
  | powder seal | the rope in MK-04's groove, under the disc | the same |
  | screws | flat heads 0.1 to 0.2 mm under the top | plain holes: the heads stand about 1.2 mm proud until someone countersinks 30 holes |

  The flat study drew 39.60 on purpose: the heater plate guides and seals, so "the substrate only has to stay inside
  it" ([`../flat/README.md`](../flat/README.md)). PR 562's tall Ø40 module uses a Ø39.6 plate stack for the same
  reason.
- **The blast is the part that matters for the laser.** [`../README.md`](../README.md) runs the first 50 W shot on a
  bead-blasted disc so the plate scatters the beam and doesn't return it to the fiber. As ordered, the discs will most
  likely arrive faced and bright. The shop's own list says a blast cabinet is "not on the list"
  ([`README.md`](README.md), "Not on the list, still needed").

**Cost of being wrong.**

- Discs to the model (39.60, plain holes): no money. About 1 h at a drill press to countersink 30 holes (estimate),
  before FT-0.
- Discs arrive unblasted and no cabinet is found: first light waits. A remake isn't needed. A benchtop blast cabinet
  with glass beads is about $150 to $300 (estimate, not read), and it needs shop air.
- A hold nobody answers: each day of hold is a day off the Jan 6 arrival, for all five pieces on that order, and the
  window ring and flange gate S2.
- A full remake of ten discs, if it ever came to that: $268 at Xometry's economy tier and about 12 days (vendor, the
  Dec 17 re-quote), or 5.1 h (2.9 to 7.1) on the ST-25Y (model, [`out/cnc-compare.md`](out/cnc-compare.md)).

**What to do.**

1. **Now (Sterling, 5 minutes):** message Xometry on the order. Suggested text: "MK-05, qty 10: please make to the
   drawing, not the model. OD 39.80 0/−0.025 mm, three Ø2.4 through holes countersunk 90° to Ø4.4 on the top face.
   The top face may be left as machined (Ra 1.6); we will bead blast it ourselves. A corrected STEP is attached."
   The corrected file is [`../fab/out/xometry/step/current/MK-05.step`](../fab/out/xometry/step/current/MK-05.step),
   exported from `fab/parts.py` in this run (measured: Ø39.80 × 6.00, three Ø2.4 holes with 90° countersinks to Ø4.4).
2. **Dec 21 to Jan 4:** read the Xometry account's e-mail daily and answer any hold the same day.
3. **Before Jan 6:** find a blast cabinet with glass beads on campus (ask the 117 EB shop lead). If there is none,
   put one on the Jan 4 list, or anodize two discs black as the README's other option.
4. **On arrival (about Jan 6):** check each piece against the table in section 9 before anything is assembled: the
   discs' diameter and countersinks, MK-03's bore with MK-04 (it should slide through with 0.20 to 0.25 mm of play),
   and the window in MK-02a's seat.
5. **Before any re-quote:** the manifest still pairs the flat study's STEP with the as-drawn drawing for MK-05,
   MK-26 and MK-29b (`analysis/outsourcing/xometry/fast_track_manifest.py`, the notes that say "the STEP is the flat
   study's ... version"). Export each from `fab/parts.py`, as done here for MK-05, so the model and the drawing agree.

**Verdict: change** (send the note and the corrected STEP now), then **watch** (holds over the break, the blast).

## 4. MK-03 and plan (a)

**The question.** Sterling chose three modules (plan a). Are MK-03, MK-04 and MK-05 consistent with PR 562's module
definitions and with MK-24-S, and does PR 484's BYU-built recoater change the bed interface?

**What was checked.** PR 562's `build-modules/README.md` at `85ab4559`, PR 484's `motion-alternatives/` at
`133a0c00` (pushed Dec 19, 01:09 UTC, still running), and the measured STEP files of section 3.

- **The three bought bed pieces are plan (a)'s shallow Ø40 module as PR 562 defines it:** bore Ø40.00 × 40 mm
  (MK-03), a Ø39.8 plate (MK-04) and its discs (MK-05). The tall Ø40 module is BYU-made, with its own Ø39.6 plate
  stack. Nothing bought is orphaned by plan (a). Under plan (b), two modules, only MK-03 ($251) would have gone.
- **MK-24-S is PR 562's T3 module block:** bore 112.2 × 51.2 mm with R5 corners (measured), on the same Macor
  standoffs. BYU still drills its four Ø6.10 × 21 heater holes and the thermocouple hole.
- **The heater supply bought on Dec 18 covers all three modules** (PR 562: the HRP-600-24's 27 A against the T3's
  16.7 A, the largest).
- **Skipping MK-07 was right, and it leaves a piece nobody owns.**
  - PR 562 cuts a Ø57 port through the deck (MK-01) and the box floor, and seals it from below with **port plate S**:
    MK-07 redrawn as a Ø100 flange with a face O-ring and a boss.
  - MK-07 as drawn can't seal that port. It is a 60 × 60 mm plate whose face O-ring (AS568-031, 44.2 mm inside
    diameter) would sit inside a Ø57 hole (model).
  - **Port plate S isn't drawn.** PR 562 lists "port plate S's boss" under "Not done yet", and no shop plan has
    hours for it. The tower, hanger and carriage-arm plates of the 120 mm drive aren't drawn either.
  - **First tracks need it.** The shallow Ø40 module's rod passes the box floor through port plate S. Without it the
    floor has an open hole and the box can't purge to 1,000 ppm O₂.
- **PR 484 doesn't touch the bought bed pieces.** Its BYU-built recoater fits in the X-LSM150B's place with 0
  clashes on both beds (PR 484's fit check). It adds:
  - ten M5 tapped holes in the deck, MK-01;
  - two holes in the box's left wall (Ø40 and Ø12);
  - a new route for the well block's leads.

  The deck isn't ordered yet (OSH Cut, on the Jan 4 list), and the box is a pending order.
- **Two name clashes between open PRs:**
  - PR 484 numbers its recoater pieces MK-40 to MK-49. PR 562 uses MK-40 for the tall well and MK-41 for its hopper.
  - PR 562 and PR 506 both number added budget lines from A42. This run's new line for the X-USBDC is A70 for that
    reason.

**Cost of being wrong.**

- If port plate S is found missing on Jan 11, when the box is closed for S2: at Xometry's US-made standard tier a
  piece like MK-07 was $318 with 4 working days of lead and 4 days of transit (vendor, Dec 17), so about 8 working
  days from the order, Jan 21 at the earliest. At BYU it is about 6 h (3 to 13) of lathe and mill time (model, MK-07's
  hours in [`out/cnc-compare.md`](out/cnc-compare.md)) plus a day to draw it. First tracks then slip from about Jan 14
  by 2 to 5 working days.
- If MK-01 is ordered as drawn and both PRs go ahead: the deck goes back on the VF-4 for the Ø57 port, its six
  holes and PR 484's ten M5 holes, about 1.5 to 2.5 h and one more setup (estimate).

**What to do.**

1. **By Dec 28:** draw port plate S (one run on PR 562): Ø100 flange, face O-ring, MK-07's two AS568-112 rod-seal
   grooves and 12.95 throat, the boss, two Ø6 dowel holes and four M5 holes.
2. **Jan 4:** book about 6 h on the ST-25Y and DM-1 for it on Jan 6 to 8, so it is in hand when the box closes on
   Jan 11. Xometry's US-made standard tier is the fallback (about $320, estimate from MK-07's quote; ordered Jan 4 it
   arrives about Jan 12 to 15, a day to three late). MK-07's $203 row in the plan pays for the stock or most of the
   quote.
3. **Before MK-01 is ordered on Jan 4:** add the Ø57 port, its four tapped and two dowel holes, and PR 484's ten M5
   holes to the deck's DXF, so OSH Cut cuts them and the shop only taps.
4. **Before either PR merges:** renumber one set of MK-40s.

**Verdict: keep** MK-03, MK-04, MK-05 and MK-24-S. **Change:** port plate S needs an owner and a date this week.

## 10. The budget

**The question.** Re-run `bom-full/check.py --cap` with round 2 in. Did skipping MK-07 or MK-24-S's new price change
the cap result?

`python3 bom-full/check.py --cap`, Dec 19 (model, from `bought.csv` and the order rows):

| | before round 2 | with round 2 | if the four pending orders went through as recorded |
|---|---:|---:|---:|
| now total, with tax and known shipping | $34,361 | **$34,213** | $34,219 |
| headroom under $35,000 | $639 | **$787** | $781 |
| paid on Dec 18 | $7,110 | $8,820 | $9,695 |
| left to buy now | $27,131 | $25,273 | $24,404 |
| result | PASS | **PASS** | PASS |

- **Round 2 came in $148 under the plan:**
  - Xometry's five pieces were about $820 against $1,131 planned ($311 less, the holiday discount);
  - the HRP-600-24 was $47 more (Mouser with shipping and tax, against TRC's $153);
  - MK-24-S was $33 more ($271 plus tax against $256.99);
  - the CN708 with the M8 plug was $26 more, and Zaber's 48 V supply $8 more;
  - the X-USBDC adds $49: `parts.csv` listed it under M1e, but the order rows had no line for it (new line A70).
- **Skipping MK-07 changed nothing.** Its $203.46 row is still in the plan, because the gland (or port plate S,
  section 4) still has to be bought or made.
- **MK-24-S at $271 did not change the result.** It took $33 of headroom.
- **The pending four are worth $6 between them:** about $875 as recorded against $873 in the plan.
- **What the $787 has to cover that isn't in the plan yet:** the items this review adds. They are totaled at the
  end of the Jan 4 list below.

**Verdict: keep.** The cap passes with $787 of headroom.
