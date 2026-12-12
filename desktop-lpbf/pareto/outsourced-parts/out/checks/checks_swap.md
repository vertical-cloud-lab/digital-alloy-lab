# ft_checks with the simplified pieces swapped in (issue 391)

What changes in the assembled machine. Eleven of the 12 simplified pieces leave BYU with the geometry they were drawn with: the holes, slits and notches taken off the vendor's job come back by hand at BYU (simplified.json, "byu"), and an eased tolerance moves no nominal surface. The one shape that changes is the Ø40 substrate disc, MK-05-S: Ø39.60 instead of Ø39.80 in the Ø40.00 bore. So the checks run with every MK-05 part in ft_model cut down to Ø39.60 about its own axis (holes kept), for the states that carry the Ø40 bed.

| state | parts | MK-05 parts swapped | clashes | designed contacts | beam hits | nearest to the beam | as drawn (r3): clashes, beam hits |
|---|---|---|---|---|---|---|---|
| FT-0 | 457 | 1 | 0 | 107 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |
| FT-1 | 551 | 0 | 0 | 137 | 0 | Substrate 112 x 51 x 6 (MK-26) 0.0; Well block 136 x 91 x 40, 112.2 x 51.2 R 2.76 | 0, 0 |
| FT-1 (bed d40) | 544 | 1 | 0 | 134 | 0 | Well block, Ø40.00 bore (MK-03) 0.0; Substrate disc Ø39.8 x 6 (MK-05) 0.0 | 0, 0 |

## MK-09g cut from 3/8 in. plate (OSH Cut): the two trapezoid gussets 9.525 thick instead of 8.0

| state | parts | gussets thickened | clashes | designed contacts | beam hits | contacts with a gusset |
|---|---|---|---|---|---|---|
| S1 | 151 | 2 | 0 | 22 | 0 | 0 |
| S2 | 241 | 2 | 0 | 50 | 0 | 0 |
| FT-0 | 457 | 2 | 0 | 107 | 0 | 0 |
| FT-1 | 551 | 2 | 0 | 137 | 0 | 0 |

## MK-15d as quoted at OSH Cut: bent 0.080 in. sheet on the model's mold lines

| state | parts | clashes | designed contacts | beam hits | quoted part outside the model's |
|---|---|---|---|---|---|
| FT-1 | 551 | 0 | 137 | 0 | 25.71 mm3 of 1539.0 |
| FT-1V | 573 | 0 | 165 | 0 | 25.71 mm3 of 1539.0 |

## The cube's flat pieces (oshcut_cube.py) with the bent MK-08e, FT-1V

| state | parts | clashes | designed contacts | beam hits | swapped: volume outside the model's |
|---|---|---|---|---|---|
| FT-1V | 573 | 0 | 166 | 0 | Carriage bracket and arm (MK-08): 1275.3 mm3 of 28107.3; Stage shield (MK-12): 85.5 mm3 of 10751.4 |

The bracket and arm swept over the X-LSM100B's travel (x -45.8 to 55.8, 13 positions): 0 clashes with the flat pieces, 0 as drawn. Smallest gaps:

| static part | flat pieces: gap (mm) | at x | as drawn: gap (mm) | at x |
|---|---:|---:|---:|---:|
| Stage shield (MK-12) | 1.65 | -45.8 | 1.35 | -45.8 |
| Zaber X-LSM100B-E03 recoater stage | 4.01 | -45.8 | 4.01 | -45.8 |
| FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6) | 9.77 | 47.3 | 9.77 | 47.3 |
| Exhaust collector's +x outlet boss, FT-1V (MK-11b for the cube: its ou | 11.5 | 13.5 | 11.5 | 13.5 |
| Exhaust hose to the HEPA: 3/8 in. x 0.035 304 from MK-11b's end boss t | 13.74 | 21.9 | 13.74 | 21.9 |
| Well-block heaters: leads (KT-CP0013, 215 mm: Ø3.08 sleeve over the fi | 14.68 | -45.8 | 14.36 | -45.8 |

## Sight lines: what share of the plate the layer camera sees and each light reaches (`s-g`, `s-c`)

ft_checks.py's `sight_lines` (from its tail), run in one process as drawn and then swapped. `s-g`: FT-0 and FT-1 with the two MK-09g gussets 11.050 thick (1.525 on both faces: the cut plate drilled toward either face) and MK-15d as quoted. `s-c`: FT-1V with the cube's flat pieces and the bent MK-08e. The substrate is left out of the scene in ft_checks itself, so MK-05-S can't change these.

| state | hopper | seen by | as drawn (%) | swapped (%) |
|---|---|---|---:|---:|
| FT-0 | hopper at the right park (hx 37.5) | camera sees | 100.0 | 100.0 |
| FT-0 | hopper at the right park (hx 37.5) | MON2 lights | 100.0 | 100.0 |
| FT-0 | hopper at the right park (hx 37.5) | MON3 lights | 90.8 | 90.8 |
| FT-0 | hopper at the left park (hx -33.6) | camera sees | 100.0 | 100.0 |
| FT-0 | hopper at the left park (hx -33.6) | MON2 lights | 100.0 | 100.0 |
| FT-0 | hopper at the left park (hx -33.6) | MON3 lights | 90.8 | 90.8 |
| FT-1 | hopper at the right park (hx 76.5) | camera sees | 99.5 | 99.5 |
| FT-1 | hopper at the right park (hx 76.5) | MON2 lights | 100.0 | 100.0 |
| FT-1 | hopper at the right park (hx 76.5) | MON3 lights | 66.7 | 66.7 |
| FT-1V | hopper at the right park (hx 37.5) | camera sees | 100.0 | 100.0 |
| FT-1V | hopper at the right park (hx 37.5) | MON2 lights | 100.0 | 100.0 |
| FT-1V | hopper at the right park (hx 37.5) | MON3 lights | 90.8 | 90.8 |
| FT-1V | hopper at the left park (hx -33.6) | camera sees | 82.6 | 82.6 |
| FT-1V | hopper at the left park (hx -33.6) | MON2 lights | 0.0 | 0.0 |
| FT-1V | hopper at the left park (hx -33.6) | MON3 lights | 90.8 | 90.8 |

## FT-1V's key gaps with every swap (`r-key`)

FT-1V with MK-05-S, MK-15d as quoted and the cube's flat pieces with the bent MK-08e: every recoater part against the bent MK-12b, MK-15d and the substrate with the hopper at the stage's travel ends and the sweep's second position, then MK-15d and the substrate against every static part at the piston stroke's ends (exact booleans and distances). As drawn, ft_checks' own recoater sweep (checks.json r3) puts the vibration motor cable's rolling loop 0.19 mm from the machined shield at x -45.8. The names are the model's; the shapes are the swapped ones (the substrate is MK-05-S, Ø39.60).

| sweep | at | mover | part | common volume (mm3) | gap (mm) |
|---|---|---|---|---:|---:|
| recoater | hx=-45.8 | Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0. | Stage shield (MK-12) | 0.0 | 0.19 |
| recoater | hx=-37.3 | Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0. | Stage shield (MK-12) | 0.0 | 0.19 |
| recoater | hx=55.8 | Vibration motor cable, Kabeltronik PURtronic Highflex 2 x 0. | Stage shield (MK-12) | 0.0 | 0.19 |
| recoater | hx=-45.8 | Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 0.0 | 1.65 |
| recoater | hx=-37.3 | Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 0.0 | 1.65 |
| recoater | hx=55.8 | Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 0.0 | 1.65 |
| piston | pz=-15 | Substrate disc Ø39.8 x 6 (MK-05) | Well block, Ø40.00 bore (MK-03) | 0.0 | 0.2 |
| piston | pz=+5 | Substrate disc Ø39.8 x 6 (MK-05) | Well block, Ø40.00 bore (MK-03) | 0.0 | 0.2 |
| piston | pz=+5 | Substrate disc Ø39.8 x 6 (MK-05) | Cord clamp (MK-08) | 0.0 | 3.7 |
| piston | pz=-15 | Substrate disc Ø39.8 x 6 (MK-05) | Well-block heaters, 4 x Ø6 x 20, 50 W | 0.0 | 3.95 |
| piston | pz=+5 | Substrate disc Ø39.8 x 6 (MK-05) | Silicone-cord blade, 3 mm, 46 long | 0.0 | 4.2 |
| piston | pz=+5 | AE sensor hold-down, 2 mm 6061 L, nylon M4 (MON5) | Rod gland plate, 2 O-rings (MK-07) | 0.0 | 5.26 |

Nearest parts to each trapezoid gusset that it doesn't bolt to (`g-near`, exact distances; the same in S1, S2, FT-0 and FT-1). "Cut, one side" keeps the drawn face next to the nearest part where it is and puts all 1.525 mm on the other face, with the M5 edge holes drilled 4.0 mm from the kept face instead of on the plate's mid-plane:

| gusset at y | nearest part | drawn, 8.0 thick | cut, centered | cut, one side | grown toward |
|---|---|---:|---:|---:|---|
| -100.6 | Flange-to-beam angle brackets (MK-09) | 1.25 | 0.49 | 1.25 | +y |
| -100.6 | hurrySCAN input plate (Ø48.7 port, facing up) | 2.00 | 2.00 | 2.00 | +y |
| -15.0 | Keep-out: the head's mating plugs and its Ø6 tubes (the cabl | 1.62 | 0.86 | 1.62 | -y |
| -15.0 | +-15 V plug at the head (DB-9) [plug] | 2.42 | 1.66 | 2.42 | -y |
