# FT-1's own control code: what the flexibility buys, what it risks, and where the limits go

For [issue #550](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/550), 2026-12-17. Stacked on
`claude/desktop-lpbf-fast-track` (PR #553). It works beside [issue #549](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/549),
the XY2-100 controller driven from the Pi. This folder doesn't write that controller's driver or firmware. It says
what the firmware must refuse ([`firmware-requirements.md`](firmware-requirements.md)).

Nothing here has run on hardware. Literature claims carry a source, listed with how each was checked in
[`sources.md`](sources.md). Our own judgments are labeled **estimate**.

## The answer

**Yes, the flexibility is worth it for this lab, but the payoff is automation and data, not unusual scan strategies.
The added risk falls on the laser, the optics and the data, not on people, and it can be fenced off below Python:**

| Path | Items before first light and first coupons | Work (estimate) | Parts (estimate) |
|---|---:|---|---|
| RTC4 | 12 | 26.5-52 h, 3-7 working days | $20-40 |
| Issue 549's controller | 14 | 45-89 h, 6-11 working days | $65-130 |

- **What it buys.** Its job is to let an optimizer run the printer. The optimizer writes each plate's conditions
  (power, speed, hatch, per-coupon and per-layer changes); the printer runs them with nobody preparing the job in a GUI;
  and the record shows exactly what ran.
  - Commercial machines can hold many parameter sets on one plate too ([EOS lists over 200 exposure parameters](https://www.eos.info/content/blog/2025/software-openness-in-metal-additive-manufacturing-part-1)).
    What they don't offer is that loop.
  - Every self-driving additive manufacturing (AM) loop we found is extrusion ([BEAR](https://pmc.ncbi.nlm.nih.gov/articles/PMC7148087/),
    [AM ARES](https://doi.org/10.1557/s43577-021-00051-1)) or directed energy deposition (DED)
    ([GRCop-42](https://arxiv.org/abs/2601.17587)). An extended search found no LPBF campaign where an algorithm chose
    each next build and the printer ran it unattended. That's a search result, not a proof of absence.
  - Next in value: per-vector power shaping. Ramping power down at turn points suppresses keyhole pores
    ([Martin 2019](https://doi.org/10.1038/s41467-019-10009-2)), and small coupons are mostly ends and turns.
  - After first coupons: photodiode signals as a cheap screening objective in place of some metallography
    ([Gaikwad 2020](https://doi.org/10.1016/j.addma.2020.101659)).
- **A commercial controller isn't really the alternative.** No closed LPBF controller is sold to bolt onto a
  home-built machine. Open-parameter machines cost far more than the $35,000 cap. EOS's own sensor-driven power
  correction ([Smart Fusion](https://www.eos.info/content/blog/2025/smart-fusion-feedback-loop-control-homogeneous-microstructures),
  which corrects the next layer) comes only inside an annual, per-machine monitoring license
  ([EOS store](https://store.eos.info/products/eos-smart-monitoring)). Every FT-1 option (the RTC4, a JCZ card, issue
  549's controller) needs our own supervisor for the recoat, gas, heat and interlocks anyway. The real choice is which
  layer holds the limits.
- **What it risks.** FT-1's laser can emit only through the hard-wired chain, and the Class 1 box contains 400 W, so a
  software bug can't put the beam on a person. A bug can still:
  - park or crawl the beam: a still keyhole returns an estimated 40-150 W into the used fiber laser (issue 451);
  - lase into a box that isn't inert: the O₂ gate is software only, a fire path with AlSi10Mg powder;
  - record parameters that aren't the ones that ran, which misleads the optimizer.
- **`ftctl` already does more than a typical lab build:**
  - 26 faults, each tested to end in a safe stop;
  - field and back-reflection checks on every layer as released, including a 100 mm/s speed floor;
  - a signed envelope for closed-loop changes;
  - refusal of non-finite powers;
  - an exhaustive check of the chain.
- **What's missing is limits below Python.**
  - A check in the card's own units. A units bug in the conversion passes today's mm/s rule; the check catches it
    ([§5](#5-what-the-committed-programs-ask-of-the-card)).
  - A dry run of each new program on the card.
  - A hardware O₂ permit. The trace analyzer has three alarm relays that nothing uses.
  - A small gate-permit board that cuts the gate on a dwell or a silent host
    ([`gate-permit-board.md`](gate-permit-board.md)). Today a card stuck early in a layer's list lights one spot until
    the overrun check, 1 s past the list's planned end: up to about 5 s on the Ø40 bed and 43 s on the T3.
  - An allow-list on the RTC4 DLL. Commands `ftctl` never declares, such as `laser_signal_on` (on until told off),
    can be called today (A18, about an hour).
  - The committed programs already carry exposures the current rules can't see.
    - Isolated marks of zero or near-zero length (under 1 µm): 16 in the first-coupon build, each lighting one spot
      for about 250 µs at 255 W.
    - About 1,000 short marks a build that average under 100 mm/s while lit.

    Issue 451's study asked for zero-length vectors to be refused on bare-plate jobs. It was built as the 100 mm/s
    floor on every job, which checks only each mark's nominal speed ([§5](#5-what-the-committed-programs-ask-of-the-card)).
- **If issue 549's controller becomes the main path** (Sterling's lean), the protections the RTC4 gives for free move
  into our firmware. Its protocol (PR #556, v1) copies the RTC4's list model and already drops the gate in hardware
  when frames stop. What it doesn't check yet:
  - what's in a list: speeds, powers, positions and delays;
  - which settings can change while armed. That includes the gate's polarity, which is a firmware setting in v1.

  [`firmware-requirements.md`](firmware-requirements.md) has 15 requirements, each with a bench test for before that
  path's first light. v1 covers 5 of them, covers 4 in part, and leaves 6 to add.
- **What to build when:**
  - **Now:** the software-only capabilities (machine-written plates, per-coupon and per-layer parameters, per-vector
    ramps, re-melts, provenance, a database writer), plus the additions marked "before first light" or "before first
    coupons".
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
| 3 | Per-vector power and speed: turn-point ramps, contour and hatch sets, re-melts | Pore- and crack-prone new alloys; small coupons are mostly ends | Now, per vector, if this laser has an analog input (control README §5), else by gate duty cycle | Now |
| 4 | Photodiode (and acoustic emission) as the screening signal, aligned to vectors | Metallography is the slow step of every window map | Later list: MON4 ($1,916) + PicoScope ($3,057) | After first coupons |
| 5 | Layer-to-layer changes inside a signed envelope (modes 1-2) | More conditions per build; recover a bad layer | Written in `ftctl` (§12); needs MON1 or MON4 to be informed | After first coupons |
| 6 | Several alloys on one plate with the doser line | Several compositions per build from small lots | Doser line (~$1,000) and the T3 bed, both later | Later |

## 1. What custom control can do that a closed controller can't (or makes hard)

"Closed commercial" means EOS, Nikon SLM Solutions and Colibrium (Concept Laser) as sold. Aconity3D, the open
commercial option, is noted where it differs. Value ratings are our **estimates**.

| # | Capability | Value for alloy discovery | FT-1 now (RTC4, no sensors) | With the `later` list or issue 549's controller | Closed commercial | Who has done it |
|---|---|---|---|---|---|---|
| C1 | Machine-written plates: an optimizer picks each plate's conditions, nobody prepares the job by hand | **High** | Yes | Same | Per-part parameter sets, set in the build processor. EOS's Parameter Editor comes in an annual per-site plan ([EOS Build](https://store.eos.info/products/eos-build)). Third-party software writes toolpaths through EOS's Toolpath API; an optimizer driving builds unattended isn't documented | Printability maps from single tracks ([Johnson 2019](https://doi.org/10.1016/j.actamat.2019.07.005)); a NiTi map took 10 days of tracks against 2-3 h computed ([arXiv 2304.04113](https://arxiv.org/abs/2304.04113)); Bayesian optimization of AA2024 from 5 starting sets ([Kosiba 2025](https://zenodo.org/records/15301681)); America Makes' open scan-path and machine-control programs, put on a Concept Laser M2 beside the OEM's controls ([ALSAM, Carter 2019](https://utw10945.utweb.utexas.edu/sites/default/files/2019/002%20An%20Open-Architecture%20Multi-Laser%20Research%20Platform.pdf)) |
| C2 | Parameters changed between layers of one build, per coupon | High: more conditions per build | Written: envelope modes 1-2. Without sensors the trigger is a schedule or a person | Informed by MON1 or MON4 | EOS Smart Fusion changes power per micro-vector in the next layer, toward EOS's own gray-value targets, in an annual license. Layer changes of the user's own choosing aren't documented. [Aconity's Python wrapper](https://aconity-control.readthedocs.io/en/latest/overview.html) changes part parameters for the next layer | Layer-wise control from melt-pool area ([Vasileska 2020](https://doi.org/10.2351/7.0000108)); layer-wise power and dwell ([Riensche 2022](https://doi.org/10.1016/j.matdes.2022.111351)) |
| C3 | Per-vector power and speed: turn-point ramps, contour and hatch sets, geometry-based power | Medium-high | Per vector, with `write_da_1_list` between marks (10-bit, 0.4 W steps). Within a vector only by splitting it, against 4,000-command lists: the T3 bars already need about 12,600 commands a layer, so `rtc4.py` must split layers across lists or use the card's circular queue, which isn't written ([§5](#5-what-the-committed-programs-ask-of-the-card)) | Per 10 µs frame in principle, as on the NIST AMMT. In protocol v1 each power step is its own record, so ramps cost list memory here too. A record that ramps power along a mark (not in v1) would make a ramp cost one record | Per region (contour, hatch, skins). Per-vector speed and exposure strategy on an EOS M 290 through EOS's Toolpath API ([Dyndrite](https://develop3d.com/3d-printing/dyndrite-eos-integration/)); per-vector power isn't stated | [Martin 2019](https://doi.org/10.1038/s41467-019-10009-2) (LLNL: an FPGA replaced the scan card's power output); [Yeung 2019](https://doi.org/10.1016/j.addma.2019.100844) (NIST AMMT, power from local geometry); [Kirschbaum 2025](https://arxiv.org/abs/2507.12557) (PANDA 11 with a SCANLAB head: geometric error −62 %, porosity −16.5 %) |
| C4 | In-layer closed loop from melt-pool signals | Low-medium (estimate): it hides the raw window being mapped, though it pays off on parts | No: no sensors, and the RTC4 has no analog input | MON4 + MON10 (Red Pitaya box, about $1,500, estimate) + the export-control answer (control README §12) | None found within a layer. EOS Smart Fusion corrects the next layer from optical-tomography gray values, not the current one (C2) | [Craeghs 2010](https://doi.org/10.1016/j.phpro.2010.08.078) (KU Leuven, FPGA); [Renken 2019](https://doi.org/10.1007/s40964-019-00083-9) (up to 90 % less temperature deviation); [Shkoruta 2021](https://doi.org/10.1115/1.4051588) (RPI, camera); [Yeung 2025](https://doi.org/10.1016/j.addma.2025.105041) (NIST, about 118 µs from measurement to power) |
| C5 | Melt-pool signals as the screening objective | **High**: replaces part of the metallography | No sensors on the `now` list | MON4 photodiode + PicoScope; vectors found from LASERON edges | Monitoring exists (EOSTATE, MPM); raw position-synced access not documented | [Gaikwad 2020](https://doi.org/10.1016/j.addma.2020.101659) (LLNL testbed: pyrometer and high-speed video predict single-track quality) |
| C6 | Logs synchronized to galvo position | Medium-high: training data for models | RTC4: no position trace (`Rtc4Scan.trace()` returns `None`); the planned vectors and the layer marker only | PicoScope with LASERON edges; the controller can report every commanded point (FW-12) | Vendor formats | NIST AMMT datasets ([Lane 2020](https://doi.org/10.6028/jres.125.027)); mirror position at 1 MHz (Martin 2019) |
| C7 | Spot (point) melting, beam wobble | Low for window mapping (estimate) | The RTC4 has `laser_on_list` and a wobbel function, but a still beam breaks the 100 mm/s back-reflection rule | Same | Renishaw's point-and-exposure laser is its standard mode | Mostly electron-beam spot melting; laser oscillation on AlSi10Mg in [Prog. Addit. Manuf. 2024](https://link.springer.com/10.1007/s40964-024-00899-0) |
| C8 | Pre-heat and re-melt scans, custom contours, hatch rotation, islands | Medium: re-melts help crack-prone alloys and blends | Yes, as vectors; the envelope counts re-melts | Same | Mostly available | Common practice |
| C9 | Several alloys or a gradient on one plate | High: several compositions per build | No | The doser line on its bridge lays three alloys a build on FT-1T3 ([`doser-line.md`](../../../doser-line.md)) | Not available; Aerosint's drums on an Aconity MIDI+ are the exception | In-situ alloying from blends on an AconityMINI with a 400 W single-mode fiber laser ([Ewald 2019](https://doi.org/10.3390/ma12101706)); Politecnico di Milano's custom hoppers |
| C10 | Lab database and robot integration | High for autonomy | Software only | Robots belong to the full machine | REST or OPC UA for status and data | BEAR: G-code over OctoPrint, a local database, a Gaussian process |
| C11 | Cost and powder per condition | High: lots are hundreds of grams | Set by the Ø40 bed and the dose, about 0.1 g a layer dispensed (estimate), not by the control. Control adds conditions per plate | | kg-scale fills; reduced-volume kits take a few hundred grams | EPFL's Ø30 station, about 10 g (the lab's claim) |

**The counter-evidence.** Varying power, speed and hatch per coupon needs no custom control. Commercial machines do it
with per-part parameter sets, and Renishaw's lasers expose point by point as standard. Custom control earns its keep in
three places:
- the unattended loop (C1, C2, C10);
- within-vector and per-point power (C3);
- raw, aligned data (C5, C6).

It also costs things a commercial machine doesn't:
- every capability is code students must maintain;
- every new strategy needs a review and a dry run;
- closed-loop software raises the export-control question in control README §12 (ECCN 2B910).

**JCZ and EZCAD, and Aconity.**
- **JCZ's marking boards** (BJJCZ, run by EZCAD) have a TTL gate and no analog power output. So per-vector power
  (C3) would need JCZ's DLC-3DP, the one card the process Pareto found built for powder beds, with four analog outputs
  ([`pareto/process`](../../../pareto/process/README.md)).
- **EZCAD itself** is Windows marking software. It knows nothing of recoating, gas or back reflection, so a JCZ card
  would still sit under `ftctl`, behind a new driver: about 37-40 h (estimate,
  [`pareto/controls`](../../../pareto/controls/README.md)). The open galvoplotter library already drives EZCAD2-class
  boards from Python ([desktop LPBF README](../../../README.md)).
- **Aconity's machines** are the open commercial option. Its API changes part parameters for the next layer, and
  Ewald 2019's in-situ alloying ran on an AconityMINI. Like the other open-parameter machines, it costs far more than
  the cap (estimate).

## 2. Risks, and the safeguards a commercial controller gives that FT-1 must replace

| # | Risk | Can it hurt a person on FT-1? | What `ftctl` does today | What's missing |
|---|---|---|---|---|
| R1 | Software parks or crawls the beam | No: the Class 1 box contains 400 W, and a beam on an aperture's edge trips the 75 °C bimetal switches, which open the chain. **The laser can be hurt:** a still keyhole returns an estimated 40-150 W into the fiber (issue 451) | BR_RULE refuses marks slower than 100 mm/s, or near the lens axis, on the recipe and on each layer as released. RTC_ERROR fires if a list runs 1 s past its plan. BACK_REFLECTION is polled at 5 Hz. The RTC4 lights only during marks, and each list ends at 0 W | The speed check is in mm/s, before the conversion to bits/ms, so a units bug in the conversion passes it (§5 shows one). It checks each mark's nominal speed, so zero-length and very short marks pass it: §5 counts 16 still exposures of about 250 µs and about 1,000 short marks a build that average under the floor while lit. Nothing below Python limits a dwell. The overrun check fires 1 s after the list's planned end, so a card stuck early in a list lights one spot for up to about 5 s on the Ø40 bed and about 43 s on the T3 |
| R2 | Wrong power units or scaling | No: 400 W is contained | `setpoint_pct` clamps to 10-100 % and refuses non-finite values; at start the supervisor refuses a calibration that doesn't rise (`laser_floor_W`). `da()` clamps to 0-1023. The envelope's per-region bands apply when one is signed, and `lasers.py` checks the program against the laser | No always-on ceiling below 400 W. Unchecked until the laser arrives: ANALOG OUT1's jumper (0-10 V or 0-2.56 V), and whether the laser has an analog input at all. No independent power reading until the PicoScope |
| R3 | Comms lost with emission on | RTC4: no. The card finishes or stops the list itself; `stop_execution` or /STOP turns off all laser signals ([RTC4 manual p. 13](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html?page=13)); the chain still governs. **Issue 549's controller:** its list runs from its own memory, and its firmware stops the list 250 ms after the host goes quiet (PR #556) | IO_LINK_LOST (2 s) and the Pi's 5 s watchdog (heaters, vibrator, blower). The safe stop sends `stop_execution`, analog 0 and EMOFF | Nothing drops the gate when the PC dies: EMON stays latched. Untested: what the RTC4's LASERON does through a PC reset. On the XY2-100 path the firmware's watchdogs *are* the scan path's protection, so their bench proof (A6) comes before first light |
| R4 | Bad scan file | No: field limits and the aperture switches | FIELD_LIMIT and BR_RULE on the whole recipe before the purge and on each layer as released. Non-finite values refused. The RTC4 list size and the ±32,767-bit range checked | The field check works in the machine frame, without the card's offsets, swap and flips (control README §1.5). No record ties a program's hash to the coupons it made, and no dry run on the card. **The committed programs carry isolated zero-length marks** (16 in the first-coupon build, 114 in the T3 bars). Each lights one spot for about 250 µs at 255 W, a still exposure the 100 mm/s rule can't see because its nominal speed is 1,250 mm/s (§5) |
| R5 | Lasing into a box that isn't inert | **A fire inside the box is possible** (AlSi10Mg powder in air). The O₂ gate is software only | O₂ start gate before each scan (< 1,000 ppm), O2_HIGH trip at 1,500 ppm, stale-cell and lost-signal checks | No hardware permit. The Series 3000 trace analyzer has three O₂ alarm relays and a status relay, each Form C, rated 10 A at 30 VDC and selectable fail-safe ([maker's datasheet](https://www.process-insights.com/wp-content/uploads/2023/03/Process-Insights_Series-3000_Datasheet_EN_4PP_US_v23.1.pdf)). None is wired |
| R6 | Logged parameters aren't what ran | No, but it misleads the optimizer | HDF5: a row per layer (vector count, planned time, energy), the `/control` records, the count of turned hatch vectors. The released vectors themselves aren't stored | The RTC4 can't report what it executed, and nothing ties a layer's row to the exact program (A5's hash would). Nothing checks it independently until the photodiode and the laser's power monitor are recorded |
| R7 | No validated parameter sets | No; it costs powder and time | Commissioning ladder (lines on the bare plate, then single tracks, then cubes), an Eagar-Tsai window, Edison's review | No machine has validated sets for a new alloy; finding them is the mission. Put a reference-alloy coupon on each plate as a control |
| R8 | No certification; the laser safety officer's asks | People's safety lives here, in hardware and procedures, not in `ftctl` | n/a | Written procedures (PR 505). The emission light is kept: the red EMISSION lamp is wired from the laser's own output (`io-list.csv` L-12, S-15). Lockout is kept (S26). The chain's ISO 13849 performance level is PR 500's. [ISO/ASTM 52938-1:2025](https://www.iso.org/standard/80712.html), the PBF-LB machine safety standard, serves as the checklist |
| R9 | An optimizer, or someone remote, starts lasing | No: emission needs a person at the machine to turn the key and press SAFETY RESET and LASER START | Outside the envelope nothing is applied; mode 2 holds for a person | A review gate for new strategy types, and an always-on limits file the optimizer can't edit |

**Safeguards a commercial machine ships with, and FT-1's replacement:**

| Commercial safeguard | FT-1's replacement | Status |
|---|---|---|
| Class 1 laser product certified to IEC 60825-1 and reported to FDA under 21 CFR 1040.10 | The sealed box and the G9SE chain, approved by BYU's laser safety officer under ANSI Z136.1, with written procedures | Hardware drawn; his asks of Dec 16 kept in the budget; procedures in PR 505 |
| A safety relay or PLC with a performance level from ISO 13849-1 (ISO/ASTM 52938-1 gives the required levels) | The two-channel G9SE-201 chain and its exhaustive contact-level check | Performance-level calculation in PR 500 |
| Lasing gated on chamber O₂ by the machine | Software O₂ gate | Add the hardware permit (A7) |
| The scan card suppresses the laser on a scan-head fault (RTC5 `set_laser_control`) | The RTC4 can't; `ftctl` polls the head at 5 Hz | Issue 549's firmware can read the head's status channel (FW-9) |
| The build processor validates the job | `field.py`, `backref.py`, `envelope.py` | Add the card-unit check, the dry run and provenance (A2, A8, A5) |
| Validated parameter sets for catalog alloys | The commissioning ladder and a reference alloy | Don't exist for new alloys on any machine |
| Vendor-tested software releases and service | The tests in `control/tests/`, all in simulation | Add fault-injection tests and bench proofs on the hardware (A11, A6) |

## 3. Architecture: flexibility at the top, limits at the bottom

**Five rules:**

1. **People's safety never runs through code.** It doesn't today. The G9SE chain opens the laser's own loops, and
   emission needs a person at the machine for the key, SAFETY RESET and LASER START. Keep it that way:
   - no software output may close, bypass or reset the chain (as control README §12 already says for closed loop);
   - the emission lamps run off the laser's own output (A1).

   The Therac-25 is the standing lesson. Its makers removed the hardware interlocks of the earlier models and relied
   on software, and a race condition overdosed patients
   ([Leveson and Turner 1993](https://doi.org/10.1109/MC.1993.274940)).
2. **Each layer is safe whatever the layer above sends it.** The executor's limits don't come from the planner, and
   the board's don't come from the executor.
3. **Limits are data: reviewed, hashed, and enforced at least twice.** They are checked in Python (L2), and again below
   it, in the card's units or the firmware (L1) and on the gate-permit board (L0).
4. **What runs is what was checked, and what ran is recorded:**
   - a dry run on the card for every new program;
   - the program's hash on every coupon;
   - the controller's own report of each layer.
5. **The optimizer moves freely inside boxes that people drew:**
   - the envelope, signed per build (control README §12);
   - the strategy registry, reviewed per strategy type (A10).

```mermaid
flowchart LR
  L4["L4 orchestration<br/>lab database, robots, agents"] -->|asks for a build| L3["L3 planner<br/>PySLM-style programs,<br/>Bayesian optimizer"]
  L3 -->|program + proposals| L2["L2 supervisor: ftctl<br/>limits file, envelope, field,<br/>back reflection, dry run, provenance"]
  L2 -->|checked lists or stream| L1["L1 executor: RTC4 lists,<br/>or issue 549's firmware<br/>(card-unit limits, watchdog)"]
  L1 -->|gate| GPB["L0 gate-permit board<br/>O₂, heartbeat, dwell, motion"]
  GPB -->|gate| LASER["Laser"]
  CHAIN["L0 G9SE chain<br/>E-stop, lid, beam tube, key,<br/>temperature switches"] -->|both interlock loops| LASER
```

| Layer | What it holds | What it refuses, whatever arrives from above | What a bug there can do |
|---|---|---|---|
| L0, hardware | The G9SE chain into the laser's two interlock loops; the Class 1 box; the aperture switches; the emission lamp. New: the gate-permit board | Emission with the chain open (always). New: the gate when the box isn't inert, the host is silent, or the gate has stayed high past T_max (or, at stage 2, the mirrors stopped) | n/a: no software, except stage 2's decoder, which only removes a permit |
| L1, executor | The RTC4 and its lists, or issue 549's firmware | New: marks below the floor or above the ceiling in the card's own units; zero-length marks; points outside the field box. On the XY2-100 path also stopped frames, a silent host, unbounded delays, and setting changes while armed (FW-1 to FW-15) | Mark the wrong vectors inside L0's limits |
| L2, supervisor (`ftctl`) | Sequence, faults, field, back-reflection and envelope checks, logging. New: an always-on limits file, the dry run, provenance, the strategy registry | Programs outside the field, the back-reflection rules, the envelope or the limits; unregistered strategy types; programs whose hash doesn't match their record | Refuse a good build, or stop one |
| L3, planner | Writes programs (PySLM-style generators) and proposals (the optimizer); never touches a device | n/a | Propose bad conditions, which L2 refuses |
| L4, orchestration | Asks for builds, files results in the lab's database | n/a | Queue the wrong build, which a person still has to arm |

**How the optimizer fits.**
- **Between builds (C1):** it picks the next plate's conditions. A registered generator writes the program, L2 checks
  it, a new hash gets its dry run on the card, and a person arms the build.
- **Within a build (C2):** it proposes layer changes inside the signed envelope (mode 2), or asks a person (mode 1).
- **Nowhere:** it can't write the limits file, the firmware's limits block or the board's switches.

**Dry run and simulation.** Three levels, each catching what the one before can't:
1. `python -m ftctl simulate`: the whole build on the simulated machine (exists).
2. **The card dry run (A8):** the real card runs every list with the laser disabled, and each list's time must match
   the plan within 5 %. A units or list error shows up as a time error. On the XY2-100 path the controller runs each list with
   the gate held off at its one choke point (FW-11), and its per-list report (FW-12) is compared with the plan. That
   needs a dry-run mode: protocol v1 runs a list only when armed.
3. **Replay:** recorded builds fed back through the closed-loop planner, offline (control README §12's first step).

**Review gate (A10).** A strategy type is a generator plus what it may vary:
- examples: meander hatch, stripes, islands, contours, turn-point ramps, re-melts, single tracks, point exposures;
- each has tests that run its output through the field, back-reflection and limits checks, a dry-run record, and an
  approval in code review;
- `ftctl` refuses a program whose strategy isn't registered, or whose generator version doesn't match, except in a dry
  run;
- parameter changes inside a registered type, the limits and the envelope need no review: that's where the optimizer
  lives.

**The XY2-100 path.**
- [`firmware-requirements.md`](firmware-requirements.md) lists what the firmware must refuse (FW-1 to FW-15), checked against PR #556's protocol v1, and how to
  test each on the bench.
- The gate-permit board backs it independently, so a firmware bug that defeats the watchdog still ends at the board's
  dwell timer.

## 4. Additions, ranked by risk reduced per hour

Risk reduced is scored 1-5, and hours are a range; both are **estimates**. The score is risk over the hours' midpoint.

**Risk rubric:**
- **5:** removes a path to fire or injury that today rests on software alone, or is the only protection on its path;
- **4:** removes a likely path to laser or optics damage, or to a wrong coupon record;
- **3:** catches a likely error before light;
- **2:** improves detection after the fact;
- **1:** convenience.

The ratio sets the order. The "when" columns set what is required: A13 ranks 14th on the XY2-100 path, below cheaper
items, but it's still required before that path's first light. Data in [`additions.csv`](additions.csv),
table by [`rank.py`](rank.py).

<!-- BEGIN additions -->
| Rank, XY2-100 path | Rank, RTC4 path | Id | Addition | Where | Risk reduced (RTC4 / XY2-100) | Hours (estimate) | Parts (estimate) | When, RTC4 path | When, XY2-100 path |
|---:|---:|---|---|---|---|---|---|---|---|
| 1 | 1 | A1 | Check on arrival that both red emission indicators (the pilot lamp and S1's stack-light tier) run off the laser's own Emission ON output, never a Pi relay | hardware check | 4 / 4 | 1 | $0 | before first light | before first light |
| 2 | 7 | A6 | Bench proof of a dead host, with the chain open so nothing can emit: kill the process and reset the PC mid-list (RTC4), or kill the Pi's process, unplug the link and stall the stream (XY2-100); scope LASERON and the gate | procedure | 3 / 5 | 2-4 | $0 | before first coupons | before first light |
| 3 | 3 | A3 | Field check in the card's frame as well: the offsets, swap and flips applied, as the card will see the point | ftctl field.py | 3 / 3 | 1-3 | $0 | before first coupons | before first coupons |
| 4 | 4 | A2 | Card-unit check: after the conversion, re-check every mark's speed (bits/ms) against the floor and every power (DAC counts) against the ceiling with constants from the limits file, not Config; refuse zero-length marks and any lit run that averages under the floor (its length over marks plus delays), laser, polygon and mark delays beyond their bounds, and laser_on_list or wobble unless a registered strategy allows them | ftctl hw/rtc4.py and hw/rtc5.py; issue 549's driver | 4 / 4 | 2-4 | $0 | before first light | before first light |
| 5 | 5 | A4 | Planner drops or merges marks shorter than about two spot widths | process/scan_program.py | 2 / 2 | 1-2 | $0 | before first coupons | before first coupons |
| 6 | 6 | A5 | Provenance: the program's sha256, the generator's commit, the limits file, the envelope, the laser calibration and the DLL or firmware version in every build file and coupon record; a program whose hash doesn't match its record is refused | ftctl logger.py and supervisor.py | 4 / 4 | 2-4 | $0 | before first coupons | before first coupons |
| 7 | 8 | A7 | Hardware O2 permit: one of the Series 3000's alarm relays (fail-safe, at the 1,500 ppm trip) through an interposing relay into the gate path, ANDed with the trace valve being open; until wired, the operator reads the analyzer before LASER START (written procedure) | hardware + procedure | 4 / 4 | 3-5 | $20-40 | before first coupons | before first coupons |
| 8 | 10 | A9 | An always-on machine limits file: power ceiling, speed floor and ceiling, longest continuous LASERON per bed, shortest mark, energy a layer, field per state and bed; hashed, changed only by review, read by ftctl and, on the XY2-100 path, written into the firmware at boot | ftctl config.py; issue 549's firmware | 3 / 4 | 3-6 | $0 | before first coupons | before first coupons |
| 9 | 13 | A14 | Host heartbeat into the gate-permit board through a charge-pump input: a toggled spare bit of the RTC4's output port (RTC4 path) or a Pi output through a USB GPIO adapter (XY2-100 path); a stuck or silent host drops the permit | ftctl + gate-permit board | 2 / 4 | 3-6 | $5-20 | after first coupons | before first light |
| 10 | 9 | A8 | Dry run of each new program on the card with the laser disabled: every list's time on the card within 5 % of the plan, logged under the program's hash | ftctl supervisor.py and commission.py | 4 / 4 | 4-8 | $0 | before first coupons | before first coupons |
| 11 | 11 | A10 | Strategy registry and review gate: a new strategy type (generator, tests, dry-run record) needs code review; parameter changes inside a registered type, the limits and the envelope don't | ftctl + repository (CODEOWNERS) | 3 / 3 | 3-6 | $0 | before first coupons | before first coupons |
| 12 | 12 | A11 | Fault-injection tests: a fake card that crawls, hangs mid-list or gets units wrong; a serial port that drops; a stalled controller stream | ftctl tests | 3 / 3 | 4-8 | $0 | before first coupons | before first coupons |
| 13 | 14 | A12 | Gate-permit board, stage 1: an AND of the O2 permit (A7), the host's heartbeat (A14) and a dwell timer on LASERON, latched off until a manual reset | hardware | 3 / 5 | 8-16 | $40-70 | before the first unattended build | before first light |
| 14 | - | A13 | Issue 549's firmware (PR #556): check each list's contents when it's loaded (speed floor, zero-length marks and slow lit runs, power ceiling, field box, delay bounds), hold the limits in flash where the host can't write them, refuse CONFIG and correction changes while armed, set the gate's polarity in hardware; protocol v1 already drops the gate when frames stop | issue 549's firmware | n/a / 5 | 8-16 | $0 | n/a | before first light |
| 15 | 15 | A16 | Independent check of what ran: the laser's power monitor and the photodiode on the PicoScope against the commanded power per vector | ftctl + MON4 and MON8 (later list) | 2 / 2 | 6-10 | $0 | after first coupons | after first coupons |
| 16 | 16 | A15 | Gate-permit board, stage 2: decode the XY2-100 stream and cut the gate when the position words stop changing for more than ~1 ms while LASERON is high | hardware | 3 / 4 | 16-24 | $15-30 | after first coupons | after first coupons |
| 17 | 17 | A17 | Local-first database writer: each build file written to disk first, then synced to the lab's database, so a build never waits on the network | ftctl | 1 / 1 | 6-10 | $0 | after first coupons | after first coupons |
| - | 2 | A18 | DLL allow-list: wrap the RTC4 DLL so only the functions ftctl declares can be called. Today load_dll4 returns the raw DLL, so laser_signal_on (on until told off), laser_on_list (up to 655 ms on one spot) and set_wobbel are one attribute away; a test fails if any of them is declared | ftctl hw/rtc4.py and hw/rtc5.py | 3 / n/a | 0.5-1 | $0 | before first light | n/a |

- **Before first light or first coupons, RTC4 path:** 12 items, 26.5-52 hours (about 3-7 working days), $20-40 in parts (estimates).
- **Before first light or first coupons, XY2-100 path:** 14 items, 45-89 hours (about 6-11 working days), $65-130 in parts (estimates).
<!-- END additions -->

**Before first coupons, in order:**
1. **On arrival:** A1. Two quick ones besides: confirm the trace analyzer's alarm relays and set one fail-safe at
   the 1,500 ppm trip (A7), and run the dead-host bench proof (A6).
2. **Before first light:** A2. On the RTC4 path also A18; on the XY2-100 path also A12 stage 1, A13 and A14.
3. **Before first coupons:** A3-A5 and A7-A11.

**After first coupons:**
- A12 on the RTC4 path, before the first unattended build;
- A14, A15 and A16 with the `later` list's PicoScope and photodiode;
- A17 with the lab database.

## 5. What the committed programs ask of the card

[`program_limits.py`](program_limits.py) loads each committed program (`../../process/out/*.npz`) and writes
[`out/program_limits.csv`](out/program_limits.csv) and this table.

<!-- BEGIN program-limits -->
| Program | Layers | Longest LASERON (ms) | Slowest mark (mm/s) | Highest power (W) | Longest mark (mm) | Zero-length marks (under 1 µm) | Marks under 50 µm | Polylines lit at under 100 mm/s on average | Longest still exposure (µs) | Most RTC4 commands in a layer (of 4,000) | Most energy in a layer (J) | Layers failing the card-unit check |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `build_first_coupons_15mm.npz` | 500 | 35.2 | 800 | 255 | 9.4 | 0 | 0 | 0 | 0 | 1,286 | 320 | 0 |
| `build_t3_three_bars_11mm.npz` | 366 | 292.7 | 800 | 255 | 103.8 | 114 | 1,485 | 820 | 260 | 12,606 | 8,412 | 0 |
| `build_t3_two_bars_11mm.npz` | 366 | 50.3 | 800 | 255 | 62.5 | 0 | 2 | 0 | 0 | 7,784 | 5,598 | 0 |
| `rung1_bare_plate.npz` | 1 | 40.2 | 250 | 300 | 10.0 | 0 | 0 | 0 | 0 | 68 | 48 | 0 |
| `rung1_bare_plate_over300W.npz` | 1 | 40.2 | 250 | 400 | 10.0 | 0 | 0 | 0 | 0 | 28 | 30 | 0 |
| `rung2_single_tracks.npz` | 1 | 14.8 | 620 | 255 | 9.0 | 0 | 0 | 0 | 0 | 72 | 25 | 0 |
| `rung2_single_tracks_over300W.npz` | 1 | 14.8 | 620 | 355 | 9.0 | 0 | 0 | 0 | 0 | 52 | 27 | 0 |
<!-- END program-limits -->

Each program is checked as the supervisor would load it, with its hatch turned toward the lens axis. The polygon
delays count as laser-on, since the RTC keeps the laser on through them (RTC4 manual pp. 16-22). The table shows four
things:

- **A dwell timer can be tight on the Ø40 bed but not on the T3.**
  - No committed Ø40 program holds LASERON high for more than about 50 ms (50.2 ms, a contour). A timer that cuts the
    gate after 100 ms would never trip on a good Ø40 program.
  - It would cut a parked beam 10 to 50 times sooner than the supervisor's overrun check. That check fires 1 s after
    the list's planned end, and a Ø40 layer's list runs about 4 s (a T3 layer's, 39-42 s).
  - The T3 bars' contours run 293 ms. So the timer's setting belongs in the limits file, per bed. A check that the
    galvo position is changing (decoding the XY2-100 stream) is the tighter test for any program.
- **The programs carry still exposures that nothing refuses.** The hatch generator leaves isolated zero-length
  marks: hatch lines that only touch a corner of the hatch area.
  - In the first-coupon build all 16 are hatch, at the corners of the two 5 mm cubes, 0.14 mm inside each edge, on the
    layers where the rotation passes a line through the corner. They are about 1 µm long rather than exactly zero.
    The T3 bars have 102 as written and 114 after the turn, 36 of them exactly zero.
  - The programs' own delays are 250 µs laser-on and 500 µs laser-off, after a jump delay (350-700 µs, scaled to the
    jump) meant to let the mirrors settle. So each of these marks lights one spot for 250-260 µs at 255 W, with the
    mirrors still.
  - Short marks do much the same. Every lit run is lit for its marks' time plus 250 µs (the off delay minus the on
    delay), so a mark under about 29 µm at 800 mm/s averages under 100 mm/s while lit. The first-coupon build has
    2,137 marks under 50 µm, and 1,017 lit runs that average under the floor. The T3 bars have 820. This is a
    first-order model: the mirrors lag the command by the tracking error, so the light is smeared over the run (an
    estimate).
  - Issue 451's back-reflection study asked for "a refusal of zero-length vectors or dwells over 10 ms above 50 W on
    bare-plate jobs". It records that as done by the 100 mm/s floor, which `ftctl` applies on every job.
    - The floor checks each mark's nominal speed, 1,250 mm/s here.
    - The 1 µm marks also pass the direction check, at 113-117°, and the direction check skips exactly-zero ones
      (`L > 0`).

    So none of these is refused.
  - A still keyhole is issue 451's worst case, a cat's eye that its model puts at up to 150 W into the fiber core.
    Whether 250 µs of that at a time harms this laser is unknown; it's the same question to IPG as the rest of
    issue 451.
  - The fix is cheap. The planner should drop or merge marks shorter than about two spot widths (A4). The card-unit
    check (A2), and FW-5 on issue 549's controller, should refuse zero-length marks and any lit run that averages
    under the floor.
- **The T3 bars don't fit the RTC4's list memory.** One T3 layer needs about 11,600 list commands as written, and
  12,600 once the hatch is turned toward the axis. The card holds two lists of 4,000. `rtc4.py` refuses such a layer
  ("split the layer across both lists: not implemented").
  - That doesn't touch first coupons: the Ø40 program peaks at 2,558.
  - But the T3 bed needs list splitting or the RTC4's circular-queue mode (manual p. 44).
  - Issue 549's controller loads lists too, at 12 bytes a record (protocol v1). A T3 layer would take about 150 KB, so
    two lists fit in the RP2350's 520 KB of RAM (estimate), and v1 refuses a list too long for memory (`TOO_LONG`).
    Per-vector power ramps would add records on either path.
- **A units bug in the conversion gets past today's speed check, and the card-unit check catches it.** In the
  demonstration, a conversion that divides by 10⁶ instead of 10³ leaves the recipe's 800-1,250 mm/s intact. `backref`'s
  mm/s rule passes all of layer 0, but the card would mark at 0.8-1.25 mm/s: a crawl. Converted back with constants
  that don't come from `Config` (the field's half-width and the DAC's full scale), all 492 of layer 0's marks fail the
  floor, as the supervisor loads it (hatch turned). With no bug, every layer of every program passes.

## Files

| File | What it is |
|---|---|
| [`README.md`](README.md) | this answer |
| [`sources.md`](sources.md) | every source, with how it was checked |
| [`additions.csv`](additions.csv), [`rank.py`](rank.py) | the ranked additions and the script that orders them and writes §4's table (`--check` for a stale table) |
| [`program_limits.py`](program_limits.py), [`out/program_limits.csv`](out/program_limits.csv) | §5's numbers and the card-unit check (`--check` for a stale table) |
| [`firmware-requirements.md`](firmware-requirements.md) | what issue 549's controller must refuse, with bench tests |
| [`gate-permit-board.md`](gate-permit-board.md) | the independent board between the controller's gate and the laser |
| [`../tests/test_custom_control.py`](../tests/test_custom_control.py) | fails if either generated table is stale, or if the card-unit check stops catching the units bug |

## Done and not done

Done:
- the answer;
- the capability and risk tables, and the commercial-safeguard table;
- the architecture;
- the ranked additions, with their data and script;
- the program measurements, with the card-unit check and its demonstration;
- the firmware requirements and the gate-permit board;
- sources, each checked.

Not done:
- **Nothing written into `ftctl` itself.** The additions are ranked with their hook points, but PR 510 is changing
  `ftctl` today, so the code goes in a follow-up.
- **No live prices for the board:** Digi-Key's API returned 401 to this run.
- **No hardware run of anything.**
- **Found, not fixed:** the control README (§4) cites rows CL-01 to CL-08 in `io-list.csv` for the closed-loop
  lines, and `io-list.csv` has none.
