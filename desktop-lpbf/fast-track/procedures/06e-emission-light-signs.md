# P-06e The emission light, the laser signs and the labels

> **DRAFT for review with the laser safety officer (LSO) and EHS. Not approved.** Version 0.2, 2026-12-18 (issue 491),
> revised after an independent review. Written for the LSO's request of 2026-12-16 (by e-mail): an emission light and
> signage, with written alignment procedures ([P-06d](06d-alignment.md)), alignment training and its records
> ([P-06c](06c-training-records.md)) and lockout where maintenance has a shock hazard ([P-06f](06f-lockout-tagout.md)).
> Every item here is in the `now` set under the $35,000 hardware cap (`budget-35k/README.md`, "Kept: what a safety
> review requires"), except the lit door sign, which is the LSO's option (§5), and the station's missing buttons (§7
> finding 3). Reviewers: the LSO (§2 to §5, questions LSO-S1 to LSO-S5 and LSO-L5) and EHS (§6, question EHS-I4) in
> [`questions-ehs-lso.md`](questions-ehs-lso.md).

Labels: *source* (a file or page, named), *model* (a calculation in the repo), *estimate* (a judgment, to be checked),
*gap* (not settled anywhere yet).

## 1. What the rules ask for

- **21 CFR 1040.10(f)(5), the emission indicator** (*source*: eCFR, read 2026-12-17). A Class IV laser system must
  have "an emission indicator which provides a visible or audible signal during emission of accessible laser
  radiation in excess of the accessible emission limits of Class I, and sufficiently prior to emission of such
  radiation to allow appropriate action to avoid exposure" ((f)(5)(ii)). A visible signal must be "clearly visible
  through protective eyewear designed specifically for the wavelength(s) of the emitted laser radiation" ((f)(5)(iv)),
  and placed "so that viewing does not require human exposure" ((f)(5)(v)). A separately housed laser or operating
  control more than 2 m from the nearest indicator needs its own ((f)(5)(iii)).
