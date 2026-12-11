# Xometry quotes for the fast track (2026-12-11)

[Issue 367](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/367) asked for a Xometry
instant quote for every fast-track piece in [`pieces.json`](pieces.json) except the bought and
hand-cut ones. That leaves **73 pieces**: the CNC, lathe and EDM pieces, plus the 8 sheet pieces as
Xometry sheet metal. Each piece went up with its drawing from [`fab/drawings/`](../drawings/),
with the drawing's material, finish, threads and tolerance callouts set, at its FT-1 quantity. Each
is set against the fab plan's own cost: the plan's hours at $65/h, plus SendCutSend for the sheet
pieces. The run used the route from the [login test](xometry-test.md) (PR 369): the Onshape rig,
with its browser going out through the CubXL Pi.

**Short answer.** Eight quotes, all made 2026-12-11, priced 71 of the 73 pieces instantly, and a
ninth re-quoted 8 of them to test Xometry's expedite tier. The two
Macor pieces weren't priced, because Xometry doesn't offer Macor. Every priced piece passed
Xometry's DFM checks except six, which got a wall-thickness warning. Prose figures here are rounded
to the nearest $500, per `CLAUDE.md`. Exact prices are in the tables and in
[`xometry-quotes.csv`](xometry-quotes.csv).

- **Everything from Xometry** comes to about $15,500 at the cheapest lead time, $22,000 at
  Standard and $27,500 at Fastest. The fab plan's own cost for the same 71 pieces is about
  $21,000, of which about $20,000 is 311 expected hours at $65/h.
- **Buying only where Xometry costs less** comes to about $14,000 at the cheapest lead time (51
  pieces bought, 20 by the plan), $17,000 at Standard and $18,000 at Fastest.
- **On the schedule, most early pieces stay with the plan.** For a Monday Dec 14 order (the
  schedule's order day), the eight main quotes get only 3 of the 27 machined S1, S2 and FT-0
  pieces there by their need dates (Dec 18 and Dec 21), and cost more than the shop for all 3.
  Xometry's expedite tier would get them there, but it isn't offered on the 10- to 14-part
  quotes. A ninth, check quote of the 8 early pieces closest to their in-house cost offered it:
  3 production days, so all 8 arrive Dec 18, at 1.4–1.7 times the standard price. Three of them
  (MK-09d, MK-22a and MK-11a) then come in just under the plan's cost, by $9–18 each.
- **The calls** buy 31 pieces from Xometry (those three, and 28 from FT-1, FT-1V and FT-1T3),
  buy the 8 sheet pieces from SendCutSend as the plan does, and make the other 32 and the 2
  Macor pieces. That comes to about $17,000: about $7,000 to Xometry, under $500 to SendCutSend
  for the parts, and about $9,500 of shop time. The shop's hours drop from 311 to 151.

## The quotes

<!-- quotes:begin -->
| Quote | Batch | Pieces priced | Made | Configuring, s per piece | Arrives (cards): LE / Std / Fast | Xometry tier behind each card: LE / Std / Fast |
|---|---|---|---|---|---|---|
| `Q01-4892-9379` | 1-cnc-frame-window-optics | 13 | 2026-12-11 | 43 | Dec 31 / Jan 4 / Dec 24 | economy (outside the US) / domestic economy / standard |
| `Q18-9555-8063` | 2-cnc-beds-gas-stage | 13 | 2026-12-11 | 47 | Dec 30 / Dec 31 / Dec 22 | economy (outside the US) / domestic economy / standard |
| `Q64-1916-5987` | 3-cnc-cube-ft1v | 10 | 2026-12-11 | 49 | Jan 5 / Jan 7 / Dec 28 | economy (outside the US) / domestic economy / standard |
| `Q41-3987-0570` | 4-cnc-t3-bed | 10 | 2026-12-11 | 46 | Dec 31 / Dec 31 / Dec 23 | economy (outside the US) / domestic economy / standard |
| `Q22-7546-7128` | 5-turned | 14 | 2026-12-11 | 56 | Jan 4 / Jan 6 / Dec 28 | economy (outside the US) / domestic economy / standard |
| `Q40-5948-6033` | 6-non-aluminum | 2 | 2026-12-11 | 42 | Dec 30 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
| `Q55-1810-0809` | 7-sheet-metal | 8 | 2026-12-11 | 30 | Jan 6 / Dec 31 / Dec 23 | economy (outside the US) / standard / expedite |
| `Q72-4189-4101` | 8-mk22b-pr364 | 1 | 2026-12-11 | 41 | Dec 30 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
| `Q49-7105-8688` | 9-expedite-check (check: a few pieces again, on a small quote) | 8 | 2026-12-11 | 37 | Dec 31 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
<!-- quotes:end -->

Each quote opens at `https://www.xometry.com/quoting/quote/<number>/` for the account that made it.
Ordering goes through Sterling (ME Orders), per `CLAUDE.md`; nothing here was ordered. The dates
on the cards are Xometry's, for an order placed Dec 11, and on each quote they are the same for
every part: the slowest part's (next section). "Configuring" is the script's time per piece, from
opening the part's configuration to saving it.

**The three cards aren't the same three tiers on every quote.** Xometry's own record of each quote
lists five tiers per part: economy, domestic economy, standard, expedite and super expedite. Each
card shows one of them. On the five 10- to 14-part CNC quotes, the cards are economy, domestic
economy and standard, and expedite can't be selected. On the three small quotes (1, 2 and 8
parts) and on the check quote (8 parts), they are economy, standard and expedite. The Least
Expensive card is always the economy tier, made outside the US, since the account's Manufacturing
Origin is Xometry's default, "Global". Standard and Fastest are made in the US. On some quotes,
Standard (domestic economy) arrives later than Least Expensive.

## Totals

