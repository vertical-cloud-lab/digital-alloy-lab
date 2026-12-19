# FT-1's two Zaber stages: what they need and what could replace them (issue 483)

**Sat Dec 19:** Sterling bought the used X-LSM150A (option H's recoater) on Dec 18 as the hedge. The piston is
BYU-built. [Section 5](#5-a-byu-built-recoater-and-the-january-tests-dec-19) designs a BYU-built recoater that could
replace the Zaber, and plans the January tests that decide between them. The design and the tests are in
[`byu-recoater/`](byu-recoater/README.md). Its recommendation is to keep the Zaber now and build the BYU stage
later, in place of the X-LSM150B upgrade. The base plan has $787 of headroom today, so holding both stages
through January would put FT-1 $930 over the cap. The January bake-off runs only if that room is found first.

**Updated Thu Dec 17, about 05:30 UTC.** The first answer (questions 1, 2 and 4, and the order rows) went up at
03:50 UTC. Since then:

- question 3: sensors and the loop simulation ([section 3](#3-sensors-and-the-loop-simulation));
- a second round of live reads, which found a used X-LSM150A (now option H);
- a counter-spring for the Thorlabs bridge;
- **the CAD fit checks for A and B** ([`cad/fit_check.md`](cad/fit_check.md)). A fits on the Ø40 bed with no clashes,
  and its three bridge pieces are drawn with holes. The rod's offset loads the Thorlabs stage with a moment, which
  sets where the spring hooks on and caps the recoater's crash force at 5 N.

## The answer

- **Neither stage needs absolute accuracy.**
  - **Piston:** each 30 µm layer is the difference between two steps, so the piston needs step-to-step precision of a
    few µm. Where it sits in absolute terms doesn't matter.
  - **Recoater:** the blade strikes every layer along the same path, so a bow in its travel cancels out. What matters
    is that the blade comes back to the same height every stroke.
  - Zaber's own specs are precise but not accurate: the X-VSR20A is 50 µm accurate with <1 µm repeatability.
  - Details are in [`requirements.csv`](requirements.csv) and [section 1](#1-what-each-stage-has-to-do).
- **Spend the card on the recoater, and bridge the piston with Thorlabs.**
  - **Zaber order on Sterling's card:** the X-LSM150B-E03 recoater, exactly as drawn, with its 48 V supply and
    X-USBDC adapter. That's about $3,000 before tax and shipping, read live at 03:19 UTC.
  - **Thorlabs order on the card:** the KMTS50E/M bundle (MTS50/M-Z8 stage, KDC101 controller and supply), about
    $2,000. It showed "Available Today" at 03:44 UTC.
  - These are two vendors and two transactions, each under the $3,500 limit, so it isn't a split.
  - The piston layout is already drawn in `cad/ft_model.py` (`piston="thorlabs"`), and the lean plan of Dec 12 chose
    the same pair ([`../lean/README.md`](../lean/README.md#piston-stage-thorlabs-with-one-o-ring)).
- **Add an 8 N spring lifting the bridge's rod-end block (new, from the loop simulation).**
  - With one O-ring, the seal's drag (about 8 N) and the 4.2 N lifted nearly cancel. The stage then sometimes pushes
    and sometimes pulls, and the platform shifts within the stage's backlash.
  - The simulation gives 1.35 µm RMS layer error, with a worst layer of about 6 µm in a 20 mm build. With the spring
    the stage always pulls, giving 0.71 µm RMS and a worst layer of 2.4 µm (model).
  - The spring costs about $10-20 and goes on with the bridge pieces next week. The worst-case load on the stage
    stays about 25 N, against the 35 N gate.
- **First coupons: about Tue Jan 26 - Wed Jan 27, against about Thu Feb 4 for the requisition.** The requisition's
  date is Tue Feb 9 at the high end of the lead, and Tue Feb 16 if it takes 3 weeks to reach Zaber.
- **It costs less, too:** about $5,500 for both stages and the bridge's pieces, against about $6,000 for the two
  Zabers (both before tax).
- **Why the recoater gets the card money:**
  - It lives inside the argon box, at 37-39 °C and in powder.
  - Its deck (MK-01), blade arm, shield and cordset gland are all drawn around the X-LSM150B.
  - The piston sits outside, under the box floor, at about 27 °C, with room around it and a drawn alternative.
  - A cheap or bridged piston is far easier to fit, measure and swap later than a cheap recoater.
- **The bridge's limits:**
  - **44 N:** enough for the Ø40 bed with one O-ring in the gland, not for the T3 bed's stack with two.
  - **Moment (from the CAD check):** the rod sits 42 mm from the stage's lead screw, so each newton on the rod puts
    0.042 N·m on the carriage.
    - One O-ring gives 0.66 N·m running and 0.87-1.05 N·m at breakout, at or a little past the lean plan's
      0.7-1.0 N·m. Thorlabs rates no moment for the stage.
    - So hook the counter-spring on the L-arm close to the stage, not at the rod. The build's down steps then see
      about 0.16 N·m running.
    - Cap the recoater's crash force at 5 N: a side push at the powder plane adds up to 0.13 N·m per N. The stroke
      needs about 1.9 N.
  - **Reversal:** the stage repeats to 15 µm when it reverses, but the piston only steps down while building.
  - **The T3 bed later:** after first coupons, add the X-VSR20A-E01 (on its own, about $3,000) or issue 435's
    BYU-built ball-screw piston (about $300).
- **If BYU can pay eBay, option H is cheaper and keeps the drawn piston.**
  - A used X-LSM150A is on eBay: item 257294464067. It's the drawn recoater's body without the encoder, and with a
    finer lead.
  - It costs $999 or best offer, plus $199 expedited shipping and an import fee due at delivery. The seller is a
    business with 4,098 feedback (99.9 %), the item ships from Israel, returns are accepted for 30 days, and it's the
    last unit. It was still listed, on the same terms, at 04:37 UTC.
  - Pair it with a new X-VSR20A-E01 on the Zaber card order. Both axes are then Zabers on one chain, and the piston,
    gland and brackets stay as drawn. That's about $4,500 plus tax and the import fee, with first coupons still about
    Jan 27.
  - **It fits as drawn.** Zaber's STEP files give it the same 84.8 × 21.0 × 290.0 mm envelope as the drawn
    X-LSM150B-E03, with the body, carriage, knob, both M8 receptacles and the power terminal in the same places
    ([`out/h_step_compare.md`](out/h_step_compare.md)). The E03 adds only its encoder, inside the motor end.
  - The catches:
    - it's used;
    - the eBay route and the import fee need someone at BYU;
    - **it has no encoder.** A stall or a crash loses position without a fault flag, so ftctl has to re-home it on its
      Hall sensor every few layers and after any fault.
    - Its finer lead pushes up to 55 N peak, so its run current must be set to keep a crash under 20 N.
    - Its 26 mm/s top speed is below the 40 mm/s the powder studies spread at.
    - A used unit of an older revision may differ from today's STEP, so check it against the drawing on arrival.
  - **How to choose between A and H on Thursday:**
    - **H**, if BYU Purchasing says the card or ME Orders can pay this eBay seller and the import fee. It's about
      $1,000 cheaper. The piston stays as drawn: 100 N, so it can lift the T3 bed later, with no new pieces and no
      new driver code. The recoater needs only ftctl settings: re-homing, the current cap and the speed.
    - **A**, if that answer isn't quick. Both of A's orders go out on the card Thursday from catalog vendors, with
      new parts.
    - If H's used stage fails its bench test, the X-LSM150B-E03 has to go through a requisition, not a second Zaber
      card order, and first coupons slip to February.

### Thursday, in this order

| Step | Vendor and route | Part | Price | Notes |
|---|---|---|---|---|
| 1 | Zaber, Sterling's card | X-LSM150B-E03 (M1d) | $3,004.00 | |
| 1 | (same order) | PS14S-48V37 48 V supply (C5a) | $112.00 | if the total passes $3,500, drop it and buy a 48 V DIN supply through ME Orders |
| 1 | (same order) | X-USBDC (ZU1) | $46.00 | |
| 1 | | goods $3,162.00; $3,397.57 with Provo's 7.45 % tax | | shipping must stay under about $100; check the total at checkout |
| 2 | Thorlabs, Sterling's card | KMTS50E/M | $1,986.20 | not the PAA701 extension (in stock overseas, 3-4 weeks): put the KDC101 within the stage's 0.5 m cable |
| 3 | Zaber | the requisition for both stages | | don't start it; don't add the X-VSR20A-E01 to step 1 or to a second Zaber card order |
| 4 | Xometry, OSH Cut, SendCutSend | MK-07, MK-15a, MK-15b | as planned | MK-07 keeps both grooves: one O-ring for the Thorlabs bridge now, both for a Zaber piston later. MK-15a and MK-15b are the Zaber piston's bracket and riser |
| 5 | Tameson (lean plan), or a US distributor | the recoater's M8 cordset (in M1e: 4-pin, right-angle female, PUR) | $19.82 at Tameson | every option needs it, and both planned sources land it about when FT-1 starts (Jan 14). Tameson ships from Europe: the repo's order path (`video/every-step/ch1/order-path.csv`) has it in hand Jan 12-20. Digi-Key shows 0 until Jan 18 (`shop/order-now.md`), so about Jan 22. A US-stock cordset from another maker would take it off FT-1's critical path (not read here) |

**Next week:**

- **The bridge's three pieces:** an L-arm, a 20 mm tower plate and a second bracket plate with the stage's slot. They
  are now drawn with holes, as STEP files with DXF outlines of the plates ([`cad/bridge/`](cad/bridge/)), and clash-free
  on the Ø40 bed ([`cad/fit_check.md`](cad/fit_check.md)). They get ordered about Mon Dec 21.
  - Check the stage's threads on Thorlabs' drawing first.
  - The bracket plate is cut like MK-15a.
  - The tower and the L-arm are machined: the tower from 3/4 in. plate, or cut at 1/2 in. if it has to be laser-cut,
    which still does for first coupons.
  - They have slack to about Jan 14, because first tracks set A's date.
- **The junction box JB1, through ME Orders:** it puts 48 V on the recoater cordset's pins, since the X-VSR20A used to
  carry the recoater's power and data.
- **The counter-spring** (about 8 N, about $10-20), with the bridge pieces. Hook it on the L-arm close to the stage
  and anchor it on the tower plate's top. Don't hook it on the rod-end block, which would add 0.34 N·m to the
  stage.

All the rows, with links, are in [`orders-thursday.csv`](orders-thursday.csv). It also has two other sets:

- **Set H**, if BYU can pay eBay: the used X-LSM150A, with the X-VSR20A-E01, supply and X-USBDC on the Zaber card
  order. That order comes to $3,183 before tax and $3,420.13 with tax, so shipping must stay under about $80.
- **Set B**, if you'd rather build the piston. It's rebuilt from today's reads: StepperOnline's closed-loop kit from
  its US warehouse, since issue 435's geared motor now ships from China, plus a 40 N spring.

### Ranked short list

| Rank | Option | Cost now | First coupons | Verdict |
|---|---|---|---|---|
| 1 | **A.** Zaber recoater + Thorlabs KMTS50E/M piston with an 8 N counter-spring, two card orders | about $5,500 | **about Jan 26-27** | do this |
| 2 | **H.** Used X-LSM150A from eBay (257294464067) + a new Zaber piston on the card | about $4,500 + import fee | about Jan 27 | the cheaper way to keep both Zabers and the drawn piston, if BYU can pay eBay and the import fee; its recoater has no encoder |
| 3 | **B.** Zaber recoater + BYU-built ball-screw piston (closed-loop kit, 40 N spring) | about $3,500 | about Jan 27 (Feb 2 if the ball screw comes late) | the cheapest way, if someone builds it over the break. It fits beside the rod in A's place with its motor folded on a belt, not under the rod ([`cad/fit_check.md`](cad/fit_check.md)) |
| 4 | **C.** Both Zabers on one requisition (the plan of Dec 16) | about $6,000 | about Feb 4 (Feb 9 high, Feb 16 slow) | the fallback |
| 5 | **D.** Zaber piston + BYU-built belt recoater in the box | about $3,500 | about Jan 27 | no: the box is drawn around the X-LSM150B. Revisited in [section 5](#5-a-byu-built-recoater-and-the-january-tests-dec-19): a BYU-built screw recoater fits in the X-LSM150B's place, and January's tests decide it against the used Zaber |
| 6 | **E.** Used X-LSM100A from eBay ($675) + Zaber piston | about $4,000 | about Jan 27, Ø40 only | no: no-feedback seller, no returns, and too short for the T3 |
| 7 | **F.** Cheap stages on both axes, Zabers later | about $500-2,000 | about Jan 27 if both builds finish | no: two new axes at once, one in the box |
| 8 | **G.** As A, but a used MTS50-Z8 from eBay ($475) + new KDC101 | about $4,500 | as A | only if saving about $600 beats the paperwork |

- The details for each option are in [`options.csv`](options.csv): cost, in-hand date, CAD and box fit, controller
  and ftctl work, commissioning, and risks.
- The dates come from [`dates.py`](dates.py), which uses `shop/byu_orders.py`'s ordering lag. Its output is in
  [`out/dates.md`](out/dates.md).

## 1. What each stage has to do

From `parts.csv`, the CAD, `ftctl`, `analysis/out/fea/struct.md` and `thermal.md`, the bed-recoater and BYU-built
studies, and issue 422's feed-piston study ([`../feed-piston/README.md`](../feed-piston/README.md)). Issue 422 keeps the vibrated hopper, so there's no third axis. Every row,
with its source, is in [`requirements.csv`](requirements.csv).

### Piston (X-VSR20A-E01 today)

- **Layer step: precision, not accuracy.**
  - 30 µm layers now; 15-20 µm if they're used later.
  - Layer-to-layer error should be ≤ about 1-3 µm (3-10 % of a layer).
  - The absolute height only needs to be about ±50 µm, and the recoater's first pass sets the zero.
- **Direction and backlash.**
  - The piston only steps down while building, approaching the first layer from above. Backlash then shows up only
    if the load changes sign.
  - **Ø40 with the drawn gland** (two O-rings at 15 %): 8-25 N of friction against 4.2 N lifted, so the stage
    always pulls, on one flank.
  - **One O-ring at 10 %:** about 2-7 N against 4.2 N, so the sign can flip, and a cheap screw stage needs a preload
    spring.
  - **T3:** the 22 N stack stays on top.
- **Thrust** (with the ×1.25 gate):
  - Ø40: ≥25 N with one O-ring at 10 %, about 32 N with one at 15 % (this run's estimate), ≥57 N with two at 15 %.
  - T3: ≥41 N with one at 10 %, ≥77 N with two at 15 %.
- **Stiffness and moment.**
  - A 5 N blade drag moves the substrate about 9 µm, mostly in the plate and rod, not the stage.
  - A recoater crash at 25 N puts about 3.1 N·m on the stage's carriage, or 2.46 N·m at 20 N.
- **Heat:** the platform runs at about 26.7 °C. **Sealing:** the gland, MK-07, is outside the stage. **Travel:**
  20 mm.

### Recoater (X-LSM150B-E03 today)

- **Travel.** The Ø40 parks span 66.6 mm, so ≥75 mm with margin. The T3's span 140.5 mm, so ≥141 mm.
- **Speed.** 40 mm/s spreading and 104 mm/s return, though slower spreading is acceptable for first coupons.
- **Force.** The stroke needs about 1.9 N: 0.4 N of powder drag, 0.5 kg at 1 m/s², and about 1 N of friction. It's
  capped at 20 N to protect the piston in a crash.
- **Straightness.** Not needed: it's systematic and cancels. The X-LSM150B's own roll of 0.035° on the blade's
  106 mm arm already puts the blade about 65 µm off straight.
- **Blade height.** It must repeat to ≤3-5 µm stroke to stroke. That is set by the guide, not the drive.
- **Environment.** Inside the argon box, at 37-39 °C with the fan and 71 °C without it, in powder, 21 mm tall under
  the drawn deck.

## 2. Alternatives (live reads on Dec 17)

Every read is in [`reads/`](reads/). `direct-2026-12-17.csv` holds this run's own page reads: Zaber, plus Thorlabs
and eBay item pages through the Pi rig. `new-`, `used-` and `sensors-2026-12-17.csv` hold the research agents' tables.
`round2-2026-12-17.csv` (and its notes, [`round2-2026-12-17.md`](reads/round2-2026-12-17.md)) is the second round,
03:51-04:11 UTC, all page reads through the rig. Each row says whether it is a page read, a search snippet or blocked.

- **Used and eBay.**
  - **Gone or unsure:**
    - The one used X-VSR20A (eBay 257296265193, $899) sold on Dec 6.
  - **The used X-LSM150A now has an item number** (round 2, read through the seller's store page): eBay
    257294464067, $999 or best offer + $199 expedited + an import fee due before delivery, from Israel, delivery
    Dec 28-29, 30-day returns. The seller is a business with 4,098 feedback (99.9 %). This is option H.
  - **Zaber's spec pages, side by side** (read at 04:29 UTC, [`reads/round3-2026-12-17.csv`](reads/round3-2026-12-17.csv)):
    - **The same:** 152.4 mm travel, mounting interface (M3 and M6 holes, M4 center hole), guide, stiffness, moving
      mass, the locking M8 data connector, the 2-pin power terminal, and the ASCII protocol.
    - **The X-LSM150A differs:**
      - no encoder (the E03 has a 200-count quadrature encoder);
      - a 0.6096 mm lead against 2.4384 mm;
      - 26 mm/s at most, against 104 mm/s;
      - 55 N peak thrust, against 25 N;
      - non-back-driving;
      - <3 µm repeatability, against <6 µm.
    - **The STEP files** ([`h_step_compare.py`](h_step_compare.py)): 34 of the X-LSM150A's 35 solids match the
      E03's in volume and position, so the used stage drops into the drawn deck, blade arm and cordset.
  - **Zabers from one US seller** (page reads): the X-LSM100A at $675 or best offer, the X-LSM200A at $700 and the
    X-LSM050A at $650. The seller has no feedback and takes no returns.
  - **Other used units:**
    - a used MTS50-Z8 at $475 + $28.99 (seller with 82 feedback, no returns);
    - snippets of a Zaber VSR20-T3 at about $1,000 (needs a controller), the PI M-235.5DG at $245, IAI and Parker
      slides.
  - **BYU's own rule:** "special purchasing requirements" apply to eBay and private sellers
    (`shop/byu_orders.py`). No used unit is a Thursday order.
- **New, budget.**
  - **Thorlabs:**
    - the KMTS50E/M bundle, about $2,000, available today;
    - the MTS50/M-Z8 stage, about $1,500, with a $826.75 KDC101 bought separately;
    - the DRV225 + KST201 (180 N, but in stock overseas, 3-4 weeks).
  - **Zaber's cheaper parts:** the LSM150B-T4A (no controller, about $2,000) and the X-VSR20A without the encoder
    (about $2,500). Neither gets both stages onto one card order.
  - **Controllers:**
    - Trinamic's PD42-3-1140 PANdrive with encoder, $324.22 (17 in stock at Digi-Key);
    - Pololu Tic 36v4, $64.95;
    - Teknic ClearPath-SD, $293, ships in 3 days;
    - StepperOnline's closed-loop kit 1-CL42T-S05-V41 (NEMA 17, 1000-line encoder, CL42T driver), $48.86 + $7.45
      from its US warehouse (page read in round 2). Issue 435's geared motor, the 17HS15-1684S-PG5, now shows only
      China and Germany, and its gearbox lists up to 3° of backlash (about 33 µm at a 4 mm lead).
  - **Screw stages:**
    - a THK KR26 module, $925 (lead time from sales);
    - Misumi LX from $447.60;
    - vxb's SFU1204 150 mm stage ($125-334, 5-10 days to ship);
    - issue 435's parts for its BYU-built stages: the piston's about $290-300, and the belt recoater's about
      $210-235. In round 2 the ball-screw kit showed delivery Jan 7, and the iGaging indicator rose to $119.95.
      Amazon then stopped the run ("Continued access by an unauthorized AI agent violates Amazon's Conditions of
      Use"), so the rails weren't re-read.
- **Open-source designs.**
  - **Printer Z axes:** the Voron Trident, Prusa MK4, RatRig V-Core 4 and Jubilee all use T8 lead screws on NEMA 17s.
    The Jubilee's T8×2 on 0.9° motors gives 5 µm a full step.
  - **OpenFlexure:** its flexure stage travels about 2 mm, too little for a 20 mm build.
  - **Open LPBF builds from the survey:**
    - Heriot-Watt's uses a Standa 8MVT40-13-1 vertical stage.
    - MIT's spreading testbed used a Standa 8MVT100-25-1: 78 N, measured ±2 µm, 4.76 N/µm.
    - DTU's OpenAM-PBF repo has no stage BOM.
    - Hackaday's 2026 DIY SLM reuses industrial servos.
  - So research machines buy catalog vertical stages, and hobby builds use lead screws. Issue 435's ball-screw piston
    sits between the two.

## 3. Sensors and the loop simulation

**Short answer:** the net force on the piston matters more than the sensor.

- That force is the weight lifted minus the seal's drag. If it keeps one sign, the nut stays on one flank. A stage on
  its own motor encoder then lands each layer to about 0.3-0.7 µm RMS (model).
- If the force nears zero, the platform floats in the backlash, and a sensor can only partly rescue it.
- So each option gets a spring, not a sensor in the loop. A 1 µm indicator checks the layers at commissioning.

### What the simulation does

[`loop_sim.py`](loop_sim.py) steps a piston down through a 20 mm build: 667 layers of 30 µm, and 1,333 of 15 µm,
over 30 random seeds a case. [`loop_report.py`](loop_report.py) writes [`out/loop_sim.md`](out/loop_sim.md) (every
case) and the chart below. Every input in the script is labeled published, model or estimate.

- **Stage errors:**
  - lead error (screw grade, once-per-turn wobble, random pitch error);
  - the motor's microstep error;
  - lost steps when running open loop;
  - backlash, entered by the sign of the net force;
  - compliance under the seal's scattering drag;
  - a slow thermal drift.
- **Three ways to run it:**
  - **open loop;**
  - **on the motor's encoder**, which corrects the motor but not the screw or the nut;
  - **with an outside sensor** on the rod-end block. The controller creeps in from above and never moves up.
- **Sensor errors:** resolution, noise (averaged), the error within one period of its scale, and the drift of its
  mount. The sensors and their numbers are in [`sensors.md`](sensors.md).

![Simulated layer error by sensor, four piston setups](out/loop_sim.png)

### Results, 30 µm layers (RMS / worst layer, µm, mean of 30 seeds; model)

| Piston setup | Net force stepping down (W - f) | Motor alone | + 1 µm indicator | + 1 µm DRO scale | + Pi camera, 1X |
|---|---|---:|---:|---:|---:|
| Zaber X-VSR20A, two O-rings at 15 % (as drawn; options C and H) | pulls, -12 ± 4 N | 0.69 / 7.5 | | | |
| Zaber X-VSR20A, one O-ring at 15 % | -3.8 ± 2 N: floats in about 7 % of layers | 2.44 / 10.1 | | | |
| Thorlabs bridge, one O-ring at 15 % (option A as first written) | -3.8 ± 2 N | 1.35 / 5.9 | 0.90 / 2.9 | 0.88 / 2.6 | 0.44 / 1.5 |
| **Thorlabs bridge + 8 N counter-spring (option A)** | **pulls, -12 ± 2 N** | **0.71 / 2.4** | 0.93 / 3.1 | 0.93 / 2.7 | 0.44 / 1.5 |
| Ball screw, closed-loop kit, two O-rings at 15 %, no spring | pulls, -12 ± 4 N | 1.11 / 11.2 | 0.86 / 2.8 | 0.89 / 2.2 | 0.19 / 0.67 |
| Ball screw, closed-loop kit, one O-ring at 10 %, no spring | -0.2 ± 1.5 N: floats | 8.50 / 15.7 | 0.83 / 2.7 | 0.87 / 2.1 | 0.20 / 0.74 |
| **Ball screw, closed-loop kit + 40 N spring, two O-rings (option B)** | **pushes, +28 ± 4 N** | **0.73 / 2.4** | 0.85 / 2.8 | 0.89 / 2.2 | 0.19 / 0.71 |
| Ball screw, geared stepper (gearbox play up to 3°), one O-ring at 10 %, no spring | floats in a 40 µm gap | 22.9 / 40.6 | 4.0 / 11.5 | 4.1 / 10.7 | 4.0 / 10.1 |
| Ball screw, geared stepper + 40 N spring | pushes, +40 ± 1.5 N | 0.50 / 8.3 (lost steps) | 0.78 / 2.6 | 0.79 / 2.0 | 0.21 / 0.72 |

"Motor alone" is the motor's encoder for the Zaber, the Thorlabs and the closed-loop kit, and open loop for the
geared stepper.

What it shows:

- **A spring beats a sensor where the force floats.**
  - The Thorlabs bridge drops from 1.35 to 0.71 µm RMS with the counter-spring, and its worst layer from 5.9 to
    2.4 µm.
  - The BYU-built screw's worst layer drops from 11-16 µm to 2.4 µm with its spring.
- **Where the force keeps its sign, a 1 µm indicator or DRO scale in the loop makes things slightly worse,** about
  0.9 µm RMS against 0.5-0.7 µm. Its own noise and its error within a 20 µm period land in every layer, and the motor
  alone already beats it. The one thing it adds is catching an open-loop stepper's lost steps (the geared stepper's
  worst layer: 8.3 µm alone, 2.6 µm with the indicator). These are checking tools, not loop sensors, at this level.
- **Only sub-micron sensors improve on a preloaded stage:**
  - the camera on a grating at 1X: 0.2-0.45 µm RMS;
  - the LVDT: 0.2-0.45 µm;
  - the 0.1 µm indicator: 0.3-0.5 µm.

  They aren't needed for 30 µm layers, where 3 µm is a tenth of a layer.
- **A floating platform with more play than the layer is beyond any sensor here.** The geared stepper's gearbox
  play (up to 3° at the gearbox, about 33 µm at the screw) lets the platform drop past the target. A controller that
  only moves down can't undo that. With every sensor it stays at about 4 µm RMS and 10-11 µm worst.
- **The model is kinder to sensors than the machine will be.** In the model the platform shifts in its gap between
  layers, before the sensor reads. On FT-1 the shift would come from the blade's drag or the hopper's vibration
  during the spread, after the read. So a floating platform should be fixed with a spring, whatever the sensor.
- **The Zaber is fine as drawn, but keep both O-rings with it.**
  - With two O-rings at 15 % the drag always wins: 0.69 µm RMS.
  - With one O-ring it floats in some layers. The rows here use its loaded backlash, <10 µm at 10 N; unloaded it
    is <35 µm (Zaber's page), so those rows are optimistic.
- **15 µm layers:** RMS within about 0.2 µm of the table, except the floating geared stepper. Its 40 µm gap is now
  nearly three layers, so it rises to about 12 µm RMS with any sensor (`out/loop_sim.md`).
- **The total height over 20 mm** is off by 2-4 µm for the Thorlabs bridge and the ball screw on its encoder, and
  about 24 µm for the Zaber (its 50 µm accuracy grade, which the plan doesn't need). With an outside sensor it's
  0.2-2 µm.

### Sensors: what each could do, and where it would go

The full table, with every number labeled, is in [`sensors.md`](sensors.md).

| Sensor | Resolution | Noise or repeatability | Drift | Update | Price (read Dec 17) | Mount |
|---|---|---|---|---|---|---|
| Glass DRO scale, 5 µm | 5 µm (published) | error within its 20 µm period not published (1 µm assumed) | glass about 8 ppm/K (published) | quadrature, fast | $46.99 VEVOR (gone by round 2) | outside, beside the rod-end block |
| Glass DRO scale, 1 µm (Sino KA300/KA500) | 1 µm (published) | not published (0.5 µm assumed, 1.5 µm for a poor head) | as above | quadrature | $84-111 on eBay, from China, Jan 5-29 | as above |
| Digital indicator, iGaging, data port | 1.27 µm (published) | 0.8 µm (estimate) | not published | not published | $119.95 | outside, on the rod's axis under the rod end |
| Digital indicator, Mitutoyo 1 µm with SPC | 1 µm (published) | 2 µm repeatability (published) | not published (0-40 °C range) | 0.2-0.3 s with USB-ITN-F (published) | $345.86 (543-792B-12, no restock date) + USB-ITN-F $235-269 | as above |
| Pi HQ camera at 1X on a grating, with a fixed reference grating | 1.55 µm a pixel (model) | about 0.15 µm a frame, 8 frames (estimate) | reference cancels most; 0.3 µm/K (estimate) | 10 fps (published) | HQ sold out; CM3 $29.25 or IMX519 $35.67 + optics; 1X telecentric lens $645 in stock | outside, looking sideways at the L-arm; shrouded and lit |
| LVDT probe (Mahr P2004) | amplifier | 0.1 µm (published) | 0.15 µm/K (published) | fast | $799.95 + amplifier | outside; ±2 mm range, a checker |
| Eddy-current (Micro-Epsilon) | 0.02 µm (published) | powder on the target reads as a gap | <0.15 µm/K (published) | kHz | quote | **the one head that can sit inside the box**, under the plate |

- **Every sensor but the eddy-current head sits outside the box,** beside or under the rod-end block, where the air is
  about 27 °C. The published operating ranges stop at 40-80 °C.
- **From there it reads the carriage, not the bed.** About 1.2 µm/K per 100 mm of steel rod and plate lies between
  them (model), so step only once the bed is at its steady temperature.
- **For the camera,** the HQ (IMX477, 1.55 µm pixels) is sold out or on a 32-week lead. An in-stock IMX708 or IMX519
  board with reworked optics, or Edmund's $645 1X telecentric lens on a C-mount camera, would do. At about $700-800
  it's the best-performing sensor here, but only a bench test would show its real noise.
- **For the recoater, no sensor is needed.** Its parks need ±0.1-0.5 mm (`requirements.csv` R7), and the blade's
  height repeats with the guide, not the drive.

## 4. The intermediate route (option A) in detail

- **Which axis is more worth the money:** the recoater, for the reasons in [the answer](#the-answer). The piston's
  precision can be bought cheaply outside the box, either with Thorlabs' servo stage or with a screw stage and an
  indicator. The recoater's integration can't be bought cheaply.
- **CAD.**
  - The recoater, deck, shield and box are unchanged.
  - The piston becomes `ft_model.py`'s `piston="thorlabs"` layout. The stage stands on end beside the rod, and an
    L-arm carries the rod-end block.
  - It adds a tower plate, and a bracket plate with a 48 mm slot (a second plate, so MK-15a stays as ordered for the
    Zaber).
  - **Checked on the Ø40 bed ([`cad/fit_check.md`](cad/fit_check.md), model):**
    - no clashes at the stroke's bottom, at build start or at its top;
    - the bed's 17 moving parts clear everything;
    - the stage's top end is 2.0 mm under the box floor, and the tower 4.65 mm.
  - **Drawn with holes ([`cad/bridge/`](cad/bridge/)):**
    - the L-arm, 64 × 52 × 41.5 mm;
    - the tower plate, 60 × 20 × 163.3 mm, at 20 mm thick so that the seal's ±2 N scatter moves the bed by 0.5 µm at
      most (estimate);
    - the second bracket plate, 180 × 296.7 × 10 mm.

    The two plates also have DXF outlines. Thorlabs' STEP gives hole sizes, not threads, so check the carriage's two
    Ø3.0 holes on Thorlabs' drawing before drilling the L-arm.
  - The gland MK-07 is unchanged, run with one O-ring.
  - **New:** an 8 N counter-spring, so the stage always pulls on the down steps
    ([section 3](#3-sensors-and-the-loop-simulation)).
    - A constant-force spring, or an extension spring from the tower plate's top, keeps the force nearly the same
      over the 20 mm stroke.
    - Hook it on the L-arm's vertical plate, close to the stage. The nut sees the same preload, but the carriage sees
      0.16 N·m on a running down step instead of 0.50 N·m with the spring at the rod (estimate).
  - **The KDC101 fits behind the tower on the bracket plate**, 37 mm from the stage's motor end, well within its 0.5 m
    cable (model).
  - The recoater's cordset ends in the junction box JB1 instead of the X-VSR20A's receptacle. That replaces M1e's
    field-wireable M8 male. The lean plan of Dec 12 gave that plug an 8-week lead, but Digi-Key showed 7 in stock on
    Dec 16 (`shop/order-now.md`), so JB1 is for the wiring, not the date. Option H keeps the plug, as drawn.
- **ftctl.**
  - `hw/thorlabs.py`: a KDC101 backend for the `Axis` interface (home, move_abs, position, busy, stop, flags), over
    Thorlabs' APT serial protocol (pylablib or thorlabs_apt_device).
  - `hw/zaber.py`'s `DEVICES` drops the piston, and `open_chain` stops expecting the X-VSR20A.
  - `config.py`'s piston speed is capped at 2.4 mm/s.
  - The recoater's run current drops so a crash pushes with about 5 N, still 2.6× the 1.9 N the stroke needs.
    - The CAD check's lever arm, from the powder plane to the carriage, gives 0.110-0.130 N·m per N. The carriage's
      lowest position is the worst.
    - So 5 N stays under 0.7 N·m, the low end of the lean plan's figure for the stage.
  - The KDC101's soft limits are 0-20.5 mm. The rod-end block would meet the gland plate at 23.0 mm.
  - The supervisor's 0.05 mm position-error fault stays.
  - The lean plan budgets 8-24 h for the drawings and this code.
- **Commissioning.**
  - Measure the one-O-ring breakout with a force gauge before the stage goes on. The drag plus the 4.2 N lifted
    must stay under 35 N, the ×1.25 gate on the stage's 44 N. This run's estimate is about 25 N.
  - Fit the counter-spring and measure the running drag again. With the spring, the stage pulls the drag plus
    3.8 N on the way down (about 25 N at breakout) and pushes the drag minus 3.8 N on the way up, both under 35 N.
  - Step 30 µm ten times from above with a 1 µm indicator on the rod-end block. Every step should read 30 ± 3 µm,
    including the indicator's 2 µm repeatability. The simulation expects 0.7 µm RMS and 2.4 µm at worst over a build.
  - Check the box's leak-down with one O-ring.
  - Set the KDC101's soft limits to 0-20.5 mm, so the rod-end block stays 2.5 mm short of the gland plate.
  - Check the carriage's tilt: with the indicator on the L-arm's far end, reverse the load and read the change.
  - `commission.py`'s `hot_piston_test` loses Zaber's stall flag. It uses the KDC101's position error instead.
- **First coupons:** about Tue Jan 26 - Wed Jan 27. The extra day is for commissioning a new piston.
  - Zaber in hand Dec 22 - Jan 6; Thorlabs Dec 21 - 28; the bridge pieces Dec 29 - Jan 5.
  - All of that is before first tracks (Jan 14), so the 7 working days after first tracks set the date.
  - If 350 EB is closed over the break, everything lands by Jan 6, and the date holds.

## 5. A BYU-built recoater, and the January tests (Dec 19)

Option D was ranked down because the box is drawn around the X-LSM150B. The box is generated, so that alone doesn't
rule it out. What matters is whether a BYU-built axis is precise enough and survives dry argon and powder. The
full answer is in [`byu-recoater/README.md`](byu-recoater/README.md).

- **Recommendation: Zaber now and custom later.** Keep the used Zaber for first coupons, and build the BYU stage
  after them as the upgrade in place of the $3,004 X-LSM150B (route B). Build and test it in January instead
  (route C) only if about $930 of the cap is cleared by Mon Dec 21. On route C, return the Zaber only if the BYU
  stage passes T1, T1b, T2 and T3 by Tue Jan 19; Sterling decides on Wed Jan 20. Either way, run T0 and T1 on the Zaber
  the day its X-USBDC lands, by Wed Jan 13 at the latest: that is its acceptance test, and any return is opened by
  Fri Jan 22, a week before the window closes about Jan 29. If it fails, it goes back, and the BYU stage is built in
  January after all, paid for by the refund.
- **The design:**
  - Guide: two MGN12 rails on a vertical 416 stainless plate behind the bed.
  - Screw: an SFU1610 (10 mm lead).
  - Motor: a second CL42T closed-loop kit (the piston's model), outside the left wall. It drives the screw through
    a 1:1 belt and a sealed stainless housing.
  - Crash: a magnetic kinematic breakaway under each bed's arm lets go at about 2.5-4 N along x at the blade
    (model; first estimated at 8-10 N). A hard hit then peaks at 8-15 N, inside the 20 N limit, if the return also
    runs at 40 mm/s (22-40 N at ftctl's 104 mm/s; upper bounds). Whether it comes back to the same height isn't
    modeled (T1b measures it), and nothing detects a release: the motor then feels no load, so the CL42T's alarm
    doesn't trip. A third inductive sensor that sees a flag on the arm at the left park would catch it; it isn't
    drawn.
  - The hopper's vibration motor will open the breakaway at every dose (model: 19-36 N turning at 133-183 Hz against
    2.4-3.6 N held at the motor). T1b checks whether it comes back to the same height after a dose, on the bench on
    Jan 8 and on the stage on Jan 13; if not, the arm gets bolted down, a redesign.
  - Covers and purge: bent 304 covers, with a 1.5 L/min argon sweep through the covered pocket.
  - Fit: it fits in the X-LSM150B's place with 0 clashes on both beds
    ([`byu-recoater/out/fit_check.md`](byu-recoater/out/fit_check.md)).
- **Precision (model):** predicted blade-height scatter in FT-1 of 0.7-1.8 µm (one sigma) for the BYU stage
  against 0.7-2.4 µm for the X-LSM150A, and 0.4-1.3 µm against 0.5-1.6 µm on the clean bench. The difference in
  FT-1 is the arm: CalculiX gives the BYU arm and its seat 10.2-12.2 µm/N at the blade, against 11.0-16.8 µm/N for
  the hopper on the X-LSM's upright with its carriage rigid. Not counted: the BYU seat's re-seat after each dose.
  T1 measures both stages the same way, and T1b measures each arm and the re-seat.
- **Pass marks** ([`byu-recoater/tests/README.md`](byu-recoater/tests/README.md)):
  - **T1**, at every point: sigma ≤ 1.5 µm; every stroke within ±5 µm of the mean; no drift over 2 µm.
  - **T1b**, the BYU arm: the breakaway lets go at 2-20 N along x, holds 2 N pulled down and 30 s of the hopper's
    vibration (≤ 5 µm), and re-seats within ±5 µm; T1 at point C with a dose before each stroke passes T1's marks;
    and on the bench, 20 doses read at the blade pass T1's marks before and after 3,000 more, moving ≤ 5 µm.
  - **T2**, 3,000 strokes in powder:
    - no alarm;
    - home within ±0.1 mm;
    - stroke current up no more than 20 %;
    - heights moved ≤ 5 µm.
  - **T3**, the box with the module against FT-0's purge:
    - to 1000 ppm O₂ within A + 1 min and 1.3 A;
    - idle floor ≤ A + 50 ppm;
    - hold rise ≤ 1.5 A;
    - no more water.
- **Dates** ([`byu-recoater/schedule.md`](byu-recoater/schedule.md)):
  - orders by Mon Dec 21;
  - the Zaber's own T1 the day its X-USBDC lands (Dec 30, or about Jan 8-13 if Zaber's holidays hold it);
  - the ten M5 holes added to the deck's DXF before its Jan 4 OSH Cut order, whichever route;
  - parts made Jan 6-11, in the shop hours the plan leaves free, with T1b's early seat check on Jan 8;
  - T1 and T1b on Jan 13, T2 on Jan 14-15, T3 on Jan 19;
  - decision on Wed Jan 20, and any return on the Zaber opened by Fri Jan 22 (its own acceptance by Wed Jan 13 at
    the latest).
- **What it moves:** first tracks don't move. On route C, first coupons move 0-1 working day; route B moves nothing.
- **Cost** ([`byu-recoater/out/cost.md`](byu-recoater/out/cost.md)): `budget-35k` is unchanged and its cap check
  passes. The swap is an option for Sterling.
  - The BYU parts come to $1,561 with tax and shipping, and a Zaber return brings back only $873-1,172 of the
    $1,390 the stage cost.
  - The base plan has $787 of headroom today (base branch 5e5e60ac, the same as 83b7c326, bab8a046 and 0605bf17).
  - Holding both through January is $930 over the cap. A pass and a return leave between $56 over and $243
    under, not about $1,300 of headroom.
  - The listed remedies find about $500, mostly estimates, which still leaves January $432 over (venting the
    recoater's pocket would save about $100 more than the brass branch, but may fail T3).
  - Against the base plan over the whole machine: route B saves about $1,100, and route C $1,900-2,200 if it
    passes.

## Measured, modeled or estimated

- **Read live on Dec 17** (page reads, timestamped in `reads/`):
  - the Zaber prices and lead times;
  - Thorlabs' KMTS50E/M and PAA701;
  - the eBay item pages;
  - Digi-Key, Pololu and Teknic stock.
  - **Round 2 (03:51-04:11 UTC), and Zaber's two spec pages at 04:29 UTC:**
    - the used X-LSM150A (eBay 257294464067) and Zaber's X-LSM150A page;
    - StepperOnline's closed-loop kit and geared motor;
    - AutomationDirect, Penn Tool and TEquipment;
    - Edmund's telecentric lenses, Pi camera stock, and the eBay DRO scales.
- **Snippets, not opened:** most used listings and some Amazon lines. Issue 435's rail and coupler prices are from
  Dec 14.
- **Blocked, and left alone:**
  - Amazon, after one read ("Continued access by an unauthorized AI agent violates Amazon's Conditions of Use");
  - Zoro (a slide check);
  - Arducam (Cloudflare);
  - Digi-Key's search, when looking for a shorter version of the recoater's cordset (Cloudflare, 04:36 UTC);
  - eBay's search pages.
- **Modeled:**
  - the CAD fit checks: clashes, clearances, travel and lever arms, from `ft_model.py`'s FT-1 with the Ø40 bed and
    the Thorlabs piston ([`cad/fit_check.md`](cad/fit_check.md));
  - the dates (`dates.py` on `shop/byu_orders.py`);
  - every layer-error number in section 3 (`loop_sim.py`), from published, modeled and estimated inputs that are
    labeled in the script;
  - the loads, moments and temperatures, from the repo's FE and thermal runs;
  - section 5's: the BYU arm's stiffness and its 50 N hit (CalculiX, `byu-recoater/fe/arm_fe.py`), the breakaway
    seat's statics and its response to the hopper's vibration motor (`byu-recoater/fe/seat_statics.py`), the
    precision budget and crash peaks (`byu-recoater/requirements.py`), and the purge
    (`byu-recoater/out/purge_model.md`).
- **Estimated:**
  - one O-ring's drag at 15 % (half of two). The seal's drag is the biggest unknown in section 3, and `struct.md`
    says to measure it on the bench;
  - the counter-spring's 8 N and the BYU-built stage's 40 N;
  - the floating model (within 1 N of zero, the platform sits anywhere in its gap);
  - sensor noise and within-period error where makers don't publish them, and the camera's 1/10 pixel;
  - the crash-force cap, and the lean plan's 0.7-1.0 N·m for the stage's moment (Thorlabs rates none; the plan
    doesn't give its source);
  - the tower plate's stiffness (a beam formula, without the bolted joints);
  - option B's box models, from typical sellers' drawings of the SFU1204, BK10, BF10, MGN12H and NEMA 17;
  - the bridge pieces' price ($150-250), JB1's ($20-50) and the spring's ($10-20);
  - the bridge's 0-1 extra commissioning day;
  - Zaber's 3-10 business days to Provo with customs;
  - the used X-LSM150A's 3 office days for BYU's eBay rules.
- **Search budget:** this run's web-search budget, shared by its research agents, ran out at about 03:25 UTC. Reads
  after that are direct page reads only.

## Files

| File | What it is |
|---|---|
| [`requirements.csv`](requirements.csv) | what each stage must do, accurate vs repeatable vs precise, and where it comes from |
| [`options.csv`](options.csv) | the eight options: cost, routes, dates, CAD and box fit, controller and ftctl work, commissioning, risks |
| [`orders-thursday.csv`](orders-thursday.csv) | the order rows: set A (recommended), set H (used X-LSM150A + Zaber piston) and set B (BYU-built piston) |
| [`dates.py`](dates.py), [`out/dates.md`](out/dates.md), [`out/dates.csv`](out/dates.csv) | in-hand and first-coupon dates per option |
| [`h_step_compare.py`](h_step_compare.py), [`out/h_step_compare.md`](out/h_step_compare.md) | option H's fit: the two Zaber STEP files compared solid by solid |
| [`reads/`](reads/) | the live reads: the first round, round 2 (`round2-2026-12-17.*`) and the Zaber spec pages (`round3-2026-12-17.csv`) |
| [`loop_sim.py`](loop_sim.py), [`loop_report.py`](loop_report.py) | the loop simulation (about 7 min on 4 cores) and its tables and chart |
| [`out/loop_sim.md`](out/loop_sim.md), [`out/loop_sim.csv`](out/loop_sim.csv), [`out/loop_sim.png`](out/loop_sim.png) | every simulated case at 30 and 15 µm |
| [`sensors.md`](sensors.md) | the sensors for question 3, every number labeled published, model or estimate |
| [`cad/fit_check.md`](cad/fit_check.md), [`cad/fit_check.py`](cad/fit_check.py), [`cad/fit_check.json`](cad/fit_check.json) | the CAD fit checks for A and B on the Ø40 bed: clashes, travel, moments, the tower's stiffness, the KDC101's place, B's stack |
| [`byu-recoater/`](byu-recoater/README.md) | section 5: the BYU-built recoater's requirements, CAD, fit check, drawings, FE of the arm and the seat's statics, argon review, BOM and cap scenarios, schedule, and the January test checklist |
| [`cad/bridge/`](cad/bridge/) | option A's three bridge pieces as modeled and as drawn with holes (STEP), and the plates' outlines (DXF) |
