# Since the video: what the 11 child PRs have found so far

A snapshot taken 2026-12-17 at about 07:10 UTC, for anyone watching
[the video](https://www.youtube.com/watch?v=R2FNKfitGIg) or answering its questions. The video (v2) reflects the
study as merged in [PR 471](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/471), at `920f77c4`. The 11
children started from it at 03:57 UTC the same day, one per drafted ping (issues 512–516 and 518–523), and none of
their work is in the video.

**Read every number below as the child's, not the study's.** All 11 are draft PRs that haven't been reviewed or
merged. Most of their first attempts stopped early when their seats ran out of usage, and retries are running, so
these numbers will move. Each row says whether the child calls its number a model result, an
estimate or a cited source. Each source links the child's file or comment at the commit read, so the row still
says what it said when it was read. [`stale.py --prs`](stale.py) found that none of the 141 quotes behind the
video's numbers changed in the study's top-level files on any child branch. Everything here is in the children's
own folders and progress comments.

## Five things to know before answering Q1–Q7

1. **The rack variant's fiber bend may not be enough** (PR 534; bears on 2:42 and decision 10). The video says the
   rack variant fixes the fiber bend "with a 200 mm bend". The laser maker's user guide asks for at least 300 mm
   while the laser runs and 200 mm when it is off. One item in the current guide says *diameter*, but its caution
   box and the older guides say *radius*. The child designs to a 300 mm radius. The baseline's 150 mm bend (67 mm
   with the real connectors, as the video says) and the rack variant's 200 mm bend both fail that. It plans a route
   up a steel chase outside the frame and expects the hood top to stay at about 2,143 mm, so the 2.0 m target is
   still missed. Its checks haven't been re-run yet.
2. **The real head is about 200 mm taller than the CAD's** (PR 531; bears on 2:42). The one orderable 4-jet-class
   head the child found with a dimensioned drawing measures 619 mm from the QBH receiver to the nozzle tip,
   against the model's 420 mm envelope (cited maker drawing). That raises the fiber loop and breaks the bellows
   seat as modeled. The child also draws a 0–6° tilt mount and the return-photodiode boss, and puts the real head
   into the assembly model on its branch. So "neither designed in yet" (4:00) no longer holds there, though its
   checks haven't run yet.
