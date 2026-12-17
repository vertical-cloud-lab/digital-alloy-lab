# P-07f Sieving recovered powder, and the reuse limit

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:55:37 (beat 7.0065): "Not in parts.csv: a sieve for recovered powder; not
> set: a limit on reuse". Covers beat 7.0073 (reusable powder back to the cabinet).
> Brought in line with the $35,000 plan's `now` set ([`budget-35k/README.md`](../budget-35k/README.md)), 2026-12-17:
> sieving in an argon-flushed glove bag, not a glovebox; the atomizer's powder storage in place of S21's cabinet.
> Reviewers: EHS (sieving in the glove bag, the inventory, questions EHS-H2 and EHS-P6); the lab, for the reuse limit.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. The rule this adopts

FT-1 takes PR 266's reuse protocol as written, from its powder specification
([`powder-spec.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/powder-spec.md)
§7, "Reuse", on PR 266's branch; it is not on this branch, GAPS.md 7.0007). In its words (*source*):

- **Starting limits:** 10 builds, 30 days from first filling, or 500 h of machine operation, whichever comes first
  (MSFC-SPEC-3717's suggestion for aluminum).
- **After every build:** sieve at 63 µm (a top cut only). Reused powder keeps its lot id with a suffix (`-R1`, `-R2`).
- **No virgin top-up** to bring a lot back. Blending used powder of one alloy makes a new lot, recorded as such.
- **Before qualification:** one reuse study per alloy and process; powder at the reuse limit must still meet the
  whole specification, including the fines limit, O, H and flow.

What FT-1 adds (*estimate*, this draft):

- **Powder that has been through a hot build is its own lot** (*source*: beat 7.0065): everything recovered from a
  build (the overflow, the hopper's remainder, the bed) becomes `<lot>-R<n>`, n being one more than the highest count
  of what went in. The calibration's powder ([P-07c](07c-cup-overflow-refill.md) §2) counts as recovered too.
- **Each new lot gets its dose calibration** before its first build on a bed, as a virgin lot does (*source*: beat
  7.0019, "each lot's first build, per bed"). That is 40-60 min (*estimate*, beat 7.0019); the commissioning run may
  find that an `-R1` lot doses within a few percent of its parent and cut it to a short check.
- **No sieve, no reuse.** The sieve, its pan and its lid are `later` under the $35,000 cap
  ([`tools-and-supplies.csv`](tools-and-supplies.csv)). Until they are bought or lent, recovered powder is logged as
  `<lot>-R<n>`, kept sealed in an S21 steel can, and not used; every build runs on virgin powder (*estimate*).
- **Reused powder is for development builds only.** All of FT-1's builds are development builds (*source*: README
  §3.7), so the limit matters for the record and for the reuse study, not for qualified parts.
- **Scrap it, never reuse it,** if: it got damp or wet; it was spilled outside the box ([P-07b](07b-spill-response.md));
  it came from a build that stopped on high oxygen (`O2_HIGH` or `O2_TIMEOUT` in the log); it has changed color or has
  lumps that don't break up on the sieve; or it fails the flow or spreading check (§3).

## 2. Sieving (in the glove bag)

**Where:** the argon-flushed glove bag, or with the respirator on (*source*: beat 7.0065). The bag is a Sigma-Aldrich
AtmosBag Z530212: two-hand, zipper-lock, 39 × 48 × 15 in., 280 L (*source*: `budget-35k/adds.csv` A01). The glovebox
(parts.csv P1) comes later, if EHS or the first loads call for one (`budget-35k/README.md` cut 5). The bag is the
default here: sieving makes dust, and NFPA 660 asks that sieves "be designed to control fugitive dust emissions"
(*source*: PR 266's `powder-spec.md` §6). A covered stack (lid, sieve, pan) closed while it is shaken does that.

- **Its film is polyethylene, not static-dissipative** (*source*: Krackeler's page for
  Z530212, read 2026-12-17: "0.003 in. polyethylene"; no static-dissipative glove bag was found for sale). The Pareto safety screen marks a polyethylene glove bag
  "insulating film, so not for routine sieving" (*source*: `pareto/safety/options.csv`, SAF-GLOVEBAG). So the sieve
  and the cans in it are bonded (step 1), and whether a plain bag will do is EHS's to say (question EHS-H2).
- **Nothing reads the O₂ in the bag.** It is purged by filling it with argon and flattening it, three times
  (*estimate*). The trace analyzer (G5) stays on the machine's exhaust: its cell must never see air (control README
  §1.1).
- **Argon:** a purge takes up to about 0.8 m³ (three fills of 280 L, *estimate*) from FT-1's one cylinder; count it
  with the build's ([P-06a](06a-operating-sop.md) §4.1 step 4). No hose from the gas panel to the bag is drawn
  (*gap*).
- **How many sessions one bag lasts** isn't known: the plan calls it "single use" and buys one (*gap*;
  `budget-35k/README.md` cut 5, `adds.csv` A01).

**Kit:** the glove bag; a 63 µm (No. 230, ASTM E11) stainless test sieve with its pan and lid (not in parts.csv; `later`,
[`tools-and-supplies.csv`](tools-and-supplies.csv): until it is bought, recovered powder isn't reused); the 0.001 g balance; a clean steel can for the sieved powder;
the waste can for the oversize; S17's bonding cable; a soft brush.

1. Put the recovered can and the kit in the bag. Bond the sieve and the cans to ground with S17's cable, led out of
   the bag (*gap*: through a port or the closure; check on the delivered bag). Zip the bag shut and purge it (above).
2. Weigh the recovered powder (net), in portions if it is over the balance's 120 g.
3. Pour it onto the sieve, the lid on, the pan under it. Shake and tap the closed stack by hand until little more
   passes, about 5-10 min (*estimate*). Never press powder through with a brush.
4. **On the sieve (over 63 µm):** spatter and agglomerates. Weigh it, and put it in the waste can, labeled, for
   [P-07h](07h-fines-waste.md). The overflow is richer in coarse particles (*source*: beat 7.0065), so expect more
   here from it.
5. **In the pan (63 µm and under):** weigh it, and pour it into a clean steel can labeled with the new lot id
   (`<lot>-R<n>`), the builds it has been through, its time in air and the date (*source*: beat 7.0073).
6. Brush the mesh clean from below, and look at it against a light: a torn mesh lets debris through (*source*:
   `reliability/causes.csv` H1). Replace it at any tear (a spare screen is in the maintenance plan's spares).
7. Close the cans before the bag is opened. The sieved lot, in its closed steel can (S21's cans, bom-full B0500), goes
   to the powder storage (*source*: beat 7.0073), kept apart from virgin lots. That is the atomizer's powder storage in
   CB 154: S21's cabinet isn't bought (`budget-35k/README.md` cut 17), and whether the atomizer's storage has room for
   FT-1's cans isn't known (*gap*: parts.csv S21; question EHS-R2). The lot is dried again before it is used
   (*source*: beat 7.0073; [P-07a](07a-hopper-fill.md) §3).
8. **Log** every mass in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): recovered, over 63 µm, under
   63 µm, and the yield.

Time: included in the 20-40 min of recovery and sieving (*estimate*, beat 7.0062). The bag is slower than a glovebox
(`budget-35k/README.md` cut 5), and its purge hasn't been timed (*gap*).

## 3. Before a reused lot is used

1. **Count:** builds, days since first filling and machine hours are under the limits (§1). The powder log has them.
2. **Dry it** ([P-07a](07a-hopper-fill.md) §3).
3. **Flow and apparent density** in the glove bag, if there is enough: about 50 g each, used up by neither
   (*source*: PR 266's `powder-spec.md` §8). Pass: Carney flow ≤ 25 s/50 g and apparent density ≥ 1.30 g/cm³ (the
   specification's provisional numbers, *source* `powder-spec.md` §7 row j). With less than 50 g, skip to step 4.
4. **Spreading:** one full layer at the build's thickness on the machine, with no streaks or bare patches (*source*:
   `powder-spec.md` §7 row j). The dose calibration's strokes (§1) show the same thing.
5. **For the reuse study** (*source*: `powder-spec.md` §7 and §8): send size (laser diffraction), O and H out for
   the first `-R1` lot of each alloy and again for the first lot that reaches a limit. About $500 a lot sent with
   others, about $1,000 sent alone (*source*: `powder-spec.md` §8). O over 0.10 % (the virgin limit, *source* §7 row c)
   ends that lot's reuse.

## 4. The powder inventory

Every can of powder, virgin, recovered or waste, has a line in the powder log, so the room's total is known:

- **5 lb (2.27 kg) or more** stored or processed means notifying the local emergency response agency and keeping a
  written emergency plan (*source*: NFPA 660 22.10.1.1, as README §3.7 cites it). [P-08c](08c-incident-plan.md) is
  the draft of that plan.
- **The dust hazard analysis sets the maximum powder kept** in the AM area (*source*: NFPA 660 22.15, as PR 266's
  `powder-spec.md` §6 reads it; [P-08b](08b-dust-hazard-analysis.md) §4). Until it does, the room's own limit is
  EHS's (question EHS-P6).
