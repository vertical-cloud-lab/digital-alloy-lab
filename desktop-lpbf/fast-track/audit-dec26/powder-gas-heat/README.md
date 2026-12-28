# FT-1 audit, Dec 26 (4 of 8): powder, gas and heat

Issue [663](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/663). Report only: no design file, order
or other PR was changed. Written 2026-12-28.

**Status: the cold findings are complete (gas, oxygen sensing, heat, hopper and recoater, depowdering and soot, the
PR 562 modules). The comparison with the earlier reviews is next;** its section is marked *pending*.

## The answer

**Ready after named changes** for the Ø40 bed's first tracks and coupons. **Not ready** for a three-bar T3 build.

The five that matter most:

1. **The argon has nowhere to go.** The exhaust ends at the filter's open port, in the room. A T3 build would take the
   powder enclosure to 19.5 % oxygen in about half an hour if its air isn't fresh, and the room monitor is the only
   thing that stops it. Draw the duct, or get EHS's written OK, before the first run at build flow (G-1).
2. **Nothing lets air in gently after a build, and the filter sits open to the room.** The vent valve opens onto a
   breather with no pump or air line behind it, so the box never reaches 19.5 % and the lid opens on argon and fresh
   soot. The filter's two shut-off valves are not bought. Fix both before the first aluminum build (G-2).
3. **As bought, the machine cannot finish a purge.** No percent oxygen sensor is fitted, the supervisor branch that
   drives the bought stages still waits for one, the trace analyzer's sample point is drawn in three places, it has no
   pump, and its 4-20 mA signal changes scale with its range. Read the analyzer's label today and settle its plumbing
   before the Jan 4 order (O-1, O-2).
4. **The T3 bed is not ready on three counts.** A three-bar build takes 2.5-2.9 cylinders as the machine will run, not
   1.6, and FT-1 has one cylinder; the exhaust as listed leaves no room under the relief at 86 L/min; and one hopper
   fill does not last the build while the overflow cannot be emptied (G-3, G-4, P-2).
5. **Nothing checks that the hopper is clear before the laser fires.** The bought stage has no encoder, and the blade,
   set cold, will drag when the bed is at 200 °C. One switch at the right park and a blade set hot close it (P-1, P-4).

## Findings

Ratings follow the issue: **must-fix** could hurt someone, damage the laser or head, or the machine can't work;
**should-fix** would cost a week or about $500; everything else is **later**. Every must-fix and should-fix was
confirmed a second way, named in its "how I know" line. "Known" in the last column means the design's own files
already say it; the comparison with the four earlier reviews is in its own section below.

| ID | Rating | What | Who | By |
|---|---|---|---|---|
| G-1 | must-fix | The exhaust ends in the room; no duct is drawn or bought | gas thread, Facilities, EHS | before the first run at build flow (about Jan 12) |
| G-2 | must-fix | End of build: the vent has no air source; the filter is open to the room and has no shut-off valves | gas thread | Jan 4 order; before the first aluminum build |
| O-1 | must-fix | No supervisor branch can run a purge or a vent on the machine as bought | supervisor thread | before the first purge |
| O-2 | should-fix | The analyzer: range and scale, three sample points, no pump, no in-line filter, outlet valve by hand | whoever unpacks it; gas thread | today (label); Jan 4 order |
| G-3 | should-fix | Argon per build against one cylinder; nothing detects the cylinder running out | Sterling with EHS; supervisor thread | before any T3 build; switch on the Jan 4 order |
| G-4 | should-fix | T3 exhaust as listed: 20-22 mbar at 86 L/min against an 18.5 mbar relief | gas thread | Jan 4 order |
| G-5 | should-fix | Two hand valves nothing checks; the operating procedure has no step for them | procedures and gas threads | before the first build |
| G-6 | should-fix | A single-stage regulator "locked" at 30 psig under a 40 psig relief | gas thread | before G1b is ordered (Jan 4) |
| G-7 | should-fix | The cross-flow's shear sits inside the powder pick-up band, and no test looks | commissioning | first week with powder |
| G-8 | should-fix | Wiegmann box: the relief setting, door clamps and port places came from the Saginaw | whoever receives it (Dec 30) | before any door or wall is drilled |
| P-1 | should-fix | Nothing confirms the hopper is at its park before a scan (stage without encoder) | supervisor thread; one sensor | before the first powder layer under the laser |
| P-2 | should-fix | T3: one hopper fill is 1.0-1.2 times what the bed keeps; the overflow can't be emptied | hopper and fab threads | before MK-28 and MK-30 are ordered |
| P-3 | should-fix | T3 lasing park puts the slit 8.5 mm past the end of the block | fab thread | before the T3 hopper is used; holes before machining |
| P-4 | should-fix | Blade and lips are set cold and run 0.17 mm closer hot; the clamp has no adjustment | fab thread; commissioning | Jan 4 (slots); first hot spread |
| P-5 | should-fix | The Jan 4 list orders the Ø40 hopper with 35 mm walls; PR 511's 60 mm are not on it | fab thread | Jan 4 |
| H-1 | should-fix | The heater plates have one thermocouple hole for two thermocouples | fab thread | before MK-25 is machined; MK-04 by hand |
| D-1 | should-fix | Between builds: tools and parts the procedures call for that are not bought, don't fit, or need lead time | Sterling; procedures thread | Jan 4 order; fit tests booked now |
| M-1 | should-fix | The tall Ø40 module (PR 562): hopper, cup and guard not drawn, its powder doesn't close, and the Jan 4 list has the short screw | CAD and fab threads | before its parts are ordered or drawn for the shop |
| T-1 | later | T3 build time: 4.7 h without dwell on the bought stage, 5.5-11 h with the +10 K rule | - | - |
| L-1 to L-12 | later | See "Later" | - | - |

### G-1. The exhaust ends in the room (must-fix)

