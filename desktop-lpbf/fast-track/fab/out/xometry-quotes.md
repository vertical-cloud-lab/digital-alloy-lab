# Xometry quotes for the fast track (2026-12-11)

[Issue 367](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/367) asked for a Xometry
instant quote for every fast-track piece in [`pieces.json`](pieces.json) except the bought and
hand-cut ones: the CNC, lathe and EDM pieces, plus the sheet pieces as Xometry sheet metal. Each
piece went up with its drawing from [`fab/drawings/`](../drawings/), with the drawing's material,
finish, threads and tolerance callouts set, at its FT-1 quantity. Each is set against the fab
plan's own cost: the plan's hours at $65/h, plus SendCutSend for the sheet pieces. The run used
the route from the [login test](xometry-test.md) (PR 369): the Onshape rig, with its browser
going out through the CubXL Pi.

**The design moved during the run.** PR 364's integration merged into the fast-track branch at
17:18 UTC, after the first eight quotes. This branch merged it too, and the 25 pieces it changed
or added went up again on three more quotes ([below](#the-design-moved-during-the-run)). So this
write-up is for the merged design (`7f43d8c9`): **76 pieces**, 9 of them sheet.

**Short answer.** Eleven quotes, all made 2026-12-11, priced 74 of the 76 pieces instantly. Four
more small quotes tested Xometry's expedite tier. The two Macor pieces weren't priced, because
Xometry doesn't offer Macor. Every priced piece passed Xometry's DFM checks except seven, which got
a wall-thickness warning. Prose figures here are rounded to the nearest $500, per `CLAUDE.md`.
Exact prices are in the tables and in [`xometry-quotes.csv`](xometry-quotes.csv).

- **Everything from Xometry** comes to about $16,000 at the cheapest lead time, $24,000 at
  Standard and $32,500 at Fastest. Fastest is the expedite tier where a quote offers it, so the
  small quotes make it dearer. The fab plan's own cost for the same 74 pieces is about $21,500, of
  which about $21,000 is 319 expected hours at $65/h.
- **Buying only where Xometry costs less** comes to about $14,500 at the cheapest lead time (51
  pieces bought, 23 by the plan), $17,000 at Standard and $18,500 at Fastest.
- **On the schedule, most early pieces stay with the plan.** For a Monday Dec 14 order (the
  schedule's order day), the main quotes get 6 of the 29 machined S1, S2 and FT-0 pieces there by
  their need dates (Dec 18 and Dec 21), and cost more than the shop for all 6. Xometry's expedite
  tier would get more of them there, but none of the big quotes offers it: it seems a quote offers
  it only when every part on it qualifies. A check quote of the 8 early pieces closest to their
  in-house cost got it: 3 production days, so all 8 arrive Dec 18, at 1.4–1.7 times the standard
  price. Three of them (MK-09d, MK-22a and MK-11a) then come in just under the plan's cost, by
  $9–18 each, and so does MK-09e on a quote of its own ($298 against $320).
- **The calls** buy 31 pieces from Xometry (those four, and 27 from FT-1, FT-1V and FT-1T3), buy
  the 9 sheet pieces from SendCutSend as the plan does, and make the other 34 and the 2 Macor
  pieces. That comes to about $17,000: about $7,000 to Xometry, under $500 to SendCutSend for the
  parts (MK-15d isn't quoted there yet), and about $9,500 of shop time. The shop's hours drop
  from 319 to 156. Expedite has a 2 pm Eastern order cutoff, so the four early buys need the
  order in by then on Dec 14.
- **Two calls changed after the merge.** MK-02j's cover grew from 11.0 to 26.7 mm tall, and
  Xometry's price for it rose above the plan's cost, so it moved in house. The plan's hours for it
  are still for the old cover, though (below). MK-09e, now one gusset, moved to Xometry on its own
  quote's expedite.

## The quotes

<!-- quotes:begin -->
| Quote | Batch | Pieces priced | Made | Configuring, s per piece | Arrives (cards): LE / Std / Fast | Xometry tier behind each card: LE / Std / Fast |
|---|---|---|---|---|---|---|
| `Q01-4892-9379` | 1-cnc-frame-window-optics | 9 (+4 since quoted again at the merged design) | 2026-12-11 | 43 | Dec 31 / Jan 4 / Dec 24 | economy (outside the US) / domestic economy / standard |
| `Q18-9555-8063` | 2-cnc-beds-gas-stage | 9 (+3 since quoted again at the merged design; +MK-19, since dropped from the design) | 2026-12-11 | 47 | Dec 30 / Dec 31 / Dec 22 | economy (outside the US) / domestic economy / standard |
| `Q64-1916-5987` | 3-cnc-cube-ft1v | 5 (+5 since quoted again at the merged design) | 2026-12-11 | 49 | Jan 5 / Jan 7 / Dec 28 | economy (outside the US) / domestic economy / standard |
| `Q41-3987-0570` | 4-cnc-t3-bed | 8 (+2 since quoted again at the merged design) | 2026-12-11 | 46 | Dec 31 / Dec 31 / Dec 23 | economy (outside the US) / domestic economy / standard |
| `Q22-7546-7128` | 5-turned | 7 (+7 since quoted again at the merged design) | 2026-12-11 | 56 | Jan 4 / Jan 6 / Dec 28 | economy (outside the US) / domestic economy / standard |
| `Q40-5948-6033` | 6-non-aluminum | 2 | 2026-12-11 | 42 | Dec 30 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
| `Q55-1810-0809` | 7-sheet-metal | 8 | 2026-12-11 | 30 | Jan 6 / Dec 31 / Dec 23 | economy (outside the US) / standard / expedite |
| `Q72-4189-4101` | 8-mk22b-pr364 | 1 | 2026-12-11 | 41 | Dec 30 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
| `Q05-7828-8240` | 9a-current-s1-s2 | 6 | 2026-12-11 | 42 | Dec 31 / Dec 31 / Dec 23 | economy (outside the US) / domestic economy / standard |
| `Q93-8318-8934` | 9b-current-ft0 | 5 | 2026-12-11 | 58 | Jan 5 / Dec 31 / Dec 21 | economy (outside the US) / standard / expedite |
| `Q29-1022-2518` | 9c-current-later | 14 | 2026-12-11 | 53 | Jan 5 / Jan 7 / Dec 30 | economy (outside the US) / domestic economy / standard |
| `Q49-7105-8688` | 9-expedite-check (check: a few pieces again, on a small quote) | 7 (+1 since quoted again at the merged design) | 2026-12-11 | 37 | Dec 31 / Dec 22 / Dec 17 | economy (outside the US) / standard / expedite |
| `Q51-7894-4260` | 9d-expedite-check-s1s2 (check: a few pieces again, on a small quote) | 5 | 2026-12-11 | 36 | Dec 31 / Dec 31 / Dec 22 | economy (outside the US) / domestic economy / standard |
| `Q42-8246-4876` | 9e-expedite-probe-mk09d (check: a few pieces again, on a small quote) | 1 | 2026-12-11 | 42 | Dec 28 / Dec 21 / Dec 17 | domestic economy / standard / expedite |
| `Q58-2541-8474` | 9f-expedite-probe-mk09e (check: a few pieces again, on a small quote) | 1 | 2026-12-11 | 42 | Dec 30 / Dec 21 / Dec 18 | economy (outside the US) / standard / expedite |
<!-- quotes:end -->

Each quote opens at `https://www.xometry.com/quoting/quote/<number>/` for the account that made it.
Ordering goes through Sterling (ME Orders), per `CLAUDE.md`; nothing here was ordered. The dates
on the cards are Xometry's, for an order placed Dec 11, and on each quote they are the same for
every part: the slowest part's (next section). "Configuring" is the script's time per piece, from
opening the part's configuration to saving it.

**The three cards aren't the same three tiers on every quote.** Xometry's own record of each quote
lists five tiers per part: economy, domestic economy, standard, expedite and super expedite. Each
card shows one of them (the last column above). On the six 10- to 14-part CNC quotes, the cards
are economy, domestic economy and standard, and expedite can't be selected. Most of the small
quotes (1 to 8 parts) show economy, standard and expedite, but two show the big quotes' set
(below), and MK-09d's one-part quote shows domestic economy, standard and expedite. Economy is
made outside the US, since the account's Manufacturing Origin is Xometry's default, "Global".
The other tiers are made in the US. On some quotes, Standard (domestic economy) arrives later than
Least Expensive.

### The design moved during the run

At 17:18 UTC, while the first eight quotes were being written up, PR 364's integration and the
rest of the fast track's open work merged into `claude/desktop-lpbf-fast-track`, at `7f43d8c9`.
The first eight quotes had used the branch at `c4007f02`, plus PR 364's MK-22b. This branch then
merged `7f43d8c9`, and every piece was compared between the two commits: its solid's volume,
bounding box and face count, and its drawing's callouts.

- **48 pieces were unchanged** and keep their first quote.
- **23 changed shape.** MK-22b had already been quoted at PR 364's geometry (Q72-4189-4101). MK-12
  and MK-12b changed only by a slot 2 mm wider (2.5% of their volume), so they keep their first
  quote too. The other **20 were quoted again**.
- **MK-09e** went from three gussets to one full triangle, so it was quoted again at quantity 1.
  The other two gussets are now a new piece, MK-09g.
- **MK-19** (3 port rings, one design for the camera port and the two light ports) is no longer
  in the design. **MK-19b** (camera port blocks, 2) and **MK-21a** (light-port blocks, 2) replace
  it, each with its boss at an angle.
- **Four pieces are new:** MK-09g, MK-15d (a bent sheet hold-down over the AE sensor), MK-19b
  and MK-21a.

That made **25 pieces on three more quotes**, split by need date (the quotes table). Their STEP
files were exported from `fab/parts.py` at `7f43d8c9`, into
[`fab/out/xometry/step/current/`](xometry/step/current/), and their drawings are that commit's.
The first quotes stay in `results/`, and the CSV's `xometry_superseded_quotes` column names the
quote each re-quoted piece replaced. The tables count each piece once, on its latest quote.

| Piece | Before the merge | After |
|---|---|---|
| MK-02e, MK-02j (covers) | 10.8 and 11.0 tall | 26.6 and 26.7 tall |
| MK-13, MK-14, MK-21c (plates) | 22.9 thick | 15.2 thick |
| MK-10a, MK-10b (beam tube sections) | 124.6 and 21.7 long | 108.9 and 29.4 long |
| MK-06b (piston rod) | 105.6 long | 97.9 long |
| MK-08c | 46 × 9 × 4 | 46 × 11.5 × 4 |
| MK-15c | no tapped holes | 1 × M3 tapped, for MK-15d |
| MK-20c (wedges) | 1.67°, 3.39° and 2.34° | 1.42°, 2.87° and 2.48° |
| MK-02d | slide pocket 1.30 deep | 1.20 deep |

The rest (MK-04, MK-06a, MK-06c, MK-08d, MK-08f, MK-09a, MK-25 and MK-28d) changed by 4% of
their volume or less.

Four things haven't caught up with the merge:

- **MK-02e and MK-02j are unresolved in the fab plan** ([issue 363](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/363)).
  The 26.6 mm covers are taller than their 1/2 in. plate, and their M4 screws no longer reach.
  The plan's hours are still for the 10.9 and 11.0 mm programs. So the quote prices a cover
  that may still change, against hours for the old one.
- **SendCutSend's prices** were read before the merge. For the 20 reshaped pieces they are left
  out, and the CSV says why. None of the 20 is a sheet piece, so no call depends on them. MK-12's
  price is for the slot 2 mm narrower. The new sheet piece, MK-15d, has no SendCutSend quote yet.
- **The flat study** ([`hours_flat.csv`](../../flat/out/hours_flat.csv)) wasn't rerun at the merge.
  Its routes and hours for the reshaped pieces are for the earlier shapes.
- **The first check quote** (below) priced MK-09a's earlier shape. MK-09a's call uses its new
  quotes, neither of which offered expedite.

The fab plan's hours ([`hours.csv`](hours.csv)) are the merged commit's own. Its CAM was
re-posted against the merged shapes for MK-08c, MK-08d, MK-08f, MK-10a, MK-10b, MK-13, MK-14,
MK-15c and MK-28d (`69a27129`), and the hours moved by under 0.3 h for the reshaped pieces.
MK-09e's hours went from three gussets to one (5.13 to 4.92 h; most of a piece's hours are CAM
and setup, not cutting).

## Totals

<!-- totals:begin -->
| Lead time | Pieces | All by the fab plan | All Xometry | Cheapest mix | From Xometry / by the plan |
|---|---|---|---|---|---|
| Least Expensive | 74 | $21,691 | $15,936 | $14,254 | 51 / 23 |
| Standard | 74 | $21,691 | $24,201 | $17,248 | 36 / 38 |
| Fastest | 74 | $21,691 | $32,465 | $18,467 | 27 / 47 |
| Any: the cheapest of the three, per piece | 74 | $21,691 | $15,738 | $14,092 | 51 / 23 |
| **The calls:** the cheapest option that arrives by the piece's need date (SendCutSend too, for sheet pieces) | 74 | | | **$17,225** | 31 Xometry + 9 SendCutSend / 34 |
| Not priced by Xometry (in house in every mix) | 2 | $284 | | | |
<!-- totals:end -->

"All by the fab plan" is each piece's fab-plan cost: its expected hours at $65/h, plus SendCutSend's
price for the sheet pieces the plan buys there, plus the outside wire EDM on MK-24 at the middle of
the plan's $350–1,250 estimate. MK-12b and MK-15d have no SendCutSend price yet, so their plan
cost is only their prep hours. A mix takes, per piece, the cheaper of the plan and that Xometry
option. The calls (next sections) add the need dates.

### By state

<!-- states:begin -->
| State | Needed by | Pieces priced | By the fab plan | Xometry LE | Xometry Std | Xometry Fast | The calls: Xometry / SendCutSend / in house | The calls' cost | Shop hours (expected): all / under the calls |
|---|---|---|---|---|---|---|---|---|---|
| S1 | 2026-12-18 | 11 | $3,222 | $2,289 | $2,836 | $3,547 | 3 / 1 / 7 | $3,177 | 49.3 / 35.4 |
| S2 | 2026-12-18 | 7 | $1,803 | $1,515 | $2,368 | $2,998 | 0 / 0 / 7 | $1,803 | 27.7 / 27.7 |
| FT-0 | 2026-12-21 | 13 | $3,828 | $2,698 | $5,516 | $9,119 | 1 / 1 / 11 | $3,810 | 58.8 / 52.4 |
| FT-1 | 2026-12-23 | 10 | $2,251 | $1,869 | $2,412 | $2,944 | 5 / 4 / 1 | $1,756 | 33.7 / 10.4 |
| FT-1V | 2027-01-06 | 14 | $4,085 | $3,787 | $5,194 | $6,415 | 8 / 1 / 5 | $3,130 | 62.8 / 20.5 |
| FT-1T3 | 2027-01-06 | 19 | $6,503 | $3,778 | $5,875 | $7,442 | 14 / 2 / 3 | $3,549 | 87.0 / 9.3 |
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
  one business day earlier. Ordering today would change three calls, MK-02a, MK-09g and MK-16,
  which would then arrive in time from Xometry and save under $500 between them.
- **Need dates** come from the flat study's two-person schedule
  ([`schedule_flat.json`](../../flat/out/schedule_flat.json), expected hours, orders on Dec 14):
  S1 and S2 pieces by Dec 18, FT-0's by Dec 21 and FT-1's by Dec 23. FT-1V and FT-1T3 come after
  the first coupons (Jan 6).

### Expedite: the check quotes

On the big CNC quotes, Xometry's record lists an expedite tier for every part, but marks it not
selectable, with the same production days as standard. So those quotes' Fastest card is the
standard tier, which gets few early pieces there in time. To see whether a smaller quote changes
that, the 8 early pieces whose in-house cost was closest to Xometry's went up again on their own,
with the same files and settings, as **`Q49-7105-8688`** (`9-expedite-check` in the
[`checks/`](xometry/checks/) folder):

- **Expedite is offered** on the 8-part quote, at 3 production days against standard's 4–5. All
  8 pieces arrive Dec 18 from a Dec 14 order, in time for S1 and FT-0.
- **It costs 1.4–1.7 times the standard price.** Every other tier's price and lead time matched
  the pieces' main quotes to the cent.
- **Three pieces come in under the plan's cost:** MK-09d ($332 against $346), MK-22a ($231
  against $240) and MK-11a ($398 against $416). That is within 5%, under 20 minutes of shop
  time each, so the call is close to a tie on cost. What it buys is the shop's time before
  Dec 18. MK-11b is $4 over.
- **No other early piece would come under the plan** even at the lowest premium seen (1.42 times
  standard), so they weren't re-quoted.

**A small quote doesn't always get expedite, though.** After the merge, the 6 S1 and S2 pieces at
the merged design went up together (`Q05-7828-8240`), and the 5 FT-0 pieces (`Q93-8318-8934`):

| Quote (UTC) | Parts | Expedite |
|---|---|---|
| `Q49-7105-8688` (17:50) | the 8 early pieces above | offered, 3 production days |
| `Q05-7828-8240` (18:12) | MK-02d, MK-02e, MK-09a, MK-09e, MK-09g, MK-10a (merged design) | not offered: standard's days, not selectable |
| `Q93-8318-8934` (18:24) | MK-04, MK-06a, MK-19b, MK-20c, MK-21a (merged design) | offered, 3–5 production days |
| `Q51-7894-4260` (18:48) | Q05's pieces without MK-10a | not offered; every tier as on Q05, to the cent |
| `Q42-8246-4876` (18:56) | MK-09d alone (unchanged since Q49) | offered, 3 production days |
| `Q58-2541-8474` (19:04) | MK-09e alone (merged design) | offered, 3 production days, $298 |

Re-reading Q49's record at 18:56 still showed its expedite offers, at the same prices, so a quote
keeps the tiers it was made with. The part count doesn't decide it (Q05 has fewer parts than
Q49), and neither did MK-10a (Q51). MK-09e got expedite alone but not with the other S1 and S2
pieces, so it seems a quote offers expedite only when every part on it qualifies, and one of
MK-02d, MK-02e, MK-09a and MK-09g doesn't. That would also explain the big quotes. Which pieces
qualify is Xometry's call. Those four weren't probed one by one: MK-02d and MK-02e cost more than
the plan even at standard, and MK-09a and MK-09g would need expedite at under 1.43 and 1.21 times
their standard price, against 1.42–2.17 for the CNC pieces here (1.53 for MK-09a's earlier shape
on Q49).

**Expedite has an order cutoff: 2 pm Eastern.** Its record carries 840 minutes after midnight,
against 1439 (11:59 pm) on every other tier, and `leads` now saves it as `order_cutoff_min`. Q58's
cards, read at 19:06 UTC, date expedite one business day later than Q42's, read at 18:58, for the
same 3 production days, so the cutoff is 19:00 UTC. The own dates here count expedite from the
order day, as if the order goes in before the cutoff on Dec 14.

**A piece's price can depend on its quote.** On `Q42`, MK-09d's every tier was 7–9% dearer than on
Q01 and Q49: expedite $355 against $332, standard $238 against $221. Its Least Expensive card
there is domestic economy, since economy (made outside the US) wasn't selectable. MK-09e's tiers on
Q58, alone, matched Q05's to the cent. So the expedite wins above, at $9–22 each, hold only on the
quotes that gave them.

The calls use the cheapest check-quote expedite for each piece (the CSV's
`xometry_expedite_check_*` columns), except where the piece changed shape after the check (MK-09a
on Q49). The check quotes' other cards repeat the main quotes' prices, apart from Q42's, so they
don't change any call.

## Make or buy, per piece

- **The fab plan's cost** is the expected hours from [`hours.csv`](hours.csv) (CAM, setups, machine
  time and deburr) × $65/h, plus what the plan buys outside for the piece, as in the totals.
  For a sheet piece the plan's hours are only the flat pattern and deburr, and SendCutSend cuts
  and bends it. Stock is in neither the plan's cost nor the hours, while Xometry's price includes
  it, along with shipping. The plan's hours are lab time that could go elsewhere, and $65/h is the
  plan's rate, not a cash cost. MK-22b uses PR 364's hours for the 84 mm flange (5.23 h
  expected), which the merged `hours.csv` now carries too.
