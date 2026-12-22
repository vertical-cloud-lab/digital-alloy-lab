# Chapter 5, v2 → v2.1

What changed in chapter 5 (Installation in CB 154) for v2.1 (issue 476, `../V21.md`). The sources are PR 294's
branch pinned at `es.BASE21` (`ef2f4339`): the Dec 19 review (`shop/rubber-duck-dec18.md`, "review §n" below), the
Jan 4 list, `bought.csv`, `cooling/out/layouts.md` and `budget-35k/README.md`. Each number is read from these files by
`build_storyboard.py` behind a regular expression or an assert, so the build fails if a file stops saying it.
Beats marked `"v21": "changed"` or `"new"` get the blue badge.

v2 had 61 beats, and v2.1 has 62: one beat was added (5.0046), so every id from v2's 5.0046 on moves up by one. Picture
beats: 39 of 62 (63 %), against v2's 38 of 61 (62 %).

## Beats changed, added or removed

| v2 → v2.1 | What changed | Why (source) |
|---|---|---|
| 5.0002 → 5.0002 | The table is now v1 against v2.1. Laser circuit: "208 V two-pole; a C13 cord, 15 A at most". Cooling: "loop R: a 110 V TEYU + booster (not bought)". The laser comes "a UPS parcel, about 100 lb, then a lift cart" | review §5, §8, §9; `bought.csv` L1 |
| 5.0003 → 5.0003 | The order table follows the review's middle case (model): S1 checks Thu Jan 21, S2 full power Mon Jan 25, FT-0 first tracks Thu Jan 28, FT-1 first coupons Mon Feb 8. Circuit A has no date and is needed by Jan 21 for S1. The laser lands Dec 28–31, the chiller and booster are ordered by Wed Jan 6, loop R is commissioned by Wed Jan 20, and the O₂ monitor goes in before FT-0's purge on Wed Jan 27 | review §1 and §8 ("requested, no date"); `bought.csv` L1; Jan 4 list A06 |
| 5.0005 → 5.0005 | "Install date: none given" (gap). The receptacle row now says "L6-20R suggested; the review asks 15 A + L6-15R (15 A cord)" | review §8 |
| 5.0006 → 5.0006 | The narration says the work order named the CW-6000DN, which is ruled out, and that Facilities needs two updates: the chiller draws about 10 A at most, not 17.4, and the C13 cord wants a 15 A breaker or the electrician's written OK on 20 A. The caption says that PR 500's one-line shows the Dec 17 request, since changed | review §5, §8; `budget-35k/README.md` |
| 5.0024 → 5.0024 | Was "The laser and its crate". Now "The laser comes as a parcel, not freight": it ships by UPS as a parcel of about 100 lb to the parcel address, not by LTL freight to the ELLB dock. Only the bench, and an LTL chiller, go to the dock. New fact: UPS tries three times, then returns it to the seller | review §9; `bought.csv` L1 |
| 5.0025 → 5.0025 | "Carried straight from its box", no longer "from the crate". `niosh.png` was redrawn with "box to bench" | review §9 |
| 5.0026 → 5.0026 | `lift.png` was redrawn with a note: PR 500 drew a crate on a pallet, and the laser now ships as a UPS parcel. The narration is unchanged | review §9; `bought.csv` L1 |
| 5.0027 → 5.0027 | Was "Steps 0 to 4: crate to cart". Now "From the parcel to the cart": on arrival Dec 28–31, photos of the box and its tip labels before signing (PR 500's step 1, adapted from a crate), and a check-in with no water and no power, then PR 500's steps 0 and 2–4. Adds the return window (OCO's 30 days, closing Jan 27–30) | review §9; `bought.csv` L1 |
| 5.0032 → 5.0032 | New still, `circuits-v21.png`. Circuit C is a CW-6000 DH or DI at 10.2 A at most (a CW-5200 at 6.7 A at most), not 7.5–17.4 A. The booster's 5.0 A goes on C (15.2 A) or on another receptacle with 5 A to spare. Circuit A is drawn against its cord's 15 A. "Facilities told: not yet" | review §5, §8 |
| 5.0033 → 5.0033 | Was "Circuit A: 208 V on a 20 A two-pole breaker". Now "Circuit A: 208 V and a C13 cord rated 15 A": the C14 inlet, the L-com cord ($31.79), and the ask (a 15 A two-pole breaker and an L6-15R, or the electrician's written OK for a listed 15 A cord set on 20 A). PR 500's 12/3 SJOOW with an L6-20P can't go into a C13. The 208 V facts stay | review §8; Jan 4 list L1 rows |
| 5.0035 → 5.0035 | New still, `cord-v21.png` (a 15 A breaker asked, an L6-15R asked, the C13 cord, the C14 inlet). The gap says "the laser's twist-lock plug" in place of "the L6-20 plug" | review §8 |
| 5.0038 → 5.0038 | Commissioning: the chiller's nameplate must read a 110 V DH or DI of 10.2 A or less, and circuit C with the booster is clamp-metered at 15.2 A or less. A DN doesn't go on circuit C | review §5, §8 |
| 5.0040 → 5.0040 | Was "A chiller now, the building loop later" (the CW-6000DN from Cloudray). Freight is $250 for the CW-6000 and $100 for the CW-5200 (Jan 4 list A21, estimate). Now "The chiller: a pick and a fallback, not bought": a table of Boss Laser's CW-6000 (SKU 400019, $1,395, 3 kW) against the CW-5200 (SKU 400018, $747, 1.43 kW). The CW-6000 only if Boss confirms a 110 V DH or DI of 10.2 A or less and Sterling accepts about $400 over the cap. The DN was ruled out Dec 18. The narration rounds $1,395 to about $1,500 | review §5; Jan 4 list A06, A06 alt; `budget-35k/README.md` |
| 5.0041 → 5.0041 | Was "The datasheet against FT-1's heat" (`capacity.png`). Now "Both candidates against FT-1's heat" (`chiller-pick.png`): 1.2–1.5 kW typical and 1.9 kW at the upper bound, against 3.14 kW and 1.43 kW. With the CW-5200, log the water at S2: 30 min at 400 W, and order the CW-6000 if it passes 24 °C. Its numbers now come from the review, so it no longer rests on PR 561 | review §5; Jan 4 list A06 alt |
| 5.0042 → 5.0042 | "Placing the chiller" stays: CB 154, by the laser's circuit, with the booster beside it, and its exact spot still open. Hose length from A41 | review §5 |
| 5.0043 → 5.0043 | Was "The hookup" (`hookup.png`, the DN's bypass valve). Now "Loop R: the laser alone on the chiller line", a new full-width drawing (`loop-r.png`): the parts in water order with each number in its tag's color. The dump runs apart, on tap water | review §5; `cooling/out/layouts.md` |
| 5.0044 → 5.0044 | Was "Why the chiller needs its bypass" (`bypass.png`, the 3.91 bar shutoff). Now "Why a booster, and its relief at 35 psi" (`relief.png`). Laser inlet 2.0–2.3 bar, and 3.7–4.6 L/min for laser drops of 1.2–2.0 bar. A blocked line puts 2.64–2.88 bar at the laser with the relief at 2.4 bar, and 3.41–3.72 bar at 3.1 bar | review §5; `cooling/out/layouts.md`; Jan 4 list A39 |
| 5.0045 → 5.0045 | Was "Keep the scan head's tube short" (`headtube.png`). Now "The head's branch: about 1 L/min" (`headflow.png`): 60–190 W warm the water 0.9–2.7 K at that flow, on a needle valve and a spinner. SCANLAB's sheet says < 0.1 bar at 5 L/min. Measure the 6 or 8 mm push-ins when the head lands, Dec 22–26 | review §5 |
| new → 5.0046 | "The dump on tap water, to the sink's drain" (`dump-tap.png`): a vacuum breaker, a regulator at 20 psi (1.4 bar), and L11's switch at about 3 L/min. The Kentek needs 2.84 L/min above 200 W and takes 50 psi at most. The line drops 0.55–0.83 bar, 400 W warms the water 2.0 K, and a 10 min check uses about 28 L | review §5, §6 row 6; Jan 4 list L11 and the tap-water kit |
| 5.0046 → 5.0047 | "Fill, then find the alarm contact" now covers loop R. Its contact feeds WATER_OK and the booster's relay. Ask Boss whether it opens when the chiller loses power. The Procon may run dry for about 2 min at most | review §5; Jan 4 list (relay) |
| 5.0047 → 5.0048 | Was "Connect, bleed the air, set 2.5 bar" (`hookup.png`). Now "Run it, set the relief to 35 psi, read both gauges" (`loop-r.png`): the inlet must sit at 1.5–3.5 bar, the gauge difference gives the laser's own drop, and the head's valve is set to 1 L/min by a timed fill | review §5 |
| 5.0048 → 5.0049 | Was "Measure the laser's flow with a bucket" (`bucket.png`). Now "The flowmeter: 3.5 L/min or more at every start" (`flow-marks.png`). The FS-380 opens at 1.2–1.8 L/min, so it only catches a stop or a blockage. A 1.0 gpm switch closes at 3.0–4.5 L/min and could miss the laser's normal flow | review §5; Jan 4 list A40 and the flowmeter |
| 5.0049 → 5.0050 | New still, `string-v21.png`. WATER_OK is the chiller's alarm contact in series with the Gems FS-380 (0.5 gpm) on the laser's line, after the head's tee. The booster's Digital Loggers relay is fed from the loop between the two. L11 sits on the dump's tap line, on a spare input of C3's board. The "laser branch has no flow switch" story is gone | review §5, §6; Jan 4 list A40, L11 and the relay |
| 5.0050–5.0058 → 5.0051–5.0059 | unchanged, renumbered | |
| 5.0059 → 5.0060 | "Still open": circuit A's date, and its 15 A + L6-15R (or a written OK on 20 A); tell Facilities that C is now ≤ 10.2 A, not 17.4; Boss's 110 V answer; Sterling's call on the chiller. "The chiller's ship date" and "a relief on the chiller path" are gone | review §1, §5, §8 |
| 5.0060 → 5.0061 | "Ready for chapter 6": loop R with the relief at 35 psi, the inlet at 1.5–3.5 bar, the head at 1 L/min and the laser at ≥ 3.5 L/min; WATER_OK drops at each contact; the dump's tap line at ≥ 2.84 L/min; circuit C with the booster at ≤ 15.2 A. Gone: "gauge at 2.5 bar, laser ≥ 4.5 L/min" | review §5, §6 |
| 5.0061 → 5.0062 | unchanged, renumbered | |

All other beats keep their v2 ids and content: 5.0001, 5.0004, 5.0007–5.0023, 5.0028–5.0031, 5.0034,
5.0036, 5.0037 and 5.0039. No beat was removed. v2's DN bypass valve, its 3.91 bar shutoff, its "laser branch has no
flow switch" and its bucket-only flow check now appear in no beat.

## Gap banners

There are 33 gap banners, against v2's 27.

Added:
- 5.0003: "No date yet: Facilities' 208 V circuit (the laser's boot, S1 by Thu Jan 21, S2 by Mon Jan 25)".
- 5.0006: "Tell Facilities: the chiller is now ≤ 10.2 A (not 17.4); a 15 A breaker for the C13 cord".
- 5.0027: "Not known until it lands: the laser's packing (PR 500's lift plan assumed an LTL crate)".
- 5.0033: "Open with Facilities: a 15 A breaker and an L6-15R, or the electrician's written OK on 20 A".
- 5.0045: "To measure when the head lands (Dec 22–26): its water push-ins, 6 or 8 mm".
- 5.0046 (new): "Not read by ftctl yet: the dump's flow switch (read the flow at each power step)".

Reworded:
- 5.0032: "…which CB 154 circuits carry B and C" became "…which circuits carry B and C; C is now ≤ 10.2 A, not 17.4".
- 5.0035: "…a plug lockout for the L6-20 plug…" became "…for the laser's twist-lock plug…".

Replaced:
- 5.0040: "Not confirmed: the chiller's stock, freight and ship date (Cloudray)" became "Not bought: the chiller
  (Boss Laser's 110 V answer; Sterling's call on the cap)".
- 5.0044: "Not measured: the chiller's dead-head pressure (no relief valve is in the now set)" became "Not measured: the
  laser's own pressure drop (the outlet gauge reads it at commissioning)".

Removed: none.

## Assets

New in `assets/`, drawn by `make_assets.py --v21` from the builder's sourced numbers:
- `loop-r.png`: 1840 × 880, full width.
- `circuits-v21.png`, `cord-v21.png`, `chiller-pick.png`, `relief.png`, `headflow.png`, `dump-tap.png`,
  `flow-marks.png` and `string-v21.png`.

Redrawn: `niosh.png` and `lift.png` (5.0025, 5.0026), for the parcel.

Dropped, because v2.1 shows them nowhere: `capacity.png`, `hookup.png`, `bypass.png`, `headtube.png`, `bucket.png`,
`string.png`, `circuits.png` and `cord.png`. Their functions stay in `make_assets.py`, out of the default list.

## Checked against chapters 1 and 8 (loop R)

Loop R as chapters 1 and 8 tell it: the laser alone on the chiller's line, behind the Procon booster, with the relief
at 35 psi (2.4 bar). The laser's inlet reads 2.0–2.3 bar, or 2.64–2.88 bar if the line blocks (both from the model).
The head sits on a needle-valved branch with a spinner, at about 1 L/min. The dump runs on tap water through a
vacuum breaker and a regulator at 20 psi, and needs 2.84 L/min or more above 200 W. The FS-380 is in series with
the chiller's alarm contact on WATER_OK, and the booster's relay runs only while that contact is closed. The chiller
draws 10.2 A or less on circuit C. The pick is the CW-6000 if Boss confirms a 110 V DH or DI at 10.2 A or less and
Sterling accepts about $400 over the cap. Otherwise it is the CW-5200. Neither is bought, and the order goes in by
Wed Jan 6. Chapter 5 already said all of this. Five places now say more:
- 5.0040's "Order by" fact was "Wed Jan 6 (middle case)". It now reads "Wed Jan 6 at the latest", because that date
  holds for every case (Jan 4 list A06).
- 5.0041 swaps its "Laser inlet water" fact for "Order by: Wed Jan 6; neither is bought yet", and its narration says
  so. `chiller-pick.png` shows "neither is bought" and "order by Wed Jan 6".
- `loop-r.png` (5.0043, 5.0048) adds "order by Jan 6" to the chiller box. Under the Kentek dump it now reads "above
  200 W; ≤ 50 psi".
- 5.0050's narration says that the booster runs only while the chiller's alarm contact is closed (review §5, now
  asserted).
- 5.0060's row for Sterling reads "the chiller by Wed Jan 6: …".

`qa_v2.py 5` finds 0 problems and no PRICE lines. Chapter 5 never mentions the Jan 12 bench gate.

## Where the sources disagree, or leave it open

- PR 500's lift plan (steps 0–4) assumes an LTL crate, but the laser ships as a UPS parcel. 5.0027 keeps PR 500's
  steps and adds a gap for the packing, which nobody will see until it lands.
- Facilities said on Dec 17 that the circuit is "feasible before the end of the year". The review records it as
  "requested, no date". 5.0005 shows both, and 5.0003 shows the gap.
- The laser's return window: the review gives Jan 27–30, and `bought.csv` gives OCO's 30 days from delivery. These
  agree for delivery on Dec 28–31.
- Whether the chiller's alarm contact opens when the chiller loses power isn't recorded. 5.0047 says to ask Boss.
- `bought.csv` L1 (Dec 18) still gives the Dec 17 plan's dates: the laser on the bench Jan 8 and S2's full power
  about Jan 13. The review's middle case (Dec 19), which 5.0003 follows, puts S1 at Jan 21 and S2 at Jan 25.
- The DN's current: the review gives 7.5–17.4 A (TEYU) and 6–16.3 A (a dealer's listing), and
  `budget-35k/README.md` gives up to 16.3 A (Cloudray). Every figure is over the 16 A that circuit C may carry
  continuously. The beats use 17.4 A, the figure on the work order (review §5).

## After the merge (cross-chapter QA)

- 5.0002: "the laser comes as a parcel" (it hasn't arrived yet), not "came".
