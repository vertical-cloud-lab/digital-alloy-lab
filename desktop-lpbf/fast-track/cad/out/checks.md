# Checks on the fast-track model (`ft_checks.py`)

Generated from `ft_model.py` with the gantry `P['gantry'] = "four_post_braced_front_g3"` (the g3 frame: the head's far face held from both cross-beams, the default since round 3, 2026-11-28).
The stages are drawn from Zaber's and Thorlabs' STEP files, the box,
head and lens from their makers' drawings (`ft_vendor.py`, `out/vendor-verify.json`); other bought parts are
envelopes (sizes marked in `ft_model.P`). A clash with an envelope means 'check the maker's drawing'.

## 1. Interference and the beam, by state

| State | Parts | Clashes | Designed contacts | Beam envelope hits | Nearest parts to the beam (mm) |
|---|---:|---:|---:|---:|---|
| S1 | 29 | 0 | 6 | 0 | - |
| S2 | 52 | 0 | 9 | 0 | Water-cooled beam dump, 1 kW 2.7, Beam-tube lens collar, clamped on the lens 16.62, Beam tube centre section, split, long 20.88, Cover-slide holder, Ø92 opening 22.47 |
| FT-0 | 189 | 0 | 46 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, FT-0 spreader bar, 48 mm, ground edge, parked 5.9, Heater plate Ø39.8 x 24 6.0 |
| FT-1 | 233 | 0 | 54 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1V | 254 | 0 | 83 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (Thorlabs piston) | 232 | 0 | 54 | 0 | Substrate 112 x 51 x 6 0.0, Well block 136 x 91 x 40, 112.2 x 51.2 R5 bore 2.76, Dowel pins Ø4 x 8, heater plate to substrate 3.0, Cover-slide holder, Ø92 opening 3.63 |
| FT-1 (bed d40) | 226 | 0 | 53 | 0 | Well block, Ø40.00 bore 0.0, Substrate disc Ø39.8 x 6 0.0, Cord clamp 3.49, Silicone-cord blade, 3 mm, 46 long 3.94 |
| FT-1 (bed d25) | 228 | 0 | 53 | 0 | Well block, Ø40.00 bore 0.0, Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 0.0, Substrate disc Ø24.8 x 6 0.0, Cord clamp 3.49 |

Designed contacts (FT-1):

| a | b | volume_mm3 | why |
|---|---|---|---|
| Gantry uprights | Gantry braces: a diagonal per side, two knee braces at the back | 5294.3 | brace bolted to the post |
| Gantry uprights | Gantry knee braces, front (2) | 1312.0 | brace bolted to the post |
| Gantry cross-beam (clamped at the head height) | Gantry braces: a diagonal per side, two knee braces at the back | 1891.4 | knee brace bolted under the cross-beam |
| Gantry cross-beam, front (under the head plate's front end) | Gantry knee braces, front (2) | 1891.4 | knee brace bolted under the cross-beam |
| Scan-head flange plate (MK-09) | Head-plate top flange on both cross-beams (MK-09) | 43084.8 | top flange welded to the flange plate |
| Fibre bend restrictor | Process fibre | 563.1 | fibre in its bend restrictor |
| Panel studs (4, on the floor) | Stud nuts and washers in the deck's counterbores (4) | 289.5 | nut on the stud |
| Window retaining flange (MK-02) | Window-stack screws, M3 x 12 flat head, flush (8) | 205.6 | screws |
| Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c | 2.2 | 3/8 in. stub bonded in the collector's end port |
| Exhaust collector 125 x 6 mm: baffle, rear manifold, two end ports (MK-27) | Exhaust collector's left port stub, 3/8 in. x 0.035 304, bonded in MK-27c | 2.2 | 3/8 in. stub bonded in the collector's end port |
| Rod gland plate, 2 O-rings (MK-07) | Gland screws M5 x 25 with bonded seals (4) | 1134.9 | screws |
| IP68 cable glands M16 (2, back wall) | Recoater M8 data and power cable | 230.6 | cable through the gland |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float tube | 8573.3 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float | 2120.5 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): front body | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): scale | 16092.4 | bodies of one part |
| Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float tube | Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104): float | 21.7 | bodies of one part |
| Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237): valve body | Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in | 352.6 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237): valve body | Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out | 352.6 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): bonnet | 17.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in | 397.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): body | Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out | 397.0 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): bonnet | Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76): knob | 1.5 | the valve's bodies and its 1/4 NPT fittings |
| Gas panel: vent valve G-03, 24 VDC NC, air in through a breather (ASCO 8262G022): body | Gas panel: G-03's inlet breather, 1/4 NPT sintered bronze | 5.0 | the valve's bodies, its fitting and the breather |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): window | 35.2 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): display | 3.8 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): housing | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): grille | 1.0 | bodies of one part |
| Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): window | Room O2 monitor G-07, on the gas panel's face (Macurco OX-6): display | 234.0 | bodies of one part |
| Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve: valve | Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve: handwheel | 678.6 | bodies of one part |
| Argon supply: size 300 cylinder 1, UHP argon, CGA 580 valve: valve | Argon supply: pigtail 1 ends, CGA 580, check valve at the cylinder (Harris 9103361): a | 453.5 | CGA 580 nut on the valve's outlet |
| Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve: valve | Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve: handwheel | 678.6 | bodies of one part |
| Argon supply: size 300 cylinder 2, UHP argon, CGA 580 valve: valve | Argon supply: pigtail 2 ends, CGA 580, check valve at the cylinder (Harris 9103361): a | 453.5 | CGA 580 nut on the valve's outlet |
| Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): header | Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): valves | 29931.5 | bodies of one part |
| Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): header | Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): wall bracket | 5701.2 | bodies of one part |
| Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): valves | Argon supply: pigtail 1 ends, CGA 580, check valve at the cylinder (Harris 9103361): b | 452.4 | CGA 580 nut on the header's inlet |
| Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309): valves | Argon supply: pigtail 2 ends, CGA 580, check valve at the cylinder (Harris 9103361): b | 452.4 | CGA 580 nut on the header's inlet |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): gauges | 779.1 | bodies of one part |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): inlet | 242.0 | bodies of one part |
| Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): body | Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580): outlet | 276.2 | bodies of one part |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | 80.6 | reducer stubs in the tee's ports |
| Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS) | Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | 80.6 | reducer stubs in the tee's ports |
| Exhaust hex reducing nipple, 3/4 x 1/2 MNPT, brass (McMaster 50785K class) | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | 33.4 | 1/2 NPT in the housing's inlet |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | 28.4 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): housing | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): bail clips | 119.8 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): bail clips | 11.8 | bodies of one part |
| Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): lid | Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14): hepa element | 15733.3 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): window | 35.2 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): display | 3.8 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): housing | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): grille | 1.0 | bodies of one part |
| Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): window | Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6): display | 234.0 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): lid hinges | 548.0 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): display | 32.6 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): enclosure | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): overlay | 219.2 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): display | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): overlay | 1987.1 | bodies of one part |
| Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): sensor housing | Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5): valves fittings | 282.4 | bodies of one part |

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
| FT-1 | door bore (Ø94) | 148.1 | 47.0 | 38.56 | 8.44 | 5.55 |
| FT-1 | inner clamp ring (Ø90) | 142.1 | 45.0 | 39.55 | 5.45 | 2.66 |
| FT-1 | window ring ledge (Ø90) | 152.0 | 45.0 | 37.92 | 7.08 | 4.13 |
| FT-1 | window clear aperture (Ø90) | 157.0 | 45.0 | 37.52 | 7.48 | 4.64 |
| FT-1 | window flange, lower face (Ø88 about the tube) | 157.5 | 44.0 | 38.79 | 5.21 | 2.09 |
| FT-1 | window flange, upper face (Ø88 about the tube) | 163.5 | 44.0 | 37.77 | 6.23 | 3.0 |
| FT-1 | cover slide holder (Ø92) | 125.5 | 46.0 | 41.45 | 4.55 | 2.77 |
| FT-1 | cover slide holder top (Ø92) | 142.1 | 46.0 | 40.12 | 5.88 | 4.37 |
| FT-1 | beam tube lower spigot (Ø88) | 166.5 | 44.0 | 37.26 | 6.74 | 3.45 |
| FT-1 | beam tube upper spigot (Ø80) | 285.1 | 40.0 | 26.93 | 13.07 | 10.97 |
| FT-1 | lens collar floor ring (Ø80) | 288.1 | 40.0 | 26.81 | 13.19 | 11.13 |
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
| FT-1V | window ring ledge / flange (Ø44) | 251.8 | 22.0 | 14.01 | 7.99 | 4.63 |
| FT-1V | window top | 261.3 | 22.0 | 12.98 | 9.02 | 5.53 |
| FT-1V | cover slide holder (Ø44) | 130.0 | 22.0 | 17.11 | 4.89 | 3.15 |
| FT-1V | beam tube lower spigot (Ø50) | 265.8 | 25.0 | 15.5 | 9.5 | 5.95 |
| FT-1V | beam tube upper spigot (Ø50) | 286.5 | 25.0 | 13.27 | 11.73 | 7.9 |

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

