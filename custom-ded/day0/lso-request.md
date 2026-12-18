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
[contact page](https://risk.byu.edu/about/contact-us) (LPBF day-0 README §1, read 2026-12-09). On 2026-12-17
risk.byu.edu refused the runner (HTTP 403), so both pages were read again through the lab's BYU network link
(read-only): the contact page lists an Academic and Laboratory Safety office with an academic safety manager and an
academic safety officer, and the "Who should I contact?" page lists Laser Safety among the academic safety manager's
programs. The Laser Safety program page itself asks for a BYU sign-in, so its requirements (registration, training,
SOP form) are still unread: read them from a BYU account before sending.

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
| Laser | 1 kW CW multimode fiber laser, **1,080 ± 5 nm** (Raycus RFL-C1000 class, a new OEM module from China); 1.5 kW is an option (decision 3). If the DED runs on the sink's 30 A twist-lock (route b'' in [`facilities-request.md`](facilities-request.md)), only a JPT- or IPG-class laser fits, and its own wavelength, guide laser and cable replace this table's rows | [`../design/architecture.md`](../design/architecture.md) §2; BOM line L01; the RFL-C1000's [user guide](https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf), Table 5 |
| Classification | Class 4 (embedded); the machine is meant to be Class 1 in operation | |
| Guide laser | the laser's red guide laser, for alignment: 0.1–1 mW by the user guide, and the module is labeled both "Class 4 Laser Product" and "Class 2M Laser Product"; read the unit's own label | the user guide |
| Beam delivery | armored fiber (50 µm core) to a QBH receiver, a 100 mm collimator, a 200–300 mm focusing lens, a protective window and a water-cooled 4-jet copper nozzle; 12–16 mm stand-off; a 1–2 mm spot by defocus | `../design/architecture.md` §3 |
| Irradiance at the spot | 32–127 kW/cm² at 1 kW | [`lso-numbers.md`](lso-numbers.md) |
| Enclosure | welded 40 × 40 mm steel frame with 2–3 mm steel skins; a chamber 850 × 750 × 600 mm inside; a side-hinged front door with a laser-safety window, or a camera instead; two optional 8 in. glove ports | `../design/architecture.md` §6 |
| Atmosphere | argon flow purge (100 L/min to purge, 25 L/min while depositing) to under 100–500 ppm O₂; exhaust through HEPA to the building exhaust | same |
| What it melts | CuNi and NAB powder on copper-alloy or steel plates. Polished copper reflects 97 % of 1,080 nm light | [`../safety/README.md`](../safety/README.md) §1.2 |
| Where | CB 154, in the containment enclosure, beside the atomizer and, if both are built, the aluminum LPBF | |

### 1.3 Interlocks and safe state

From [`../design/architecture.md`](../design/architecture.md) §10:

- **Laser chain (hardware):** an Omron G9SE-201 two-channel safety relay (PL e, Category 4, and at most 15 ms from
  its input opening to its contacts opening, by Omron's
  [datasheet](https://files.omron.eu/downloads/latest/datasheet/en/j198_g9se_safety_relay_unit_datasheet_en.pdf)).
  In series: the E-stops, two door switches (one per channel), the laser's key switch, the cooling relay (flow,
  level, temperature, leak) and the room O₂ monitor's relay. The chain opens the laser's hardware interlock and the
  QBH interlock loop, and drops the laser's mains contactor. The G9SE-201 has only two normally open safety contacts,
  rated for a minimum load of 24 VDC at 4 mA, and the laser's interlock is a passive 5 V 20 mA loop (SERVICE pins 6–7,
  the user guide's Table 8): its current is enough, its voltage isn't. So two force-guided relays (EN 50205) with
  low-level (gold-clad) contacts, checked in the G9SE's feedback loop, have to sit between them.
  `../design/architecture.md` §10 doesn't draw them and the BOM has no line for them yet, and their release time adds
  to the 15 ms.
  Reset is manual. The safety study asks for **guard-locking** door switches that stay locked until emission is off
  ([`../safety/README.md`](../safety/README.md) §1.4, written for a laser with a shutter; CuDED-1's has none;
  budgeted in `../safety/controls-cost.csv` LZ-04).
- **Motion chain:** a second safety relay drops the drive supply; the Z brake holds the head.
- **Software permissives (not safety-rated):** chamber O₂ under the alloy's limit, chamber overpressure, gas flows,
  feeders, heater at temperature, laser ready, dew point. Losing one is a controlled stop.
- **With the door open:** the chain drops the laser's mains, so the laser is off, guide laser included, and only
  hold-to-run jogging works. The guide laser (labeled Class 2M) is on whenever the laser is powered with emission off
  (the LASER button released or EMOFF sent; the user guide's §4.7.6, and Table 10 has no separate pin for it), so with
  the door closed the camera shows its spot on the plate between tracks. Seeing it with the door open would need a
  keyed alignment mode that keeps the mains on while the chain holds the interlock loop open; the user guide doesn't
  say whether the guide laser runs then (R1, R9).
- **Emission indicator:** a stack light, and an output for a "laser in use" sign.
- **Not designed yet:** the return photodiode that trips the laser on back reflection, the 3–6° head tilt, thermal
  switches on the chamber skin (the LPBF's 67L075 backstop), and interlocks on the glove ports. Thermal switches would
  make the chamber an *active* guard under IEC 60825-4: its protection time must exceed the laser's termination time,
  and a trip must warn and need a manual reset (3.2, 3.4, 4.3.2). So the sensors must see the mirror return's 8–12 mm
  spot wherever it can land, and the laser must stop, before the skin is through: in 1.4–6 s for a 2–3 mm wall and
  1.9–5 s for the roof by its opening (§1.4). Heat spreads only 5–17 mm along the wall in that time, so switches would
  have to sit a few cm apart over every surface the return reaches, and the fabric bellows can't carry them.
  Whole-surface detection, such as a double wall with a sensor in the gap that sees the inner skin fail while the
  outer one holds until the laser is off, covers every point at once (R2).

### 1.4 The hazard numbers

All in [`lso-numbers.md`](lso-numbers.md). The headlines, at 1 kW (1.5 kW in brackets):

- **Direct beam past the focus:** above the eye MPE for 71–177 m (87–217 m).
- **Mirror return off flat polished copper:** the same, 70–175 m (86–214 m).
- **Glints off the melt pool:** 0.7–5.6 m (0.9–6.8 m).
- **A broken fiber or an open QBH outside the chamber:** 16–59 m (20–72 m).
- **Skin, direct beam:** 5–13 m (6–16 m), so no hands inside the chamber while the laser can emit.
- **Eyewear:** OD ≥ 5.7 (5.9) for the full beam, damage scale D LB6 (D LB7), rated through 1,090 nm because the
  laser is 1,080 ± 5 nm.
- **A window that the mirror return can reach:** about 1,700 W/cm² (2,600 W/cm²) at 0.3 m, which no plastic filter
  holds.
- **A steel skin that the mirror return can reach:** about 600–1,700 W/cm² (900–2,600 W/cm²) on the walls at
  0.3–0.5 m, on a spot about 12 mm across. The roof just outside its opening comes closer as a build rises: about
  0.2 m from the pool at the top of a 200 mm build, where the spot is about 8 mm across and the peak about 3,900 W/cm²
  (5,800 W/cm²). With no heat conducted away, the return melts through a 2–3 mm wall at 0.3 m in about 1.4–6 s
  (1–4 s), oxidized or coated steel the fast end, and through the 6 mm roof at 0.2 m in about 1.9–5 s (1.3–3 s).
  Conduction lengthens these, and a clean 3 mm wall may hold, but nothing here shows a skin holding it for hours (R2).
- **Energy on a spot before the beam stops:** 15 J (22.5 J) through the safety relay alone (15 ms at most). With the
  force-guided relays (§1.3, about 10 ms to release) and the laser's own interlock-to-off time, which its documents
  don't give (up to 10 ms assumed), about 25–35 J (37.5–52.5 J) for 25–35 ms: an estimate until measured.

### 1.5 What differs from the LPBF's request

If RMS has the LPBF's request (PR 294), these are the changes:

| | Aluminum LPBF (PR 294) | Copper DED (CuDED-1) |
|---|---|---|
| Power and beam | 400 W single-mode | 1 kW multimode, 1.5 kW option |
| Wavelength | 1,070 nm | 1,080 ± 5 nm: past the top of LG1's OD 7+ band (950–1,080 nm); above 1,080 nm LG1 is OD 5+ |
| What it melts | an aluminum powder bed | copper alloys: a 97 % mirror return off polished copper |
| Beam steering | a galvo head behind a window in the lid | a fixed head moving in Z; the part moves |
| Enclosure | a 1.9 mm stainless box with no viewing window; a camera | a 2–3 mm steel chamber whose door is opened every build; a window or a camera; optional glove ports |
| Fiber | the collimator bolted to the scan head | an armored cable outside the chamber, from the laser in the frame's lower bay to the head on the roof: 1–2 m of route, but the cable is 10 m in the design (`../design/parts-for-cad.md`, P1) and 15 or 20 m as the RFL-C1000 ships, so the rest is coiled in the frame's lower bay (on a rack shelf in the CAD's rack variant) |
| Fume | aluminum | nickel-bearing (NIOSH REL 0.015 mg/m³) |

## 2. What the LSO must review

Each item: what is under review, the study's proposal, and the source that asks for it. The sources are public
summaries; ANSI Z136.1 (the user standard), Z136.9 (manufacturing, which the Laser Institute now
[lists as historical](https://www.lia.org/resources/laser-safety-information/laser-safety-standards/ansi-z136-standards/z136-9)),
IEC 60825-4 (laser guards), ISO 11553-1 (safety of laser processing machines; IEC 60825-4:2022 cites its 2005
edition, and the current one is from 2020) and ISO 13849-1 (control-system performance levels) are paywalled.

| # | Review item | The study's proposal | Source |
|---|---|---|---|
| R1 | **Classification and the hazard evaluation.** Is the machine a Class 1 laser system with an embedded Class 4 laser in operation, and Class 4 whenever a guard is open? Is the lab its "manufacturer" under 21 CFR 1040? FDA's 2012 letter to DOE sums up Laser Notice 14: building a laser product "at the place where it will be used on a one-time basis by the employees who built the laser product is not considered manufacturing", but one "made on a continuing basis and used by employees other than those directly involved in the construction" is. Is it registered as a Class 4 laser? As drawn, opening the door drops the laser's mains, so nothing emits with it open, the guide laser included. If alignment needs the guide laser (labeled Class 2M) with the door open, a keyed alignment mode would keep the mains on with the interlock loop open: is the machine then Class 2M in that mode, and under what procedure? | Class 1 in operation; Class 4 in service; registered with RMS; not a manufactured product while only its builders use it; no emission with the door open, and a keyed alignment mode under the SOP only if alignment needs the guide laser then | ANSI Z136.1 via university manuals; 21 CFR 1040.10(b); Laser Notice 14 as summarized in [FDA's 2012 letter to DOE](https://www.energy.gov/sites/default/files/2014/04/f15/FDA_Exemption_DOE_Made_Lasers.pdf) |
| R2 | **The chamber as a guard.** Can the 2–3 mm steel skins, the door, the roof and the roof's fabric bellows hold the worst foreseeable exposure: the mirror return off copper, a beam parked on a wall by a fault, and the time before someone notices? The bellows closes the Ø250 mm opening around the head, right above the melt pool, and is silicone-coated glass fabric, not steel (BOM E06). IEC 60825-4 4.3.1 asks a guard to keep the radiation at its rear surface under the Class 1 limit "at any time over the period of the maintenance inspection interval", and sets that interval at no less than 8 h for machines "intended for unattended and/or unsupervised operation". With no heat conducted away, the mirror return melts through a 2–3 mm wall in about 1.4–6 s and the 6 mm roof, about 0.2 m above a tall build, in about 1.9–5 s (`lso-numbers.md`), so no calculation here shows a passive skin holding it that long. Thermal switches make the skin an active guard only if they see the return's 8–12 mm spot wherever it lands and the laser stops before the skin is through (3.2, 4.3.2(a)), and heat spreads only 5–17 mm along a wall in that time | The head points down only; an active guard on every skin the mirror return can reach, wired into the chain, with a warning and a manual reset: a double wall with a sensor in the gap, or thermal switches a few cm apart, whichever a guard test shows is fast enough; the bellows, which can't carry sensors, shrouded in steel that is itself part of the active guard, or rated as a guard; a guard test to IEC 60825-4 if the LSO wants one | IEC 60825-4:2022 3.2–3.4 and 4.3 ([preview](https://cdn.standards.iteh.ai/samples/22956/8708e03156404cdbaa4802f6628708f9/IEC-60825-4-2022.pdf)); ISO 11553-1 |
| R3 | **The head and the fiber.** Covers on the head held by tools and labeled; the QBH's interlock loop in the chain; the fiber routed in a covered tray from the laser (in its rack) to the roof | as proposed. The CAD routes the fiber with a 150 mm minimum bend and coils the spare cable on a Ø400 mm form in the lower bay; its rack variant bends it to 200 mm and coils 8.1 m on a rack shelf (`../cad/README.md`). Both are tighter than the user guide's 30 cm while the laser runs (20 cm idle; [user guide](https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf), pp. 13 and 19), so the route and the coil (8–18 m of spare cable, about Ø600 mm) are to be redrawn for 30 cm before the fiber is installed | 21 CFR 1040.10(f)(1) and (g); the fiber NHZ in `lso-numbers.md` |
| R4 | **Seams, gaskets and feedthroughs.** No line of sight out through the door seal, the bellows, cable, gas, water and powder feedthroughs, or the exhaust duct and its HEPA housing, even with a flat mirror held at the opening | labyrinths or covers where needed; checked in the Class 1 measurement (R8) | Class 1 definition; 21 CFR 1040.10(b)(15), under which radiation reflected out by "any single introduced flat surface" counts as access |
| R5 | **The window, or a camera.** The window offered ([Laservision P5P21](https://lasersafety.com/product/p5p21-window/)) is OD 7+ at 1,075–1,081 nm and OD 6+ at 1,081–1,090 nm: more than the OD 1.7–2.5 needed for diffuse light and pool glints (5.5 if the mirror return can reach it). But neither its maker nor Newport gives a damage threshold or an IEC 60825-4 protective exposure limit, and a window the mirror return can reach sees about 1,700 W/cm² | a camera behind a small rated window, or a window placed outside every specular path, with a steel shutter; ask Laservision for the window's protective exposure limit | `lso-numbers.md`; `../safety/README.md` §1.3 |
| R6 | **Interlocks and controls.** Two door switches on separate channels, key, E-stop, emission indicator, manual reset, remote interlock. Does the door need guard locking (held shut until emission is off)? The usual test (ISO 14119) is whether the machine takes longer to stop than a person takes to reach the hazard; the laser's own stop time isn't documented. What performance level must the chain reach? | guard-locking door switches, as the safety study and its budget have; the relay is PL e / Category 4, and the chain's level to come from an ISO 13849-1 risk assessment (the study's earlier PL d was set for a robot cell, and CuDED-1 has no robot) | For a Class I product, 21 CFR 1040.10(f)(1), (f)(2) (multiple interlocks or a means to keep a guard in place) and (f)(8) bind; (f)(3)–(f)(7) and (f)(10) bind the Class 4 module and serve as a yardstick; ISO 14119; ISO 13849-1; `../safety/README.md` §1.4 |
| R7 | **Glove ports.** A hand in a glove is inside the beam's skin hazard zone (5–13 m) | port covers with interlock switches in the chain, or no glove ports | Z136.1 skin MPE; `lso-numbers.md` |
| R8 | **The Class 1 check.** Which meter, positions, aperture and power the LSO accepts, run once before the first build and again after any change to the chamber | a measurement at full power around every seam, window and feedthrough, with a worst-case target (a tilted copper coupon) and a flat mirror held at each opening (the door gap, the glove ports with their covers on, the exhaust, the feedthroughs), against the 1.95 mW Class 1 limit; the covers' interlocks tested on their own, with the laser off | IEC 60825-1 measurement conditions; 21 CFR 1040.10(b)(15) |
| R9 | **Service, alignment and first light.** With the door open nothing emits (the mains drop), unless a keyed alignment mode lets the guide laser run (R1). The first power checks run in the closed chamber, into a beam dump, with eyewear worn until the Class 1 check passes | as the LPBF's `safety-equipment.md` §1–§2: no open-beam service, so no barrier | Z136.1 service and alignment rules via university manuals |
| R10 | **Eyewear.** OD ≥ 5.7 at 1,080 nm (5.9 at 1.5 kW), damage scale D LB6 (D LB7 at 1.5 kW). The laser is 1,080 ± 5 nm, and the LPBF's Thorlabs LG1 is rated OD 7+ and D LB6 only over 950–1,080 nm, then OD 5+ and DIRM LB5 over 1,080–1,090 nm | eyewear rated OD ≥ 6 (D LB7 for 1.5 kW) through at least 1,090 nm; LG1 only if the unit's measured spectrum stays at or below 1,080 nm | `lso-numbers.md`; EN 207; the LG1 spec sheet (6352-S01 Rev K; [Thorlabs' page](https://www.thorlabs.com/thorproduct.cfm?partnumber=LG1), [a copy](https://elog.lal.in2p3.fr/FPC/THOMX+orders/211012_165131/LG1-SpecSheet.pdf)) |
| R11 | **Signs, labels and posting.** A notice that a Class 4 laser is inside, DANGER labels on covers that expose the beam ("invisible" laser radiation), the sign at the strip doors, and a Class 1 product label if RMS wants one (21 CFR 1040.10 requires none; IEC 60825-1 has one) | the LPBF's NOTICE sign covers both machines if the wording names both | 21 CFR 1040.10(g)(6)–(g)(8); IEC 60825-1; LPBF `safety-equipment.md` §3.2 |
| R12 | **The program.** Registration, the SOP (with its emergency section), training, the list of authorized users, eye examinations, and incident reporting | RMS's forms and templates | BYU RMS laser safety program |
| R13 | **Non-beam hazards** (with EHS): nickel fume (laser-generated air contaminants), argon, the supply (208 V, as Facilities confirmed on Dec 17: the sink's 120/208 V twist-lock, which carries only a JPT- or IPG-class laser (§1.2), or a new circuit; or 400Y/231 V if Facilities allows the atomizer's transformer; [`facilities-request.md`](facilities-request.md)), fire, the 400 °C plate | sealed chamber with HEPA exhaust to the building exhaust; room O₂ monitor; a lockable disconnect at the DED and lockout; nothing combustible inside; Class D extinguisher | `../safety/README.md` §2–§4 |
| R14 | **The laser as bought.** An OEM module imported new from China. Its user guide shows its own key switch, emission indicator, interlock input and labels. Its documents may not list a US certification: ask the seller for the module's FDA (CDRH) accession number and certification label, or its labeling as a component; if the lab is the importer, 21 CFR 1005 applies | the lab provides the key, remote interlock, emission indicator and manual reset in the chain; buy only with the accession number or component labeling in hand | 21 CFR 1040.10(a) and (f); 21 CFR 1005 |
| R15 | **Back reflection.** Copper can return up to 0.97 of the beam into the head; a return photodiode would stop the laser on an abnormal return | 3–6° head tilt, rough start surface, power ramp, return photodiode (ping 3 designs these) | `../safety/README.md` §1.6 |
| R16 | **Process light at the window or camera.** The melt pool and its plume glow white-hot and give off visible and UV light; OSHA's Technical Manual asks for UV from "laser welding plasmas" to be shielded. A window rated only for 1,080 nm may pass this light | a camera, or a window that also carries a welding-shade filter; no direct view of the pool | [OSHA Technical Manual, Section III, Chapter 6](https://www.osha.gov/otm/section-3-health-hazards/chapter-6), II.C |
| R17 | **Unattended builds.** The study plans build days of about four hours of deposition ([`../design/out/gas-budget.md`](../design/out/gas-budget.md) §3). May a build run with nobody in the room, and on what conditions? For a machine "intended for unattended and/or unsupervised operation", IEC 60825-4 sets the guard's maintenance inspection interval at no less than 8 h (R2) | attended for now: an operator in the room or watching the camera, until the LSO sets conditions (for example remote video, the thermal switches and the O₂ monitor in the chain, a fire detector, a time limit). Unattended, the chamber would rely on the active guard (R2), since nothing here shows a passive skin holding the mirror return for 8 h | IEC 60825-4:2022 4.3.1 ([preview](https://cdn.standards.iteh.ai/samples/22956/8708e03156404cdbaa4802f6628708f9/IEC-60825-4-2022.pdf)) |

## 3. What to ask

1. **The registration form and the SOP template,** and whether the DED needs its own registration and SOP or joins the
   LPBF's.
2. **Class 1 in operation.** Will RMS treat the closed machine as Class 1 in operation, and which measurement will it
   accept (R8): meter, positions, aperture, power, and the target in the beam?
3. **The window (R5).** Is a camera behind a small rated port preferred to a door window? If a window stays, what OD and
   damage rating at 1,080 nm, and must it sit outside every specular path?
4. **The chamber as a guard (R2).** Is a screening calculation of the mirror return on the roof, walls and bellows
   enough (`lso-numbers.md`: seconds through a 2–3 mm wall if no heat escapes), or does RMS want an IEC 60825-4-style
   burn test? Must the skin be an active guard, and would thermal switches a few cm apart do, or only whole-surface
   detection such as a double wall with a sensor in the gap? Must the bellows be shrouded in steel?
5. **Door locking (R6).** Guard locking until emission is off, as the study proposes, or non-locking switches on two
   channels if the measured stop time allows it?
6. **Glove ports (R7).** Interlocked port covers, or no glove ports on a laser chamber?
7. **The fiber (R3).** What protection must the fiber's route outside the chamber have: a covered tray, an armored
   jacket, or both? And its coil of spare cable (8–18 m of a 10–20 m cable) inside the frame?
8. **Service (R9).** Is "no emission with the door open", or at most the guide laser in a keyed alignment mode,
   enough that no curtain or barrier is needed? What procedure for first light before the Class 1 check?
9. **Eyewear (R10).** Which filter, rated through 1,090 nm for a 1,080 ± 5 nm laser? Is LG1 acceptable if the unit's
   spectrum is measured at or below 1,080 nm? How many pairs, and may the DED share the LPBF's?
10. **Signs and labels (R11).** One NOTICE sign at the strip doors for both machines, and what wording? Does RMS supply
    the labels?
11. **The performance level (R6).** What PL or category must the laser chain meet, and who verifies it?
12. **Training and users (R12).** Which training, for operators and for whoever services the head and fiber?
13. **The OEM laser (R14).** Does RMS need the laser's own documents (classification, interlock wiring, FDA accession
    number) before purchase? Does RMS treat the lab as the machine's manufacturer (R1)?
14. **The controlled area.** Does CB 154, or the containment enclosure, need to be a laser controlled area while the
    DED's door is open in a keyed alignment mode (mains on, interlock loop open, at most the guide laser), if the SOP
    has one?
15. **With the LPBF:** if both machines are built, may they share one SOP structure, one sign and the eyewear?
16. **Standards.** Which edition of Z136.1 (2014 or 2022) does the program follow, and does RMS apply IEC 60825-4 and
    ISO 11553-1 to a lab-built machine?
17. **Process light (R16).** Must a window also filter the melt pool's visible and UV light, or does RMS want a camera
    only?
18. **Unattended builds (R17).** May a build run with nobody in the room, and on what conditions?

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
> 70–180 m, so the chamber must be Class 1; opening the door switches the laser off.
>
> Could you tell us:
> 1. the registration form and SOP template, and whether this joins the powder-bed machine's;
> 2. which Class 1 measurement you'd accept (meter, positions, aperture, power);
> 3. whether you prefer a camera to a viewing window, and if a window, its rating at 1,080 nm;
> 4. whether a calculation is enough for the chamber walls, or you want a burn test, and whether the walls must
>    detect a burn-through and stop the laser (an active guard);
> 5. whether the door needs guard locking, and what performance level the interlock chain must meet;
> 6. whether glove ports are acceptable with interlocked covers;
> 7. how the fiber's route outside the chamber, and the coil of spare cable in the frame, must be protected;
> 8. whether service with the laser off, or at most its guide laser in a keyed alignment mode, needs a barrier, and
>    how first light should run;
> 9. which eyewear you require: this laser is 1,080 ± 5 nm, and the powder-bed machine's (OD 7+) is rated only to
>    1,080 nm;
> 10. the training, signs and labels you require, and whether you need the laser module's FDA accession number
>     before we buy it;
> 11. whether a window must also filter the melt pool's visible and UV light, and whether a build may run unattended.
