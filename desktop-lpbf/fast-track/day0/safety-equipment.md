# Safety equipment for the fast-track machine (issue #412, 2026-12-12)

This is the full safety kit for FT-1 in CB 154 with the 300 W IPG YLR-300-AC:
- the eyewear;
- a barrier for service;
- the signs and entry control;
- the powder, argon, heat, electrical and first-aid gear.

Where the details live:
- **Parts:** the S lines of [`../parts.csv`](../parts.csv). Those lines keep the exact list prices, with the stock text as read on 2026-12-12; prices here are rounded to the nearest $500.
- **Numbers:** from [`safety_kit.py`](safety_kit.py), written to [`safety-kit-numbers.md`](safety-kit-numbers.md).
- **Drawings:** in [`../cad/ft_safety.py`](../cad/ft_safety.py), which also feeds the video's room model (`../video/scene.py`: `room()`, `service_barrier()` and the cameras in `safety_cams()`). [`../img/video-room-safety.png`](../img/video-room-safety.png) shows them as the video draws them.

The LSO and EHS decide all of this. These are the proposals and the reasons to put to them. Their questions are in §5 and in [`README.md`](README.md) §1 and §2.

| Outside the strip doors | Inside, by the doors | Service: the barrier ring |
|---|---|---|
| ![door](../img/cad-safety-door.png) | ![inside](../img/cad-safety-inside.png) | ![service](../img/cad-safety-service.png) |

**When the hazard exists:**
- **In operation, the machine is Class 1.** The beam is enclosed from the fiber to the plate, and the lid and beam tube are interlocked through the G9SE-201 (`../control/README.md` §2).
- **Service and alignment are Class 4.** With the box open or the beam tube off, the beam can leave the machine. The eyewear and the barrier are sized for that case.

## 1. Eyewear

**What it has to stop at 300 W** ([`safety-kit-numbers.md`](safety-kit-numbers.md) A and B):
- **OD:** at least 5.2 at 1070 nm for the direct or specular beam, and 4.2 at 30 W.
- **EN 207 rating:** D LB7 for the collimated 300 W beam with the scan head off, and D LB6 at 30 W.

**Thorlabs LG1** (parts.csv S2, read 2026-12-12):
- NoIR YG3 filter: OD 7+ at >950–1080 nm, EN 207 D LB6 + IRM LB7 at >950–1080 nm, 59 % visible light transmission.
- Its Universal frame "can be worn over prescription glasses".
- In stock ("Available Today"). Use within 5 years of the production date.

**Is it enough?**
- **The OD is ample.**
- **The damage rating is the limit.** D LB6 holds the collimated beam only up to 98 W, and the full 300 W only from 0.44 m past the focus.
- None of the 1 µm eyewear read is rated above D LB6 at 1070 nm: Newport N-YG3-34 and NoIR YG3, which is the same filter, Laservision P1M02, MSE LSADY-3A and IPG's own (issue 386's reads). So the rule goes with the eyewear, not with a better pair: **with the box open or the beam tube off, the guide laser or 30 W at most.** 30 W is 10 % of the YLR-300-AC's 300 W, the setpoint floor `../control/README.md` §12 gives the laser (40 W on the 400 W), and the "lowest stable power" of [`README.md`](README.md) §1.2.

**With the 400 W YLR-400-SM (L1) instead**, everything here still holds:
- the OD needed is 5.32;
- the minimum is 40 W, and LG1 holds 40 W of the collimated beam;
- so does the barrier (1,910 W/cm² equivalent against 2,500).

**Six pairs** (S2, up from two, about $1,500): two or three users, the LSO and visitors. They are kept in a clear dispenser inside the strip doors (Uline H-4157, S12), which keeps powder off the filters.

## 2. The strip doors: three options, and a recommendation

