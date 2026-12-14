# Aerojet Rocketdyne AM bipropellant RCS quad: Mk II Ti-6Al-4V injector block for four 100 lbf thrusters: reconstruction

Injector block of an Aerojet Rocketdyne reaction control quad for landers and small spacecraft, a modern take on the Apollo R-4D quad: one printed block feeds four 100 lbf-class MON-25/MMH thrusters pointing in four directions, with propellant manifolds inside; chambers (C-103 option) and valves bolt on (S1, S2).

Catalog row `aerojet-rocketdyne-am-bipropellant-rcs-quad` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: the shape (octagonal block, lattice-filled shell, four bolted injector faces) is read off trade-press photos (S2) but no dimension is published; the size follows from a throat derived from the 100 lbf thrust and an assumed 100 psia chamber, so the scale is an estimate (+-20 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aerojet-rocketdyne-am-bipropellant-rcs-quad.step`](aerojet-rocketdyne-am-bipropellant-rcs-quad.step), [`aerojet-rocketdyne-am-bipropellant-rcs-quad.stl`](aerojet-rocketdyne-am-bipropellant-rcs-quad.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively manufactured RCS for small spacecraft (as cited in the Edison answer)]() (conference paper, 2022) | copyrighted, cited only | Mark I-III figures pp. 4-7 (not retrieved here) |
| S2 | [To the Moon and Beyond with Additive Manufacturing](https://ik.imagekit.io/agmamedia/issues/0622/To-the-Moon-and-Beyond-with-Additive-Manufacturing-June-2022-Power-Transmission-Engineering.pdf) (Power Transmission Engineering (June 2022; Velo3D / Aerojet Rocketdyne feature), 2022-06) | copyrighted, cited only | p. 35 nTopology top view of the quad injector body (four injector faces, shell and lattice); p. 36 photo of the Mk II Ti-6Al-4V block as built (octagonal body, lattice top, four bolted injector faces) and hot fire; text: Apollo R-4D quad heritage, MON-25, Mk I in Inconel 718 printed at 45 deg with supports, Mk II in Ti-6Al-4V on a Sapphire without supports, mass halved by nTopology, thruster 1/5 mass, 1/2 size, 1/3 cost |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Throat from thrust: At = F / (Cf Pc) with F = 100 lbf, Pc = 100 psia (R-4D class, est.) and Cf = 1.85 gives about
   21 mm; chamber diameter from a 3.5 contraction ratio, about 39 mm.
2. Proportions from S2's photo of the Mk II block (p. 36) and the nTopology view (p. 35): injector face about 1.9x the
   chamber, block about 2.1x the face across the flats, height about 0.8x the width, 45 deg corner chamfers, square
   lattice cells on top. Everything is scaled from step 1, so the whole part carries about +-20 %.
3. Orifices, feed passages, ring manifolds and inlets are plausible only (S1's Mark I-III figures were not retrieved).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 444.822 N | S1/S2: 100 lbf-class thrusters, four per quad (R-4D heritage) | +-10 % |
| `chamber_pressure` | 0.689476 MPa | est.: R-4D-class chamber pressure about 100 psia | +-30 % |
| `thrust_coeff` | 1.85 - | est.: vacuum Cf of MON/MMH at a high area ratio | +-0.1 |
| `throat_dia` | 21.1 mm | derived: At = F/(Cf Pc) (estimate) | +-15 % |
| `chamber_dia` | 39.4 mm | derived: contraction ratio 3.5 (est.) | +-20 % |
| `injector_boss_od` | 74.9 mm | S2 p. 36 photo: injector face about 1.9x the chamber diameter (scaled from the derived chamber) | +-20 % |
| `block_width` | 157 mm | S2 p. 36 photo: block about 2.1x the injector-face diameter across the flats | +-20 % |
| `block_height` | 126 mm | S2 p. 36 photo: height about 0.8x the width | +-20 % |
| `chamfer` | 35 mm | S2 p. 35/36: corners cut at 45 deg, about 0.22 of the width | +-25 % |
| `boss_proud` | 6 mm | S2 p. 36 photo | +-3 |
| `face_bolts` | 12 count | S2 p. 36 photo: a ring of holes round each injector face (about 12) | +-4 |
| `bolt_hole` | 4.5 mm | est.: M4 clearance | +-1 |
| `orifices` | 16 count | plausible: impinging doublet orifices on each injector face | unknown |
| `orifice_dia` | 0.8 mm | plausible | unknown |
| `lattice_pitch` | 10 mm | S2 p. 36 photo: square lattice cells on the top about 1/16 of the width | +-4 |
| `lattice_depth` | 6 mm | plausible: lattice-filled pockets of the shelled body, shown here as pockets | unknown |
| `inlet_dia` | 9.5 mm | plausible: 3/8 in fuel and oxidizer inlets underneath | unknown |
| `manifold_dia` | 5 mm | plausible: internal feed passages, one per propellant per thruster | unknown |

## What the evidence pins down

- four injector faces on one printed block (quad), octagonal body with a lattice-filled shell (S2 photos)
- Mk I Inconel 718 printed at 45 deg with supports; Mk II Ti-6Al-4V on a Velo3D Sapphire without supports; nTopology shell-and-fill halved the block's mass (S2)
- throat about 21 mm and chamber about 39 mm for 100 lbf at 100 psia (estimate)

## Still guessed

- all dimensions (scaled from the derived chamber)
- injector element type and count
- manifold routing
- valve and chamber interfaces
- the interior: S2 says the body was shelled to stress-driven walls and filled with a thin lattice; it is drawn solid here, so the model's mass (about 12 kg in Ti-6Al-4V) far overstates the real block
- **Plausible, not from evidence:** injector orifice pattern
- **Plausible, not from evidence:** internal feed passages and base ring manifolds
- **Plausible, not from evidence:** lattice drawn as square pockets
- **Plausible, not from evidence:** inlet positions

## Model and FT-1

- Bounding box 169.1 × 169.1 × 126.0 mm, volume 2832.1 cm³ (12546.4 g in Ti-6Al-4V by handbook density; 7561.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.119x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0873 (up axis z, height 126.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis z, height 126.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.113 (up axis z, height 126.0 mm)
- Fine features: smallest wall 0.19 mm at 0.119 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0952 mm at 0.119 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one injector face with its boss, bolt ring and a 15 mm slab of the block behind it, on the D40 plate (face down)

## Printing it on FT-1

The block is about 160 mm across and 130 mm tall, so whole-block prints are about 0.1x (the 0.8 mm orifices vanish).
Print one injector face full size: the 74 mm boss does not fit the D40 plate, so take a 40 mm square of the face
with the chamber recess, a few orifices and two feed passages, 11 mm thick, on the T3 plate, and flow-check the
orifices.
