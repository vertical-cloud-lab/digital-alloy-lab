# Checks on the fast-track model (`ft_checks.py`)

Generated from `ft_model.py` with the gantry `P['gantry'] = "four_post_braced_front_g3"` (the g3 frame: the head's far face held from both cross-beams, the default since round 3, 2026-11-28).
The stages are drawn from Zaber's and Thorlabs' STEP files, the head and lens from their makers' drawings
(`ft_vendor.py`, `out/vendor-verify.json`), the box, the cube, the T-slot frame and the interlocks from their
makers' STEP files and drawings (`vendor/enclosure-frame/`, its `FIDELITY.md`); other bought parts are
envelopes (sizes marked in `ft_model.P`). A clash with an envelope means 'check the maker's drawing'.

## 1. Interference and the beam, by state

| State | Parts | Clashes | Designed contacts | Beam envelope hits | Nearest parts to the beam (mm) |
|---|---:|---:|---:|---:|---|
| S1 | 38 | 0 | 8 | 0 | - |
| S2 | 70 | 0 | 19 | 0 | Water-cooled beam dump, 1 kW 2.7, Beam-tube lens collar, clamped on the lens 16.62, Beam tube centre section, split, long 20.88, Cover-slide holder, Ø92 opening 21.76 |
| FT-0 | 105 | 0 | 21 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, FT-0 spreader bar, 48 mm, ground edge, parked 5.9, Heater plate Ø39.8 x 24 6.0 |
| FT-1 | 134 | 0 | 21 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1V | 127 | 0 | 26 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (Thorlabs piston) | 133 | 0 | 21 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1 (bed d40) | 126 | 0 | 22 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (bed d25) | 128 | 0 | 22 | 0 | Well block, Ø40.00 bore 0.0, Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 0.0, Substrate disc Ø24.8 x 6 0.0, Cord clamp 3.49 |

Designed contacts (FT-1):

| a | b | volume_mm3 | why |
|---|---|---|---|
| Bench top | Front-post foot screws: M12 flat heads, M6 button heads, #10 wood screws | 1120.1 | #10 wood screws into the bench |
| Gantry uprights | Front-post foot screws: M12 flat heads, M6 button heads, #10 wood screws | 1185.4 | M12 into the post's end tap |
| Gantry braces: a diagonal per side, two knee braces at the back | Brace pivot screws: M8 x 25 SHCS into the braces' end taps (8), M6 SHCS into the faces' T-nuts (8) | 1104.1 | M8 into the braces' end taps (80/20 30-7059) |
| Brace pivot screws: M8 x 25 SHCS into the braces' end taps (8), M6 SHCS into the faces' T-nuts (8) | Brace pivot T-nuts: 13129 in the 45 posts (6), 13117 in the back beam (2) | 1187.5 | screws threaded into the T-nuts |
| Front knee brace screws: M8 x 16 SHCS and 8.51 mm washers (4) | Front knee brace T-nuts: 13049 in the posts (2), 13025 in the beam (2) | 1137.2 | screws threaded into the T-nuts |
| Bracket screws, M6 button heads: x 12 (42), x 16 into the 45 posts (10) | Drop-in T-nuts, 80/20 13117 (42) and 13129 in the 45 posts (10) | 8370.3 | screws threaded into the T-nuts |
| Scan-head flange plate (MK-09) | Head-plate top flange on both cross-beams (MK-09) | 43084.8 | top flange welded to the flange plate |
| Fibre bend restrictor | Process fibre | 563.1 | fibre in its bend restrictor |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Poured-in-place door gasket | 4704.6 | the bead pressed on the collar's rolled edge, as Saginaw's STEP has it |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Concealed hinges SCE-3918SS (2) | 553.9 | hinge on the body |
| Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body) | Concealed hinges' screws (4) | 394.6 | hinge on the body |
| Box door (the lid): window bore, camera port | Concealed hinges SCE-3918SS (2) | 2979.2 | hinge on the door |
| Quarter-turn latches SCE-DLSBB (2, moved to the door's corners): bezel, insert, nut, spring | Quarter-turn latch cams (2, under the flange) | 2747.8 | the cam on the latch's shaft |
| Concealed hinges SCE-3918SS (2) | Concealed hinges' L-pins (2) | 989.5 | L-pins and screws in the hinges |
| Concealed hinges SCE-3918SS (2) | Concealed hinges' screws (4) | 1537.8 | L-pins and screws in the hinges |
| Panel studs: 3/8-16 collar studs, the front 2 (the back 2 cut off flush: under the stage's ends) | Stud nuts, 3/8-16 (2) | 1.3 | nut on the stud |
| Window retaining flange (MK-02) | Window-stack screws, M3 x 12 flat head, flush (8) | 205.6 | screws |
| Rod gland plate, 2 O-rings (MK-07) | Gland screws M5 x 25 with bonded seals (4) | 1134.9 | screws |
| IP68 cable glands M16 (2, back wall) | Recoater M8 data and power cable | 230.6 | cable through the gland |
| Lid interlock: Omron D4NS-2CF safety switch (S5), top-entry key, on the box's latch-side wall | Lid interlock key: Omron D4DS-K1 on its L-bracket on the door (S5) | 162.5 | the key in its switch's head |
| Fan strip screws: M6 x 16 button heads into 13129 T-nuts (2), M4 x 30 pan heads through the fan (2) | Fan strip T-nuts: 13129 in the post's slot (2) | 339.3 | screws threaded into the T-nuts |

**Apertures round the scanned beam** (lens axis at (0, -30); envelope = chief rays from the mirrors, est. 392.9 mm above the bed, to the field, plus the beam's own half-width; the field is the T3 plate's three blanks (104 x 45 mm at (0, 8.5)) in the box states and the Ø40 in the cube and for the Ø40 swapped into FT-1; the last column takes the worst of the CAD's pivot and the process worker's 296-439 mm):

| state | element | height_above_bed_mm | opening_r_mm | need_r_mm | margin_mm | margin_over_pivot_range_mm |
|---|---|---|---|---|---|---|
| S2 | door bore (Ø94) | 163.8 | 47.0 | 20.99 | 26.01 | 24.65 |
| S2 | inner clamp ring (Ø90) | 157.8 | 45.0 | 20.72 | 24.28 | 22.97 |
| S2 | window ring ledge (Ø90) | 167.7 | 45.0 | 21.17 | 23.83 | 22.44 |
| S2 | window clear aperture (Ø90) | 172.7 | 45.0 | 21.39 | 23.61 | 22.17 |
| S2 | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 17.91 | 26.09 | 24.64 |
| S2 | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 18.18 | 25.82 | 24.32 |
| S2 | cover slide holder (Ø92) | 125.5 | 46.0 | 22.76 | 23.24 | 22.19 |
| S2 | cover slide holder top (Ø92) | 157.8 | 46.0 | 24.22 | 21.78 | 20.47 |
| S2 | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 18.32 | 25.68 | 24.16 |
| S2 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.96 | 17.04 | 14.67 |
| S2 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.09 | 16.91 | 14.5 |
| FT-1 | door bore (Ø94) | 163.8 | 47.0 | 36.82 | 10.18 | 7.86 |
| FT-1 | inner clamp ring (Ø90) | 157.8 | 45.0 | 37.32 | 7.68 | 4.98 |
| FT-1 | window ring ledge (Ø90) | 167.7 | 45.0 | 36.49 | 8.51 | 6.43 |
| FT-1 | window clear aperture (Ø90) | 172.7 | 45.0 | 36.21 | 8.79 | 6.92 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 36.14 | 7.86 | 4.47 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 35.13 | 8.87 | 5.37 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 46.0 | 41.45 | 4.55 | 2.77 |
| FT-1 | cover slide holder top (Ø92) | 157.8 | 46.0 | 38.89 | 7.11 | 5.49 |
| FT-1 | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 34.64 | 9.36 | 5.82 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 26.93 | 13.07 | 10.97 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 26.81 | 13.19 | 11.13 |
| FT-1 (bed d40) | door bore (Ø94) | 163.8 | 47.0 | 20.99 | 26.01 | 24.65 |
| FT-1 (bed d40) | inner clamp ring (Ø90) | 157.8 | 45.0 | 20.72 | 24.28 | 22.97 |
| FT-1 (bed d40) | window ring ledge (Ø90) | 167.7 | 45.0 | 21.17 | 23.83 | 22.44 |
| FT-1 (bed d40) | window clear aperture (Ø90) | 172.7 | 45.0 | 21.39 | 23.61 | 22.17 |
| FT-1 (bed d40) | window flange, lower face (Ø88 about the tube) | 173.2 | 44.0 | 17.91 | 26.09 | 24.64 |
| FT-1 (bed d40) | window flange, upper face (Ø88 about the tube) | 179.2 | 44.0 | 18.18 | 25.82 | 24.32 |
| FT-1 (bed d40) | cover slide holder (Ø92) | 125.5 | 46.0 | 22.76 | 23.24 | 22.19 |
| FT-1 (bed d40) | cover slide holder top (Ø92) | 157.8 | 46.0 | 24.22 | 21.78 | 20.47 |
| FT-1 (bed d40) | beam tube lower spigot (Ø88) | 182.2 | 44.0 | 18.32 | 25.68 | 24.16 |
| FT-1 (bed d40) | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.96 | 17.04 | 14.67 |
| FT-1 (bed d40) | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.09 | 16.91 | 14.5 |
| FT-1V | window ring ledge / flange (Ø44) | 244.1 | 22.0 | 14.83 | 7.17 | 3.9 |
| FT-1V | window top | 253.6 | 22.0 | 13.81 | 8.19 | 4.8 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 22.0 | 17.11 | 4.89 | 3.15 |
| FT-1V | beam tube lower spigot (Ø50) | 258.1 | 25.0 | 16.33 | 8.67 | 5.22 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 25.0 | 13.27 | 11.73 | 7.9 |

## 2. Recoater and piston travel

Hopper parks and the travel it needs (cassette frame, mm):

| case | stage | bed | beam_r_at_hopper_top_mm | left_park | right_park | travel_needed_mm | stage_travel_mm | travel_range | spare_left_mm | spare_right_mm |
|---|---|---|---|---|---|---|---|---|---|---|
| FT-1 | X-LSM150B-E03 | t3 | None | -64.0 | 76.5 | 140.5 | 152.4 | [-70.0, 82.5] | 6.0 | 6.0 |
| FT-1 (bed d40) | X-LSM150B-E03 | d40 | 18.6 | -31.6 | 35.6 | 67.2 | 152.4 | [-70.0, 82.5] | 38.3 | 46.8 |
| FT-1V | X-LSM100B-E03 | d40 | 18.6 | -31.6 | 35.6 | 67.2 | 101.6 | [-45.8, 55.8] | 14.2 | 20.2 |

**FT-1**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Carriage bracket and arm (MK-28) | Stage shield (MK-12) | 2.0 | -70.0 |
| Carriage bracket and arm (MK-28) | Well-block heater and TC leads (T3) | 2.05 | -70.0 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -70.0 |
| Cord clamp (MK-28) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 3.0 | -44.5 |
| Silicone-cord blade, 3 mm, 57 long | Dowel pins Ø4 x 8, heater plate to substrate (2) | 3.0 | -31.9 |
| Cord clamp (MK-28) | Substrate 112 x 51 x 6 (MK-26) | 3.0 | -31.9 |

**FT-1 (bed d40)**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 2.0 | -70.0 |
| Carriage bracket and arm (MK-08) | Well-block heater and TC leads | 2.05 | -70.0 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -70.0 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 3.0 | -19.1 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 3.0 | -6.5 |
| X-LSM carriage | Deck plate, 306 x 245 (MK-01) | 3.77 | -70.0 |

**FT-1 (bed d25)**: the X-LSM150B-E03's hopper swept over its 152.4 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Silicone-cord blade, 3 mm, 46 long | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) | 0.0 | -6.5 |
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 2.0 | -70.0 |
| Hopper, 20 x 46, ~30 cm3 (MK-08) | Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29) | 2.0 | -19.1 |
| Carriage bracket and arm (MK-08) | Well-block heater and TC leads | 2.05 | -70.0 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -70.0 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 3.0 | -19.1 |

**FT-1V**: the X-LSM100B-E03's hopper swept over its 101.6 mm (exact booleans, 13 positions), 0 clashes. Smallest gaps:

| mover | part | min_gap_mm | at_hx |
|---|---|---|---|
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 2.0 | -45.8 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -45.8 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 3.0 | -28.9 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 3.0 | -3.5 |
| X-LSM carriage | Deck plate for the cube, 245 x 245 (MK-01) | 3.77 | -45.8 |
| Hopper, 20 x 46, ~30 cm3 (MK-08) | Slot nozzle 45 x 4 mm (MK-11) | 4.0 | -37.3 |

Piston (FT-1): rod 84.6 mm; stroke 20.0 of 20.0 mm; 1 atm on the rod = 12.8 N.

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 1 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

Piston (FT-1V): rod 97.9 mm; stroke 20.0 of 20.0 mm; 1 atm on the rod = 12.8 N.

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 0 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

Piston, Thorlabs MTS50/M-Z8 on end (FT-1):

| position | clashes | plate_bottom_above_deck_mm | block_top_below_gland_mm | rope_inside_bore |
|---|---|---|---|---|
| pz=-15 | 1 | 7.7 | 23.0 | True |
| pz=+5 | 0 | 27.7 | 3.0 | True |

## 3. Mesh sweep with python-fcl

Each moving group tessellated once (0.4 mm) and moved in fine steps against every static part's BVH mesh;
designed contacts and the cord on the block top are left out.

**FT-1, recoater**: 61 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Carriage bracket and arm (MK-28) | Stage shield (MK-12) | 2.0 | -76.2 |
| Hopper, 30 x 57, ~125 cm3 (MK-28) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 2.0 | -71.2 |
| Hopper, 30 x 57, ~125 cm3 (MK-28) | Substrate 112 x 51 x 6 (MK-26) | 2.0 | -63.7 |
| Carriage bracket and arm (MK-28) | Well-block heater and TC leads (T3) | 2.06 | -76.2 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -76.2 |
| Cord clamp (MK-28) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 3.0 | -46.2 |

**FT-1, piston**: 21 poses, 5 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Heater plate 112 x 51 x 24 (MK-25) | Overflow cup, T3 (MK-30) | 0.0 | -11.0 |
| Piston rod (MK-06) | Rod gland plate, 2 O-rings (MK-07) | 0.09 | -15.0 |
| Substrate 112 x 51 x 6 (MK-26) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 0.1 | -4.0 |
| Heater plate 112 x 51 x 24 (MK-25) | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) | 0.1 | -13.0 |
| Substrate 112 x 51 x 6 (MK-26) | Cord clamp (MK-28) | 1.5 | 3.0 |
| Substrate 112 x 51 x 6 (MK-26) | Silicone-cord blade, 3 mm, 57 long | 2.0 | 2.0 |