<!-- totals:begin -->
| Lead time | Pieces | All by the fab plan | All Xometry | Cheapest mix | From Xometry / by the plan |
|---|---|---|---|---|---|
| Least Expensive | 71 | $21,162 | $15,741 | $13,838 | 51 / 20 |
| Standard | 71 | $21,162 | $22,242 | $16,803 | 37 / 34 |
| Fastest | 71 | $21,162 | $27,739 | $18,130 | 25 / 46 |
| Any: the cheapest of the three, per piece | 71 | $21,162 | $15,534 | $13,672 | 52 / 19 |
| **The calls:** the cheapest option that arrives by the piece's need date (SendCutSend too, for sheet pieces) | 71 | | | **$16,752** | 31 Xometry + 8 SendCutSend / 32 |
| Not priced by Xometry (in house in every mix) | 2 | $284 | | | |
<!-- totals:end -->

"All by the fab plan" is each piece's fab-plan cost: its expected hours at $65/h, plus SendCutSend's
price for the sheet pieces the plan buys there, plus the outside wire EDM on MK-24 at the middle of
the plan's $350–1,250 estimate. A mix takes, per piece, the cheaper of the plan and that Xometry
option. The calls (next sections) add the need dates.

### By state

<!-- states:begin -->
| State | Needed by | Pieces priced | By the fab plan | Xometry LE | Xometry Std | Xometry Fast | The calls: Xometry / SendCutSend / in house | The calls' cost | Shop hours (expected): all / under the calls |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 2026-12-18 | 10 | $2,913 | $2,156 | $2,756 | $3,472 | 2 / 1 / 7 | $2,890 | 44.6 / 35.5 |
| S2 | 2026-12-18 | 7 | $1,805 | $1,471 | $2,257 | $2,814 | 0 / 0 / 7 | $1,805 | 27.8 / 27.8 |
| FT-0 | 2026-12-21 | 12 | $3,677 | $2,390 | $3,711 | $4,623 | 1 / 1 / 10 | $3,659 | 56.5 / 50.1 |
| FT-1 | 2026-12-23 | 9 | $2,200 | $1,685 | $2,113 | $2,671 | 5 / 3 / 1 | $1,707 | 32.9 / 9.6 |
| FT-1V | 2027-01-06 | 14 | $4,076 | $4,259 | $5,525 | $6,714 | 9 / 1 / 4 | $3,141 | 62.7 / 18.4 |
| FT-1T3 | 2027-01-06 | 19 | $6,492 | $3,780 | $5,879 | $7,445 | 14 / 2 / 3 | $3,551 | 86.9 / 9.3 |
<!-- states:end -->

## Lead times: each part's own date

The quote page gives every part on a quote the same three dates, the slowest part's. On Q01, for
example, every card's Fastest date is Dec 24. That is MK-10c's date (7 production days), while
MK-02a on the same quote takes 3. So the calls use each part's own date, from Xometry's own record
of the quote (`xometry_quote.py leads`, saved under `own` in each results file). That record gives
each part's production days and price per tier:

- **Own date** = the order day, plus the part's production days, plus the tier's shipping days.
  Everything counts business days, with Dec 25 and Jan 1 off. The shipping days per tier come from
  the quotes themselves (card date minus the slowest part's production days): 1 for expedite, 2 for
  standard, 3 for domestic economy and 3–4 for economy.
- **Order day: Mon Dec 14**, the schedule's. Xometry's dates are for an order today (Fri Dec 11),
  one business day earlier. Ordering today would change two calls, MK-02a and MK-16, which would
  then arrive in time from Xometry and save under $500 between them.
- **Need dates** come from the flat study's two-person schedule
  ([`schedule_flat.json`](../../flat/out/schedule_flat.json), expected hours, orders on Dec 14):
  S1 and S2 pieces by Dec 18, FT-0's by Dec 21 and FT-1's by Dec 23. FT-1V and FT-1T3 come after
  the first coupons (Jan 6).

### Expedite: the check quote

On the five big CNC quotes, Xometry's record lists an expedite tier for every part, but marks it
not selectable, with the same production days as standard. So those quotes' Fastest card is the
standard tier, which gets few early pieces there in time. To see whether a smaller quote changes
that, the 8 early pieces whose in-house cost was closest to Xometry's went up again on their own,
with the same files and settings, as **`Q49-7105-8688`** (`9-expedite-check` in the
[`checks/`](xometry/checks/) folder):

- **Expedite is offered** on the 8-part quote, at 3 production days against standard's 4–5. All
  8 pieces arrive Dec 18 from a Dec 14 order, in time for S1 and FT-0.
- **It costs 1.4–1.7 times the standard price.** Every other tier's price and lead time matched
  the pieces' main quotes to the cent, so the quote's size changes which tiers are offered, not
  the prices.
- **Three pieces come in under the plan's cost:** MK-09d ($332 against $346), MK-22a ($231
  against $240) and MK-11a ($398 against $416). That is within 5%, under 20 minutes of shop
  time each, so the call is close to a tie on cost. What it buys is the shop's time before
  Dec 18. MK-11b is $4 over.
- **No other early piece would come under the plan** even at the lowest premium seen (1.42 times
  standard), so they weren't re-quoted.

The calls use the check quote's expedite for its 8 pieces. Its other cards repeat the main quotes'
prices, so they don't change any call.

## Make or buy, per piece

- **The fab plan's cost** is the expected hours from [`hours.csv`](hours.csv) (CAM, setups, machine
  time and deburr) × $65/h, plus what the plan buys outside for the piece, as in the totals.
  For a sheet piece the plan's hours are only the flat pattern and deburr, and SendCutSend cuts
  and bends it. Stock is in neither the plan's cost nor the hours, while Xometry's price includes
  it, along with shipping. The plan's hours are lab time that could go elsewhere, and $65/h is the
  plan's rate, not a cash cost. MK-22b uses PR 364's hours for the 84 mm flange (5.23 h expected).
- **Call (in time):** buy when Xometry's cheapest option that arrives by the need date costs less
  than the plan. Otherwise the plan's route stands: make it, or buy it from SendCutSend for a sheet
  piece. Where the flat study already turns a piece into a laser-cut flat part (OSH Cut, 25
  pieces), the call says so first. The Xometry price is then for the machined piece that the flat
  part replaces, and the totals count the machined piece.
- **Call (cost only):** the same comparison with the lead time ignored.

