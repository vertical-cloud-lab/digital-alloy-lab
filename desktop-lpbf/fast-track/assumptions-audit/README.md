# FT-1 assumptions audit (issue 560)

This folder audits the numbers that FT-1's design and purchases rest on, under the $35,000 `now` plan in
`../budget-35k/`. The branch is `claude/desktop-lpbf-fast-track` with PRs 554 and 555 merged, checked on Dec 17-18.
The register, [`assumptions.csv`](assumptions.csv), has 271 rows. Each row gives a value with its units, where it is
used (file and line), the decisions that depend on it, the stated source and its type, the audit's check, the open PRs
that change it, and how far off it would have to be to flip a decision. Twenty independent recomputes, done by fresh
sub-agents that saw only the question and the design facts, are compared with the design in
[`recompute/COMPARISON.md`](recompute/COMPARISON.md). Row ids (`GAS-18`) refer to the register; `C31` refers to
a check in the comparison.

## Top risks: shaky and consequential

Ranked by what a wrong value would cost. Safety and whether FT-1 may run at all come first, then damage to the used
laser, then whether FT-1 makes a dense part, then money and time. Each risk lists the cheap measurement that would
settle it; they're collected in the [day-0/1 list](#cheap-measurements-on-day-0-or-1) below.

1. **Argon: FT-1 has no cylinder that EHS's rule allows, and a three-bar T3 build needs 1.6-3 cylinders.** EHS's Oct 8
   email allows at most two argon cylinders in the booth, not manifolded, with no dewar (EHS-18). The atomizer already
   has two, so FT-1's first cylinder is a third (EHS-18's note, Sterling, Dec 17). The register's 15.1 std m³ per T3
   build assumes the flow drops to 2 L/min whenever the laser is off. ftctl's default keeps full flow through every
   recoat, which gives 18.4-18.8 std m³ (GAS-18). The independent recomputes get 23.7 std m³ (9.1-42.3, R07) and 19-21
   m³ at box conditions, about 16-18 std m³ (R14): more than one cylinder in every case (C31). Two manifolded
   cylinders run out above about 17.4 std m³ (GAS-20). **Flips if:** EHS agrees to a third cylinder, or to a manifold
   (EHS-19), or FT-1 builds one bar at a time, as open PR 562 proposes. One bar fits in one cylinder (0.6-0.7) only
   with the low flow between scans, which is still off by default in ftctl (GAS-19) until a build shows the gas sheet
   recovers in time. At full flow, one bar takes 1.1-1.2 cylinders. **Settle it:** ask EHS in writing about a third
   cylinder and where it may stand, then read the regulator's gauge before and after the first purge and the first Ø40
   build to get real std m³ per hour at each flow.
2. **Class 1 rests on the housing and interlock. As drawn, the interlocks reach PL c, not PL d, and a stray focused
   beam beats the laser's stop time.** No eyewear covers a focused hit (OD 9.5 needed, C43), so the LSO's acceptance
   of Class 1 (EHS-01, not yet given) depends on the enclosure. Open PR 500 finds that the lid, beam-tube and E-stop
   functions reach PL c and the key PL b (EHS-11, CTL-12). PL d needs one or two Dold LG5925 relays ($143-286), which
   aren't under the cap. The laser drops diode power within 500 ms, or 1,000 ms with one loop failed (CTL-02). A
   focused, stationary 400 W beam goes through 1.9 mm stainless in about 5 ms (0.2-110, C44). **Flips if:** the wall's
   passive rating at a stray beam's real spot size covers the stop time, and the LSO accepts PL c with the daily proof
   test. **Settle it:** time the laser's emission-off at low power with a photodiode and a scope when the lid opens.
   Then run a burn test on a wall coupon at the stray-beam spot size, scaled down in power. Put both, and PR 500's PL
   finding, to the LSO.
3. **The chiller bought now has nothing holding the laser under IPG's 3.5 bar, and it may overload its 20 A circuit.**
   The CW-6000DN's pump reaches 2.7 / 2.8-4 / 5.2 bar near shut-off (R13, C49). The cooling README asks for a bypass
   under 3.5 bar. The PR 547/557 cut, though, moved the loop's relief valve, bypass and gauges to `later` with L10w,
   and the chiller came in without them (THM-32). Open PR 500 adds a ball-valve bypass, but no relief or gauge. TEYU
   lists 7.5-17.4 A for the DN against 16 A continuous on a 20 A circuit (THM-14, C48). Cloudray lists it "Not in
   Stock, Consult". The $999 shown is the default 220 V variant's price; the DN's wasn't confirmed, and Cloudray's
   30-day return excludes items of $1,000 or more (CST-11). **Flips if:** the pump's dead-head pressure is under about
   3.2 bar and the nameplate is 16 A or less. **Settle it:** before connecting the laser, dead-head the pump into a
   $10-35 gauge and read the nameplate. Clamp-meter it at full load.
4. **The process window was checked at a 30 µm layer, but the powder makes about 60 µm, and the absorptivity could be
   higher than the model's.** At steady state the powder layer is the step divided by its packing: 55/60/70 µm for a
   30 µm step (R18, C64; the design's own powder notes agree). The process model tests lack of fusion at 30 µm
   (PW-04). Its Tang sum for the 255 W, 1.25 m/s, 0.10 mm set reaches 1.0 at about 66 µm, so the margin is almost
   gone. On the other side, R02 expects a melt-pool absorptivity of 0.35 (0.25-0.50, C06), above the set's own keyhole
   flip at 0.27. The model's 0.20 was fitted mostly on AlSi10Mg + 4 % Cu tracks (PW-05, LAS-13). The window narrows
   from both sides. **Flips if:** the effective layer is above about 66 µm (lack of fusion) or A is above 0.27
   (keyhole). **Settle it:** weigh ten dry-spread layers on a tared plate to get the real packing and layer. Then run
   the first cube ladder across both edges (King 13-30, Tang 0.7-1.2) and section it.
5. **A cross-flow of 86 L/min is above the lift onset for AlSi10Mg.** R08 puts the onset at 66 L/min (52-83) at the
   plate's leading edge. The design's own CFD has the shear over the pick-up band on part of the plate (GAS-14,
   GAS-12, C32). Removal needs 63-92 L/min (C33), so the window is 63-83 L/min at best, and may be empty. For 316L, 86
   L/min fits. **Flips if:** a spread layer stays put at 86 L/min. **Settle it:** blow test with the laser off. Spread
   a layer, run 50, 65 and 86 L/min for a minute each, then photograph and weigh the layer.
6. **$49 of headroom, against several open items that each cost more.** The `now` total is $34,950.98 (CST-01,
   CST-02). Still open: the Nilfisk vacuum's Group E approval for AlSi10Mg ($3,190 if it fails; EHS-26, CST-05, C67),
   a Windows PC if the XY2-100 controller misses its Jan 12 bench gate ($414.99, or $0 from CAEDM; CTL-35), PL d
   relays ($143-286), the chiller path's relief and gauge (about $125-160, THM-32) and the chiller's freight ($200
   assumed). Open PRs 562, 556 and 500 each recompute the total: $983.47, $45.34 and $20.99 of headroom. **Flips if:**
   any one of these lands. **Settle it:** get Nilfisk's written approval for AlSi10Mg (and read the vacuum's
   nameplate), ask CAEDM for the loan PC now, and get Cloudray's freight and ship date in writing. The RTC4 card is
   budgeted at $408.80 (its $400 row plus $8.80 shipping in `budget.py`); its listing now shows $340 with free
   shipping, which frees about $69 (CTL-08).
7. **The T3 hopper is short, and the dose factor is about 2.1, not 1.8.** Once the denser melted layer over the bars
   is counted (they cover 71 % of the plate), the T3 build needs 198 g (157-255, R09, C35). That's above the hopper's
   ~175 g brim fill (POW-11). The real-size spreading run on ORC (PR 539, still running) lands 47-49 % of the dose on
   the plate, so the dose factor is about 2.1 (POW-02). Its hopper also flows about 30 % faster than the coarse-grain
   runs (POW-26). A Ø40 build of 10-15 mm cubes needs 56 g (31-87) against the Ø40 hopper's ~27.5 g usable fill (C36,
   POW-05). **Flips if:** the measured dose factor is under about 1.7 and the hopper fill is over 200 g. **Settle
   it:** measure the bought lot's apparent and tap density. Calibrate the dose per stroke by weighing ten strokes, and
   run a 20-layer dry spread, weighing what lands and what overflows.
