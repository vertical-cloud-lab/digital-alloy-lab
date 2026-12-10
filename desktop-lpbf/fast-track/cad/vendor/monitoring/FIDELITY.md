# Monitoring parts: how faithful each one is (issue 353)

Every part of the monitoring subsystem in the FT-1 model, with the source it was drawn from. `mon_parts.py` holds the
builders (our own code, from the makers' numbers) and its `SOURCES` table; `fetch.py` and `sources.csv` fetch the makers'
files (82, with sha256) into `/tmp/ft-vcad/monitoring/`; `verify.py` compares the builders with the makers' STEP files
(`out/verify.json`). No maker grants redistribution of its CAD, so none of those files is in the repo.

**Grades:**
- **A**: the maker's STEP, measured.
- **B**: the maker's dimensioned drawing.
- **C**: the maker's photo or catalogue figures, scaled from a known dimension, both named below.
- **D**: an envelope.

**Ours** marks parts we design, drawn as designed. Every part was read on 2026-12-10 unless the row says otherwise.
Thorlabs' pages are `https://www.thorlabs.com/item/<part>`, with "/" written as "_"; the STEP files are on
`media.thorlabs.com` (URLs in `sources.csv`).

## MON1, the layer camera

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Raspberry Pi HQ Camera, CS mount (SC1220) | B | [RP-008200 mechanical drawing](https://pip-assets.raspberrypi.com/categories/659-raspberry-pi-high-quality-camera/documents/RP-008200-DS-1-hq-camera-cs-mechanical-drawing.pdf) | GBR | 38 × 38 × 1.4 board, 4 × Ø2.5 holes on 30, back-focus ring Ø36 with the CS thread, Ø30.75 mount, connector, lock-screw block, tripod mount. The tripod hole's depth is estimated from RP-008199's photo. |
| Computar M0814-MP2, 8 mm f/1.4 (FT-1T3) | B | [M0814-MP2 spec.pdf](https://computarganz.s3.amazonaws.com/Computar+Active+Resources/M0814-MP2+spec.pdf), its dimension drawing | not stated | Ø33.5 × 28.2 to the flange (five segments), the C thread with its 0.6 lip, the M30.5 × 0.5 filter thread, the Ø21.5 front aperture, two lock screws |
| Raspberry Pi 16 mm lens (SC0123; FT-0, the Ø40 and Ø25 beds) | C | sellers' figures (Ø39 × 50, 37 mm filter thread); the rings are placed from Raspberry Pi's product photo on [its product page](https://www.raspberrypi.com/products/raspberry-pi-high-quality-camera/), scaled from the Ø39 body | not stated | four segments, the filter thread, two lock screws. **Resume:** draw it from a maker's drawing if one is published. |
| Computar M2514-MP2, 25 mm (FT-1V) | C | [Computar's catalogue figures](https://www.computar.com/products/m2514-mp2) (Ø34, M27 × 0.5 filter); the rings are split as on the M0814-MP2's drawing (same MP2 family) | not stated | five segments. **Resume:** its spec PDF on Computar's S3, as for the M0814-MP2. |
| Thorlabs FESH1000, in the camera port | A | STEP 23334-e0w | USA | Ø25.0 × 3.5 ring, Ø21.1 clear aperture (verify.py) |
| Thorlabs SM1RR, holding it | A | STEP 0082-e0w | USA | Ø26.29 × 2.03, Ø22.9 bore |
| **MK-19b** camera port block (new; replaces MK-19's flat ring at the camera port) | ours | `mk19b_port_block` | made | Ø50 × 6 flange, a Ø30.5 boss (an SM1 lens tube's wall) bored Ø23 along the port's axis, a Ø25.6 × 4.1 seat for the window and cover slide, an SM1 thread 5.6 long for the FESH1000 and SM1RR, an AS568-028 face groove, 4 × M3 at r 21.5 on MK-13's taps. Two pieces: 36.6° for the box door (bored for the FT-1T3 view; the Ø40 views look 2.5° off its axis), 24.1° for the cube. The boss is kept that slim and short for the beam tube's −x half-shell (`out/tube_path.json`). |
| Port window Ø25.4 × 3 fused silica, 1.0 cover slide | B | fab/parts.py MK-19 (stock sizes) | – | in MK-19b's seat |
| MK-20c Scheimpflug wedge | ours | fab/parts.py `mk20_parts` | made | Ø38, female C thread on the lens side, male CS thread on the camera side, the camera face at the Scheimpflug angle |
| MK-20a post foot | ours | fab/parts.py `mk20_parts` | made | Ø30 × 6, M6 tap, bonded to the door |
| Thorlabs TR30/M and TR50/M posts (the arm and the post) | A | STEPs 0342-e0w, 0331-e0w (TR20/40/75/M the same family) | USA | Ø12.7, M6 tap 10.5 deep, M4 stud 5 out |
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
| Thorlabs PDA36A2, with its SM1 adapter | A | STEP and drawing ttn135069-e0w | USA | the 22.48 is the housing (49.8 × 59.3, front edges rounded) behind an SM1-threaded boss Ø26 × 2.1 with the SM05 inside; the die 0.8 behind the boss's face (drawing), 3.6 square; BNC and power jack 13.1 behind the boss, the gain switch on the side (the STEP's finite solids: 36 of its 158 are degenerate). The included SM1 adapter (Ø30.5, internally threaded, 7.4 from the housing's face) is drawn from the drawing's dashed outline. The first draw put a 4 mm male stub in front of the full 22.48, which isn't a real part. |

## MON5, MON8 and the LED drivers

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| MISTRAS R15I-AST AE sensor | B | [product sheet](https://pdf.directindustry.com/pdf/physical-acoustics/r15i-ast/27111-396911.html): 1.13 in. × 1.23 in., side BNC | USA (the PXR15 low option ships from China) | Ø28.7 × 31.2, the BNC to −y |
| AE hold-down (MK-15d), 0.080 in. 5052 bridge with a nylon M4 | ours | `ae_hold_down`, fab `mk15_ae_hold_down` | made | a tab on MK-15's AE face above the sensor (one M3 into a new tap), a leg out 0.5 under the block's top face, a leg down over the sensor's back. The first L lay on the block's top face, which comes within 3 mm of the rod gland plate at the top of the stroke, and left 1.0. |
| AE cable | D | – | – | a Ø4 polyline to the decoupler. Cables are routed by hand, so it stays an envelope. |
| PicoScope 4824A | C | Pico's [specifications page](https://www.picotech.com/oscilloscope/4000/picoscope-4000-specifications) (190 × 170 × 40) and Pico's photo `4000-series-stack.jpg`, scaled from the 190 mm width | GBR | bumpers, recessed front panel, eight BNCs on 18.5 mm pitch. **Resume:** a dimensioned drawing, if Pico publishes one. |

## MON6, the thermocouples (not redrawn)

| Part | Grade | Why | Resume |
|---|---|---|---|
| 1/16 in. sheathed type K probes (plate, block, box air) | B | the sheath is Ø1.59 by its size; its length is ours | – |
| Self-adhesive surface patches (beam tube, window ring) | D | omega.com and McMaster block the runner (2026-11-28 and again for this issue), and no other maker of these patches was chosen | a local session: Omega's SA1-K drawing, then replace the 12 × 2 × 10 boxes in `ft_model` (shared file, MON6) |
| Box-air probe's compression fitting | D | as above | the chosen fitting's drawing (a 1/16 in. tube to 1/8 NPT bored-through male connector, e.g. Swagelok's) |

## MON10, the closed-loop box (option, new)

| Part | Grade | Source | Origin | Drawn as |
|---|---|---|---|---|
| Red Pitaya STEMlab 125-14 Gen 2 | A | [3D_STEM_125-14-Gen2.zip](https://downloads.redpitaya.com/doc/3D_models/3D_STEM_125-14-Gen2.zip), measured | SVN | 96.1 × 60 × 1.57 PCB, heat sink and push pins, RJ45, USB-C, E1/E2, four edge-launch SMAs 9.1 past the end (107.4 overall), 4 holes on 84 × 54 |
| Hammond 1590E | B | [1590E.pdf](https://www.hammfg.com/files/parts/pdf/1590E.pdf) | not stated | 188 × 120 at the lid, the draft to 183.4 × 115.4, 82 high with the 4 mm lid, inside 177.7 × 109.7 × 77 |
| Finder 40.52 relay, 24 V DC coil | B | [S40EN.pdf](https://cdn.findernet.com/app/uploads/S40EN.pdf) p. 3 | ITA | 29 × 12.4 × 15.7 on our board (a DIN socket plus relay stands 79, over the box's 77) |
| Front-end board | ours | `front_end_board` | made | 58 × 100: output stage, buffers, clamp trimmer, watchdog, the relay, an 8-way pluggable terminal block |
| Key switch (22 mm), 3 BNC bulkheads, 2 DA-15 | D | not chosen yet; typical sizes (22.3 mm hole, Ø30 bezel; 3/8-32 BNC; DA-15 flange 39 × 12.6) | – | **Resume:** choose the parts with the board's design, then draw them from their drawings |

## What `verify.py` found

Run `python3 fetch.py`, then `PYTHONPATH=. python3 -P verify.py`. It compares each builder's extents and volume with the
maker's STEP. The table is in `out/verify.json`; see the PR for the numbers of this run.