| The calls | Pieces | Cost |
|---|---|---|
| Buy from Xometry | 31 | about $7,000 |
| Buy from SendCutSend (sheet pieces, the plan's route) | 8 | under $500 for the parts, plus the plan's prep hours |
| Make in house | 32, plus the 2 Macor pieces | about $9,500 (151 expected hours, with the sheet prep) |

**The calls rest on the plan's expected hours, and they move a lot with them.** The plan gives a
low and a high figure too ([`hours.csv`](hours.csv)). At its low hours (152 h for these 71
pieces, about half the expected 311), Xometry wins only 1 piece and the calls come to about
$10,000. At its high hours (469 h), Xometry wins 42 and the calls come to about $20,500. So a
piece's call is only as firm as its hours, which are the plan's estimates, not shop records. The
early pieces move too. At the low hours, no S1, S2 or FT-0 piece is bought. At the high hours,
all 8 check-quote pieces are bought on expedite, and MK-20a on its main quote. (The other early
pieces' expedite prices weren't quoted.)

Counting the plan's outside costs changes no call. It moves MK-24 to Xometry in the Fastest mix,
since the wire EDM makes the plan's route dearer than Xometry's Fastest. Every sheet piece costs 6
to 46 times as much from Xometry (at its cheapest) as from SendCutSend, so SendCutSend stays their
route.

## What Xometry couldn't price

- **MK-03s and MK-24s (Macor).** Macor isn't among Xometry's 62 CNC materials: there is no ceramic
  or glass, and "Other" covers metal and plastic only. Both went up in Q40-5948-6033 and were then
  removed from it, so the aluminum price Xometry gave them can't be ordered by mistake. They stay
  in house (about $284 of hours, under $500), which the plan already had.
- **Nothing else needed a manual quote** once the tube pieces were moved to CNC. While MK-10a sat
  in Laser Tube Cutting, the quote read "Manual Quote Required" for it.

## How it ran

- **Route:** the Onshape rig from `CLAUDE.md`. Headed Chrome runs on a virtual display, and its
  traffic goes through an SSH SOCKS tunnel out of the CubXL Pi. `rig.sh check` reported **AS6510,
  Brigham Young University**. Playwright attached over CDP and used plain clicks and typing.
  Sign-in at 15:04 UTC took 22 s, with no captcha, no Vercel checkpoint and no code. Nothing was
  installed or written on the Pi, and the browser opened only Xometry.
- **Quotes only.** Nothing on the checkout side was touched: no **Continue to Checkout**,
  **Forward to Purchaser** or **Apply Credits or Codes**. The holiday promo banner was ignored.
  Each new quote's export-control question was answered with its default, **No** (EAR99). These
  models and drawings are public in this repo.
- **One command per batch.** `xometry_quote.py batch` does the whole batch:
  1. Uploads the batch's STEP files and drawings together.
  2. Waits for the geometry analysis, then for every drawing to pair with its model.
  3. Opens each part's configuration and sets process, material, finish, tolerance, roughness,
     threads and a note from the manifest.
  4. Reads every card at quantity 1, sets the multi-piece parts to their FT-1 quantity on the
     card, and reads again.

  Batches 2 to 8 ran this way, and batch 1 in steps. Each wrote
  `fab/out/xometry/results/<batch>.json`. Fix-ups re-applied one part (`part … --results`), set a
  quantity on the card (`qty`), re-read the quote (`read`), or read Xometry's own record of it
  (`leads`).
- **Time.** Upload and Xometry's geometry analysis took up to about 2 min per quote. Configuring
  took 30–56 s a piece, scripted. Reading the 73 drawings for the manifest took longer than the
  browser work.

## What went into each part

The manifest ([`fab/out/xometry/manifest.json`](xometry/manifest.json), from
[`fast_track_manifest.py`](../../../analysis/outsourcing/xometry/fast_track_manifest.py)) holds one
record per piece, read from its drawing in `fab/drawings/`:

- **Material.** For 6061-T6, T6511 and T651, Xometry's default is "Aluminum 6061-T6x (Best
  Available)", and Xometry marked it "Matches your drawing" on every card where it read the
  drawing. The 304 tube pieces use "Stainless Steel 304/304L", and PEEK uses "PEEK". Sheet pieces
  use "Stainless Steel 304, 2B/HRAP Finish", "Aluminum 6061-T6" or "Aluminum 5052-H32", as drawn.
  Xometry doesn't offer Macor (above).
- **Tolerance.** Each drawing's tightest band is entered as Xometry's nearest "tighter than
  ±.005″" option, with the number of features that hold it. The half-band maps to ±.004, ±.003,
  ±.002, ±.001 or ±.0005″, and ±.0005″ is the floor. A 0.02 mm flatness zone, for example, went
  in as ±.0005″. The exact callouts go in the part's note: bores such as 40.00 H7, flatness,
  perpendicularity and concentricity. Pieces with only ISO 2768-m stay at Xometry's standard
  ±.005″. PEEK's standard is ±.010″, which at these sizes is about ISO 2768-m.
- **Roughness.** Ra 0.4, 0.8 and 1.6 µm went in as 16, 32 and 63 µin, at the number of faces the
  drawing marks. Elsewhere Ra 3.2 µm (125 µin), Xometry's default.
- **Threads.** The drawing's tapped-hole count, entered every time over Xometry's own count
  (below). Clearance, counterbored and countersunk holes are not threads.
- **Finish.** As machined, except black anodize on MK-18b and MK-20c.
- **Quantity.** Each part is read at quantity 1 and at its FT-1 quantity from `pieces.json`.
- **Inspection** is Standard, and **Manufacturing Origin** is Xometry's default, "Global".
- **Note.** Every part carries "Per attached drawing MK-xx: …", which names the callouts the
  settings can't hold, and the material as drawn.

Xometry picks each part's process and material itself, and got three groups wrong:

