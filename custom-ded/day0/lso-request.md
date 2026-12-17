# Day 0: the copper DED's request to BYU's Laser Safety Officer (draft, not sent)

For [issue 512](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/512) (ping 1 of the copper DED study,
issue 469 and PR 471), 2026-12-17. In the form of the LPBF's request, §1 of
`desktop-lpbf/fast-track/day0/README.md` on PR 294's branch, with its hazard numbers in
[`lso-numbers.md`](lso-numbers.md) (written by [`lso_numbers.py`](lso_numbers.py)).

**Status: nothing here has been sent, and nobody has been contacted.** BYU's laser-safety program page asks for a BYU
sign-in, so its forms are not known; this page holds what any such form asks for. The LSO's evaluation decides every
number and rule here; the study's are screening estimates.

**To:** BYU Risk Management and Safety (RMS), which runs BYU's Laser Safety program
([risk.byu.edu/ehs/shp/laser-safety](https://risk.byu.edu/ehs/shp/laser-safety); sign-in required). RMS's public
[Who should I contact?](https://risk.byu.edu/training-matrix/who-should-i-contact) page lists a program manager for
laser safety in its Academic and Laboratory Safety office; the public route is RMS's
[contact page](https://risk.byu.edu/about/contact-us) (LPBF day-0 README §1, read 2026-12-09).

**Who sends it, and when:** whoever Sterling names, from a BYU account. Send it after the LPBF's request (the DED
would share its laser program, eyewear, signs and SOP pattern) and **before the DED's laser or enclosure is ordered**:
the answers on the window, the glove ports, guard testing and door locking change the enclosure's design.

## 1. What to send

### 1.1 The machine in one paragraph

CuDED-1 is a directed-energy-deposition machine the lab would build for copper alloys (CuNi 90/10 and 70/30, and
nickel-aluminum bronze). A 1 kW CW fiber laser at 1,080 nm (Class 4) feeds, through an armored fiber and a QBH
connector, a coaxial powder head that points down. The head moves only in Z, through bellows in the roof of a welded
steel chamber that is also the argon chamber; an XY table moves the part under it. The beam is enclosed from the laser
to the part, so the machine is meant to be Class 1 in operation. Operators open the chamber's front door between
builds to change plates and clean; the laser can't emit with the door open. Powder is loaded through the room's
glovebox. Full design: [`../design/architecture.md`](../design/architecture.md).

### 1.2 The laser and the beam path

| Item | Value | Source |
|---|---|---|
| Laser | 1 kW CW multimode fiber laser, 1,080 nm (Raycus RFL-C1000 class, a new OEM module from China); 1.5 kW is an option (decision 3) | [`../design/architecture.md`](../design/architecture.md) §2; BOM line L01 |
| Classification | Class 4 (embedded); the machine is meant to be Class 1 in operation | |
| Guide laser | the laser's red guide laser, for alignment; its rating to be read from the unit | |
| Beam delivery | armored fiber (50 µm core) to a QBH receiver, a 100 mm collimator, a 200–300 mm focusing lens, a protective window and a water-cooled 4-jet copper nozzle; 12–16 mm stand-off; a 1–2 mm spot by defocus | `../design/architecture.md` §3 |
| Irradiance at the spot | 32–127 kW/cm² at 1 kW | [`lso-numbers.md`](lso-numbers.md) |
| Enclosure | welded 40 × 40 mm steel frame with 2–3 mm steel skins; a chamber 850 × 750 × 600 mm inside; a side-hinged front door with a laser-safety window, or a camera instead; two optional 8 in. glove ports | `../design/architecture.md` §6 |
| Atmosphere | argon flow purge (100 L/min to purge, 25 L/min while depositing) to under 100–500 ppm O₂; exhaust through HEPA to the building exhaust | same |
| What it melts | CuNi and NAB powder on copper-alloy or steel plates. Polished copper reflects 97 % of 1,080 nm light | [`../safety/README.md`](../safety/README.md) §1.2 |
| Where | CB 154, in the containment enclosure, beside the atomizer and, if both are built, the aluminum LPBF | |

### 1.3 Interlocks and safe state

From [`../design/architecture.md`](../design/architecture.md) §10:

- **Laser chain (hardware):** an Omron G9SE-201 two-channel safety relay. In series: the E-stops, two door switches
  (one per channel), the laser's key switch, the cooling relay (flow, level, temperature, leak) and the room O₂
  monitor's relay. Its outputs open the laser's hardware interlock input and the QBH interlock loop, and drop the
  laser's mains contactor. Reset is manual.
- **Motion chain:** a second safety relay drops the drive supply; the Z brake holds the head.
- **Software permissives (not safety-rated):** chamber O₂ under the alloy's limit, chamber overpressure, gas flows,
  feeders, heater at temperature, laser ready, dew point. Losing one is a controlled stop.
- **With the door open:** the guide laser and hold-to-run jogging only.
- **Emission indicator:** a stack light, and an output for a "laser in use" sign.
- **Not designed yet:** the return photodiode that trips the laser on back reflection, the 3–6° head tilt, thermal
  switches on the chamber skin (the LPBF's 67L075 backstop), and interlocks on the glove ports.

### 1.4 The hazard numbers

All in [`lso-numbers.md`](lso-numbers.md). The headlines, at 1 kW (1.5 kW in brackets):

- **Direct beam past the focus:** above the eye MPE for 71–177 m (87–217 m).
- **Mirror return off flat polished copper:** the same, 70–175 m.
- **Glints off the melt pool:** 0.7–5.6 m.
- **A broken fiber or an open QBH outside the chamber:** 16–35 m.
- **Skin, direct beam:** 5–13 m, so no hands inside the chamber while the laser can emit.
- **Eyewear:** OD ≥ 5.7 (5.9) for the full beam, damage scale D LB6.
- **A window that the mirror return can reach:** about 1,700 W/cm² at 0.3 m, which no plastic filter holds.
- **Energy on a spot before the beam stops:** 20 J through the safety relay (20 ms).

### 1.5 What differs from the LPBF's request

If RMS has the LPBF's request (PR 294), these are the changes:

| | Aluminum LPBF (PR 294) | Copper DED (CuDED-1) |
|---|---|---|
| Power and beam | 400 W single-mode | 1 kW multimode, 1.5 kW option |
| Wavelength | 1,070 nm | 1,080 nm, at the top edge of LG1's rated band (950–1,080 nm) |
| What it melts | an aluminum powder bed | copper alloys: a 97 % mirror return off polished copper |
| Beam steering | a galvo head behind a window in the lid | a fixed head moving in Z; the part moves |
| Enclosure | a 1.9 mm stainless box with no viewing window; a camera | a 2–3 mm steel chamber whose door is opened every build; a window or a camera; optional glove ports |
| Fiber | the collimator bolted to the scan head | an armored fiber of 1–2 m running outside the chamber to the head on its roof |
| Fume | aluminum | nickel-bearing (NIOSH REL 0.015 mg/m³) |

## 2. What the LSO must review

Each item: what is under review, the study's proposal, and the source that asks for it. The sources are public
summaries; ANSI Z136.1 (the user standard) and Z136.9 (manufacturing) themselves are paywalled.

| # | Review item | The study's proposal | Source |
|---|---|---|---|
| R1 | **Classification and the hazard evaluation.** Is the machine a Class 1 laser system with an embedded Class 4 laser in operation, and Class 4 whenever a guard is open? Who is its "manufacturer" (the lab), and is it registered as a Class 4 laser? | Class 1 in operation; Class 4 in service; registered with RMS | ANSI Z136.1 via university manuals; 21 CFR 1040.10(b) |
| R2 | **The chamber as a guard.** Can the 2–3 mm steel skins, the door and the roof hold the worst foreseeable exposure: the mirror return off copper, a beam parked on a wall by a fault, and the time before someone notices? | The head points down only; thermal switches on any skin the mirror return can reach, wired into the chain; a guard test to IEC 60825-4 if the LSO wants one | IEC 60825-4 (laser guards) |
| R3 | **The head and the fiber.** Covers on the head held by tools and labeled; the QBH's interlock loop in the chain; the fiber routed in a covered tray from the laser (in its rack) to the roof | as proposed; the fiber route is not drawn yet | 21 CFR 1040.10(f)(1) and (g); the fiber NHZ in `lso-numbers.md` |
| R4 | **Seams, gaskets and feedthroughs.** No line of sight out through the door seal, the bellows, cable, gas, water and powder feedthroughs, or the exhaust duct and its HEPA housing | labyrinths or covers where needed; checked in the Class 1 measurement (R8) | Class 1 definition (accessible emission) |
| R5 | **The window, or a camera.** The window offered (Laservision P5P21) is rated OD 8+ only to 1,075 nm; the laser is at 1,080 nm. A window the mirror return can reach sees about 1,700 W/cm² | a camera behind a small rated window, or a window placed outside every specular path, with a steel shutter | `lso-numbers.md`; `../safety/README.md` §1.3 |
| R6 | **Interlocks and controls.** Two door switches on separate channels, key, E-stop, emission indicator, manual reset, remote interlock. Does the door need guard locking (held shut until emission is off)? What performance level must the chain reach? | non-locking door switches (the beam stops within about 20 ms of the door opening); chain at PL d, as the safety study suggests | 21 CFR 1040.10(f)(2)–(f)(10); `../safety/README.md` §1.4 |
| R7 | **Glove ports.** A hand in a glove is inside the beam's skin hazard zone (5–13 m) | port covers with interlock switches in the chain, or no glove ports | Z136.1 skin MPE; `lso-numbers.md` |
| R8 | **The Class 1 check.** Which meter, positions, aperture and power the LSO accepts, run once before the first build and again after any change to the chamber | a measurement at full power around every seam, window and feedthrough, with a worst-case target (a tilted copper coupon) | IEC 60825-1 measurement conditions |
| R9 | **Service, alignment and first light.** With the door open only the guide laser runs. The first power checks run in the closed chamber, into a beam dump, with eyewear worn until the Class 1 check passes | as the LPBF's `safety-equipment.md` §1–§2: no open-beam service, so no barrier | Z136.1 service and alignment rules via university manuals |
| R10 | **Eyewear.** OD ≥ 5.7 at 1,080 nm (5.9 at 1.5 kW), damage scale D LB6. The LPBF's Thorlabs LG1 is rated OD 7+ and D LB6 over 950–1,080 nm, so 1,080 nm is at its edge | share the LPBF's LG1 if the LSO accepts its rating at 1,080 nm; otherwise a filter rated past 1,080 nm | `lso-numbers.md`; EN 207 |
| R11 | **Signs, labels and posting.** A Class 1 product label, a notice that a Class 4 laser is inside, DANGER labels on covers that expose the beam, and the sign at the strip doors | the LPBF's NOTICE sign covers both machines if the wording names both | 21 CFR 1040.10(g); LPBF `safety-equipment.md` §3.2 |
| R12 | **The program.** Registration, the SOP (with its emergency section), training, the list of authorized users, eye examinations, and incident reporting | RMS's forms and templates | BYU RMS laser safety program |
| R13 | **Non-beam hazards** (with EHS): nickel fume (laser-generated air contaminants), argon, 230/400 V supply, fire, the 400 °C plate | sealed chamber with HEPA exhaust to the building exhaust; room O₂ monitor; lockout; nothing combustible inside; Class D extinguisher | `../safety/README.md` §2–§4 |
| R14 | **The laser as bought.** An OEM module imported new from China, with its own interlock pins, key input and labels. Its documents may not list a US certification | the lab provides the key, remote interlock, emission indicator and manual reset in the chain | 21 CFR 1040.10(f) |
| R15 | **Back reflection.** Copper can return up to 0.97 of the beam into the head; a return photodiode would stop the laser on an abnormal return | 3–6° head tilt, rough start surface, power ramp, return photodiode (ping 3 designs these) | `../safety/README.md` §1.6 |

## 3. What to ask

1. **The registration form and the SOP template,** and whether the DED needs its own registration and SOP or joins the
   LPBF's.
2. **Class 1 in operation.** Will RMS treat the closed machine as Class 1 in operation, and which measurement will it
   accept (R8): meter, positions, aperture, power, and the target in the beam?
3. **The window (R5).** Is a camera behind a small rated port preferred to a door window? If a window stays, what OD and
   damage rating at 1,080 nm, and must it sit outside every specular path?
4. **The chamber as a guard (R2).** Is a screening calculation of the mirror return on the roof and walls enough, or
   does RMS want an IEC 60825-4-style burn test? Are thermal switches on the skin an acceptable backstop?
5. **Door locking (R6).** Non-locking door switches on two channels, or guard locking until emission is off?
6. **Glove ports (R7).** Interlocked port covers, or no glove ports on a laser chamber?
7. **The fiber (R3).** What protection must the fiber's route outside the chamber have: a covered tray, an armored
   jacket, or both?
8. **Service (R9).** Is "guide laser only with the door open" enough that no curtain or barrier is needed? What
   procedure for first light before the Class 1 check?
9. **Eyewear (R10).** Is LG1 acceptable at 1,080 nm? How many pairs, and may the DED share the LPBF's?
10. **Signs and labels (R11).** One NOTICE sign at the strip doors for both machines, and what wording? Does RMS supply
    the labels?
11. **The performance level (R6).** What PL or category must the laser chain meet, and who verifies it?
12. **Training and users (R12).** Which training, for operators and for whoever services the head and fiber?
13. **The OEM laser (R14).** Does RMS need the laser's own documents (classification, interlock wiring) before purchase?
14. **The controlled area.** Does CB 154, or the containment enclosure, need to be a laser controlled area while the
    DED's door is open with the laser powered (emission off)?
15. **With the LPBF:** if both machines are built, may they share one SOP structure, one sign and the eyewear?

## 4. A message to send

> **Subject:** CB 154: review of a second lab-built Class 1 laser machine (1 kW, 1,080 nm), before purchase
>
> We're designing a second laser machine for CB 154: a directed-energy-deposition machine for copper alloys, with a
> 1 kW CW fiber laser at 1,080 nm (Class 4) fully enclosed in a welded steel argon chamber, so that it is Class 1 in
> operation. It would stand beside the aluminum powder-bed machine whose request you may already have. Nothing has
> been bought, and we'd like your review before we order the laser or build the chamber, because your answers change
> the design.
>
> Attached: the machine's description, the beam path, the interlock chain, and our screening hazard numbers (NHZ,
> eyewear OD, window OD). In short: the direct beam and its mirror image off copper stay above the eye limit for
> 70–180 m, so the chamber must be Class 1; with the door open only the guide laser can run.
>
> Could you tell us:
> 1. the registration form and SOP template, and whether this joins the powder-bed machine's;
> 2. which Class 1 measurement you'd accept (meter, positions, aperture, power);
> 3. whether you prefer a camera to a viewing window, and if a window, its rating at 1,080 nm;
> 4. whether a calculation is enough for the chamber walls, or you want a burn test, and whether thermal switches on
>    the walls are an acceptable backstop;
> 5. whether the door needs guard locking, and what performance level the interlock chain must meet;
> 6. whether glove ports are acceptable with interlocked covers;
> 7. how the fiber's route outside the chamber must be protected;
> 8. whether "guide laser only with the door open" is enough for service, and how first light should run;
> 9. whether the eyewear for the powder-bed machine (OD 7+, rated to 1,080 nm) covers this one;
> 10. the training, signs and labels you require.