**Box door (FT-1) opened about its hinges, with the layer camera on its post** (axis est. at y 192.7, z 150.0; the beam tube's centre section off): free to **25.0 deg**, the front edge then 124.8 mm up.

First contact at 26.0 deg:

| pose | mover | part |
|---|---|---|
| 26.0 | Layer camera: Pi HQ, C-mount lens, FESH1000 (MON1) | hurrySCAN 45 deg input-mirror block (goniometer; by eye from listing photos) |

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
| t3 | block, holder on | z +60, y -18, z +124 | 24 | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c / Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in. at 0 mm | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c / Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in.: 0.0 mm |
| t3 | block, cover-slide holder off | z +60, y -18, z +124 | 16 | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c / Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in. at 0 mm | Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c / Exhaust line, right: SS-810-6-6 reducing union, 3/8 x 1/2 in.: 0.0 mm |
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
| FT-0 | 25.29 | None | 1.25 | 24.04 |
| FT-1 | 25.29 | None | 1.75 | 23.55 |
| FT-1V | 23.83 | 22.6 | 1.19 | 22.64 |

| state | method | target_ppm | minutes | argon_L |
|---|---|---|---|---|
| FT-0 | flow purge at 20 L/min | 1000 | 6.4 ideal, 13-32 expected | 257-642 |
| FT-0 | flow purge at 20 L/min | 100 | 9.2 ideal, 18-46 expected | 368-919 |
| FT-1 | flow purge at 20 L/min | 1000 | 6.3 ideal, 13-31 expected | 252-629 |
| FT-1 | flow purge at 20 L/min | 100 | 9.0 ideal, 18-45 expected | 360-900 |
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

## 9. Gas and vacuum lines: bend radius and wrench clearance (`gv_checks.py`, #351)

Tubes bent at the bender's centerline radius (1/4, 3/8, 1/2, 3/4 in.: 14.2, 23.9, 38.1, 55.9 mm), hoses at or above the maker's minimum; at each compression fitting the tube runs straight for Swagelok's L from its end (20.6, 23.8, 30.2, 31.8 mm) before a bend. Every hex is tried with an open-end wrench of its size (combination 12 af + 20 mm, stubby 6 af + 40 mm, a fist on the handle) through a 30-degree swing in 72 directions, with the box's lid or the cube's door open; wing nuts and the valve lever with a hand. Roles: a *nut* is turned in place (tube nuts, locknuts, the cylinder connections); a *backup* holds a body while its nut turns; *bench* hexes (NPT body hexes, breathers, the CB75, the needle valve's packing nut) are made up before their part is mounted. Method in `vendor/gas-vacuum/gv_checks.py`.