3. **The laser's real power draw, and more routes to price** (PRs 526, 528, 538; bear on 0:59 and Q3). The study
   hadn't read the BOM laser's wall draw. Going by its 1.5 kW sibling, it said a 40 A circuit would need the
   heater managed. The children read the maker's user guides: up to 3.5–4.0 kW (cited source). With every load at
   its maximum, that is 33.1–35.6 A against the 40 A circuit's 32 A continuous rating (PR 526, model), so the
   study's caveat holds. PR 528 suggests asking Facilities for 60 A instead of 40 A, at about the same expected cost
   (about $4,500, estimate). It also finds the atomizer's transformer is already 45 kVA by its nameplate, though the
   drawings show 30 kVA, and its 40 A fuses leave only 6.4 A for the DED while the atomizer runs. And it suggests
   asking first about a 30 A three-phase twist-lock already in the room. A 1 kW laser drawing no more than about
   3.2 kW from the wall (so not the BOM's) could use it for about $1,500 (estimate). PR 526 notes that the BOM
   laser's maker, Wuhan Raycus, has been on the US Commerce Department's Entity List since 2021-07-12
   ([cited listing](https://opensanctions.org/entities/trade-csl-ffca79a12fc04ee112f3098fbfd2a1b7528a23a8fe66d04f768a9171/)),
   which, it says, blocks sending the laser back for repair without a license. Its pick instead is a 1.5 kW laser
   from another maker on a new 50 A circuit: about $6,500 expected for the laser, the circuit and a buck-boost
   transformer together ($4,000–16,000; its estimates). Like the study's laser, it has no back-reflection rating
   from its maker. Q3 is still the right question, and Facilities' answer (ping 1) now has more routes to price.
4. **The head tilt against back reflection isn't settled** (PR 533, preliminary model; bears on 4:00 and Q6). For
   CuDED-1's 50 µm fiber at 1 kW, a flat polished copper plate square to the beam returns only 1.9 W into the core,
   but 810 W lands on the fiber's end cap and ferrule. A 3° tilt takes that return off the fiber (0.06 W into the
   core) but onto the head's wall under the focus lens (860 W). The harder case is a smooth domed pool, which can act
   as a cat's eye. In the child's idealized worst-case shapes, 810–850 W goes into the core at 0°, still 500–640 W
   at 3°, 2.3–18 W at 6° (with 118–560 W into the cladding), and 0.2–1.2 W at 10°. A tilt of 10° or more defeats
   every shape it tried. Realistic bead shapes are still running, so this doesn't yet overturn the study's 3–6°,
   but it is why Q6's answers matter.
5. **The trial is a first-quarter job, and its powder is short** (PR 537; bears on 5:52 and Q5). The requests go
   out in the first week of January 2027. Utah follows in late January or early February and Mines in mid-February,
   with results and decisions by late March (estimates). No maker was found that stocks gas-atomized CuNi 90/10; 70/30 is
   stocked. The lab holds about 0.70 kg of 45–150 µm bronze powder (model), and a full 2 kg fill at Mines would
   need three more atomizer runs. EHS has to approve nickel-bearing powders by about January 22. The pure-copper
   TIG walls run at Mines only if its cobot has TIG and a cold-wire feeder (unconfirmed), and at BYU otherwise.

## Child by child

| Child | Video says (time) | Child found | Effect | Source |
|---|---|---|---|---|
| [PR 534](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/534), laser and fiber ([515](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/515)) | rack variant: "a 200 mm bend" (2:42) | At least 300 mm while running (cited user guide; see item 1). It is redesigning the fiber route; no re-run checks yet. | changes | [`LASER_FIBER.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/86c1f717edd4e62d417d554c0b117f03d8a086c0/custom-ded/cad/LASER_FIBER.md), [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/515#issuecomment-7795581788) |
| [PR 531](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/531), coaxial head ([516](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/516)) | "a coaxial powder head with four jets" (1:23); tilt and photodiode "neither designed in yet" (4:00) | The real head is 619 mm long, about 200 mm over the envelope (cited drawing). A tilt mount (0, 3, 4.5 and 6°, about the powder focus) and a photodiode boss are now modeled, and the real head is in its assembly model. No checks yet. | changes | [`coaxial_head.py`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/96bf6a804c56d34f959d2eb3b2f0cbe5567e6132/custom-ded/cad/coaxial_head.py), [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/516#issuecomment-7795501003) |
| [PR 525](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/525), feeders and gas ([518](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/518)) | "Two disc feeders sit on a shelf at the side; a third, lab-built feeder ... isn't drawn yet" (1:50) | Published cabinet feeders are 0.95–1.73 m tall, so both now stand on the floor at the right side. The footprint becomes X 0–1,560 by Y −340 to 1,066 mm (model). The lab-built weighing feeder is drawn; its heel is 0.05 g plus a 1.4–1.6 g tail (model), against the feedstock study's 30 g a hopper and PR 526's 8 g for the same design (both estimates). | changes (layout) | [`feeders-gas.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9a1691a098075269bcccb42b1016e038be759b21/custom-ded/cad/out/feeders-gas.md), [README](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9a1691a098075269bcccb42b1016e038be759b21/custom-ded/cad/feeders-gas/README.md) |
| [PR 536](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/536), motion, bed and heater ([519](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/519)) | "a 300 × 300 mm ball-screw table ... a heater that reaches 400 °C" (1:23) | No results yet. It leans toward another bought module for the axes, because the modeled module's maker offers no NEMA 23 motor on it and its drawing sits behind a login. | none yet | [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/519#issuecomment-7795277617) |
| [PR 529](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/529), enclosure ([520](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/520)) | "a steel box of 0.38 m³ ... the Class 1 laser enclosure and the argon chamber" (1:23) | It is modeling the door, window and glove ports from makers' parts, with no change to the box so far, and re-routing the exhaust, whose port has no room for a fitting. The real window frame and 550 mm door put the glove-port centers at 1,032 mm, about 140 mm below the roughly 1,170 mm that glovebox guides suggest (its calculation). | new (reach, exhaust) | [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/520#issuecomment-7795314044) |
| [PR 538](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/538), lower bay ([521](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/521)) | "The lower bay holds the laser, the controls and the cooling" (1:50); the circuit (0:59) | With no fan, the closed bay reaches about 47 °C while depositing and 62 °C at full load in a 26 °C room. That is over the laser's 40 °C ambient limit; a 238 m³/h fan holds the bay within 6 K of the room (estimate). The laser's 4.0 kW draw is in item 3. | new | [`heat.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/d043f8d4432f2f60430bc6b379c4475bb6fa001e/custom-ded/cad/out/lower-bay/heat.md), [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/521#issuecomment-7794564391) |
| [PR 528](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/528), CB 154 power ([512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512)) | "a new 208 V, 40 A circuit, or an interlocked panel on the atomizer's transformer" (0:59); Q3 (6:57) | Item 3. Sharing the atomizer's receptacle, never both at once, is about $600 for Facilities, a double-throw switch about $7,000 and key-interlocked breakers about $15,500. Running both machines at once on the 45 kVA transformer is about $16,000 and 4–12 weeks, and carries up to 1,200–1,600 W of laser depending on its class (all estimates). The only two-pole circuit on the drawings (1PA-3,5) is spoken for by the LPBF, and at its likely 20 A it would carry a 300 W laser at most. Its draft LSO numbers ask for eyewear and windows rated through at least 1,090 nm, or the laser's spectrum measured. | changes (options and prices for Q3) | [`day0/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/dd996bd468c79d156ad35ff7ce07894bd3e870aa/custom-ded/day0/README.md), [`lso-numbers.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/dd996bd468c79d156ad35ff7ce07894bd3e870aa/custom-ded/day0/lso-numbers.md) |
| [PR 537](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/537), Mines and Utah trial ([513](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/513)) | "this month ... run a trial at Mines and Utah" (5:52); "1 kW covers the walls" (3:28) | Item 5. Spread over the published-IR band, the study's melt-pool model gives these results. At 1 kW, walls succeed in every case, pads on a 400 °C plate in 48–80 % of it, and cold pads in 0–24 %. At 1.5 kW, 400 °C pads succeed in every case. So the trial mostly decides between "1 kW and a heater" and "1.5 kW" (model). | refines | [`trials/README.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/affb05335ff1dd164fe1620bd22d497aacec8507/custom-ded/trials/README.md), [`schedule.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/affb05335ff1dd164fe1620bd22d497aacec8507/custom-ded/trials/schedule.md) |
| [PR 533](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/533), back reflection ([514](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/514)) | "810–970 W back toward a wider fiber than CuDED-1 uses"; "a 3–6° head tilt" (4:00) | Item 4: the first run for CuDED-1's own 50 µm fiber, a preliminary model with idealized pool shapes. Nothing yet on the 70–118 m hazard distance or fume capture. | refines (tilt) | [comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/514#issuecomment-7795593881) |
| [PR 526](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/526), subsystem Pareto studies ([522](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/522)) | "$73,500" (3:06); five feeders, "two more cost about $6,500" (4:59) | First-pass picks, all marked "partly confirmed". **Heat source:** item 3. **Feeders:** disc feeders bottom out at 1 g/min, but the solute masters need 0.03–2.7 g/min. So it buys one and builds four weighing feeders: 100 % of the box, about $8,000 expected, five channels about 12 weeks after the order (model and estimates). **Controls:** the interlock chain as designed reaches only PL c with no guard locking, so the safety kit must change (about $9,000 expected). **Monitoring:** the fast track's plain open loop loses the standoff in 46 % of 40-layer model walls. A free self-stabilizing setup cuts that to 3 %, and a filtered camera on the Z carriage holds it within 0.95 mm over 80 layers, for about $405 (model). **Motion:** the modules list at about $766 each, not the $300–350 estimated. Its re-run baseline still gives $73,500 and 22.3 weeks. | refines | [heat source](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/heat-source/pick.json), [feeders](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/feeders/pick.json), [controls](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/controls/pick.json), [monitoring](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/monitoring/pick.json), [motion](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/motion/pick.json), [re-run](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/338a55ffdd988b8481bb7fa75a7659882ccf6170/custom-ded/pareto/subsystems/rerun/out/rerun.md) |
| [PR 532](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/532), fast-track build ([523](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/523)) | the 800 W pick, "about $68,000 and 21.3 weeks" (5:16) | Its draft order list for that pick comes to about $62,500, against $63,500 in the model for the same lines (estimates and live reads, before freight, duty and tax). It covers the parts to order, not all of the video's $68,000. The build ends at week 14.1 after the order (model 14.3). Commissioning is about 92 h, or 4.6 weeks at 20 h a week (model 4), so the first single tracks come about week 21.7 (model 21.3). That pick's parts as ordered draw 5,355 W, which fits a new 40 A circuit but not 1PA-3,5. | refines | [`order.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a83082d76cd455b72742e5a80286225e423c3761/custom-ded/fast-track/build/order.md), [`build-sequence.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a83082d76cd455b72742e5a80286225e423c3761/custom-ded/fast-track/build/build-sequence.md), [`circuit.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/a83082d76cd455b72742e5a80286225e423c3761/custom-ded/fast-track/build/circuit.md) |

**"34 of 75 BOM lines are estimates" (0:59) still stands.** PR 525's BOM totals say 50 estimates (54 on `main`),
but they count the pre-audit `bom.csv`. The video's 34 is the count after the price audit
([`design/audit/totals-audited.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/920f77c410b8/custom-ded/design/audit/totals-audited.md):
"After: ... 34 estimates"), so the two aren't in conflict.

## By question

What the children's work so far means for each question at the end of the video (Q1–Q7, from 6:41). It doesn't
answer them: that's for the PIs and students.

| Q | What's new since the video | Children |
|---|---|---|
| Q1, LPBF first? | Nothing here changes the order. The fast-track build plan puts the 800 W pick's first single tracks at about week 21.7 after the order (model 21.3), so the DED's first wall is still 22 weeks or more away. | 532 |
| Q2, pure copper? | Nothing changes the study's answer. The trial plan includes a day of TIG with 99.99 % copper wire in an argon tent, at Mines if its cobot has TIG and a cold-wire feeder, or at BYU, so pure copper walls get tried before anything is bought for the DED. | 537 |
| Q3, which circuit? | More routes to price: 60 A for about the cost of 40 A; a 30 A three-phase twist-lock already in the room, if it's free; sharing the atomizer's receptacle (never both at once) for about $600; both machines at once on the 45 kVA transformer for about $16,000 (all estimates). The BOM's laser draws 3.5–4.0 kW by its maker's guides, so on a 40 A circuit the heater must be managed, as the study expected. | 526, 528, 538 |
| Q4, five feeders? | The feeder study's pick is one bought disc feeder and four lab-built weighing feeders: the whole box, about $8,000, about 12 weeks (model and estimates). PR 525's powder mixer takes up to five feeders, and its gas panel has room for two more flow controllers. | 525, 526 |
| Q5, what the trial settles first | The trial plan says it mostly decides between 1 kW with a heater and 1.5 kW (model). It runs from January to March 2027, and its bronze powder is short. | 537 |
| Q6, back reflection | In a preliminary model, 3° takes a flat plate's return off the fiber, but idealized domed pools still send 500–640 W into the core at 3° and up to 18 W at 6°. 10° or more defeats every shape tried; realistic beads are still running. The head child's tilt mount stops at 6°, so those two children need to agree on an angle. | 531, 533 |
| Q7, which subsystem? | All six CAD children are still drafts, and each has its own issue (515, 516, 518–521) to follow. | 525, 529, 531, 534, 536, 538 |

## Between the children

Places where two children now disagree, or where one child's finding changes another's input. Each pair needs to
settle on one answer before its work merges, or the merged design will mix them.

| What | One child | The other |
|---|---|---|
| Head tilt | PR 531's tilt mount has index holes at 0, 3, 4.5 and 6°, and stops at 6°. Its plan says it will check PR 533 for an angle. | PR 533's preliminary model needs 10° or more to defeat every idealized pool shape it tried. |
| Hood height and fiber loop | PR 534 expects the hood top to stay at about 2,143 mm with a 300 mm loop. Its branch still has the model's 420 mm head. | PR 531's real head is about 200 mm taller than that head, which raises the QBH plug and the loop. |
| The fiber's way into the hood | PR 534 routes the fiber through a new slot in the hood's left wall, instead of the roof and floor grommets. | The slot has to keep the box light-tight for Class 1 and hold the argon purge (PR 529's door, window and exhaust work, and the LSO's review). |
| Which laser | PRs 534 and 538 size the laser box, cooling and bay heat for the BOM's Raycus RFL-C1000. | PR 526's pick is a 1.5 kW laser from another maker. It draws 4.5 kW and needs 3.5 kW of cooling at 15 L/min or more. |
| Feeders | PR 525 draws the study's three feeders: two bought and one lab-built. Its weighing feeder's heel is 0.05 g plus a tail (model). | PR 526's pick is one bought and four lab-built feeders, with an 8 g heel (estimate). |
| Circuit size | PR 528 suggests 60 A. PR 532 builds the 800 W pick on 40 A. | PR 526's pick needs 50 A. Ping 1's Facilities request should name one size, or ask for a price on each. |

## For a v3

When the children merge, redo these scenes, then point `factcheck.py` at the new commit:

| Scene (v2 time) | What to revisit | Children |
|---|---|---|
| The DED is not ready (0:59) | the circuit (40 A or 60 A, the 4.0 kW draw, the twist-lock); the weeks, if the build and commissioning plans shift them | 526, 528, 532, 538 |
| Lower bay, feeders and fiber (1:50) | feeders on the floor; the weighing feeder drawn; a lower-bay fan | 525, 538 |
| The CAD, and the suggested rack variant (2:42) | the bend rule (300 mm while running), the external fiber chase, the taller head, the heights | 531, 534 |
| What it costs (3:06) | the subsystem picks and the new BOM rows | 525, 526, 532 |
| Safety shapes the machine (4:00), Q6 (7:28) | the tilt angle; the tilt mount and photodiode now modeled; the LSO numbers | 528, 531, 533 |
| Five feeders reach the whole box (4:59) | buy one and build four, at about $8,000 | 526 |
| Do now, with no regrets (5:52), Q5 (7:19) | the trial's dates, powder and EHS gates; "this month" applies to sending the requests | 537 |
| Seven questions (6:57), Q3 | the routes and prices Facilities will be asked about | 528 |

## How this was made

Two read-only sub-agents read each child's PR, issue thread and files at the heads above, against the video's
[`transcript.md`](transcript.md). Every number kept here was then checked by hand against the linked file or
comment, and one that the file didn't support was dropped (a first-single-track week of 22–23; the file says 21.7).
An independent reviewer then checked about 95 numbers and claims against their sources. Its 13 notes were checked
in turn, and the ones that held are fixed here; most were places where the first draft read more into a child's
work than the child says.
Prices over $1,000 are rounded to the nearest $500. To refresh it before a v3, re-read the children at their new
heads, and run `python3 stale.py --prs`.
