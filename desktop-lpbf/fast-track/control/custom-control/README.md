# FT-1's own control code: what the flexibility buys, what it risks, and where the limits go

For [issue #550](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/550), 2026-12-17. Stacked on
`claude/desktop-lpbf-fast-track`. It works beside [issue #549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549),
the XY2-100 controller driven from the Pi (branch `claude/xy2-100-linux-20261217`). This folder doesn't write that
controller's driver or firmware. It says what the firmware must refuse.

Nothing here has run on hardware. Literature claims carry a source, and our own judgments are labeled **estimate**.
Sources and how each was checked are in [`sources.md`](sources.md).

**Status: first answer (questions 1, 2 and 4).** The architecture (question 3) and the ranked additions are
preliminary until the next push.

## The answer

**Yes, the flexibility is worth it, but the payoff is automation and data, not unusual scan strategies. The added
risk falls on the laser, the optics and the data, not on people, and most of it can be fenced off for about $50 in
parts and a few days of work (estimate).**

- **What it buys.** Its job here is to let an optimizer run the printer. It writes each plate's conditions
  (power, speed, hatch, per-coupon and per-layer changes), runs them with no person preparing the job in a GUI, and
  records exactly what ran in the lab's database. Commercial machines can put many parameter sets on one plate too
  ([EOS lists over 200 exposure parameters](https://www.eos.info/content/blog/2025/software-openness-in-metal-additive-manufacturing-part-1)).
  What they don't offer is that loop. Every self-driving AM loop we found is extrusion
  ([BEAR](https://pmc.ncbi.nlm.nih.gov/articles/PMC7148087/), AM ARES) or directed energy deposition (DED)
  ([GRCop-42](https://arxiv.org/abs/2601.17587)). We found no published LPBF campaign where an algorithm chose each
  next build and the printer ran it with nobody preparing the job (from our search, not a proof of absence).
  - **Next in value: per-vector power shaping.** Ramping the power down at turn points suppresses keyhole pores
    ([Martin 2019](https://doi.org/10.1038/s41467-019-10009-2)), and small coupons are mostly ends and turns.
  - **After first coupons: photodiode signals as a cheap screening objective,** in place of some metallography
    ([Gaikwad 2020](https://doi.org/10.1016/j.addma.2020.101659)).
- **A commercial controller isn't really the alternative.** No closed LPBF controller is sold to bolt onto a
  home-built machine. Open-parameter machines cost far more than the $35,000 cap, and EOS sells parameter editing as a
  subscription. Each of FT-1's real options (the RTC4, a JCZ card, or issue 549's controller) needs our own supervisor
  for the recoat, gas, heat and interlocks anyway. So the real choice is which layer holds the limits, not whether the
  code is ours.
- **What it risks.** FT-1's laser can emit only through the hard-wired chain, and the Class 1 box contains 400 W, so a
  software bug can't put the beam on a person. A bug *can* still:
  - park or crawl the beam: a still keyhole returns an estimated 40-150 W into the used fiber laser (issue 451);
  - lase into a box that isn't inert: the O₂ gate is software only, a fire path with AlSi10Mg powder;
  - record parameters that aren't the ones that ran, which misleads the optimizer.
- **`ftctl` already does more than a typical lab build.** It has:
  - 26 faults, each tested to end in a safe stop;
  - field and back-reflection checks on every layer as released, including a 100 mm/s speed floor;
  - a signed envelope for closed-loop changes;
  - refusal of non-finite powers;
  - an exhaustive contact-level check of the chain.

  What's missing is limits *below* Python:
  - a check in the card's own units;
  - a dry run of each new program on the card with the laser disabled;
  - a hardware O₂ permit (the trace analyzer has three alarm relays that nothing uses);
  - a small gate-permit board that cuts LASERON on a dwell or when the host stops.
- **If issue 549's controller becomes the main path** (Sterling's lean), the protections the RTC4 gives for free move
  into our firmware. Dropping the gate on a stalled stream then becomes the whole safety of the scan path. Specify it,
  test it on the bench, and back it with the same independent board, all before first light.
- **Build now:** the software-only capabilities (machine-written plates, per-coupon and per-layer parameters,
  per-vector ramps, re-melts, provenance and a database writer), plus the safeguards marked "before first coupons"
  below.
  - **After first coupons:** the photodiode and PicoScope (the first $5,000 of the `later` list), aligned logs, and
    layer-to-layer optimization (envelope modes 1-2).
  - **Later:** multi-alloy plates with the doser line, and in-layer closed loop (MON10).
  - **Not now:** spot melting and wobble. They break the back-reflection rules until IPG says whether this laser is
    protected.

### Capabilities worth pursuing first

| Rank | Capability | Why it matters for alloy discovery | FT-1 hardware | When |
|---:|---|---|---|---|
| 1 | Machine-written plates: many power, speed and hatch conditions per plate, chosen by an optimizer, no person preparing the job | It is the discovery loop itself | Now: process NPZ → `ftctl` → RTC4 lists. Rung 2 already puts 25 single tracks on one layer | Now |
| 2 | One record per vector and per coupon, with the program's hash, in the lab's database | The optimizer is only as good as its labels | Now: HDF5 and JSON lines exist; the database writer doesn't | Now |
| 3 | Per-vector power and speed: turn-point ramps, contour and hatch sets, re-melts | Pore- and crack-prone new alloys; small coupons are mostly ends | Now, per vector, if this laser has an analog input (§5 of the control README), else by gate duty cycle | Now |
| 4 | Photodiode (and acoustic emission) as the screening signal, aligned to vectors | Metallography is the slow step of every window map | Later list: MON4 ($1,916) + PicoScope ($3,057) | After first coupons |
| 5 | Layer-to-layer changes inside a signed envelope (modes 1-2) | More conditions per build; recover a bad layer | Written in `ftctl` (§12); needs MON1 or MON4 to be informed | After first coupons |
| 6 | Several alloys on one plate with the doser line | Several compositions per build from small lots | Doser line (~$1,000) and the T3 bed, both later | Later |

## 1. What custom control can do that a closed controller can't (or makes hard)

"Closed commercial" means EOS, Nikon SLM Solutions and Colibrium (Concept Laser) as sold. Aconity3D, the open
commercial option, is noted where it differs. Value ratings are our **estimates**.

| # | Capability | Value for alloy discovery | FT-1 now (RTC4, no sensors) | With the `later` list or issue 549's controller | Closed commercial | Who has done it |
|---|---|---|---|---|---|---|
| C1 | Machine-written plates: an optimizer picks each plate's conditions, nobody prepares the job by hand | **High** | Yes | Same | Per-part parameter sets set in the build processor. EOS's Parameter Editor is a paid tier; no documented scripting of build preparation | Printability maps from single tracks ([Johnson 2019](https://doi.org/10.1016/j.actamat.2019.07.005)); NiTi map, 10 days of tracks against 2-3 h computed ([arXiv 2304.04113](https://arxiv.org/abs/2304.04113)); Bayesian optimization of AA2024 from 5 starting sets ([Kosiba 2025](https://zenodo.org/records/15301681)) |
| C2 | Parameters changed between layers of one build, per coupon | High: more conditions per build | Written: envelope modes 1-2; without sensors the trigger is a schedule or a person | Informed by MON1 or MON4 | Not documented mid-build; [Aconity's Python wrapper](https://aconity-control.readthedocs.io/en/latest/overview.html) changes part parameters for the next layer | Layer-wise control from melt-pool area ([Vasileska 2020](https://doi.org/10.2351/7.0000108)); layer-wise power and dwell ([Riensche 2022](https://doi.org/10.1016/j.matdes.2022.111351)) |
| C3 | Per-vector power and speed: turn-point ramps, contour and hatch sets, geometry-based power | Medium-high | Per vector: `write_da_1_list` between marks, 10-bit (0.4 W steps). Within a vector, only by splitting it, against 4,000-command lists: the T3 bars already need about 12,600 commands a layer, so they need `rtc4.py` to split layers across lists or use the card's circular queue, which isn't written (below) | Per point at 100 kHz from the controller, the NIST AMMT way | Per region (contour, hatch, skins); per vector on an EOS M290 through a third-party API (Dyndrite) | [Martin 2019](https://doi.org/10.1038/s41467-019-10009-2) (LLNL: an FPGA replaced the scan card's power output); [Yeung 2019](https://doi.org/10.1016/j.addma.2019.100844) (NIST AMMT, power from local geometry); [Kirschbaum 2025](https://arxiv.org/abs/2507.12557) (PANDA 11 with a SCANLAB head: geometric error −62 %, porosity −16.5 %) |
| C4 | In-layer closed loop from melt-pool signals | Low-medium (estimate): it hides the raw window being mapped; it pays off on parts | No: no sensors, and the RTC4 has no analog input | MON4 + MON10 (Red Pitaya box, about $1,500, estimate) + the export-control answer (§12) | Vendor features, closed | [Craeghs 2010](https://doi.org/10.1016/j.phpro.2010.08.078) (KU Leuven, FPGA); [Renken 2019](https://doi.org/10.1007/s40964-019-00083-9) (up to 90 % less temperature deviation); [Yeung 2025](https://doi.org/10.1016/j.addma.2025.105041) (NIST, about 118 µs from measurement to power) |
| C5 | Melt-pool signals as the screening objective | **High**: replaces part of the metallography | No sensors on the `now` list | MON4 photodiode + PicoScope; vectors found from LASERON edges | Monitoring exists (EOSTATE, MPM); raw position-synced access not documented | [Gaikwad 2020](https://doi.org/10.1016/j.addma.2020.101659) (LLNL testbed: pyrometer and high-speed video predict single-track quality) |
| C6 | Logs synchronized to galvo position | Medium-high: training data for models | RTC4: no position trace (`Rtc4Scan.trace()` returns `None`); planned vectors and the layer marker only | PicoScope with LASERON edges; the controller can log every commanded point | Vendor formats | NIST AMMT datasets ([Lane 2020](https://doi.org/10.6028/jres.125.027)); mirror position at 1 MHz (Martin 2019) |
| C7 | Spot (point) melting, beam wobble | Low for window mapping (estimate) | The RTC4 has `laser_on_list` and a wobbel function, but a still beam breaks the 100 mm/s back-reflection rule | Same | Renishaw's point-and-exposure laser is its standard mode | Mostly electron-beam spot melting; laser oscillation on AlSi10Mg in [Prog. Addit. Manuf. 2024](https://link.springer.com/10.1007/s40964-024-00899-0) |
| C8 | Pre-heat and re-melt scans, custom contours, hatch rotation, islands | Medium: re-melts help crack-prone alloys and blends | Yes, as vectors; the envelope counts re-melts | Same | Mostly available | Common practice |
| C9 | Several alloys or a gradient on one plate | High: several compositions per build | No | The doser line on its bridge lays three alloys a build on FT-1T3 ([`doser-line.md`](../../../doser-line.md)) | Not available; Aerosint's drums on an Aconity MIDI+ are the exception | In-situ alloying from blends on an AconityMINI with a 400 W single-mode fiber laser ([Ewald 2019](https://doi.org/10.3390/ma12101706)); Politecnico di Milano's custom hoppers |
| C10 | Lab database and robot integration | High for autonomy | Software only | Robots belong to the full machine | REST or OPC UA for status and data | BEAR: G-code over OctoPrint, a local database, a Gaussian process |
| C11 | Cost and powder per condition | High: lots are hundreds of grams | Set by the Ø40 bed and the dose, about 0.1 g a layer dispensed (estimate), not by the control. Control adds conditions per plate | | kg-scale fills; reduced-volume kits take a few hundred grams | EPFL's Ø30 station, about 10 g (the lab's claim) |

**The counter-evidence matters.** Varying power, speed and hatch per coupon needs no custom control.
Commercial machines do it with per-part parameter sets, and Renishaw's lasers expose point by point as standard. Custom
control earns its keep in three places:
- the unattended loop (C1, C2, C10);
- within-vector and per-point power (C3), which closed controllers don't offer;
- raw, aligned data (C5, C6).

## 2. Risks, and the safeguards a commercial controller gives that FT-1 must replace

| # | Risk | Can it hurt a person on FT-1? | What `ftctl` does today | What's missing |
|---|---|---|---|---|
| R1 | Software parks or crawls the beam | No: the Class 1 box contains 400 W, and a beam on an aperture's edge trips the 75 °C bimetal switches, which open the chain. **The laser can be hurt:** a still keyhole returns an estimated 40-150 W into the fiber (issue 451) | BR_RULE refuses marks slower than 100 mm/s, or near the lens axis, on the recipe and on each layer as released. RTC_ERROR fires if a list runs 1 s past its plan. BACK_REFLECTION is polled at 5 Hz. The RTC4 lights only during marks, and each list ends at 0 W | The speed check is in mm/s, before the conversion to bits/ms, so a units bug in the conversion passes it. Nothing below Python limits a dwell: a card stuck mid-mark lights one spot for up to about 1.2 s before the overrun check |
| R2 | Wrong power units or scaling | No: 400 W is contained | `setpoint_pct` clamps to 10-100 % and refuses NaN and a calibration that doesn't rise. `da()` clamps to 0-1023. The envelope's per-region bands apply when one is signed, and `lasers.py` checks the program against the laser | No always-on ceiling below 400 W. ANALOG OUT1's jumper (0-10 V or 0-2.56 V) and whether the laser has an analog input at all are unchecked until arrival. No independent power reading until the PicoScope |
| R3 | Comms lost with emission on | RTC4: no. The card finishes or stops the list itself; `stop_execution` or /STOP turns off all laser signals ([RTC4 manual p. 13](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=13)); the chain still governs. **Issue 549's controller: only if its firmware drops the gate** when the host stalls | IO_LINK_LOST (2 s) and the Pi's 5 s watchdog (heaters, vibrator, blower). The safe stop sends `stop_execution`, analog 0 and EMOFF | Nothing drops the gate when the PC dies: EMON stays latched. Untested: what the RTC4's LASERON does through a PC reset. For the XY2-100 path, the firmware watchdog *is* the scan path's protection |
| R4 | Bad scan file | No: field limits and the aperture switches | FIELD_LIMIT and BR_RULE on the whole recipe before the purge and on each layer as released. Non-finite values are refused. The RTC4 list size and the ±32,767-bit range are checked | The field check works in the machine frame. It doesn't apply the card's offsets, swap and flips (control README §1.5). No record ties a program's hash to the coupons it made, and there is no dry run on the card. **The committed programs carry isolated zero-length marks** (16 in the first-coupon build, 114 in the T3 bars): each lights one spot for about 50 µs at 255 W, a parked exposure the 100 mm/s rule can't see, since its nominal speed is 800-1,200 mm/s (below) |
| R5 | Lasing into a box that isn't inert | **A fire inside the box is possible** (AlSi10Mg powder in air). The O₂ gate is software only | O₂ start gate before each scan (< 1,000 ppm), O2_HIGH trip at 1,500 ppm, stale-cell and lost-signal checks | No hardware permit. The Series 3000 trace analyzer has three O₂ alarm relays (Form C, fail-safe configurable, [maker's page](https://www.process-insights.com/products-3/oxygen-analyzers/series-3000-trace-oxygen-analyzer/)), and none is wired |
| R6 | Logged parameters aren't what ran | No, but it misleads the optimizer | HDF5 log of each released list, the `/control` record, and the count of turned hatch vectors | The RTC4 can't report what it executed. Nothing checks it independently until the photodiode and the laser's power monitor are recorded |
| R7 | No validated parameter sets | No; it costs powder and time | Commissioning ladder (50 W bare plate, then single tracks, then cubes), an Eagar-Tsai window and Edison's review | No machine has validated sets for a new alloy; finding them is the mission. Put a reference-alloy coupon on each plate as a control |
| R8 | No certification; the laser safety officer's asks | People's safety lives here, in hardware and procedures, not in `ftctl` | n/a | Written procedures (PR 505). The emission light: kept, the red EMISSION lamp wired from the laser's own output (`io-list.csv` L-12, S-15). Lockout: kept (S26). The chain's ISO 13849 performance level (PR 500). [ISO/ASTM 52938-1:2025](https://www.iso.org/standard/80712.html), the PBF-LB machine safety standard, as the checklist |
| R9 | An optimizer, or someone remote, starts lasing | No: emission needs a person at the machine to turn the key and press SAFETY RESET and LASER START | Outside the envelope nothing is applied; mode 2 holds for a person | A review gate for new strategy types, and an always-on limits file the optimizer can't edit |

**Safeguards a commercial machine ships with, and FT-1's replacement:**

| Commercial safeguard | FT-1's replacement | Status |
|---|---|---|
| Class 1 laser product certified to IEC 60825-1 and reported to FDA under 21 CFR 1040.10 | The sealed box and the G9SE chain, approved by BYU's laser safety officer under ANSI Z136.1, with written procedures | Hardware drawn; his asks of Dec 16 kept in the budget; procedures in PR 505 |
| A safety relay or PLC with a performance level from ISO 13849-1 (ISO/ASTM 52938-1 gives required levels) | The two-channel G9SE-201 chain and its exhaustive contact-level check | Performance-level calculation in PR 500 |
| Lasing gated on chamber O₂ by the machine | Software O₂ gate | Add the hardware permit (H3 below) |
| The scan card suppresses the laser on a scan-head fault (RTC5 `set_laser_control`) | The RTC4 can't; `ftctl` polls the head at 5 Hz | Issue 549's firmware can read the head's status channel |
| The build processor validates the job | `field.py`, `backref.py`, `envelope.py` | Add the card-unit check, the dry run and provenance |
| Validated parameter sets for catalog alloys | The commissioning ladder and a reference alloy | Doesn't exist for new alloys on any machine |
| Vendor-tested software releases and service | The tests in `control/tests/`, all in simulation | Add fault-injection tests and bench proofs on the hardware |

## 3. Architecture (preliminary)

Flexibility at the top, limits at the bottom. Each layer must stay safe whatever the layer above sends it.

| Layer | What it holds | What a bug there can do |
|---|---|---|
| L0, hardware | The G9SE chain into the laser's two interlock loops; the Class 1 box; aperture switches; the emission lamp from the laser's own output. New: a gate-permit board between LASERON and the laser's gate, ANDing an O₂ alarm relay, the Pi's heartbeat and a dwell timer, latched until reset | n/a: no software |
| L1, executor (RTC4 or issue 549's firmware) | Runs lists. New: limits checked in the card's units. On the XY2-100 path, the firmware's own speed floor, power ceiling, field box and gate drop on a stalled stream, which the host can't change during a build | Mark the wrong vectors, inside L0's limits |
| L2, supervisor (`ftctl`) | Sequence, faults, field, back-reflection and envelope checks, logging. New: an always-on limits file, a dry run, provenance, a strategy registry | Refuse or stop a good build |
| L3, planner (Python, PySLM-style; the optimizer) | Writes programs and proposals; never touches a device | Propose bad conditions, which L2 refuses |
| L4, orchestration (database, robots, agents) | Asks for builds | Queue the wrong build, which a person must arm |

## 4. Additions, ranked by risk reduced per hour (preliminary)

Risk reduced is scored 1-5 and hours are a range, all **estimates**. Rubric:
- **5:** removes a path to fire or injury that today rests on software alone;
- **4:** removes a likely path to laser or optics damage, or to a wrong coupon record;
- **3:** catches a likely error before light;
- **2:** improves detection after the fact;
- **1:** convenience.

| Rank | Addition | Where | Risk (1-5) | Hours | Parts | When |
|---:|---|---|---:|---|---:|---|
| 1 | Confirm on arrival that both red emission indicators (the pilot lamp and S1's stack light) are driven by the laser's own Emission ON output, never by a Pi relay | hardware | 4 | 1 | $0 | before first light |
| 2 | Field check in the card's frame too (offsets, swap, flips applied), once the burned grid sets them | `ftctl` | 3 | 1-3 | $0 | before first coupons |
| 3 | Card-unit check: after conversion, re-check every mark's bits/ms against the floor and every DAC count against the ceiling, with independent constants. Refuse zero-length marks and `laser_on_list` unless a registered strategy allows them | `ftctl` (`hw/rtc4.py`), issue 549's driver | 4 | 2-4 | $0 | before first light |
| 4 | Program provenance: the program's hash, generator commit, limits file, envelope, calibration and DLL/firmware versions in the log and on each coupon's record | `ftctl` | 4 | 2-4 | $0 | before first coupons |
| 5 | Bench proof of the host dying mid-list (kill the process, reset the PC) with the beam in the dump: LASERON stays low, the list ends or stops | procedure | 3 | 2-4 | $0 | before first coupons |
| 6 | Hardware O₂ permit: a Series 3000 alarm relay (fail-safe, at the 1,500 ppm trip) through an interposing relay into the gate path, ANDed with the trace valve being open. Until it's wired, the operator reads the analyzer before LASER START (SOP) | hardware | 4 | 3-5 | ~$20 | before first coupons |
| 7 | Dry run of every new program on the card, laser disabled: each list's time on the card within ±5 % of plan | `ftctl` | 4 | 4-8 | $0 | before first coupons |
| 8 | Always-on machine limits file (power ceiling, speed floor, longest continuous mark, energy a layer), hashed, changed only by review | `ftctl` | 3 | 3-6 | $0 | before first coupons |
| 9 | Strategy registry and review gate: a new strategy type needs code review, tests and a dry-run record; parameter changes inside the limits and envelope don't | `ftctl` + repo | 3 | 3-6 | $0 | before first coupons |
| 10 | Fault-injection tests: a fake card that crawls, hangs or gets units wrong; a dropped serial port; a stalled controller | `ftctl` tests | 3 | 4-8 | $0 | before first coupons |
| 11 | Gate-permit board, stage 1: AND of the O₂ relay, the Pi's heartbeat relay and a dwell timer on LASERON, latched until a manual reset | hardware | 3 on the RTC4; 5 on issue 549's path | 8-16 | ~$30-60 | RTC4: before the first unattended build. XY2-100: before first light |
| 12 | Issue 549's firmware: gate off on a buffer underrun or lost heartbeat, its own speed floor, power ceiling and field box, head status into the gate | firmware (issue 549) | 5 on that path | in 549's estimate | n/a | before that path's first light |

## What the committed programs ask of the card (`program_limits.py`)

<!-- BEGIN program-limits -->
| Program | Layers | Longest LASERON (ms) | Slowest mark (mm/s) | Highest power (W) | Longest mark (mm) | Zero-length marks | Marks under 50 µm | Most RTC4 commands in a layer (of 4,000) | Most energy in a layer (J) | Layers failing the card-unit check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `build_first_coupons_15mm.npz` | 500 | 50.2 | 800 | 255 | 13.8 | 16 | 2,137 | 2,558 | 756 | 0 |
| `build_t3_three_bars_11mm.npz` | 366 | 292.7 | 800 | 255 | 103.8 | 114 | 1,485 | 12,606 | 8412 | 0 |
| `rung1_bare_plate.npz` | 1 | 20.2 | 250 | 400 | 5.0 | 0 | 0 | 156 | 79 | 0 |
| `rung2_single_tracks.npz` | 1 | 7.5 | 620 | 355 | 4.5 | 0 | 0 | 212 | 54 | 0 |
<!-- END program-limits -->

Each program is checked as the supervisor would load it, with its hatch turned toward the lens axis. The polygon
delays count as laser-on, since the RTC keeps the laser on through them (RTC4 manual pp. 16-22). The table shows four
things:

- **A dwell timer can be tight on the Ø40 bed but not on the T3.**
  - No committed Ø40 program holds LASERON high for more than 50 ms. A timer that cuts the gate after about 100 ms
    would never trip on a good Ø40 program, and would cut a parked beam ten times sooner than the supervisor's
    overrun check (1 s past the list's plan, polled).
  - The T3 bars' contours run 293 ms. So the timer's setting belongs in the limits file, per bed. A check that the
    galvo position is changing (decoding the XY2-100 stream) is the tighter test for any program.
- **The programs carry point exposures that nothing refuses.** The hatch generator leaves isolated zero-length
  marks: hatch lines that only touch a corner of the hatch area. In the first-coupon build all 16 are hatch, at the
  corners of the two 5 mm cubes, 0.14 mm inside each edge, on the layers where the rotation passes a line through the
  corner. The T3 bars have 102 as written and 114 after the turn. The first-coupon build also has 2,137 marks shorter
  than 50 µm. With a 100 µs laser-on and a 150 µs laser-off
  delay, each zero-length mark lights one spot for about 50 µs at 255 W.
  - That is probably too short to dig the symmetric keyhole that issue 451 worries about (estimate). But it is the
    kind of exposure a parked-beam rule exists for, and the mm/s rule can't see it.
  - The planner should drop or merge marks shorter than about two spot widths, and the card-unit check should refuse
    zero-length ones.
- **The T3 bars don't fit the RTC4's list memory.** One T3 layer needs about 11,600 list commands as written, and
  12,600 once the hatch is turned toward the axis. The card holds two lists of 4,000. `rtc4.py` refuses such a layer
  ("split the layer across both lists: not implemented").
  - That doesn't touch first coupons: the Ø40 program peaks at 2,558.
  - But the T3 bed needs list splitting or the RTC4's circular-queue mode (manual p. 44). A streaming controller
    (issue 549) has no such limit.
- **A units bug in the conversion gets past today's speed check, and the card-unit check catches it.** In the
  demonstration, a conversion that divides by 10⁶ instead of 10³ leaves the recipe's 1,200 mm/s intact. `backref`'s
  mm/s rule passes all of layer 0, but the card would mark at 0.8-1.2 mm/s: a crawl. Converted back with constants
  that don't come from `Config` (the field's half-width and the DAC's full scale), 394 of layer 0's marks fail the
  floor. With no bug, every layer of every program passes.

## Done and not done (this push)

- Done: the answer; the capability and risk tables; the commercial-safeguard table; a preliminary architecture and
  ranking; sources for the claims used (`sources.md`).
- Not done yet: the deeper literature pass; the architecture in full; the ranked list as data with its script;
  alignment with issue 549's branch, which isn't pushed yet; the Slack post.
