# Safety equipment for the fast-track machine (#412; trimmed for a sealed Class 1 machine, 2026-12-13)

This is the safety kit for FT-1 in CB 154. On 2026-12-13 (PR 294) the kit was cut to what a sealed, Class 1 machine
needs:

| | #412's kit (2026-12-12) | Trimmed kit (2026-12-13) |
|---|---|---|
| Safety group in [`../out/costs.csv`](../out/costs.csv), each of FT-0, FT-1 and FT-1V | $15,500–25,500 | **$7,500–11,500** |
| Service barrier | a ring of Laservision panels (S9), $7,000–12,500 | **none.** Two fallbacks for the LSO to pick, at zero quantity (S9a, S9b; §4) |
| Eyewear (S2) | six pairs | **three pairs** |
| Lit door sign (S7, S8) and eyewear dispenser (S12) | in the kit | **options** (§4), at zero quantity |
| Interlocks, enclosure, windows, NOTICE sign, labels, powder and argon gear | in the kit | unchanged |

**Why the barrier can go.** The audit in §2 lists every step that fires the laser above the guide laser. Five were
written with the box or the beam tube open, or didn't say. With these changes, none runs open:
- three move into the closed box at S2: S1's "first low-power marks", an alignment burn if the guide spot is faint,
  and the emission check on arrival;
- the open-path alignment at 30 W is dropped, because nothing in the plan needs it;
- the interlock drop timing of the lid and the beam tube is done with the laser armed and no emission.

So service with the box open is guide laser only, and a Class 1 machine with no open-beam service needs no barrier.

**What stays as it was.** Nothing that makes the machine Class 1 changes:
- the beam enclosed from the fiber to the plate;
- the laser entry window, and the baffled camera-port window (SAF-WIN-CAM, a fix the safety gate asks for);
- the stainless box;
- the G9SE-201 chain, with D4NS-2CF tongue switches on the lid and the beam tube and the 67L075 thermostats;
- the beam-catch strip.

Where the details live:
- **Parts:** the S lines of [`../parts.csv`](../parts.csv), which keep the exact list prices with the stock text as read. Prices here are rounded to the nearest $500.
- **Numbers:** for the eyewear and the fallback barriers, [`safety-kit-numbers.md`](safety-kit-numbers.md), written by [`safety_kit.py`](safety_kit.py).
- **Drawings:** [`../cad/ft_safety.py`](../cad/ft_safety.py) still draws #412's proposal, including the lit sign, the dispenser and the barrier ring. They are now options (§4), and the drawing hasn't been updated.
- **Questions for the LSO and EHS:** in §5, and in [`README.md`](README.md) §1 and §2.

The LSO and EHS decide all of this. These are the proposals and the reasons to put to them.

## 1. When the hazard exists

- **In operation the machine is Class 1.** The beam is enclosed from the fiber to the plate: collimator, scan head,
  lens, a tube from the lens to the window ring, the window, and the 304 stainless box (parts.csv E1). The lid and
  the beam tube are interlocked through the G9SE-201 ([`../control/README.md`](../control/README.md) §2). The only
  windows are the laser's entry window (L8b) and the camera port's window, behind its baffle (SAF-WIN-CAM).
- **The machine can't emit with a guard open.** The chain's two outputs open the laser's hardware interlock loops,
  and software can only request emission. A contact-level model of the chain never emits with a contact open, over
  1,048,576 transitions. `ftctl` has no service, bypass or override mode. With the box open or the beam tube off,
  the only light is the guide laser.
- **Service with the box open is guide laser only.** This replaces #412's rule of "the guide laser or 30 W at most".
  That rule couldn't be kept on the 400 W L1 in any case: `ftctl`'s setpoint floor is 10 %, which is 40 W
  (`../control/ftctl/config.py`, `min_setpoint_pct`).