8. **A three-bar build takes 18.5 h unless the block runs below the plate's set point.** With the block at set point
   and the controller's +5 K band, R14 gets 18.5 h (7.3-62, C51), against the design's 5.5-11 h (PW-15). With the
   block 20 K below, it gets 5.4 h, which agrees with the design's 4.1-6.2 h (C52). The absorbed fraction (0.3-0.6,
   PW-13) and the conductance (CTL-21) drive it, and neither has been measured. At R14's expected conductance (2.5
   W/K), even the low absorbed fraction (0.3) takes 14.1 h. **Flips if:** the block runs about 20 K below the plate's
   set point (5.4 h), or the decay test finds G near 5 W/K with an absorbed fraction near 0.3 (7.3 h, R14's low case).
   **Settle it:** run a decay test (heat to 200 °C, cut the heaters, log plate and block) to get G. Then a one-layer
   heat test, scanning a known energy and logging the plate's rise, to get the absorbed fraction.
9. **The screw piston's rails may tilt the plate by most of a layer over a build.** With class C MGN12 rails, the
   plate's tilt across 112 mm changes by 20-25 µm over 15 mm. Unclassed rails aren't bounded by any catalog. The
   $22.79 Amazon pair states no class (STR-19), so treat it as unclassed (C71). The per-layer step error is ±2 µm
   (1-5) at 8-16 microsteps (STR-17, C68). **Flips if:** the tilt change is over 20 µm. Then fit H-class rails or a
   tilt adjustment. **Settle it:** a dial-indicator test, with R15b's pass marks.
10. **The frame target is unsettled: 60 Hz in the base, 25 Hz in PR 562, 60 Hz again in PR 500, and the floor is
    unmeasured.** R06 finds that the floor's vibration sets what the frame needs. At VC-A the spot moves 12 µm at 34
    Hz and 6.7 µm at 60 Hz (C25). The as-drawn frame's modes sit on the fans' lines: 33.3 Hz on the 34 Hz bench mode
    and 48.3 Hz on the 46 Hz rigid-base mode (C27). **Flips if:** the floor is under VC-C (12.5 µm/s). Then the
    as-drawn 34 Hz frame passes. **Settle it:** a knock test on the frame and the bench, and a floor-velocity reading
    at the bench (a phone accelerometer will do for a first look; STR-27).

Also consequential, but bounded or with a known fix:

- **The cover slide on order is uncoated, but the optics and back-reflection analyses assume a V-coated one**
  (LAS-10). Uncoated, the stack transmits 0.915 and puts a 13.5 W ghost on the tube. A V-coated slide is about
  $200-400 (estimate), against $49 of headroom.
- **IPG's back-reflection limit is unknown** (LAS-18, LAS-19). The worst non-flat return is 4.4-4.65 W into the core
  (C11). The YLR family's manual does have a "High Back Reflection Level" status bit (C14). Read it over RS-232 on
  day 0, and ask IPG for the trip level by serial number.
- **Room O₂: where the cylinders stand matters more than the alarm.** One cylinder emptied into the ~37 m³ booth
  takes it to 16 % O₂ (EHS-23, C45). A broken line gets below 19.5 % in 10-40 s (GAS-32, C47), and the sensor's
  height assumes well-mixed air (GAS-29). EHS's "no O₂ detection needed" holds only for the open room.
- **The dew-point check has no room sensor in the `now` set** (THM-04; open PR 510). At 26 °C and 70 % RH the dew
  point is 20.1 °C against a 22 °C supply (C18). A $15 hygrometer reading before arming covers it.
- **The XY2-100 controller is the `now` scan path, but its firmware is still on open PR 556** (CTL-10, CTL-35).
  Nothing has run on hardware yet. Its gate drops in 30 µs, where the RTC4 path has no hardware drop (CTL-27).

## Cheap measurements on day 0 or 1

| # | measurement | tools | settles | pass mark |
|---|---|---|---|---|
| 1 | Chiller pump pressure, dead-headed, before the laser is connected; nameplate amps; clamp meter at full load | a 0-100 psi gauge ($10-35), clamp meter | THM-32, THM-07, THM-14 | under 3.2 bar (or a bypass set to 2.5 bar); nameplate 16 A or less |
| 2 | Room temperature and humidity at the bench; the building chilled water's temperature at the atomizer's tap | hygrometer ($15), thermometer | THM-04, CTL-25, THM-01 | dew point at least 2 K under the 22 °C supply; building water 5.5-10 °C as assumed |
| 3 | Laser power at 10, 25, 50, 64 (255 W) and 100 % of set, at the plate, through the window and slide | the calorimetric dump (L9) or a power meter | LAS-11, LAS-01, PW-17, LAS-31 | within ±5 % of the set curve; about 0.87 of set at the plate (C01) |
| 4 | Laser emission-off time when the lid interlock opens, at low power; read the STA register | photodiode, scope (PicoScope), RS-232 | CTL-02, EHS-10, LAS-19 | 500 ms or less; back-reflection bit present and readable |
| 5 | Burn test of the wall material at the stray-beam spot size, scaled power | the laser at low power, a coupon | EHS-10, EHS-01 | no burn-through within the stop time, scaled to 400 W |
| 6 | Knock test of the frame on its bench; floor velocity at the bench; fan and pump speeds | phone accelerometer or a piezo and the scope | STR-01, STR-03, STR-27, STR-11 | first mode at 25 Hz or more and 15 % or more from 28.75, 33.3, 48.3 and 60 Hz; floor at VC-A (50 µm/s) or better |
| 7 | Bought powder: apparent and tap density, Hall or Carney flow | graduated cylinder, scale, funnel | POW-13, POW-14, POW-03 | apparent about 1.35-1.45 g/cm³; flows through the Carney funnel |
| 8 | Ten dry-spread layers at 30 µm on a tared plate, weighed; dose per stroke (ten strokes weighed) | scale | PW-04, POW-02, POW-03, POW-07, POW-11 | effective layer 66 µm or less; dose factor known before the T3 load is set |
| 9 | Blow test: spread a layer, laser off, 50 / 65 / 86 L/min for a minute each | flowmeter, camera, scale | GAS-12, GAS-14 | no visible movement at the leading edge at the flow chosen |
| 10 | Argon use: the regulator's gauge before and after the first purge and the first Ø40 build; the box's O₂ floor at 2 and 5 L/min | regulator gauge, trace analyzer | GAS-18, GAS-08, GAS-02 | std m³ per hour at each flow, extrapolated to a T3 build; floor under 150 ppm |
| 11 | Screw piston: 50 layers of 30 µm, four-corner tilt at z = 0, 5, 10, 15 mm, back-drive force with the motor off | 1 µm dial indicator, force gauge or weights | STR-17, STR-18, STR-19 | 30 ± 3 µm per layer, 1.50 mm ± 5 µm over 50; tilt change 10 µm or less; back-drive force at least 2x the bed weight (R15b) |
| 12 | Plate-to-block decay (heat to 200 °C, heaters off, log both) and a one-layer heat test | the bed's thermocouples, ftctl's log | CTL-21, PW-13, PW-15 | G 1.5-3 W/K; absorbed fraction 0.3-0.6 |
| 13 | Circuit B's current at warm-up | clamp meter | THM-16, THM-17 | 16 A or less on a 20 A circuit (12 A or less on a 15 A one) |
| 14 | Cover slide transmission after the first build, with a clean slide for comparison | power meter | LAS-23, LAS-10 | loss 1 % or less; replace above it |

## The ranking: what each consequential assumption drives, and how far off it can be

High-consequence rows that aren't settled, least confident first. Each one's full decision text is in the register's
`decisions` column. The flip threshold says how far the value would have to be off to change that decision.

<!-- BEGIN ranked (written by make_readme.py) -->
84 rows.

| id | assumption | value | status, confidence | flips if |
|---|---|---|---|---|
| CTL-12 | Performance level of the lid-open to emission-off function | PL d level | mismatch, L | If IPG will not state the loops' category, the chain's PL is unknown and the LSO may ask for the contactors |
| EHS-10 | Energy on a stationary spot before the beam stops, via the safety cha… | 8.0 (20 ms); 0.4 (1 ms); 40 (100 ms) J | mismatch, L | If the beam-catch strip/box wall cannot hold 200 J on a stationary spot at 76 um: burn test (IEC 60825-4 style) needed, not the screening calculation |
| EHS-26 | The lab's Nilfisk CFM 118EXP counts as the NFPA 484/660 combustible-m… | $0 if it passes; $3,190 if not USD | mismatch, L | Failing the check costs $3,190, which breaks the cap |
| GAS-12 | FT-1T3 cross-flow rate while lasing | 86 L/min in the box (72.5 std at Provo) | mismatch, L | below about 70 L/min the blanks drop under 2.4 m/s mean (-15 %); above 100 std L/min the cap and relief resize |
| GAS-14 | bed shear against powder pick-up (upper limit on the flow) | 0.118 (upper edge of the 63 um pick-up band 0.0525-0.118);… | mismatch, L | if the real threshold is half (0.06 Pa), about a fifth to a half of the plate lifts at 86 L/min: the flow would drop to about 60 L/min and fail the 2.5 m/s |
| GAS-27 | percent-range O2 transmitter on the exhaust (second OX-6) and lid-ope… | 0-25 %; lid may open at >= 19.5 % (195,000 ppm); heaters on… | mismatch, L | if the unit's accuracy is worse than +-1 % O2, a lid opening at a nominal 19.5 % could be at 18.5 %: the box would be a breathing hazard |
| GAS-29 | room O2 sensor height | 1.5 (5 ft breathing level per Macurco); 0.3-0.45 for argon… | mismatch, L | if a leak pools a 1 m3 layer at the floor of a 37 m3 enclosure, a person bending down sees 0 % O2 before a 5 ft sensor reads 19.5 % |
| LAS-13 | absorptivity of AlSi10Mg for the melt-pool model (effective) | 0.20 (0.199 fit) 1 | mismatch, L | A 0.30 (+50 %): keyhole onset falls to ~255 W at 1 m/s and the 255 W set sits at King ~33 (above 30): the starting set would key-hole |
| LAS-28 | guide laser power and class | 0.1-1.0 (Class 2M) mW | mismatch, L | if the guide is Class 3R (up to 5 mW), the open-box service rule must change to eyewear/LSO review |
| POW-14 | Hall flow of the lot (hopper free-flow premise) | 0.95 (Kraner); none for finer or commercial 20-63 um lots g… | mismatch, L | If the bought lot has Carney flow over ~20 s/50 g or no flow, expect arching at 1.5 mm: needs a wider slit with the shutter, or the piston feed |
| POW-19 | Layer thickness against particle size (30 um layer, D90 ~55 um) | 30 (D50 37, D90 55) um | mismatch, L | If real layers need a gap above ~60 um (1.1 D90), 30 um steps give a short layer: switch to 50-60 um layers, which also changes the power set point |
| POW-24 | DEM cohesion: JKR work of adhesion Gamma | 1.0 (base), 0.5-3 explored; scaled by l=6 in the hopper mJ/… | mismatch, L | At Gamma 0.5 a motor-off hopper leaks (~0.2 s after stop); below that the vibrator pulse does not set the dose and the shutter is needed for AlSi10Mg too |
| PW-05 | Absorptivity of the powder bed in the melt-pool model (fitted) | 0.20 (0.175-0.24) 1 | mismatch, L | At fixed 255 W, 1.25 m/s, 200 C: Tang >1 (lack of fusion) below A 0.105; King >30 (keyhole) above A 0.27. At 200 W through 0.87 optics (174 W) the AlSi10Mg window closes… |
| STR-09 | the bench the frame stands on | Global 606987BL, 72x36 in., 1-3/4 in. maple, 2 in. 14 ga le… | mismatch, L | A bench softer than the modeled one (bench costs ~13 Hz; if its first mode is under ~15 Hz it joins the loop, per PR 562's knock test) fails the 25 Hz line; a stiffer be… |
| CST-15 | PO / requisition time over $3,500 | 5-15 (expected 10) office days | inconsistent, L | Using the used stage and screw piston removes about 2-3 weeks of PO lag but adds commissioning of a new BYU-built piston. |
| EHS-34 | What CB 154 already has, as assumed (summary) | Class D yes; vacuum yes (unverified); respirators yes; stor… | inconsistent, L | All owned items failing: +$4,906 over the cap |
| GAS-08 | O2 floor of leaks and permeation at the purge or build flow | 150 (ftctl) against 2-50 (0-D budget) ppm O2 | inconsistent, L | floor above 1000 ppm at the build flow (a leak of about 0.14 L/min at 86 L/min inward) would stop every layer start |
| GAS-18 | argon per T3 build, start to safe-to-open | 15 (14.9-15.3) std m3 | inconsistent, L | above ~17 std m3 a build two cylinders on the manifold run out mid-build: a third cylinder or a changeover hold (or low flow between scans, GAS-19) |
| GAS-23 | flow cap and relief sizing flow | 100 std L/min cap (fast_track.py); PR 506: O'Keefe No. 81,… | inconsistent, L | if the HEPA's drop at 86 L/min is 35 mbar (the Whatman CAP75 value) rather than the estimated 1-2 mbar, the box relief opens and argon spills: measure the element before… |
| PW-15 | Build time, three sub-size E8 bars on the T3 bed (11 mm tall, 366 lay… | 5.5-11.0 h | inconsistent, L | A 12 h build is past one attended day; above about 14 h the build needs an overnight pause plan (PR 562 suggests pausing only in the top grip) |
| STR-01 | frame minimum: first head-against-bed mode | 60 (100 goal) Hz | inconsistent, L | If the real forcing is within ~3x of 562's estimates, any frame >= 25 Hz holds spot motion under ~10 um (10 % of the 80-110 um spot); then the 60 Hz line, and the welded… |
| CST-16 | first coupons week (FT-1) | Thu Feb 4 (Feb 9 high) date | stale, L | n/a |
| CTL-28 | Reliability model: FT-1 first-year availability | 59 as designed; 84 with the changes % | stale, L | If true availability is 40 % not 59 %, schedule slips; spares purchase does not change unless a single item dominates |
| CST-05 | Nilfisk CFM 118EXP passes as the NFPA 484 vacuum (cost if it fails) | 3189.78 (README: $3,190) USD | unverified, L | Any failure of either check flips: +3,190 against 49 of headroom. |
| CST-06 | T3 well block MK-24-S from Xometry with the bore included in price | 256.99 (README: $257) USD | unverified, L | If the re-quote drops the bore: F1e fallback 350-1,250 (est.) => +93 to +993 over a 254 headroom for the high end; above about +254 net breaks cap. |
| CST-07 | second cylinder and two-cylinder header (G2b) cleared by EHS | 480 USD | unverified, L | EHS no: T3 bed moves to later; saves about 1,500 now but first-bar (T3) slips past first coupons. |
| CST-10 | used Zaber X-LSM150A (recoater) price, shipping and import fee | 1318 (999 + 199 expedited shipping + 120 import fee, estima… | unverified, L | Listing sold: back to new stage 3,004 + PO delay (first coupons about Feb 4) and about 1,700 more cost. |
| CST-11 | CW-6000DN chiller price, stock and freight | 999 USD | unverified, L | Ships from China (3-6 weeks): S2 full power slips weeks; US dealer +200-400. |
| CST-18 | person-hours per day after Jan 6 | 4 h per person per day | unverified, L | At 2 h/day instead of 4 from Jan 6, first tracks past Jan 15 and shop pieces past Jan 8. |
| CST-20 | critical path: LSO, Facilities, EKSMA beam dump, EHS field evaluation | Jan 11-13 date | unverified, L | Any gate after Jan 13 moves first tracks one-for-one. |
| CTL-10 | Scan path controller choice and its protections (PR 556 Pico 2 XY2-10… | Pico 2 XY2-100 board is the now scan path; RTC4 card kept a… | unverified, L | If the controller needs more than ~2 working weeks of bench time, the RTC4 and a PC become the path; a gate drop slower than the beam's tolerance (a parked beam melts in… |
| CTL-29 | Scanner and scan card failure rate (FT-1 as built) | 0.3-1.5 a year; used parts 0.9 probability events/yr | unverified, L | Spare second head+card ($1,500-2,000) pays if its yearly chance of needing it exceeds ~25 % (about the model's range) |
| CTL-35 | the XY2-100 controller board passes its Jan 12 bench gate | Jan 12; fallback a Windows PC ($414.99 refurbished, or CAED… | unverified, L | If the board misses Jan 12, the RTC4 card needs a Windows PC: $0 only if CAEDM lends one. |
| EHS-01 | FT-1 is Class 1 in operation (embedded Class 4 laser in a sealed stai… | Class 1 class | unverified, L | If the LSO calls it Class 4 (controlled area, door interlock/lit sign, barrier): +$500 lit sign, +$2,000-3,000 curtain or +$3,700-4,000 PLSP-02 (+4.6 wk first bars if be… |
| EHS-12 | No service barrier: every step above the guide laser runs with the bo… | 0 barriers | unverified, L | LSO picks a fallback: +$2,000-3,000 (curtain, no delay) or +$3,720-4,500 and +4.6 wk (PLSP-02 before first light) |
| EHS-14 | First light at S2 runs as Class 4 until the LSO's Class 1 seam check… | eyewear on, NOTICE sign posted rule | unverified, L | If the LSO will not allow first light before registration completes, S2 slips by the review time (5-15 working days modeled) |
| EHS-15 | LSO registration and SOP lead time | 5-15 working days | unverified, L | Over ~15 working days the first light slips week for week; the shops close Dec 18 - Jan 5, so reviews that run through the break are the likely case |
| EHS-17 | EHS has approved the lab's aluminum work, so FT-1 needs a confirmatio… | approved status | unverified, L | If EHS wants a full dust hazard analysis (NFPA 660 Ch 7) before powder: weeks, and FT-0 can still run (no powder), but first coupons slip |
| EHS-19 | EHS's OK for a second FT-1 cylinder on a manifold (T3 bed) | not obtained status | unverified, L | A 'no' sends bars (the T3 bed, ~$1,500 of lines) back to later; with the Nilfisk failing too the now plan is $1,500-2,900 over the cap |
| EHS-33 | Hot-work permit and UL 2011 field evaluation not required for laser m… | not required (assumed) status | unverified, L | If a field evaluation is required: weeks and unknown cost; FT-1 cannot run powder until it passes |
| LAS-04 | collimated beam diameter at the scan head | 5 mm | unverified, L | 7.5 mm beam: spot 51 um, z_R 1.7 mm, focus tolerance 0.8 mm: the 0.3 mm focus steps and 76 um process maps would be wrong |
| LAS-19 | laser has back-reflection protection or alarm (STA bit 3) | unknown | unverified, L | if the unit has no alarm, the only protection is the geometry and ftctl software; flip means adding a return photodiode (~$1,000 estimate) or isolator first |
| PW-13 | Share of laser energy absorbed by the plate and part (heat input to t… | 0.3-0.6 1 | unverified, L | Linear: the build time is A x E / P_allowed, so a 2x error in A is a 2x error in the dwell |
| STR-10 | T-slot joint stiffness (single 30-4302 bracket) | 3000 N.m/rad and 20 N/um (1-10 kN.m/rad, 10-50 kN/mm range)… | unverified, L | Frequency scales roughly with sqrt(joint stiffness) in the joint-limited modes; a 2x softer joint takes ~34 Hz toward ~28 Hz, still above PR 562's 25 Hz line but under a… |
| STR-19 | piston tilt error across travel (pitch, roll, yaw) | screw piston on MGN12 rails: 5 (H) / 20-25 (C) / 100-190 (u… | unverified, L | If the tilt really varies by 2 mrad over the build, a 15 mm tall part has a 30 um (one layer) height gradient: needs a re-level at the plate, or limit to 5 mm coupons (1… |
| THM-03 | spare building chilled-water capacity for the laser branch | 3-8 (up to 2.5 kW) L/min | unverified, L | no spare 3-8 L/min, or plant shuts down often: chiller (already the now plan) |
| CST-17 | first tracks (FT-0) date | Thu Jan 14 (Fri Jan 15 more likely) date | bounded, L | Slip of 1 working day each for PC/LSO word, chiller, EHS |
| CTL-30 | Laser source failure rate (FT-1 as built) | 0.15-0.8 a year (vendor claim: diode MTBF > 100,000 h) even… | bounded, L | At the vendor's rate (0.02 a year) the spare laser ($1,300+) would not pay for itself; at 0.8 a year it would |
| EHS-23 | O2 after a full cylinder dump in the booth versus the room | 16.2 (booth ~37 m3, 1 cyl); 12.5 (2 cyl); 20.1 (room ~230 m… | bounded, L | Cylinders in the booth: monitor and restraint are required in practice; in the open room: 20 % O2 even for a full dump |
| LAS-18 | worst return into the fiber after all changes | 4.65 core / 18 cladding W | bounded, L | a stripper limit below ~5 W / 20 W (unknown) would require the isolator or a 1 deg tilt; limit above 100 W: no change |
| STR-18 | piston backlash vs net load sign on down-steps | < 35 unloaded; < 10 at 10 N; drag 7-45 N vs 4.2 N lifted um… | bounded, L | If the drag falls under 4.2 N (greased O-ring, lighter squeeze) the net load changes sign and the plate floats up to 35 um: one layer. Measure with the stage at commissi… |
| THM-04 | CB 154 room temperature and relative humidity for the dew-point check | 20-26 C; 20-70 % RH | bounded, L | room dew point above about 20 C (22 C set point, no margin): rises to 26 C/70 % RH. Measure it with a 20 USD logger on day 0 |
| CTL-02 | Laser interlock response, loops open to diode power removed | 500 (1000 with one discharge channel failed) ms | mismatch, M | If the beam must be off in under 500 ms with one channel failed, the gate/K3 path must carry it alone; the diode-supply path cannot |
| GAS-24 | trace O2 analyzer range and accuracy (Alpha Omega Series 3000) | 0-10,000 ppm; +-1 % of full scale (+-100 ppm); linearity +-… | mismatch, M | boost/purge-quality decisions below about 500 ppm need a 0-1,000 or three-range unit: a different listing, +$0-300 |
| LAS-29 | laser coolant inlet temperature and flow | 21-25 inlet; >= 3.5 C / L/min | mismatch, M | a 400-SM-EOS needing 15-35 C is fine either way; if it needs >=30 C the heat-exchanger loop, not the chiller, is the problem |
| THM-14 | chiller circuit C: a dedicated 120 V 20 A circuit carries the CW-6000… | 17.4 (max) vs 16 (80 % of 20 A) A | mismatch, M | read the nameplate on arrival: if the full-load amps are above 16 A, ask for a 30 A circuit (about $500-1,000 more) |
| THM-32 | overpressure protection on the chiller-to-laser water path in the now… | none bought now: relief valve (B0349), bypass (B0344) and g… | mismatch, M | If the chiller's dead-head pressure (a $10-35 gauge on day 0) reads under about 3.2 bar, no relief is needed; above it, fit the relief or a pressure regulator before the… |
| EHS-20 | Argon per T3 build and cylinder size (what the second cylinder is for) | 15 per build; 9.5 per size-300 cylinder (1.6 cylinders) std… | inconsistent, M | Above 1.0 cylinder a build, one cylinder cannot finish a T3 build: the EHS answer is on the critical path for bars |
| GAS-13 | PR 397's 110 L/min recipe flow | 110 L/min in the box | inconsistent, M | 110 L/min needs a larger cap orifice and relief: the O'Keefe No. 81 passes 96.7 std (114.6 L/min box) at 30 psig, only 4 L/min above 110 box |
| POW-06 | Ø40 hopper slit width and lip height | 1.5 ± 0.2 slit; lips 1.0 ± 0.15 above the powder plane mm | inconsistent, M | The slit sets the dose: above ~2-2.5 mm AlSi10Mg keeps pouring after the brake (3.0 mm: ~6 g a stroke, 90x a layer) |
| PW-18 | Laser power available: bought 400 W vs studies at 300 W and 200 W | 400 (L1); 300; 200 (L1b) W | inconsistent, M | If the 400 W unit is gone and L1b (200 W) is used: 174 W at the powder opens 2 of 8 alloys at 30 um on a 25 C plate; 255 W is out of reach |
| STR-03 | first head-against-bed mode, anchored Global bench, as drawn, head 7.… | 33.7 Hz | inconsistent, M | Only a >= 25 Hz line (PR 562) or a >= 60 Hz line decides anything; at 33 Hz vs 25 Hz the margin is ~30 %; a bench or joint error of ~25 % in stiffness (stiffness ~ f^2:… |
| THM-16 | circuit B total draw, peak | 15.2 A | inconsistent, M | continuous load above 16 A on a 20 A circuit (or 12 A on a 15 A circuit): a second circuit; a 15.2 A peak is 95 % of 16 A, so 0.8 A of error flips it |
| GAS-32 | time to 19.5 % O2 in the booth after a regulator or line failure | 10-23 (7-39) s | unverified, M | If the cylinders stand in the open room (~206-230 m3) a full dump stays near 20 % O2. |
| LAS-01 | laser nominal output power (IPG YLR-400-SM-EOS, L1) | 400 W | unverified, M | below ~340 W at the laser the starting set (255 W at plate) loses its margin; a 300 W laser is already studied (power_120v_check.py): window shrinks but opens |
| LAS-12 | starting-set laser power (AlSi10Mg cubes) | 255 W | unverified, M | needs +-25 % tolerance; the ladder (155-355 W) brackets it; below 200 W the set doesn't melt-through at 30 um |
| CST-08 | used YLR-400 laser price and freight | 2399.99 USD | bounded, M | Listing gone: backup laser needed; a new/PRC laser is thousands more (parts.csv L2p1 etc). |
| CST-14 | ME Orders lag: approval to vendor, and to hand | 1 office day; 2-4 business days in stock days | bounded, M | Closed scenario: in-stock items slip about 2 weeks; first tracks Jan 14 holds only if nothing else sits on the path. |
| CST-25 | return windows and critical-part test dates | 30 days (laser 30 from delivery) days | bounded, M | Delay of first power past Feb 4 loses the guarantee on a 2,700 laser. |
| CTL-11 | Daily proof test of the interlock chain (devices operated one at a ti… | daily interval | bounded, M | If the test is skipped for more than a few days the Cat 3 / PL d argument for the chain lapses |
| CTL-13 | O2 level at which a layer may start | 1,000 ppm | bounded, M | A target of 100-300 ppm would lengthen the purge by ~ln(10)/ln(...) about 1.5-2x (3.1 min to about 5-6 min by the CFD scale) and raise argon use |
| CTL-18 | Temperature switch (stray beam backstop) opening point | 75 +/- 5 (reset ~50) C | bounded, M | If the switches open at 90 C, a 400 W beam on an aperture edge could reach the window before the chain opens |
| GAS-06 | O2 level at which a layer may start | 1000 ppm O2 | bounded, M | if the first coupons show oxide-driven porosity or lack of fusion at 1000 ppm, the fix is the flow cap/boost to ~100 ppm (loop option) or FT-1V pump-purge ($44-66k) |
| GAS-11 | cross-flow speed over the plate, mean at 3 mm | 2.5 m/s | bounded, M | at 2.0 m/s mean: 88 L/min recipe saves 3-4 m3 per build (argon/options.md row C); at lower speeds spatter and plume removal fail first at the far blank |
| GAS-30 | room and enclosure volume used for the argon-release scenario | 206 (whole room, 9 ft ceiling assumed) against 36.8 (contai… | bounded, M | if the machine and cylinders are in the 37 m3 enclosure, the full release is below 16 % (GAS-02 fails): cylinders outside the enclosure or one at a time (about 9.5 m3 gi… |
| GAS-31 | steady argon leak scenario for the room alarm | 72-86 L/min (std 72.5 at Provo) | bounded, M | the monitor's relay (K4) must close the argon within about 10 min of a leak starting to hold 19.5 % in the enclosure at 100 L/min |
| LAS-17 | reflectance of polished Al at 1070 nm and the on-axis return | 0.90 (0.85-0.94); 342 (309-357) W | bounded, M | at R 0.5 (rough) the return is still ~190 W: the offset and keep-out, not R, are what protect the fiber |
| PW-06 | Keyhole threshold: King normalized enthalpy | 30 +/- 4 (set margin at <= 22.5) 1 | bounded, M | If Al keyholes at King 20 (the Ke 'keyhole' edge) rather than 30, the in-focus 255 W set is in the transition band: run the 110 um defocused cube B (King 13) |
| PW-07 | Focused spot at the plate (1/e2 diameter) | 76 (w0 38.1) um | bounded, M | Spot 7.5 mm collimator -> 51 um closes the 200 W window; 8 mm beam -> 48 um. A larger spot (110 um) lowers King to 13 and is available by defocus (+4 mm). Peak irradianc… |
| STR-17 | build-piston step-to-step precision needed and X-VSR20A repeatability | need <= 3 (10 % of layer); screw piston +-2 (1-5) per layer… | bounded, M | The need (3 um) is 3x the stage's 1 um; a stage with > 3 um step noise, e.g. a gearbox with 33 um play (sim: 4 um RMS, 10 um worst), fails |
| THM-07 | laser water flow and pressure | 3.5 L/min; 1.5-3.5 bar | bounded, M | pump pressure above 3.5 bar or flow under 3.5 L/min: laser alarm or damage (unit is used) |
| THM-11 | laser heat to water | 1,000 typical / 1,600 high W | bounded, M | heat above about 2.7 kW with the dump, or above 3.14 kW without it, exceeds the CW-6000DN: next chiller |
| THM-17 | 80 % continuous-load rule as applied to circuits B and F | 16 of 20 A | bounded, M | continuous B above 16 A (current 10.8-15.2 A): fails; any added continuous load of about 1 A on top of 15.2 flips it |
| LAS-10 | cover slide coating and window-plus-slide transmission | 0.915 as ordered (uncoated, 3.37 % a face); 0.975 as analyz… | inconsistent, H | if the slide stays uncoated, the 13 W ghost (590 kW/cm2) needs the bare tube and a check after the first full-power build; a V-coated slide ($200-400, estimate) removes… |
<!-- END ranked -->

## Inconsistencies: one number used two ways

PR 509 fixed ten of these. The register still has 42. The ones that matter most:

- **The cover slide** (LAS-10): uncoated on the order, V-coated in the optics and back-reflection analyses.
- **Argon per T3 build** (GAS-18, GAS-13, EHS-20): 15.1 std m³ in `fast_track.py` and the README, 18.4-18.8 with
  ftctl's default, 20-24 at PR 397's 110 L/min. The 86 vs 110 L/min recipe itself isn't settled.
- **The T3 build time** (PW-15): five numbers, 4.06 to 11 h, from different recoat speeds, bands and block set
  points. The dwell band is 10 K in the build-time model, 5 K in ftctl and 3 K in PR 266 (PW-14, CTL-20).
- **The box's O₂ floor** (GAS-08): 150 ppm in ftctl, 2-50 ppm in the 0-D budget.
- **Circuit B** (THM-16): 15.2 A, 14.4 A and 14.0 A in three places.
- **The frame line** (STR-01): 60 Hz in the base, 25 Hz in PR 562, 60 Hz again in PR 500.
- **The flow cap and relief** (GAS-23): 100 std L/min on main, O'Keefe No. 81 at 96.7 std in PR 506.
- **The dose factor** (POW-02): 1.8 in the design, 2.0 in ftctl and the DEM, about 2.1 from PR 539's real-size runs.
- **The plate-to-block conductance and absorbed fraction in ftctl** (CTL-21, CTL-22): 0.9 W/K is the Ø40 default
  while the T3 FE gives 2.0, and 0.45 in config against 0.199 from PR 508.
- **The schedule** (CST-15, CST-16): the break plan still has the $6,000 Zaber requisition and first coupons on
  Feb 4. PRs 562 and 556 say Jan 26-27.
- **What CB 154 already has** (EHS-34): `day0/safety-equipment.md` lists the Class D, vacuum and O₂ monitor as
  unknown and prices them in. The budget treats them as already in the lab. No walk-through is recorded between the
  two.

<!-- BEGIN inconsistent (written by make_readme.py) -->
42 rows.

| id | consequence | assumption | value used here | the other value(s), from the check |
|---|---|---|---|---|
| CST-15 | H | PO / requisition time over $3,500 | 5-15 (expected 10) | break-plan.md:80 still has the $6,000 Zaber requisition and first coupons Feb 4; budget README:17-27 now buys the used X-LSM150A (eBay, ME Orders) and a BYU-built piston, which removes the requisition from the path. Break plan no… |
| EHS-20 | H | Argon per T3 build and cylinder size (what the second cylin… | 15 per build; 9.5 per size-300 cylinder (1.6… | pareto/README.md:418 says at 110 L/min a build uses about 2.0 cylinders; FT-1T3 at 86 L/min is 1.6. Different flow, same cylinder. 336 ft3 = 9.52 m3 confirmed. Gas area owns the flow value. |
| EHS-34 | H | What CB 154 already has, as assumed (summary) | Class D yes; vacuum yes (unverified); respir… | day0/safety-equipment.md §3.4 (2026-12-13) lists the Class D, vacuum, O2 monitor, eyewash, first aid, racks and storage as 'unknown' and prices them in; budget-35k (2026-12-17) treats Class D, vacuum, respirators and storage as '… |
| GAS-08 | H | O2 floor of leaks and permeation at the purge or build flow | 150 (ftctl) against 2-50 (0-D budget) | config.py:27 floor_ppm 150 (leak sized so O2 at the build flow equals 150 ppm); o2_budget.py and results.md: 2 ppm argon + 0.1-0.5 permeation + up to 2.4 trapped air + 2.9 seam gap = a few ppm at 27 L/min, 9-48 ppm at the 2 L/min… |
| GAS-13 | H | PR 397's 110 L/min recipe flow | 110 | Argon per build at 110 L/min: README:325 and :442 give 20-24 std m3; out/summary.md and analysis/argon/options.md row B give 18.8-19.3 (instant switching) and row H 20.4-20.8 with real switching times, 23.3-23.8 without low flow… |
| GAS-18 | H | argon per T3 build, start to safe-to-open | 15 (14.9-15.3) | 15.1 (fast_track.py, README:324, parts.csv G2b) assumes the flow drops to 2 L/min whenever the laser is off, but ftctl's default keeps the full flow through every recoat (Config.argon_low_between_scans False, config.py:367): 18.4… |
| GAS-23 | H | flow cap and relief sizing flow | 100 std L/min cap (fast_track.py); PR 506: O… | README:322 'about 119 L/min under +20 mbar' and fast_track.py CAP_SLPM 100 std (about 120 box) on main; PR 506 changes the cap to No. 81 with 96.7 std (114.6 box) and the line relief to 40 psig (119 std, 142 box). The door corner… |
| LAS-10 | H | cover slide coating and window-plus-slide transmission | 0.915 as ordered (uncoated, 3.37 % a face);… | Order row B0096 (plan-rows.csv:35) and parts.csv L8b buy an UNCOATED Esco P140040 slide (2 for $245); the back-reflection README (line 16, 'the planned V-coated slide'), README 10.6 and ft1t3-optics.md ('Use a V-coated slide', st… |
| POW-06 | H | Ø40 hopper slit width and lip height | 1.5 ± 0.2 slit; lips 1.0 ± 0.15 above the po… | Current design (README:819, cad/README:120-141, parts.csv M3) is 1.5 mm. analysis/out/configurations/README.md:505 and :73 still describe the Ø40 hopper as a 3.0 mm slot (6 g a stroke, 7 strokes a fill): that section predates #41… |
| PW-15 | H | Build time, three sub-size E8 bars on the T3 bed (11 mm tal… | 5.5-11.0 | Five numbers: 4.06 h no dwell, 34.3 s list + 5.6 s X-LSM150B recoat (process/README.md:354); 4.6 h no dwell, 33.8 s + 11.8 s on the used X-LSM150A (PR 562's table); 4.1-6.2 h block 20 K below (README:926); 5.5-11.0 h block at set… |
| PW-18 | H | Laser power available: bought 400 W vs studies at 300 W and… | 400 (L1); 300; 200 (L1b) | The processing numbers (issue 390: 258-261 W, 300 W laser, defocus) were derived for a 300 W laser; the machine is bought around a 400 W water-cooled YLR-400-SM-EOS (200-240 V, 10 A label) whose 297 W-at-the-laser set is only 74… |
| STR-01 | H | frame minimum: first head-against-bed mode | 60 (100 goal) | Traced to first statement: no derivation; Sterling never set it (requirements_front.csv:100, requirements/README.md:152). PR 562 section D bounds the need: single-mode model, 10 kg modal mass, 2 % damping, share 0.53 gives 4.7 um… |
| STR-03 | H | first head-against-bed mode, anchored Global bench, as draw… | 33.7 | Headline 33.7 uses MK-09 at 7.14 kg; with the real 10.37 kg the same run gives 33.2 (fixturing.md:45, README.md:1444). On the 9/18 mm mesh the mode reads share 0.43 and the first one past 0.5 is 38.8 Hz (fixturing.md:322). Before… |
| THM-16 | H | circuit B total draw, peak | 15.2 | Four values for the same circuit: power-budget.csv:14 and control/README.md:434, 15.2 A max / 558 W typical (current); day0/README.md:149 and control/diagrams/draw.py:171 (power single-line), ~440 W typical, 14.4 A (also ~1.1 kW… |
| CTL-03 | M | Laser gate (MODULATION INPUT) response and modulation rate | 20 us rise/fall; up to 50 kHz | control/README.md:496 itself cites the 2007 YLR-SM sheet listing the YLR-500-SM at only 0-5 kHz, against 50 kHz at :495. The 20 us / 50 kHz figures are for the newer generation; this unit is a 2015 SM. Unmeasured; PR 508 check 6… |
| CTL-15 | M | Trace O2 analyzer 90 % response time | 30 (config) against <10 (datasheet) | config.py:35 says the response is not in the sheet; PR 508's check 9 says the sheet gives < 10 s. The sample line, the 0.07-0.15 psig box pressure and the cell's age make 30 s plausible in service; the settle of 90 s adds ~1.5 mi… |
| CTL-20 | M | Dwell: next layer starts when plate is within | +5 (Ø40 default); +10 on the cycle mean (T3… | Three band values in use for related rules; the supervisor's plate-TC band (+5 K) and the FE's mean rule (+10 K) are different definitions, not a conflict, but a reader sees 3, 5 and 10. dwell_max 600 s vs T3 54-108 s layers is s… |
| CTL-21 | M | Plate-to-block thermal conductance | 0.9 (Ø40 default); 2.0 (T3 FE); FE Ø40 0.83… | Ø40 default 0.9 and FE 0.83 agree within 8 %; the T3's 2.0 W/K reflects different geometry and is the bed now first in the order. The README table (:571) is built on 0.9 and so overstates the T3's dwell if 2.0 holds. The decay te… |
| CTL-22 | M | Absorptivity of the laser into the plate for the thermal mo… | 0.45 (config; study 0.3-0.6); 0.199 (PR 508… | config.py:105 0.45 against PR 508's 0.199 for the same alloy and temperature: a 2x difference in the heat deposited, which scales the dwell and heater duty. The process area owns the right value. |
| EHS-02 | M | Laser power used for the hazard numbers | 400 | lso-numbers.md and day0/README.md:60 use 400 W; safety-kit-numbers.md (eyewear, EN 207 damage, barrier tables) is computed at 300 W (YLR-300-AC, L1v1, phase 'not for FT-1'), with 400 W only as a comparison row. Current laser is t… |
| GAS-09 | M | box leak-tightness acceptance (pressure-decay pass mark) | PR 506: >= 83 s from +5.0 to +3.0 in. w.c. (… | Two open PRs set different pass marks: 506 allows 0.1 L/min (re-computed: 23.5 L x 498 Pa / 85.6 kPa / 83 s = 0.099 L/min), 510 allows a decay of 5 mbar in 10 min = 0.014 L/min, 7x tighter. Neither is on main in this checkout. |
| GAS-19 | M | between-scan low flow | 2.0 (ftctl default: full flow through recoat… | fast_track.py:218 uses 2 L/min between scans; ftctl's default does not (config.py:367 argon_low_between_scans False) and argon/options.md row H finds the real switching times (0.3 s hold, 0.5 s settle) make the build 6 % longer.… |
| LAS-14 | M | absorptivity of Al powder for heat balances | 0.3-0.6 (0.3 / 0.45 / 0.6) | fast_track.py:95 uses two values (0.3, 0.6); coupled, build_time_v2, optics_t3 use three (0.3, 0.45, 0.6). The melt-pool model uses 0.20 for the same powder (LAS-13), which is documented as a different 'effective' quantity. Boley… |
| LAS-26 | M | scan speed cap (hurrySCAN marking speed) | 1.27 (cap 1.25) | process_model.py:54 and process/README.md:611 treat 1.27 m/s as the cap; README:599 (rung 2) schedules 1.75 and 2.5 m/s, beyond it. SCANLAB's 'marking speed' is a quality figure at its tuned settings, not a hard limit (positionin… |
| POW-01 | M | Powder per build, Ø40 bed (10 mm / 15 mm tall) | 30 / 45 (control's 2.0x dose: 33 / 50) | Arithmetic reproduces (1257 mm2 x 10 mm x 2.67 x 0.5 x 1.8 = 30.2 g; 15 mm = 45.3 g). README 833 and ch7 say 45 g; ftctl's dose_calibration targets 2.0 layers a stroke = 0.100 g x 500 = 50 g; ch7 README:155 says 45-50 g. Neither… |
| POW-02 | M | Dose factor (powder dosed per layer over powder landing on… | 1.8 (design) vs 2.0 (control and DEM) | fast_track.py:74 and budgets.py:12 use 1.8; ftctl's dose_calibration target_layers=2.0 (commission.py:97) and PR 511 use 2.0 (0.100 g a stroke); powder_table.py rows use 1.8 as 'as drawn' and 2.0 'pulsed'. Feed-piston README's la… |
| POW-11 | M | T3 hopper load and capacity | 164 g smallest load vs ~125 cm3 (175 g at 1.… | 164 g (DF 1.8, README:273, powder_table.py:114) against 174 g (DF 2, feed-piston/README.md:402). Capacity 125 cm3 x 1.40 = 175 g, so the load is 94-99 % of the hopper, with no freeboard; analysis README says 'nearly empties its h… |
| POW-16 | M | Atomizer yield in the 15-63 um cut (own Al runs) | 17 (8-30); PR 481: 5 / 10 / 20 / 30 | README:1022 says 17 % (8-30). PR 481 (319-type) says low 5 %, mid 10 %, tuned 20 %, high 30 %, with measured Al SEM fractions of 1.6-12 % of the collected powder (before counting powder not collected). 17 % rests on the Oct 27 NA… |
| PW-01 | M | AlSi10Mg starting set: power at the powder, hatch scan | 255 | Fast-track README and scan_program give 255 W / 1.25 m/s / 0.10 mm. The issue-390 run (merged PR 399) recommends a different first build: pareto/process/out/first_build.md cube A 258.3 W at the powder, 101 um hatch, in focus (Kin… |
| PW-12 | M | Build time, Ø40 coupons, 10 mm tall (333 layers) | 0.8-3.0 | Four values for the same build: process/README.md:298 and fast-track README:196 give 0.8-1.6 h (20 K below) or 1.5-3.0 h (set point) at +10 K; pareto/process (300 W, one more FE) gives the Ø40 1.4 / 2.9 h at 30 / 60 % absorbed; P… |
| PW-14 | M | Allowed plate temperature rise before the next layer (dwell… | 10 (build-time model); 5 (ftctl); 3 (PR 266) | process/README.md:272 and fast-track README:1228 build times use +10 K; ftctl's dwell_band_K is 5.0 (config.py:103), so the program the machine runs takes longer than the schedule's numbers (Ø40 10 mm: 0.92-1.82 h block 20 K belo… |
| PW-16 | M | Recoater speed and recoat time per layer | 26 (X-LSM150A) vs 40 spread / 104 return (mo… | The plan buys the used X-LSM150A (26 mm/s) but ftctl's config.py:146-154 and process/README R3.3 still model the X-LSM150B / 100B at 104 mm/s return and 40 mm/s spread; process/README.md:354 (5.6 s) vs PR 562 (11.8 s) for T3. Pow… |
| CTL-34 | L | Digitizer: record channels and rate | PicoScope 4824A, 8 channels; 1 MS/s per chan… | monitoring.md:217,246,368 still names the 4444 and the RTC6; control README:646 and PR 510 name the 4824A and the RTC4. PR 510 samples AE at 1 MS/s against monitoring.md's '2 MS/s for raw AE'; 400 kHz of AE band needs >= 0.8 MS/s… |
| EHS-27 | L | Respirators: the lab's masks cover FT-1's two operators | 2 operators fit-tested | budget-35k README:22 item says full-face P3 (EU rating, 'P3' filters); parts.csv S13/S14 and safety-equipment.md say half-mask with P100. Whether the powder work needs a required or voluntary respirator is an open EHS question; n… |
| GAS-01 | L | box gas volume, FT-1T3 (Ø40 and FT-0 differ) | 23.6 | Five values for one quantity: 23.6 (README:459, config.py:76 for T3), 23.5 (config.py:16 default Gas.box_volume_L), 23.47 (fast_track.py GAS_L = 25.17 outer - 1.7), 23.88 (o2_budget.py GEOM, purge CFD on CAD v2), 24.04 (ft_checks… |
| GAS-04 | L | argon flow during the start-up purge | 20 | 20 L/min (fast_track.py:47, config.py:17) against 27 L/min in the Ø40 once-through, which is what ftctl's sim uses for ARGON outside the purge state and which PR 535 reports as 'ftctl purges at 27 L/min'; io-list.csv G-01 still s… |
| LAS-07 | L | focus shift from the window and cover slide, box | 1.86 | process/README.md:346 and out/ft1t3-optics.md:59 give 1.86 mm (box, Ø100 stack); process/README.md:366 and out/optics.json (plates_focus_shift_mm 3.27) still carry 3.27 mm from the old 9.53 mm window, which is now FT-1V only. 1.8… |
| LAS-08 | L | f-theta focal length (LINOS 4401-288-000-20) | 254.4 | 254.4 mm in optics.py, optics_t3.py, ft1t3 notes; 254.0 in fast_track.py:104 (F_MM); 0.2544 in coupled/params.py:70; parts.csv calls it 'f = 254 mm'. 0.16 % apart: no decision moves. Current: 254.4 (the datasheet). I did not re-o… |
| POW-04 | L | AlSi10Mg solid density used for layer mass | 2.67 (fast_track) vs 2.68 (ftctl, DEM) | 2.67 in fast_track.py, 2.68 (2,680 kg/m3) in commission.py and the DEM; 0.4 % difference, not decision-relevant. |
| POW-12 | L | Overflow capacity vs powder sent to it, Ø40 15 mm build | 12 cm3 slot (ch7) vs 19.5 cm3 incl. cup MK-1… | ch7 README:104/155: 12 cm3 slot against ~25 g excess (overflows). PR 511: 12.3 slot + 7.1 cup = 19.5 cm3 and 18 g excess (the melted parts keep powder in the bed), 72 % full. The old 25 g assumed a bare plate. |
| STR-08 | L | MK-09 head mass (scan head, lens, mount) | 10.37 | cad/README.md:210 still says 'MK-09 carries 9.67 kg, not 7.14 ... not applied' and scales to 53 Hz; ft_struct.py and the older runs hang 7.14 kg; fixturing.md's main table is 7.14 kg and only the mk09 case is 10.37 kg. Pareto fra… |
| THM-19 | L | heater supply input at the circuit B total | 7.6 (rated) / 3.8 (400 W at 88 %) | The row counts 7.6 A (rated) as max, while the heaters can draw only 455 W (3.8 A) and 165 W typical (188 W in) was taken from the first, bare-joint FE run; as drawn (MK-27) the held load is 86-109 W. The typical power in the row… |
<!-- END inconsistent -->

## Recompute disagreements

From [`recompute/COMPARISON.md`](recompute/COMPARISON.md), 72 checks: 48 agree, 13 disagree, 7 raise something new,
and 4 answered a different case than the design uses. The disagreements, largest consequence first:

| check | quantity | design | recompute (low / expected / high) |
|---|---|---|---|
| C64, C65 | effective powder layer for a 30 µm step; melt depth needed | 30 µm; ~36 µm | 55 / 60 / 70 µm; 55-65 / 70 / 85 µm |
| C06 | AlSi10Mg melt-pool absorptivity (conduction) | 0.20 | 0.25 / 0.35 / 0.50 (R02, from memory) |
| C31 | argon per T3 build | 15.1 std m³ | 9.1 / 23.7 / 42.3 std m³ (R07, from memory); 19-21 m³ at box conditions, about 16-18 std m³ (R14) |
| C32 | flow at which AlSi10Mg lifts at the plate's leading edge | 86 L/min in use | 52 / 66 / 83 L/min |
| C51 | T3 build, block at set point, +5 K band | 5.5-11 h | 7.3 / 18.5 / 62 h |
| C35, C36 | powder per build, T3 and Ø40 | 164-174 g; 30-50 g | 157 / 198 / 255 g; 31 / 56 / 87 g |
| C25 | frame requirement | 60 Hz (PR 562: 25 Hz) | the floor decides: 34 Hz fails at VC-A, passes under VC-C |
| C61 | DEM work of adhesion | 1.0 mJ/m² | 0.06 / 0.1-0.2 / 0.3 mJ/m² (PR 540's prior: 0.2) |
| C28, C29 | purge to 1000 and 100 ppm | 3.1 and 4.9 min (stale CFD) | 4.8 / 8 / 7.5 (R07's high is below its expected) and 9.5 / 21 / 73 min |
| C39 | atomizer yield | 17 % of charge in 15-63 µm (PR 481: 10 %, 5-30) | 25 / 50 / 80 % in 20-63 µm at 35 kHz (R10, no sources) |

The recomputes also raised seven things the design doesn't carry: the chiller path's missing relief (C49), the
burn-through time against the stop time (C44), a pool tilted at exactly the beam's angle (C13), the fans and pump on
the frame's modes (C27), a line break's 10-40 s to 19.5 % O₂ (C47), the first layer's thickness (C66), and the screw
piston's tilt (C71).

## Solid: confirmed against a source, or bounded and agreed by a recompute

The power at the plate (C01), the spot (C02), the focus shift (C03), the scan head's rated speed (CTL-06, C59), the
scan and recoat times per layer (C54, C55), the IPG water window and heat (C15, C17), the heater current, hold power
and warm-up (C20-C22), the eye MPE and eyewear (C40-C42), the booth's O₂ after one cylinder (C45), the 19.5 % alarm
(C46), and the T3's plate-to-block conductance (C53). "Solid" means the number is right as stated, not that it
is comfortable: CST-02's $49 of headroom is confirmed, and it is still risk 6. The full list:

<!-- BEGIN solid (written by make_readme.py) -->
55 rows.

| id | consequence | assumption | value | how it was checked |
|---|---|---|---|---|
| CST-01 | H | now total against the cap (hardware + known shipping + tax) | 34950.98 (README: $34,951) USD | confirmed against its source |
| CST-02 | H | headroom under the $35,000 cap | 49.02 (README: $49) USD | confirmed against its source |
| CTL-06 | H | hurrySCAN 25 marking speed at the plate | 1.27 (0.8 at f=160 mm); recipe 1.25 m/s | confirmed against its source; recompute agrees (C59 R16) |
| EHS-07 | H | LG1 eyewear damage rating against the collimated beam | 98 W | confirmed against its source; recompute agrees (C43 R11) |
| EHS-18 | H | EHS (College of Engineering industrial hygienist) argon ruling, 8 Oct… | <= 2 cylinders, not manifolded, no dewar; no O2 detect… | confirmed against its source |
| GAS-11 | H | cross-flow speed over the plate, mean at 3 mm | 2.5 m/s | bounded; recompute agrees (C33 R08) |
| GAS-28 | H | room O2 alarm set point | 19.5 % O2 | confirmed against its source; recompute agrees (C46 R12) |
| GAS-30 | H | room and enclosure volume used for the argon-release scenario | 206 (whole room, 9 ft ceiling assumed) against 36.8 (c… | bounded; recompute agrees (C45 R12) |
| LAS-17 | H | reflectance of polished Al at 1070 nm and the on-axis return | 0.90 (0.85-0.94); 342 (309-357) W | bounded; recompute agrees (C12 R03) |
| PW-06 | H | Keyhole threshold: King normalized enthalpy | 30 +/- 4 (set margin at <= 22.5) 1 | bounded; recompute agrees (C07 R02) |
| PW-07 | H | Focused spot at the plate (1/e2 diameter) | 76 (w0 38.1) um | bounded; recompute agrees (C02 R01) |
| STR-07 | H | welded steel frame on a rigid stand, first mode | 70.1 (66.9 with 10.37 kg) Hz | confirmed against its source |
| STR-17 | H | build-piston step-to-step precision needed and X-VSR20A repeatability | need <= 3 (10 % of layer); screw piston +-2 (1-5) per… | bounded; recompute agrees (C68 R15b, C69 R15b) |
| THM-07 | H | laser water flow and pressure | 3.5 L/min; 1.5-3.5 bar | bounded; recompute agrees (C16 R04) |
| THM-11 | H | laser heat to water | 1,000 typical / 1,600 high W | bounded; recompute agrees (C17 R04) |
| THM-13 | H | TEYU CW-6000DN chiller capacity and electrical rating | 3.14 kW; 7.5-17.4 A; 1.69 kW max | confirmed against its source; recompute agrees (C48 R13) |
| THM-17 | H | 80 % continuous-load rule as applied to circuits B and F | 16 of 20 A | bounded; recompute agrees (C23 R05) |
| CST-03 | M | later total (deferred and upgrade rows) | 24946.23 (README: $24,946) USD | confirmed against its source |
| CST-12 | M | Zaber new-stage price and lead time (the fallback) | 3025 USD | confirmed against its source; recompute agrees (C68 R15b) |
| CST-13 | M | card limit and goods bound | 3201 USD | confirmed against its source |
| EHS-22 | M | Room O2 alarm set point | 19.5 (alarm); design also warns at 20.0 % O2 | bounded; recompute agrees (C46 R12) |
| GAS-20 | M | size-300 argon cylinder content and cylinders per build | 9.5 std m3 (about 8.7 usable to 200 psig); 2 on the ma… | confirmed against its source |
| LAS-05 | M | spot diameter at the plate (1/e2) | 76 um | confirmed against its source; recompute agrees (C02 R01) |
| LAS-11 | M | laser power at the plate at full set point | ~340-370 (400 x 0.915-0.975 x 0.96 x ~0.97) W | bounded; recompute agrees (C01 R01) |
| LAS-20 | M | window and slide ghost power at 400 W | 3.9-4 per NIR II face; 1 V-coated slide face; 13.5 unc… | confirmed against its source |
| LAS-24 | M | scan head power rating and aperture | 1500 W at 1064 nm; 25 mm W / mm | confirmed against its source |
| LAS-25 | M | scan angle and field coverage | 0.204 / 0.240 (needed) of 0.26 / 0.40 rad | confirmed against its source |
| PW-17 | M | Optical transmission, laser to powder, as drawn | 0.87 1 | bounded; recompute agrees (C01 R01) |
| STR-02 | M | spot motion the frame may allow while the laser is on | 8-11 (10 % of spot) um | bounded; recompute agrees (C26 R06) |
| STR-04 | M | same mode with MK-09 at its real mass | 33.2 Hz | confirmed against its source |
| STR-05 | M | first head-against-bed mode on a rigid base (bench removed) | 46.5 (47.8 on fine mesh) Hz | confirmed against its source |
| STR-16 | M | layer thickness | 30 (15-20 later) um | confirmed against its source |
| STR-20 | M | recoater stage straightness and flatness of travel | < 20 each um | confirmed against its source; recompute agrees (C56 R15) |
| STR-24 | M | Zaber stages' operating temperature vs the box | 0-50 (box 37-39 with fan, 71 without) deg C | confirmed against its source |
| THM-05 | M | loop supply set point and low-temperature trip | 22 / 20.5 C | bounded; recompute agrees (C18 R04, C19 R04) |
| THM-06 | M | laser inlet water temperature window (IPG YLR-400-SM-EOS) | 21-25 (22 typ) C | bounded; recompute agrees (C15 R04) |
| THM-09 | M | scan head (SCANLAB hurrySCAN 25) water flow and pressure | 5 (dp < 0.1 bar, p < 4 bar) L/min | confirmed against its source |
| THM-15 | M | circuit A: laser draw and breaker | 10 (label), 2,080 max; 15 A breaker A; W | confirmed against its source |
| THM-18 | M | heater bus current, all eight cartridges on | 16.7 A at 24 V | confirmed against its source; recompute agrees (C22 R05) |
| CTL-01 | L | Safety relay output drop, input off to outputs off | 15 (max) ms | confirmed against its source |
| CTL-07 | L | RTC4 list clock and scan resolution | 10 us list tick; 16-bit field (368.6 bits/mm, 2.7 um p… | confirmed against its source |
| CTL-08 | L | RTC4 ANALOG OUT1 resolution into the laser's 1-10 V window | 10-bit (1,024 codes, ~0.39 W per code) W/step | confirmed against its source |
| CTL-23 | L | Laser minimum set point (floor of the analog range) | 10 % (40 W); first powered tests 50 W % | confirmed against its source |
| CTL-33 | L | Photodiode bandwidth for the melt-pool channel (PDA36A2 at its gain) | >= 100 kHz (gain-dependent) kHz | confirmed against its source |
| EHS-03 | L | Eye MPE at 1070 nm, t >= 10 s | 5.0 mW/cm2 | bounded; recompute agrees (C40 R11) |
| EHS-08 | L | Nominal ocular hazard distances given to the LSO | 10.6 km collimated; 162 m direct; 154 m specular; 23 m… | bounded; recompute agrees (C41 R11) |
| GAS-17 | L | argon standard-volume factor at Provo | 0.844 std m3 per box m3 | confirmed against its source |
| LAS-02 | L | laser wavelength | 1070 nm | confirmed against its source |
| LAS-06 | L | Rayleigh range and focus tolerance | 3.88 (z_R); 1.78 (10 % spot growth) mm | confirmed against its source |
| LAS-30 | L | heat the laser rejects to water | 1,060 typ / 1,790 high W | bounded; recompute agrees (C17 R04) |
| POW-10 | L | Vibrator pulse and choke wait (parked dosing) | 0.11 pulse; 0.24 choke; 12 V s | confirmed against its source |
| POW-21 | L | Recoat (spread) speed the DEM assumed | 40 spread; 104 return mm/s | confirmed against its source |
| PW-02 | L | Hatch scan speed vs the scan head's marking speed | 1.25 (head 1.27) m/s | confirmed against its source; recompute agrees (C59 R16) |
| STR-11 | L | Noctua NF-F12 industrialPPC-24V-2000 fan speed at full speed | 33.3 (2000 rpm +/- 10 %) Hz | confirmed against its source |
| THM-29 | L | loop ride-through on loss of building water | 1.6 (2.5 kW) / 2.9 (1.4 kW) min | confirmed against its source |
<!-- END solid -->

## EHS and LSO: what was stated, and what the design assumes

| topic | stated (by whom, when, where) | assumed by the design | gap |
|---|---|---|---|
| Argon cylinders | EHS (the College's industrial hygienist), Oct 8 email quoted in issues 143 and 190: at most two cylinders, not manifolded, no dewar, no O₂ detection needed | that FT-1 may add a cylinder, and a second on a manifold for the T3 (EHS-19, CST-07) | the atomizer already has two (EHS-18); not asked |
| Room O₂ monitor | EHS: not needed (same email) | an OX-6 room monitor with a relay that closes the argon (EHS-21); PR 562 buys it now | EHS's answer assumed the open room; the booth reaches 16 % after one cylinder (EHS-23) |
| Laser class | not stated by the LSO | FT-1 is Class 1 in operation (EHS-01), with no service barrier (EHS-12) and first light at S2 as Class 4 until a seam check (EHS-14) | the LSO hasn't ruled; PR 500 finds the interlocks at PL c (EHS-11) |
| LSO's asks | LSO email of Dec 16, relayed by Sterling (not committed): an emission light, signs, written alignment and maintenance procedures, alignment training and records, LOTO (EHS-16) | the emission light is the panel lamp, not the lit door sign (+$500 if it is) | the email's text isn't in the repo; its wording on class and eyewear is unknown |
| Aluminum powder | Sterling, Dec 9: "EHS has already approved the lab's aluminum work" (EHS-17) | FT-1 needs a confirmation, not a first review | no EHS reply on aluminum powder is recorded; a dust hazard analysis would take weeks |
| Vacuum | none | the lab's Nilfisk CFM 118 EXP passes NFPA 484 for AlSi10Mg (EHS-26) | Group E carries an asterisk: Nilfisk's application engineer must approve the alloy (C67) |
| Hot work and field evaluation | none | not required (EHS-33) | not asked |
| LSO review time | none | 5-15 working days (EHS-15) | the shops close Dec 18 - Jan 5 |

## Schedule, prices and lead times

- **First coupons:** Feb 4 in the break plan (CST-16, stale), about Jan 26-27 in PRs 562 and 556. First tracks
  on FT-0 are Jan 14 (CST-17). Both rest on 4 person-hours a day after Jan 6 (CST-18, self-stated). At 2 h a day,
  first tracks slip past Jan 15.
- **Outside gates:** the LSO, Facilities' circuit and water, the EKSMA dump and the EHS field evaluation land
  Jan 11-13 (CST-20). No date from any of them is recorded. Every day past Jan 13 moves first tracks one for one.
- **Ordering:** ME Orders takes about one office day from approval to the vendor, and in-stock items arrive in 2-4
  business days (CST-14). A PO over $3,500 takes 5-15 office days (CST-15). The `now` plan's used Zaber and screw
  piston avoid the PO.
- **The big used items** (CST-08 to CST-11). Return windows close Jan 17 - Feb 4 (CST-25). This run read them
  read-only through the lab's Pi rig at Dec 17 23:52-23:56 UTC
  ([`out/listing-reads-2026-12-18.csv`](out/listing-reads-2026-12-18.csv)):
  - **The laser:** OCO's own page is live at $2,099.99, 1 in stock, with a 30-day guarantee. The plan's $2,399.99 is
    that plus $300 of the $300-600 freight, so it matches. The eBay copy of the listing errored.
  - **The f-theta lens:** live at $539.99, matches.
  - **The RTC4 card:** live at $340 with free shipping, against the plan's $408.80, so about $69 of headroom before
    tax.
  - **The chiller:** "Not in Stock, Consult". The $999 shown is the default 220 V (AH) variant's price; selecting
    the DN didn't change the page, so the DN's price isn't confirmed, nor the freight. Cloudray's 30-day return
    excludes items of $1,000 or more, so whether this one can go back depends on that price.
  - **Not read:** the hurrySCAN 25 (eBay's error page, twice) and the X-LSM150A (a bot check, not attempted again).
    Both were last read on Dec 17 morning (PR 563).

## Open PRs that change the numbers, and which value is current

The base branch's value is current while a PR is open, unless the PR's result is final and supersedes it (noted).
The reads are in `out/open-prs-sims.csv` and `out/open-prs-design.csv` (heads read at Dec 17 23:47-23:50 UTC). Each
changed row's `open_prs` cell quotes them.

| PR | what it changes | state | current value |
|---|---|---|---|
| 562 (issue 544, build modules) | frame line 25 Hz (STR-01); the CB 154 bench (STR-09); T3 one bar at a time and the second cylinder and header to later (EHS-19, CST-07; one cylinder only with the low flow between scans, which is off by default, GAS-19); an OX-6 room monitor in now (EHS-21); now $34,016.53, headroom $983.47; first coupons Jan 26-27 | proposed | base: 60 Hz, $49.02 headroom |
| 500 (issue 494, install and power) | interlocks at PL c (EHS-11, CTL-12); a ball-valve bypass for the chiller (THM-07, THM-32); a 20 A F1 breaker (THM-18); circuit B 14.0 A, 15.0-15.5 A with a UPS (THM-16); welded pedestal 81.9 Hz (STR-07); headroom $20.99 | proposed (PL analysis done) | PR 500's PL c is the better-supported finding |
| 556 (issue 549, XY2-100 controller) | gate drop 30 µs, watchdog 250 ms, heartbeat 5 ms (CTL-10, CTL-27); 12-bit power at 0.1 W (CTL-08); headroom $45.34 | proposed | the merged budget already buys its board |
| 563 (issue 559, returns) | return terms and windows (CST-08 to CST-11, CST-25); RTC4 $340 with free shipping | final | PR's terms (read Dec 17) |
| 510 (ftctl features) | no room sensor in the now set (THM-04); dew margin 2 K (CTL-25); full flow between scans by default (GAS-19); hold 10 h (CTL-24) | final for the config | PR's config |
| 528 (main, CB 154 circuits) | chiller on its own 120 V 20 A circuit; laser on 208/240 V 15 A; FT-1 about 6.0 kVA (THM-14, THM-15, THM-27) | proposed | base values; the request to Facilities rests on it |
| 481 (main, 319-type bar) | 15-63 µm yield 10 % (5-30) of the bar charged (POW-16); 300 g a run (POW-17) | final | **10 %**, not the base's 17 % |
| 539 (ORC 502, 3D spreading) | dose factor about 2.1 (POW-02); real-size hopper 30 % faster (POW-26); 15-20 µm layers half the coverage of 30 µm (POW-19, STR-16) | running | base values until it finishes; POW-26 final |
| 540 (ORC 501, DEM calibration) | prior work of adhesion 0.2 mJ/m² for AlSi10Mg (POW-24), friction 0.4 and rolling 0.05 (POW-25) | running, priors only | base 1.0 mJ/m², which R17 and the prior both put 5-10x high |
| 535 (ORC 503, full-fidelity reruns) | purge 3.1 min is laminar and extrapolated, ftctl uses 14.6 (GAS-02, CTL-16); T3 shear peak 0.121 Pa (GAS-14); distortion unmodeled (PW-25) | running, no reruns yet | base values, flagged |
| 564 (issue 558, ablation) | nothing yet | running | - |
| 484, 498, 504, 505, 506, 508, 511, 517, 545, 548 | read by the first extraction pass (Dec 17 ~09:30); see each row's `open_prs` | - | base values |

## Coordination with the running studies

- **ORC 501, DEM calibration (PR 540):** its prior for AlSi10Mg's work of adhesion, 0.2 mJ/m², agrees with R17's
  independent 0.1-0.2, and both say the DEM's base 1.0 is too high (POW-24). Once it lands, its calibrated values
  replace POW-23 to POW-25.
- **ORC 502, 3D spreading (PR 539):** its real-size dose factor and hopper rate already move POW-02 and POW-26. Its
  spread-speed cases (20 and 80 mm/s) will settle STR-22.
- **ORC 503, full-fidelity reruns (PR 535):** the purge LES, the cross-flow LES and the back-reflection rerun will
  replace GAS-02, GAS-03, GAS-12, GAS-14 and LAS-18. Until then, those rows carry this audit's recompute bounds.
- **Issue 558, ablation (PR 564):** no results yet.
- **Issue 544, build modules and bench stiffness (PR 562):** the frame line and the bench are the open question
  (risk 10).
- **Issues 549 and 551, scan controller:** the board (PR 555) is merged and in the budget, and the firmware (PR 556)
  is open (CTL-10, CTL-35).
- **Issue 559, returns (PR 563):** its terms are in CST-08 to CST-11 and CST-25.

## Files

- [`assumptions.csv`](assumptions.csv): the register. The columns are explained in
  [`method/extraction-brief.md`](method/extraction-brief.md).
- [`check_register.py`](check_register.py): checks the register (columns, allowed values, that every cited file and
  line exists, and that the value appears near the cited line). It writes `out/summary.md`, `out/ranked.csv` and
  `out/check-warnings.txt`. The latest run: 0 errors and 22 warnings. They are values derived from the cited line (a
  sum or a variable, such as `o2_trip_ppm`), rows marked inconsistent whose other sources differ, and dates written
  out in words.
- [`make_readme.py`](make_readme.py): writes this README's three tables from the register.
- [`method/fold_recomputes.py`](method/fold_recomputes.py): folds the recomputes, the PR 554/555 merge and the open-PR
  reads into the register. Each change carries its reason, and the script is safe to re-run.
- [`method/open-pr-brief.md`](method/open-pr-brief.md): the brief the open-PR readers worked from.
- `areas/`: the nine extraction passes' raw rows and notes. `recompute/`: twenty folders, each with a brief, a script
  and a result, plus `COMPARISON.md`, `comparison.csv` and `comparison.py`.

## Method and limits

The first run (Dec 17, 08:49 UTC) built the extraction brief and checker. The retry run (09:25) extracted the
register in nine parallel passes, one per area. Each pass read the cited source where it could, recorded the type,
and gave a flip threshold. It then ran nineteen recomputes. The Dec 17-18 resume run added R15b, compared every
recompute with the design, folded the results into the register, re-read the open PRs, and wrote this README.

- **The recomputes are second opinions, not measurements.** R02, R07, R10, R12 and part of R01 had no web access and
  worked from memory. Their result files mark what wasn't opened.
- **Sources behind sign-ins weren't re-read:** NFPA 660, ANSI Z136.1 and IEC 60825-1 (formulas only), and IPG's manual
  for the EOS OEM unit. The LSO's Dec 16 email isn't in the repo.
- **The ranking is judgment.** Consequence and confidence are H/M/L per row; `out/ranked.csv` is a mechanical sort
  of them. The top risks above weigh safety and whether FT-1 can make a part first.
- **The register describes the branch as of Dec 18 00:00 UTC.** Open PRs and the ORC runs will move it; re-run
  `method/fold_recomputes.py` after editing its tables, then `check_register.py` and `make_readme.py`.

Tracking comment: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/560