- **21 CFR 1040.10(g), labels** (*source*: the same read):
  - (g)(3) and (g)(4): a Class IV product carries the warning logotype with "LASER RADIATION—AVOID EYE OR SKIN EXPOSURE
    TO DIRECT OR SCATTERED RADIATION" and "CLASS IV LASER PRODUCT", with the maximum output and the wavelength;
  - (g)(5): an aperture label, "AVOID EXPOSURE—Laser radiation is emitted from this aperture", by each aperture that
    emits more than Class I;
  - (g)(6): on each part of the housing with no interlock that comes off in operation, maintenance or service,
    "DANGER—Laser radiation when open. AVOID EYE OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION.";
  - (g)(7): on each defeatably interlocked part, "DANGER—Laser radiation when open and interlock defeated. AVOID EYE
    OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION.", visible before and during the defeat and close to the opening;
  - (g)(8): for invisible radiation, "the word 'invisible' shall appropriately precede the word 'radiation'", and
    "visible and invisible" where both are emitted (*source*: LII's copy of 1040.10, read 2026-12-18). FT-1's
    1070 nm is invisible, so §4's labels say "Invisible laser radiation"; if the LSO counts the red guide laser above
    Class I, they say "Visible and invisible".
- **Whether 1040.10 binds a machine BYU builds for its own use isn't settled.** The CFR's text has no sentence
  exempting a one-off built by its user; that idea comes from university manuals (*source*:
  `desktop-lpbf/notes/2026-11-20-safety-sources.md`). This draft follows 1040.10 anyway: the LSO asked for the light
  and the signs, and ANSI Z136.1, which BYU's laser program follows, asks for emission indicators, warning signs and
  labels too (*source*: Edison's electrical review, `desktop-lpbf/edison/r5-electrical-review/answer.md`; the
  standard itself is sold and wasn't read).
- **For service with the box open,** ANSI Z136.1's temporary laser controlled area, posted with the NOTICE sign, is
  how the repo treats a Class 1 machine with an embedded Class 4 laser (*source*: README §3.7a).

## 2. The emission light: what FT-1 has

| Light | Part (bom-full row, parts.csv) | Where | Lit when | Driven by | Source |
|---|---|---|---|---|---|
| **EMISSION ON**, red LED pilot light | IDEC HW1P-1FQD-R-24V (B0436, S1) | on the interlock station at the operator panel, beside the E-stop, the key switch and SAFETY RESET (the `now` station, B0426, has four holes; LASER START and the board's PERMIT RESET have no place on it yet, §7 finding 3) | the laser's emission is enabled (EMON) until EMOFF | the laser's Emission ON output (24 V source, 100 mA) | `control/io-list.csv` L-12, S-15; `cad/ft_electrical.py` |
| **Stack light, red tier: EMISSION** | PATLITE LR4-302WJNW-RYG, 3 tiers (B0431, S1) | on a plate on top of the back-right post | the same as EMISSION ON | the laser's Emission ON output | `cad/ft_electrical.py` ("red EMISSION, amber ARMED, green READY"); io-list S-15 |
| **Stack light, amber tier: LASER ARMED** | the same tower | the same | the laser's diode supply is on (LASER START): the beam is possible | the laser's PS Active output | io-list L-11 ("high while the diode supply is on: the beam is possible"), S-15 |
| **Stack light, green tier: SAFE TO OPEN** | the same tower | the same | `ftctl` has reached SAFE TO OPEN after a build (the box vented, the plate cool). **In the `now` set it never lights:** `ftctl` reaches SAFE TO OPEN only when G6 reads 19.5 % O₂, and G6 is cut (`budget-35k/README.md`, the G6 cut); with a timed vent it would mean only that a timer ran. **Never open on green alone:** read the portable O₂ meter at the lid's edge ([P-06a](06a-operating-sop.md) §7 step 3) | the Pi's BEACON relay | io-list S-15; `ftctl/supervisor.py` (BEACON at SAFE_TO_OPEN, after the vent's 19.5 % wait) |
| The laser's own panel lights | on the IPG unit | under the bench, by the laser | as IPG's manual says (*gap*) | the laser | IPG's manual for this unit |
| `ftctl`'s screen | LASER_EMISSION and LASER_PS_ACTIVE, read through the Pi's opto inputs | the Pi 5 (C2), which runs `ftctl` now that the scan controller board replaces the Windows PC (issue 551; the PC is `later`). `ftctl` is run only from the screen at the machine: a terminal elsewhere would be an operating control more than 2 m from the indicator ((f)(5)(iii); question LSO-S5) | as the lamps | the same two outputs | io-list L-11, L-12 |
| The scan controller board's own LEDs | red GATE (the beam's gate is on) and yellow ARMED (the host link is good) | inside the board's box | as named | the board | `control/scan-controller/design/spec.md`. Not the stack light's tiers: training calls the yellow one "board ARM", not "armed" |

**The green tier's name differs:** the CAD calls it READY and the io-list and `ftctl` call it SAFE TO OPEN. This
procedure uses SAFE TO OPEN, which is what lights it (§7, finding 1).

**Warning before the beam** ((f)(5)(ii)). `ftctl`'s `arm()` runs in a fixed order (*source*:
`control/ftctl/supervisor.py`): the operator presses SAFETY RESET, then LASER START (amber lights), then `ftctl` sends
EMON (red lights), checks the head, and only then starts the layer loop. The beam fires only through the scan
controller board's gate (GATE_FINAL): the host's gate request, AND the board's ARM (its sync and heartbeat good), AND
its beam permit, which starts latched off at power-up and after any permit drop until a person presses PERMIT RESET (a
panel button on J9, not fitted yet: the board's own SW2 is inside its box, which is opened only under lockout, so
until the button is wired nothing fires; *source*: `control/scan-controller/design/spec.md` §3a;
[P-06d](06d-alignment.md) rule 14; question LSO-L5). So amber, then red, come on at least one operator step, the
permit's RESET and one spread stroke before the first vector (*source* for the order; the seconds between them aren't
measured, *gap*). **Never jumper the laser's START or remote-key pins**, or the gate's input: the order above is the
warning.

**Seen through the eyewear and from the doors** ((f)(5)(iv), (v)). The LG1 glasses pass 59 % of visible light
(*source*: parts.csv S2), so a red LED should show through them (*estimate*). Whether the stack light can be seen
from the strip doors and from wherever people stand during a build isn't checked (*estimate*: likely, on top of the
post). **Check both at S2, with the LSO, wearing LG1** (question LSO-S2), and log it in the alignment log as part of
A7 ([P-06d](06d-alignment.md) §4).

**The laser's distance** ((f)(5)(iii)). If the laser unit sits more than 2 m from the stack light and the station, its
own panel lights must show emission too (*gap*: the laser's place under the bench and its panel are known only on
arrival).

## 3. Checking the emission light

