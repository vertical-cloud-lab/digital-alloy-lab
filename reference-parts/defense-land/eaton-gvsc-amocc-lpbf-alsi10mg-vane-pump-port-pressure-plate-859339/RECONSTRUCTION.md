# Eaton vane-pump cartridge port and pressure plate P/N 859339, LPBF AlSi10Mg with a cold-sprayed WC face (GVSC AMoCC Phase II): reconstruction

Port and pressure plate of an Eaton vane-pump cartridge: it routes the inlet and discharge flow to and from the rotor and vanes and carries the pumping pressure (S1). Redesigned for LPBF in AlSi10Mg with self-supporting teardrop cores, coated with cold-sprayed tungsten carbide on its wear face and fatigue tested at Eaton under the Army GVSC-sponsored AM of Critical Components program; the report names no vehicle (S1).

Catalog row `eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M400-4), HIP and heat treatment, cold-sprayed WC face (VRC Gen 3), machined, material AlSi10Mg. **Fidelity D**: the report (S1) gives the shape but no size: the layout and every proportion are read from its CAD side views of the additive design (Figures 60-61) and its photos of the machined face (Figures 62-63), but no dimension is stated, P/N 859339 has no public listing, and no figure carries a known scale. The outside diameter, 180 mm, is an estimate (+-30 %) from the lathe-jaw cap screw in Figure 62 and the size of mid-size vane-pump cartridge plates. Grade C if a size turns up.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339.step`](eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339.step), [`eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339.stl`](eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Critical Components - Phase II, Final Report (NCMS Project No. 142094, Cooperative Agreement HQ0034-20-2-0007, CTMA Program), Distribution Statement A, OPSEC#9316](https://ncms.org/wp-content/uploads/2025/08/142094-AM-of-Critical-Components-II-Final-Report-OPSEC9316.pdf) (National Center for Manufacturing Sciences, for US Army DEVCOM Ground Vehicle Systems Center, 2024-11) | copyrighted (NCMS; Distribution A, approved for public release), cited only | section 3.4 (pp. 70-73): Figure 60 (CAD side view of the additive design: a stepped plate with a top hub, grooves and a band of 'teardrop' radial cores, '45 deg build angles'), Figure 61 (additive vs wrought side views; the wrought part has oblong radial ports), Figures 62-63 (the face in machining: bore, two pairs of arc-shaped kidney slots, two small holes near the rim, a round spot face), Figure 65 (FPI of the high-stress pocket); Table 24 and the text for the process, coating and LCF results |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 section 3.4 gives the part, its role, process, coating and test, but no dimension; P/N 859339 has no public
   listing.
2. The CAD side view of the additive design (S1 Figure 61, left; Figure 60 is a closer crop) gives the profile as
   fractions of the outside diameter: a body 0.34 of the diameter tall, a hub half the diameter across and 0.1 tall,
   a narrower upper body with two grooves, a full-diameter band 0.12 tall carrying the teardrop cores, a groove
   and a bottom land. About seven cores show on the visible half, so 16 around.
3. The photo of the machined face (S1 Figure 63) gives the bore (0.215 of the diameter), two large outer kidney
   slots, two inner arc slots, two small holes near the rim and a round spot face where the slots end. The angles
   are read off the photo, which is oblique (+-15-20 deg).
4. The outside diameter, 180 mm, is an estimate: the lathe-jaw cap screw in Figure 62 suggests about 175-245 mm,
   and mid-size vane-pump plates are about 100-170 mm.
5. The cores run in from the rim to the outer slots' radius, so the discharge path reads in the section; their
   true inner ends are hidden in every figure.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 180 mm | est.: no dimension is published and no figure carries a scale. S1 Figure 62's lathe-jaw cap screw reads about 1/13.6 of the plate (about 175-245 mm for the M8-M12 screws of a 6-10 in chuck); mid-size vane-pump cartridge plates are about 100-170 mm; 180 mm is taken between — sets the scale of everything else, which is read from the figures as a fraction of the outside diameter | +-30 % |
| `body_h` | 0.339 x od | S1 Figure 61 (additive, left): body height without the hub, 161 of 475 px | +-0.02 |
| `hub_d` | 0.5 x od | S1 Figure 61: hub diameter, 238 of 475 px | +-0.03 |
| `hub_h` | 0.097 x od | S1 Figure 61: hub height, 46 of 475 px | +-0.01 |
| `upper_d` | 0.92 x od | S1 Figure 61: the body above the port band is narrower, 437 of 475 px, with two grooves | +-0.02 |
| `band_z` | 0.089 x od | S1 Figure 61: the full-diameter port band runs from 0.089 to 0.207 of the diameter above the face, over a groove and a bottom land | +-0.01 |
| `band_h` | 0.118 x od | S1 Figure 61: port band height, 56 of 475 px | +-0.01 |
| `port_w` | 0.108 x od | S1 Figure 61: teardrop port width, about 51 px corrected for the cylinder's curvature | +-0.015 |
| `port_h` | 0.084 x od | S1 Figure 61: teardrop port height, 40 px; pointed top, so the core builds without supports (S1 text: 'teardrop core shape', '45 deg build angles') | +-0.012 |
| `port_n` | 16 ports | S1 Figure 61: seven ports on the visible half, about 22 deg apart once the projection is undone | +-2 |
| `port_r_in` | 0.25 x od | est.: the cores run in from the rim to the outer kidney slots (their inner ends are not shown) | +-0.05 |
| `bore_d` | 0.215 x od | S1 Figure 63: shaft bore about 215 of 1000 px across the face | +-0.02 |
| `kid_out_r` | 0.245 x od | S1 Figure 63: mid radius of the two large (outer) kidney slots | +-0.02 |
| `kid_in_r` | 0.175 x od | S1 Figure 63: mid radius of the two inner arc slots (undervane feed, est.) | +-0.02 |
| `kid_w` | 0.035 x od | S1 Figure 63: slot width | +-0.01 |
| `kid_depth` | 0.16 x od | est.: the outer slots run up into the radial cores; the inner ones are shallow (0.06 x od) | +-0.05 |
| `spot_d` | 0.22 x od | S1 Figure 63: round spot face at the bottom of the face, 0.29 of the diameter off center, where the slots end | +-0.03 |
| `dowel_d` | 0.03 x od | S1 Figure 63: two small holes near the rim, about 164 deg apart (146 and -18 deg) | +-0.01 |

## What the evidence pins down

- a round plate with a central bore, a smaller hub on its back and a band of teardrop-section radial cores between grooves on its rim (S1 Figures 60-61)
- teardrop cores and 45 deg angles so it builds without supports (S1 text)
- two outer and two inner arc slots, two small holes near the rim and a round spot face on the pressure face (S1 Figure 63)
- AlSi10Mg on an EOS M400-4, HIP and heat treatment to Eaton's qualified processes, VRC WC02 cold-spray coating on the face (S1)
- LCF: 141,246 cycles of 0 to 2,000 psid (minimum) to Eaton spec 02-2771, no crack, FPI clean at 80,479 and 141,246 cycles (S1 Table 24)

## Still guessed

- the size (+-30 %)
- the internal passages
- the back face's pockets (Figure 65 shows a pocket with two holes and a slot at the high-stress location, not placed here)
- **Plausible, not from evidence:** the absolute size
- **Plausible, not from evidence:** where the radial cores end and how they meet the kidney slots (hidden in every figure)
- **Plausible, not from evidence:** the kidney slots' angular extents (+-15-20 deg) and depths
- **Plausible, not from evidence:** the spot face and its hole
- **Plausible, not from evidence:** plain round hub (Figure 61 shows it faceted, perhaps flats)
- **Plausible, not from evidence:** the 0.5 mm WC coating is not modeled

## Model and FT-1

- Bounding box 180.0 × 180.0 × 78.5 mm, volume 1261.7 cm³ (3368.7 g in AlSi10Mg by handbook density; 3368.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.191x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.14 (up axis z, height 78.48 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.191 (up axis z, height 78.48 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 78.48 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 47 x 106 x 11 mm strip of the pressure face from the bore to the rim (both slot rings, the spot face), on the T3 plate; the whole plate fits at about 0.2x

## Printing it on FT-1

At about 180 mm across and 78 mm tall (an estimated size) the plate fits FT-1 whole only at about 0.2x. A full-size
11 mm strip of the pressure face, from the bore out to the rim through the spot face, fits the T3 plate (47 x 106
mm): it keeps the kidney slots and the rim, which is what the WC coating and the machining work on. The teardrop
cores need a piece at least 19 mm tall, so print them at about 0.6x on the T3 plate (axis vertical, points up,
as the real part was built). AlSi10Mg is FT-1's own alloy, the one the real plate was printed in.