- **Until the Class 1 check passes, first light at S2 is treated as Class 4.** The box is closed for the first
  full-power runs, but until the LSO has measured every seam and window at full power (the gate's Class 1 check), the
  people in the powder enclosure wear the eyewear, and the NOTICE sign (S10) is posted at the strip doors. That is
  what the three pairs are for: two operators and the LSO.

## 2. Every step that fires the laser above the guide laser

Every step in the commissioning ladder, [`../process/`](../process/README.md), [`../cad/`](../cad/README.md)'s S1
and S2, [`../control/`](../control/README.md), the schedule and the Pareto's gate tasks that runs the main laser.
"Closed" means the lid is shut, the beam tube is on, and the chain is made. The changes are in **bold**.

| # | Step | Power | Box and beam tube | The beam ends on | Source | With the trimmed kit |
|---:|---|---|---|---|---|---|
| 1 | S1 guide-laser and scanner checks: the head and the RTC4 talk; field size and distortion on the target at the powder plane; the photodiode branch aligned | guide laser | no box (the optics bench) | the anodized target (MK-18) | `../cad/README.md` S1 row; `../README.md` §3.2 item 5 | guide laser only: no change |
| 2 | **S1's "first low-power marks" on the target** | "low power" (no value) | no box | the target | the video's procedure list, S1-319 (`../video/v4/procedure4.py`) | **Moved to S2, in the closed box (#7).** The text conflicts with `cad/README.md` ("guide laser only") and `ftctl` ("S1 has no field: nothing there is meant to be marked"), and now reads "guide laser only" |
| 3 | **Alignment by a low-power burn if the guide spot is faint** (the gold-looking X mirror may reflect the red guide poorly) | "low power" | not stated; at S1, open | not stated | `../process/README.md` §6 | **Burned in the closed box at S2 on the burn plate (#7). At S1, a camera or a sensitive card finds the faint spot** |
| 4 | **Open-path alignment and service at 30 W or less** (40 W on L1) | 30 W, "the lowest stable power" | open (the box or the beam tube) | a beam block | `../README.md` §3.7; `README.md` §3; #412's version of this page | **Dropped.** Nothing in the plan needs it: the fiber ends in a collimator bolted to the head, so there is no free-space path to align at power, and the head and field are set with the guide laser and the marks of #7 and #9. `ftctl` has no mode that could do it |
| 5 | **Emission check on arrival**, at low power into a water-cooled dump | low | not stated; written as needing "a temporary controlled area" | the dump | `../execution-plan.md` §1.2 (the laser) and §4.2 (week 3) | **Becomes S2's first step, into L9 in the closed box.** The no-emission check on arrival (status, hours, the guide laser through the collimator) stays. S2 comes at day 21 expected, inside the 30-day window for a laser delivered in week 2 |
| 6 | **Interlock drop timing**: "open each device in turn and time the drop (< 500 ms)" | the beam into the dump | closed, then each device opened in turn, including the lid and the beam tube | the dump | `../control/README.md` §5, order of work 4 | **Time the lid and the beam tube with the laser armed and no emission.** PS Active is the laser's power-supply status, a separate output from Emission ON (§5's status outputs), so its drop should time the chain without a beam; confirm that on the unit at the no-emission check. If it doesn't drop, time the G9SE-201's safety outputs opening on a scope instead (the chain's share of the 500 ms), and take the laser's own interlock-to-off time from IPG's manual: neither needs the beam. The other devices (E-stop, key, thermostats, the room-O₂ relay) are timed with the beam in the dump and the box closed |
| 7 | S2 full power into the dump: the calorimetric check, the power ladder and the focus ladder; first light (`commission.focus_ladder`, 50 W, 5 mm lines); the back-reflection test (50 W, head 30 mm in front of the plate's center) | 50 W, then up to full power | closed ("inside a closed Class 1 box"; "still in the closed box") | L9 under the window at the focus; **for the ladders, a burn plate at the powder plane** | `../cad/README.md` S2 row; `../control/README.md` §5 (order of work 6) and §8; `../README.md` §3.2 items 4 and 6; `../process/README.md` §1.5 | closed: no change. **S2 needs a plate for its focus ladder.** The target stand MK-18 and its anodized target leave at S1 → S2 (`../cad/out/progression.md`), and the ladder routine steps FT-1's piston. Put MK-18 back in the box beside the dump, with shims for the plate heights, or run the ladder at FT-0 on the plate |
| 8 | Step responses: the L9b photodiode fixture (DET10A2 aimed at the dump's mouth, "while S2 runs full power into the dump") and the gate's response at 1, 10 and 50 kHz | up to full power | closed (S2); the BNC cable leaves along the dump's water lines | the dump | `../cad/README.md` (L9b); `../control/README.md` §5 | closed: no change |
| 9 | Scanner field calibration: the correXion grid, burned "through the window and slide"; the telecentricity crosses at two plate heights; the galvos' delay test pattern | low (not stated) | closed (through the window) | an anodized plate at the powder plane | `../process/README.md` §1.2 and §6; `../README.md` §3.2 | closed: no change. The grid needs a plate covering the field used: MK-18's 80 × 80 mm target in the box (#7), or the build plate |
| 10 | The Class 1 check with the LSO: every seam and window measured at full power | full | closed (it measures the closed box) | the dump | the gate's task after S2 (`../../pareto/front/evaluate.py`); `../../pareto/safety/day0/requests.md` question 2 | closed: no change |
| 11 | Cooling commissioning, with the dump taking full power | full | closed (S2) | the dump | `../cooling/README.md` | closed: no change |
| 12 | Cover-slide fouling: "5 min at full power on Al, then the slide's transmission" | full | closed | an aluminum plate at the powder plane, under argon | `../README.md` §6.1 (Edison's risks, rank 5) | closed: no change. Scan a hatch rather than parking the beam ("never park the beam at full power", `../process/README.md` §1.4) |
| 13 | The setpoint re-measured after a slide change; the mode-3 trial "into the beam dump on a power meter" | up to full | closed, with the dump put back under the window | the dump | `../../pareto/process/README.md`; `../control/README.md` §12 | closed. From FT-0 on, the dump's ports are blanked (`../cad/README.md`), so these refit L9 in the chamber, on its S2 stand, before the lid closes |
| 14 | Reference crosses and the focus check at the start of each build | low | closed | the back half of the plate's margin | `../process/README.md` §R3.1, §1.4 and §6 | closed: no change |
| 15 | FT-0 rung 1 (bare plate: 50 W, then 100–400 W); rungs 2–3 (single tracks, 155–355 W); pads; rung 4 cubes and FT-1's first coupons (255 W); the T3 bars; the first full-power build | up to full | closed, under argon | the plate | `../process/README.md` §2.2; `../README.md` §3.11 | closed: no change |

**Steps confirmed below the guide laser or with no emission:**
- the scan head's own checks, "with the guide laser only" (`../README.md` §3.2 item 5);
- the no-emission check on arrival (`../execution-plan.md` §2);
- the Pareto's k measurement, which locks out the main laser;
- the daily chain proof test, "with the laser off" (`../control/ftctl/commission.py`).

**Result.**
- With #2–#6 changed as in the last column, **every step above the guide laser runs in the closed, interlocked box**,
  so the kit has no barrier.
- No step is left that needs power with the box or the beam tube open. If the LSO ever approves one, that step gets
  one of the fallbacks in §4 and its own written procedure. A rated barrier for it would be sized at the 40 W floor:
  1,910 W/cm² equivalent for the collimated beam (1,432 at 30 W in [`safety-kit-numbers.md`](safety-kit-numbers.md)
  D, scaled to 40 W).

## 3. The kit

### 3.1 Laser: Class 1 and the eyewear

| Need | What | parts.csv | Price | Must-have? |
|---|---|---|---:|---|
| Interlock chain | Omron G9SE-201 safety relay and an IDEC station (E-stop, key switch, RESET, emission lamp) | S1 | $1,000 | yes: the Class 1 claim |
| Guard switches | Omron D4NS-2CF tongue switches (2NC/1NO), one on the lid and one on the beam tube | S5 | under $500 | yes: the Class 1 claim |
| Stray-beam backstop | 67L075 NC thermostats on the beam tube and the window ring (4) | S6 | under $500 | yes |
| Eyewear | Thorlabs LG1, OD 7+ and EN 207 D LB6 + IRM LB7 at >950–1080 nm, 59 % visible transmission; fits over prescription glasses; three pairs | S2 | $500 ($652) | yes, for first light before the Class 1 check (§1) and any service the LSO approves |

The camera-port window (SAF-WIN-CAM) and the beam-catch strip (SAF-BEAMCATCH) are the safety gate's own fixes, costed
in every design by the Pareto ([`../../pareto/front/gatelink.py`](../../pareto/front/gatelink.py)), not in this
group.

**Three pairs (S2, down from six).** They cover two operators and the LSO for the first full-power runs before the
Class 1 check. In operation the machine is Class 1 and needs no eyewear. With the box open it runs the guide laser
only. LG1 is "Available Today" at Thorlabs (parts.csv S2, read 2026-12-12). Keep them in their cases inside the
strip doors, away from powder. The dispenser (S12) is optional.

**Is LG1 enough?**
- **OD.** The OD is ample: 5.3 is needed for the full 400 W beam (`lso-numbers.md`), and 5.2 at 300 W.
- **Damage rating.** D LB6 holds the collimated beam only up to 98 W, and the full 300 W only from 0.44 m past the
  focus ([`safety-kit-numbers.md`](safety-kit-numbers.md) A and B).
- **Why that is now acceptable.** #412 met the damage limit with the 30 W rule. The trimmed kit meets it by never
  having the beam out of the box. The eyewear is the backup for a leak found at the Class 1 check, not the main
  protection.

### 3.2 Signs and entry control

| Need | What | parts.csv | Price | Must-have? |
|---|---|---|---:|---|
| Sign at the strip doors | ANSI Z535 NOTICE (Thorlabs LSS10N, 10 × 14 in.): "a Class 1 laser system with an embedded Class 4 laser; service by authorized users only", or the LSO's wording | S10 | under $500 ($30) | yes: the area-entry sign (the gate's LAS-16), and the posting for service with the box open (LAS-14) |
| Posted procedures | a two-pocket wall holder: the SOP with its emergency section, the service procedure, the authorized-user list | S11 | under $500 | yes |
| Labels on the machine | a Class 4 DANGER label, and "when open" labels on the lid and the beam tube; the IPG laser carries its own | S25 | under $500 | yes: 21 CFR 1040.10(g) labels; BYU's College of Engineering plan, "All lasers must bear an FDA label indicating the power and class" |
| Hot-surface labels and gloves | Showa 8814 gloves (2 pairs), WARNING HOT SURFACE labels on the box door by the 200 °C plate | S24 | under $500 | yes |

The lit door sign is an option (§4).

### 3.3 Powder, argon, lockout and first aid

These are what EHS will expect for aluminum powder. They are unchanged from #412's kit except for the notes in the
last column.

| Need | What | parts.csv | Price | Must-have? |
|---|---|---|---:|---|
| Grounding and bonding | DENIOS M320076W retracting two-clamp cable (container to frame); two Justrite 08496 grounding wires (frame and box to building ground) | S17 | under $500 | **yes**: NFPA 660 (formerly 484) bonding; OSHA Technical Manual Sec. IV Ch. 6 |
| Non-sparking tools | Ampco S-43 scoop and S-91 spatula, aluminum bronze | S18 | under $500 | **yes**: the Aluminum Association's F-1 |
| Spill kit | Met-L-X 50 lb pail and its sign, an Ampco D-50 bronze dustpan, horsehair brushes, steel pails for dry sand and waste | S19 | $1,000 | **yes**: BYU's College of Engineering plan, "maintain a spill kit adequate for the size of spill(s) they can safely clean up" |
| Sealed storage | Uline H-2569M double-wall steel cabinet and unlined 1 gal steel cans | S21 | $1,000 | **yes**, dry and sealed. The room may already store the atomizer's powder (§3.4) |
| Respirators | 3M 6502QL half masks (2) and 3M 2091 P100 filters (3 packs) | S13, S14 | under $500 | **yes**, once EHS sets required or voluntary use. RMS does the fit test, which needs medical clearance, training and a yearly test |
| Gloves | nitrile, powder-free | S16 | under $500 | **yes**: BYU LCSP, lab coat and gloves for hazardous materials |
| Flame-resistant coats | Bulwark KNL2 (NFPA 2112, EN 1149-5 antistatic), 2 | S15 | under $500 | recommended: no public BYU page requires FR clothing, so EHS decides |
| Dust vacuum | listed for combustible metal dust (Class II Div 1 Group E). The room has an explosion-proof air-powered vacuum (§3.4); McMaster 5572N116 if its nameplate doesn't list Group E | S20 | $0–3,000 | **yes**: NFPA 660 |
| Class D extinguisher | McMaster | S3 | $1,000 ($920) | **yes**, unless the room's is within reach (§3.4) |
| Room O₂ monitor | Macurco OX-6 class, with its relay closing the argon (K4) | S4 | $500–1,500 | **yes**, unless the room's reaches the bench (§3.4) |
| O₂ bump test | Macurco OX-FTK (17.0 % O₂) | S23 | $500 ($670) | yes with our own S4; $0 if the room's monitor is used and its owner tests it |
| Cylinder restraint | two Uline H-10677 wall brackets, a strap per cylinder at 1/3 and 2/3 height | S22 | under $500 | **yes**: BYU LCSP, "secured independently (not ganged behind a single chain)". $0 if R4939's cylinder racks have two free places (§3.4) |
| Lockout | Uline H-3402 electrical kit and two H-3435 plug lockouts (the laser's and the machine's plugs) | S26 | under $500 | **yes**: BYU's College of Engineering plan, circuits "completely de-energized and locked out" |
| Eyewash | Uline H-9832 self-contained, 15 min, ANSI Z358.1, outside the powder enclosure | S28 | under $500 ($0–250) | EHS decides; $0 if a plumbed unit is within 10 s |
| First aid | Uline H-6470 ANSI Class B kit and an H-4172 burn kit | S27 | under $500 ($0–211) | EHS decides: BYU's two documents disagree |

### 3.4 What CB 154 may already have

Checked against [`cb154-facility.md`](cb154-facility.md), the summary of R4939's electrical sheet E1.0, and the
utility specs gathered for it.

| Item | What the records say | Priced at | If the room has it |
|---|---|---|---|
| S20 dust vacuum | **The room has one.** R4939 planned an explosion-proof vacuum on receptacle 1PA-4, and added an air line for it (35 CFM at 80–100 psi). Whether its nameplate lists Class II Div 1 Group E is **unknown** | $0 low, $3,190 high (a new McMaster 5572N116) | $0 |
| S3 Class D extinguisher | **Unknown.** Not in R4939's summary, and no record seen | $920 | -$920 |
| S4 room O₂ monitor (and S23, its bump-test kit) | **Unknown.** Not in R4939's summary. The atomizer purges argon at up to 100 L/min and the glovebox uses inert gas, so one may exist. The Pareto's safety requests already ask EHS (`../../pareto/safety/day0/requests.md` C4) | $663–1,275, and $670 | -$1,333 to -$1,945 |
| S28 eyewash | **Unknown.** The space has hot and cold water and a drain nearby, but no eyewash is recorded | $0–250 | $0 |
| S27 first aid | **Unknown.** No record | $0–211 | $0 |
| S22 cylinder restraint | R4939 included **cylinder racks** for the atomizer's argon. Whether two places are free is **unknown** (requests.md D6 asks Facilities) | $134 | -$134 |
| S21 powder storage | **Unknown.** The atomizer makes powder in the room, so some storage may exist | $821 | -$821 |

Each unknown is in the EHS questions (§5). If the room has all of them, the safety group drops to about **$4,000**
($4,118–4,198).

### 3.5 What the group costs

FT-1's safety group in [`../out/costs.csv`](../out/costs.csv) (`python ../fast_track.py`, rerun 2026-12-13); FT-0
and FT-1V are the same:

| | Low | High |
|---|---:|---:|
| #412's kit (2026-12-12) | $15,691 | $25,573 |
| less the barrier ring (S9) | -$7,099 | -$12,598 |
| less three pairs of eyewear (S2) | -$652 | -$652 |
| less the lit door sign and its relay box (S7, S8), now options | -$526 | -$566 |
| less the eyewear dispenser (S12), now an option | -$88 | -$88 |
| **Trimmed kit** | **$7,326** | **$11,669** |

These are list prices before tax and shipping.

Two other changes come with the trim:
- **Ordering.** Every safety line now goes on a card, and there is no Laservision order.
  - **Thorlabs.** Its own lines (S2, S10 and the photodiode branch MON4) come to about $2,500, under the $3,500
    limit, so they no longer need a purchase order. If the monitoring lights (MON2) also come from Thorlabs at their
    high price, the order goes over the limit again.
  - **The schedule.** `fast_track.py` now allows 2–5 working days for the safety parts, against 3–10 days for #412's
    requisition. The milestones don't move.
- **The Pareto's all-in totals** (tax, shipping, a 10 % contingency and labor added) fall by $10,500 low, $14,000
  expected and $17,500 high for every front point ([`../../pareto/README.md`](../../pareto/README.md)). No front
  point's expected weeks change by more than 0.02. With BYU's shop allowed, the shop points come 0.1–0.3 weeks sooner
  (the picks don't use the shop).

## 4. Options for the LSO: the fallback barriers and the lit sign

These are separate lines in parts.csv at zero quantity. The LSO picks one if it wants it, and its quantity becomes 1.

| Option | What | parts.csv | Price | Stock and ordering | When it would be needed |
|---|---|---|---:|---|---|
| **Ceiling curtain** | A rated curtain across the strip doors on a ceiling track or rod: Thorlabs LPCP57B split curtain on a 2 m track (about $3,000), or a Laservision USA or Laser Safety Industries curtain and a rod (about $2,000). Two 1.45 × 2.13 m panels for a 4–6 × 7 ft door | S9a | $2,000–3,000 | Laser Safety Industries' curtain read "In Stock", shipping in about 2 business days (2026-12-12, `../../pareto/safety/reads/laser.csv`); Thorlabs' and Laservision's not read. On a card | if the LSO wants a barrier for service. It makes the whole powder enclosure the controlled area during service, and it needs walls opaque at 1070 nm |
| **Newport PLSP-02** | MKS Newport portable barrier: 2 folding panels, 99 × 83 in. overall, 2,500 W/cm² for 100 s at 1050–1400 nm (1 mm beam) | S9b | $4,000 ($3,720 list; $4,047–4,197 with tax and shipping) | "5 Weeks" (read 2026-12-12 07:00 UTC). Over the card limit, so it needs a Workday requisition (10–14 working days) first. PLSP-03 (3 panels) is $4,550 and was "In Stock" | the same, screening just the bench. At the 40 W floor the collimated beam is 1,910 W/cm² equivalent, under its 2,500. Pick a curtain (S9a) of at least that rating: Laser Safety Industries' standard 575 W/cm² curtain doesn't hold it |
| **Lit door sign** | Thorlabs LSS10 lightbox and LSS10D4 Class 4 DANGER sign outside the strip doors, lettered "LASER IN USE – DO NOT ENTER", switched by K5 on the G9SE's X1; its contact goes to the Pi's SIGN_LIT input | S7, S8 | $500 | LSS10 and LSS10D4 "Today" at Thorlabs (2026-12-12) | if the LSO wants a lit sign at doors that can't be locked. Set `Config.door_sign = True` in `ftctl`: the supervisor then won't arm with the sign dark (fault DOOR_SIGN_DARK). Without it, SIGN_LIT isn't read (`../control/README.md` §2.1) |
| **Eyewear dispenser** | Uline H-4157 clear wall dispenser inside the doors | S12 | under $500 ($88) | "In stock, ships today" (2026-12-12) | the LSO's choice |

How the fallbacks affect the pick's schedule and all-in price, with tax, shipping and contingency
([`../../pareto/front/sensitivities.md`](../../pareto/front/sensitivities.md); the same on every pick):
- **The curtain** is a card order shipped in days. Bought before first full power, it costs no time: +$3,000 all-in
  (+$2,500 to +$3,500 across low to high).
- **The PLSP-02** waits for the requisition and then 5 weeks. If the LSO wanted it before first full power, it
  would hold S2: +4.6 weeks expected (first bars at 11.3 weeks instead of 6.7) and +$4,500.
- **Either one bought for service only**, after first full power, holds nothing: the PLSP-02 is then +$4,500 and no
  weeks.
- **The lit door sign** is +$500 (S7 on the Thorlabs order, S8's relay box from Digi-Key) and no weeks.

**#412's barrier analysis still applies to the fallbacks.** It compared a curtain at the doors, a ring around the
bench and film on the strips, and the ratings against our beam sizes. Clear PVC passes 1070 nm, and film has no damage
rating, so (c), film on the strip doors, is not a Class 4 barrier. The numbers are in
[`safety-kit-numbers.md`](safety-kit-numbers.md) C and D. #412's proposal, the ten-panel Laservision ring at
$7,000–12,500, stays in parts.csv as S9, at zero quantity, for the record.

## 5. Questions

**For the LSO** (also in [`README.md`](README.md) §1):
1. **Class 1 in operation.** Is the closed machine Class 1 in operation, with the enclosure, the two windows and the
   chain as drawn, so that the powder enclosure needs no controlled area then? Which measurement do you want to
   accept it (meter, positions, power)?
2. **No open-beam service.** Do you accept the plan in §2, with every step above the guide laser in the closed,
   interlocked box and service with the box open on the guide laser only? If yes, no barrier is needed. If you want
   one anyway, which fallback: the ceiling curtain (S9a) or Newport's PLSP-02 (S9b)?
3. **First light before the Class 1 check.** Is the closed box enough for S2's first full-power runs, with the
   eyewear worn and the NOTICE sign posted, or do you want a controlled area or a barrier until the check passes?
4. **Eyewear.** Are three pairs of LG1 (OD 7+, D LB6 at 1070 nm) enough, for two operators and you?
5. **Signs.** Is the NOTICE sign at the strip doors (S10) enough, or do you want the lit door sign (S7, S8)? What
   wording, and should a sign also go on CB 154's own door? Do you supply the machine's labels?
6. **Interlock proof.** Is timing the lid and beam-tube switches with the laser armed and no emission acceptable
   (§2 #6)?
7. **Paperwork.** The registration, the SOP template, the training and the format of the authorized-user list.

**For EHS** (also in [`README.md`](README.md) §2):
1. **What CB 154 already has** (§3.4): a Class D extinguisher within reach of the bench? A fixed O₂ monitor, where,
   and who bump-tests it? Does the room's explosion-proof vacuum's nameplate list Class II Div 1 Group E (we'll read
   it)? A plumbed eyewash within 10 s? A first aid kit? Two free places in the cylinder racks? Storage for aluminum
   powder?
2. **Respirator and clothing.** Is a respirator required or voluntary for 20–63 µm aluminum powder, and does that need a
   workplace assessment? Is a P100 half mask enough? Is a flame-resistant coat required? Is personnel grounding
   required (wrist strap, heel grounder)?
3. **Combustible dust.** The dust hazard analysis under NFPA 660, and the room's powder limit.
4. **Storage.** Which cabinet and containers do you want for aluminum powder? The steel cabinet we found is rated for
   flammable liquids.
5. **Argon.** Where should the O₂ sensor go for argon: about 5 ft, as Macurco says, or 12–18 in.? What alarm setpoint,
   and who bump-tests and how often? Does "double fastened" mean two straps per cylinder?
6. **Eyewash and first aid.** Is an eyewash required, and is a first aid kit wanted, given the two BYU documents that
   disagree?
7. **Lockout.** Is unplugging and locking the plug enough under the cord-and-plug exception? Does each person need
   their own lock?
8. **Hot work.** Does laser melting inside a closed machine need a hot-work permit?

**BYU's own pages.** BYU's laser, PPE, respirator, lockout and hot-work program pages need a BYU sign-in, so the
rules above come from the public sources:
- the Ira A. Fulton College of Engineering's *Laboratory & Shop Safety Plan (Including Chemical Hygiene Plan)*,
  March 26, 2024, linked from
  [engineering.byu.edu/college-health-safety-documents](https://engineering.byu.edu/college-health-safety-documents).
  It says "Class 3 and 4 lasers must be used in an area that has been set up properly. This controlled area is to
  satisfy the most recent version of ANSI Z136.1 requirements";
- RMS's *Laboratory and Chemical Safety Program* (LCSP; reviewed December 2020; read from the Internet Archive's
  copy);
- RMS's risk tips on [respiratory protection](https://risk.byu.edu/risk-tip/respiratory-protection) and
  [electrical safety](https://risk.byu.edu/risk-tip/electrical-safety), and its
  [chemical storage](https://risk.byu.edu/ehs/environmental/chemical-storage-and-compatibility) page (Internet Archive
  copies);
- BYU's [risk management and safety policy](https://policy.byu.edu/view/risk-management-and-safety-policy).