| When | Check | If it fails |
|---|---|---|
| **On arrival** (A1: no emission) | the laser's status outputs (PS Active, Emission ON) read low with the loops open; each lamp and tier lights from a 24 V bench supply | fix or replace the lamp before S2; tell the LSO |
| **At S2's first emission** (A7) | amber at LASER START; the red lamp and the red tier lit from EMON to EMOFF; both dark with the chain open | no emission until the wiring is fixed; tell the LSO |
| **Every day, at the first arm** ([P-06a](06a-operating-sop.md) §4.2 step 9) | watch amber light at LASER START, then the red tier and the EMISSION ON lamp at EMON, before the first layer | stop the build from `ftctl` (or the E-stop) before the first layer; tag the machine "Do not use" (S26's tags); no build until it is fixed |
| **Every day, with the chain's proof test** ([P-06a](06a-operating-sop.md) §4.1 step 6) | LASER START pressed and EMOFF, so amber is lit and the laser can't emit; then open each device in turn: amber goes dark within 500 ms (*source*: `day0/safety-equipment.md` §2, row 6) | as for a failed proof test: stop, tag, tell the person in charge |
| **After any work on the chain, the station or the stack light** ([P-06b](06b-service.md) §5) | both of the above | the work isn't done |
| **Monthly** (with the maintenance plan's monthly list) | every tier and the pilot light are bright and their lenses clean | replace the LED or the lens before the next build |

**No emission without a working indicator:** a dark red lamp with `ftctl` showing LASER_EMISSION is a fault, not a
nuisance. `ftctl` reads the same Emission ON output (LASER_EMISSION), so it could also refuse to go on when EMON is
acknowledged but LASER_EMISSION stays low; it doesn't yet (§7, finding 2). That would catch a dead output or its feed,
not a dead lamp or the lamp's own wire, so the visual checks above stay.

## 4. The signs and labels

| # | Sign or label | Wording (draft) | Where | When | Part | Source |
|---|---|---|---|---|---|---|
| 1 | **NOTICE sign**, ANSI Z535, 10 × 14 in. | as S10 is listed: a Class 1 laser system with an embedded Class 4 laser; service by authorized users only. The LSO sets the final wording | at the strip doors, at eye height | posted for S2's first light and every closed-box emission until the Class 1 check has passed; for every service or alignment with the box open; otherwise stored in the holder (#11) (question LSO-S1) | Thorlabs LSS10N (S10, B0507); its printed face isn't confirmed (a reseller lists only "Notice Laser Safety Sign, 10 x 14"): read it on arrival | README §3.7a; P-06a §4.2 step 8; P-06b §2 |
| 2 | **"When open and interlock defeated" labels** ((g)(7)(v)) | DANGER—Invisible laser radiation when open and interlock defeated. AVOID EYE OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION. | on the lid beside its tongue switch and on the beam tube beside its switch: seen before opening, and next to the opening | permanent | S25 (B0504) | 21 CFR 1040.10(g)(7), (g)(8); parts.csv S25 |
| 3 | **"When open" labels** ((g)(6)(v)) for the parts of the beam enclosure that come off with tools and have no switch | DANGER—Invisible laser radiation when open. AVOID EYE OR SKIN EXPOSURE TO DIRECT OR SCATTERED RADIATION. | the window stack's ring (MK-02), the camera port's window and baffle (SAF-WIN-CAM) once fitted (MK-19 waits until after the first coupons; until then whatever closes its place, [README](README.md) §4 finding 14), the collimator's clamp on the head, the head's covers, and the box's bolted plates (*estimate* of the list: the LSO confirms it at the Class 1 check, question LSO-S3) | permanent | S25 (B0504) | 21 CFR 1040.10(g)(6), (g)(8) |
| 4 | **The laser's own labels:** its class label (Class 4, 400 W, CW, 1070 nm) and aperture label | IPG's | on the laser and the collimator, as delivered | permanent: check them at receiving ([P-01](01-receiving.md), L1), that they say INVISIBLE, and keep them visible; if missing, S25 supplies them | (IPG's); S25 | (g)(3) to (g)(5), (g)(8) |
| 5 | **The machine's label** | CLASS 1 LASER PRODUCT; contains a Class 4 laser: 400 W, CW, 1070 nm; DANGER, Class 4 invisible laser radiation when open and interlocks defeated (*estimate*; whether BYU wants it is question LSO-S3) | on the operator panel, next to the interlock station | permanent | S25 (B0504) | 1040.10 has no Class I label: the wording is IEC 60825-1's form (*estimate*: the standard is sold and wasn't read; the safety gate, `pareto/safety/gate.py`, cites it only for Class 1's limit); "invisible" per (g)(8) |
| 6 | **Hot surface labels** | WARNING—HOT SURFACE | on the box door next to the plate, not on the hot part | permanent | SafetySign.com J6100-DF (S24) | parts.csv S24 |
| 7 | **"Do not use" tag** | DO NOT USE: (the reason, the date, initials) | on the key switch | from a failed proof test or emission-light check until it is fixed | S26's tags (B0521) | P-06a §4.1 step 6 |
| 8 | **Lockout tags** | DANGER—DO NOT OPERATE, with the name and date | on each lockout point | during lockout | S26 (B0521, B0522) | [P-06f](06f-lockout-tagout.md) |
| 9 | **The room's door** | what EHS and the fire marshal ask for (question EHS-I4); meanwhile "Combustible metal powder: no water" | CB 154's door | permanent | (not chosen) | P-08c §2 |
| 10 | **The room O₂ monitor's instructions** | what to do on its alarm ([P-06a](06a-operating-sop.md) §9.2) | beside the monitor (S4) and with the posted SOP | permanent | printed | P-06a §9.2 |
| 11 | **The posted documents** in the two-pocket holder | the SOP with its emergency section (P-06a), the service procedure (P-06b), the alignment procedure (P-06d), the lockout procedure's one-page energy table (P-06f §3), the authorized-user list (P-06c), and P-07b §1–§2 on one page | by the NOTICE sign at the strip doors | permanent; replaced when a procedure changes | Uline S-19918 (S11, B0509) | parts.csv S11; [README](README.md) §1 |

**Checks:** every month, with the emission light's check (§3), that each label is in place and legible and that the
holder has the current versions. Log it in the service log ([`forms/service-log.csv`](forms/service-log.csv)) as
task "labels and signs".

## 5. Options the LSO may ask for (not in the `now` set)

- **A lit sign at the entry** that lights while the laser can emit: Thorlabs LSS10 with the LSS10D4 DANGER face (S7,
  $466.07) and its relay box (S8, $60–100, *estimate*); `ftctl` then won't arm with the sign dark (DOOR_SIGN_DARK;
  *source*: parts.csv S7, S8; `config.door_sign`). About $500 in all. **Under the $35,000 cap it needs a matching
  cut** ($29 of headroom on 2026-12-18, `bom-full/check.py --cap`), so it waits for the LSO's answer (question LSO-S4).
- **An eyewear dispenser** at the strip doors (S12, Uline H-4157, $88): the three pairs stay in their cases on a shelf
  inside the strip doors instead (*source*: `day0/safety-equipment.md` §3.1).

## 6. What EHS may add

The signs at CB 154's door for combustible metal and argon (question EHS-I4), and any argon sign the fire code wants
where the cylinder stands. Those are EHS's and the fire marshal's, not the LSO's.

## 7. Findings for other threads

1. **The green tier has two names** (READY in `cad/ft_electrical.py`, SAFE TO OPEN in `control/io-list.csv` and
   `ftctl`). For the CAD and wiring thread: label it SAFE TO OPEN.
2. **`ftctl` could check the indicator's own signal.** After EMON, `arm()` waits for the laser's status bit, not for
   LASER_EMISSION, the opto input on the same output that lights the red lamp. The input and the lamps are parallel
   branches of that output (*source*: PR 506, open, `wiring/out/wire-list.csv`), so waiting for both (and faulting if
   LASER_EMISSION stays low) would catch a dead output or its feed before the first layer, not a dead lamp or the
   lamp's own wire. For the supervisor thread (issue 490, PR 510).
3. **The `now` station has no LASER START and no PERMIT RESET.** B0426 is a four-hole box: the E-stop, the key, SAFETY
   RESET (B0434) and the EMISSION ON lamp. The key bought (B0435) is 1 NO + 1 NC, where io-list S-11 needs 3 NO (two
   to the chain, one to the laser's remote key). PR 506 (open, read 02:20 UTC 2026-12-18) fixes the first two inside
   its own cap check: a white START button (`wiring/out/bom-rows.csv` W08), a five-hole station (W17) and a 3-NO key
   (W16), all `now`. The board's J9 PERMIT RESET is still on no station (*source*:
   `control/scan-controller/design/spec.md`; `enclosure/README.md`). For the wiring thread (PR 506) and issue 551: the
   PERMIT RESET button, inside the cap or as a named cut. Until then, the only RESET is SW2 inside the board's box
   (six screws), which [P-06f](06f-lockout-tagout.md) §4 opens only under lockout, with the board off: so nothing
   fires until the button is wired or the LSO agrees another way ([P-06d](06d-alignment.md) rule 14; question LSO-L5).
   Nobody jumpers the laser's START or key pins (§2).