| State | Routes | Failing | Fitting ends | Nuts | Combination | Stubby only | Blocked | Backups blocked | Bench, blocked in place | By hand blocked |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| FT-0 | 18 | 0 | 30 | 45 | 42 | 2 | 1 | 3 of 11 | 2 of 17 | 0 of 0 |
| FT-1 | 22 | 0 | 33 | 47 | 45 | 1 | 1 | 2 of 11 | 3 of 17 | 0 of 0 |
| FT-1V | 17 | 0 | 26 | 39 | 36 | 3 | 0 | 1 of 9 | 2 of 17 | 0 of 10 |
| FT-1 (bed d40) | 20 | 0 | 30 | 48 | 45 | 2 | 1 | 3 of 11 | 3 of 17 | 0 of 0 |
| FT-1 (bed d25) | 20 | 0 | 30 | 48 | 45 | 2 | 1 | 3 of 11 | 3 of 17 | 0 of 0 |

**FT-0: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers |
|---|---|---|---|---|---|---|---|
| Argon feed reducer SS-400-R-6, 1/4 in. tube x 3/8 in. stub, in the feed bulkhead | body hex (backup) | backup | 12.7 | BLOCKED | 0.0 | 0.0 | Argon feed bulkhead union, 3/8 in., left wall (Brennan N2700-LN-06-06-SS), Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead 2 capped inside (Swagelok SS-810-C) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 35.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Gantry uprights |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | BLOCKED | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.) |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.), Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 |