**The setting.**
- CB 154's powder enclosure, about 1,300 ft³ ([`cb154-facility.md`](cb154-facility.md)), opens through clear PVC strip doors.
- Clear PVC passes 1070 nm.
- The room model draws a 4 × 7 ft doorway in the enclosure's back wall, 2.6–3.3 m from the focus. The real doorway and walls are to be measured.

**What a barrier has to hold** at 300 W ([`safety-kit-numbers.md`](safety-kit-numbers.md) C and D):

| Beam at the barrier | Irradiance over the 1/e area |
|---|---:|
| f-theta beam, 1.0 m past the focus | 197 W/cm² |
| f-theta beam, 2.0 m past the focus | 49 W/cm² |
| The 5 mm collimated beam (scan head off) | 3,056 W/cm² |

The ratings are tested differently:
- **The test.** EN 12254 holds a screen to its rating for 100 s with a 1 mm beam. Almost every priced barrier was tested that way, and a 1 mm test beam at 2,500 W/cm² carries only about 20 W.
- **Correcting for beam size.** A wider beam is harder on a screen, so we multiply by the beam-size factor used to choose EN 207/12254 filters (Gappenach et al. 2015, [doi:10.1515/aot-2015-0043](https://doi.org/10.1515/aot-2015-0043)). That factor was fitted on eyewear plastics, so using it here is our estimate.

On that basis:
- **At 30 W, every barrier read holds every case** (collimated: 1,432 W/cm² equivalent against 2,150–2,500).
- **At 300 W**, the D AB6 panels and curtains hold the f-theta beam only from 1.5 m past the focus, and only the rigid Phillips panels hold the collimated beam.

The barrier therefore works under the same rule as the eyewear.

| | (a) Rated curtain at the strip doors | (b) Portable barrier around the bench (recommended) | (c) Film on the strips |
|---|---|---|---|
| **What** | Thorlabs LPCP57B split curtain on a 2 m ceiling track (EN 12254 D AB6, tested at 1070 nm); or Laservision USA or Laser Safety Industries curtains (2,150–2,250 W/cm², 100 s, 1 mm) | Laservision USA BFS.M5P06 folding panels: aluminum skins on a polyallomer core, 49.5 × 83 in., wheeled, light-tight hinges (2,500 W/cm², 100 s, 1 mm). Newport PLSP is the same spec | Laservision P5P26 (OD 4+ at 1070 nm, 42 % visible light); Phillips YLC-1PLUS (OD 3+ at 1070 nm) |
| **Size here** | Two 1.45 × 2.13 m panels for a 4–6 × 7 ft door | Ten panels on a 3.8 × 2.5 m ring round a free-standing bench; six in a U if the bench stands against a hard wall | 6–8 running m of 1.5 m film per face of a 6 × 8 ft strip door |
| **Price** | About $3,000 (7 or 8 ft); about $2,000 for the others plus a rod | About $7,000 (six panels) to $12,500 (ten), parts.csv S9 | About €2,500–3,500 per face |
| **Distance from the focus** | 2.6–3.3 m | 0.9–2.1 m | 2.6–3.3 m |
| **Holds, by our estimate** | Every 30 W case; the 300 W f-theta beam; not the 300 W collimated beam | Every 30 W case; the 300 W f-theta beam from 1.5 m; not the 300 W collimated beam | No damage rating at all: diffuse light only |
| **What else it needs** | Enclosure walls opaque at 1070 nm. During service the whole enclosure is the controlled area, so the atomizer's and glovebox's users leave or wear eyewear. A curtain heavy enough to change the strip doors' airflow | Floor space for the ring (about 3.8 × 2.5 m); setting it up for each service | Nothing it can replace |
| **Verdict** | Cheapest. Only if the walls are opaque and the LSO wants the enclosure as the controlled area | **Recommended** | Not a Class 4 barrier |

**Recommendation: (b), a ring of rated panels set up around the bench for service, with the strip doors left as they are.**

Why:
- **The ring encloses only where the hazard is, and only while it exists.** That is ANSI Z136.1's temporary laser controlled area, and IEC 60825-4's temporary guard.
- **It doesn't depend on the enclosure's walls,** which may be clear like the doors.
- **Others in the enclosure keep working** outside the ring: the atomizer, the glovebox.
- **The strip doors keep their job** of containing dust and letting the enclosure's air out.

It goes with two rules, the same as the eyewear's:
- with the box open or the beam tube off, the guide laser or 30 W at most;
- full power only with the machine closed and interlocked, as for the calorimetric power check (parts.csv L9) inside the closed box.

The NOTICE sign (S10) hangs on the ring's entry panel, and everyone inside the ring wears the eyewear.

**Buying it.**
- **Product:** Laservision USA's BFS.M5P06 is in stock on its maker's page. Its hinges are sold as light-tight, which matters because the joints are where a barrier fails.
- **Cost:** about $7,000 for six panels, or $12,500 for ten (six plus four). The ten-panel ring is drawn.
- **Requisition:** both sizes are over the $3,500 card limit, so the order goes on a Workday requisition ([`README.md`](README.md) §4).
- **Same spec elsewhere:** Newport PLSP-05 is about $7,000 and ships in 1 week.
- **If the LSO wants the ring to hold full power with the box open:** Phillips LaserEdge Rigid LSB-48RIGID. It is rated 30 kW/cm² at a 3 mm spot for 100 s at 1070 nm (ANSI Z136.7 Appendix G) and costs about $2,000 per 4 × 8 ft panel, about $17,500 for ten. Its page has no stock text, and its joints aren't described.

**Ask the maker first:**
- the protection time at our beam sizes, at 300 W and 30 W;
- whether the rating holds at the hinges and at the joint between two sets;
- fire and static behavior near metal powder;
- whether the panels can be wiped clean of powder.

## 3. Signs and entry control

- **Lit sign outside the strip doors** (S7, about $500): a Thorlabs LSS10 LED lightbox with the LSS10D4, the ANSI Z535 Class 4 DANGER sign.
  - **Lettering:** Thorlabs ships its signs blank for wavelength and OD and says to write them on. Write 1070 nm, 300 W CW and the eyewear's OD. Letter "LASER IN USE – DO NOT ENTER" on it, or on a printed 10 × 14 in. insert, as the LSO prefers.
  - **When it is lit:** relay K5 in a small door-sign box (S8) switches it, with its coil on the G9SE-201's X1 output. So it is lit exactly while the safety relay's outputs are closed, which emission needs, and the same edge stops the scan list.
  - **The sign checks itself:** the lightbox's interlock contact (closed while lit) is the Pi's input SIGN_LIT. `ftctl` refuses to arm, or stops a build, if the sign is dark with the chain closed (fault DOOR_SIGN_DARK, `../control/tests/test_faults.py`).
  - **It is a warning, not a safeguard.** The interlock chain doesn't depend on it.
  - **Power:** any 120 V receptacle by the doors, 8–15 W.
  - **Where it is drawn:** `../control/README.md` §2.1, `io-list.csv` S-16 and S-17, the ladder and single-line drawings.
- **NOTICE sign for service** (S10, Thorlabs LSS10N, under $500): ANSI Z535 NOTICE, hung on the barrier's entry panel while the ring is up. The LSO sets the wording, for example "laser service in progress – eyewear required inside".
- **Posted procedures and the authorized-user list** (S11): a two-pocket wall holder under the lit sign, holding:
  - the SOP, with the emergency section the College of Engineering's lab safety plan asks for;
  - the service procedure;
  - the list of trained users the LSO has approved.
- **Labels on the machine** (S25): a Class 4 DANGER label and "when open" labels on the lid and the beam tube. BYU's College of Engineering plan: "All lasers must bear an FDA label indicating the power and class". The IPG laser carries its own.
- **Hot-surface labels** (S24) on the box door next to the 200 °C plate.

## 4. Everything else

| Need | What | parts.csv | Price | Basis |
|---|---|---|---:|---|
| Respirator | 3M 6502QL half mask (2) with 3M 2091 P100 filters (3 packs) | S13, S14 | under $500 | BYU Risk tip "Respiratory Protection": "Employees must be medically cleared, trained, and respirator fit tested prior to respirator use", every year. RMS does the fit test, so the lab buys no fit-test kit |
| Clothing | Bulwark KNL2 flame-resistant lab coat (2; NFPA 2112, EN 1149-5 antistatic), nitrile gloves | S15, S16 | under $500 | BYU LCSP: lab coat and gloves for hazardous materials. No public BYU page requires FR clothing; asked below |
| Grounding and bonding | DENIOS M320076W retracting two-clamp cable (container to frame), two Justrite 08496 grounding wires (frame and box to building ground) | S17 | under $500 | NFPA 660 (484) bonding; OSHA Technical Manual Sec. IV Ch. 6 |
| Powder tools | Ampco S-43 scoop and S-91 spatula, aluminum bronze (non-sparking, conductive) | S18 | under $500 | Aluminum Association F-1: natural-fiber brushes and non-sparking, conductive tools for aluminum fines |
| Spill kit | Met-L-X 50 lb pail and its sign, an Ampco D-50 bronze dustpan, horsehair brushes, steel pails for dry sand and waste | S19 | $1,000 | BYU College of Engineering plan: "maintain a spill kit adequate for the size of spill(s) they can safely clean up". The Class D extinguisher (S3) stays |
| Dust vacuum | The room's air-powered explosion-proof vacuum, if its nameplate lists Class II Div 1 Group E (McMaster 5572N116 matches its 35 CFM; $3,000 if a new one is needed) | S20 | $0–3,000 | NFPA 660 (484) |
| Powder storage | Uline H-2569M double-wall steel cabinet, 17 × 17 × 22 in., and a carton of unlined 1 gal steel cans | S21 | $1,000 | Dry, sealed, away from water, acids and oxidizers. The cabinet is rated for flammable liquids, and no cabinet sold for metal powders was readable; asked below |
| Argon cylinders | Two Uline H-10677 wall brackets, a strap per cylinder at 1/3 and 2/3 height, bolted to the wall or an anchored bench | S22 | under $500 | BYU LCSP: each cylinder "secured independently (not ganged behind a single chain)"; "double fastened to the wall or cabinet that has been bolted to the floor" |
| O₂ alarm testing | Macurco OX-FTK bump-test kit (17.0 % O₂) for the room monitor (S4) | S23 | $500 | OX-6 manual. The CAD has the OX-6 on the gas panel, 1.2–1.3 m above the floor. Macurco says about 5 ft, in the breathing zone; a vendor chart puts argon sensors at 12–18 in. Asked below |
| Heat | Showa 8814 gloves (to 500 °F; 2 pairs), WARNING HOT SURFACE labels | S24 | under $500 | The 200 °C plate |
| Lockout/tagout | Uline H-3402 electrical kit and two H-3435 plug lockouts (the laser's and the machine's 120 V plugs) | S26 | under $500 | BYU College of Engineering plan: circuits "completely de-energized and locked out"; BYU RMS's lockout flyer: only the person who placed a lock removes it |
| First aid | Uline H-6470 ANSI Class B kit and an H-4172 burn kit | S27 | under $500 | BYU's lab safety program calls kits "generally not recommended except for remote operations"; its workers' comp manual recommends them. Asked below |
| Eyewash | Uline H-9832 self-contained eyewash, 15 min, ANSI Z358.1, outside the powder enclosure | S28 | under $500 | BYU LCSP: "An adequate number and placement of safety showers, eyewash units, and fire extinguishers should be provided for the laboratory". $0 if a plumbed unit is within 10 s. Water and fine aluminum powder don't mix, so it stays outside the enclosure |

**BYU's own pages.** BYU's laser, PPE, respirator, lockout and hot-work program pages need a BYU sign-in, so the rules above come from the public sources:
- the Ira A. Fulton College of Engineering's *Laboratory & Shop Safety Plan (Including Chemical Hygiene Plan)*, March 26, 2024, linked from [engineering.byu.edu/college-health-safety-documents](https://engineering.byu.edu/college-health-safety-documents). It says "Class 3 and 4 lasers must be used in an area that has been set up properly. This controlled area is to satisfy the most recent version of ANSI Z136.1 requirements";
- RMS's *Laboratory and Chemical Safety Program* (LCSP; reviewed December 2020; read from the Internet Archive's copy);
- RMS's risk tips on [respiratory protection](https://risk.byu.edu/risk-tip/respiratory-protection) and [electrical safety](https://risk.byu.edu/risk-tip/electrical-safety), and its [chemical storage](https://risk.byu.edu/ehs/environmental/chemical-storage-and-compatibility) page (Internet Archive copies);
- BYU's [risk management and safety policy](https://policy.byu.edu/view/risk-management-and-safety-policy).

**Safety group in [`../out/costs.csv`](../out/costs.csv): $15,500–25,500 for each of FT-0, FT-1 and FT-1V, up from $3,500–4,000.**
- **Barrier:** $7,000–12,500 of it.
- **Rest of the rise:** the six pairs of eyewear, the lit sign and the powder and argon gear.
- **Highs that may not happen:** the vacuum and the eyewash, which the room may already have.

## 5. Questions

**For the LSO** (added to [`README.md`](README.md) §1):
1. **The barrier.** Which will you accept for service:
   - (b), the ring of rated panels (our proposal);
   - (a), a rated curtain at the strip doors, with the whole enclosure as the controlled area;
   - (c), film on the strips, which we don't propose?

   With (b), is the 30 W rule enough, or should the ring hold full power with the box open (the Phillips rigid panels)?
2. **The eyewear.** Is LG1 (OD 7+, D LB6 at 1070 nm) acceptable with the 30 W rule for the open beam path? Should the power cap be enforced in hardware, such as a key-switched clamp on the laser's analog input?
3. **The controlled area.**
   - Is the closed machine Class 1 in operation, so that the enclosure needs no controlled area then?
   - Is the ring, with its NOTICE sign, the controlled area during service?
4. **Entry control.**
   - The strip doors can't be locked. Is the lit sign, wired to the safety relay and checked by the supervisor, enough at the doors?
   - Should a sign also go on CB 154's own door?
   - What wording do you want on the DANGER and NOTICE signs, and do you supply the machine's labels?
5. **Paperwork.**
   - The registration and the SOP template.
   - The training, and the format of the authorized-user list.

**For EHS** (added to [`README.md`](README.md) §2):
1. **Respirator and clothing.**
   - Is a respirator required or voluntary for 20–63 µm aluminum powder, and does that need a workplace assessment?
   - Is a P100 half mask enough?
   - Is a flame-resistant coat required?
   - Is personnel grounding required (wrist strap, heel grounder)?
2. **Combustible dust.**
   - The dust hazard analysis under NFPA 660, and the room's powder limit.
   - Is the room's air-powered vacuum listed for Group E? We'll read its nameplate.
3. **Storage.** Which cabinet and containers do you want for aluminum powder? The steel cabinet we found is rated for flammable liquids.
4. **Argon.**
   - Where should the O₂ sensor go for argon: about 5 ft, as Macurco says, or 12–18 in.?
   - What alarm setpoint, and who bump-tests and how often?
   - Does "double fastened" mean two straps per cylinder?
5. **Eyewash and first aid.**
   - Is an eyewash required, and is a plumbed one within 10 s of CB 154?
   - Is a first aid kit wanted, given the two BYU documents that disagree?
6. **Lockout.**
   - Is unplugging and locking the plug enough under the cord-and-plug exception?
   - Does each person need their own lock?
7. **Hot work and signs.**
   - Does laser melting inside a closed machine need a hot-work permit?
   - Is the door sign ordered through RMS's Lab Sign Request app?
