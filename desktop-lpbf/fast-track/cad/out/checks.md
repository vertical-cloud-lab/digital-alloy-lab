# Checks on the fast-track model (`ft_checks.py`)

Generated from `ft_model.py` with the gantry `P['gantry'] = "four_post_braced_front_g3"` (the g3 frame: the head's far face held from both cross-beams, the default since round 3, 2026-11-28).
The stages are drawn from Zaber's and Thorlabs' STEP files, the box,
head and lens from their makers' drawings (`ft_vendor.py`, `out/vendor-verify.json`); the laser, fiber,
collimator, the head's connectors and input stack, the lens and the dump from drawings, datasheets and the
sellers' photos (`vendor/laser-optics/lo_parts.py`, grades in its `FIDELITY.md`, #348); other bought parts are
envelopes (sizes marked in `ft_model.P`). A clash with an envelope means 'check the maker's drawing'.

## 1. Interference and the beam, by state

| State | Parts | Clashes | Designed contacts | Beam envelope hits | Nearest parts to the beam (mm) |
|---|---:|---:|---:|---:|---|
| S1 | 41 | 0 | 7 | 0 | - |
| S2 | 68 | 0 | 14 | 0 | Beam-tube lens collar, clamped on the lens 16.62, Beam tube centre section, split, long 20.88, Cover-slide holder, Ø92 opening 22.47, Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25 x 20 banjo bolts 23.2 |
| FT-0 | 99 | 0 | 12 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, FT-0 spreader bar, 48 mm, ground edge, parked 5.9, Heater plate Ø39.8 x 24 6.0 |
| FT-1 | 125 | 0 | 12 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1V | 120 | 0 | 13 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (Thorlabs piston) | 124 | 0 | 12 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1 (bed d40) | 117 | 0 | 12 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (bed d25) | 119 | 0 | 12 | 0 | Well block, Ø40.00 bore 0.0, Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 0.0, Substrate disc Ø24.8 x 6 0.0, Cord clamp 3.49 |

Designed contacts (FT-1):

| a | b | volume_mm3 | why |
|---|---|---|---|
| Gantry uprights | Gantry braces: a diagonal per side, two knee braces at the back | 5294.3 | brace bolted to the post |
| Gantry uprights | Gantry knee braces, front (2) | 1312.0 | brace bolted to the post |
| Gantry cross-beam (clamped at the head height) | Gantry braces: a diagonal per side, two knee braces at the back | 1891.4 | knee brace bolted under the cross-beam |
| Gantry cross-beam, front (under the head plate's front end) | Gantry knee braces, front (2) | 1891.4 | knee brace bolted under the cross-beam |
| hurrySCAN push-ins: water in and out, air | Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's) | 150.0 | plugs and tubes on the head's sockets and push-ins |
| LINOS label | Beam-tube lens collar, clamped on the lens (MK-10) | 36.9 | #348: the lens's printed label is under the collar: note its serial before fitting MK-10 |
| Scan-head flange plate (MK-09) | Head-plate top flange on both cross-beams (MK-09) | 38908.8 | top flange welded to the flange plate |
| IPG YLR-400-SM-EOS, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table) | Keep-out: the laser's mating plugs and water hose ends | 7521.1 | plugs on the strip's sockets, hoses on the water fittings |
| Panel studs (4, on the floor) | Stud nuts and washers in the deck's counterbores (4) | 289.5 | nut on the stud |
| Window retaining flange (MK-02) | Window-stack screws, M3 x 12 flat head, flush (8) | 205.6 | screws |
| Rod gland plate, 2 O-rings (MK-07) | Gland screws M5 x 25 with bonded seals (4) | 1134.9 | screws |
| IP68 cable glands M16 (2, back wall) | Recoater M8 data and power cable | 230.6 | cable through the gland |

**Apertures round the scanned beam** (lens axis at (0, -30); envelope = chief rays from the mirrors, est. 392.9 mm above the bed, to the field, plus the beam's own half-width; the field is the T3 plate's three blanks (104 x 45 mm at (0, 8.5)) in the box states and the Ø40 in the cube and for the Ø40 swapped into FT-1; the last column takes the worst of the CAD's pivot and the process worker's 296-439 mm):

| state | element | height_above_bed_mm | opening_r_mm | need_r_mm | margin_mm | margin_over_pivot_range_mm |
|---|---|---|---|---|---|---|
| S2 | door bore (Ø94) | 148.1 | 47.0 | 20.28 | 26.72 | 25.48 |
| S2 | inner clamp ring (Ø90) | 142.1 | 45.0 | 20.01 | 24.99 | 23.81 |
| S2 | window ring ledge (Ø90) | 152.0 | 45.0 | 20.46 | 24.54 | 23.28 |
| S2 | window clear aperture (Ø90) | 157.0 | 45.0 | 20.68 | 24.32 | 23.01 |
| S2 | window flange, lower face (Ø88 about the tube) | 157.5 | 44.0 | 17.21 | 26.79 | 25.48 |
| S2 | window flange, upper face (Ø88 about the tube) | 163.5 | 44.0 | 17.48 | 26.52 | 25.16 |
| S2 | cover slide holder (Ø92) | 125.5 | 46.0 | 22.76 | 23.24 | 22.19 |
| S2 | cover slide holder top (Ø92) | 142.1 | 46.0 | 23.51 | 22.49 | 21.31 |
| S2 | beam tube lower spigot (Ø88) | 166.5 | 44.0 | 17.61 | 26.39 | 25.0 |
| S2 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.96 | 17.04 | 14.67 |
| S2 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.09 | 16.91 | 14.5 |
| S2 | dump aperture (Ø66.3, EKSMA 990-0820) | 115.3 | 33.15 | 25.3 | 7.85 | 6.89 |
| S2 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 18.02 | 33.98 | 29.99 |
| S2 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 10.59 | 24.41 | 19.5 |
| FT-1 | door bore (Ø94) | 148.1 | 47.0 | 38.56 | 8.44 | 5.56 |
| FT-1 | inner clamp ring (Ø90) | 142.1 | 45.0 | 39.55 | 5.45 | 2.67 |
| FT-1 | window ring ledge (Ø90) | 152.0 | 45.0 | 37.92 | 7.08 | 4.14 |
| FT-1 | window clear aperture (Ø90) | 157.0 | 45.0 | 37.51 | 7.49 | 4.64 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 157.5 | 44.0 | 38.78 | 5.22 | 2.09 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 163.5 | 44.0 | 37.77 | 6.23 | 3.0 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 46.0 | 41.45 | 4.55 | 2.77 |
| FT-1 | cover slide holder top (Ø92) | 142.1 | 46.0 | 40.11 | 5.89 | 4.37 |
| FT-1 | beam tube lower spigot (Ø88) | 166.5 | 44.0 | 37.26 | 6.74 | 3.46 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 26.93 | 13.07 | 10.98 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 26.81 | 13.19 | 11.13 |
| FT-1 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 25.64 | 26.36 | 20.01 |
| FT-1 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 12.9 | 22.1 | 14.27 |
| FT-1 (bed d40) | door bore (Ø94) | 148.1 | 47.0 | 20.28 | 26.72 | 25.48 |
| FT-1 (bed d40) | inner clamp ring (Ø90) | 142.1 | 45.0 | 20.01 | 24.99 | 23.81 |
| FT-1 (bed d40) | window ring ledge (Ø90) | 152.0 | 45.0 | 20.46 | 24.54 | 23.28 |
| FT-1 (bed d40) | window clear aperture (Ø90) | 157.0 | 45.0 | 20.68 | 24.32 | 23.01 |
| FT-1 (bed d40) | window flange, lower face (Ø88 about the tube) | 157.5 | 44.0 | 17.21 | 26.79 | 25.48 |
| FT-1 (bed d40) | window flange, upper face (Ø88 about the tube) | 163.5 | 44.0 | 17.48 | 26.52 | 25.16 |
| FT-1 (bed d40) | cover slide holder (Ø92) | 125.5 | 46.0 | 22.76 | 23.24 | 22.19 |
| FT-1 (bed d40) | cover slide holder top (Ø92) | 142.1 | 46.0 | 23.51 | 22.49 | 21.31 |
| FT-1 (bed d40) | beam tube lower spigot (Ø88) | 166.5 | 44.0 | 17.61 | 26.39 | 25.0 |
| FT-1 (bed d40) | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 22.96 | 17.04 | 14.67 |
| FT-1 (bed d40) | lens collar floor ring (Ø80) | 288.1 | 40.0 | 23.09 | 16.91 | 14.5 |
| FT-1 (bed d40) | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 52.0 | 18.02 | 33.98 | 29.99 |
| FT-1 (bed d40) | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 35.0 | 10.59 | 24.41 | 19.5 |
| FT-1V | window ring ledge / flange (Ø44) | 251.8 | 22.0 | 14.01 | 7.99 | 4.63 |
| FT-1V | window top | 261.3 | 22.0 | 12.98 | 9.02 | 5.53 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 22.0 | 17.11 | 4.89 | 3.15 |
| FT-1V | beam tube lower spigot (Ø50) | 265.8 | 25.0 | 15.5 | 9.5 | 5.95 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 25.0 | 13.27 | 11.73 | 7.9 |
| FT-1V | LINOS exit: ring round the protective glass (Ø104) | 299.5 | 52.0 | 17.87 | 34.13 | 30.13 |
| FT-1V | LINOS entrance: clear aperture (Ø70, datasheet) | 368.6 | 35.0 | 10.44 | 24.56 | 19.64 |


**The scan field each aperture passes** (#348): the largest round field, centered on the bed's field, whose scanned beam clears each opening, at the CAD's pivot and over the 296-439 mm range (pivots below an opening skipped). The smallest in each state is the field to set as the scan card's limit: S2 Ø62.1; FT-1 Ø111.5; FT-1 (bed d40) Ø106; FT-1V Ø49. Where the bed's own field is wider than that (FT-1's three blanks: corners at Ø113.3 round their center), it still passes as the rectangle it is (the aperture table above), so its limit there is that rectangle, not a circle. The LINOS lens's own field is 157 x 157 mm, so a command to its full field would put the beam on the window stack and the tube.

| state | element | height_above_bed_mm | opening_d_mm | field_d_max_mm | field_d_max_over_pivot_range_mm | bed_field_d_mm |
|---|---|---|---|---|---|---|
| S2 | door bore (Ø94) | 148.1 | 94.0 | 125.7 | 121.8 | 40.0 |
| S2 | inner clamp ring (Ø90) | 142.1 | 90.0 | 118.2 | 115.0 | 40.0 |
| S2 | window ring ledge (Ø90) | 152.0 | 90.0 | 120.0 | 116.3 | 40.0 |
| S2 | window clear aperture (Ø90) | 157.0 | 90.0 | 120.7 | 116.8 | 40.0 |
| S2 | window flange, lower face (Ø88 about the tube) | 157.5 | 88.0 | 129.0 | 124.6 | 40.0 |
| S2 | window flange, upper face (Ø88 about the tube) | 163.5 | 88.0 | 130.4 | 125.6 | 40.0 |
| S2 | cover slide holder (Ø92) | 125.5 | 92.0 | 108.3 | 106.0 | 40.0 |
| S2 | cover slide holder top (Ø92) | 142.1 | 92.0 | 110.4 | 107.6 | 40.0 |
| S2 | beam tube lower spigot (Ø88) | 166.5 | 88.0 | 131.1 | 126.1 | 40.0 |
| S2 | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 162.7 | 140.8 | 40.0 |
| S2 | lens collar floor ring (Ø80) | 288.1 | 80.0 | 165.2 | 142.0 | 40.0 |
| S2 | dump aperture (Ø66.3, EKSMA 990-0820) | 115.3 | 66.3 | 62.2 | 62.1 | 40.0 |
| S2 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 314.6 | 223.4 | 40.0 |
| S2 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 730.1 | 270.4 | 40.0 |
| FT-1 | door bore (Ø94) | 148.1 | 94.0 | 139.4 | 126.5 | 113.3 |
| FT-1 | inner clamp ring (Ø90) | 142.1 | 90.0 | 128.3 | 116.8 | 113.3 |
| FT-1 | window ring ledge (Ø90) | 152.0 | 90.0 | 136.1 | 122.9 | 113.3 |
| FT-1 | window clear aperture (Ø90) | 157.0 | 90.0 | 137.7 | 125.2 | 113.3 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 157.5 | 88.0 | 124.5 | 111.5 | 113.3 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 163.5 | 88.0 | 129.4 | 115.2 | 113.3 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 92.0 | 125.3 | 120.3 | 113.3 |
| FT-1 | cover slide holder top (Ø92) | 142.1 | 92.0 | 127.4 | 124.6 | 113.3 |
| FT-1 | beam tube lower spigot (Ø88) | 166.5 | 88.0 | 131.9 | 117.2 | 113.3 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 179.7 | 157.8 | 113.3 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 80.0 | 182.2 | 159.0 | 113.3 |
| FT-1 | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 297.6 | 206.4 | 113.3 |
| FT-1 | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 713.1 | 253.4 | 113.3 |
| FT-1 (bed d40) | door bore (Ø94) | 148.1 | 94.0 | 125.7 | 121.8 | 40.0 |
| FT-1 (bed d40) | inner clamp ring (Ø90) | 142.1 | 90.0 | 118.2 | 115.0 | 40.0 |
| FT-1 (bed d40) | window ring ledge (Ø90) | 152.0 | 90.0 | 120.0 | 116.3 | 40.0 |
| FT-1 (bed d40) | window clear aperture (Ø90) | 157.0 | 90.0 | 120.7 | 116.8 | 40.0 |
| FT-1 (bed d40) | window flange, lower face (Ø88 about the tube) | 157.5 | 88.0 | 129.0 | 124.6 | 40.0 |
| FT-1 (bed d40) | window flange, upper face (Ø88 about the tube) | 163.5 | 88.0 | 130.4 | 125.6 | 40.0 |
| FT-1 (bed d40) | cover slide holder (Ø92) | 125.5 | 92.0 | 108.3 | 106.0 | 40.0 |
| FT-1 (bed d40) | cover slide holder top (Ø92) | 142.1 | 92.0 | 110.4 | 107.6 | 40.0 |
| FT-1 (bed d40) | beam tube lower spigot (Ø88) | 166.5 | 88.0 | 131.1 | 126.1 | 40.0 |
| FT-1 (bed d40) | beam tube upper spigot (Ø80) | 285.1 | 80.0 | 162.7 | 140.8 | 40.0 |
| FT-1 (bed d40) | lens collar floor ring (Ø80) | 288.1 | 80.0 | 165.2 | 142.0 | 40.0 |
| FT-1 (bed d40) | LINOS exit: ring round the protective glass (Ø104) | 298.1 | 104.0 | 314.6 | 223.4 | 40.0 |
| FT-1 (bed d40) | LINOS entrance: clear aperture (Ø70, datasheet) | 367.2 | 70.0 | 730.1 | 270.4 | 40.0 |
| FT-1V | window ring ledge / flange (Ø44) | 251.8 | 44.0 | 84.2 | 61.5 | 40.0 |
| FT-1V | window top | 261.3 | 44.0 | 90.5 | 65.3 | 40.0 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 44.0 | 54.6 | 49.0 | 40.0 |
| FT-1V | beam tube lower spigot (Ø50) | 265.8 | 50.0 | 95.2 | 68.1 | 40.0 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 50.0 | 121.5 | 82.8 | 40.0 |
| FT-1V | LINOS exit: ring round the protective glass (Ø104) | 299.5 | 104.0 | 314.6 | 223.4 | 40.0 |
| FT-1V | LINOS entrance: clear aperture (Ø70, datasheet) | 368.6 | 70.0 | 730.2 | 270.4 | 40.0 |


**Process fiber** (#348): routed from the laser's rear strip to the collimator; IPG's minimum bend radius is 100 mm laid without tension and 200 mm under tension (user guide P21-010078 p. 92):

| state | length_mm | bends | min_R_mm | unstressed_ok | stressed_ok | spare_at_5m_mm | high_run_above_bench_mm |
|---|---|---|---|---|---|---|---|
| S1 | 2069.1 | R145/90° R145/90° R145/90° R145/90° | 145.0 | True | False | 2930.9 | 1145.8 |
| S2 | 2069.1 | R145/90° R145/90° R145/90° R145/90° | 145.0 | True | False | 2930.9 | 1145.8 |
| FT-0 | 2069.1 | R145/90° R145/90° R145/90° R145/90° | 145.0 | True | False | 2930.9 | 1145.8 |
| FT-1 | 2069.1 | R145/90° R145/90° R145/90° R145/90° | 145.0 | True | False | 2930.9 | 1145.8 |
| FT-1V | 2091.5 | R145/90° R145/90° R145/90° R145/90° | 145.0 | True | False | 2908.5 | 1168.2 |


The spare fiber is drawn as a keep-out coil (R 150) hung on the riser behind the laser. Nothing holds the riser or the high run yet: see `vendor/laser-optics/out/keepouts.md` for the room they take behind the bench.

## 2. Recoater and piston travel

Hopper parks and the travel it needs (cassette frame, mm):

| case | stage | bed | beam_r_at_hopper_top_mm | left_park | right_park | travel_needed_mm | stage_travel_mm | travel_range | spare_left_mm | spare_right_mm |
|---|---|---|---|---|---|---|---|---|---|---|
| FT-1 | X-LSM150B-E03 | t3 | None | -64.0 | 76.5 | 140.5 | 152.4 | (-70.0, 82.5) | 6.0 | 6.0 |
| FT-1 (bed d40) | X-LSM150B-E03 | d40 | 18.6 | -31.6 | 35.6 | 67.2 | 152.4 | (-70.0, 82.5) | 38.3 | 46.8 |
| FT-1V | X-LSM100B-E03 | d40 | 18.6 | -31.6 | 35.6 | 67.2 | 101.6 | (-45.8, 55.8) | 14.2 | 20.2 |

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

Piston (FT-1V): rod 105.6 mm; stroke 20.0 of 20.0 mm; 1 atm on the rod = 12.8 N.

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

**Box door (FT-1) opened about its hinges, with the layer camera on its post** (axis est. at y 192.7, z 150.0; the beam tube's centre section off): free to **26.0 deg**, the front edge then 129.5 mm up.

First contact at 27.0 deg:

| pose | mover | part |
|---|---|---|
| 27.0 | Quarter-turn latch | Beam-tube lens collar, clamped on the lens (MK-10) |

**Box door (FT-1) opened about its hinges, with the camera unclipped** (axis est. at y 192.7, z 150.0; the beam tube's centre section off): free to **26.0 deg**, the front edge then 129.5 mm up.

First contact at 27.0 deg:

| pose | mover | part |
|---|---|---|
| 27.0 | Quarter-turn latch | Beam-tube lens collar, clamped on the lens (MK-10) |

**Beam tube's centre section, the two half-shells slid straight out sideways with no lift** (python-fcl, 2 mm steps over 60 mm (a half-shell is 30 mm wide) against every fixed part; both locating spigots are inside the bore, and the window-stack screws are countersunk flush):

| state | half_shell | contacts | section_length_mm | nearest |
|---|---|---|---|---|
| FT-1 | -x half-shell | 0 | 124.6 | Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1 | +x half-shell | 0 | 124.6 | Window retaining flange 0.2, Window-stack screws, M3 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | -y half-shell | 0 | 23.7 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |
| FT-1V | +y half-shell | 0 | 23.7 | Window retaining flange 0.2, Window-stack screws, M4 x 12 flat head, flush 0.2, Beam-tube lens collar, clamped on the lens 0.2 |

**Taking the box off the frame (FT-1 -> FT-1V)**, numbers from the model (plate at the top of its stroke):

| check | value |
|---|---|
| gland_bottom_below_rail_tops_mm | 12.0 |
| rod_in_rod_end_block_mm | 22.0 |
| rod_length_box_mm | 84.6 |
| rod_length_cube_mm | 105.6 |
| rod_bottom_below_block_top_at_pz_top_mm | 101.6 |
| lift_to_free_rod_from_bore_mm | 103.6 |
| block_top_below_gland_at_pz_top_mm | 3.0 |
| block_top_below_gland_at_pz_bot_mm | 23.0 |

**FT-1's bed swapped by hand (T3, Ø40, Ø25)** (python-fcl, 2 mm steps, door open to 24 deg and the tube's center section off). Each bed comes out in this order; putting one in is the same path backward. (1) The plate-and-rod assembly at the top of its stroke, pigtail unplugged at the rod-end block and the clamp loose, lifted straight up until the rod's end is 2 mm over the block top. (2) The hopper set off its carriage (it swaps with the bed), the feed tube and exhaust lines undone at the nozzle and collector, the block's leads unplugged at the wall; the block with its nozzle, collector, heaters and TC lifted 60 mm, moved forward to 5 mm behind the rim's lip, then lifted until its underside is 5 mm over the rim. The Ø25 sleeve is screwed under the Ø40 block and comes out with it.

| bed | step | path | contacts | first_contact | nearest |
|---|---|---|---|---|---|
| t3 | plate and rod | z +104 | 0 | none | Piston rod (MK-06) / Rod gland plate, 2 O-rings (MK-07): 0.09 mm |
| t3 | block, holder on | z +60, y -18, z +124 | 8 | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02) at 194 mm | Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) / Cover-slide holder, Ø92 opening (MK-02): 0.0 mm |
| t3 | block, cover-slide holder off | z +60, y -18, z +124 | 0 | none | Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore (MK-24) / Overflow cup, T3 (MK-30): 1.0 mm |
| d40 | plate and rod | z +104 | 0 | none | Piston rod (MK-06) / Rod gland plate, 2 O-rings (MK-07): 0.09 mm |
| d40 | block, holder on | z +60, y -26, z +124 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |
| d40 | block, cover-slide holder off | z +60, y -26, z +124 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |
| d25 | plate and rod | z +104 | 0 | none | Substrate disc Ø24.8 x 6 (MK-29) / Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29): 0.1 mm |
| d25 | block, holder on | z +60, y -26, z +128 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |
| d25 | block, cover-slide holder off | z +60, y -26, z +128 | 0 | none | Well block, Ø40.00 bore (MK-03) / Overflow cup (MK-16): 1.0 mm |

## 4. Sight lines and the layer camera

Rays from points on the plate (the Ø40: 133 points on Ø38; the T3 plate: 189 on the blanks' 104 x 45 mm outline) to the camera's lens front and to each light's port; a ray is blocked if it meets any part (windows, the camera and the lights themselves excluded).

| state | hopper | camera_sees_pct | MON2_lights_pct | MON3_lights_pct |
|---|---|---|---|---|
| FT-0 | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-0 | hopper at the left park (hx -33.6) | 100.0 | 100.0 | 90.8 |
| FT-1 | hopper at the right park (hx 76.5) | 100.0 | 100.0 | 66.7 |
| FT-1 (bed d40) | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 90.8 |
| FT-1 (bed d40) | hopper at the left park (hx -33.6) | 58.7 | 0.0 | 90.8 |
| FT-1V | hopper at the right park (hx 37.5) | 100.0 | 100.0 | 92.7 |
| FT-1V | hopper at the left park (hx -33.6) | 82.6 | 0.0 | 92.7 |

Camera (IMX477, 1.55 um pixels; f/2.8; circle of confusion two pixels):

| state | lens_f_mm | port_xy | tilt_deg | distance_mm | um_per_px_across | um_per_px_along | field_mm | scheimpflug_deg | dof_mm_f2_8 | plate_depth_range_mm | rayleigh_um_f2_8 | video_2028x1520_40fps_um_px |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FT-0 | 16.0 | [-95.0, -50.0] | 35.6 | 209.5 | 18.7 | 23.0 | [76.0, 57.0] | 3.39 | 2.75 | 23.3 | 22.7 | 37.5 |
| FT-1 | 8.0 | [-95.0, -50.0] | 36.6 | 212.0 | 39.5 | 49.2 | [160.3, 120.1] | 1.67 | 11.73 | 66.9 | 47.9 | 79.0 |
| FT-1V | 25.0 | [-100.0, -50.0] | 24.1 | 298.7 | 17.0 | 18.6 | [68.8, 51.6] | 2.34 | 2.27 | 16.3 | 20.6 | 33.9 |

## 5. Fit

| check | value |
|---|---|
| deck_box_mm | (306.0, 245.0) |
| deck_cube_mm | (245.0, 245.0) |
| box_inside_mm | [402.6, 301.0, 210.8] |
| box_door_opening_mm_est | [358.6, 257.0] |
| box_deck_to_walls_mm | [48.3, 48.3, 28.0] |
| x_lsm150b_inside_box_deck_mm | [8.0, 8.0] |
| cube_inside_mm | 289.6 |
| cube_face_opening_mm_est | 266.0 |
| deck_through_opening_margin_mm | 21.0 |
| cube_opening_needed_mm | 247.0 |
| lesker_bx1212s_inside_mm | 304.8 |
| deck_in_lesker_margin_mm | 29.9 |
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
| window_above_bed_box_mm | 152.0 |
| beam_at_window_box_mm | 2.99 |
| window_irradiance_box_kW_cm2_at_400W | 5.7 |
| cover_slide_above_bed_box_mm | 130.0 |
| window_cube | Window, Ø50.8 x 9.53 fused silica, 1064 V-coat |
| window_above_bed_cube_mm | 251.8 |
| beam_at_window_cube_mm | 4.95 |
| window_irradiance_cube_kW_cm2_at_400W | 2.1 |
| cover_slide_above_bed_cube_mm | 130.0 |
| cassette_height_above_floor_mm | 107.7 |
| cube_inside_height_mm | 289.6 |
| box_inside_height_mm | 210.8 |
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
| FT-0 | 25.29 | None | 1.21 | 24.09 |
| FT-1 | 25.29 | None | 1.73 | 23.56 |
| FT-1V | 23.83 | 22.6 | 1.19 | 22.64 |

| state | method | target_ppm | minutes | argon_L |
|---|---|---|---|---|
| FT-0 | flow purge at 20 L/min | 1000 | 6.4 ideal, 13-32 expected | 257-643 |
| FT-0 | flow purge at 20 L/min | 100 | 9.2 ideal, 18-46 expected | 368-921 |
| FT-1 | flow purge at 20 L/min | 1000 | 6.3 ideal, 13-31 expected | 252-629 |
| FT-1 | flow purge at 20 L/min | 100 | 9.0 ideal, 18-45 expected | 360-901 |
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
| cube (FT-1V) | 0.675 | still air | 25-36 | 61 | 50.0 |
| cube (FT-1V) | 0.675 | fan | 8-11 | 36 | 50.0 |

Run time 711 s.
