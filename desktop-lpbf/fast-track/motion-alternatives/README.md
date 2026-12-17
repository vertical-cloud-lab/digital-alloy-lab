# FT-1's two Zaber stages: what they need and what could replace them (issue 483)

**First answer, Thu Dec 17, about 04:30 UTC.** It covers questions 1, 2 and 4 and the order rows. Question 3 (sensors,
the camera and the loop simulation) and the CAD fit checks come later today.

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
- **First coupons: about Tue Jan 26 - Wed Jan 27, against about Thu Feb 4 for the requisition.** The requisition's
  date is Tue Feb 9 at the high end of the lead, and Tue Feb 16 if it takes 3 weeks to reach Zaber.
- **It costs less, too:** about $5,500 for both stages, against about $6,000 for the two Zabers.
- **Why the recoater gets the card money:**
  - It lives inside the argon box, at 37-39 °C and in powder.
  - Its deck (MK-01), blade arm, shield and cordset gland are all drawn around the X-LSM150B.
  - The piston sits outside, under the box floor, at about 27 °C, with room around it and a drawn alternative.
  - A cheap or bridged piston is far easier to fit, measure and swap later than a cheap recoater.
- **The bridge's limits:**
  - **44 N:** enough for the Ø40 bed with one O-ring in the gland, not for the T3 bed's stack with two.
  - **Moment:** Thorlabs doesn't rate the moment on the stage, so ftctl caps the recoater's thrust at a few N. The
    stroke needs about 1.9 N.
  - **Reversal:** the stage repeats to 15 µm when it reverses, but the piston only steps down while building.
  - **The T3 bed later:** after first coupons, add the X-VSR20A-E01 (on its own, about $3,000) or issue 435's
    BYU-built ball-screw piston (about $300).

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

**Next week:**

- **The bridge's three pieces:** an L-arm, a tower plate and a second bracket plate with the stage's slot, drawn from
  `ft_model.py`'s shapes and cut about Mon Dec 21. This run's CAD check starts them today.
- **The junction box JB1, through ME Orders:** it puts 48 V on the recoater cordset's pins, since the X-VSR20A used to
  carry the recoater's power and data.

All the rows, with links, are in [`orders-thursday.csv`](orders-thursday.csv). It also has set B, if you'd rather
build the piston.

### Ranked short list

