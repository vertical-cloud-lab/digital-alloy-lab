# FT-1 maintenance plan and spares (first year)

For FT-1 as drawn in [`../fast-track/`](../fast-track/README.md), with the changes in
[`causes.csv`](causes.csv). Each check names the cause it guards against (the ids in `causes.csv`). The
times are estimates for one trained person. Checks marked *ftctl* are meant to run in the supervisor,
so the operator only reads the result. Most of them are changes still to be written
([`control/`](../fast-track/control/README.md) has the faults they hook into).

## Daily, on days the machine runs

FT-1's builds take hours, so a day may hold several. These checks are once a day.

| Check | Cause | Time |
|---|---|---|
| Start of day: the room O₂ monitor reads about 20.9 % and its self-test passes | X2, G3 | 1 min |
| Chiller or cooling loop on, at its setpoint, and flowing before the laser is switched on (*ftctl*) | C1 | 2 min, plus warm-up |
| Count full argon cylinders against the day's builds; order more before the last spare is on the manifold | G5 | 2 min |
| Read the HEPA's pressure drop and yesterday's build log; act on anything flagged | G1, all | 5 min |
| Before the day's work, with the laser off: the interlock chain's proof test; open the E-stop, the key, the lid and the beam tube one at a time and check that the chain opens each time and re-arms (`commission.chain_proof_test`, [control §2.2](../fast-track/control/README.md#22-the-contact-level-check-python--m-ftctl-interlock)). In a series chain a stuck contact shows only when its own device is opened alone (14 of 14 in the contact model), and normal use opens only the lid and the key | L3 | 3-5 min |
| End of day: laser off and keyed off, argon closed at the cylinders, powder and waste in closed, labeled metal containers | X2, G5 | 5 min |

## Every build

**Before**

| Check | Cause | Time |
|---|---|---|
| Fit a clean cover slide under the window. The lid is open anyway, and the flow purge takes 3-5 min. Clean the old slide with isopropanol and lens tissue, look at it against a light, and scrap it if it is pitted or has burned-in spots | O1, O2 | 5 min |
| Look at the blade's silicone cord along its length; cut a new one from stock at any nick | R1, R2 | 2 min |
| Vacuum the gap around the plate, then run the piston through its full stroke and read the stage's current (*ftctl*) | P1 | 5 min |
| Powder: a dried lot, sealed until now, with its time in air logged; dose calibrated for this lot (`commission.dose_calibration`) | H1, H2 | 5 min (the drying runs overnight, ahead of time: 2 h at ~200 °C under vacuum in a cycle started the evening before, fast-track README §3.3, #492) |
| Argon: the manifold's pressure transducers show the build's argon plus 30 %, with a full cylinder standing by (*ftctl*) | G5 | 1 min |
| Cooling: flow and supply temperature in range (*ftctl*) | C1 | 1 min |
| The plate is bead-blasted (matte, with no mirror image of a lamp), never polished, as-machined or ground; first layers go on powder ([back-reflection analysis](../analysis/optics/back-reflection/README.md) §5.4-5.5) | L2 | 1 min |
| Arm: *ftctl* reads every contact in the interlock chain and names any that is open, and won't arm with the laser's STA bit 3 (high back reflection) set | L3, L2 | automatic |
| Purge: close the vent at +10 mbar and watch the box pressure for 60 s (pressure decay); then purge to the O₂ target, and *ftctl* checks that the trace and percent-range sensors agree | G4, G3 | 6-8 min, mostly waiting |

**During** (*ftctl* stops or pauses the build and logs the reason): O₂ in the box; window-ring temperature,
trended per layer, not only against the 55/65 °C limits; box air; the recoater stage's position error and
current on every stroke; the piston's current; cooling flow; and a layer-camera frame after each spread,
checked for bumps (curl) and bare patches (short feeds).

**If the build is held** (an interlock trip, a cooling fault, an argon changeover, a power cut on the UPS, or a
software stop; causes L3, C1, G5, F1, S1): keep the argon flowing and the plate at temperature, clear the
fault, look at the last camera frame, re-home the stages, recoat once by hand if the layer looks short, and
resume. Note the layer and the length of the pause in the build log. The pause is not what spoils the metal:
AlSi10Mg kept its tensile properties after 1 h and 24 h pauses
([NASA MSFC, 2020](https://ntrs.nasa.gov/citations/20205003678)) and after 1-10 h pauses, though not 16 h
([Moser et al. 2024](https://doi.org/10.1007/s40964-024-00641-w), read through
[Edison](edison/design-for-uptime/answer.md)). It leaves a mark at that layer, which shortens as-built fatigue
life, so mark held builds and keep them out of fatigue tests unless the mark is machined away.

**After**

| Check | Cause | Time |
|---|---|---|
| Cool under argon; log the HEPA's pressure drop | G1 | automatic |
| Recover and sieve the powder in the glovebox or with a respirator and nitrile gloves; ground the containers; never clear powder with compressed air | H1, X2 | 20-40 min |
| Wipe the box down wet; collected fines go in a labeled, closed metal container | X2 | 15 min |
| Log any stop in [`downtime-log.csv`](downtime-log.csv) ([below](#the-downtime-log)), and anything else unusual in the build log | all | 2 min |

## Weekly, or every 10 builds

| Check | Cause | Time |
|---|---|---|
| Inspect the window's top face, the door gasket and the rod's O-ring gland; clean | O2, G4 | 15 min |
| Check the fiber's route (no bend tighter than 200 mm), its connector cap, and the coolant level and strainer | L2, C1 | 10 min |
| Trace analyzer: zero check on dry argon; the room O₂ monitor's self-test | G3 | 10 min |
| Plot the HEPA's pressure drop against builds; plan the change before it reaches the limit. A clean HEPA reads about 0.25 kPa (1 in. of water); take the limit from the element's rated final pressure drop ([ED-CR](edison/component-reliability/answer.md)) | G1 | 5 min |
| Count the spares against the list below; reorder anything used | all | 5 min |
| If software changed: a fresh disk image of the PC and the Pi's SD card | S1, S2 | 15 min |

## Monthly

| Check | Cause | Time |
|---|---|---|
| Laser power into the calorimetric dump (parts.csv L9) at three settings, against the log | L1 | 30 min |
| Focus ladder and a scanner grid on a bead-blasted witness plate (the correXion check). Keep a ladder plate level, or tilt it with its normal leaning away from the lens axis; never toward the axis or sideways. A polished plate tilted 10° toward it can return up to 217-225 W into the laser's fiber, and the melt pool on a plate tilted sideways 23 W ([back-reflection analysis](../analysis/optics/back-reflection/README.md) §5.4-5.5, [§10.3](../analysis/optics/back-reflection/README.md#103-power-into-the-fiber-from-the-plate)) | O1, O3, L2 | 30 min |
| Bump-test the room O₂ monitor with its kit (parts.csv S23) | G3, X2 | 10 min |
| A slow leak test: hold the closed box at +10 mbar for 10 min and log the decay | G4 | 15 min, mostly waiting |
| Heater leads: strain relief and insulation; check each thermocouple against a reference | P2 | 15 min |

## Every six months, and at a year

- A span check of the trace analyzer against a certified low-O₂ gas; replace the cell if it is slow or off (G3).
- The chiller's coolant and filter, to its maker's schedule (C1).
- At a year: put the logged event counts and times into [`model-inputs.csv`](model-inputs.csv) in place of
  the estimates, as in the next section, then rerun [`availability_model.py`](availability_model.py).

## The downtime log

Every stop that takes FT-1 out of service gets a row in [`downtime-log.csv`](downtime-log.csv), including the
monthly and six-monthly checks (X3) and stops that end with a held build resumed. The daily, per-build and
weekly checks are part of running and get no row. The columns are the quantities the model uses, so a year of
rows can replace the estimates.

| Column | What goes in it |
|---|---|
| `date` | the day the stop began (YYYY-MM-DD) |
| `build_id` | the build that was running, or blank |
| `cause_id` | the cause's id in `causes.csv` (G1, X3 and so on); `NEW`, with a note, if none fits |
| `during_build` | 1 if a build was running when it stopped, otherwise 0 |
| `build_lost` | 1 if that build was scrapped; 0 if it was held and resumed, or if none was running |
| `hands_on_h` | working hours the machine was out of service for the work itself (diagnosis, repair or the check), at most 8 a working day, and not person-hours |
| `wait_service_d` | working days spent waiting for a person: a trained operator, EHS, Facilities, IT or a maker |
| `wait_for` | who that wait was for |
| `wait_parts_d` | working days spent waiting for a part. Each day of waiting goes in one of the two wait columns, not both, because the model adds them |
| `part`, `part_cost_usd` | the part replaced, if any, and what it cost |
| `notes` | anything else, such as the layer a held build resumed at |

At a year, count the working days the machine was up (R): the year's working days, less the days down in the
log. A row's days down are `hands_on_h` / 8 + `wait_service_d` + `wait_parts_d`, as in the model. The model
treats every working day the machine is up as a day of running, whether or not a build ran, so R counts those
days too. Then, for each cause with k rows:

- `rate_lo` and `rate_hi`: the 10th and 90th percentiles of a gamma distribution with shape k + 0.5 and scale
  1 (in a spreadsheet, `GAMMA.INV(0.1, k + 0.5, 1)` and `GAMMA.INV(0.9, k + 0.5, 1)`), times 250 / R. This is
  the Jeffreys interval for a Poisson rate, per 250 days of running; for a cause not seen at all, the model's
  lognormal fitted to it errs high. The scheduled checks (X3, `calendar` = 1) are different: the schedule sets
  their count, not chance, so set both to a narrow range around the number done in the year (13-15 for 14).
- `fix_h_lo` and `fix_h_hi`: the 10th and 90th percentiles of `hands_on_h`.
- `p_service`: the share of the rows that waited for a person; `service_d_lo` and `service_d_hi`: the 10th and
  90th percentiles of those waits. `p_parts`, `parts_d_lo` and `parts_d_hi` the same way, for parts.
- `kills_build`: the share of all the cause's rows with `build_lost` = 1 (the model applies it to every
  event). `during_build` isn't a model input, but it shows how many stops a hold saved.

With fewer than five rows for a cause, keep the estimated time ranges unless the log falls outside them.

## Filter change (when the pressure drop reaches its limit)

The HEPA holds aluminum condensate: fine, oxide-poor particles that can ignite when they meet air. The change
needs a written procedure agreed with EHS (environmental health and safety) before the first aluminum build,
as the design already says ([`analysis/argon/`](../fast-track/analysis/argon/README.md) §3.6 and §8). What the
procedure has to settle:

- **Two people, PPE, no ignition sources,** a Class D extinguisher or dry sand to hand, the work area
  cleared of other combustibles.
- **Bag-out under argon:** the element leaves its housing into a bag or sealed can without being opened
  in air (the design plans this; a Velo3D patent, [US20230150204A1](https://patents.google.com/patent/US20230150204A1/en),
  encases each filter in a canister isolated from the outside air).
- **Passivation or disposal:** slow, controlled oxidation, or immersion. Water on aluminum gives off hydrogen.
  In 2023, at an LPBF machine maker in Shanghai, water sprayed on aluminum dust in a dust-collector filter
  made hydrogen, and water poured on the hot filter set off a second deflagration; two people died ([Dust
  Safety Science](https://dustsafetyscience.com/?p=16940)). An SLM Solutions patent
  ([EP2992942B1](https://patents.google.com/patent/EP2992942B1/en)) gives flooding the filter with water
  before it is opened as the usual practice with combustible powder, so a procedure that does this must vent
  the hydrogen. Pick the method with EHS and the waste contractor.
- **Bonding and grounding** of the housing, the bag or can, and the person.

Time: Edison's planning allowance is 1-4 h for the change, plus passivation from hours to overnight (an
estimate). NIST's filter changes on its EOS M270 took about an hour with two people
([TN 1801](https://doi.org/10.6028/NIST.TN.1801)). The model assumes 0.5-2 h once the procedure is written
and practiced, with the bagged element passivated away from the machine while it runs. With a settling trap
ahead of the HEPA, and the change called by pressure drop rather than by the calendar, the model takes 2-8
changes per 250 days of running (an estimate).

## Spares to keep

Prices are from [`parts.csv`](../fast-track/parts.csv) where it has the part, otherwise estimates.

| Spare | Qty | Each | Total | Source | Causes |
|---|---:|---:|---:|---|---|
| Cover slides, Ø100 × 1 mm fused silica, JGS2 (WaferPro) | 20 | $24.50-30.00 | $490-600 | parts.csv L8bp1 | O1 |
| Chamber window, Ø100 × 5 mm fused silica, NIR II coat (Edmund 29-606) | 1 | $905 | $905 | parts.csv L8b | O2 |
| f-theta lens, f = 254 mm, used; none needed if the spare scan head comes with an f = 254 mm objective | 1 | up to $540 | $0-540 | parts.csv L4 | O2 |
| Scan head, used (SCANLAB hurrySCAN 25) | 1 | $1,286-1,360 | $1,286-1,360 | parts.csv L3 | O3 |
| Scan card, used (SCANLAB RTC4 PCIe) | 1 | $400 | $400 | parts.csv L5b | O3 |
| XY2-100 cable and ±15 V supply | 1 | $60-150 | $60-150 | estimate | O3 |
| Single-mode fiber laser, 200-500 W, used, tested on arrival | 1 | $1,300-5,000 | $1,300-5,000 | parts.csv L1b, L1d, L1g, L1h | L1, L2 |
| Tongue switch with key (Omron D4NS-2CF + D4DS-K1) | 1 | $111 | $111 | parts.csv S5 | L3 |
| Safety relay (Omron G9SE-201) | 1 | $200-300 | $200-300 | estimate | L3 |
| HEPA elements | 2 | $50-150 | $100-300 | estimate (parts.csv G4 is housing and element) | G1 |
| Box fan (ebm-papst 4414 F) | 1 | $54-75 | $54-75 | parts.csv E7 | G2 |
| Trace-analyzer cell | 1 | $300-600 | $300-600 | estimate | G3 |
| Door gasket, O-rings, fittings | 1 set | $50-150 | $50-150 | estimate | G4 |
| Silicone cord, 3 mm | 1 length | $20-50 | $20-50 | estimate | R1 |
| Plate (bead-blasted) and well block, made with the first batch; fiberglass rope | 1 | $250-650 | $250-650 | estimate | P1 |
| Cartridge heaters, 24 V 50 W (LulzBot KT-CP0013) | 2 | $20-30 | $40-60 | parts.csv H1 | P2 |
| Thermocouples, type K | 2 | $15-30 | $30-60 | estimate | P2 |
| Hopper and blade clamp, made | 1 | $80-200 | $80-200 | parts.csv M3 | H2 |
| Sieve screen | 1 | $50-150 | $50-150 | estimate | H1 |
| Raspberry Pi 5 with SD card | 1 | $100-140 | $100-140 | parts.csv C2 | S1 |
| MCC 134 or MCC 128 HAT for the Pi | 1 | $153-199 | $153-199 | parts.csv C3 (note) | S1 |
| SSD for the PC's disk image | 1 | $50-100 | $50-100 | estimate | S2 |
| **Total** | | | **$6,000-12,000** | | |

Without the second laser, scan head and card, the spares come to $3,000-5,500. Those three are worth
buying once the first set is proven, because each is a used part with a long or uncertain replacement time
(see the ranking in [`README.md`](README.md)).

Consumables, not counted above: argon (two or three size-300 cylinders per three-bar build once-through,
parts.csv G2b), isopropanol and lens tissue, nitrile gloves, respirator cartridges, and bags or cans for
filter waste.

## One-time changes that are not spares

These are in `causes.csv` with the spares, at the same prices. With them, all the changes come to $9,500-24,000
($9,742-24,157 before rounding).

| Change | Cost | Causes |
|---|---:|---|
| UPS on the PC, Pi, stages, O₂ and heater control (the Eaton 5PX1500RTG2 drawn for [PR 266](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/266)'s machine), and hold-and-resume in ftctl for interlock, cooling, argon, power and software stops | $1,138-2,707 | F1, L3, C1, G5, S1 |
| Pressure transducers on the argon manifold, a pre-build gas check, an automatic changeover | $1,000-2,500 | G5 |
| Pressure-drop gauge across the HEPA and a settling trap ahead of it | $175-400 | G1 |
| Box-pressure transmitter for the pressure-decay check | $100-250 | G4 |
| Cooling flow switch and supply and return temperatures; a spare pump or a second used chiller | $300-2,900 | C1 |
| Breakaway blade mount, a cover over the recoater stage, a low stall-current limit | $150-450 | R3 |
| Certified low-O₂ span gas | $150-300 | G3 |
| Fiber tray holding a 200 mm bend | $50-100 | L2 |
| Room temperature and humidity logger; sealed jars and desiccant for dried lots | $150-450 | F2, H1 |
| Dust hazard analysis, procedures and an incident plan, agreed with EHS and the laser safety officer | $0-500, mostly staff time | X2 |
| Spares of the made parts from the first batch, stock and fasteners on hand, and shop time booked ahead, for first-year design faults | $500-1,500 (estimate) | X4 |
| Three trained operators and checklists in ftctl's arming sequence | 20-40 person-hours | X1 |
| The checks above scripted in ftctl, and the recoater's stroke log and camera check | software | X3, S1, R2 |
| The Pi's root file system read-only (an overlay), with logs written to the PC, so the SD card doesn't wear out; a cloned spare card | software, and a spare card in the spares | S1 |