**FT-1: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers |
|---|---|---|---|---|---|---|---|
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | BLOCKED | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.) |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.), Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 |

**FT-1V: nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers |
|---|---|---|---|---|---|---|---|
| FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6) | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 155.0 | Deck plate for the cube, 245 x 245 (MK-01), Cube bottom plate, bored for the rod gland (MK-14) |
| FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6) | 0.375 in. nut | nut | 17.46 | stubby only | 0.0 | 155.0 | Ideal Vacuum 12 in. cube frame P107540 (face opening est.), Deck plate for the cube, 245 x 245 (MK-01) |
| FT-1V exhaust: reducing union on the feedthrough, 3/8 x 1/2 in. (Swagelok SS-810-6-6) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 70.0 | Gantry uprights, Gantry braces: a diagonal per side, two knee braces at the back |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.), Cube back plate (KF-25 feedthroughs) |

**FT-1 (bed d40): nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers |
|---|---|---|---|---|---|---|---|
| Argon feed reducer SS-400-R-6, 1/4 in. tube x 3/8 in. stub, in the feed bulkhead | body hex (backup) | backup | 12.7 | BLOCKED | 0.0 | 0.0 | Argon feed bulkhead union, 3/8 in., left wall (Brennan N2700-LN-06-06-SS), Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead 2 capped inside (Swagelok SS-810-C) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 35.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Gantry uprights |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | BLOCKED | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.) |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.), Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 |

**FT-1 (bed d25): nuts, backups and hand parts a combination wrench or hand can't swing on:**

| part | hex | role | af_mm | status | combination_free_deg | stubby_free_deg | blockers |
|---|---|---|---|---|---|---|---|
| Argon feed reducer SS-400-R-6, 1/4 in. tube x 3/8 in. stub, in the feed bulkhead | body hex (backup) | backup | 12.7 | BLOCKED | 0.0 | 0.0 | Argon feed bulkhead union, 3/8 in., left wall (Brennan N2700-LN-06-06-SS), Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead 2 capped inside (Swagelok SS-810-C) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 35.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), Gantry uprights |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | BLOCKED | 0.0 | 0.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS) | body hex (backup) | backup | 24.0 | stubby only | 0.0 | 5.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS) | 0.5 in. nut | nut | 22.23 | stubby only | 0.0 | 15.0 | Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body), T-slot base and support rails |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.) |
| Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS) | body hex (backup) | backup | 22.2 | BLOCKED | 0.0 | 0.0 | Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS), PC with the RTC4 (or RTC5) (tower, est.), Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 |