- **Tube pieces** (MK-06a–d, MK-10a and MK-10b) came in as Laser Tube Cutting, which has no
  tolerance or roughness settings. The manifest moves them to CNC. Xometry asks first ("Change
  process to CNC? The form is rebuilt for the new process"), and the script confirms.
- **The PEEK pieces** (MK-27b and MK-27d, 2 mm sheet) came in as Sheet Cutting in 5052 aluminum,
  and were moved to CNC in PEEK the same way.
- **Sheet Metal** set every sheet piece to 5052-H32. It has no thickness setting (it takes the
  model's), so the manifest sets the grade per piece.
**A repeat part keeps its settings.** MK-20c was in the login test's quote, and it came in at
quantity 3 with black anodize already set. Its quantity-1 price was read after setting it to 1.

## Which STEP went up for each piece

Every uploaded STEP is in [`fab/out/xometry/step/`](xometry/step/) or in the folder named here. The
`step_file` and `step_source` columns of the CSV give the file for each piece.

| Source | Pieces |
|---|---|
| `flat/out/step-machined/` (the flat study's machined pieces) | 25 |
| `flat/out/step/` (sheet pieces as made, bent) | 7 |
| exported from `fab/parts.py` for this quote (no file in `flat/out/`) | 37 |
| `fab/parts.py`'s CAM solid: the tube before it is slit in two (MK-10a, MK-10b) | 2 |
| `flat_a.mk12_bent()` with the cube's numbers, as one bent solid (MK-12b) | 1 |
| `fab/parts.py` at PR 364's `1a303249` (MK-22b, the 84 mm flange) | 1 |

Some files differ from the drawing, and each part's note says how:

- **The flat study's simplified versions** are a little smaller than the drawing. MK-05's OD is
  39.60 against 39.80 drawn, MK-26 is 111.4 × 50.4 against 112.00 × 51.00, and MK-29b's OD is
  24.6 against 24.80. MK-15c's lead pocket is open to the bottom. MK-09c is the flat study's
  version on a bought angle. In each case the drawing's size is in the note. The price difference
  should be small, but a reviewer may re-price.
- **MK-10a and MK-10b** went up as the tube before slitting. The fab file has two half-shells, and
  SendCutSend read it as a two-part assembly. The slit is on the drawing and in the note.
- **MK-12b** is one bent solid built with `flat_a.mk12_bent()` and the cube's numbers. The fab file
  had two solids.
- **MK-13, MK-14 and MK-21c** are bought Ideal Vacuum plates in the lab's plan, machined in house.
  They are quoted here as made from 6061 stock, to price the alternative. Their notes say so.
- **MK-20c's three wedge faces** (1.67°, 3.39° and 2.34°) are only in the drawing and the note. The
  STEP is the plain threaded ring, so its price is a floor, as in the login test.
- **MK-22b** is PR 364's redesign, an 84 × 84 × 36 mm flange with holes on Ø70. PR 364's
  `step-machined/MK-22b.step` was still the old 80 × 67.5 × 25 block at `1a303249`, so the STEP
  was exported from that commit's `parts.py`, and its drawing is that commit's
  `fab/drawings/MK-22b.pdf`.

## SendCutSend

The SendCutSend prices come from the fast track's own instant quotes,
[`quotes/quotes.csv`](../../quotes/quotes.csv), read 2026-12-11 between 03:00 and 04:31 UTC.
[`should_cost.csv`](../../../analysis/out/outsourcing/should_cost.csv) (2026-11-22) covers the
earlier full machine. None of its 82 rows is a fast-track MK piece, so it gives no price here.

- **Sheet pieces:** SendCutSend's own service, laser cut and bent at the drawn gauge. This is a
  like-for-like quote, and it is part of the plan's cost. MK-18b's price is cut and countersunk
  only: the plan anodizes it outside, at a cost it doesn't give, while Xometry's price includes
  the black anodize. MK-12b (the cube's shield) has no SendCutSend quote yet. MK-12's is about
  $30.
- **Machined pieces:** SendCutSend's CNC service quotes 6061-T6 only. It was given the model alone,
  with no tolerances, threads or finish, so its price is a floor for the machined piece, not a
  quote to the drawing. It is shown for comparison and left out of the call. SendCutSend doesn't
  machine 304, PEEK or Macor.
- **MK-22b:** SendCutSend's price was for the old clamp block, so it is left out.

## Checking the settings on every card

After each batch the script re-reads every card. The tables compare the card's settings with the
drawing's callouts in the manifest: thread count, tolerance band and how many features hold it,
roughness and its number of faces, and finish. **All 73 cards match** (the
`xometry_settings_check` column of the CSV).

The manifest's thread counts, read off the drawings, were also checked against the fab plan's own
count of tapped holes ([`hours.csv`](hours.csv)). They agree on 69 pieces. The other 4 differ as
expected: three have threads the plan counts as lathe work rather than tapped holes (MK-20a's
lathe-tapped M6, MK-20c's two single-point C-mount threads and MK-22a's SM1 thread), and MK-22b's
one tapped M4 is from PR 364's revision, whose own `hours.csv` also gives 1.

The tightest tolerance bands got a second, scripted check too. It parsed each piece's tolerance
callouts in [`pieces.json`](pieces.json) (the text the drawings print) and compared the tightest
band with the one entered. All 19 differences are one of three kinds, none an error:

- **A callout within 2% of a Xometry option, entered as that option.** For example ±0.05 mm went
  in as ±.002″ (±0.0508 mm), and a 0.05 mm squareness zone as ±.001″. The exact callout is in
  the note.
- **PEEK's 2.00 ± 0.05 mm thickness** (MK-27b and MK-27d), which the drawings give as the sheet's,
  as bought, not machined. It is in the note, and the cards keep PEEK's standard ±.010″.
- **The Macor standoffs' matched length** (four alike within 0.01 mm), which wasn't priced.

The same check on roughness found the smallest Ra in each piece's callouts entered on all 73.

## What Xometry read from the drawings, and DFM

Xometry pairs each drawing with its model by file name and reads material, finish, threads and
inserts from it. Material matched on every card that lists the readings. **It miscounted threads
again.** Its count differed from the drawing's on 14 pieces, mostly by reading clearance,
counterbored and countersunk holes as tapped. The drawing's tapped count was entered every time,
which marks the card "1 Mismatch" (or 2, where Xometry also misread an insert). A reviewer sees
the mismatch before an order, and the note explains it. The table lists every piece whose card
isn't a clean match or whose DFM isn't a clean pass:

<!-- reads:begin -->
| Piece | Threads on the drawing (entered) | Xometry's read of the drawing | Drawing read on the card | DFM |
|---|---|---|---|---|
| MK-02a | 0 | 8 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02b | 0 | 8 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02e | 0 | 4 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02g | 0 | 8 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02i | 0 | 3 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02j | 0 | 3 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-02f | 3 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-08c | 2 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-09c | 0 | 3 | yes: Material, Finish match; 2 mismatch | 8/8 passed |
| MK-09d | 0 | 14 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-09e | 4 | - | no (not read on the card) | 8/8 passed |
| MK-10a | 8 | not listed | yes: none listed as matching; 1 mismatch | 8/8 passed |
| MK-11a | 0 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-11b | 0 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-15a | 0 | mismatch | yes: Material, Finish match; 2 mismatch | 8/8 passed |
| MK-15c | 0 | 5 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-17b | 0 | 2 | yes: Material, Finish, Inserts match; 1 mismatch | 15/15 passed |
| MK-21c | 0 | mismatch | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-28c | 2 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-29a | 0 | 3 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-29b | 0 | 2 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-29c | 3 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
<!-- reads:end -->

- **Threads:** where the table gives a number, that is what Xometry counted ("Drawing Shows: N"),
  against the drawing's count entered. Where it says "mismatch", the card flagged it but the
  dialog didn't give Xometry's count.
- **Finish:** on MK-06c, MK-10a and MK-10b the card's one mismatch is the finish (checked in each
  part's configuration). MK-10a's and MK-10b's drawings say "black anodize inside optional", and
  Xometry read both Standard and Black Anodize from them, so as machined alone shows as a
  mismatch. As machined is what the drawings call for, with the anodize optional. On MK-06c, the
  304 tube, the card flags the finish without marking any option as the drawing's. Its drawing's
  only finish callout is the polished gland zone (Ra 0.4 µm), which is in its roughness setting.
  MK-10a's card lists no reading as matching, so its thread read is "not listed".
- **MK-09e:** the card shows no drawing read, although the drawing is attached. Re-attaching it
  left three copies of the PDF on the part. Its configuration panel shows "Matches Drawing" for
  material, finish, threads and inserts. Remove two copies before an order.
- **DFM:** every CNC piece passed all 8 checks and every sheet piece all 15, except MK-02f, MK-08c,
  MK-11a, MK-11b, MK-28c and MK-29c. Each got "Wall Thickness Check: Warning", with a suggestion to
  thicken the thin wall to 0.024″ (0.6 mm). These are warnings, and Xometry priced all six.

## Per piece

LE, Std and Fast are the three cards (Least Expensive, Standard, Fastest). "Own date" is the
piece's own arrival date at its FT-1 quantity, counted from a Dec 14 order (above).

<!-- pieces:begin -->
| Piece | State (needed by) | FT-1 qty | Xometry, qty 1: LE / Std / Fast | Xometry, FT-1 qty: LE / Std / Fast | Arrives, own date from a Dec 14 order: LE / Std / Fast | In house, h (expected) | In house at $65/h | SendCutSend, qty 1 / FT-1 qty | Fab plan's cost | Quote | Call (in time) | Call (cost only) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| MK-01 | S1 (Dec 18) | 1 | $329 / $377 / $433 | $329 / $377 / $433 | Dec 31 / Jan 5 / Dec 24 | 5.19 | $337 | $827 / $827 | $337 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 24, after the need date) | buy (Xometry least) |
| MK-01c | FT-1V (Jan 6) | 1 | $283 / $309 / $357 | $283 / $309 / $357 | Dec 31 / Jan 5 / Dec 24 | 5.04 | $328 | - / - | $328 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-02a | S2 (Dec 18) | 1 | $186 / $241 / $296 | $186 / $241 / $296 | Dec 29 / Dec 29 / Dec 21 | 4.62 | $300 | $401 / $401 | $300 | Q01-4892-9379 | make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-02b | S2 (Dec 18) | 1 | $184 / $252 / $312 | $184 / $252 / $312 | Dec 30 / Dec 30 / Dec 23 | 3.89 | $253 | - / - | $253 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-02c | S2 (Dec 18) | 1 | $167 / $175 / $202 | $167 / $175 / $202 | Dec 28 / Dec 29 / Dec 21 | 2.48 | $161 | - / - | $161 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 21, after the need date) | make |
| MK-02d | S2 (Dec 18) | 1 | $171 / $196 / $235 | $171 / $196 / $235 | Dec 29 / Dec 29 / Dec 22 | 2.45 | $159 | - / - | $159 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-02e | S2 (Dec 18) | 1 | $165 / $161 / $188 | $165 / $161 / $188 | Dec 29 / Dec 29 / Dec 22 | 2.38 | $155 | - / - | $155 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-02g | FT-1V (Jan 6) | 1 | $197 / $233 / $282 | $197 / $233 / $282 | Dec 29 / Dec 30 / Dec 22 | 4.71 | $306 | - / - | $306 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-02h | FT-1V (Jan 6) | 1 | $182 / $224 / $272 | $182 / $224 / $272 | Dec 29 / Dec 29 / Dec 22 | 3.74 | $243 | - / - | $243 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-02i | FT-1V (Jan 6) | 1 | $164 / $166 / $195 | $164 / $166 / $195 | Dec 28 / Dec 24 / Dec 21 | 2.23 | $145 | - / - | $145 | Q64-1916-5987 | make (in house costs less) | make |
| MK-02j | FT-1V (Jan 6) | 1 | $158 / $140 / $162 | $158 / $140 / $162 | Dec 28 / Dec 24 / Dec 21 | 2.21 | $144 | - / - | $144 | Q64-1916-5987 | buy (Xometry standard) | buy (Xometry standard) |
| MK-02f | FT-1V (Jan 6) | 1 | $226 / $379 / $515 | $226 / $379 / $515 | Dec 31 / Jan 4 / Dec 24 | 6.03 | $392 | - / - | $392 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-03 | FT-0 (Dec 21) | 1 | $237 / $345 / $405 | $237 / $345 / $405 | Dec 30 / Dec 30 / Dec 23 | 5.44 | $354 | $411 / $411 | $354 | Q18-9555-8063 | make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-03s | FT-0 (Dec 21) | 4 | not priced | not priced | - | 2.18 | $142 | - / - | $142 | Q40-5948-6033 | make (Xometry: Macor is not among Xometry's 62 CNC materials (no ceramic or glass; 'Other' covers metal and plastic only); uploaded in Q40-5948-6033, then removed from it so its aluminum price can't be ordered) |  |
| MK-04 | FT-0 (Dec 21) | 1 | $221 / $355 / $460 | $221 / $355 / $460 | Dec 30 / Dec 30 / Dec 23 | 7.04 | $458 | $220 / $220 | $458 | Q22-7546-7128 | make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-05 | FT-0 (Dec 21) | 10 | $176 / $194 / $237 | $254 / $534 / $694 | Dec 29 / Dec 29 / Dec 21 | 5.09 | $331 | $685 / $1,603 | $331 | Q22-7546-7128 | make (in house costs less) | buy (Xometry least) |
| MK-06a | FT-0 (Dec 21) | 1 | $261 / $571 / $722 | $261 / $571 / $722 | Jan 5 / Jan 5 / Dec 28 | 6.15 | $400 | - / - | $400 | Q22-7546-7128 | make (Xometry's earliest arrives Dec 28, after the need date) | buy (Xometry least) |
| MK-06b | FT-1V (Jan 6) | 1 | $277 / $615 / $769 | $277 / $615 / $769 | Jan 5 / Jan 5 / Dec 28 | 6.15 | $400 | - / - | $400 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-06c | FT-1T3 (Jan 6) | 1 | $269 / $614 / $778 | $269 / $614 / $778 | Jan 5 / Jan 5 / Dec 28 | 6.31 | $410 | - / - | $410 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-06d | FT-1T3 (Jan 6) | 1 | $217 / $409 / $516 | $217 / $409 / $516 | Jan 4 / Jan 4 / Dec 24 | 4.7 | $306 | - / - | $306 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-07 | FT-0 (Dec 21) | 1 | $193 / $252 / $301 | $193 / $252 / $301 | Dec 31 / Dec 30 / Dec 23 | 6.07 | $395 | $155 / $155 | $395 | Q18-9555-8063 | make (in house costs less) | buy (Xometry least) |
| MK-08a | FT-1 (Dec 23) | 1 | $184 / $302 / $402 | $184 / $302 / $402 | Jan 5 / Dec 29 / Dec 22 | 1.08 | $70 | $18 / $18 | $88 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-08b | FT-1 (Dec 23) | 1 | $174 / $269 / $356 | $174 / $269 / $356 | Jan 5 / Dec 29 / Dec 22 | 1.08 | $70 | $16 / $16 | $86 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-08c | FT-1 (Dec 23) | 1 | $162 / $156 / $173 | $162 / $156 / $173 | Dec 30 / Dec 29 / Dec 22 | 4.9 | $318 | - / - | $318 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-08d | FT-1 (Dec 23) | 1 | $157 / $151 / $164 | $157 / $151 / $164 | Dec 30 / Dec 29 / Dec 22 | 4.88 | $317 | - / - | $317 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-08f | FT-1V (Jan 6) | 1 | $156 / $149 / $161 | $156 / $149 / $161 | Dec 29 / Dec 29 / Dec 22 | 4.87 | $317 | - / - | $317 | Q64-1916-5987 | buy (Xometry standard) | buy (Xometry standard) |
| MK-08e | FT-1 (Dec 23) | 1 | $171 / $219 / $265 | $171 / $219 / $265 | Dec 31 / Dec 30 / Dec 23 | 5.05 | $328 | - / - | $328 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry least) |
| MK-09a | S1 (Dec 18) | 1 | $241 / $282 / $326 | $241 / $282 / $326 | Dec 31 / Jan 4 / Dec 23 | 7.0 | $455 | $352 / $352 | $455 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry least) |
| MK-09c | S1 (Dec 18) | 4 | $152 / $135 / $158 | $183 / $263 / $314 | Dec 28 / Dec 24 / Dec 21 | 3.66 | $238 | $313 / $609 | $238 | Q01-4892-9379 | make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-09d | S1 (Dec 18) | 1 | $216 / $195 / $221 | $216 / $195 / $221 | Dec 29 / Dec 29 / Dec 22 | 5.33 | $346 | $221 / $221 | $346 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry standard) |
| MK-09e | S1 (Dec 18) | 3 | $165 / $174 / $196 | $201 / $326 / $377 | Dec 30 / Dec 30 / Dec 23 | 5.13 | $333 | $279 / $457 | $333 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-09f | S1 (Dec 18) | 1 | $230 / $206 / $224 | $230 / $206 / $224 | Dec 30 / Dec 30 / Dec 23 | 4.79 | $311 | $154 / $154 | $311 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry standard) |
| MK-10a | S2 (Dec 18) | 1 | $321 / $666 / $872 | $321 / $666 / $872 | Dec 31 / Jan 4 / Dec 24 | 6.59 | $428 | - / - | $428 | Q22-7546-7128 | make (Xometry's earliest arrives Dec 24, after the need date) | buy (Xometry least) |
| MK-10b | FT-1V (Jan 6) | 1 | $216 / $343 / $416 | $216 / $343 / $416 | Dec 30 / Dec 30 / Dec 23 | 6.25 | $406 | - / - | $406 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-10c | S2 (Dec 18) | 1 | $278 / $567 / $708 | $278 / $567 / $708 | Jan 4 / Jan 5 / Dec 28 | 5.37 | $349 | $715 / $715 | $349 | Q01-4892-9379 | make (Xometry's earliest arrives Dec 28, after the need date) | buy (Xometry least) |
| MK-10d | FT-1V (Jan 6) | 1 | $278 / $542 / $687 | $278 / $542 / $687 | Dec 31 / Jan 4 / Dec 24 | 5.32 | $346 | - / - | $346 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-11a | FT-0 (Dec 21) | 1 | $172 / $205 / $248 | $172 / $205 / $248 | Dec 31 / Dec 30 / Dec 23 | 6.4 | $416 | - / - | $416 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry least) |
| MK-11b | FT-0 (Dec 21) | 1 | $175 / $210 / $254 | $175 / $210 / $254 | Dec 31 / Dec 30 / Dec 23 | 6.4 | $416 | - / - | $416 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry least) |
| MK-12 | FT-1 (Dec 23) | 1 | $183 / $283 / $421 | $183 / $283 / $421 | Jan 5 / Dec 29 / Dec 21 | 0.75 | $49 | $29 / $29 | $78 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-12b | FT-1V (Jan 6) | 1 | $181 / $280 / $415 | $181 / $280 / $415 | Jan 5 / Dec 29 / Dec 21 | 0.75 | $49 | - / - | $49 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route; not quoted there yet) | buy (SendCutSend, the fab plan's route; not quoted there yet) |
| MK-13 | FT-1V (Jan 6) | 1 | $571 / $682 / $770 | $571 / $682 / $770 | Jan 6 / Jan 8 / Dec 29 | 6.6 | $429 | - / - | $429 | Q64-1916-5987 | make (in house costs less) | make |
| MK-14 | FT-1V (Jan 6) | 1 | $552 / $585 / $684 | $552 / $585 / $684 | Dec 31 / Jan 5 / Dec 24 | 5.4 | $351 | - / - | $351 | Q64-1916-5987 | make (in house costs less) | make |
| MK-15a | FT-1 (Dec 23) | 1 | $255 / $216 / $246 | $255 / $216 / $246 | Dec 31 / Jan 4 / Dec 23 | 4.79 | $311 | - / - | $311 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-15b | FT-1 (Dec 23) | 1 | $172 / $157 / $170 | $172 / $157 / $170 | Dec 30 / Dec 29 / Dec 22 | 3.65 | $237 | - / - | $237 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-15c | FT-1 (Dec 23) | 1 | $227 / $360 / $474 | $227 / $360 / $474 | Dec 31 / Dec 30 / Dec 23 | 6.73 | $437 | $382 / $382 | $437 | Q18-9555-8063 | make (in house costs less) | buy (Xometry least) |
| MK-16 | FT-0 (Dec 21) | 1 | $160 / $153 / $178 | $160 / $153 / $178 | Dec 30 / Dec 29 / Dec 22 | 3.47 | $226 | - / - | $226 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry standard) |
| MK-17b | FT-0 (Dec 21) | 1 | $168 / $248 / $366 | $168 / $248 / $366 | Jan 4 / Dec 29 / Dec 21 | 0.75 | $49 | $4 / $4 | $53 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-18a | S1 (Dec 18) | 1 | $202 / $223 / $254 | $202 / $223 / $254 | Dec 30 / Dec 29 / Dec 21 | 3.69 | $240 | $226 / $226 | $240 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-18b | S1 (Dec 18) | 2 | $168 / $248 / $308 | $177 / $272 / $340 | Jan 7 / Jan 4 / Dec 24 | 0.85 | $55 | $12 / $18 | $73 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route; Xometry's earliest arrives Dec 24, after the need date) | buy (SendCutSend, the fab plan's route) |
| MK-19 | FT-0 (Dec 21) | 3 | $180 / $201 / $239 | $214 / $370 / $440 | Dec 30 / Dec 29 / Dec 22 | 4.67 | $304 | $169 / $277 | $304 | Q18-9555-8063 | make (Xometry's earliest arrives Dec 22, after the need date) | buy (Xometry least) |
| MK-20a | FT-0 (Dec 21) | 1 | $156 / $132 / $150 | $156 / $132 / $150 | Dec 28 / Dec 24 / Dec 21 | 1.57 | $102 | - / - | $102 | Q22-7546-7128 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | make |
| MK-20c | FT-0 (Dec 21) | 3 | $160 / $203 / $235 | $180 / $336 / $403 | Jan 5 / Jan 7 / Dec 29 | 3.41 | $222 | $102 / $166 | $222 | Q22-7546-7128 | make (Xometry's earliest arrives Dec 29, after the need date) | buy (Xometry least) |
| MK-21c | FT-1V (Jan 6) | 2 | $487 / $427 / $536 | $819 / $879 / $1,027 | Jan 4 / Jan 5 / Dec 28 | 3.38 | $220 | - / - | $220 | Q64-1916-5987 | make (in house costs less) | make |
| MK-22a | S1 (Dec 18) | 1 | $158 / $146 / $161 | $158 / $146 / $161 | Dec 29 / Dec 29 / Dec 22 | 3.69 | $240 | $167 / $167 | $240 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry standard) |
| MK-22b | S1 (Dec 18) | 1 | $219 / $467 / $822 | $219 / $467 / $822 | Dec 31 / Dec 23 / Dec 18 | 5.23 | $340 | - / - | $340 | Q72-4189-4101 | make (in house costs less) | buy (Xometry least) |
| MK-24 | FT-1T3 (Jan 6) | 1 | $261 / $387 / $495 | $261 / $387 / $495 | Jan 4 / Jan 4 / Dec 23 | 7.27 | $473 | $444 / $444 | $1,273 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-24s | FT-1T3 (Jan 6) | 4 | not priced | not priced | - | 2.18 | $142 | - / - | $142 | Q40-5948-6033 | make (Xometry: Macor is not among Xometry's 62 CNC materials (no ceramic or glass; 'Other' covers metal and plastic only); uploaded in Q40-5948-6033, then removed from it so its aluminum price can't be ordered) |  |
| MK-25 | FT-1T3 (Jan 6) | 1 | $233 / $327 / $384 | $233 / $327 / $384 | Dec 31 / Dec 30 / Dec 23 | 5.59 | $363 | $270 / $270 | $363 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-26 | FT-1T3 (Jan 6) | 4 | $180 / $203 / $230 | $244 / $451 / $508 | Dec 31 / Dec 30 / Dec 22 | 3.86 | $251 | $231 / $446 | $251 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27a | FT-1T3 (Jan 6) | 1 | $199 / $307 / $371 | $199 / $307 / $371 | Jan 4 / Jan 4 / Dec 24 | 7.04 | $458 | $407 / $407 | $458 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27c | FT-1T3 (Jan 6) | 1 | $215 / $350 / $421 | $215 / $350 / $421 | Dec 31 / Dec 30 / Dec 23 | 8.09 | $526 | $372 / $372 | $526 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27b | FT-1T3 (Jan 6) | 1 | $180 / $350 / $615 | $180 / $350 / $615 | Dec 31 / Dec 23 / Dec 18 | 2.49 | $162 | - / - | $162 | Q40-5948-6033 | make (in house costs less) | make |
| MK-27d | FT-1T3 (Jan 6) | 1 | $162 / $258 / $432 | $162 / $258 / $432 | Dec 31 / Dec 23 / Dec 18 | 2.35 | $153 | - / - | $153 | Q40-5948-6033 | make (in house costs less) | make |
| MK-28a | FT-1T3 (Jan 6) | 1 | $186 / $301 / $399 | $186 / $301 / $399 | Jan 5 / Dec 29 / Dec 22 | 1.33 | $86 | $23 / $23 | $109 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-28b | FT-1T3 (Jan 6) | 1 | $172 / $256 / $338 | $172 / $256 / $338 | Jan 5 / Dec 29 / Dec 22 | 0.83 | $54 | $20 / $20 | $74 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-28c | FT-1T3 (Jan 6) | 1 | $163 / $152 / $169 | $163 / $152 / $169 | Dec 30 / Dec 29 / Dec 22 | 4.91 | $319 | - / - | $319 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry standard) | buy (Xometry standard) |
| MK-28d | FT-1T3 (Jan 6) | 1 | $157 / $150 / $162 | $157 / $150 / $162 | Dec 30 / Dec 29 / Dec 22 | 4.88 | $317 | - / - | $317 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry standard) | buy (Xometry standard) |
| MK-28e | FT-1T3 (Jan 6) | 1 | $184 / $251 / $305 | $184 / $251 / $305 | Dec 31 / Dec 30 / Dec 23 | 5.15 | $335 | - / - | $335 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry least) | buy (Xometry least) |
| MK-29a | FT-1T3 (Jan 6) | 1 | $184 / $233 / $281 | $184 / $233 / $281 | Dec 29 / Dec 29 / Dec 22 | 4.41 | $287 | $397 / $397 | $287 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-29b | FT-1T3 (Jan 6) | 10 | $173 / $182 / $218 | $235 / $475 / $554 | Dec 29 / Dec 29 / Dec 22 | 4.94 | $321 | $639 / $1,499 | $321 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-29c | FT-1T3 (Jan 6) | 1 | $202 / $284 / $340 | $202 / $284 / $340 | Dec 30 / Dec 30 / Dec 23 | 6.94 | $451 | $140 / $140 | $451 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-29d | FT-1T3 (Jan 6) | 2 | $149 / $119 / $137 | $157 / $168 / $194 | Dec 29 / Dec 24 / Dec 21 | 2.32 | $151 | - / - | $151 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | make |
| MK-30 | FT-1T3 (Jan 6) | 1 | $162 / $158 / $182 | $162 / $158 / $182 | Dec 30 / Dec 29 / Dec 22 | 3.48 | $226 | - / - | $226 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry standard) | buy (Xometry standard) |
<!-- pieces:end -->

