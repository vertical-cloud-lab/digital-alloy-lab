# P-07g Taking the coupons off the disc

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gap at 2:56:03 (beat 7.0067): "Not chosen: how the coupons come off the disc (saw or
> wire EDM), or who does it". **The coupons' acceptance test is the commissioning run's** (issue 476's follow-up 7;
> issue 489, PR 508, still open on 2026-12-17); this draft only gets the coupons off in a state that test can use.
> Reviewers: the lab (who does it); the ME Project Support Center and PF Manufacturing (their machines' rules).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. Choice (draft)

| Case | How | Where and who | Why |
|---|---|---|---|
| **Ø40 cubes, routine (the default)** | Abrasive cut-off saw, the cut parallel to the disc's face about 1 mm above it (*estimate*) | The ME Project Support Center's cut-off saw in CB 104 or CB 121, in the lab's own building; by an FT-1 operator the Center has trained on it (15-120 min of training per machine, *source*: `pareto/byu-built/research/shops_notes.md`) | In the building, no program, no outside order; a metallographic cut-off saw cuts small aluminum pieces cleanly under coolant |
| **Bases that must be flat and undistorted, and the T3's bars** | Wire EDM | PF Manufacturing (CTB 108) by work order, staff-run, last published at $65/h for academic departments (*source*: `pareto/byu-built/research/shops_notes.md`, from a Wayback copy of the PML's old rate page, 2021-01-14; the 2026 PF page publishes no rate); or MFGEN 101's TA-run wire EDM, by consultation (*source*: `shops_notes.md`). The same two are the $35,000 plan's own wire EDMs (`budget-35k/README.md`, the outside wire EDM cut, F1e) | Thin bars distort under a saw (*estimate*); wire EDM is the usual way to free tensile bars from a plate (*estimate*) |
| **Fallback** | Band saw, the disc in a vise by its rim | EB 117's or the CTB shop's band saw (*source*: `pareto/byu-built/research/inventory_notes.md`), under that shop's sign-off | Rougher, a wider kerf, and a small disc is awkward to hold; only if neither of the above is available |

**Who decides:** the lab (Sterling) confirms the default and books the Center's training for the operators
([P-06c](06c-training-records.md)). Nothing here has been asked of the Center or PF yet.

**Under the $35,000 hardware cap** (issue 544): BYU's own shop time is labor and sits outside the cap, so the Center's
saw and BYU's wire EDMs cost nothing against it. An outside shop's wire EDM would be a purchase, which counts
(*source*: `budget-35k/README.md`, "The answer"); none is in the `now` set, so the coupons stay with BYU's machines.
The T3 bed is in the `now` set, for three sub-size ASTM E8 tensile bars a build (*source*: the same section, and
[`t3.md`](../budget-35k/t3.md)), as long as its second cylinder is cleared, so the bars' wire EDM is needed from the
T3 bed's first build.

**Why 1 mm above the face:** it keeps the saw off the disc, so the disc can be skimmed and reused
([P-07d](07d-substrate-disc.md) §4), and the first ~33 layers it takes off the coupons are not representative anyway
(about the first 10 layers aren't steady, *source*: README §3.11 rung 4; 1 mm is 33 layers of 30 µm, *model*).

**What the cut costs each coupon, by its height:** the first build's five cubes, the 10 × 10 mm A, B and C and the
5 × 5 mm d and e, are all 15 mm tall (*source*: PR 508's `commissioning/README.md` §17, open; process README), so each
keeps 14 mm, enough for the Archimedes test and an XZ section, and PR 508's first 0.3 mm stays in the stub. A shorter
build loses more: on a 5 mm build (one of PR 511's cases) the cut takes a fifth of every coupon's height. For coupons
under about 5 mm tall, cut at about 0.5 mm (*estimate*), or by wire EDM if the saw can't hold that over the disc.

## 2. Before cutting

1. The coupons are depowdered ([P-07e](07e-depowder.md)). **No loose powder goes to another lab's saw or EDM**: it
   would end up in their coolant.
2. Label each coupon by its place, A, B and C, then d and e (*source*: beat 7.0067), on its side with a fine
   permanent marker, and mark the recoat direction (+x) on the disc's edge. Photograph the disc from above with a
   scale in the frame.
3. Log the disc id, the build id and the lot.

## 3. Cutting (the cut-off saw)

1. Follow the Center's own rules for the saw: its training, its PPE, its booking.
2. Clamp the disc by its rim in the saw's vise, the coupons facing the wheel's path, so the cut runs parallel to the
   disc's face about 1 mm above it.
3. Cut slowly under the saw's coolant. Catch the coupons as they come off (a small part can be thrown by the wheel:
   use the saw's guard and catch tray).
4. Rinse the coupons and the disc in water and dry them at once; then isopropanol, if the Center allows, and dry.
   Solid aluminum in water is fine; it is loose fines that make hydrogen.
5. Deburr each coupon's cut face lightly by hand on fine abrasive paper, keeping its label.
6. Bag each coupon, labeled with the build, the lot, its letter and its settings (beat 7.0046: A, d and e the
   starting set; B the wider hatch; C the slower speed, *model*).

## 4. After

- The disc goes to reconditioning ([P-07d](07d-substrate-disc.md) §4): bow measured first, then skimmed.
- The coupons go to the commissioning run's acceptance test (beats 6.0082 and 7.0068). On PR 508's branch
  (2026-12-17, still open): Archimedes density (ASTM B311) of every cube, passing at 98.5 % of 2.67 g/cm³ or more on the
  nominal cubes A, d and e; a polished section of cube A, at most 1.5 % porous above its first 0.3 mm; and no cracks
  (*source*: PR 508's `commissioning/README.md` §17, after Bosio et al. 2019). Its method cleans loose powder off in an
  ultrasonic bath, so the coupons reach it depowdered (§2) and deburred (§3).
- Log the date, the method, who cut and anything unusual in the build log.

**Time:** 30-60 min at the saw for one disc, booking and training aside (*estimate*; the video has none, *gap*
7.0067). Wire EDM by work order: days, not hours (*estimate*), so plan for it when the T3's bars start.
