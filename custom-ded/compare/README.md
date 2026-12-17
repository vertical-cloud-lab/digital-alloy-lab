# Copper DED or the aluminum LPBF first? (issue 469)

For [issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469), 2026-12-16. This folder sets the
custom copper directed-energy-deposition machine designed in this study (CuDED-1, [`../design/`](../design/), and the
fast track's powder pick, [`../fast-track/`](../fast-track/)) against the custom aluminum desktop LPBF
([PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266) and its fast track,
[PR 294][p294]), and runs a small campaign twin: a simulated year of alloy screening in CB 154 for each machine
and for both.

**Status: nothing here has been bought, built, quoted by a person, or reviewed by BYU's Laser Safety Officer (LSO),
EHS or the Fire Marshal.** Every number links to its source, comes from a model in this repo ([`twin.py`](twin.py) or
the two studies' scripts), or is labeled "estimate". Prices over $1,000 are rounded to the nearest $500 in prose. The
other folders of this study were still being written while this one was; numbers from them were read between 21:50 UTC
on 2026-12-16 and 00:04 UTC on 2026-12-17 (section 8).

| File | What it is |
|---|---|
| [`README.md`](README.md) | this note |
| [`compare.csv`](compare.csv) | the comparison table, one row per criterion, with the basis of every cell |
| [`twin.py`](twin.py) | the campaign twin (Monte Carlo, fixed seeds); every input sits next to its source or the label estimate |
| [`out/twin_summary.md`](out/twin_summary.md), [`out/twin_summary.csv`](out/twin_summary.csv) | the twin's table, 16 scenarios |
| [`out/reliability_check.md`](out/reliability_check.md) | PR 294's downtime model re-sampled, and the DED's version of it |
| [`out/twin_daily_median.csv`](out/twin_daily_median.csv) | the cumulative curves behind the figure |
| [`img/twin.png`](img/twin.png) | the figure |

## 1. Answer first

**Build the aluminum LPBF first and the copper DED second, and start the DED's slow, shared steps now rather than
after the LPBF is running.** The LPBF is ready to order and fits the room as it is: PR 294's pick makes its first
tensile bars about 7 working weeks after the order (4.7-15.1) for about $75,500 all-in ($60,500-92,000), runs on an
existing circuit (1PA-3,5, if Facilities confirms it is free), has EHS approval for the aluminum work, and is what the
PI chose to build first ([decisions][dec], items 1 and 5). The DED is a one-day design: the fast track's cheapest
powder-fed pick makes its first dense wall about 21 weeks after the order (13.8-38.0) for about $68,000
($37,500-148,000), CuDED-1 as designed costs about $59,500 expected with facility work after its price audit ($27,000-184,500; $73,500 on
the LPBF's all-in basis in the fast track's model), and
either needs new power: a 208 V 40 A circuit, a bigger transformer, or a panel on the atomizer's transformer
interlocked with it. The LPBF also fills the bigger gap: the lab has no working LPBF today (Utah's Aconity is down and
BYU's M2 is broken, [200 W study][p200w]), while it already uses copper DED time at Utah and Mines, which is how the
submitted ONR YIP plans its DED work. The twin, though, says the DED is by far the better discovery machine: with the
same 40 hours a week of people it screens about 540 compositions a year to the LPBF's 33, at about $53 against $769 of
consumables and 3.5 against 28 people-hours a composition, because every LPBF composition needs its own successful
aluminum atomizer run while one copper run (about 1 kg) feeds about 15 DED pads (10-20). So ask Facilities now for one new 208 V 40 A
two-pole circuit (and the price of an interlocked panel on the atomizer's transformer), keep proving copper lots on the atomizer, and start building the DED
when the LPBF prints its first bars or the ONR YIP is funded, whichever comes first. Built in that order the two share
the atomizer, argon and O₂ monitoring, eyewear, glovebox, robots, controls patterns, the LSO program and the people;
the atomizer becomes their common bottleneck, so the LPBF needs a second powder route (blended feed lifts it to about
160 compositions a year in the twin) before the DED arrives.

## 2. The comparison

Each cell's basis is in [`compare.csv`](compare.csv). "Twin" means [`twin.py`](twin.py), 400 simulated years, medians
with P10-P90.

| | Al LPBF (PR 294's pick, FT-1 class) | Cu DED (CuDED-1, this study) | Favors |
|---|---|---|---|
| **Machine** | used IPG 400 W single-mode 1070 nm fiber laser, galvo, argon purge box ([pareto][p294pareto]) | 1 kW 1080 nm fiber laser, coaxial 4-jet head, two disc feeders and a small-lot feeder, 300 x 300 x 200 mm gantry in a 0.38 m³ steel argon chamber, 400 °C plate heater ([architecture](../design/architecture.md)); the fast track's cheapest powder-fed pick uses an 800 W air-cooled laser, two Chinese disc feeders and a 400 °C plate ([fast track](../fast-track/README.md)) | |
| **Capital cost**, low / expected / high | $60,500 / $75,500 / $92,000 all-in, $85,000 expected with CB 154 facility work ([pareto][p294pareto]); FT-1 alone $48,500-78,000 ([summary][p294ftsum]) | CuDED-1, machine with 10 % contingency: $26,000 / $53,000 / $171,500, with facility work $28,000 / $58,500 / $184,500 ([BOM totals](../design/out/bom-totals.md), 54 of 75 lines estimates); after the design's live-price audit of 20 lines (not yet applied to the BOM) $25,000 / $54,500 / $171,500, with facility work $27,000 / $59,500 / $184,500, with about $4,000 of duty on the Chinese parts not yet carried (estimate) ([audit](../design/audit/README.md)); CuDED-1 in the fast track's model $41,500 / $73,500 / $153,500, which prices the Class 1 laser kit and the facility work and approvals higher (both estimates); the fast track's cheapest powder-fed pick (800 W) $37,500 / $68,000 / $148,000, with the laser's price an estimate ([fast track](../fast-track/README.md)) | DED on the expected cost; LPBF on certainty |
| **Time to first part** | first sub-size E8 bars 6.7 working weeks from the order (4.7-15.1) ([pareto][p294pareto]) | the fast track's cheapest powder-fed pick: first dense wall 21.3 weeks (13.8-38.0) with one student at 20 h a week, 15.0 with two students; CuDED-1 22.3 (14.7-39.5) ([fast track](../fast-track/README.md)) | LPBF, 2-3 times sooner |
| **Build labor** | FT-1's made pieces take 81-164 shop hours, 44-90 more for FT-1T3; the Pareto pick outsources the machining and assembles with two people ([fast track][p294ft], [pareto][p294pareto]) | 266 build hours for the fast track's powder-fed pick and 286 for CuDED-1, at 20 h a week of one student ([fast track](../fast-track/README.md)); labor is not costed in CuDED-1's BOM | LPBF |
| **Density** | FLAIME's density-cube gate is 99.5 % ([project page](../../docs/index.html)); not yet shown on FT-1 | 99.5 % expected for Cu-alloy walls from the published record ([fast track](../fast-track/README.md)) | tie |
| **Resolution, surface** | 30 µm layers (10 mm in 333 layers, [summary][p294ftsum]); LPBF surface, Ra about 5-15 µm (estimate) | bead about 1-2 mm wide; surface needs machining (estimate) | LPBF |
| **Size** | Ø40 coupons 10 mm tall; T3 plate 112 x 51 mm with three 104 x 13 mm blanks for sub-size E8 bars ([fast track][p294ft]) | 300 x 300 x 200 mm travel; 15 x 15 x 8 mm pads, walls, repair coupons ([architecture](../design/architecture.md), [throughput](../lab-fit/library_throughput_out.md)) | DED |
| **Discovery throughput** per kg, per day | about 2 compositions per kg of charge, one atomizer lot and one bed each; 1-2 a day ([throughput](../lab-fit/library_throughput_out.md)) | pads: 15 compositions per kg of charge (10-20), or 24 per kg of powder (16-31), 32 a day (21-40) ([throughput](../lab-fit/library_throughput_out.md)) | DED |
| **40-composition campaign** | 20 kg of charge, 20-40 days of printing ([throughput](../lab-fit/library_throughput_out.md)); twin: done within a year in only 29 % of simulated years | 1.6 kg, 1.3 machine-days ([throughput](../lab-fit/library_throughput_out.md)); twin: 23 working days (20-30) with characterization | DED |
| **Compositions a year** (twin, 40 h a week of people) | 33 (17-50) | 539 (428-602) | DED, about 16x |
| **Consumables, argon and powder a composition** (twin) | $769 ($526-1,340), of which argon $372 | $53 ($44-66), of which argon $21 | DED |
| **People-hours a composition** (twin) | 28.4 (20.7-48.5); 68 % of the hours are atomizer runs | 3.5 (3.2-3.8); 77 % of the hours are characterization | DED |
| **Feedstock: within the atomizer's 1300 °C** | Al alloys melt far below it ([200 W study][p200w]) | 55 % of the Cu-Ni-Al-Fe-Mn box has 150 °C of margin or more; NAB yes (240-246 °C), C70600 probably (150 °C, untested), C71500 no (60 °C), GRCop no ([feedstock](../lab-fit/feedstock.md)) | LPBF |
| **Feedstock: size-window yield** | 15-63 µm: 4-47 g (if the lab's runs behave like the JHU alloys) or 90-210 g (slow-pour case) from a 300 g charge; none of the lab's five post-training Al runs made a weighed amount ([200 W study][p200w]) | 45-150 µm takes 69 % of the lab's C63000 powder, 3.0x the 23 % in 15-63 µm; 519-632 g per kg charged; 2 of the 5 C63000 runs made powder ([feedstock](../lab-fit/feedstock.md)) | DED |
| **Funding fit** (section 6) | DOE Genesis (FLAIME, submitted 2026-04-28; FY27 competition forecast); NRL BAA for new Al alloys (white papers by 2026-12-30); NSF MRI (2027-01-29), which the leads file pitched for the instrumented LPBF | ONR YIP FY27 copper/DED (submitted 2026-10-30, decision pending); Navy ManTech special BAA (to 2027-07-16); America Makes DED qualification artifact (forecast March 2027); DLA strategic-materials BAA (Be substitutes, to 2028-05-01) | both; more Navy money in reach of the DED |
| **Safety: laser** | 400 W CW, a Class 4 source (above 0.5 W, ANSI Z136.1), in a closed interlocked box (Class 1); safety kit $7,500-11,500 ([fast track][p294ft]) | 1-1.5 kW IR, Class 4 source; a Class 1 steel box is mandatory, since the direct beam and its mirror off copper stay above the eye limit for 70-118 m in a room about 8 x 10 m; controls $21,000-83,500 with facility and approval ([safety](../safety/README.md)) | LPBF |
| **Safety: back reflection** | polished Al returns 309-357 W of 400 W square to the beam, removed by a 30 mm offset; the melt pool sends up to 29 W into the core when scanned outward ([back reflection][p294br]) | polished Cu reflects 0.973 at 1070 nm: about 810 W onto a 400 µm fiber core at 1 kW with 3 mm defocus, 225 W at 1° tilt; needs 3-6° tilt and a return photodiode ([safety](../safety/README.md)) | LPBF |
| **Safety: fume, powder** | 15-63 µm Al powder is combustible: glovebox, bonded parts, Class D; no nickel; EHS approved the aluminum work ([decisions][dec] item 5) | nickel fume (NIOSH REL 0.015 mg/m³) needs 99.6-99.9 % capture for CuNi 70/30: sealed chamber, HEPA, duct out; coarser powder ([safety](../safety/README.md)) | LPBF |
| **Safety: argon** | about 3.1-4.5 std m³ per Ø40 build with its purge; about 15 per T3 build ([summary][p294ftsum]) | 25 L/min while depositing, about one size-300 cylinder per 4 h build day, about 10 a month ([gas budget](../design/out/gas-budget.md)); one cylinder released leaves 20.0 % O₂ in CB 154, a 180 L liquid cylinder 12.3 % ([safety](../safety/README.md)) | LPBF |
| **Room: footprint** | bench-top, on a 72 x 36 in. bench, 614 lb loaded ([fixturing][p294fix]) | 1320 x 871 mm, 2142 mm tall, about 625 kg (estimate); the door swings 800 mm; the welded frame is 850 mm at its narrowest, and CB 154's door widths are not recorded ([CAD checks](../cad/out/checks.md)) | LPBF |
| **Room: power** | laser on a 208/240 V 15 A two-pole circuit: plan C re-uses 1PA-3,5, no new circuit ([CB 154][p294cb154], [pareto][p294pareto]) | 1PA-3,5 carries only a 300-400 W laser; 1 kW needs a new 208 V 40 A two-pole circuit (about $2,500, estimate), a panel on the atomizer's transformer interlocked with the atomizer (up to 2.5 kW), or the 45 kVA transformer (1.9 kW with the 80 % rule) ([power budget](../design/out/power-budget.md)); the fast track's powder-fed pick needs the new circuit (2.7 kW for its laser plus 2.7 kW for the rest, [fast track](../fast-track/README.md)); PR 294 asks for 1PA-3,5 for its own laser, so if both are built the DED needs the new circuit or the panel regardless | LPBF |
| **Room: chilled water** | about 3 L/min of 7 °C water at full load, through a closed loop ([cooling][p294cool]) | 3.8 L/min design, 2.0 L/min typical, about 13 % of the atomizer's flow ([architecture](../design/architecture.md)) | tie; the building's spare capacity is unknown for both |
| **Room: exhaust, gas** | building exhaust close by; cylinders on the existing racks ([CB 154][p294cb154]) | HEPA exhaust ducted to the building exhaust (about $1,500, estimate); a two-cylinder argon manifold ([BOM](../design/bom.csv) F03, G08) | LPBF |
| **Shared if both are built** | atomizer; argon supply, manifold and O₂ monitor; Class D, lit sign, 1070 nm eyewear (OD at 1,080 nm for the LSO to confirm); chilled-water tie-in at the atomizer's branch; glovebox and combustible-dust vacuum; UR12e on MiR250 for powder moves ([decisions][dec] item 17); safety-relay and controls patterns; the LSO program; people and the characterization bench | about $4,500 ($2,500-9,000) of the DED's BOM is already bought if the LPBF comes first (lines S05, S07, S08, S09, G08, P08, F01 of the [BOM](../design/bom.csv)); lasers, optics, motion and powder delivery are not shared; the atomizer becomes the bottleneck (twin, section 3) | both |
| **Availability, first year** | 59 % (49-68 %) as designed, 84 % (77-91 %) with $9,500-24,000 of changes ([reliability][p294rel]) | 54 % (42-65 %) as designed, 82 % (76-89 %) with the same changes (twin: FT-1's causes with estimated multipliers, [reliability check](out/reliability_check.md)) | tie |
| **Risk** | used laser chain with no spares; Al powder from the atomizer not yet shown; the gantry rings at 33.7 Hz on the bench against 60 Hz wanted ([reliability][p294rel], [200 W study][p200w], [fixturing][p294fix]) | one-day design, 34 of 75 BOM lines still estimates after the price audit (54 before); risk score 0.36 ([fast track](../fast-track/README.md)); IR back reflection; feeders from overseas sellers; new circuit or an interlocked panel; LSO review and field evaluation | LPBF |
| **What it does for the science** | the lab's only LPBF; the route FLAIME proposes for aluminum: tracks, cubes, sub-size E8 bars in the process the alloys are meant for ([project page](../../docs/index.html)) | the route the ONR YIP proposes for Cu-Ni-Al-Fe-Mn; with five feeders it reaches the whole design box, which a 4-feeder machine like Mines' X2 can't (40 % at best) ([alloy discovery](../lab-fit/alloy-discovery.md)); graded walls and repair coupons | both; each serves one alloy family and neither prints the other's |

**Feeders.** The twin's DED numbers assume the five-feeder set that reaches the whole box (Cu, Monel 400, Al-50Cu, Fe
and Cu-30Mn, [alloy discovery](../lab-fit/alloy-discovery.md)). CuDED-1 as designed has three feeders; two more disc
feeders cost about $5,000 at the BOM's $2,500 estimate each, plus a fifth splitter inlet, carrier mass-flow
controller and feeder channel, since the design stops at four (about $6,500 for the two at the listing price
found in the design's price audit, [audit](../design/audit/README.md)); with three feeders the reachable share of the
box is 3-5 % (same file, section 4). The count of compositions is the same; their spread is not.

## 3. The campaign twin

[`twin.py`](twin.py) steps through 250 working days, 400 years per scenario, with seed 469 and common random numbers
(the same downtime, atomizer luck and parameter draws in every scenario of a year). Each day: repairs, then the
atomizer (one run of 6 hours, at most 3 runs a week; a DED nearly out of masters first, then an LPBF lot, then DED
restock), then printing, then characterization, first in, first out, until the day's people-hours run out (40 a week
for one machine, 60 for both: estimates). A composition counts as screened once it is characterized.

- **LPBF:** one atomizer lot per composition; a lot must reach 15 g of 15-63 µm powder within 3 runs, or the
  composition is dropped; then one Ø40 or Ø25 screening build, 2 builds a day at most. Build argon and purge from
  PR 294's model; 10-20 % of builds fail in R&D (Caroli 2025, via [reliability][p294rel]). FT-1T3's tensile bars
  need a 164 g load ([fast track][p294ft]): 1-2 successful aluminum runs in the slow-pour case, 4 or more in the
  JHU-like case, so they are left to the few alloys that pass the screen.
- **DED:** in-situ mixed 15 x 15 x 8 mm pads from masters, 15-50 % of the feed made on the atomizer (a Cu run is
  made when that stock falls below 1 kg), the rest bought at $45-150/kg; pad time and powder from the
  [lab-fit model](../lab-fit/library_throughput_out.md), 32 pads a full machine-day (24-39), printed as whole 20-pad
  plates with one purge each; a calibration day every 40 compositions; 10-25 % of pads fail (estimate).
- **Downtime:** FT-1's 27 causes from PR 294's [reliability model][p294rel], re-sampled the same way (events only
  while the machine runs, lognormal spread on rates and durations); this reproduces its 59 % (49-68 %) and 84 %
  (77-91 %) as 59 % (47-70 %) and 84 % (78-90 %) ([check](out/reliability_check.md)). The DED's table is FT-1's with
  multipliers: no galvo, recoater or piston; more filter loading at 50 % catchment, three times FT-1's back-reflection
  damage on copper, more leaks in a 0.38 m³ chamber, and nozzle-tip clogs (all estimates, listed with their reasons in
  the check). The atomizer is down about 60 working days a year (6 faults of about 10 days, estimate).
- **Calendar rows:** each machine starts on its sampled first-part date (LPBF 4.7-6.7-15.1 weeks, DED 13.8-21.3-38.0,
  triangular), and the second machine of a pair starts after the first is done.

| Scenario | Compositions a year | on the DED | on the LPBF | Good atomizer lots a week | Powder used, kg | $ a composition | of which argon | People-hours a composition |
|---|---|---|---|---|---|---|---|---|
| A. Cu DED alone | 539 (428-602) | 539 |  | 0.40 | 32.6 | 53 (44-66) | 21 | 3.5 (3.2-3.8) |
| B. Al LPBF alone | 33 (17-50) |  | 33 (17-50) | 0.79 | 2.8 | 769 (526-1,340) | 372 | 28.4 (20.7-48.5) |
| C. Both, sharing the atomizer, DED interlocked with it | 556 (408-648) | 528 | 26 (13-45) | 1.02 | 33.8 | 88 (72-111) | 38 | 4.7 (4.3-5.3) |
| C2. Both, DED on its own circuit | 580 (450-659) | 551 | 26 (13-44) | 1.03 | 35.5 | 86 (71-105) | 37 | 4.6 (4.3-5.2) |
| A+. Cu DED with PR 294's reliability changes | 585 (524-629) | 585 |  | 0.44 | 36.3 | 52 (43-64) | 21 | 3.4 (3.2-3.7) |
| B+. Al LPBF with the reliability changes | 38 (19-58) |  | 38 (19-58) | 0.89 | 3.2 | 752 (506-1,298) | 360 | 26.6 (18.9-45.3) |
| Bb. LPBF on blended bought powder (sensitivity) | 158 (120-194) |  | 158 (120-194) | 0.00 | 4.5 | 154 (124-195) | 105 | 6.8 (6.4-7.3) |
| Bh. LPBF, every Al run at the high-yield case (sensitivity) | 38 (21-53) |  | 38 (21-53) | 0.77 | 5.5 | 676 (478-1,106) | 338 | 24.8 (18.5-39.9) |
| Af. Cu DED alone, half the characterization hours (sensitivity) | 790 (588-938) | 790 |  | 0.55 | 47.0 | 50 (42-62) | 20 | 2.2 (1.9-2.5) |
| C40. Both, 40 h a week of people (sensitivity) | 319 (261-374) | 290 | 26 (12-40) | 0.91 | 21.0 | 123 (96-153) | 52 | 6.0 (5.2-6.8) |
| C5. Both, atomizer up to 5 runs a week (sensitivity) | 447 (338-541) | 399 | 46 (24-68) | 1.41 | 28.4 | 129 (100-174) | 57 | 6.1 (5.2-7.2) |
| First year from the order: DED alone | 257 (168-347) | 257 |  | 0.22 | 16.6 | 61 (50-76) | 23 | 3.6 (3.3-4.0) |
| First year from the order: LPBF alone | 27 (14-40) |  | 27 (14-40) | 0.65 | 2.2 | 781 (530-1,389) | 382 | 28.4 (20.9-48.7) |
| First year from the order: LPBF, then DED | 183 (91-275) | 160 | 24 (12-38) | 0.73 | 12.5 | 162 (117-269) | 71 | 7.0 (5.6-10.6) |
| First year from the order: DED, then LPBF | 266 (169-364) | 257 | 8 (3-19) | 0.44 | 17.0 | 86 (69-112) | 34 | 4.4 (3.9-5.1) |

Full table with availability, atomizer runs, charge and days to 40 compositions:
[`out/twin_summary.md`](out/twin_summary.md). Powder used is the DED's feed or the LPBF's beds, kg a year (mean).
Dollars are consumables, argon, bought powder, charge metal and characterization supplies; machines, spares and labor
are not costed.

![Simulated year: cumulative compositions screened, cost and people-hours per composition](img/twin.png)

*Left: compositions screened, cumulative, median of 400 simulated years with the 10th-90th percentile band. Middle and
right: consumables per composition and people-hours per composition, median with 10th-90th percentile whiskers.
Simulated with [`twin.py`](twin.py); many inputs are estimates. The table above is the same data in text.*

What the twin says:

1. **The atomizer, not the printer, sets the LPBF's pace.** Each LPBF composition needs its own successful aluminum
   run; at about 2 runs a week and 10-70 % success (estimate, since none of the lab's post-training Al runs made a
   weighed amount), that is 33 compositions a year; the crew is busy for under half of its 40 hours a week, and 68 %
   of that goes to the atomizer. Better yield per run barely helps (Bh: 38), and neither do PR 294's reliability
   changes (B+: 38); a feed that skips the atomizer does (Bb: 158). FLAIME's 100-200 compositions in nine months
   ([project page](../../docs/index.html)) are out of reach with one atomizer lot per composition.
2. **People, not the machine, set the DED's pace.** The DED could print about 32 pads a running day, but it prints a
   20-pad plate on only about 35 days a year: the crew characterizes about 2 compositions a day, and 77 % of its
   hours go there (1.5-3.5 hours a composition, estimate). Halving those hours, say by measuring whole plates at
   once, lifts the DED from 539 to 790 compositions a year (Af); it would do nothing for the LPBF.
3. **Sharing costs the LPBF about a fifth of its output** (C: 26 against 33 on the LPBF), because the DED's restock
   runs take atomizer days. Interlocking the DED with the atomizer costs about 4 % of the pair's output (C 556
   against C2 580): the atomizer is hot about 2.5 hours on 2.4 days a week, and a 20-pad plate doesn't fit in the
   rest of such a day. The DED is held up by people, not by power.
4. **With a fixed crew the two machines trade compositions.** Without a third person (C40, 40 hours a week for
   both), adding the LPBF costs the DED almost half its output (290 against 539) for 26 aluminum compositions; more
   atomizer runs move people from DED pads to aluminum lots (C5: LPBF 46, DED 399). The third person is what adds
   the second machine's output.
5. **In the first year from the order, DED first screens the most** (266 against 183 for LPBF first), because the
   DED's compositions are cheap once it runs, even though it starts about three and a half months later. That is the
   throughput case for the DED; section 4 weighs it against everything else.

**Limits of the twin.** It counts a DED pad and an LPBF coupon the same, though they answer different questions
(composition screening in one alloy family, against printability and properties in the process the other family is
meant for). Characterization time is one estimate for both. There is no learning curve, no second shift and no
powder recycling except the unfused share of a failed LPBF build. The DED's downtime is FT-1's table with estimated
multipliers, not a model of its own. Medians of the "on the DED" and "on the LPBF" columns do not add up to the
median total.

## 4. If only one machine: the case for each

**The case for the Al LPBF.**

- It is the only way the lab can print in the process its aluminum alloys are meant for: there is no working LPBF in
  reach (Utah's Aconity down, BYU's M2 broken, [200 W study][p200w]), while copper DED time exists at Utah and Mines.
- It is ready: a full design (PR 266), then a fast track with a Pareto study over 380,211 designs, a reliability model
  and a day-0 request pack ([pareto][p294pareto], [reliability][p294rel]), EHS approval for aluminum and the PI's
  decision to build it first ([decisions][dec]). First bars in about 7 weeks.
- It fits CB 154 without a new circuit (plan C) and with a bench-top footprint, and its hazards are smaller (400 W, no
  nickel).
- It serves the submitted Genesis proposal (FLAIME) and the NRL aluminum topic, and the lab's TMS 2027 LPBF
  process-parameter work.
- Its weakness is its feedstock: in the twin it screens 33 compositions a year, because aluminum powder from the
  atomizer is unproven and one lot feeds one composition. It needs a second feed route (blended or bought powder) to
  be a discovery machine.

**The case for the Cu DED.**

- It is the better discovery machine by a wide margin: about 16 times the compositions a year at about a fourteenth of
  the consumables and an eighth of the people-hours a composition (twin), and a 40-composition screen in about five
  working weeks, where the LPBF takes more than a year in seven simulated years out of ten.
- Copper suits the atomizer better: the DED's 45-150 µm window takes three times the share of the lab's C63000 powder
  that 15-63 µm does, and the lab has made copper-alloy powder, which it hasn't for aluminum LPBF
  ([feedstock](../lab-fit/feedstock.md)).
- It serves the copper program the lab has already proposed to the Navy (ONR YIP, decision pending), and most Navy
  leads in section 6.
- With five feeders it reaches the whole Cu-Ni-Al-Fe-Mn box, which the 4-feeder machine at Mines can't
  ([alloy discovery](../lab-fit/alloy-discovery.md)).
- Its weaknesses are schedule and facility: about 21 weeks to the first wall (13.8-38.0) from a one-day design whose
  cost range runs past $180,000, new power (a circuit or an interlocked panel), a Class 1 box for a 1 kW beam that
  reflects off copper, and nickel fume. The first year from the order still favors it on throughput (twin: 257 alone,
  against 27 for the LPBF alone).

## 5. What would change the answer

- **A funded ONR YIP (or another Navy award with copper deliverables).** Start the DED build on the award, in parallel
  with the LPBF if a third student is funded. The proposal plans its DED work on Mines' and Utah's machines, so an
  award doesn't need CuDED-1, but an in-house machine with five feeders reaches the whole box and removes the travel.
- **A new 208 V 40 A circuit, a free 208 V circuit, or the 45 kVA transformer.** Any of these removes the DED's
  largest facility blocker and shortens its path by the Facilities lead time; it doesn't change the order by itself. A
  panel on the atomizer's existing transformer, interlocked so the two never run together, also carries a 2.5 kW laser
  ([power budget](../design/out/power-budget.md)), and the twin finds the interlock costs about 4 % of the pair's
  output (C against C2). If only 1PA-3,5 is ever available, it can carry one laser: the LPBF's.
- **A pure-copper requirement.** FT-1 can't, and CuDED-1 only barely: at 1 kW its beam makes a thin pure-copper wall
  only on a 400 °C plate, a wall at room temperature needs about 1.7 kW delivered
  ([melt pool](../sim/meltpool/summary_tables.md)), and the published walls reach 99.5 % density from powder only at
  1.9 kW or more ([fast track](../fast-track/README.md)). A 2 kW laser fits CB 154 only on the interlocked panel on the
  atomizer's transformer (2.5 kW); the 45 kVA transformer carries about 1.9 kW (2.3 kW at IPG-class efficiency) ([power budget](../design/out/power-budget.md)). The fast track's cheapest dense
  pure-copper route is cold-wire TIG in an argon-purged box on a 400 °C plate, about $40,500 and 15.6 weeks
  ([fast track](../fast-track/README.md)), and the routes study cites cold-wire GTAW walls in an argon tent at 102 %
  IACS ([routes](../routes/README.md)). Pure copper would move the copper machine to an arc or a 2 kW laser on new
  power; that makes it later and dearer, which strengthens the LPBF-first order unless the requirement comes with
  funding.
- **Aluminum powder from the atomizer stays out of reach.** Then the LPBF has no discovery role beyond bought alloys
  until a blended feed works (twin Bb: 158 a year); if that also fails, build the DED first.
- **Year-one throughput is the only goal.** Then DED first (twin: 266 against 183 compositions in the first year from
  the order), accepting the later first part, the new power and a less mature design.
- **Copper parts or repairs, not composition screening.** Then a wire-arc machine (pulsed MIG, about $36,000 and 11.5
  weeks, the fast track's goal 1) beats both; it can't grade compositions.
- **The LPBF slips.** If its laser or approvals push the first bars past the top of its range (15 weeks), the calendar
  gap narrows and the case for starting the DED in parallel grows.

## 6. Funding leads, by machine

From [`funding/leads/leads.csv`](../../funding/leads/leads.csv) (checked 2026-12-14) and the proposals log
(`docs/requirements/proposals.md` on branch `claude/issue-401-20261212-0746`). Amounts are the sponsors' public
figures.

| Lead | Favors | Deadline or status | Why |
|---|---|---|---|
| ONR YIP FY27, copper/DED (N0001426SF004) | Cu DED | submitted 2026-10-30; decision pending | the copper version was sent this cycle; it plans its DED work on Mines' and Utah's machines |
| ONR long-range BAA, Code 332 (L06) | both | 2027-03-31 | thrusts match in-situ monitored LPBF and new Al and Cu alloys; the proposals log suggests offering the Al LPBF work to Code 351 |
| ONR Global TOEE 27.1, expeditionary repair (L98) | both, weakly | RFI due 2027-01-22, 17:00 ET; industry day 2027-01-07 | feedstock and process-gas recovery and qualification; wants TRL 5-7, above either machine |
| Navy ManTech special BAA (L03) | Cu DED | rolling to 2027-07-16 | nonferrous alloys and digital twins with a Navy transition path; Cu-Ni and NAB repair is the naval case |
| America Makes DED qualification artifact (L66) | Cu DED | forecast March 2027, $1.4M | DED-specific; the leads file's fit score is 1 because "the lab has no DED machine"; membership needed |
| America Makes PADAM 3.0 (L62) | both | forecast March 2027, $6M | powder alloy development: the atomizer's work for either machine |
| NASA Marshall Dual Use CAN (L47) | Al LPBF, weakly | FY2025 call closed 2025-07-08; no FY2026 notice | names PBF of Cu and Al alloys; FT-1 can't print copper, and GRCop is beyond the atomizer's 1300 °C |
| DOE Genesis Mission (L55, L56; FLAIME) | Al LPBF | FLAIME submitted 2026-04-28; FY27 second competition forecast; Platform R&D Partnerships due 2027-01-15 | FLAIME is the aluminum LPBF loop |
| NSF MRI, development track (L76) | both | window closes 2027-01-29 | the leads file pitched it for the instrumented LPBF; the solicitation says combining purchased components is not instrument development, so a five-feeder in-situ-alloying DED with closed-loop composition control may make the stronger case (estimate) |
| DURIP (L43) | both; the DED if the ONR YIP is funded | FY2027 closed 2026-11-06; next cycle not posted | favors applicants with current DoD research support |
| NSF DMREF (L75) | both | 2027-02-01 | closed-loop design with autonomous experimentation |
| NRL long-range BAA, topic 63-24-01 (L94) | Al LPBF | white papers by 2026-12-30 | names new aluminum alloy development |
| DLA Strategic Materials BAA (L04) | Cu DED | rolling to 2028-05-01 | beryllium substitutes (the Be-free copper thread); it funds materials R&D, not machines |

## 7. Not done, or uncertain

- **The DED's numbers are a day old.** Its BOM has 54 estimated lines out of 75 (34 after the design's price audit,
  not yet applied) and no person's quote; freight and duty on the Chinese parts are not carried. PR 294's FT-1 went
  from $30,500-50,000 in round 3 (2026-11-28) to $48,500-78,000 two weeks later as lines were added
  ([fast track][p294ft]); the DED's estimate will likely rise the same way (estimate).
- **The DED's availability is borrowed.** It is FT-1's cause table with estimated multipliers, not a model of a DED.
- **Aluminum powder from the atomizer.** The LPBF's twin numbers rest on success rates (10-70 %) and yields that the
  lab hasn't measured on a working run.
- **Characterization time** (1.5-3.5 hours a composition) is an estimate and decides the DED's count.
- **Circuit 1PA-3,5:** its breaker size and whether it is free are not on sheet E1.0; both machines' cheapest plans
  want it. CB 154's door widths and floor rating are not recorded.
- **The building's chilled-water capacity** is unknown for both machines (the atomizer takes about 15 L/min).
- **The ONR YIP's deadline was 2026-10-30; its decision date is not recorded here.**
- Not modeled: a commercial DED (the PR 245 survey ranked FormAlloy's X-series first; the PI's decision is that the
  lab builds its own machines, [decisions][dec] item 6), and outside LPBF time.

## 8. How to re-run

```bash
/tmp/venv312/bin/python custom-ded/compare/twin.py            # 400 years x 16 scenarios: 30-50 s, 160 MB
TWIN_RUNS=20 /tmp/venv312/bin/python custom-ded/compare/twin.py   # quick check, about 2 s
```

Needs numpy, pandas and matplotlib. It writes `out/` and `img/twin.png`. Numbers read from the other folders of this
study, and when: the CuDED-1 BOM, power, gas and cooling (design, read 21:58 UTC) and its price audit (23:31 UTC); the
fast track's final picks and weeks (read 00:04 UTC on 2026-12-17, which set `weeks_ded` in `twin.py`); the CAD
footprint and mass (re-read 23:32 UTC); safety, lab-fit, routes and melt-pool files from branch
`claude/custom-ded-cu-20261216` (22:15 UTC); the chamber purge model (`../sim/stream-gas/`, 23:01 UTC). The chart
colors are the dataviz reference palette's first three categorical slots, checked for color-vision deficiency (worst
adjacent ΔE 12.6); two of them are below 3:1 contrast on white, so every series is labeled in text and the table above
carries the same numbers.

[p294]: https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294
[p294pareto]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/pareto/README.md
[p294ft]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/README.md
[p294ftsum]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/out/summary.md
[p294rel]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/reliability/README.md
[p200w]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/200w-induction/README.md
[p294br]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/analysis/optics/back-reflection/README.md
[p294cb154]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/day0/cb154-facility.md
[p294cool]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/cooling/README.md
[p294fix]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track/analysis/out/fea/fixturing.md
[dec]: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-260-20261113-2332/desktop-lpbf/decisions.md
