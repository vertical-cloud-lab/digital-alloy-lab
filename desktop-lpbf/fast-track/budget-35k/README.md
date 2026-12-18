# FT-1 on a $35,000 hardware budget (issue 544)

Sterling has **$35,000 for hardware now, labor excluded**. FT-1's full bill of materials (PR 473) comes to about
$62,000 of hardware as the order rows stand. This is the cut plan that gets the first working FT-1 under $35,000,
with three swappable build modules for first coupons and sub-size tensile bars in both orientations
([`t3.md`](t3.md), [`../build-modules/`](../build-modules/README.md)), and the list of everything that waits, with
when each item would be bought.

Numbers come from [`budget.py`](budget.py), which reads the order rows for one FT-1
([`../bom-full/order-rows.csv`](../bom-full/order-rows.csv): every row Sterling would order, with PR 466's mix of
made pieces bought outside over the break), applies [`decisions.csv`](decisions.csv) and adds
[`adds.csv`](adds.csv) (the lines bought in place of cut ones). Prose rounds prices over $1,000 to the nearest $500;
the tables give each sum to the dollar.

## The answer

- **Now: about $34,000 of hardware ($33,887), with tax and shipping where known.** That leaves about $1,000 under the
  cap ($1,113). It buys a working FT-1 with three swappable heated build modules on one BYU-built screw drive
  ([`../build-modules/README.md`](../build-modules/README.md), Sterling's follow-ups of Dec 17 08:31-08:35 UTC):
  - the shallow Ø40 bed for first tracks and first coupons;
  - the T3 bed for three flat sub-size ASTM E8 tensile bars a build ([`t3.md`](t3.md), Sterling's question of
    07:52 UTC);
  - a tall Ø40 bed, with a 120 mm stroke, for three vertical ones.

  With them come:
  - the used laser, scan head, lens and scan card;
  - the sealed Class 1 box and its interlocks, eyewear, the room O₂ monitor and the beam dump;
  - the 86 L/min gas line;
  - the control cabinet;
  - a used Zaber recoater and a BYU-built screw piston;
  - the scan controller board and its enclosure (issue 551), in place of a Windows PC.
- **Scan path without Windows (issue 551, [`../control/scan-controller/`](../control/scan-controller/README.md)):**
  - **Board (A30):** 5 boards assembled by JLCPCB, $552.69 delivered: $387.50 for the boards, the parts and the
    assembly, $29.57 of UPS shipping and JLC's 35 % tariff. It is an estimate built from live reads: JLC's checkout
    total needs a sign-in. The board is the PCB form of issue 549's Pico 2 XY2-100 controller.
  - **Enclosure (A31):** a Hammond 1590D die-cast aluminum box with a hood, EMC glands and a ground stud: $97.93
    ($77.44 quoted, $20.49 estimated). BYU cuts its openings and bends the hood (labor).
  - **Windows PC (C1):** moves to later, as in issue 549's plan. The refurbished OptiPlex ($415) or CAEDM's PC ($0)
    is bought only if the controller misses its Jan 12 bench gate. The RTC4 card stays on the now list as the
    fallback.
  - **Effect:** now rises by $207, from $34,746, and later by $415. If headroom is needed, 2 assembled boards and 3
    bare ones in place of 5 assembled save about $140 (estimate). [`t3.md`](t3.md)'s tables were computed before
    these rows; each of its `now` totals is $207 higher with them.
- **The build modules (issue 544's follow-ups of 08:31-08:35 UTC):**
  - **Cost now:** the shared interface $215, the tall Ø40 $348.
  - **What pays for them:**
    - the bench already in CB 154 in place of B1 ($769), if it passes the checks in the module README;
    - one argon cylinder now, FT-1's own and the booth's third ($200);
    - the T3's two-cylinder header (G2b) and second cylinder, which wait until the industrial hygienist clears a
      fourth cylinder ($680);
    - the KMTS50E piston brackets and the AE hold-down, which wait ($179);
    - the dead-leg valve set ($120), which waits because `ftctl` strokes the bare plate instead.
  - **Effect:** now falls by about $1,000, from $34,951, and later rises by about $1,000.
- **Two corrections to PR 547's plan** ([`t3.md`](t3.md#the-answer)):
  - FT-1's gas line was missing from `now`. G3b's argon main valve, bulkheads, tee and check valve serve either bed:
    about $1,000 ($1,130).
  - An outside shop's wire EDM is a purchase, not shop time ($800). Xometry's T3 block, bore included ($257),
    replaces it.

  The Ø40-only plan, corrected, is about $33,500 ($33,498 with the scan controller board).
- **Later: about $26,000 more** ($25,925), for about $59,000 of hardware in the eventual machine. That's:
  - the monitoring and the chilled-water loop;
  - the two new Zaber stages and a glovebox;
  - the safety items EHS hasn't asked for yet.

  About $5,500 more is needed only if an owned item fails its check (the vacuum above all, and now the bench).
  - **That one breaks the cap:** if the Nilfisk fails, buying the vacuum ($3,190) puts the now total about $2,000
    over ($2,077). Moving both bar modules back to `later` (the shallow Ø40 alone) still leaves about $1,000 over
    ($1,062).
    [`t3.md`](t3.md#the-nilfisk-check-decides-more-than-the-t3-bed)'s offsets would have to cover the rest:
    - an existing bench;
    - 2 assembled scan controller boards in place of 5 (about $140);
    - a BYU-built cabinet enclosure;
    - the tax exemption.

    **So read the Nilfisk's nameplate before ordering.**
- **Before: about $62,000** of hardware in the order rows ($62,054, now with the outside EDM counted), or about $59,500
  in `bom-full`'s shop route. **BYU's own shop time, about $9,500, is labor and sits outside the cap** in every figure
  here.
- **The cylinders need EHS:** FT-1's own cylinder is the third in the inert-gas booth, where the College industrial
  hygienist's Oct 8 rule allows two, not manifolded ([below](#kept-what-a-safety-review-requires)). Ask about the
  third now, with the room's O₂ monitor (S4, already bought now) as the likely condition. The T3's header and a
  fourth cylinder are `later`; until then the T3 builds one bar at a time.
- **BYU-built** (Sterling's follow-up of 06:35 UTC, [below](#byu-built-options)): nothing on the now list changes.
  Building the glovebox, the cylinder stand and the lights later takes about $3,500-4,000 off the later list, for
  17-34 hours of BYU labor. The beam dump and the machine's sealed box stay bought. The bench is now the one already
  in CB 154 (the build modules' offset). The control cabinet's enclosure (about $200) is a now-list option if
  headroom is needed.
- **Nothing a safety review requires is cut** ([below](#kept-what-a-safety-review-requires)). The Class D stays: it's
  the room's own Amerex B570.
- **What gets it there,** in dollars (ranked by dollars per unit of risk [below](#the-cut-plan-ranked-by-dollars-saved-per-unit-of-risk)):
  - in-situ monitoring waits for after first coupons: about $9,000 (the PicoScope alone is $3,000), and the trace
    analyzer's sample pump and the exhaust O₂ transmitter another $1,500;
  - the lab already has the NFPA 484 vacuum, the Class D extinguisher, the respirators and a bench: about $5,000;
  - the two Zaber stages become a used Zaber recoater and a BYU-built screw piston: about $4,500;
  - a glove bag in place of the glovebox: about $2,500;
  - a chiller in place of the chilled-water loop: about $2,500;
  - Xometry's T3 block with the bore in its price, in place of an outside shop's wire EDM: $595;
  - the rest (PSC's wire, the Windows PC waiting on issue 551's scan controller, the cylinder stand, the T3's header
    and second cylinder, the KMTS50E brackets, the bump-test kit, eyewash and first aid, and the atomizer's powder
    storage in place of a new cabinet): about $4,500.

<!-- BEGIN summary -->
| | hardware | shop time and services (labor, outside the cap) |
|---|---:|---:|
| **Before:** the order rows as they stood (`bom-full/order-rows.csv`, PR 466's mix) | $62,054 | $9,461 |
| Before, with the Dec 17 reads (McMaster, Digi-Key, in-stock distributors) | $62,213 | |
| **Now:** bought for the first working FT-1 (the shallow Ø40, tall Ø40 and T3 modules) | **$32,936** | |
| + shipping known but not in the prices | $410 | |
| + Utah sales tax, 7.45 %, on card and eBay buys ($7,262; ME Orders and POs are exempt) | $541 | |
| **Now, total against the $35,000 cap** | **$33,887** | |
| Headroom under the cap | $1,113 | |
| Now, if tax were charged on everything | $35,800 | |
| **Later:** deferred and upgrade rows (with when each is bought, [below](#later-what-waits-and-when)) | **$26,069** | |
| Later, only if an owned item fails its check (the Nilfisk vacuum, the Class D, the respirators, the powder cabinet) | $5,675 | |
| Later, if the glovebox, the cylinder stand and the lights are BYU-built ([below](#byu-built-options); estimates) | $21,978-22,468 | |
| **Full machine, now + later** | **$59,005** | |
<!-- END summary -->

The order list has its own re-mark in [`../shop/order-now.md`](../shop/order-now.md#under-the-35000-cap-issue-544):
**order now about $15,000, order soon about $12,500, wait about $3,000** (each row's status there), plus about
$3,500 of made pieces bought outside and build consumables that sit in its sections 5 and 5b. With the T3 bed in
the now build, order now went up from about $13,500: G1b and all of G3b ([`t3.md`](t3.md#order-now-changes)).

## The cut plan, ranked by dollars saved per unit of risk

Risk is scored 1 to 5:

- **1:** nothing first coupons need, and easy to add later;
- **2:** needs a check, a workaround or a decision someone else makes (EHS, Facilities);
- **3:** used or new-built hardware that can cost commissioning time;
- **4-5:** not used. Anything a safety review requires is kept, whatever it costs.

Categories, as the issue asked: **defer** (buy after first coupons, from a later budget), **substitute** (cheaper, used
or BYU-built), **already in the lab**, **from PSC stock**, **drop**. Nothing is dropped outright: every cut row stays
in the BOM, marked with its phase.

<!-- BEGIN cuts -->
| rank | cut | category | saved now | risk (1-5) | saved per unit of risk | bought later, if at all |
|---:|---|---|---:|---:|---:|---|
| 1 | PicoScope 4824A digitizer (MON8, MON8b) | defer | $3,057 | 1 | $3,057 | after first coupons |
| 2 | Coaxial photodiode branch (MON4, MK-22) | defer | $1,916 | 1 | $1,916 | after first coupons |
| 3 | NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP | already in the lab | $3,190 | 2 | $1,595 | if the lab's Nilfisk fails either check, buy S20 (McMaster 5572N116, $3,189.78 read Dec 17) |
| 4 | Raking lights (MON2, MK-21) | defer | $1,440 | 1 | $1,440 | after first coupons |
| 5 | Glovebox (P1): a glove bag | substitute | $2,600 | 2 | $1,300 | next budget (if EHS or the first loads call for a glovebox) |
| 6 | Chilled-water loop (L10w): a TEYU CW-6000DN chiller | substitute | $2,273 | 2 | $1,137 | if Facilities approves the tie-in and a later budget pays for it |
| 7 | Acoustic emission (MON5) | defer | $1,015 | 1 | $1,015 | after first coupons |
| 8 | Class D extinguisher (S3): the room's Amerex B570 | already in the lab | $920 | 1 | $920 | never (unless EHS wants a second unit at the bench) |
| 9 | Bulk hookup wire (C6, H2b): PSC stock | from PSC stock | $893 | 1 | $893 |  |
| 10 | Zaber X-VSR20A piston (M2): the BYU-built screw piston | substitute | $2,665 | 3 | $888 | upgrade only: the screw piston carries both beds (about 294 N usable against the T3 bed's 61.8 N with two O-rings) |
| 11 | Layer camera and its port windows (MON1, MK-19, MK-20) | defer | $1,570 | 2 | $785 | after first coupons |
| 12 | Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay | substitute | $1,686 | 3 | $562 | upgrade (encoder, 104 mm/s) |
| 13 | Eyewash and first-aid kits (S28, S27) | defer | $461 | 1 | $461 | if EHS asks |
| 14 | Trace analyzer sample pump (G8) | defer | $791 | 2 | $396 | at commissioning, only if the box can't push the trace analyzer's sample |
| 15 | The workbench (B1): the bench already in CB 154 | already in the lab | $769 | 2 | $384 | if the CB 154 bench fails the checks in build-modules/README.md (free, top and frame, size, legs, a knock test, a 141 x 117 mm opening for the drive): buy B0004 ($769) |
| 16 | O2 monitor bump-test kit (S23) | defer | $670 | 2 | $335 | before the room O2 monitor's first scheduled bump test (within the first month) |
| 17 | Powder cabinet (S21): the atomizer's storage | already in the lab | $665 | 2 | $332 | if EHS asks for a cabinet of the machine's own |
| 18 | Outside wire EDM of the T3 bore (F1e): Xometry's block, bore included | substitute | $595 | 2 | $298 | never, if Xometry's re-quote holds with the bore; otherwise BYU's own wire EDM (PF Manufacturing Shop, CTB 108, or the MFGEN lab, CTB 101), then an outside shop's quote |
| 19 | Extra thermocouples (MON6, C7) | defer | $289 | 1 | $289 | after first coupons |
| 20 | Exhaust percent-O2 transmitter (G6) | defer | $569 | 2 | $285 | after first coupons |
| 21 | Two-cylinder header (G2b): later | defer | $480 | 2 | $240 | after the industrial hygienist's OK for a fourth cylinder on a manifold (issue 190's rule: two, not manifolded), or never with the recirculating loop (issue 426) |
| 22 | Cylinder stand (G10b): S22's wall bracket and two wall rails | substitute | $440 | 2 | $220 | if EHS wants the two cylinders on a stand rather than in S22's wall brackets |
| 23 | Windows PC for the RTC4 (C1): none now; the Pico 2 XY2-100 controller drives the head from the Pi (issue 549) | defer | $359 | 2 | $180 | only if the XY2-100 controller misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| 24 | Piston brackets MK-15a/b: drawn for the KMTS50E; the BYU drive has its own frame | defer | $163 | 1 | $163 | only with the X-VSR20A (shallow modules only), redrawn for it |
| 25 | Respirators and P100 filters (S13, S14): the lab's | already in the lab | $131 | 1 | $131 | if an LPBF operator isn't one of the two fit-tested on the lab's masks; with S13 |
| 26 | Argon cylinders (G2): FT-1's own third cylinder now, the second with the T3 header | defer | $200 | 2 | $100 | the second cylinder with G2b, after the industrial hygienist clears a fourth cylinder on a manifold, or never with the recirculating loop (issue 426) |
| 27 | AE sensor hold-down MK-15d: with MON5 | defer | $16 | 1 | $16 | with MON5 (acoustic emission), after first coupons |
| | **all cuts** | | **$29,823** | | | |
<!-- END cuts -->

What each cut gives up:

<!-- BEGIN gives-up -->
1. **PicoScope 4824A digitizer (MON8, MON8b)** ($3,057, risk 1): No 8-channel digitizer for the photodiode, AE and thermocouple traces; the interlock drop-timing fallback borrows a department scope. The PicoScope's USB cable.
2. **Coaxial photodiode branch (MON4, MK-22)** ($1,916, risk 1): No coaxial melt-pool photodiode; leave room behind the scan head's input mirror. The coaxial branch plate and its standoffs.
3. **NFPA 484 vacuum (S20): the lab's Nilfisk CFM 118EXP** ($3,190, risk 2): Nothing if the Nilfisk passes: its nameplate must show Class II Div 1 Group E and Nilfisk must accept AlSi10Mg in writing.
4. **Raking lights (MON2, MK-21)** ($1,440, risk 1): No raking lights for layer images. The light port block's hardware.
5. **Glovebox (P1): a glove bag** ($2,600, risk 2): Powder is loaded in an argon-flushed two-hand glove bag, not a rigid glovebox; slower, single use.
6. **Chilled-water loop (L10w): a TEYU CW-6000DN chiller** ($2,273, risk 2): A TEYU CW-6000DN chiller on a dedicated 20 A circuit (Facilities' work, kept apart) puts 1.9-2.5 kW into the room, where the loop puts 0.3 kW.
7. **Acoustic emission (MON5)** ($1,015, risk 1): No acoustic emission; MK-15c keeps its AE face.
8. **Class D extinguisher (S3): the room's Amerex B570** ($920, risk 1): Nothing: the room's Amerex B570 Class D covers the bench if it is wall-mounted within 75 ft of travel (NFPA 10).
9. **Bulk hookup wire (C6, H2b): PSC stock** ($893, risk 1): Nothing: 12 AWG MTW black. Nothing: 12 AWG MTW red. Nothing: 14 AWG MTW green/yellow. Nothing: 14 AWG MTW black. Nothing: 14 AWG MTW white. Nothing: 16 AWG MTW black from the PSC's spools. Nothing: 16 AWG MTW red. Nothing: 18 AWG MTW white/blue. Nothing: 18 AWG MTW blue. Nothing: 22 AWG hook-up wire in several colors.
10. **Zaber X-VSR20A piston (M2): the BYU-built screw piston** ($2,665, risk 3): A BYU-built SFU1204 ball-screw piston with a closed-loop NEMA 17 (issue 435) in place of the Zaber X-VSR20A: new build, new ftctl backend, commissioning time.
11. **Layer camera and its port windows (MON1, MK-19, MK-20)** ($1,570, risk 2): The camera and light port windows and seals (the port places stay clear). No layer camera: spreading is judged by eye through the door after each test layer, not logged. The T3 plate's 8 mm lens and its 30 mm post (MON1's 16 mm lens is the Ø40's).
12. **Zaber X-LSM150B recoater (M1d): the used X-LSM150A on eBay** ($1,686, risk 3): A used Zaber X-LSM150A from eBay (issue 483's option H): no encoder (re-home on its Hall sensor every few layers), 26 mm/s top speed against the 40 mm/s the powder studies spread at, last unit, 30-day returns.
13. **Eyewash and first-aid kits (S28, S27)** ($461, risk 1): No self-contained eyewash at the bench (AlSi10Mg isn't a corrosive; the building's plumbed eyewash applies). The building's first-aid kits serve the room.
14. **Trace analyzer sample pump (G8)** ($791, risk 2): If the box's 5-10 mbar can't push the sample, the analyzer reads late until the pump is bought (1-5 days).
15. **The workbench (B1): the bench already in CB 154** ($769, risk 2): The bench the fixturing FE modeled (Global Industrial 606987BL); the bench's own modes are not the head-to-bed modes (fixturing.md: 33.7 Hz anchored, 46.5 Hz on a rigid base).
16. **O2 monitor bump-test kit (S23)** ($670, risk 2): The OX-6 runs on its factory calibration until the first test; borrow EHS's test gas if it has one.
17. **Powder cabinet (S21): the atomizer's storage** ($665, risk 2): The 1 kg bottle stays sealed in the atomizer's powder storage in CB 154; the steel cans (B0500) are still bought for spent powder.
18. **Outside wire EDM of the T3 bore (F1e): Xometry's block, bore included** ($595, risk 2): Xometry makes the whole T3 block (MK-24-S), bore and overflow slot included: BYU drills its four heater holes and the thermocouple hole (35 min) and doesn't mill it (7.3 h); the Dec 12 instant quote must hold when re-quoted with the bore's wire-EDM callouts. The 6 in. of 2 x 4 in. bar for MK-24, which Xometry machines from its own stock.
19. **Extra thermocouples (MON6, C7)** ($289, risk 1): No extra box-air and plate-surface thermocouples (C3 still reads the bed's own). Extension cable and sockets for MON6.
20. **Exhaust percent-O2 transmitter (G6)** ($569, risk 2): No percent-range O2 reading on the exhaust; the lid opens after a timed air purge, and the room O2 monitor (S4) still guards people; ftctl runs without it with Gas.pct_fitted False (issue 544: the trace cell opens on time, the vent is timed; control/tests/test_no_pct.py).
21. **Two-cylinder header (G2b): later** ($480, risk 2): Three-bar T3 builds without a mid-build cylinder change.
22. **Cylinder stand (G10b): S22's wall bracket and two wall rails** ($440, risk 2): The two cylinders stand in S22's two-cylinder wall brackets, and the gas panel plate and the Harris header's wall bracket go on two wall rails, not on Justrite's stand.
23. **Windows PC for the RTC4 (C1): none now; the Pico 2 XY2-100 controller drives the head from the Pi (issue 549)** ($359, risk 2): No Windows PC on hand to run the RTC4 card; borrow one for the card's one-day check inside its 30-day return window.
24. **Piston brackets MK-15a/b: drawn for the KMTS50E; the BYU drive has its own frame** ($163, risk 1): Nothing now: the BYU-built drive (A07-A16, A43) carries the rod clamp on its own tower plate. Nothing now.
25. **Respirators and P100 filters (S13, S14): the lab's** ($131, risk 1): Nothing if the operators are fit-tested on the lab's full-face P3 respirators. Nothing: the spare P3 filter set.
26. **Argon cylinders (G2): FT-1's own third cylinder now, the second with the T3 header** ($200, risk 2): Three-bar T3 builds (1.6 cylinders each) until then; T3 builds one bar at a time, 0.6-0.7 cylinder each.
27. **AE sensor hold-down MK-15d: with MON5** ($16, risk 1): Nothing: MON5 is later.
<!-- END gives-up -->

## Kept: what a safety review requires

- **What the laser safety officer asked for** (his email of Dec 16): an emission light, signage, and written alignment
  and maintenance procedures.
  - The emission light is S1's PATLITE LR4 stack light and its red EMISSION ON pilot light: kept.
  - The signage is S10's NOTICE sign, S25's Class 4 and "when open" labels and S11's holder for the procedures: kept.
  - The procedures are documents (issue 491), not hardware.
- **What the issue names:**
  - the interlocks: S1's safety relay, key switch, E-stop and RESET, S5's door switches and S6's thermostats, kept;
  - the Class 1 enclosure: the box (E1), its window stack (L8b), the door clamps (E6) and the beam tube, kept;
  - eyewear: S2's three pairs of OD 7+ glasses, kept;
  - the room O₂ monitor (S4), kept;
  - Class D: the room's Amerex B570 (issue 126, in CB 154 since February 2026) covers the bench if it hangs within 75 ft
    of travel (NFPA 10). S19's Met-L-X pail, non-sparking dustpan and pails are kept.
- **Also kept:** the beam dump (L9) for alignment and power checks, the FR lab coats (S15), grounding cables (S17),
  non-sparking scoop and spatula (S18), the cylinder wall bracket (S22), lockout/tagout (S26), gloves (S16, S24),
  the trace O₂ analyzer (G5) that tells the box is inert before the laser fires, and the sealed steel cans for spent
  powder (S21's cans).
- **The booth's cylinder rule** (the College of Engineering's industrial hygienist, Oct 8, issue 190): at most two argon
  or nitrogen cylinders in the inert-gas booth, not manifolded, and no dewar, or ask first. The Ø40 bed runs on one
  rented cylinder. The T3 bed needs a second on the two-cylinder header (G2b), a manifold, so both wait in the now
  budget until the industrial hygienist answers ([`t3.md`](t3.md#ehss-cylinder-rule)). If FT-1's cylinders stand in
  the booth, they count toward the atomizer's two.
- **Deferred safety items are ones nobody has required.** The bump-test kit (S23), eyewash (S28), first-aid kits (S27)
  and the powder cabinet (S21's cabinet) were asked about (parts.csv notes, R4939's record) with no requirement on
  record. Each comes back the day EHS asks.

## Motion: a used Zaber recoater and a BYU-built screw piston

Sterling's follow-up of Dec 17 (05:51 UTC) settled this: eBay is allowed, and the `now` plan builds the piston.

- **Recoater: the used Zaber X-LSM150A** on eBay ([257294464067](https://www.ebay.com/itm/257294464067)), issue
  483's option H. $999 or best offer, $199 expedited shipping from Israel, and an import fee due at delivery (no amount
  shown; $120 assumed). The seller is a business with 4,098 feedback at 99.9 %; 30-day returns, buyer pays the return
  shipping; it's the last unit. PR 484 found its STEP envelope the same as the drawn X-LSM150B-E03, so the deck and
  brackets stand. What it gives up: no encoder (ftctl re-homes it on its Hall sensor every few layers and after any
  fault), and 26 mm/s at most against the 40 mm/s the powder studies spread at.
- **Piston: the BYU-built screw stage** from issue 435 ([`../../pareto/byu-built/checks.md`](../../pareto/byu-built/checks.md)):
  an SFU1204 C7 ball screw with BK10/BF10 supports, two MGN12H rails, a closed-loop NEMA 17 with a 1000-line encoder,
  inductive home and over-travel switches, and a magnetic linear scale (AS5311 on a 1 mm strip) for step-to-step
  checks. About $350 in parts. The Dec 17 re-read ([`reads-2026-12-17.csv`](reads-2026-12-17.csv)) found the motor
  kit, motor cable, switches, sensor cables and screw kit in stock at the Dec 14 prices (the screw kit arrives about
  Jan 7). Amazon refused the rails' re-read, so their $22.79 is Dec 14's; Sterling can confirm it at checkout.
  - Its closed-loop motor on the 4 mm lead gives about 294 N of usable thrust, 4.8 times the worst T3 load with two
    O-rings, so it also serves the T3 bed.
  - Its encoder reads 1 µm and alarms on a lost step; C7's lead error is 0.005 µm over a 30 µm layer.
  - The pieces (base plate, nut-to-platen carrier, motor bracket, rail base) are made at BYU in January, and ftctl
    needs a step/direction backend. Both are labor.
  - Flexures are out: they give a few mm of travel, against 20 mm for the Ø40 bed and about 85 mm for T3.
- **Later:** the new X-VSR20A-E01 piston ($3,025) and the X-LSM150B-E03 recoater ($3,004), as upgrades.

## Cooling: a chiller now, the loop later, and not once-through

- **Once-through is not recommended.** Running the building's chilled water straight through the laser would save
  about $3,500, but campus chilled water is 5.5-10 °C ([`../cooling/README.md`](../cooling/README.md)), and IPG wants
  21-25 °C at the inlet, "always above dew point". Water under the dew point condenses inside the laser, and this
  laser is used, with a 30-day guarantee. Raising the water's temperature takes a heat exchanger and a pump, which is
  the loop again.
- **The chiller, about $1,000 with freight**, is the `now` choice. Cloudray lists the S&A (TEYU) CW-6000DN, 110 V
  60 Hz, at $999 (read Dec 17 06:14 UTC), but the listing says it's not in stock and to ask before buying; freight
  isn't shown, so $200 is assumed. If it can't ship by mid-January, other dealers ran about $1,500-2,500 (eBay
  snippets in `bom-full`), which still fits under the cap. It needs a dedicated 120 V 20 A circuit, which is
  Facilities' work and sits outside the cap, and it puts 1.9-2.5 kW into the room, where the loop puts 0.3 kW.
- **The chilled-water loop (L10w, about $3,500)** moves to the later list, for when Facilities approves the tie-in.

## BYU-built options

Sterling's follow-up (Dec 17, 06:35 UTC) asked for eight more items to be checked as BYU-built, like the screw piston:
the parts cost, the build hours (labor, kept out of the cap), the risk, and whether a safety review needs the bought
version. Bought prices are the BOM's. BYU-built parts were read live where a page allowed it (Waveshare, LEDSupply,
Thorlabs and Cleatech, Dec 17) and are estimated elsewhere; [`byu-built.csv`](byu-built.csv) says which. Kept
bought, by Sterling's rule: the safety relay, the interlock switches and anything certified; the laser, scan head,
lens and window; the O₂ monitors.

<!-- BEGIN byu -->
| option | BOM rows | bought | BYU-built | parts | build hours (labor, outside the cap) | risk (1-5) | does a safety review need the bought one? | verdict |
|---|---|---:|---|---:|---:|---:|---|---|
| Glovebox for powder loading | B0508 (P1) | $2,730 | static-dissipative acrylic or polycarbonate box, two 8 in. glove ports, butyl gloves, argon in and out through a check valve; O2 read by moving the trace analyzer's (G5) sample line to it | $700-1,100 | 12-24 | 2 | No. EHS hasn't asked for a glovebox. Fine aluminum powder and static don't mix (NFPA 484): use static-dissipative sheet, ground the box, and show EHS the design | **later: build it in place of the Cleatech** |
| Gas-cylinder stand | B0246 (G10b) | $522 | Unistrut frame anchored to the floor and the wall, two chain restraints a cylinder | $250-300 | 3-6 | 2 | Only if EHS accepts a shop-built restraint (BYU's cylinder rules: each cylinder chained to a rigid support). Fixturing's anchor check, which needs the 3-1/4 in. embedment, applies to it too | **later: build it if EHS accepts it** |
| Workbench: an existing lab bench | B0004 (B1) | $769 | a free bench at least 72 x 36 in. with a flat, level top, moved to the machine's place and anchored | $0 | 2-4 | 3 | Redo two checks done on the bought bench: the tilt, push and seismic anchoring (IEC 61010-1, ASCE 7; fixturing §1), and a tap test before the frame goes on | **option: only if such a bench is free; saves $769 now** |
| Workbench: a BYU frame under a bought maple top | B0004 (B1) | $769 | 80/20 or welded steel-tube frame under the same 72 x 36 x 1-3/4 in. maple top | $470-700 | 8-24 | 2 | Same as above: the anchoring checks move to the new frame | **no: saves at most $300 for 8-24 h** |
| Beam dump for the calorimetric power check | B0318 (L9) | $376 | copper cone dump, blackened (cupric oxide), with a water jacket on the chiller's dump branch, using L9's flowmeter and thermocouple tees | $140-230 | 8-14 | 3 | In effect yes. The LSO asked for written alignment and maintenance procedures, and the power check names the dump: a rated one comes with a data sheet, and a shop-built one needs his OK and a low-power test before 400 W | **keep the EKSMA; build the cone only if EKSMA can't give a ship date by Dec 22** |
| Illumination: LED, driver and filter | B0470 B0446 (MON2); B0469 (MON1) | $1,942 | two white power LEDs on stars, two LEDSupply BuckPuck 3021 constant-current drivers on the cabinet's 24 V, and a Thorlabs FGS900-A KG3 filter in front of the HQ camera, which keeps its own IR-cut filter | $153-193 | 2-4 | 1 | No | **later, with the layer camera: in place of the Thorlabs LED, driver and filter** |
| PicoScope and acoustic emission | B0451 (MON8); B0495 (MON5) | $3,808 | Waveshare ADS1256 AD/DA board on the Pi (24-bit, 30 kSPS): thermocouples, the O2 4-20 mA signals and the interlock drop timing | $35-60 | 4-8 | 1 | No. The interlock drop-timing check (tens of ms) runs fine at 30 kSPS | **optional now at about $35; the PicoScope stays on the later list for the fast signals** |
| Wall-mount box: the machine's sealed box (Class 1 enclosure and argon box) | B0093 (E1) | $694 | laser-cut and bent 304 sheet (SendCutSend), TIG-welded seams, gasketed door with hinges and quarter-turn latches | $250-400 | 10-20 | 4 | Yes, in practice. It is the Class 1 enclosure the issue keeps, and the LSO would review a shop-built one | **keep bought** |
| Wall-mount box: the control cabinet's enclosure | B0374 (C6) | $472 | 16 ga steel from SendCutSend, two bent halves riveted, a door on a piano hinge with a latch and gasket, bonded to ground | $180-300 | 6-10 | 2 | Not strictly. NFPA 79 asks for a closed, grounded enclosure, not a listed one, but a listed box answers the inspector's first question | **option: saves about $170-290 now for 6-10 h** |
| Rated safety items: flammables cabinet, Class D, NFPA 484 vacuum | B0501 (S21); B0518 (S3); B0519 (S19); B0526 (S20) | $5,259 | not BYU-built (Sterling's rule): shared where CB 154 has them | n/a | n/a | n/a | Yes: rated items are bought or shared | **already shared, except the Met-L-X pail** |

Building the glovebox, the cylinder stand and the lights later takes **$3,601-4,091 off the later list** for 17-34 hours of BYU labor, which doesn't count against the cap. Nothing on the now list changes. If the now list needs headroom (the vacuum check, say), the options are an existing bench ($769); the copper cone dump, if EKSMA can't ship ($146-236); the control cabinet's enclosure ($172-292).
<!-- END byu -->

## Later: what waits and when

<!-- BEGIN later -->
| decision | rows | cost later | when |
|---|---:|---:|---|
| L10w | 33 | $3,472 | if Facilities approves the tie-in and a later budget pays for it |
| B0176 | 1 | $3,025 | upgrade only: the screw piston carries both beds (about 294 N usable against the T3 bed's 61.8 N with two O-rings) |
| B0227 | 1 | $3,004 | upgrade (encoder, 104 mm/s) |
| MON8 | 1 | $2,999 | after first coupons |
| P1 | 1 | $2,730 | next budget (if EHS or the first loads call for a glovebox) |
| MON4 | 10 | $1,872 | after first coupons |
| MON2 | 4 | $1,428 | after first coupons |
| MON5 | 5 | $1,015 | after first coupons |
| C1 | 1 | $1,010 | only if the XY2-100 controller misses its Jan 12 bench gate: the refurbished OptiPlex 7060 (Reebelo, $414.99, read Dec 17 06:14 UTC) or CAEDM's PC at $0 with local admin and paused updates |
| MON1 | 7 | $819 | after first coupons |
| G8 | 1 | $791 | at commissioning, only if the box can't push the trace analyzer's sample |
| S23 | 1 | $670 | before the room O2 monitor's first scheduled bump test (within the first month) |
| MK-19 | 3 | $575 | after first coupons |
| G6 | 3 | $569 | after first coupons |
| G10b | 1 | $522 | if EHS wants the two cylinders on a stand rather than in S22's wall brackets |
| G2b | 6 | $480 | after the industrial hygienist's OK for a fourth cylinder on a manifold (issue 190's rule: two, not manifolded), or never with the recirculating loop (issue 426) |
| B0247 | 1 | $200 | the second cylinder with G2b, after the industrial hygienist clears a fourth cylinder on a manifold, or never with the recirculating loop (issue 426) |
| S28 | 1 | $250 | if EHS asks |
| MON6 | 4 | $236 | after first coupons |
| S27 | 2 | $211 | if EHS asks |
| MON1b | 2 | $176 | after first coupons |
| B0151 | 1 | $94 | only with the X-VSR20A (shallow modules only), redrawn for it |
| B0152 | 1 | $69 | only with the X-VSR20A (shallow modules only), redrawn for it |
| MON8b | 1 | $58 | after first coupons |
| C7 | 2 | $53 | after first coupons |
| MK-22 | 3 | $44 | after first coupons |
| B0154 | 1 | $16 | with MON5 (acoustic emission), after first coupons |
| MK-21 | 3 | $13 | after first coupons |
| MK-20 | 1 | $0 | after first coupons |
<!-- END later -->

Owned items with a check (bought only if the check fails): the Nilfisk vacuum ($3,190 if not), the Class D ($920),
the respirators and filters ($131) and the powder cabinet ($665).

## By sub-assembly

<!-- BEGIN areas -->
| sub-assembly | before | now | later |
|---|---:|---:|---:|
| Lab safety equipment | $12,386 | $3,619 | $3,861 |
| Monitoring | $11,312 | $666 | $10,647 |
| Control cabinet and wiring | $6,076 | $4,315 | $415 |
| Laser and beam path | $5,715 | $5,715 | $0 |
| Bed and piston drive | $5,563 | $2,217 | $3,204 |
| Beam dump and cooling water | $4,355 | $883 | $3,472 |
| Recoater | $3,343 | $339 | $3,004 |
| Gas panel and argon supply | $2,971 | $1,768 | $1,202 |
| Box enclosure | $2,382 | $2,382 | $0 |
| Bench and base frame | $1,711 | $942 | $0 |
| Gas nozzle and exhaust | $1,661 | $1,661 | $0 |
| Scan-head frame | $1,454 | $1,454 | $0 |
| Safety chain | $1,221 | $1,221 | $0 |
| Raw stock for made parts | $865 | $812 | $0 |
| Services | $800 | $0 | $0 |
| Build consumables | $398 | $398 | $0 |
| Added lines (substitutes) | $0 | $4,544 | $264 |
| **total** | **$62,213** | **$32,936** | **$26,069** |
<!-- END areas -->

## From PSC stock: the wire to pull

Sterling's follow-up (Dec 17, 05:48 UTC): the Project Support Center has spools. These rows stay in the BOM, marked
"from PSC stock", at $0:

<!-- BEGIN psc -->
| row | wire | length in the BOM | pull from PSC (with 20 % extra) |
|---|---|---:|---:|
| B0207 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), black (he | 10.3 m | 12.4 m |
| B0208 | Hook-up wire 16 AWG (1.3 mm2), stranded, 600 V, 105 C (UL 1015 / MTW), red (heat | 10.3 m | 12.4 m |
| B0415 | Hook-up wire 22 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), multicolor kit (cab | 10 m | 12.0 m |
| B0416 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 3 m | 3.6 m |
| B0417 | Hook-up wire 12 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), red (cabinet wiring | 3 m | 3.6 m |
| B0418 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), black (cabinet wiri | 6 m | 7.2 m |
| B0419 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), green/yellow (cabin | 4 m | 4.8 m |
| B0420 | Hook-up wire 14 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white (cabinet wiri | 5 m | 6.0 m |
| B0421 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), blue (cabinet wirin | 30 m | 36.0 m |
| B0422 | Hook-up wire 18 AWG, stranded, 600 V, 105 C (UL 1015 / MTW), white/blue (cabinet | 20 m | 24.0 m |
<!-- END psc -->

## Prices read on Dec 17

- **McMaster**, read live on Sterling's machine (05:46-05:48 UTC, BYU network): 21 rows in
  [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv). Two changed: the brass bushing B0241 ($9.00 estimated, $2.97
  read) and the CGA 022 adapter B0243 ($9.00, $7.94). The three sold by length keep their per-foot prices.
- **Digi-Key**, read live on Sterling's machine (05:55-06:00 UTC): 9 rows in
  [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv). The Weidmüller SSR (B0398) is $35.79 at quantity 1, against
  $15.84 in the BOM, so eight of them cost $160 more. Two interlock parts show long leads at Digi-Key with no stock
  figure: the Omron G9SE-201 safety relay (17 weeks) and the IDEC FB3W-413Z control box (27 weeks).
- **Digi-Key's API** (Sterling's follow-up, about 06:30 UTC; Digi-Key is the data source): 11 rows, now also in
  `digikey-2026-12-17.csv`. Every price matches the BOM's.
  - **The G9SE-201 has 215 in stock.** The 17 weeks is the maker's lead, so the relay stays on the Digi-Key order at
    $275.29.
  - **The FB3W-413Z has none** (27 weeks), so it comes from RS (below) or another in-stock 4-hole 22 mm box.
  - **The Omega CN708 limit controller has only 6** (12 weeks after that): order it in the first Digi-Key batch.
  - **The Raspberry Pi HQ camera has none** (26 weeks). It's in the deferred layer-camera set, so it doesn't hold up
    FT-1; find stock or a substitute when that set is bought.
- **Second pass, through the lab Pi rig** (06:08-06:14 UTC, [`reads-2026-12-17.csv`](reads-2026-12-17.csv)):
  - **Both interlock parts are in stock away from Digi-Key** (Findchips, which lists authorized distributors' stock).
    The G9SE-201: 30 at Onlinecomponents.com / Master Electronics ($217.00), 924 at Newark ($300.36), 12 at Heilind
    ($252.00) and 17 at RS ($280.80); since Digi-Key has 215, the plan keeps it there. The FB3W-413Z: 17 at RS,
    formerly Allied ($54.61), and none at Newark, Mouser, Sager or Master; the plan buys it from RS at $54.61. The
    distributors' own pages refused the rig, so confirm the count at checkout. Every listing calls the FB3W-413Z a 4-hole box, which fits the station's four
    operators (E-stop, key switch, RESET, EMISSION lamp). `bom-full` row B0426 said 3 holes; its text now says 4.
  - **The chiller:** $999 at Cloudray (above), against the $2,000 estimate.
  - **The piston and the PC:** StepperOnline, AutomationDirect and Reebelo confirmed their prices and stock.
  - **Blocked, not retried:** eBay answered with a 403 error page (Sterling's read of the used Zaber stands), and
    Amazon answered the second page with a notice that access by an unauthorized AI agent violates its Conditions of
    Use, so this pass read no more Amazon pages. Newark, RS and Onlinecomponents.com returned 403.
- **"Re-read pending":** a row from a vendor that blocks the runner (McMaster, Digi-Key, Mouser, Galco, Newark,
  Phoenix Contact, Wolf Automation) that none of these reads covered keeps its earlier price, and says so in
  `out/plan-rows.csv`, `parts.csv` and `bom-full.csv`. After the reads above, only one `now` row is left: Phoenix
  Contact's UM 72 module carrier (B0373, $20). Once PR 546 is merged, runs can read Digi-Key's API themselves;
  Mouser's key comes next.
- **Tax:** BYU's Utah sales-tax exemption covers ME Orders and purchase orders. Card and eBay buys are taxed here at
  Provo's 7.45 % (eBay collects Utah's tax); the summary also shows the total if tax were charged on everything.
- **Shipping:** counted where a page showed it (the laser's freight at the high end of OCO's $300-600, the scan head,
  the RTC4 card, the O₂ analyzer, the used Zaber). Elsewhere the listing's price stands.

## Files

| file | what |
|---|---|
| [`budget.py`](budget.py) | the plan: reads the order rows, applies the decisions and the added lines, writes `out/`, the tables here and the cap section of [`../shop/order-now.md`](../shop/order-now.md); `--check` exits 1 over $35,000; `--mark` writes the `phase`, `phase_when`, `phase_note` and `price_status` columns into `parts.csv` and `bom-full.csv` (rerun it after `bom_full.py` and `orders.py`) |
| [`decisions.csv`](decisions.csv) | one row a decision: key, action (later, lab, psc, qty, sub, trim), category, risk, when it's bought later, what it gives up, evidence |
| [`adds.csv`](adds.csv) | the 19 lines bought now in place of cut ones, with vendor, part number, price basis, read time and returns |
| [`t3.md`](t3.md), [`t3.py`](t3.py) | the T3 bed in the now build (Sterling's question of 07:52 UTC): three priced variants, every T3-only cost, the schedule and the order-now changes; `t3.py` computes them from PR 547's decisions and added lines, kept in [`merged/`](merged/), and writes [`out/t3-variants.json`](out/t3-variants.json) |
| [`mcmaster-2026-12-17.csv`](mcmaster-2026-12-17.csv), [`digikey-2026-12-17.csv`](digikey-2026-12-17.csv) | the Dec 17 live reads from Sterling's machine, and Digi-Key's API reads from his follow-up (Digi-Key is the data source) |
| [`byu-built.csv`](byu-built.csv) | the BYU-built options (Sterling's follow-up of 06:35 UTC): bought price, BYU-built parts and their basis, build hours, risk, whether a safety review needs the bought one, verdict |
| [`reads-2026-12-17.csv`](reads-2026-12-17.csv) | this run's second pass through the lab Pi rig: in-stock distributors, the chiller, the piston parts, and the pages that refused |
| [`out/plan-rows.csv`](out/plan-rows.csv) | every order row and added line with its phase (now, later, dropped), source, cost now and later, and price status |
| [`out/cuts.csv`](out/cuts.csv) | every decision with dollars saved, risk and dollars per unit of risk |
| [`out/later.csv`](out/later.csv) | what waits, with when |
| [`out/order-now-cap.csv`](out/order-now-cap.csv) | each row of the order list with its status under the cap |
| [`out/summary.json`](out/summary.json) | the totals |

The cap is also checked in [`../bom-full/check.py`](../bom-full/check.py), which fails if the `now` total is over
$35,000 and reports the `later` total and BYU's own shop time apart (bought services, such as an outside shop's EDM,
count as hardware).
