# P-07h Fines and powder waste: passivation and disposal

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.2, 2026-12-18
> (independent review fixes, issue 491).
> Closes the every-step video's gap at 2:57:39 (beat 7.0074): "Open with EHS: how the fines are passivated and who
> takes them". **The method and the waste contractor are EHS's to choose** (*source*: beat 7.0074 and the maintenance
> plan); this draft proposes one so EHS has something concrete to accept or change (questions EHS-W1 to EHS-W4).
> Brought in line with the $35,000 plan's `now` set (`budget-35k/README.md`), 2026-12-17.

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What the rules and the repo already say

- **NFPA 660 22.15 (AM):** metal vapor condensate on filters and in containers "shall be passivated using mineral oil
  or water" unless the dust hazard analysis shows another way works as well (*source*: PR 266's `powder-spec.md` §6:
  the section number and wording are from the committee's second draft, not checked against the published NFPA 660
  (2025); question EHS-D2 asks which edition applies).
- **Until passivated,** fines stay under argon in small, labeled, bonded containers (*source*: README §3.7; PR 266's
  `powder-spec.md` §6 and `safety.md` §7.4). In the `now` set that means steel cans closed inside the purged glove bag,
  so they hold its argon (*estimate*: nothing reads the bag's O₂, [P-07a](07a-hopper-fill.md) §1).
- **Water on aluminum gives off hydrogen,** 1.25 L per gram of aluminum (*source*: `safety.md` §7.2). In 2023, at an
  LPBF machine maker in Shanghai, water sprayed on aluminum dust in a filter made hydrogen, and water poured on the hot
  filter set off a second deflagration; two people died (*source*: maintenance plan, citing Dust Safety Science).
- **Oxidation releases 31 MJ/kg:** 10 g of condensate is 311 kJ. A slow, controlled oxidation admits air at no more
  than about 0.3 L/min into a sealed container, or steps the O₂ in argon (0.1, 1, 5, 21 %) with a thermocouple in the
  cake, pausing at each step until it cools (*estimate* in `safety.md` §7.2, for the DHA to confirm).
- **Practice others report** (`safety.md` §7.2, via Edison): Sintavia transfers dry condensate into an airtight bin with
  sand and silicone oil; EOS: cool the filter first, two people, PPE, a sand tub and an extinguisher at hand.
- **Never vacuum fresh condensate;** passivate it first, then vacuum only with a combustible-dust vacuum (*source*:
  `safety.md` §7.2). In the `now` set that is the lab's Nilfisk CFM 118EXP (S20), and only once it passes both its
  checks: a nameplate showing Class II Div 1 Group E, and Nilfisk's acceptance of AlSi10Mg in writing
  (`budget-35k/README.md`, the vacuum cut, S20; question EHS-P5).

## 2. FT-1's waste streams

| Stream | From | How reactive | Draft route |
|---|---|---|---|
| **Condensate and fines** | the HEPA element ([P-08a](08a-hepa-change.md)), the exhaust line, the cover slide's soot, a sieve pan's fines | the most: condensate ignites below 1 mJ, filter dust below 3 mJ (*source*: `safety.md` §7.1, `powder-spec.md` §6) | §3: mineral oil |
| **Sieve oversize** (once a sieve is bought or lent: it is `later`, [`tools-and-supplies.csv`](tools-and-supplies.csv); or the lab's own once checked, if PR 517 merges, [P-07f](07f-powder-reuse.md) §1) | [P-07f](07f-powder-reuse.md) §2 step 4 | spatter and agglomerates over 63 µm; still a dust under NFPA 660 (≤ 500 µm, *source* `powder-spec.md` §6) | §3: mineral oil, with the fines |
| **Scrapped powder and spill sweepings** | spills ([P-07b](07b-spill-response.md) §3), lots past their limit or scrapped ([P-07f](07f-powder-reuse.md)), the box's sweepings ([P-07e](07e-depowder.md) §5) | as the powder: AlSi10Mg MIE 80 mJ, KSt 151 bar·m/s (*source*: `powder-spec.md` §6, Sun et al. 2023) | §3: mineral oil, like the fines (question EHS-S3); until there is oil, dry in its closed steel can |
| **Wipes** | the box's wipe-down ([P-07e](07e-depowder.md) §5), spills ([P-07b](07b-spill-response.md) §3) | small amounts of fines; the wipes damp with mineral oil, not water (question EHS-W5) | §3: under the oil in an oil can (S19's lidded steel pail, with oil in it, for bulky ones, *estimate*). Never a water-damp wipe in a closed can or pail (§3 step 6) |
| **The Nilfisk's contents** (S20, once it passes both its checks, §1) | the piston gap, spills | powder; condensate only if someone broke the rule above | §4; empty it by its maker's instructions |
| **Cut-off saw swarf** | [P-07g](07g-coupon-removal.md) | solid aluminum chips in coolant, not powder | the Center's own disposal |

## 3. Passivation (draft): mineral oil, in small cans

**Why oil:** NFPA 660 names oil and water; oil makes no hydrogen, needs no venting, and FT-1's amounts are grams or less
(*estimate*: nobody has weighed a build's condensate yet; log it from the first HEPA change). Water stays an option
only if EHS and the contractor ask for it, with venting (§3.6).

1. **Where:** in the argon-flushed glove bag (the `now` set has no glovebox: P1 is `later`, `budget-35k/README.md`,
   the glovebox cut), loaded, zipped and purged three times ([P-07a](07a-hopper-fill.md) §1, *estimate*), so dry
   fines meet as little air as the purge allows (*gap*: nothing reads the bag's O₂). The fines are the most sensitive
   material here (§2), and the bag's polyethylene film isn't static-dissipative: the Pareto safety screen marks such a
   bag "insulating film, so not for routine sieving" (*source*: `pareto/safety/options.csv`, SAF-GLOVEBAG). Whether
   fines may be handled in the bag at all is EHS's to say (question EHS-H2). For the HEPA element, see
   [P-08a](08a-hepa-change.md).
2. **Container:** a steel can with a lid (S21's 1 gal cans, or smaller; PR 517, open, buys six tin-plated McMaster
   4084T66 in place of B0500's carton of 34, its `supply/README.md` §9.1), bonded to ground with S17's cables, led out
   of the bag, while it is filled (*gap*: how a cable leaves the bag without a leak, P-07a §1). Never plastic.
3. **Oil first:** pour mineral oil into the can (*not in parts.csv*: [`tools-and-supplies.csv`](tools-and-supplies.csv),
   `later`: bought only if EHS accepts oil, question EHS-W1), then add the fines or the oversize slowly, so they wet as
   they go in. Stir gently with the bronze spatula until everything is wetted, and add oil until it stands at least
   2 cm over the solids (*estimate*). Until there is oil, the fines wait dry in S21 cans that were closed inside the
   purged bag (§1), labeled and stored by §4 (*estimate*). **Scrapped powder and spill sweepings** go into oil the
   same way, in the bag, a little at a time (question EHS-S3); **oil-damp wipes** go in pressed under the oil
   (question EHS-W5).
4. **Close and label:** "Aluminum (AlSi10Mg) fines in mineral oil. Combustible. Do not add water. <date>, <stream>,
   <grams>, <who>". Close the can before the bag is unzipped: the bag has no antechamber, and it opens at its zipper.
5. **Watch it** for an hour (*estimate*): a can that warms up is still reacting; leave it in a safe place, away from
   anything combustible, and tell EHS.
6. **If EHS chooses water instead:** the can is never sealed (1.25 L of hydrogen per gram of aluminum, *source*), it
   stands in a fume hood or outdoors away from ignition sources, and the hydrogen is assessed in the DHA
   ([P-08b](08b-dust-hazard-analysis.md)). Never pour water onto dry fines in a closed space or onto anything hot. The
   same holds for wipes damp with water: never in a closed can (question EHS-W5).
7. **Controlled oxidation** (§1's steps) is the third route; it needs a gas-mixing setup and a thermocouple FT-1 doesn't
   have, so it is for the HEPA element only if EHS prefers it ([P-08a](08a-hepa-change.md)).

## 4. Storage and disposal

1. **Waste cans are stored apart from the powder storage** (the atomizer's powder storage in CB 154: S21's cabinet
   isn't bought, `budget-35k/README.md`, the powder cabinet cut, S21), closed and labeled, away from water, acids and
   oxidizers (*source*: `safety.md` §7.3), in the place EHS names (question EHS-W2).
2. **Disposal:** through BYU's unwanted-lab-material process (*source*: `safety.md` §12 item 6); EHS arranges the
   contractor (*gap*: who takes it, beat 7.0074). Ask for a pickup when a can is half full or monthly, whichever
   comes first (*estimate*).
3. **Log** every can in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): stream, grams, route, can id,
   date in, pickup date (columns `stream`, `mass_g`, `route`, `can_id`, `date`, `pickup_date`). Waste counts toward
   the room's powder inventory until it is collected ([P-07f](07f-powder-reuse.md) §4).
