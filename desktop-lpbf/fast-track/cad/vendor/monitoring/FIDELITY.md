# Monitoring parts: how faithful each one is (issue 353)

Every part of the monitoring subsystem in the FT-1 model, with the source it was drawn from. `mon_parts.py` holds the
builders (our own code, from the makers' numbers) and its `SOURCES` table; `fetch.py` and `sources.csv` fetch the makers
files (94, with sha256) into `/tmp/ft-vcad/monitoring/`; `verify.py` compares the builders with the makers' STEP files
(`out/verify.json`). No maker grants redistribution of its CAD, so none of those files is in the repo.

**Grades:**
- **A**: the maker's STEP, measured.
- **B**: the maker's dimensioned drawing.
- **C**: the maker's photo or catalog figures, scaled from a known dimension, both named below.
- **D**: an envelope.

**Ours** marks parts we design, drawn as designed. Every part was read on 2026-12-10 unless the row says otherwise.
Thorlabs' pages are `https://www.thorlabs.com/item/<part>`, with "/" written as "_"; the STEP files are on
`media.thorlabs.com` (URLs in `sources.csv`).

## MON1, the layer camera

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Raspberry Pi HQ Camera, CS mount (SC1220) | B | [RP-008200 mechanical drawing](https://pip-assets.raspberrypi.com/categories/659-raspberry-pi-high-quality-camera/documents/RP-008200-DS-1-hq-camera-cs-mechanical-drawing.pdf) | GBR | 38 × 38 × 1.4 board, 4 × Ø2.5 holes on 30, back-focus ring Ø36 with the CS thread, Ø30.75 mount, connector, lock-screw block, tripod mount. The tripod hole's depth is estimated from RP-008199's photo. |
| Computar M0814-MP2, 8 mm f/1.4 (FT-1T3) | B | [M0814-MP2 spec.pdf](https://computarganz.s3.amazonaws.com/Computar+Active+Resources/M0814-MP2+spec.pdf), its dimension drawing | not stated | Ø33.5 × 28.2 to the flange (five segments), the C thread with its 0.6 lip, the M30.5 × 0.5 filter thread, the Ø21.5 front aperture, two lock screws |
| Raspberry Pi 16 mm lens (SC0123; FT-0, the Ø40 and Ø25 beds) | B | The lens's datasheet, '16mm Tele Lens' (2020, maker not named in the file), as the reseller Welectron hosts it ([PDF](https://www.welectron.com/mediafiles/datasheets/raspberrypi/Raspberry-Pi-HQ-Camera-16mm-Tele-Lens-Datasheet.pdf)). Its drawing gives Ø39, 50.00 from the front face to the flange (the 17.53 back focal length starts there; the optical length is 67.53), M37 × 0.75, the C thread 4.00, the rear lip ending 11.60 before the image plane, and the lock screws 21.00 from the front face and 21.50 apart. Raspberry Pi's documentation ([`high-quality-camera.adoc`](https://github.com/raspberrypi/documentation/blob/187b6b9f60b2/documentation/asciidoc/accessories/camera/high-quality-camera.adoc)) gives the same φ39 × 50, 17.53 and F1.4-F16 and names CGL Electronics as the maker. Until this drawing turned up, the lens was C: placed from a photo, with 45 to the flange, read from the documentation's '50' taken as the length with the C thread. So in FT-0 and with the Ø40 and Ø25 beds, the camera now sits 5 mm farther out along its axis. The lens's front face and pupil stay where they were. | not stated | the rings scaled from the drawing (the 50.00 across, the Ø39 up): an 8.0 barrel, a 4.5 taper to Ø33.9, Ø36.9 × 3.5, the focus ring Ø38.1 × 12.0, Ø37.1 × 6.0, the iris ring Ø38.1 × 13.0 and Ø35.9 × 3.0; the C thread, then a Ø21.6 lip to 5.93 behind the flange; two knurled lock screws, a Ø3.1 neck and a Ø4.6 head out to r 24.6. The filter thread's depth (4.5), the front aperture (Ø30) and the pupil (16 behind the front face) are ours. |
| Computar M2514-MP2, 25 mm (FT-1V) | B | [M2514-MP2 spec.pdf](https://computarganz.s3.amazonaws.com/Computar+Active+Resources/M2514-MP2+spec.pdf) (2008.05), its dimension drawing | not stated | Ø33.5 × 36 to the flange in five segments: 4 front barrel Ø32, 7.4 focus ring Ø33.5, 12, 9.3 iris ring Ø33.5, 3.3 Ø32. Also the C thread 4 long, a Ø18 rear lip 1.1, the M30.5 × 0.5 filter thread, the Ø17.8 effective front aperture, and two lock screws (z 18.5 and 27.1, scaled from the drawing). Replaces this branch's first estimate (Ø34, M27 × 0.5). |
| Thorlabs FESH1000, in the camera port | A | STEP 23334-e0w | USA | Ø25.0 × 3.5 ring, Ø21.1 clear aperture (verify.py) |
| Thorlabs SM1RR, holding it | A | STEP 0082-e0w | USA | Ø26.29 × 2.03, Ø22.9 bore |
| **MK-19b** camera port block (new; replaces MK-19's flat ring at the camera port) | ours | `mk19b_port_block` | made | Ø50 × 6 flange, a Ø30.5 boss (an SM1 lens tube's wall) bored Ø23 along the port's axis, a Ø25.6 × 4.1 seat for the window and cover slide, an SM1 thread 5.6 long for the FESH1000 and SM1RR, an AS568-028 face groove, 4 × M3 at r 21.5 on MK-13's taps. Two pieces: 36.6° for the box door (bored for the FT-1T3 view; the Ø40 views look 2.5° off its axis), 24.1° for the cube. The boss is kept that slim and short for the beam tube's −x half-shell (`out/tube_path.json`). |
| Port window Ø25.4 × 3 fused silica, 1.0 cover slide | B | fab/parts.py MK-19 (stock sizes) | – | in MK-19b's seat |
| MK-20c Scheimpflug wedge | ours | fab/parts.py `mk20_parts` | made | Ø38, female C thread on the lens side, male CS thread on the camera side, the camera face at the Scheimpflug angle |
| MK-20a post foot | ours | fab/parts.py `mk20_parts` | made | Ø30 × 6, M6 tap, bonded to the door |
| Thorlabs TR30/M and TR50/M posts (the arm and the post) | A | STEPs 0342-e0w, 0331-e0w (TR20/40/75/M the same family) | USA | Ø12.7, M6 tap 10.5 deep, M4 stud 5 out. The arm is a TR30/M. The post is a TR50/M with the 16 and 25 mm lenses (MON1) and a TR30/M on FT-1T3 (MON1b), where the 8 mm lens holds the camera lower. There a TR40/M runs 34 mm³ into the camera, and a TR50/M 117 mm³. `CAM_POSTS` draws the ones bought; the model used to draw the shortest stock post that reaches (TR20/M, TR40/M). |
| Thorlabs SWC/M swivel post clamp | A | STEP 0511-e0w | USA | two 15.75 × 15.75 halves on a pivot, each with a Ø12.76 bore 12.6 from the pivot, the bores 15.8 apart along it, the thumbscrews |
| Thorlabs AP25E6M, 1/4-20 to M6 | A | STEP 0387-e0w | USA | 14.5 long, the Ø4.3 collar |

## MON2 and MON3, the raking lights

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Thorlabs MCWHL7 mounted LED | A | STEP mcwhl7-e0w | DEU | Ø30.5 finned heat sink with an SM1 thread 6 deep, back cap, board, contacts, the cable's strain relief; the emitter 3.8 behind the front face |
| Thorlabs SM1T2 coupler | A | STEP 0759-e0w | USA | Ø26.0 × 12.7, Ø24 bore, a Ø31.75 × 2.79 lock ring (one used; the other left off) |
| Thorlabs FESH1000 and SM1RR, in each light port (new) | A | as MON1 | USA | as MON1 |
| **MK-21a** light-port block (new; replaces the flat MK-19 ring at the light ports) | ours | `mk21a_light_block` | made | 46 × 46 × 6 plate, a Ø36 boss bored Ø22 along the light's axis, the window seat, an SM1 thread 11.5 long, an AS568-026 face groove, 4 × M3. 15° (MON2) and 30° (MON3). |
| Thorlabs LEDD1B drivers (2), on the bench | A | STEP 20947-e0w | USA (its KPS201 supply: GBR) | base plate, body, knob, BNC, LED and supply jacks |
| ~~Thorlabs ACL2520U condenser, SM1L10 tube~~ | A | STEPs ctn002255-e0w, 0371-e0w | CHN, USA | **dropped:** the condenser collimated the LED into a Ø22 beam that lit 0–39 % of the field (`out/optics.json`). The ACL2520U was also the lights' one PRC-made part. |

## MON4, the coaxial photodiode

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Thorlabs DMSP1000 dichroic (in the hurrySCAN's mirror block, #348's part) | A | STEP dmsp1000-e0w | USA | Ø25.4 × 3.0. Drawn only in the part still, since the mirror block is another session's. |
| **MK-22a** branch plate | ours | `mk22a_plate` | made | 60 × 60 × 8, R3 corners, the SM1 thread, 4 × ER2 holes on the 30 mm cage, 4 screws to the block |
| Thorlabs SM1L15, with the FESH1000 and FBH700-40 and then the AC254-050-B, on 4 SM1RRs | A | STEPs ttn048857-e0w, 23334-e0w, ttn227773-e0w, 7406-e0w, 0082-e0w | USA; the doublet CHN | the stations in `photodiode_branch()`: the filters in the collimated return (normal incidence), the doublet's back focal length (46.6) on the pinhole's foil. The doublet is in the sensor path, not the laser's. |
| Thorlabs ER2 cage rods (4), cut to 45 | A | STEP 0876-e0w (ER4; ER2 the same family) | USA | Ø6 × 45, 4 into MK-22a's set-screw holes (the cut end), the tapped end to the ST1XY-S's back plate. Full-length ER2s put the PDA36A2 2.8 into the gantry's −x diagonal brace; at 45 it clears it by 3. |
| Thorlabs ST1XY-S translator | A | STEP and drawing 1567-e0w | USA | the 66.04 × 65.54 × 3.56 back plate on the rods (#4 clearance holes, Ø26.4 bore), the 66.04 square frame to 20.58 with its Ø37.6 × 0.7 front opening, the carriage inside it SM1-threaded right through (16.1; the STEP's two SM1RRs sit at its ends, the front one comes out for the SM1T2), the micrometers where the STEP has them. The first draw had the 3.56 plate on the far side as a carriage. |
| Thorlabs P500K pinhole | A | STEP and drawing ttn236922-e0w | CAN | Ø25.4 × 2.54, the Ø9.6 × 0.63 recess holding the 50 µm foil (its plane 0.65 in; the drawing says 0.6), Ø7.4 behind. In the PDA36A2's SM1 adapter, foil side to the light, pressed onto the PDA's boss by the SM1T2: the foil 2.69 in front of the die. |
| Thorlabs SM1T2 coupler | A | STEP 0759-e0w | USA | Ø26 × 12.7, two Ø31.75 lock rings: 3.9 into the carriage, its other end on the P500K inside the PDA's adapter, a lock ring on each face. |
| Thorlabs PDA36A2, with its SM1 adapter | A | STEP and drawing ttn135069-e0w | USA | the 22.48 is the housing (49.8 × 59.3, front edges rounded) behind an SM1-threaded boss Ø26 × 2.1 with the SM05 inside; the die 0.8 behind the boss's face (drawing), 3.6 square; BNC and power jack 13.1 behind the boss, the gain knob on the side, Ø9.48 and 2.71 proud (the STEP's finite solids: 36 of its 158 are degenerate). The first draw stopped the knob at the switch's shaft, 2.2 out, 0.51 short. The included SM1 adapter (Ø30.5, internally threaded, 7.4 from the housing's face) is drawn from the drawing's dashed outline. The first draw put a 4 mm male stub in front of the full 22.48, which isn't a real part. |

## MON5, MON8 and the LED drivers

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| MISTRAS R15I-AST AE sensor | B | [product sheet](https://pdf.directindustry.com/pdf/physical-acoustics/r15i-ast/27111-396911.html): 1.13 in. × 1.23 in., side BNC | USA (the PXR15 low option ships from China) | Ø28.7 × 31.2, the BNC to −y |
| AE hold-down (MK-15d), 0.080 in. 5052 bridge with a nylon M4 | ours | `ae_hold_down`, fab `mk15_ae_hold_down` | made | a tab on MK-15's AE face above the sensor (one M3 into a new tap), a leg out 0.5 under the block's top face, a leg down over the sensor's back. The first L lay on the block's top face, which comes within 3 mm of the rod gland plate at the top of the stroke, and left 1.0. |
| AE cable, drawn as a Pomona BNC-C-36 (RG58C/U, BNC plugs; any RG-58 BNC cable will do, and none is in `parts.csv`) | B | Pomona's [BNC-C data sheet](https://www.pomonaelectronics.com/files/datasheets/bnc-m-on-50-ohm-rg58c-u-cable.pdf) (D1094963 rev 101): plug Ø0.57 × 1.10 in. max, cable OD 0.195 in., 80 °C max | USA | the plug Ø14.4 × 27.9 on the sensor's jack (its sleeve 8 over the jack: ours), the cable Ø4.95. The route is ours: cables are routed by hand. |
| PicoScope 4824A | C | Pico's [specifications page](https://www.picotech.com/oscilloscope/4000/picoscope-4000-specifications) (190 × 170 × 40) and Pico's photo `4000-series-stack.jpg`, scaled from the 190 mm width | GBR | bumpers, recessed front panel, eight BNCs on 18.5 mm pitch. **Resume:** a dimensioned drawing, if Pico publishes one. |

## MON6, the thermocouples

omega.com and McMaster still block the runner (2026-11-28, and again on 2026-12-10), so these are from makers whose
pages it can read. The patches and the fitting were never chosen (`parts.csv` MON6 said "not chosen"), so this
picks them.

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| 1/16 in. sheathed type K probes (plate, block, box air) | B | the sheath is Ø1.59 by its size; its length is ours | – | the box-air probe 60 into the box, through the union, 20 past it |
| Labfacility XE-3450-001 silicone patch thermocouples (2: the beam tube's center section, the window ring) | C | Labfacility's [product page](https://www.labfacility.com/silicone-patch-thermocouple-with-miniature-plug-type-k-iec-1m) and data sheet: a molded silicone patch 30 × 15, self-adhesive with an aluminum foil backing, type K, a PFA twin-twist lead to a miniature plug, −50 to 150 °C. The data sheet is generated on each request, so `sources.csv` lists the product photo instead. | GBR | wrapped round the surface, 30 round and 15 along: a 1 mm pad, the molding stepped to 24 × 8 at 5 mm (ours, from the photo), the lead's sleeve Ø2.8 at one end. The beam tube's center section on FT-1V is 23.7 long, too short for the patch lengthwise. On T3 the window ring and the flange on it are 13.5 tall together, so the patch's top 2 mm stands free. These replace the 12 × 2 × 10 boxes in `ft_model` (shared file, MON6). |
| Box-air probe's fitting: Swagelok SS-100-61BT, 1/16 in. bulkhead union, bored through | B | [Swagelok MS-01-140](https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf) rev AJ, p. 16: A 1.24 in. over the nuts, both hexes 5/16 in., panel hole 13/64 in., panel 0.06–0.12 in.; BT from its ordering table, p. 70 | not stated | the union through the box's 0.075 in. back wall: the body hex inside, 13 in from the wall, and the locknut outside. The nut, hex and shank lengths along A are scaled from the catalog's figure. The wall's hole is now 13/64 in. (it was Ø6.4). A male connector would need a 1/8 NPT tapped hole, which the 1.9 mm wall can't carry. |

## MON10, the closed-loop box (option, new)

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Red Pitaya STEMlab 125-14 Gen 2 | A | [3D_STEM_125-14-Gen2.zip](https://downloads.redpitaya.com/doc/3D_models/3D_STEM_125-14-Gen2.zip), measured | SVN | 96.1 × 60 × 1.57 PCB, heat sink and push pins, RJ45, USB-C, E1/E2, four edge-launch SMAs 9.1 past the end (107.4 overall), 4 holes on 84 × 54 |
| Hammond 1590E | B | [1590E.pdf](https://www.hammfg.com/files/parts/pdf/1590E.pdf) | not stated | 188 × 120 at the lid, the draft to 183.4 × 115.4, 82 high with the 4 mm lid, inside 177.7 × 109.7 × 77 |
| Finder 40.52 relay, 24 V DC coil | B | [S40EN.pdf](https://cdn.findernet.com/app/uploads/S40EN.pdf) p. 3 | ITA | 29 × 12.4 × 15.7 on our board (a DIN socket plus relay stands 79, over the box's 77) |
| Front-end board | ours | `front_end_board` | made | 58 × 100: output stage, buffers, clamp trimmer, watchdog, the relay, an 8-way pluggable terminal block |
| NorComp 172-015-102 (DA-15 male, "from the RTC4") and 172-015-202 (female, "to the laser"), solder cup | A | NorComp's STEP files (in [172-015-102.step.zip and 172-015-202.step.zip](https://www.norcomp.net/series/172-series-solder-cup)), measured | not stated | flange 39.2 × 12.5 × 0.72 with Ø3.1 holes 33.32 apart; the D out 6.5 (male: a 0.55 shell round the pins) or 6.2 (female); the rear shell 27.7 × 10.7 to 3.73 behind the flange and the solder cups to 6.88. Each sits flange-out on the 5.2 mm front wall, one of each gender so the two cables can't be swapped. |
| Pomona 3846 isolated BNC jack-to-jack bulkhead (3: PD in, PD to the PicoScope, recipe power in) | B | Pomona's [3846 data sheet](https://www.pomonaelectronics.com/files/datasheets/d3846_100.pdf) (D1094119 rev 100) | not stated | 32.5 long; the flange Ø15.5 × 1.15 with its jack 11.3 out, the 1/2-28 body and the inside jack 20 behind; nut hex 16 × 2.5, lock washer Ø15.8. Its BNC shell is isolated from the flange, so the photodiode's ground isn't the box. It takes panels up to 4.45 mm, so each hole in the 5.2 mm wall is spot-faced Ø20 from inside to leave 4.0. The thread's length (12.8) is scaled from the drawing. |
| Enable key switch: Comepi ECX4410 key operator (22 mm, 2 positions maintained, the key removable in the left position only), ECX4029-2 mounting flange, ECX1040N-2 N.O. contact block, from AutomationDirect | B | AutomationDirect's drawings [ECX4410.pdf](https://cdn.automationdirect.com/static/drawings/2d/ECX4410.pdf), [ECX4029-2.pdf](https://cdn.automationdirect.com/static/drawings/2d/ECX4029-2.pdf) and [ECX1040N-2.pdf](https://cdn.automationdirect.com/static/drawings/2d/ECX1040N-2.pdf) (2025-02-06), and the ECX4410 [cut sheet](https://cdn.automationdirect.com/static/specs/cutsheet/ecx4410_cutsheet.pdf) | not stated | bezel Ø30; 24 in front of the panel and the key 25 beyond; body Ø21.7 to 17.9 behind; flange 24.7 × 39.5 × 7.8; block 9.8 × 38.6 × 26. The drawings are marked not to scale, so the steps are scaled segment by segment against those numbers: a Ø22.5 front ring and a Ø24.6 head ahead of the 12.6 bezel, and the latch ring Ø29.6 from 5.6 to 11.3 behind. **Why this one:** the key comes out only in the left (OFF) position, so it can't be removed while the box is enabled, which control/README §12's "connected only while the key is in" needs. The first stand-in, AutomationDirect's metal GCX1420, released its key in both positions, and its keys are all alike. Catalog prices: $13.50 for the operator, $4.25 for the block (pack of 2); AutomationDirect's store pages weren't read (they redirect a script), and the catalog doesn't say whether Comepi's keys differ. MON10's drafted wall puts the inside face 5.7 to 6.1 from the bezel, so the box is spot-faced Ø32 inside to a flat 5.5, clear of the latch ring (`key_switch_22`). |

## L9b, the step-response fixture at S2 (new; issue 353's extension E4)

The laser's own turn-on and turn-off, read off the scatter from the beam dump's mouth while S2 runs full power into it,
so the closed loop's model of the laser (`ftctl`'s envelope, mode 3 of `control/README.md` §12) starts from a
measured delay and rise time, not the data sheet's. Only S2 has it. It is drawn in `ft_model`'s S2 block, a
four-line shared change.

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Thorlabs DET10A2 Si biased detector | A | STEP, drawing and spec sheet ttn133878 (`-e0w.step`, `-e0w.pdf`, `-d02.pdf`) | USA | the housing as the PDA36A2's (49.8 × 59.3 × 22.48 overall, front edges rounded), behind an SM1 boss Ø26.29 × 2.16 with the SM05 bore; the TO can's window 0.71 behind the boss's face and the Ø1.0 photodiode 2.2 behind it (the spec sheet's "PD surface depth"; the STEP's die is at 2.28); the BNC (Ø12.5 base, Ø9.6 barrel, 11.58 out) at x 7.62 and the A23 battery's cap (a 13.2-to-10.9 cone, 7.46 out) at x −8.13, both 13.08 behind the boss's face; M4 taps in the bottom and +x faces 12.83 behind it. 71 of the STEP's 107 solids are degenerate. |
| Thorlabs SM1L20 lens tube, its hood | A | STEP 0372-e0w | USA | 50.8 of internal thread run onto the detector's boss up to the housing, the male end toward the dump. From the diode's center it sees 12.4° round its axis through the Ø24 mouth: a circle of radius 24 at the aim point, which takes in the dump's Ø24 mouth and some of its top face. |
| Thorlabs TR75/M post, SWC/M swivel clamp, TR20/M arm | A | as MON1 (STEPs 0332-e0w, 0511-e0w, 6980-e0w) | USA | the arm's M4 stud in the detector's bottom tap, the clamp's pivot horizontal and across the line of sight, the post on the deck (an M6 setscrew into a tap in MK-01, which `fab/parts.py` doesn't have yet). |

Placement (`STEPFIX` in `mon_parts.py`): aimed 5.3 into the dump's mouth, from 200° round (toward the box's −x front
corner, clear of the water lines on +x) and 25° up, with the photodiode 110 from the aim point. At that height a
TR75/M just reaches the clamp (68.6 needed); a steeper or longer view needs a longer post. The hood's mouth is 50
from the beam's axis. `ft_checks.py S2`: 57 parts, 0 clashes, the same 9 designed contacts, 0 beam hits.

How much light: if the dump's mouth scatters about 1 % of the beam diffusely, the diode, 0.8 mm² at 110 mm and
65° off the mouth's normal, gets about 5 µW for 50 W in the dump. At 0.2 A/W at 1070 nm that is about 1 µA: 50 µV
into 50 Ω, 1 mV into 1 kΩ. So the fixture has no ND filter, and it reads through a Thorlabs VT2 feed-through
terminator (50 Ω to 100 kΩ, in `parts.csv`) set near 1 kΩ, which with a meter of RG-58 (about 100 pF) still gives
about 1.6 MHz: enough for a fiber laser's rise of tens of µs. The 1 % is a guess, so the first run sets the load. The
BNC cable leaves the box along the dump's water lines; it is not drawn.

## What `verify.py` found

Run `python3 fetch.py`, then `PYTHONPATH=. python3 -P verify.py`. It compares each builder's extents and volume with the
maker's STEP. The table is in `out/verify.json`; see the PR for the numbers of this run.