- **Call (in time):** buy when Xometry's cheapest option that arrives by the need date costs less
  than the plan. Otherwise the plan's route stands: make it, or buy it from SendCutSend for a sheet
  piece. Where the flat study already turns a piece into a laser-cut flat part (OSH Cut, 25
  pieces), the call says so first. The Xometry price is then for the machined piece that the flat
  part replaces, and the totals count the machined piece.
- **Call (cost only):** the same comparison with the lead time ignored.

| The calls | Pieces | Cost |
|---|---|---|
| Buy from Xometry | 31 | about $7,000 |
| Buy from SendCutSend (sheet pieces, the plan's route) | 9 | under $500 for the 8 parts quoted there (MK-15d isn't yet), plus the plan's prep hours |
| Make in house | 34, plus the 2 Macor pieces | about $9,500 (156 expected hours, with the sheet prep) |

**The calls rest on the plan's expected hours, and they move a lot with them.** The plan gives a
low and a high figure too ([`hours.csv`](hours.csv)). At its low hours (159 h for these 74
pieces, about half the expected 319), Xometry wins only 1 piece and the calls come to about
$10,500. At its high hours (479 h), Xometry wins 43 and the calls come to about $21,000. So a
piece's call is only as firm as its hours, which are the plan's estimates, not shop records. The
early pieces move too. At the low hours, no S1, S2 or FT-0 piece is bought. At the high hours, 8
are bought on expedite (7 of Q49's 8, all but MK-09a, whose check price is for its earlier shape,
and MK-09e on Q58), and MK-20a on its main quote. (The other early pieces' expedite prices
weren't quoted.)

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
  in Laser Tube Cutting, the quote read "Manual Quote Required" for it, on Q22 and again on Q05.
  On the re-quotes the batch read the DFM before each process change settled, so it was re-read
  afterwards for the five pieces moved (MK-06a, MK-06b, MK-06c, MK-10a and MK-15d): all pass.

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

  Batches 2 to 8, the three re-quotes (9a to 9c) and the three check quotes ran this way, and
  batch 1 in steps. Each wrote `fab/out/xometry/results/<batch>.json` (the check quotes' are in
  `checks/`). Fix-ups re-applied one part (`part … --results`), set a
  quantity on the card (`qty`), re-read the quote (`read`), or read Xometry's own record of it
  (`leads`).
- **Time.** Upload and Xometry's geometry analysis took up to about 2 min per quote, and pairing
  the drawings up to 5 min more. Configuring took 25–65 s a piece, scripted. Reading the drawings
  for the manifest (73, then the 25 changed or new ones) took longer than the browser work.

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
- **Finish.** As machined, except black anodize on MK-18b, MK-19b, MK-20c and MK-21a.
- **Quantity.** Each part is read at quantity 1 and at its FT-1 quantity from `pieces.json`.
- **Inspection** is Standard, and **Manufacturing Origin** is Xometry's default, "Global".
- **Note.** Every part carries "Per attached drawing MK-xx: …", which names the callouts the
  settings can't hold, and the material as drawn.

Xometry picks each part's process and material itself, and got three groups wrong:

- **Tube pieces** (MK-06a–d, MK-10a and MK-10b) came in as Laser Tube Cutting, which has no
  tolerance or roughness settings. The manifest moves them to CNC. Xometry asks first ("Change
  process to CNC? The form is rebuilt for the new process"), and the script confirms. On the
  re-quotes, MK-10b came in as CNC, and MK-15d, a bent sheet piece, came in as CNC too and was
  moved to Sheet Metal.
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
| `flat/out/step-machined/` (the flat study's machined pieces) | 18 |
| `flat/out/step/` (sheet pieces as made, bent) | 7 |
| exported from `fab/parts.py` at `c4007f02` for this quote (no file in `flat/out/`) | 24 |
| exported from `fab/parts.py` at `7f43d8c9`, the merged design (the 25 pieces quoted again or new) | 23 |
| the same, as `fab/parts.py`'s CAM solid: the tube before it is slit in two (MK-10a, MK-10b) | 2 |
| `flat_a.mk12_bent()` with the cube's numbers, as one bent solid (MK-12b) | 1 |
| `fab/parts.py` at PR 364's `1a303249` (MK-22b, the 84 mm flange) | 1 |

Some files differ from the drawing, and each part's note says how:

- **The flat study's simplified versions** are a little smaller than the drawing. MK-05's OD is
  39.60 against 39.80 drawn, MK-26 is 111.4 × 50.4 against 112.00 × 51.00, and MK-29b's OD is
  24.6 against 24.80. MK-09c is the flat study's version on a bought angle. In each case the
  drawing's size is in the note. The price difference should be small, but a reviewer may
  re-price. (MK-15c's first quote used the flat study's version too, with its lead pocket open to
  the bottom. Its second used the merged `parts.py` solid.)
- **MK-10a and MK-10b** went up as the tube before slitting. The fab file has two half-shells, and
  SendCutSend read it as a two-part assembly. The slit is on the drawing and in the note.
- **MK-12b** is one bent solid built with `flat_a.mk12_bent()` and the cube's numbers. The fab file
  had two solids.
- **MK-13, MK-14 and MK-21c** are bought Ideal Vacuum plates in the lab's plan, machined in house.
  They are quoted here as made from 6061 stock, to price the alternative. Their notes say so.
- **MK-20c's three wedge faces** (1.42°, 2.87° and 2.48° since the merge) are only in the drawing
  and the note. The STEP is the plain threaded ring, so its price is a floor, as in the login test.
- **MK-19b and MK-21a** each have two blocks that differ only in the boss's angle (33.9° and 24.8°,
  and 15° and 30°). The STEP is one of each pair, so Xometry prices two alike. Both angles are in
  the note.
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
  the black anodize. MK-12b (the cube's shield) and MK-15d (new at the merge) have no
  SendCutSend quote yet. MK-12's is about $30, for its slot as it was before the merge (2 mm
  narrower).
- **Machined pieces:** SendCutSend's CNC service quotes 6061-T6 only. It was given the model alone,
  with no tolerances, threads or finish, so its price is a floor for the machined piece, not a
  quote to the drawing. It is shown for comparison and left out of the call. SendCutSend doesn't
  machine 304, PEEK or Macor.
- **MK-22b and the 20 pieces reshaped at the merge:** SendCutSend's prices were for the earlier
  shapes (`quotes/` didn't change in the merge), so they are left out.

## Checking the settings on every card

After each batch the script re-reads every card. The tables compare the card's settings with the
drawing's callouts in the manifest: thread count, tolerance band and how many features hold it,
roughness and its number of faces, and finish. **All 76 cards match** (the
`xometry_settings_check` column of the CSV).

The manifest's thread counts, read off the drawings, were also checked against the fab plan's own
count of tapped holes ([`hours.csv`](hours.csv), at the merge). They agree on 71 pieces. The
other 5 differ as expected: their threads are lathe work in the plan, not tapped holes (MK-20a's
lathe-tapped M6, MK-20c's two single-point C-mount threads, and the SM1 threads of MK-19b, MK-21a
and MK-22a).

The tightest tolerance bands got a second, scripted check too. It parsed each piece's tolerance
callouts in [`pieces.json`](pieces.json) (the text the drawings print) and compared the tightest
band with the one entered. All 19 differences (the same on the merged design) are one of three
kinds, none an error:

- **A callout within 2% of a Xometry option, entered as that option.** For example ±0.05 mm went
  in as ±.002″ (±0.0508 mm), and a 0.05 mm squareness zone as ±.001″. The exact callout is in
  the note.
- **PEEK's 2.00 ± 0.05 mm thickness** (MK-27b and MK-27d), which the drawings give as the sheet's,
  as bought, not machined. It is in the note, and the cards keep PEEK's standard ±.010″.
- **The Macor standoffs' matched length** (four alike within 0.01 mm), which wasn't priced.

The same check on roughness found the smallest Ra in each piece's callouts entered on all 76.

## What Xometry read from the drawings, and DFM

Xometry pairs each drawing with its model by file name and reads material, finish, threads and
inserts from it. Material matched on every card that lists the readings. **It miscounted threads
again.** Its count differed from the drawing's on 17 pieces, mostly by reading clearance,
counterbored and countersunk holes as tapped. (MK-09g's 6 is its two gussets' 3 each, where the
setting is per part.) The drawing's tapped count was entered every time, which marks the card "1
Mismatch" (or 2, where Xometry also misread an insert). A reviewer sees the mismatch before an
order, and the note explains it. The table lists every piece whose thread read differs or whose
DFM isn't a clean pass, on its latest quote. Finish mismatches are in the notes below it.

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
| MK-09g | 3 | 6 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-10a | 8 | not listed | yes: none listed as matching; 1 mismatch | 8/8 passed |
| MK-11a | 0 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-11b | 0 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-15a | 0 | mismatch | yes: Material, Finish match; 2 mismatch | 8/8 passed |
| MK-15c | 1 | 6 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-17b | 0 | 2 | yes: Material, Finish, Inserts match; 1 mismatch | 15/15 passed |
| MK-19b | 1 | 10 | yes: Material, Finish, Inserts match; 1 mismatch | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-21a | 1 | 6 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-21c | 0 | 8 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-28c | 2 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
| MK-29a | 0 | 3 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-29b | 0 | 2 | yes: Material, Finish, Inserts match; 1 mismatch | 8/8 passed |
| MK-29c | 3 | matches | yes: Material, Finish, Threads and Tapped Holes, Inserts match | Wall Thickness Check: Warning (thicken to 0.024″) |
<!-- reads:end -->

- **Threads:** where the table gives a number, that is what Xometry counted ("Drawing Shows: N"),
  against the drawing's count entered. Where it says "mismatch", the card flagged it but the
  dialog didn't give Xometry's count.
- **Finish:** on the first quotes, the card's one mismatch on MK-06c, MK-10a and MK-10b was the
  finish (checked in each part's configuration). MK-10a's and MK-10b's drawings say "black
  anodize inside optional", and Xometry read both Standard and Black Anodize from them, so as
  machined alone shows as a mismatch. As machined is what the drawings call for, with the anodize
  optional. On MK-06c, the 304 tube, the card flagged the finish without marking any option as
  the drawing's. Its drawing's only finish callout is the polished gland zone (Ra 0.4 µm), which
  is in its roughness setting. On the re-quotes, MK-06a's and MK-10b's cards again leave Finish
  out of their matches with one mismatch, MK-06c's card is clean, and MK-10a's lists no reading
  as matching, so its thread read is "not listed".
- **MK-09e:** on Q01 its card showed no drawing read, although the drawing was attached, and
  re-attaching it left three copies of the PDF on the part. Its new quote, Q05, reads the drawing
  cleanly, so order it from there.
- **DFM:** every CNC piece passed all 8 checks and every sheet piece all 15, except MK-02f, MK-08c,
  MK-11a, MK-11b, MK-19b, MK-28c and MK-29c. Each got "Wall Thickness Check: Warning", with a
  suggestion to thicken the thin wall to 0.024″ (0.6 mm). These are warnings, and Xometry priced
  all seven.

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
| MK-02d | S2 (Dec 18) | 1 | $170 / $194 / $233 | $170 / $194 / $233 | Dec 30 / Dec 29 / Dec 22 | 2.41 | $157 | - / - | $157 | Q05-7828-8240 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-02e | S2 (Dec 18) | 1 | $186 / $191 / $228 | $186 / $191 / $228 | Dec 30 / Dec 29 / Dec 22 | 2.38 | $155 | - / - | $155 | Q05-7828-8240 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-02g | FT-1V (Jan 6) | 1 | $197 / $233 / $282 | $197 / $233 / $282 | Dec 29 / Dec 30 / Dec 22 | 4.71 | $306 | - / - | $306 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-02h | FT-1V (Jan 6) | 1 | $182 / $224 / $272 | $182 / $224 / $272 | Dec 29 / Dec 29 / Dec 22 | 3.74 | $243 | - / - | $243 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-02i | FT-1V (Jan 6) | 1 | $164 / $166 / $195 | $164 / $166 / $195 | Dec 28 / Dec 24 / Dec 21 | 2.23 | $145 | - / - | $145 | Q64-1916-5987 | make (in house costs less) | make |
| MK-02j | FT-1V (Jan 6) | 1 | $168 / $156 / $181 | $168 / $156 / $181 | Dec 28 / Dec 24 / Dec 22 | 2.21 | $144 | - / - | $144 | Q29-1022-2518 | make (in house costs less) | make |
| MK-02f | FT-1V (Jan 6) | 1 | $226 / $379 / $515 | $226 / $379 / $515 | Dec 31 / Jan 4 / Dec 24 | 6.03 | $392 | - / - | $392 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-03 | FT-0 (Dec 21) | 1 | $237 / $345 / $405 | $237 / $345 / $405 | Dec 30 / Dec 30 / Dec 23 | 5.44 | $354 | $411 / $411 | $354 | Q18-9555-8063 | make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-03s | FT-0 (Dec 21) | 4 | not priced | not priced | - | 2.18 | $142 | - / - | $142 | Q40-5948-6033 | make (Xometry: Macor is not among Xometry's 62 CNC materials (no ceramic or glass; 'Other' covers metal and plastic only); uploaded in Q40-5948-6033, then removed from it so its aluminum price can't be ordered) |  |
| MK-04 | FT-0 (Dec 21) | 1 | $211 / $383 / $689 | $211 / $383 / $689 | Dec 30 / Dec 24 / Dec 18 | 7.02 | $456 | - / - | $456 | Q93-8318-8934 | make (in house costs less) | buy (Xometry least) |
| MK-05 | FT-0 (Dec 21) | 10 | $176 / $194 / $237 | $254 / $534 / $694 | Dec 29 / Dec 29 / Dec 21 | 5.09 | $331 | $685 / $1,603 | $331 | Q22-7546-7128 | make (in house costs less) | buy (Xometry least) |
| MK-06a | FT-0 (Dec 21) | 1 | $255 / $688 / $1,248 | $255 / $688 / $1,248 | Jan 5 / Dec 29 / Dec 21 | 6.32 | $411 | - / - | $411 | Q93-8318-8934 | make (in house costs less) | buy (Xometry least) |
| MK-06b | FT-1V (Jan 6) | 1 | $264 / $572 / $712 | $264 / $572 / $712 | Jan 5 / Jan 5 / Dec 29 | 6.32 | $411 | - / - | $411 | Q29-1022-2518 | buy (Xometry least) | buy (Xometry least) |
| MK-06c | FT-1T3 (Jan 6) | 1 | $265 / $594 / $752 | $265 / $594 / $752 | Jan 5 / Jan 5 / Dec 29 | 6.58 | $428 | - / - | $428 | Q29-1022-2518 | buy (Xometry least) | buy (Xometry least) |
| MK-06d | FT-1T3 (Jan 6) | 1 | $217 / $409 / $516 | $217 / $409 / $516 | Jan 4 / Jan 4 / Dec 24 | 4.7 | $306 | - / - | $306 | Q22-7546-7128 | buy (Xometry least) | buy (Xometry least) |
| MK-07 | FT-0 (Dec 21) | 1 | $193 / $252 / $301 | $193 / $252 / $301 | Dec 31 / Dec 30 / Dec 23 | 6.07 | $395 | $155 / $155 | $395 | Q18-9555-8063 | make (in house costs less) | buy (Xometry least) |
| MK-08a | FT-1 (Dec 23) | 1 | $184 / $302 / $402 | $184 / $302 / $402 | Jan 5 / Dec 29 / Dec 22 | 1.08 | $70 | $18 / $18 | $88 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-08b | FT-1 (Dec 23) | 1 | $174 / $269 / $356 | $174 / $269 / $356 | Jan 5 / Dec 29 / Dec 22 | 1.08 | $70 | $16 / $16 | $86 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-08c | FT-1 (Dec 23) | 1 | $161 / $154 / $171 | $161 / $154 / $171 | Dec 29 / Dec 29 / Dec 23 | 4.9 | $318 | - / - | $318 | Q29-1022-2518 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-08d | FT-1 (Dec 23) | 1 | $157 / $151 / $164 | $157 / $151 / $164 | Dec 29 / Dec 29 / Dec 23 | 4.88 | $317 | - / - | $317 | Q29-1022-2518 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-08f | FT-1V (Jan 6) | 1 | $157 / $149 / $161 | $157 / $149 / $161 | Dec 29 / Dec 29 / Dec 23 | 4.87 | $317 | - / - | $317 | Q29-1022-2518 | buy (Xometry standard) | buy (Xometry standard) |
| MK-08e | FT-1 (Dec 23) | 1 | $171 / $219 / $265 | $171 / $219 / $265 | Dec 31 / Dec 30 / Dec 23 | 5.05 | $328 | - / - | $328 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry least) |
| MK-09a | S1 (Dec 18) | 1 | $237 / $279 / $319 | $237 / $279 / $319 | Jan 4 / Jan 4 / Dec 23 | 7.01 | $456 | - / - | $456 | Q05-7828-8240 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 23, after the need date) | buy (Xometry least) |
| MK-09c | S1 (Dec 18) | 4 | $152 / $135 / $158 | $183 / $263 / $314 | Dec 28 / Dec 24 / Dec 21 | 3.66 | $238 | $313 / $609 | $238 | Q01-4892-9379 | make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-09d | S1 (Dec 18) | 1 | $216 / $195 / $221 | $216 / $195 / $221 | Dec 29 / Dec 29 / Dec 22 | 5.33 | $346 | $221 / $221 | $346 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry standard) |
| MK-09e | S1 (Dec 18) | 1 | $165 / $174 / $196 | $165 / $174 / $196 | Dec 31 / Dec 30 / Dec 22 | 4.92 | $320 | $279 / $279 | $320 | Q05-7828-8240 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q58-2541-8474) | buy (Xometry least) |
| MK-09g | S1 (Dec 18) | 2 | $159 / $154 / $173 | $173 / $234 / $264 | Dec 30 / Dec 29 / Dec 21 | 4.94 | $321 | - / - | $321 | Q05-7828-8240 | make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-09f | S1 (Dec 18) | 1 | $230 / $206 / $224 | $230 / $206 / $224 | Dec 30 / Dec 30 / Dec 23 | 4.79 | $311 | $154 / $154 | $311 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry standard) |
| MK-10a | S2 (Dec 18) | 1 | $344 / $748 / $1,018 | $344 / $748 / $1,018 | Jan 4 / Jan 4 / Dec 24 | 6.59 | $428 | - / - | $428 | Q05-7828-8240 | make (Xometry's earliest arrives Dec 24, after the need date) | buy (Xometry least) |
| MK-10b | FT-1V (Jan 6) | 1 | $216 / $355 / $459 | $216 / $355 / $459 | Dec 30 / Dec 30 / Dec 24 | 6.25 | $406 | - / - | $406 | Q29-1022-2518 | buy (Xometry least) | buy (Xometry least) |
| MK-10c | S2 (Dec 18) | 1 | $278 / $567 / $708 | $278 / $567 / $708 | Jan 4 / Jan 5 / Dec 28 | 5.37 | $349 | $715 / $715 | $349 | Q01-4892-9379 | make (Xometry's earliest arrives Dec 28, after the need date) | buy (Xometry least) |
| MK-10d | FT-1V (Jan 6) | 1 | $278 / $542 / $687 | $278 / $542 / $687 | Dec 31 / Jan 4 / Dec 24 | 5.32 | $346 | - / - | $346 | Q64-1916-5987 | buy (Xometry least) | buy (Xometry least) |
| MK-11a | FT-0 (Dec 21) | 1 | $172 / $205 / $248 | $172 / $205 / $248 | Dec 31 / Dec 30 / Dec 23 | 6.4 | $416 | - / - | $416 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry least) |
| MK-11b | FT-0 (Dec 21) | 1 | $175 / $210 / $254 | $175 / $210 / $254 | Dec 31 / Dec 30 / Dec 23 | 6.4 | $416 | - / - | $416 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry least) |
| MK-12 | FT-1 (Dec 23) | 1 | $183 / $283 / $421 | $183 / $283 / $421 | Jan 5 / Dec 29 / Dec 21 | 0.75 | $49 | $29 / $29 | $78 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-12b | FT-1V (Jan 6) | 1 | $181 / $280 / $415 | $181 / $280 / $415 | Jan 5 / Dec 29 / Dec 21 | 0.75 | $49 | - / - | $49 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route; not quoted there yet) | buy (SendCutSend, the fab plan's route; not quoted there yet) |
| MK-13 | FT-1V (Jan 6) | 1 | $444 / $597 / $692 | $444 / $597 / $692 | Jan 6 / Jan 8 / Dec 31 | 6.58 | $428 | - / - | $428 | Q29-1022-2518 | make (in house costs less) | make |
| MK-14 | FT-1V (Jan 6) | 1 | $429 / $521 / $622 | $429 / $521 / $622 | Jan 5 / Jan 7 / Dec 30 | 5.39 | $350 | - / - | $350 | Q29-1022-2518 | make (in house costs less) | make |
| MK-15a | FT-1 (Dec 23) | 1 | $255 / $216 / $246 | $255 / $216 / $246 | Dec 31 / Jan 4 / Dec 23 | 4.79 | $311 | - / - | $311 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-15b | FT-1 (Dec 23) | 1 | $172 / $157 / $170 | $172 / $157 / $170 | Dec 30 / Dec 29 / Dec 22 | 3.65 | $237 | - / - | $237 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry fastest) | buy (Xometry standard) |
| MK-15c | FT-1 (Dec 23) | 1 | $244 / $452 / $498 | $244 / $452 / $498 | Dec 30 / Dec 30 / Dec 24 | 6.75 | $439 | - / - | $439 | Q29-1022-2518 | make (Xometry's earliest arrives Dec 24, after the need date) | buy (Xometry least) |
| MK-15d | FT-1 (Dec 23) | 1 | $168 / $209 / $250 | $168 / $209 / $250 | Jan 4 / Jan 5 / Dec 29 | 0.75 | $49 | - / - | $49 | Q29-1022-2518 | buy (SendCutSend, the fab plan's route; not quoted there yet; Xometry's earliest arrives Dec 29, after the need date) | buy (SendCutSend, the fab plan's route; not quoted there yet) |
| MK-16 | FT-0 (Dec 21) | 1 | $160 / $153 / $178 | $160 / $153 / $178 | Dec 30 / Dec 29 / Dec 22 | 3.47 | $226 | - / - | $226 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | buy (Xometry standard) |
| MK-17b | FT-0 (Dec 21) | 1 | $168 / $248 / $366 | $168 / $248 / $366 | Jan 4 / Dec 29 / Dec 21 | 0.75 | $49 | $4 / $4 | $53 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-18a | S1 (Dec 18) | 1 | $202 / $223 / $254 | $202 / $223 / $254 | Dec 30 / Dec 29 / Dec 21 | 3.69 | $240 | $226 / $226 | $240 | Q18-9555-8063 | flat part (OSH Cut, the flat study's plan); machined: make (Xometry's earliest arrives Dec 21, after the need date) | buy (Xometry least) |
| MK-18b | S1 (Dec 18) | 2 | $168 / $248 / $308 | $177 / $272 / $340 | Jan 7 / Jan 4 / Dec 24 | 0.85 | $55 | $12 / $18 | $73 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route; Xometry's earliest arrives Dec 24, after the need date) | buy (SendCutSend, the fab plan's route) |
| MK-19b | FT-0 (Dec 21) | 2 | $254 / $711 / $1,258 | $298 / $1,168 / $2,538 | Jan 6 / Jan 4 / Dec 22 | 3.35 | $218 | - / - | $218 | Q93-8318-8934 | make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-21a | FT-0 (Dec 21) | 2 | $206 / $476 / $900 | $242 / $804 / $1,379 | Jan 6 / Dec 31 / Dec 22 | 3.51 | $228 | - / - | $228 | Q93-8318-8934 | make (Xometry's earliest arrives Dec 22, after the need date) | make |
| MK-20a | FT-0 (Dec 21) | 1 | $156 / $132 / $150 | $156 / $132 / $150 | Dec 28 / Dec 24 / Dec 21 | 1.57 | $102 | - / - | $102 | Q22-7546-7128 | flat part (OSH Cut, the flat study's plan); machined: make (in house costs less) | make |
| MK-20c | FT-0 (Dec 21) | 3 | $159 / $231 / $375 | $179 / $393 / $668 | Jan 5 / Dec 30 / Dec 21 | 3.41 | $222 | - / - | $222 | Q93-8318-8934 | make (in house costs less) | buy (Xometry least) |
| MK-21c | FT-1V (Jan 6) | 2 | $377 / $375 / $452 | $598 / $711 / $864 | Jan 4 / Jan 5 / Dec 29 | 3.38 | $220 | - / - | $220 | Q29-1022-2518 | make (in house costs less) | make |
| MK-22a | S1 (Dec 18) | 1 | $158 / $146 / $161 | $158 / $146 / $161 | Dec 29 / Dec 29 / Dec 22 | 3.69 | $240 | $167 / $167 | $240 | Q01-4892-9379 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry expedite, in Q49-7105-8688) | buy (Xometry standard) |
| MK-22b | S1 (Dec 18) | 1 | $219 / $467 / $822 | $219 / $467 / $822 | Dec 31 / Dec 23 / Dec 18 | 5.23 | $340 | - / - | $340 | Q72-4189-4101 | make (in house costs less) | buy (Xometry least) |
| MK-24 | FT-1T3 (Jan 6) | 1 | $261 / $387 / $495 | $261 / $387 / $495 | Jan 4 / Jan 4 / Dec 23 | 7.27 | $473 | $444 / $444 | $1,273 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-24s | FT-1T3 (Jan 6) | 4 | not priced | not priced | - | 2.18 | $142 | - / - | $142 | Q40-5948-6033 | make (Xometry: Macor is not among Xometry's 62 CNC materials (no ceramic or glass; 'Other' covers metal and plastic only); uploaded in Q40-5948-6033, then removed from it so its aluminum price can't be ordered) |  |
| MK-25 | FT-1T3 (Jan 6) | 1 | $235 / $343 / $407 | $235 / $343 / $407 | Dec 31 / Jan 4 / Dec 28 | 5.47 | $356 | - / - | $356 | Q29-1022-2518 | buy (Xometry least) | buy (Xometry least) |
| MK-26 | FT-1T3 (Jan 6) | 4 | $180 / $203 / $230 | $244 / $451 / $508 | Dec 31 / Dec 30 / Dec 22 | 3.86 | $251 | $231 / $446 | $251 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27a | FT-1T3 (Jan 6) | 1 | $199 / $307 / $371 | $199 / $307 / $371 | Jan 4 / Jan 4 / Dec 24 | 7.04 | $458 | $407 / $407 | $458 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27c | FT-1T3 (Jan 6) | 1 | $215 / $350 / $421 | $215 / $350 / $421 | Dec 31 / Dec 30 / Dec 23 | 8.09 | $526 | $372 / $372 | $526 | Q41-3987-0570 | buy (Xometry least) | buy (Xometry least) |
| MK-27b | FT-1T3 (Jan 6) | 1 | $180 / $350 / $615 | $180 / $350 / $615 | Dec 31 / Dec 23 / Dec 18 | 2.49 | $162 | - / - | $162 | Q40-5948-6033 | make (in house costs less) | make |
| MK-27d | FT-1T3 (Jan 6) | 1 | $162 / $258 / $432 | $162 / $258 / $432 | Dec 31 / Dec 23 / Dec 18 | 2.35 | $153 | - / - | $153 | Q40-5948-6033 | make (in house costs less) | make |
| MK-28a | FT-1T3 (Jan 6) | 1 | $186 / $301 / $399 | $186 / $301 / $399 | Jan 5 / Dec 29 / Dec 22 | 1.33 | $86 | $23 / $23 | $109 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-28b | FT-1T3 (Jan 6) | 1 | $172 / $256 / $338 | $172 / $256 / $338 | Jan 5 / Dec 29 / Dec 22 | 0.83 | $54 | $20 / $20 | $74 | Q55-1810-0809 | buy (SendCutSend, the fab plan's route) | buy (SendCutSend, the fab plan's route) |
| MK-28c | FT-1T3 (Jan 6) | 1 | $163 / $152 / $169 | $163 / $152 / $169 | Dec 30 / Dec 29 / Dec 22 | 4.91 | $319 | - / - | $319 | Q41-3987-0570 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry standard) | buy (Xometry standard) |
| MK-28d | FT-1T3 (Jan 6) | 1 | $157 / $150 / $162 | $157 / $150 / $162 | Dec 29 / Dec 29 / Dec 23 | 4.88 | $317 | - / - | $317 | Q29-1022-2518 | flat part (OSH Cut, the flat study's plan); machined: buy (Xometry standard) | buy (Xometry standard) |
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
- **Exact geometry:** re-quote the flat study's simplified pieces (MK-05, MK-09c, MK-26 and
  MK-29b) from `fab/parts.py` before ordering them machined. Give MK-20c a STEP with its wedge
  faces, and quote the second angle of MK-19b and MK-21a as a part of its own.
- **Order from the latest quote.** For the 21 pieces quoted again, that is Q05, Q93 or Q29 (the
  CSV's `xometry_quote`), not the quote in `xometry_superseded_quotes`.
- **MK-02e and MK-02j:** wait for issue 363's fix to the covers, then quote them again.
- **Drawing reads:** check the "1 Mismatch" flags against this page before an order.
- **Early pieces:** to get Xometry's expedite tier, quote them in small groups, or one at a time,
  and check each quote's record for a selectable expedite tier. One part that doesn't qualify
  seems to take it off the whole quote (MK-09e got it alone, not with the other S1 and S2
  pieces). Order before 2 pm Eastern, expedite's cutoff.
- **SendCutSend:** quote MK-12b and MK-15d there, the two sheet pieces without a price.
- **Watch the base branch.** The design moved during this run. Before writing up, check the base
  for new commits, compare each piece's solid and callouts, and quote again what changed.
  `fast_track_manifest.py` keeps each piece's latest batch and lists the earlier ones as
  superseded.
- **The route:** the script's [README](../../../analysis/outsourcing/xometry/README.md) covers
  this run's findings: the tube and sheet auto-classification, the process-change dialog, the
  tiers behind the cards, and the `leads` command. `CLAUDE.md`'s Xometry section could gain three
  lines from it: check the process Xometry picks, quote early pieces on small quotes and check that
  expedite is selectable, and check the base branch before writing up.

## Files

- [`xometry-quotes.csv`](xometry-quotes.csv): one row per piece, with every price, date, setting
  and call. [`xometry/tables.md`](xometry/tables.md) and [`xometry/totals.json`](xometry/totals.json)
  have the tables and totals.
- [`xometry/results/`](xometry/results/): each batch's record, with the cards as read (at quantity 1
  and at the FT-1 quantity), the settings entered, the DFM text, and Xometry's own record of each
  part's tiers (`own`). The first quotes' records stay there after a re-quote.
- [`xometry/checks/`](xometry/checks/): the four check quotes (Q49, Q51, Q42 and Q58), in the same
  format.
- [`xometry/manifest.json`](xometry/manifest.json) and [`xometry/step/`](xometry/step/): what went
  up for each piece, with the merged design's files in `step/current/`.
- [`xometry_quote.py`](../../../analysis/outsourcing/xometry/xometry_quote.py),
  [`fast_track_manifest.py`](../../../analysis/outsourcing/xometry/fast_track_manifest.py) and
  [`fast_track_tables.py`](../../../analysis/outsourcing/xometry/fast_track_tables.py): the
  script, the manifest builder and the tables (rerun `fast_track_tables.py` to rebuild the CSV and
  the tables here).