- **Place:** PR 517 4395741 `cad/vendor/gas-vacuum/PID.md:31` (tee → CB75 → HEPA → "G-06 … at the discharge");
  PR 505 59cf1d8 `procedures/08a-hepa-change.md:51-55` ("with no duct to the building exhaust drawn … the element's
  outlet side is open to the room"), `08b-dust-hazard-analysis.md` action 8 ("Settle the exhaust's order and draw its
  duct … the first build"); PR 294 499a3a4 `README.md:946` says "to the building exhaust"; `day0/cb154-facility.md:25-27`
  (the enclosure is about 1,300 ft³; its air comes from a dehumidifier at 337-391 CFM; exhaust is "close by but
  needing to be run to each machine").
- **What goes wrong:** every liter of argon ends up in the powder enclosure. At the T3's 86 L/min, with no fresh air,
  the enclosure reaches 19.5 % O₂ in 29 min and 18 % in 63 min; the Ø40's 27 L/min takes 93 min. It takes 43 CFM of
  outside air to hold 19.5 % at 86 L/min. The files don't say whether the dehumidifier's air is outside air. The
  room O₂ monitor (G-07, through K4) shuts both argon valves, so the likely result is a build that stops, but it is
  the only barrier. The questions drafted for EHS ask about one cylinder released at once (PR 505
  `procedures/questions-ehs-lso.md`, EHS-O6: "about 17 %"); a T3 build with no duct puts two and a half cylinders'
  worth into the same space, and no question asks where the running exhaust goes.
- **How I know:** read on the files (four places, quoted above), and calculated two ways
  ([`checks/gas_checks.py`](checks/gas_checks.py) §1; the gas helper's separate count gave 30 min and 42 CFM).
- **Smallest fix:** a tube from the HEPA's outlet to the room's exhaust point, with its drop added to the box's
  pressure budget (G-4). Until then, no build flow with a person in the enclosure unless EHS confirms the fresh-air
  rate in writing.
- **Who, when:** the gas thread draws it; Sterling asks Facilities and EHS. The tube and fittings go on the Jan 4
  order. Before the first purge at build flow.

### G-2. After a build nothing brings air in, and the filter is open to the room (must-fix before the first aluminum build)

- **Place:** PR 517 4395741 `PID.md:20` and `bom-full/lines/gas-water.csv:32` (G-03's inlet is a sintered bronze
  breather); PR 510 bda5bdc `control/ftctl/supervisor.py:1638-1647` (argon off, VENT on, wait up to 3 h for 19.5 %);
  PR 562 85ab455 `control/ftctl/config.py:103-107` (`timed_vent_s()`: "for air coming in at vent_flow_Lpm");
  PR 505 59cf1d8 `06a-operating-sop.md:200-205` and `08a-hepa-change.md:51-63, 103` (isolation valves "not in the
  design", phase `later`).
- **What goes wrong:** the vent valve opens the feed line to room air through a breather. No pump or air line pushes
  air in, and the exhaust check valve needs +6.9 mbar forward. So no air flows: with a percent sensor the vent times
  out after 3 h, and on PR 562's timed vent the screen says safe to open with the box still full of argon. The first
  air the soot on the walls, the slide and the filter meets is then all at once, when the lid opens or when air
  drifts back up the filter's open outlet. The slow first exposure the design intends (NIST's rule, the dust hazard
  analysis) does not happen. The procedure's fallback, "set the vent's flowmeter to at least" 10 L/min
  (`06a-operating-sop.md:205`), names a flowmeter the vent path doesn't have: the air joins after the RMC-104.
- **How I know:** read on the files (P&ID, BOM line, supervisor); calculated: the most a 0.2 m argon column can
  drive through the feed tube is 0.13 L/min, and only with the door-top vent open as a second opening; with it shut,
  diffusion brings 0.008 cm³/min of O₂ ([`checks/gas_checks.py`](checks/gas_checks.py) §2). The gas helper reached
  the same conclusion from the same parts independently.
- **Smallest fix:** (1) an air source on G-03's inlet: filtered, regulated shop air through a needle valve (the
  enclosure has an air line), or a small diaphragm pump, set to the design's 10 L/min, with the door-top vent or
  the exhaust as the way out; (2) the two 1/2 in. ball valves on the HEPA housing that P-08a already asks for, bought
  now and not `later`; (3) a thermocouple on the housing, read during the vent.
- **Who, when:** the gas thread; parts on the Jan 4 order; working before the first aluminum build (dry runs and
  bare-plate tracks don't need it).

### O-1. As bought, no supervisor branch can run a purge or a vent (must-fix: the machine can't work)

- **Place:** PR 294 499a3a4 `budget-35k/decisions.csv` (G6 percent sensor and G8 sample pump are `later`); PR 510
  bda5bdc `control/ftctl/supervisor.py:729` (the trace cell opens only on `o2_pct`), `:349` (a missing `o2_pct` is
  an O2_HIGH fault), `:1646` (the vent waits on `o2_pct`), `config.py:595` (`now_set()`, the bought stages);
  PR 562 85ab455 `control/ftctl/config.py:40-112` (`pct_fitted`, timed cell opening and timed vent, but no
  `now_set()`, no screw piston, no X-LSM150A); PR 556 6b4855a (the scan driver only).
- **What goes wrong:** the branch that drives the bought stages (510) faults at start-up without the sensor that
  wasn't bought; the branch that runs without the sensor (562) can't drive the bought stages. The three branches
  left the same commit 59, 39 and 17 commits ago and have not been merged. PR 562's timed cell opening also admits
  the cell first sees 5-13 % O₂ ("the cell saturates for a few minutes"), and its timed vent assumes the air flow
  G-2 shows isn't there.
- **How I know:** read on the three branches' code; PR 562's own text says "FT-1 as bought could not have started
  a build" (`build-modules/README.md:505-508`); and PR 505's procedure records the gap
  (`06a-operating-sop.md:124-126`, "README §4 finding 20"). The modules helper found the same independently.
- **Smallest fix:** one branch with `now_set()`, `pct_fitted = False` and the scan driver together, run end to end
  on the simulator with the bought set; or buy the percent sensor (G6) on Jan 4.
- **Who, when:** the supervisor thread; before the first purge. Passed to the firmware and supervisor audits too.

### O-2. The trace analyzer as plumbed and scaled (should-fix; every part of it is cheap)

- **Place:** PR 517 4395741 `PID.md:32` (sample from the CB75's tap), `parts.csv` G5 and G9 ("The analyzer samples
  the vent line"); PR 506 2837a3a `wiring/GAS.md:171-172` ("Its tee goes between the ball valve and the stub. This
  run doesn't move G-04"); PR 510 bda5bdc `control/ftctl/hw/pinode.py` (`"o2_ppm": (0, 0.0, 10_000.0)`),
  `config.py:36`; PR 294 `cad/vendor/gas-vacuum/FLOW.md:9`.
- **What goes wrong:**
  1. **Scale.** The maker's manual: a three-range unit ships on Auto and sends full scale of whichever range is
     active; "Without use of the TTL signals, the interface device cannot distinguish which range is in use." On a
     0-100/1,000/10,000 unit a true 900 ppm reads as 9,000 ppm in `ftctl`, so the purge never ends or the build
     trips. A unit whose top range is 1,000 ppm cannot show the 1,500 ppm trip. The repo doesn't record the bought
     unit's range code.
  2. **Sample point.** Three documents give three places. The CB75's tap is a dead leg during the purge (the check
     valve is shut below 6.9 mbar) and draws from the collector at the floor, where the argon arrives first. A tee
     on the room side of the vent's ball valve is at room pressure and breathes room air once the valve shuts.
  3. **Sample flow.** The maker asks for 0.5-1.0 L/min at 0.1-1.5 psig. The box gives 1-2 mbar in the purge
     (about 0.1 L/min, and a 2-3 min lag) and 6.9 mbar in dwells. The pump (G8) is `later`.
  4. **Dust and air.** The tap is ahead of the HEPA; the maker wants an in-line filter above 3 mg/ft³, and my
     estimate is 0.3-2.8. Only the inlet has a solenoid; the maker's outlet valve is closed by hand, or the cell
     sits in room air between builds.
- **How I know:** maker's manual (rev 4.0619, §1.2, §5.2.6, §5.2.7, §5.2.9, read today), the three files quoted, and
  calculated ([`checks/gas_checks.py`](checks/gas_checks.py) §3, §4, §7).
- **Smallest fix:** on arrival read the model code, ranges, cell date and options. Lock the range by hand on the top
  range (A1 + A3 keys) and set `analyzer_range_ppm` to it. Give the analyzer its own port high on the box or on the
  vent line ahead of the ball valve, with an in-line filter, and a small pump with a 0.1-1 L/min rotameter on its
  outlet. Span it at Provo's pressure.
- **Who, when:** whoever unpacks it, today (the listing's return window is 30 days); the gas thread for the parts on
  Jan 4; the supervisor thread for the scale.

### G-3. Argon per build against FT-1's one cylinder (should-fix; blocks T3, not the Ø40)

- **Place:** PR 294 499a3a4 `fast_track.py` `argon_t3()`, `out/summary.md`, `budget-35k/t3.md` ("EHS's cylinder
  rule": two cylinders in the booth, not manifolded, and they are the atomizer's); PR 517 4395741
  `gas-monitoring/README.md:45-49` (one cylinder for FT-1, changeover and cylinder gauges `later`); PR 510 bda5bdc
  `control/ftctl/config.py:571` (`argon_low_between_scans: bool = False`), `faults.py:137` (GAS_FLOW_LOST is
  "recirculating loop only"); PR 562 85ab455 `build-modules/README.md` (its build table).
- **What goes wrong:** the repo's "about 15 std m³, 1.6 cylinders" for a three-bar build assumes low flow whenever
  the laser is off, no heat-up, and nameplate contents. As the supervisor runs by default, on the bought 26 mm/s
  stage, it is **22-24 std m³, 2.5-2.7 usable cylinders** (up to 2.9 with the +10 K dwell rule; 2.0-2.2 with the
  untested low-flow switch on). One
  cylinder lasts 2.0 h at 86 L/min, so a build needs two swaps, with a hold that exists only on PR 510 and has not
  been tried. (The count puts the 15-30 min heat-up at the build flow, as the supervisor's sequence leaves the
  main valve open; if the needle valve stays at the purge setting until arming it is about 1.5 std m³ less.)
  PR 562's "fits one cylinder" for the tall Ø40 and the one-bar T3 holds only with that switch on, and
  not with the procedure's 30 % margin. The shallow Ø40 build fits easily (0.25-0.35 of a cylinder).
  When a cylinder runs out nothing notices: the cross-flow stops with the laser on, the box pressure falls, the
  analyzer loses its sample flow and reads the last gas it saw. The window thermocouple is the backstop.
  Two smaller things in the same budget: the Jan 4 list orders two cylinders (`shop/out/jan4.csv:243`) while
  `budget-35k/t3.md` says to ask EHS before a second one is bought, and its fallback is one swap "at about 60 % of
  the build" where the count gives two; and each glove-bag purge for a hopper fill or a filter change takes up to
  0.84 std m³ from the same cylinder (PR 505 `procedures/07a-hopper-fill.md:44-46`). With up to three bag sessions a
  build (fill, unload, sieve) that is as much argon as a shallow Ø40 build itself, so "2-4 builds per cylinder"
  becomes about two.
- **How I know:** calculated ([`checks/argon_per_build.py`](checks/argon_per_build.py)); two helpers' separate
  counts gave 19.9-22.3 and 21.2 std m³ (2.3-2.5 cylinders) for the same case; PR 562's own table gives 20.7-21.2
  std m³ for main flow throughout before heat-up is added.
- **Smallest fix:** ask EHS now for what a T3 build really takes (three cylinders' worth with swaps, or a
  changeover and a spare). Put a pressure switch on the regulator's outlet, wired to a hold (about $50). Bench-test
  the low-flow-between-scans switch. Leave the needle valve at the purge setting through the heat-up.
- **Who, when:** Sterling with EHS; the supervisor thread; switch on the Jan 4 order; before any T3 build.

### G-4. The T3 exhaust as listed leaves no room under the relief (should-fix; the Ø40 is fine)

- **Place:** PR 517 4395741 `bom-full/lines/gas-water.csv:44-57` and `parts.csv` G4 (the 5169K72 housing with 1/2 in.
  ports on a 3/4 × 1/2 nipple; the CB75); PR 294 499a3a4 `fast_track.py:262-267` (the "bigger bores" case assumes
  "a 1 in. bore … and a HEPA housing with 3/4 NPT ports"), `cad/vendor/gas-vacuum/FLOW.md` ("+21.3 mbar while
  lasing … no room for the relief"); PR 506 2837a3a `wiring/GAS.md:98-102` (relief set at 18.5 mbar on the 14.9 mbar
  case).
- **What goes wrong:** the relief's 18.5 mbar setting stands on an exhaust that isn't the one on the list. With the
  listed parts the box runs at 20-22 mbar at 86 L/min with a clean filter, so the relief lifts and vents unfiltered
  fume from the door top, or the filter has no room to load before it does.
- **How I know:** read on the files (the repo's own FLOW.md says so; PR 505's P-08a calls it "don't run"), and
  calculated from the listed bores ([`checks/gas_checks.py`](checks/gas_checks.py) §5: 20.3-21.7 mbar; the gas
  helper's rebuild gave 15.3-18.3 mbar, still without room). At 27 L/min the Ø40 sits near 8.5 mbar.
- **Smallest fix:** a low-crack check valve (2 mbar or less; then the analyzer needs its pump, O-2) or a housing
  with 3/4 in. ports; measure the clean element at 86 L/min on the bench; and re-set the relief after the Wiegmann
  door's proof test (G-8). Add the duct's drop (G-1).
- **Who, when:** the gas thread; the housing and check valve are on the Jan 4 list, so decide before then.

### G-5. Two hand valves that nothing checks (should-fix)

- **Place:** PR 506 2837a3a `wiring/GAS.md:167-168` (door-top vent: "It is shut for every build"), `:190-193`
  (purge branch: "Left open during a build, the valve sends 49 of the 86 L/min to the diffuser … The meter still
  reads the full 86, so nothing flags it. The written procedure checks the valve is shut before ARM");
  PR 505 59cf1d8 `06a-operating-sop.md` (no step names either valve).
- **What goes wrong:** vent left open on the Ø40 bed: the box sits at 3.5 mbar, under the check valve's crack, so
  all the process gas and fume leaves unfiltered through the door top. On the T3 about half does. Purge valve left
  open: the nozzle gets 37 of 86 L/min and the bed loses its sheet. The procedure also never says when the flow is
  taken from the purge's 20 L/min to the build's 27 or 86.
- **How I know:** calculated ([`checks/vent_left_open.py`](checks/vent_left_open.py)); the gas helper's count gave
  52-53 of 86 L/min out of the vent; the purge-valve split is PR 506's own model; the SOP was searched for both.
- **Smallest fix:** pipe the vent's stub into the exhaust ahead of the HEPA; add both valves to the SOP's start-up
  with a check that the box gauge reads its usual pressure at build flow before arming.
- **Who, when:** procedures and gas threads; before the first build.

### G-6. A single-stage regulator locked at 30 psig with a 40 psig relief behind it (should-fix)

- **Place:** PR 506 2837a3a `wiring/GAS.md:18`; PR 517 4395741 `parts.csv` G1b (Harris 25GX 3000540, not bought yet).
- **What goes wrong:** the 25GX is a single-stage regulator, so its outlet rises as the cylinder empties. At a
  typical 1 psi per 100 psi the relief opens with about 1,600 psig still in the cylinder and vents argon into the
  room; below about 0.4 it doesn't open, but the build flow, set by a choked needle valve after it, still drifts up
  by 17-24 % over a cylinder (86 becomes up to 106 L/min), into G-4's pressure limit and G-7's pick-up band.
- **How I know:** Harris and its distributors name the 25GX single-stage (read today); calculated on typical
  supply-pressure effects, since Harris publishes none for it ([`checks/gas_checks.py`](checks/gas_checks.py) §6).
  The size of the effect is therefore suspected, not measured.
- **Smallest fix:** a two-stage regulator in place of the 25GX, or a small line regulator after it.
- **Who, when:** the gas thread; before G1b is ordered on Jan 4.

### G-7. The cross-flow sits inside the pick-up band and nothing tests it (should-fix: half an hour)

- **Place:** PR 294 499a3a4 `README.md` §3.4 (0.053 Pa threshold for the Ø40) and §FT-1T3 (0.118 Pa for the T3),
  `analysis/out/cfd/ft1t3.md`; PR 510 bda5bdc `control/ftctl/commission.py` (no routine runs gas over a spread
  layer).
- **What goes wrong:** the two thresholds are the two ends of one uncertain number (the powder's cohesion in Shao
  and Lu's formula). The T3's computed shear, 0.10-0.155 Pa, is over the low end everywhere and over the high end
  near the nozzle; the Ø40's 0.055 Pa is at the low end. The CFD was compared only with the high end. If the sheet
  lifts powder, bars near the nozzle lose their layer. Raising the flow to 102 L/min for the far bar, as the README
  suggests, makes this worse.
- **How I know:** calculated ([`checks/crossflow_pickup.py`](checks/crossflow_pickup.py): flat-plate shear
  0.04-0.12 Pa over the plate at 86 L/min, thresholds 0.053-0.118 Pa); the gas helper's separate estimate gave the
  same band.
- **Smallest fix:** a cold test: spread two or three layers, run the build flow for 5 min with the lid shut, open
  and photograph at a low angle. Do it on the Ø40 first.
- **Who, when:** commissioning; first week with powder.

### G-8. What the gas design took from the Saginaw box (should-fix: a week if the door is drilled from the old layout)

- **Place:** PR 294 499a3a4 `analysis/out/fea/struct.md` (door lifts at +22 mbar "with one latch and two hinges");
  PR 506 2837a3a `wiring/GAS.md` §3-§4 (relief at 18.5 mbar under a 20 mbar ceiling; vent and relief places on the
  door); `parts.csv` E6 (two toggle clamps).
- **What the maker's sheet says** (Wiegmann SSN4 series, read today): "Fabricated from 14-gauge type 304", "Rolled
  lip on three sides of door and all sides of enclosure opening", "Doors are sealed with poured-in-place
  polyurethane gasket", "Collar studs provided for mounting optional subpanels", four screw clamps, a continuous
  hinge.
- **What follows:** the wall is 1.9 mm nominal (measure it). The door is held on all four sides, so its lift
  pressure is probably well above 22 mbar, which would give G-4 its room, but nobody has computed or tested it. The
  vent's and relief's places were laid out on the other door and have to clear the lip, clamps and hasp. The gasket
  is poured in, so "swap the gasket first" is no longer a quick fix for a slow purge.
- **How I know:** maker's sheet (read by me and, separately, by the gas helper from the cut sheet and drawing).
- **Smallest fix:** when it arrives, measure the wall, the clear opening and the stud pattern; proof-test the door at
  1.5 times the relief with the decay test before drilling anything; then set the relief.
- **Who, when:** whoever receives it about Dec 30; before door or wall drawings are released.

### P-1. Nothing confirms the hopper is at its park before a scan (should-fix)

- **Place:** PR 510 bda5bdc `control/ftctl/supervisor.py:1131-1167` (the layer loop: spread, then straight to
  `S.SCAN`), `:527-567` (the drift check: every 5 layers, after the return stroke), `config.py:537-553`,
  `control/io-list.csv:96` ("no encoder: no following error, no stall flag").
- **What goes wrong:** the bought X-LSM150A is an open-loop stepper. If the blade or lips catch during the spread it
  loses steps, the controller still reports the right park, and the laser fires with the hopper over the bed: into
  its powder, its silicone cord and its motor cable, with stray reflections up toward the window. The drift check
  sees the lost steps only after the next return stroke, up to five layers later, and with stage firmware older
  than 7.07 it only warns. P-4 makes a stall on the first hot stroke likely enough to plan for.
- **How I know:** maker's page (no encoder; read earlier today) and read on the code (nothing between `spread()`
  and `S.SCAN` reads a position sensor); the powder helper found the same independently.
- **Smallest fix:** a switch or inductive sensor at the right park, read before every scan (better: in the laser's
  enable chain). Until then `every_layers = 1` and a check of the stage's firmware at acceptance.
- **Who, when:** the supervisor thread and one sensor on the Jan 4 order; before the first powder layer under the
  laser. Whether the reflection can reach the lens is for the optics audit; if it can, this is a must-fix.

### P-2. One T3 hopper fill does not last a three-bar build (should-fix; known to the procedures)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:215-262` (bore, blanks, hopper "~125 cm3"), `README.md:850-851`
  ("without a refill"), `shop/out/jan4.csv` (MK-28a-e and MK-30 as drawn); PR 505 59cf1d8
  `procedures/07c-cup-overflow-refill.md:26-44, 116-134` (the cup "can't come out without lifting the T3 block";
  "nobody opens FT-1 during a build to refill"; "a T3 build isn't started until …"); PR 562 85ab455
  `control/ftctl/modules.py` (its pre-build check passes this build).
- **What goes wrong:** the bars cover 71 % of the bore, and powder that melts becomes solid, so a layer keeps
  0.39 g, 1.6-1.75 times a bare layer. Over 367 layers the bed keeps 143-146 g; one fill holds 143-177 g, 1.0-1.2
  times that. Any real over-dose runs the hopper dry before the last layer or fills the 20.5 cm³ overflow: at the
  modeled 0.60 g a stroke the hopper is empty by layer 240-275 and the overflow full by layer 70-140.
- **How I know:** calculated from the CAD numbers ([`checks/powder_balance.py`](checks/powder_balance.py)); the
  powder helper's separate script gave the same; PR 505's P-07c reaches the same balance.
- **Smallest fix:** before the flat pieces are ordered, raise MK-28's walls (about 220-250 cm³), make the cup
  larger and removable, and correct the pre-build check to count the melted area. Or plan T3 as one bar a build.
- **Who, when:** hopper and fab threads; before MK-28 and MK-30 go on an order.

### P-3. The T3's lasing park puts the slit past the end of the block (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:219` (`well=(136.0, …)`, the block ends at x 68), `:262`
  (`park=(-64.0, 76.5)`); `analysis/out/configurations/configurations_long.csv:9330` ("A free-flowing lot … does
  not arch: motor off, it leaks at 40 mg/mm/s").
- **What goes wrong:** through every scan the slit hangs 8.5 mm past the block with nothing under it, so only the
  powder's own arch holds the hopper's contents. A freer lot, or the stage's vibration, lets it run: 40 mg/mm/s
  over 57 mm is 2.3 g/s onto the deck beside an unsealed stage. Over the block the heap chokes the slit; here
  nothing does. The Ø40's parks are both over its block.
- **How I know:** measured on the CAD source; the leak rate is the repo's own DEM row; the powder helper's
  Beverloo estimate gave about 13 g/s for free flow.
- **Smallest fix:** a shelf at block-top height under the lasing park (two tapped holes in the block's end face, or
  a bracket off the deck).
- **Who, when:** fab thread; the block is already made, so the holes are a BYU job before the T3 hopper is used.

### P-4. The blade and lips are set cold and run hot, with no adjustment (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py:107-114` (lips 1.0 mm over the plane, a Ø3 silicone cord),
  `fab/parts.py` (cord clamp: Ø2.4 holes for M2 screws); PR 505 59cf1d8 `07c` (dose calibration "In air, cold, with
  the lid open"; hot against cold "is not known"); PR 500 7fdcf98 `install/recoater.md` (a 10 N force cap, written
  for the X-LSM150B); PR 510 bda5bdc `config.py` (`run_current = 0.6`).
- **What goes wrong:** the 40 mm block grows 0.165 mm from room temperature to 200 °C while the hopper, on the
  stage, does not. A cord set to touch cold is squeezed 0.17 mm hot: 7-16 N of normal force over 57 mm, so several
  newtons of drag against a thrust capped near 10-15 N. The lips' gap, which sets the dose, closes by 17 %. The
  clamp's holes allow ±0.2 mm and nothing finer.
- **How I know:** calculated ([`checks/heat_checks.py`](checks/heat_checks.py) §4 and §5: Lindley's O-ring formula gives
  0.12-0.27 N/mm for the cord); the powder helper's separate estimate gave 9-17 N.
- **Smallest fix:** slot the clamp's holes; set the cord with the bed at 200 °C; weigh the dose hot at
  commissioning; measure the stage's stall force at acceptance and record the cap.
- **Who, when:** fab thread for the slots (Jan 4); commissioning for the rest.

### P-5. The Ø40 hopper on the Jan 4 list has the 35 mm walls (should-fix, small)

- **Place:** PR 294 499a3a4 `shop/out/jan4.csv` (MK-08a, MK-08b), `cad/ft_model.py:107`; PR 511 cc3a034
  `process/out/powder_budget.md` ("As drawn (35 mm) it … lasted 275 strokes: not a 15 mm build, nor a 10 mm one");
  PR 562 85ab455 `control/ftctl/modules.py` (`hopper_g` 40).
- **What goes wrong:** three branches give the same hopper 27-31 g, 40 g and 59 g. The 5 mm first coupons fit any of
  them; the 10 and 15 mm builds need PR 511's 60 mm walls, which are not what the list orders.
- **How I know:** read on the three files; calculated ([`checks/powder_balance.py`](checks/powder_balance.py):
  7.8 mm of build on the 35 mm walls, 15 mm on the 60 mm).
- **Smallest fix:** order MK-08a and MK-08b at 60 mm and set `hopper_g` from the drawing.
- **Who, when:** fab thread; Jan 4.

### H-1. One thermocouple hole for two thermocouples (should-fix)

- **Place:** PR 294 499a3a4 `cad/ft_model.py` T3 `hp_tc=(0.0, 13.0)` (one hole), `control/io-list.csv` T-05
  ("TC-P plate (PID), TC-L plate (limit) … down the rod") and T-06 (CN708, 240 °C, latching);
  PR 506 2837a3a `wiring/make_wiring.py:344-347` (TC-L "straight to the CN708"); PR 504 cf54bf0
  `fab/gcode/MK-25_A.ngc` ("Drill 1 x 2.00"). `cad/README.md:790-792` already says the plate "needs a second hole
  and probe".
- **What goes wrong:** the wiring needs two probes in the plate and the drawing gives one hole. With both junctions
  in one hole or one sheath, a probe that backs out makes the loop and the limit read low together. Then the plate
  heats at full power and the limit never trips: the bed settles near 380 °C (plate) and 320 °C (block), past the
  silicone cord, the rope and the seals. With the limit's probe in its own hole it trips at 240 °C in every heater
  fault I ran (a shorted block relay overshoots the block to 270 °C first).
- **How I know:** measured on the CAD source, the I/O list and the shop program (three files agree there is one
  hole); simulated with a two-mass model ([`checks/heat_checks.py`](checks/heat_checks.py) §1).
- **Smallest fix:** a second Ø2 hole in MK-25 before it is machined; the same in MK-04, which is already bought, by
  hand. A two-element probe in the one hole is the fallback, and weaker.
- **Who, when:** fab thread; before MK-25's program runs (machining starts Jan 4-6).

### D-1. Between builds: what the procedures need that isn't bought, doesn't fit, or takes time (should-fix)

- **Place:** PR 505 59cf1d8 `procedures/07a-hopper-fill.md:42-46, 129-132`, `07e-depowder.md:53-64, 88-94, 106-114`,
  `08a-hepa-change.md:66-110`, `tools-and-supplies.csv`; PR 294 499a3a4 `day0/safety-equipment.md:155-159`,
  `budget-35k/README.md:139-140`.
- **What goes wrong:** the procedures are careful and list their own gaps, but several gaps are parts or bookings
  with lead time, and the first aluminum build would stop at each:
  1. **The lid opens 25°, its front edge 12 cm up.** Everything between builds is done through that slot. The listed
     bronze dustpan is a 9 × 12 in. pan and the scoop is 3 in. wide (sellers' listings, read by the depowdering
     helper) against an 80 mm block, a 20 × 46 mm hopper mouth and a 7 mm overflow slot.
  2. **Not in the kit:** a closed tray long enough for the T3 plate on its rod; a cap for the gland, which is "an open
     hole to the piston below" once the T3 rod is out; an argon hose from a cylinder to the glove bag; the pint of
     mineral oil for wipes; a spare HEPA element (the valves are in G-2).
  3. **Respirators.** The procedure wants NIOSH P100 on masks each wearer is fit-tested for; the fit test needs
     medical clearance and training first.
  4. **The vacuum.** It may only be used after its nameplate shows Class II Division 1 Group E and its maker accepts
     AlSi10Mg in writing; neither has been done, it is a dry collector, and it has cleaned up after the atomizer.
     Plan January as brush only.
  5. **Drying.** The README's own rule is to dry the powder in a vacuum oven and load it dry; no oven is in the plan
     and the sieve is `later`, so first builds run on powder straight from the sealed container and recovered
     powder is not re-used.
- **How I know:** read on the procedures (quoted lines checked by me); the tool sizes and the vacuum's rating are
  the depowdering helper's reading of sellers' and the maker's sheets, not re-read by me.
- **Smallest fix:** add the narrow tools, tray, gland cap, hose, oil and a spare element to the Jan 4 order (about
  $400-700; the cap has well under $1,000 of headroom, so it is Sterling's call); book medical clearance and fit
  tests this week; read the vacuum's nameplate and write to its maker now.
- **Who, when:** Sterling and the procedures thread; Jan 4 for the order, before the first powder is handled for
  the rest.

### M-1. The tall Ø40 module is not ready to buy or machine against (should-fix)

- **Place:** PR 562 85ab455 `build-modules/README.md:776-790` ("Not done yet": MK-40's own overflow slot and cup,
  the tube's guard A53, port plate T's relieved bore; "The MK-41 hopper isn't drawn"), `:403-410`, `:495-498`, `:612`,
  `budget-35k/adds.csv` A07 ("the 200 mm read here is too short for the tall build module's 120 mm stroke");
  PR 294 499a3a4 `shop/out/jan4.csv:374-375` (the 200 mm screw and 150 mm rails).
- **What goes wrong:**
  1. **Powder.** 3,567 layers keep about 224 g in the bed and take about 360 g at the supervisor's dose. The hopper
     that is to hold "370 g" isn't drawn, and 100-135 g of overflow has no cup drawn and about 34 cm³ of room.
     Refilling or emptying during a build is not allowed (P-2).
  2. **A hot tube in reach.** The tube under the box runs at 168-195 °C; its guard is a cost line, not a drawing.
  3. **The ring can grip the tube.** As the CAD draws port plate T (Ø52.1 over its whole length), the lands close on
     the tube at about 120 °C and are 0.08 mm tight at temperature. PR 562 relieves the bore only between the
     O-ring grooves.
  4. **Seals at their limit.** The FKM seals run at 167-197 °C against a 204 °C rating, while the limit controller
     stays at 240 °C and the software limit at 225 °C.
  5. **The Jan 4 list** still has the 200 mm screw and 150 mm rails that PR 562 replaces, and none of its tall
     lines.
- **How I know:** read on PR 562's own files (it lists items 1-3 as not done); calculated twice, by the modules
  helper and by me ([`checks/powder_balance.py`](checks/powder_balance.py): 224 g kept, about 360 g dosed, 100-135 g over);
  for the fit, 52 mm of 6061 grows 0.18 mm over 144 K against 0.1 mm of clearance. The seal temperatures are PR
  562's own and the helper's fin estimate; the 204 °C is Parker's handbook figure for FKM, read by the helper.
- **Smallest fix:** decide before Jan 4 whether the piston is built for the tall module (the 250 mm screw and
  200 mm rails cost about $10 more); draw MK-41, the cup, the guard and the relieved lands before anything for the
  tall module goes to the shop; set the limit controller near 210 °C when it is fitted.
- **Who, when:** CAD and fab threads; the screw decision by Jan 4, the rest before the tall module is released.
  The guard is a must before that module is first heated.

### T-1. Time per build (later)

A three-bar T3 build is 4.7 h without dwell on the bought 26 mm/s stage (4.1 h in the repo, for the faster stage),
and 5.5-11 h with the repo's +10 K dwell rule. With the laser's light counted, the box runs 37-42 °C if the fan
cools every face as the repo assumes and 45-54 °C if it cools about half as well; the supervisor holds layers above
45 °C, so a weak fan would stretch builds further ([`checks/heat_checks.py`](checks/heat_checks.py) §3). One
thermocouple on the first heat-up settles it, and the repo already lists that test.

### Later

- **L-1. No vacuum breaker.** If the argon shuts (room alarm, E-stop) while the box is warm and tight, cooling pulls
  it 50-90 mbar under the room. The box leaks enough that this is unlikely to hold; note it for the proof test.
- **L-2. Room O₂ monitor at altitude.** If the OX-6's cell reads partial pressure and was spanned at sea level, it
  shows about 17.7 % in Provo and holds the argon off. Span it in fresh air on arrival (suspected; its manual wasn't
  found on this point).
- **L-3. Crash loads were worked for the other stage.** PR 500 7fdcf98 `install/recoater.md` uses 25 N; the bought
  X-LSM150A peaks at 55 N on the maker's page, which at the 97.5 mm arm is over the 4 N·m rating. The current cap
  covers it if thrust follows current: measure the stall force at acceptance.
- **L-4. Vibration motor.** Its maker's sheet gives −20 to 60 °C; it rides a hopper over a 200 °C bed, and the Jan 4
  list has no seller for it. Buy three and put a thermocouple on it in the first hot run.
- **L-5. No way to see a layer.** The camera is `later` and the box has no viewing window (the design's own gap). On
  a first-of-its-kind doser this will cost time; any fixed camera through a port would do.
- **L-6. Cartridges.** 13.3 W/cm² in a Ø6.1 hole: about 250 K across the gap at full power, 100 K at the holding
  duty. Acceptable; ream for a closer fit if any fail early.
- **L-7. Hopper powder as an oxygen source.** Air in a full hopper's powder diffuses out over 2-8 min, adding tens
  of ppm early in the heat-up ([`checks/gas_checks.py`](checks/gas_checks.py) §8). Harmless at the 1,000 ppm start.
- **L-8. Plate in its bore.** The 0.1 mm a side closes when the plate runs 76 K over the block; the no-dwell T3 case
  reaches +59 K. The dwell rule covers it as long as it is on from the first T3 build.
- **L-10. Powder past the rope.** The plate's 0.1 mm gap and rope let some powder down onto the floor round the rod,
  above a greased O-ring gland; the procedure only brushes "the piston gap". A catch collar on the rod and a look
  with a mirror each build would do (suspected; geometry read on PR 294 `cad/ft_model.py`).
- **L-11. The maintenance plan and the procedures disagree:** "Wipe the box down wet" against oil-damp, not water;
  "Vacuum the gap" against brushing only; swept bed powder recovered in one place and waste in another. Bring the
  maintenance plan to the procedures (the depowdering helper's reading of PR 505's files).
- **L-12. Hot exhaust lines.** The gas leaves the collector at about 97 °C and reaches the filter near 60 °C, so the
  first half-meter of exhaust tube outside the box is hot to touch. Mark or sleeve it.
- **L-9. Document mismatches.** Dwell flow 2 L/min in `fast_track.py`, 5 in `config.py`. A T3 build is "about 15"
  std m³ in three places of the README and "about 19" in a fourth. "1.6 cylinders" uses nameplate contents.

## Checked and found sound

- **Heat balance of the T3 bed.** My flat-plate estimate of the plate's top loss (21 W) and gap conductance
  (2.4 W/K) against the FE's 23 W and 2.0 W/K; heat capacities 409 and 614 J/K against 404 and 616; 8.3 kJ a layer.
- **Heater supply.** Eight 50 W cartridges on the 600 W supply; holding duty 16 % (plate) and 39 % (block).
- **The limit chain.** With its probe in the plate, the CN708 trips K2 in every single-relay fault (H-1's model).
- **Purge arithmetic.** Perfect mixing: 6.3 min to 1,000 ppm at 20 L/min; the time is not the problem, knowing it
  is done is (O-2).
- **Altitude.** 85.6 kPa is used throughout; 86 L/min in the box is 73 std L/min.
- **Flow cap and feed line.** The No. 81 orifice's 96.7 std L/min and the RMC-104's readings (184 and 45 SCFH)
  reproduce.
- **Blocked exhaust.** 52-53 mbar/s rise; the pallet relief's weight and lift reproduce.
- **Ø40 powder budget (PR 511)** reproduces, and both Ø40 parks are over the block.
- **Ø40 at 27 L/min:** the box near 8.5 mbar, 8 mbar of room for the filter, and a build is a quarter of a cylinder.
- **Oxygen thresholds** agree across config, control README, procedure and gas monitoring (start 1,000 ppm, trip
  1,500 ppm, heaters under 1 %, lid at 19.5 %).

## Could not check

- The delivered analyzer: its range code, options and cell age.
- The Harris 25GX's supply-pressure effect (not published) and the CB75's sheet (which side its tap is on).
- McMaster's pages for the HEPA housing and element (login), so the element's material is PR 517's reading.
- Whether the enclosure's 337-391 CFM is outside air.
- The Wiegmann's clear opening and stud pattern (the drawing's dimensions aren't labeled as such).
- The CFD was not re-run; no CAD binaries were opened; nothing was tested on hardware.
- The fume mass per build is an estimate from typical losses, not a measurement.

## For the other audits

- **Firmware and supervisor:** O-1 (no branch runs the bought machine); the analyzer's scale (O-2); a hold for a
  cylinder swap exists only on PR 510 and is off by default; the stage's firmware has to be 7.07 or later for the
  drift check; `now_set()` clips the spread speed to 26 mm/s but not the return speed (PR 510 bda5bdc
  `config.py:601`): check the driver clamps it.
- **Orders:** the Jan 4 list against PR 562's substitutions (the 250 mm screw, 200 mm rails, the tall module's own
  lines, 15 cartridges against 20 for three modules), and two argon cylinders against EHS's rule (G-3).
- **Optics:** P-1's reflection off a stalled hopper toward the window and lens; silicone cord and RTV at 200 °C in a
  sealed box as a source of film on the cover slide.
- **Mechanical and shop:** the Wiegmann's collar studs and clear opening against the 306 × 245 mm deck; its
  continuous hinge against a design that speaks of lift-off hinge pins; the T3 block lift needed to empty the cup.
- **Wiring and power:** the heater block has no limit thermocouple of its own (the plate's covers it, with the block
  overshooting to about 270 °C); a spare input is needed for the park sensor and the argon pressure switch.
- **Procedures and safety:** the operating procedure doesn't name the two hand valves (G-5); the timed vent it
  falls back on has no air (G-2); the first 10 kg lot crosses the 5 lb notice threshold P-08b cites; T3 unloading
  puts hands under the box beside the piston's drive (P-07e's own gap).
- **Optics again:** two cover slides are bought and every build needs a clean one; the README asks for a coated
  slide and the parts list buys uncoated (the depowdering helper's reading).

## Compared with the earlier reviews

*Pending.* The four earlier reviews (`shop/rubber-duck-dec18.md`, `assumptions-audit/` on PR 561, `ablation/` on
PR 564, `study-rev-a1/review/system/` on PR 653) were not opened before the findings above were written and pushed.

## Branch heads read

All matched the commits the issue lists: PR 294 499a3a4, 506 2837a3a, 500 7fdcf98, 556 6b4855a, 510 bda5bdc,
505 59cf1d8, 504 cf54bf0, 562 85ab455, 517 4395741, 498 fe653cc, 508 c7437d4, 511 cc3a034, 649 24ce205.

## Method

- **Cold first.** Everything above was written from the design's own files, makers' sheets and my own arithmetic.
- **Own checks.** The scripts in [`checks/`](checks/) import nothing from the repo. Each prints its inputs and where
  they were read.
- **A second way.** Two helper agents audited the powder side and the gas side separately and cold. Where their
  result and mine agree it is named as the second confirmation; where only one of us found something I re-read the
  files or the maker's sheet myself before listing it. Their ratings were not taken over: several "must-fix"
  proposals are should-fix here.
- **Makers' sheets read today:** Alpha Omega Series 3000 manual (rev 4.0619) and datasheet; Wiegmann SSN4 series
  spec page and the SSN4161208 cut sheet; Zaber's X-LSM150A page; Harris 25GX listings; the vibration motor's spec.

| Check | What it settles |
|---|---|
| [`checks/argon_per_build.py`](checks/argon_per_build.py) | argon per build for four builds, both flow modes, against one usable cylinder |
| [`checks/gas_checks.py`](checks/gas_checks.py) | room oxygen, the vent's air, the analyzer's scale and sample flow, the T3 exhaust, the regulator, fume |
| [`checks/vent_left_open.py`](checks/vent_left_open.py) | where the gas goes with the door-top vent left open |
| [`checks/crossflow_pickup.py`](checks/crossflow_pickup.py) | wall shear under the sheet against Shao and Lu's threshold band |
| [`checks/heat_checks.py`](checks/heat_checks.py) | heater faults against the limit, cartridge gap, box temperature, growth at the blade |
| [`checks/powder_balance.py`](checks/powder_balance.py) | one hopper fill against a T3 and a Ø40 build |
