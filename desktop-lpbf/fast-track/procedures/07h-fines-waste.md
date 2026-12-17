# P-07h Fines and powder waste: passivation and disposal

> **DRAFT for review with EHS and the laser safety officer (LSO). Not approved.** Version 0.1, 2026-12-17 (issue 491).
> Closes the every-step video's gap at 2:57:39 (beat 7.0074): "Open with EHS: how the fines are passivated and who
> takes them". **The method and the waste contractor are EHS's to choose** (*source*: beat 7.0074 and the maintenance
> plan); this draft proposes one so EHS has something concrete to accept or change (questions EHS-W1 to EHS-W4).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked).

## 1. What the rules and the repo already say

- **NFPA 660 22.15 (AM):** metal vapor condensate on filters and in containers "shall be passivated using mineral oil
  or water" unless the dust hazard analysis shows another way works as well (*source*: PR 266's `powder-spec.md` §6,
  read from the committee's second-draft report).
- **Until passivated,** fines stay under argon in small, labeled, bonded containers (*source*: README §3.7; PR 266's
  `powder-spec.md` §6 and `safety.md` §7.4).
- **Water on aluminum gives off hydrogen,** 1.25 L per gram of aluminum (*source*: `safety.md` §7.2). In 2023, at an
  LPBF machine maker in Shanghai, water sprayed on aluminum dust in a filter made hydrogen, and water poured on the hot
  filter set off a second deflagration; two people died (*source*: maintenance plan, citing Dust Safety Science).
- **Oxidation releases 31 MJ/kg:** 10 g of condensate is 311 kJ. A slow, controlled oxidation admits air at no more
  than about 0.3 L/min into a sealed container, or steps the O₂ in argon (0.1, 1, 5, 21 %) with a thermocouple in the
  cake, pausing at each step until it cools (*estimate* in `safety.md` §7.2, for the DHA to confirm).
- **Practice others report** (`safety.md` §7.2, via Edison): Sintavia transfers dry condensate into an airtight bin with
  sand and silicone oil; EOS: cool the filter first, two people, PPE, a sand tub and an extinguisher at hand.
- **Never vacuum fresh condensate;** passivate it first, then vacuum only with a combustible-dust vacuum (*source*:
  `safety.md` §7.2).

## 2. FT-1's waste streams

| Stream | From | How reactive | Draft route |
|---|---|---|---|
| **Condensate and fines** | the HEPA element ([P-08a](08a-hepa-change.md)), the exhaust line, the cover slide's soot, a sieve pan's fines | the most: condensate ignites below 1 mJ, filter dust below 3 mJ (*source*: `safety.md` §7.1, `powder-spec.md` §6) | §3: mineral oil |
| **Sieve oversize** | [P-07f](07f-powder-reuse.md) §2 step 4 | spatter and agglomerates over 63 µm; still a dust under NFPA 660 (≤ 500 µm, *source* `powder-spec.md` §6) | §3: mineral oil, with the fines |
| **Scrapped powder** | spills ([P-07b](07b-spill-response.md)), lots past their limit ([P-07f](07f-powder-reuse.md)) | as the powder: AlSi10Mg MIE 80 mJ, KSt 151 bar·m/s (*source*: `powder-spec.md` §6, Sun et al. 2023) | §4: as EHS says, in its closed can |
| **Damp wipes and sweepings** | the box's wipe-down ([P-07e](07e-depowder.md) §5), spills | small amounts of fines, damp | §4: the lidded steel waste pail (S19) |
| **Listed vacuum's contents** | the piston gap, spills | powder; condensate only if someone broke the rule above | §4; empty it by its maker's instructions |
| **Cut-off saw swarf** | [P-07g](07g-coupon-removal.md) | solid aluminum chips in coolant, not powder | the Center's own disposal |

## 3. Passivation (draft): mineral oil, in small cans

**Why oil:** NFPA 660 names oil and water; oil makes no hydrogen, needs no venting, and FT-1's amounts are grams or less
(*estimate*: nobody has weighed a build's condensate yet; log it from the first HEPA change). Water stays an option
only if EHS and the contractor ask for it, with venting (§3.6).

1. **Where:** in the glovebox, so dry fines never meet air. For the HEPA element, see [P-08a](08a-hepa-change.md).
2. **Container:** a steel can with a lid (S21's 1 gal cans, or smaller), bonded to the frame while it is filled.
   Never plastic.
3. **Oil first:** pour mineral oil into the can (*not in parts.csv*: [`bom-rows-for-pr473.csv`](bom-rows-for-pr473.csv)),
   then add the fines or the oversize slowly, so they wet as they go in. Stir gently with the bronze spatula until
   everything is wetted, and add oil until it stands at least 2 cm over the solids (*estimate*).
4. **Close and label:** "Aluminum (AlSi10Mg) fines in mineral oil. Combustible. Do not add water. <date>, <stream>,
   <grams>, <who>". Take it out through the antechamber.
5. **Watch it** for an hour (*estimate*): a can that warms up is still reacting; leave it in a safe place, away from
   anything combustible, and tell EHS.
6. **If EHS chooses water instead:** the can is never sealed (1.25 L of hydrogen per gram of aluminum, *source*), it
   stands in a fume hood or outdoors away from ignition sources, and the hydrogen is assessed in the DHA
   ([P-08b](08b-dust-hazard-analysis.md)). Never pour water onto dry fines in a closed space or onto anything hot.
7. **Controlled oxidation** (§1's steps) is the third route; it needs a gas-mixing setup and a thermocouple FT-1 doesn't
   have, so it is for the HEPA element only if EHS prefers it ([P-08a](08a-hepa-change.md)).

## 4. Storage and disposal

1. **Waste cans are stored apart from the powder cabinet,** closed and labeled, away from water, acids and oxidizers
   (*source*: `safety.md` §7.3), in the place EHS names (question EHS-W2).
2. **Disposal:** through BYU's unwanted-lab-material process (*source*: `safety.md` §12 item 6); EHS arranges the
   contractor (*gap*: who takes it, beat 7.0074). Ask for a pickup when a can is half full or monthly, whichever
   comes first (*estimate*).
3. **Log** every can in the powder log ([`forms/powder-log.csv`](forms/powder-log.csv)): stream, grams, route, can id,
   date in, pickup date. Waste counts toward the room's powder inventory until it is collected ([P-07f](07f-powder-reuse.md) §4).