Every route in FT-1 (radius in mm; straight at each end against the fitting's L):

| route | kind | od_mm | length_mm | bends | r_mm | min_r_mm | ends | ok |
|---|---|---|---|---|---|---|---|---|
| Argon feed tube to the nozzle, 3/8 in. x 0.035 304, bonded in MK-27a's socket | tube | 9.53 | 244.4 | 1 | 23.9 | 23.9 | 9.9/-; 197.0/23.8 | yes |
| Exhaust collector's right port stub, 3/8 in. x 0.035 304, bonded in MK-27c | tube | 9.53 | 24.8 | 0 | - | 23.9 | 24.8/-; 24.8/23.8 | yes |
| Exhaust line, right: 1/2 in. x 0.035 304 to bulkhead 1 | tube | 12.7 | 66.9 | 0 | - | 38.1 | 66.9/30.2; 66.9/30.2 | yes |
| Exhaust collector's left port stub, 3/8 in. x 0.035 304, bonded in MK-27c | tube | 9.53 | 24.8 | 0 | - | 23.9 | 24.8/-; 24.8/23.8 | yes |
| Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2 | tube | 12.7 | 188.5 | 1 | 38.1 | 38.1 | 31.7/30.2; 96.9/30.2 | yes |
| Gas panel: 3/8 in. 304 tube, flowmeter to tee 1 | tube | 9.53 | 112.5 | 1 | 23.9 | 23.9 | 41.6/23.8; 33.4/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 1 to G-01 | tube | 9.53 | 44.6 | 0 | - | 23.9 | 44.6/23.8; 44.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, G-01 to tee 2 | tube | 9.53 | 44.6 | 0 | - | 23.9 | 44.6/23.8; 44.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 1 to the needle valve | tube | 9.53 | 49.5 | 0 | - | 23.9 | 49.5/23.8; 49.5/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, needle valve to G-02 | tube | 9.53 | 101.1 | 1 | 23.9 | 23.9 | 26.3/23.8; 37.3/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, G-02 to tee 2 | tube | 9.53 | 222.2 | 1 | 23.9 | 23.9 | 37.3/23.8; 147.4/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 2 to tee 3 | tube | 9.53 | 49.6 | 0 | - | 23.9 | 49.6/23.8; 49.6/23.8 | yes |
| Gas panel: 3/8 in. 304 tube, tee 3 to G-03 | tube | 9.53 | 88.5 | 0 | - | 23.9 | 88.5/23.8; 88.5/23.8 | yes |
| Argon supply: pigtail 1, 24 in. stainless-braided PTFE (Harris 9103361) | hose | 12.0 | 460.7 | - | 76.0 | 76.0 | - | yes |
| Argon supply: pigtail 2, 24 in. stainless-braided PTFE (Harris 9103361) | hose | 12.0 | 460.7 | - | 76.0 | 76.0 | - | yes |
| Argon supply: hose to the gas panel, 1/4 in. ID inert-gas hose (class) | hose | 13.0 | 1482.8 | - | 55.0 | 50.0 | - | yes |
| Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall | tube | 9.53 | 330.1 | 3 | 23.9 | 23.9 | 28.4/23.8; 56.8/23.8 | yes |
| Exhaust line 1 outside: 1/2 in. x 0.035 304, bulkhead 1 to the tee | tube | 12.7 | 237.6 | 1 | 38.1 | 38.1 | 44.5/30.2; 133.3/30.2 | yes |
| Exhaust line 2 outside: 1/2 in. x 0.035 304, bulkhead 2 round the back to the tee | tube | 12.7 | 649.3 | 2 | 38.1 | 38.1 | 132.3/30.2; 28.5/30.2 | yes |
| Exhaust tee's 3/4 in. x 0.065 304 stub to the male connector | tube | 19.05 | 57.2 | 0 | - | 55.9 | 57.2/31.8; 57.2/31.8 | yes |
| Trace sample: 1/4 in. 316 tube, G-04 to the analyzer's inlet | tube | 6.35 | 58.1 | 0 | - | 14.2 | 58.1/20.6; 58.1/20.6 | yes |
| Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04 | hose | 6.35 | 939.0 | - | 30.0 | 25.0 | - | yes |

Run time 1998 s.