| Rank | Option | Cost now | First coupons | Verdict |
|---|---|---|---|---|
| 1 | **A.** Zaber recoater + Thorlabs KMTS50E/M piston, two card orders | about $5,500 | **about Jan 26-27** | do this |
| 2 | **B.** Zaber recoater + BYU-built ball-screw piston (issue 435's B) | about $3,500-4,000 | about Jan 27 (Feb 2 if the ball screw comes late) | the cheapest way, if someone builds it over the break |
| 3 | **C.** Both Zabers on one requisition (the plan of Dec 16) | about $6,000 | about Feb 4 (Feb 9 high, Feb 16 slow) | the fallback |
| 4 | **D.** Zaber piston + BYU-built belt recoater in the box | about $3,500 | about Jan 27 | no: the box is drawn around the X-LSM150B |
| 5 | **E.** Used X-LSM100A from eBay ($675) + Zaber piston | about $4,000 | about Jan 27, Ø40 only | no: no-feedback seller, no returns, BYU's eBay rules |
| 6 | **F.** Cheap stages on both axes, Zabers later | about $500-2,000 | about Jan 27 if both builds finish | no: two new axes at once, one in the box |
| 7 | **G.** As A, but a used MTS50-Z8 from eBay ($475) + new KDC101 | about $4,500 | as A | only if saving about $600 beats the paperwork |

- The details for each option are in [`options.csv`](options.csv): cost, in-hand date, CAD and box fit, controller
  and ftctl work, commissioning, and risks.
- The dates come from [`dates.py`](dates.py), which uses `shop/byu_orders.py`'s ordering lag. Its output is in
  [`out/dates.md`](out/dates.md).

## 1. What each stage has to do

From `parts.csv`, the CAD, `ftctl`, `analysis/out/fea/struct.md` and `thermal.md`, the bed-recoater and BYU-built
studies, and issue 422's feed-piston branch. Issue 422 keeps the vibrated hopper, so there's no third axis. Every row,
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
Each row says whether it is a page read, a search snippet or blocked.

- **Used and eBay.**
  - **Gone or unsure:**
    - The one used X-VSR20A (eBay 257296265193, $899) sold on Dec 6.
    - The used X-LSM150A listed from Israel at $999 + $199 has no item number, since eBay search refuses automated
      reads, even through the rig.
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
    - StepperOnline's closed-loop kits, about $48-80 (snippets).
  - **Screw stages:**
    - a THK KR26 module, $925 (lead time from sales);
    - Misumi LX from $447.60;
    - vxb's SFU1204 150 mm stage ($125-334, 5-10 days to ship);
    - issue 435's parts for its BYU-built stages: the piston's about $290-300, and the belt recoater's about
      $210-235.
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

## 3. Sensors, the camera and the loop simulation (later today)

- The KDC101 closes its own loop on the motor encoder, so the Thorlabs bridge needs no extra sensor. A 1 µm indicator
  checks it at commissioning.
- For a BYU-built piston, [`loop_sim.py`](loop_sim.py) compares open loop, the motor's encoder, DRO scales,
  indicators, a magnetic encoder and a Pi camera on a scale. Its write-up and a chart follow later today.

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
  - These are rough shapes so far. They need hole patterns (the stage's M4 and M3 taps) and a clash check on the Ø40
    bed. The lean plan's checks were on the T3.
  - The gland MK-07 is unchanged, run with one O-ring.
  - The recoater's cordset ends in the junction box JB1 instead of the X-VSR20A's receptacle. That replaces M1e's
    field-wireable M8 male, which had an 8-week lead time.
- **ftctl.**
  - `hw/thorlabs.py`: a KDC101 backend for the `Axis` interface (home, move_abs, position, busy, stop, flags), over
    Thorlabs' APT serial protocol (pylablib or thorlabs_apt_device).
  - `hw/zaber.py`'s `DEVICES` drops the piston, and `open_chain` stops expecting the X-VSR20A.
  - `config.py`'s piston speed is capped at 2.4 mm/s.
  - The recoater's run current drops so a crash pushes with about 6 N, still 3× the 1.9 N the stroke needs. That is
    about 0.74 N·m at the column's 0.123 N·m per N, against the 0.7-1.0 N·m the lean plan estimates for the stage.
    This run's CAD check takes the lever arm from the L-arm layout.
  - The supervisor's 0.05 mm position-error fault stays.
  - The lean plan budgets 8-24 h for the drawings and this code.
- **Commissioning.**
  - Measure the one-O-ring breakout with a force gauge before the stage goes on. The drag plus the 4.2 N lifted
    must stay under 35 N, the ×1.25 gate on the stage's 44 N. This run's estimate is about 25 N.
  - Step 30 µm ten times from above with a 1 µm indicator on the rod-end block.
  - Check the box's leak-down with one O-ring.
  - Set the KDC101's soft limits so the rod can't reach the gland or the stage's ends.
  - `commission.py`'s `hot_piston_test` loses Zaber's stall flag. It uses the KDC101's position error instead.
- **First coupons:** about Tue Jan 26 - Wed Jan 27. The extra day is for commissioning a new piston.
  - Zaber in hand Dec 22 - Jan 6; Thorlabs Dec 21 - 28; the bridge pieces Dec 29 - Jan 5.
  - All of that is before first tracks (Jan 14), so the 7 working days after first tracks set the date.
  - If 350 EB is closed over the break, everything lands by Jan 6, and the date holds.

## Measured, modeled or estimated

- **Read live on Dec 17** (page reads, timestamped in `reads/`):
  - the Zaber prices and lead times;
  - Thorlabs' KMTS50E/M and PAA701;
  - the eBay item pages;
  - Digi-Key, Pololu and Teknic stock.
- **Snippets, not opened:** StepperOnline, most used listings and some Amazon lines. Issue 435's BYU-built prices
  were read on Dec 14 and not re-read.
- **Modeled:** the dates (`dates.py` on `shop/byu_orders.py`). The loads, moments and temperatures are from the
  repo's FE and thermal runs.
- **Estimated:**
  - one O-ring's drag at 15 % (half of two);
  - the crash-force cap;
  - the bridge pieces' price ($150-250) and JB1's ($20-50);
  - the bridge's 0-1 extra commissioning day;
  - Zaber's 3-10 business days to Provo with customs.
- **Search budget:** this run's web-search budget, shared by its research agents, ran out at about 03:25 UTC. Reads
  after that are direct page reads only.

## Files

| File | What it is |
|---|---|
| [`requirements.csv`](requirements.csv) | what each stage must do, accurate vs repeatable vs precise, and where it comes from |
| [`options.csv`](options.csv) | the seven options: cost, routes, dates, CAD and box fit, controller and ftctl work, commissioning, risks |
| [`orders-thursday.csv`](orders-thursday.csv) | the order rows: set A (recommended) and set B (BYU-built piston) |
| [`dates.py`](dates.py), [`out/dates.md`](out/dates.md), [`out/dates.csv`](out/dates.csv) | in-hand and first-coupon dates per option |
| [`reads/`](reads/) | the live reads |
| [`loop_sim.py`](loop_sim.py) | the loop simulation (draft; write-up later today) |
