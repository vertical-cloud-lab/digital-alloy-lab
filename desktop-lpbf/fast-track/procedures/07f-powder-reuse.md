# P-07f Sieving recovered powder, and the reuse limit

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:55:37 (beat 7.0065): "Not in parts.csv: a sieve for recovered powder; not
> set: a limit on reuse". Covers beat 7.0073 (reusable powder back to the cabinet).
> Reviewers: EHS (sieving in the glovebox, the inventory, question EHS-P6); the lab, for the reuse limit.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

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
- **Reused powder is for development builds only.** All of FT-1's builds are development builds (*source*: README
  §3.7), so the limit matters for the record and for the reuse study, not for qualified parts.
- **Scrap it, never reuse it,** if: it got damp or wet; it was spilled outside the box ([P-07b](07b-spill-response.md));
  it came from a build that stopped on high oxygen (`O2_HIGH` or `O2_TIMEOUT` in the log); it has changed color or has
  lumps that don't break up on the sieve; or it fails the flow or spreading check (§3).

## 2. Sieving (in the glovebox)

**Where:** the glovebox, or with the respirator on (*source*: beat 7.0065). The glovebox is the default here: sieving
makes dust, and NFPA 660 asks that sieves "be designed to control fugitive dust emissions" (*source*: PR 266's
`powder-spec.md` §6). A covered stack (lid, sieve, pan) closed while it is shaken does that.

**Kit:** a 63 µm (No. 230, ASTM E11) stainless test sieve with its pan and lid (not in parts.csv:
[`bom-rows-for-pr473.csv`](bom-rows-for-pr473.csv)); the 0.001 g balance; a clean steel can for the sieved powder;
the waste can for the oversize; S17's bonding cable; a soft brush.

1. Take the recovered can in through the antechamber. Bond the sieve and the cans to the glovebox's frame.
2. Weigh the recovered powder (net).
3. Pour it onto the sieve, the lid on, the pan under it. Shake and tap the closed stack by hand until little more
   passes, about 5-10 min (*estimate*). Never press powder through with a brush.
4. **On the sieve (over 63 µm):** spatter and agglomerates. Weigh it, and put it in the waste can, labeled, for
   [P-07h](07h-fines-waste.md). The overflow is richer in coarse particles (*source*: beat 7.0065), so expect more
   here from it.
5. **In the pan (63 µm and under):** weigh it, and pour it into a clean steel can labeled with the new lot id
   (`<lot>-R<n>`), the builds it has been through, its time in air and the date (*source*: beat 7.0073).
6. Brush the mesh clean from below, and look at it against a light: a torn mesh lets debris through (*source*:
   `reliability/causes.csv` H1). Replace it at any tear (a spare screen is in the maintenance plan's spares).
7. Take the cans out through the antechamber. The sieved lot goes to the powder cabinet (*source*: beat 7.0073),
   kept apart from virgin lots; it is dried again before it is used (*source*: beat 7.0073; [P-07a](07a-hopper-fill.md) §3).
8. **Log** every mass in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): recovered, over 63 µm, under
   63 µm, and the yield.

Time: included in the 20-40 min of recovery and sieving (*estimate*, beat 7.0062).

## 3. Before a reused lot is used

1. **Count:** builds, days since first filling and machine hours are under the limits (§1). The powder log has them.
2. **Dry it** ([P-07a](07a-hopper-fill.md) §3).
3. **Flow and apparent density** in the glovebox, if there is enough: about 50 g each, used up by neither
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
