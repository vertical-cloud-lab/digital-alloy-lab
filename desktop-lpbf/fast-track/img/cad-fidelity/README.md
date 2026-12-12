# CAD fidelity review (#407, 2026-12-12)

Issue #407 asked three things. What is the big black box on top at 1:10 of the fast-track video, version 3? Is it a
high-fidelity model? Which placeholder or low-fidelity parts are still in FT-0, FT-1, FT-1T3 and FT-1V? The fixes are
in PR #415, and the images here are its before-and-after stills.

## The box at 1:10

It is the **SCANLAB hurrySCAN 25 scan head** (SN 28805, `parts.csv` L3), with the **LINOS F-Theta-Ronar f = 254 mm**
lens (4401-288-000-20, L4) under it. The head hangs by its entrance face from MK-09's flange plate, between the gantry
cross-beams, with the lens pointing down at the deck. Its outline and holes were already grade B, drawn from SCANLAB's
dimensioned data sheets, because SCANLAB publishes no CAD for it. But the model was one near-black solid. The unit
itself has bare aluminum plates under a satin stainless cover; only the lens is black. Both are now drawn as built.

| Image | What it shows |
|---|---|
| [`video-v3-1m10-marked.jpg`](video-v3-1m10-marked.jpg) | Chapter 1, frame 789 (t = 26.3 s, the video's 1:10), re-rendered from the plan, with the head outlined |
| [`video-v3-1m10-before-after.jpg`](video-v3-1m10-before-after.jpg) | The same camera, before and after the head and lens fixes |
| [`hs25-before-after-above.jpg`](hs25-before-after-above.jpg), [`hs25-before-after-side.jpg`](hs25-before-after-side.jpg) | The head and lens close up |
| [`cabinet-before-after.jpg`](cabinet-before-after.jpg) | The control cabinet (Saginaw SCE-24H2408LP), redrawn from Saginaw's STEP |
| [`fold-cube-before-after.jpg`](fold-cube-before-after.jpg) | MON4's fold cube, the Thorlabs CCM1-P01 drawn from its STEP, with the photodiode branch now seated on it |

## What is still a placeholder or low fidelity

The grades are as in [`../../cad/out/grades.md`](../../cad/out/grades.md): **A** the maker's CAD, **B** a dimensioned
drawing or data sheet, **C** scaled from photos, **D** an envelope. Sizes are the model's, in mm. "§3.10a" is the
README's [measure-on-arrival list](../../README.md#310a-measure-on-arrival-364). Largest first:

| Part | Size | In | How it's modeled | Where better CAD would come from |
|---|---|---|---|---|
| Justrite 35306 two-cylinder process stand (G2) | 1829 × 705 × 267 | all four | B envelope (Justrite's table) and, since #407, its four Ø0.406 in. anchor holes (the maker's spec as Cal Pac Lab lists it; they were Ø13, guessed); C members, fitted to the brochure photo (IoU 0.87) | Justrite publishes no CAD, and its site returns 403 to the runner. The distributors' pages (Global Industrial, Cal Pac Lab) give only the envelope, 11 ga, about 60 lb and the anchor holes. Measure on arrival (§3.10a). |
| IPG YLR-400-SM-EOS chassis (L1) | 691 × 483 × 266 | all four | B cabinet (IPG's YLR cabinet table); C front and rear features, from the eBay listing's photos | IPG publishes no CAD. Measure the rear plugs and front features on arrival (§3.10a). |
| Process fiber (L1) | Ø5.7, a 910 × 661 × 272 route | all four | B bend radius (IPG's user guide); C cable diameter, measured off a photo | Measure the cable (not on §3.10a) |
| Fiber supports' cushioned loop clamps (L12) | 5 × 1/4 in. | all four | C, after AS21919's form | MS21919's dimension sheet for the size, or the chosen clamp maker's drawing |
| Dell Pro Tower QCT1250 (C1) | 324 × 293 × 154 | all four | B envelope and slots (Dell's manual); C rear and front features (Dell's orthographic renders) | Dell publishes no CAD. Measure (§3.10a). |
| McMaster 4396K21 vacuum pump, probably a JB DV-85N (E3) | 368 × 143 × 305 | FT-1V | C: McMaster's overall size, the rest fitted to its product image | No CAD from McMaster for it, and none found from JB Industries. Measure on arrival (not on §3.10a). |
| Harris 9103310 header, 2 × 9103361 pigtails, 9103308 bracket (G2b) | header 352 × 30 × 27, valves 296 × 127 × 57 | FT-1, FT-1T3 | B pitch, pipe, outlet and pigtails (Harris catalog); C valves and bracket | Harris publishes no CAD. Measure (§3.10a). |
| Harris 25GX-145-580 regulator (G1b) | 197 × 187 × 175 | FT-1, FT-1T3 | C: the catalog's gauges, a reseller's sizes, the layout from photos | Measure the delivered unit (§3.10a) |
| PicoScope 4824A (MON8) | 190 × 170 × 39 | all four | C: scaled from Pico's undimensioned user-guide drawing and photos | Pico publishes no CAD or dimensioned drawing for the 4000A series. Measure (§3.10a). |
| SCANLAB RTC4 PCIe board (L5b) | 161 × 111 | all four | B card, edge, bracket and connectors; C the connectors' positions | SCANLAB publishes no RTC4 CAD. Measure the used card (§3.10a). |
| hurrySCAN input stack: turret, mirror block, mirror mount, input plate (L3) | mirror block 104 × 86 × 83, plate 152 × 81 | all four | B interfaces; C bodies, fitted to the listing photos (±0.5 to ±1.4) | No public drawing. Measure the unit (not on §3.10a). |
| Collimator on the process fiber (L1) | Ø27 × 108 | all four | C: IPG's user guide gives the shape only; the diameter is measured off a photo | Measure on arrival, before MK-22b's bore is cut (§3.10a) |
| Harris adapter: 9005708 union bushing, 1/2 NPT coupling, 9005700 valve, as one envelope (G2b) | Ø32 × 55 | FT-1, FT-1T3 | D | Harris publishes no lengths; Airgas lists the 9005708 at 2-3/16 in. Measure on arrival, then turn the 25GX 90° onto the valve's side outlet and re-lay the 7915A3 hose (§3.10a). |
| Alpha Omega PMP-24 sample pump (G5 option) | 100 × 60 × 80 | not placed | D | AOI's outline drawing, or measure (§3.10a) |
| Type K extension cables, Labfacility XS-752-D (C7) | Ø4, 2 runs | all four | C: drawn at the largest diameter the gland takes | Labfacility's data sheet (Farnell's copy, "TC Cable 36", read 2026-12-12) gives the 7/0.2 conductors (0.219 mm²) but no outside diameter, so measure one (not on §3.10a) |
| KT-CP0013 cartridge leads (H1) | Ø3.08 sleeve, Ø1.86 braid, 215 long | all four | B length; C diameters, scaled off the listing photo | Calipers (§3.10a) |
| hurrySCAN labels: type plate, SCANcheck sticker, socket names (L3) | stickers | all four | C, from the listing photos | Stays C: there's no drawing of a label |
| **Beam-tube interlock switch S5, Omron D4NS-2CF** | 24 × 20 × 18 box; the real switch is 31 × 30.6 × 96 | all four | **Envelope, est.** | A grade-B model exists (`lo_parts.d4ns_2cf`, from Omron's data sheet), but where it goes is a design choice (below) |
| Laser control plug at the laser, DB-25 (L7) | 54 × 54 × 15 | all four | B plug; the socket's position est. | Map the EOS unit's rear sockets on arrival (§3.10a, "rear plugs") |
| Laser INTERLOCK plug, DB-9 (S1) | 48 × 32 × 15 | all four | Its type and position est. | As above |
| Photodiode branch standoffs (MK-22a) | 2 × Ø6 × 17 | all four | Est., our made part | Our design: settle it in `fab/parts.py` |

The parts named "class" are not low fidelity. Their geometry is one maker's (A or B), but the supplier is not chosen
yet: the argon cylinders' valve (Sherwood GSV58061 class, B; the gas supplier fits its own valve) and FT-1V's KF25
nipple, elbow, feedthroughs and flare adapter (A or B).

## Not changed here

- **The beam-tube interlock switch (S5).** It is the one plain placeholder box left in all four models. The real
  D4NS-2CF is 96 tall, against the envelope's 18. In FT-1V, the short center section is 31.4 tall, and the window
  flange and camera port crowd it. The center section's two half-shells slide apart (±x in the box states, ±y in the
  cube), so a key on one half-shell does not see the other one removed. The envelope also already stands in the path
  of a screwdriver for the box latch at x 92 ([`ef-checks.md`](../../cad/out/ef-checks.md)). Which half carries the
  key, whether there are two switches, and where a 96 mm body goes clear of the latch all need a person.
- **`parts.csv`'s MON4 line has no cage cube.** It lists the rest of the photodiode branch but not the CCM1-P01 the
  branch now turns up through, and it still cuts the rods to 45. On the cube they are 41.
- **`fab/parts.py`'s MK-22a still sits on the mirror block.** Its position note reads "the face on the mirror
  block", as before #363's merge. The merge stood the plate 17 mm off the block on two Ø6 × 17 M4 standoffs, which
  neither `fab/parts.py` nor `parts.csv` lists. Nothing yet says how the cube is fixed to the plate's −x face: no
  screws or rods are drawn between them.
- **Video v3's build order.** The head and lens go in at 18.9 s of chapter 1, before the MK-09 flange plate that holds
  them (21.3 s). This is left for video v4 (#363).