## For the next run

- **Macor:** MK-03s and MK-24s need a ceramics shop or stay in house.
- **MK-24:** its instant price ($261–495) is a CNC price for a bore the plan cuts by wire EDM
  (112.20 × 51.20 +0.03/0, R5 corners, 40 deep, walls square within 0.02). The note says so, and
  Xometry has no wire EDM option, so confirm with Xometry that the bore is quoted as drawn before
  counting on the saving against the plan's outside EDM.
- **Exact geometry:** re-quote the flat study's simplified pieces (MK-05, MK-09c, MK-15c, MK-26 and
  MK-29b) from `fab/parts.py` before ordering them machined, and give MK-20c a STEP with its wedge
  faces.
- **Drawing reads:** check the "1 Mismatch" flags against this page before an order, and remove
  MK-09e's extra drawing copies.
- **Early pieces:** to get Xometry's expedite tier, put them on a quote of their own, of 8 parts
  or fewer (the largest quote seen to offer it). Whether the limit is the part count or the
  quote's value is not known.
- **The route:** the script's [README](../../../analysis/outsourcing/xometry/README.md) covers
  this run's findings: the tube and sheet auto-classification, the process-change dialog, the
  tiers behind the cards, and the `leads` command. `CLAUDE.md`'s Xometry section could gain two
  lines from it: check the process Xometry picks, and quote early pieces on small quotes.

## Files

- [`xometry-quotes.csv`](xometry-quotes.csv): one row per piece, with every price, date, setting
  and call. [`xometry/tables.md`](xometry/tables.md) and [`xometry/totals.json`](xometry/totals.json)
  have the tables and totals.
- [`xometry/results/`](xometry/results/): each batch's record, with the cards as read (at quantity 1
  and at the FT-1 quantity), the settings entered, the DFM text, and Xometry's own record of each
  part's tiers (`own`).
- [`xometry/manifest.json`](xometry/manifest.json) and [`xometry/step/`](xometry/step/): what went
  up for each piece.
- [`xometry_quote.py`](../../../analysis/outsourcing/xometry/xometry_quote.py),
  [`fast_track_manifest.py`](../../../analysis/outsourcing/xometry/fast_track_manifest.py) and
  [`fast_track_tables.py`](../../../analysis/outsourcing/xometry/fast_track_tables.py): the
  script, the manifest builder and the tables (rerun `fast_track_tables.py` to rebuild the CSV and
  the tables here).