**FT-1V, recoater**: 41 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Carriage bracket and arm (MK-08) | Stage shield (MK-12) | 2.0 | -50.8 |
| Hopper, 20 x 46, ~30 cm3 (MK-08) | Well block, Ø40.00 bore (MK-03) | 2.0 | -45.8 |
| Hopper, 20 x 46, ~30 cm3 (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 2.0 | -25.8 |
| X-LSM carriage | Stage shield (MK-12) | 3.0 | -50.8 |
| Cord clamp (MK-08) | Well block, Ø40.00 bore (MK-03) | 3.0 | -33.3 |
| Cord clamp (MK-08) | Substrate disc Ø39.8 x 6 (MK-05) | 3.0 | -13.3 |

**FT-1V, piston**: 21 poses, 0 contacts. Nearest pairs:

| mover | part | min_dist_mm | at |
|---|---|---|---|
| Piston rod, long, for the cube (MK-06) | Rod gland plate, 2 O-rings (MK-07) | 0.09 | -15.0 |
| Substrate disc Ø39.8 x 6 (MK-05) | Well block, Ø40.00 bore (MK-03) | 0.1 | 0.0 |
| Heater plate Ø39.8 x 24 (MK-04) | Well block, Ø40.00 bore (MK-03) | 0.1 | -1.0 |
| Heater plate Ø39.8 x 24 (MK-04) | Overflow cup (MK-16) | 1.6 | -15.0 |
| Rod-end block: clamp, lead pocket, AE face (MK-15) | Rod gland plate, 2 O-rings (MK-07) | 3.0 | 5.0 |
| Rod-end block: clamp, lead pocket, AE face (MK-15) | Gland screws M5 x 25 with bonded seals (4) | 3.0 | 5.0 |

**Box door (FT-1) opened about its hinges, with the layer camera on its post** (the concealed hinges' L-pins, from Saginaw's STEP: y 188.0, z 154.6; the beam tube's centre section off): free to **21.0 deg**, the front edge then 105.9 mm up.

First contact at 22.0 deg:

| pose | mover | part |
|---|---|---|
| 22.0 | Layer camera: Pi HQ, C-mount lens, FESH1000 (MON1) | hurrySCAN 45 deg input-mirror block (goniometer; by eye from listing photos) |

**Box door (FT-1) opened about its hinges, with the camera unclipped** (the concealed hinges' L-pins, from Saginaw's STEP: y 188.0, z 154.6; the beam tube's centre section off): free to **25.0 deg**, the front edge then 124.8 mm up.

First contact at 26.0 deg:

| pose | mover | part |
|---|---|---|
| 26.0 | Box door (the lid): window bore, camera port | Beam-tube lens collar, clamped on the lens (MK-10) |

**Beam tube's centre section, the two half-shells slid straight out sideways with no lift** (python-fcl, 2 mm steps over 60 mm (a half-shell is 30 mm wide) against every fixed part; both locating spigots are inside the bore, and the window-stack screws are countersunk flush):

| state | half_shell | contacts | section_length_mm | nearest |
|---|---|---|---|---|
| FT-1 | -x half-shell | 0 | 108.9 | Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1 | +x half-shell | 0 | 108.9 | Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | -y half-shell | 0 | 31.4 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | +y half-shell | 0 | 31.4 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |

**Taking the box off the frame (FT-1 -> FT-1V)**, numbers from the model (plate at the top of its stroke):

| check | value |
|---|---|
| gland_bottom_below_rail_tops_mm | 12.0 |
| rod_in_rod_end_block_mm | 22.0 |
| rod_length_box_mm | 84.6 |
| rod_length_cube_mm | 97.9 |
| rod_bottom_below_block_top_at_pz_top_mm | 101.6 |
| lift_to_free_rod_from_bore_mm | 103.6 |
| block_top_below_gland_at_pz_top_mm | 3.0 |
| block_top_below_gland_at_pz_bot_mm | 23.0 |

**FT-1's bed swapped by hand (T3, Ø40, Ø25)** (python-fcl, 2 mm steps, door open to 21 deg and the tube's center section off). Each bed comes out in this order; putting one in is the same path backward. (1) The plate-and-rod assembly at the top of its stroke, pigtail unplugged at the rod-end block and the clamp loose, lifted straight up until the rod's end is 2 mm over the block top. (2) The hopper set off its carriage (it swaps with the bed), the feed tube and exhaust lines undone at the nozzle and collector, the block's leads unplugged at the wall; the block with its nozzle, collector, heaters and TC lifted 60 mm, moved forward to 5 mm behind the rim's lip, then lifted until its underside is 5 mm over the rim. The Ø25 sleeve is screwed under the Ø40 block and comes out with it.

| bed | step | path | contacts | first_contact | nearest |
|---|---|---|---|---|---|
| t3 | plate and rod | z +104 | 0 | none | Piston rod (MK-06) / Rod gland plate, 2 O-rings (MK-07): 0.09 mm |
| t3 | block, holder on | z +60, y -10, z +124 | 33 | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02) at 172 mm | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02): 0.0 mm |
| t3 | block, cover-slide holder off | z +60, y -10, z +124 | 0 | none | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) / Overflow cup, T3 (MK-30): 1.0 mm |
| d40 | plate and rod | z +104 | 0 | none | Piston rod (MK-06) / Rod gland plate, 2 O-rings (MK-07): 0.09 mm |
| d40 | block, holder on | z +60, y -18, z +124 | 2 | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1.1 mm (Ø4 in.) at 200 mm | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1.1 mm (Ø4 in.): 0.0 mm |
| d40 | block, cover-slide holder off | z +60, y -18, z +124 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |
| d25 | plate and rod | z +104 | 0 | none | Substrate disc Ø24.8 x 6 (MK-29) / Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29): 0.1 mm |
| d25 | block, holder on | z +60, y -18, z +128 | 5 | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1.1 mm (Ø4 in.) at 200 mm | Exhaust collector (MK-11) / Cover slide, Ø101.6 x 1.1 mm (Ø4 in.): 0.0 mm |
| d25 | block, cover-slide holder off | z +60, y -18, z +128 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |

## 4. Sight lines and the layer camera

Rays from points on the plate (the Ø40: 133 points on Ø38; the T3 plate: 189 on the blanks' 104 x 45 mm outline) to the camera's lens front and to each light's port; a ray is blocked if it meets any part (windows, the camera and the lights themselves excluded).

| state | hopper | camera_sees_pct | MON2_lights_pct | MON3_lights_pct |
|---|---|---|---|---|
| FT-0 | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-0 | hopper at the left park (hx -33.6) | 100.0 | 100.0 | 90.8 |
| FT-1 | hopper at the right park (hx 76.5) | 99.5 | 100.0 | 66.7 |
| FT-1 (bed d40) | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-1 (bed d40) | hopper at the left park (hx -33.6) | 68.8 | 0.0 | 90.8 |
| FT-1V | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 92.7 |
| FT-1V | hopper at the left park (hx -33.6) | 82.6 | 0.0 | 92.7 |

Camera (IMX477, 1.55 um pixels; f/2.8; circle of confusion two pixels):

| state | lens_f_mm | port_xy | tilt_deg | distance_mm | um_per_px_across | um_per_px_along | field_mm | scheimpflug_deg | dof_mm_f2_8 | plate_depth_range_mm | rayleigh_um_f2_8 | video_2028x1520_40fps_um_px |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FT-0 | 16.0 | [-95.0, -50.0] | 32.9 | 222.5 | 20.0 | 23.8 | [81.1, 60.8] | 2.87 | 3.11 | 21.7 | 24.2 | 40.0 |
| FT-1 | 8.0 | [-95.0, -50.0] | 33.9 | 224.8 | 42.0 | 50.6 | [170.4, 127.7] | 1.42 | 13.22 | 62.6 | 50.9 | 84.0 |
| FT-1V | 25.0 | [-100.0, -50.0] | 24.8 | 291.7 | 16.5 | 18.2 | [67.1, 50.3] | 2.48 | 2.16 | 16.8 | 20.0 | 33.1 |

## 5. Fit

| check | value |
|---|---|
| deck_box_mm | [306.0, 245.0] |
| deck_cube_mm | [245.0, 245.0] |
| box_inside_mm | [402.6, 301.0, 210.8] |
| box_door_opening_mm | [342.9, 241.3] |
| box_door_opening_old_est_mm | [358.6, 257.0] |
| box_deck_to_walls_mm | [48.3, 48.3, 28.0] |
| x_lsm150b_inside_box_deck_mm | [8.0, 8.0] |
| cube_inside_mm | 289.6 |
| cube_face_opening_mm_est | 256.54 |
| deck_through_opening_margin_mm | 11.5 |
| cube_opening_needed_mm | 247.0 |
| lesker_bx1212s_inside_mm | 304.8 |
| deck_in_lesker_margin_mm | 29.9 |
| box_deck_flat_through_door | False |
| box_deck_over_door_width_mm | 3.7 |
| box_deck_tilt_to_pass_deg | 15 |
| X-LSM150B-E03 (FT-1)_length_mm | 290.0 |
| X-LSM150B-E03 (FT-1)_fits_cube_deck | False |
| X-LSM150B-E03 (FT-1)_fits_cube_inside | False |
| X-LSM100B-E03 (FT-1V)_length_mm | 239.2 |
| X-LSM100B-E03 (FT-1V)_fits_cube_deck | True |
| X-LSM100B-E03 (FT-1V)_fits_cube_inside | True |
| X-LSQ075B-E01 (rejected)_length_mm | 285.85 |
| X-LSQ075B-E01 (rejected)_fits_cube_deck | False |
| X-LSQ075B-E01 (rejected)_fits_cube_inside | False |
| X-LSQ150B-E01 (rejected)_length_mm | 360.9 |
| X-LSQ150B-E01 (rejected)_fits_cube_deck | False |
| X-LSQ150B-E01 (rejected)_fits_cube_inside | False |
| window_box | Window, Ø100 x 5 fused silica, broadband NIR II (Edmund #29-606) |
| window_above_bed_box_mm | 167.7 |
| beam_at_window_box_mm | 3.3 |
| window_irradiance_box_kW_cm2_at_400W | 4.7 |
| cover_slide_above_bed_box_mm | 130.0 |
| window_cube | Window, Ø50.8 x 9.53 fused silica, 1064 V-coat |
| window_above_bed_cube_mm | 244.1 |
| beam_at_window_cube_mm | 4.8 |
| window_irradiance_cube_kW_cm2_at_400W | 2.2 |
| cover_slide_above_bed_cube_mm | 130.0 |
| cassette_height_above_floor_mm | 107.7 |
| cube_inside_height_mm | 289.6 |
| box_inside_height_mm | 226.5 |
| head_top_above_bed_box_mm | 526.7 |
| head_top_above_bed_cube_mm | 528.1 |
| substrate_M3_head_outer_r_mm | 21.0 |
| substrate_M3_fits | False |
| substrate_M2.5_head_outer_r_mm | 20.0 |
| substrate_M2.5_fits | False |
| substrate_M2_head_outer_r_mm | 19.0 |
| substrate_M2_fits | True |
| plate_heater_holes_mm | 2 x Ø6.1 x 21.0 deep in a 24.0 mm plate |

## 6. Gas volume from the model, and purging

| state | inside_L | vendor_L | parts_inside_L | gas_L |
|---|---|---|---|---|
| FT-0 | 26.87 | None | 1.25 | 25.62 |
| FT-1 | 26.87 | None | 1.78 | 25.09 |
| FT-1V | 23.55 | 22.6 | 1.19 | 22.36 |

| state | method | target_ppm | minutes | argon_L |
|---|---|---|---|---|
| FT-0 | flow purge at 20 L/min | 1000 | 6.8 ideal, 14-34 expected | 274-684 |
| FT-0 | flow purge at 20 L/min | 100 | 9.8 ideal, 20-49 expected | 392-979 |
| FT-1 | flow purge at 20 L/min | 1000 | 6.7 ideal, 13-34 expected | 268-670 |
| FT-1 | flow purge at 20 L/min | 100 | 9.6 ideal, 19-48 expected | 384-959 |
| FT-1V | pump to 1 mbar, backfill argon | 100 | 2 cycles x (2.6 min pump + ~1 min fill) = 7 | 45 |
| FT-1V | pump to 1 mbar, backfill argon | 10 | 2 cycles x (2.6 min pump + ~1 min fill) = 7 | 45 |
| FT-1V | pump to 5 mbar, backfill argon | 100 | 2 cycles x (2.0 min pump + ~1 min fill) = 6 | 45 |
| FT-1V | pump to 5 mbar, backfill argon | 10 | 2 cycles x (2.0 min pump + ~1 min fill) = 6 | 45 |

Pump speed (1 L/s effective) and base pressures are estimates; the floor is set by leaks, outgassing and the argon's own O2, which the analyzer measures.

## 7. Enclosure air temperature (same load as `fast_track.py`)

| enclosure | area_m2 | cooling | rise_K | air_C | stage_limit_C |
|---|---|---|---|---|---|
| box (FT-0, FT-1) | 0.537 | still air | 32-46 | 71 | 50.0 |
| box (FT-0, FT-1) | 0.537 | fan | 10-14 | 39 | 50.0 |
| cube (FT-1V) | 0.615 | still air | 28-40 | 65 | 50.0 |
| cube (FT-1V) | 0.615 | fan | 8-12 | 37 | 50.0 |

Run time 2597 s.
