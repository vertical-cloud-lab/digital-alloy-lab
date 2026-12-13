# NASA MSFC 35K lbf AMDE LOX/GH2 swirl-coaxial injector, 62 elements (PF057, PG040, PF086): reconstruction

Main injector of NASA MSFC's in-house 35,000 lbf LOX/hydrogen Additive Manufacturing Demonstrator Engine (AMDE, later the injector for all LCUSP thrust-chamber tests): 62 swirl-coaxial elements feed a 7.5 in chamber at 1,400 psia; the AM core holds the elements, inter-propellant plate and acoustic resonator cavities, with an AM LOX dome and a forged fuel manifold ring welded on. First fired November 2015, C* about 98-99 % (S1).

Catalog row `nasa-amde-35k-swirl-coax-injector` in [`../catalog.md`](../catalog.md). Process LPBF, material IN625. **Fidelity C**: chamber diameter (7.5 in), element count (62) and element type are stated in S1 Table 1; the face, element rings, acoustic-cavity ring and flange are scaled from the S1 Fig. 7 photo using Dc; the internal plenums, posts, manifold and dome are plausible (D).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-amde-35k-swirl-coax-injector.step`](nasa-amde-35k-swirl-coax-injector.step), [`nasa-amde-35k-swirl-coax-injector.stl`](nasa-amde-35k-swirl-coax-injector.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA Marshall Space Flight Center, 2018) | US government work, NTRS determination PUBLIC_USE_PERMITTED | Table 1 (62 swirl-coax elements, Dc 7.5 in, Pc 1,400 psia, Inco 625); text on p. 10 (AM core with elements, inter-propellant plate, fuel annulus inner wall and acoustic cavities; AM LOX dome; GHe-cooled transducer housings; forged fuel manifold ring; LOX swirl inlets routed in the inter-propellant plate); Fig. 7 photo of the face (scaled from Dc); Fig. 9 water flow of the LOX circuit |
| S2 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices (AIAA 2018-4625, published version)](https://doi.org/10.2514/6.2018-4625) (AIAA Propulsion and Energy Forum, 2018) | copyrighted, cited only | same paper; not used beyond S1 |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006344-fig7-amde.jpg`](ref-ntrs-20180006344-fig7-amde.jpg): S1 Fig. 7, the 35K AMDE injector with its welded manifolds (face up) (S1; US government work, public use permitted (NTRS))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated (S1 Table 1): Dc 7.5 in, 62 swirl-coax elements, Pc 1,400 psia, Inconel 625.
2. Scaled from the S1 Fig. 7 photo (oblique, about 42 deg elevation from the face ellipse 0.67 aspect): horizontal
   widths are true, so the acoustic-cavity ring's outer edge (258 px) is set to Dc. The element face is 0.89 of
   that (6.7 in), the flange 1.6x (12.0 in). Heights are read off the foreshortened side band (grade C, +-15 %).
3. Element pattern counted in the photo: a center port and rings of about 6, 12, 18 and 26, which sums to the
   stated 62; rings drawn at a 0.75 in pitch.
4. Internal plenums, posts, the fuel manifold annulus and the LOX dome are a plausible layout (D): S1 lists these
   parts but shows no section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `chamber_dia` | 190.5 mm | S1 Table 1, Dc (stated 7.5 in) | +-0.05 in |
| `elements` | 62 count | S1 Table 1 (stated) | exact |
| `face_dia` | 170.18 mm | S1 Fig. 7, element face 0.89 x the cavity ring (690 vs 775 px), scaled from Dc | +-0.2 in |
| `flange_od` | 304.8 mm | S1 Fig. 7, flange 413 px across vs 258 px for Dc | +-0.6 in |
| `flange_thk` | 25.4 mm | S1 Fig. 7, side band of the flange (est. from the foreshortened rim) | +-0.3 in |
| `ring_od` | 254 mm | S1 Fig. 7, fuel manifold ring under the flange (est.) | +-1 in |
| `ring_top` | 73.66 mm | S1 Fig. 7, side band 75 px / cos 42 deg, scaled from the flange | +-0.5 in |
| `bolts` | 36 count | S1 Fig. 7, about 18 holes on the visible half of the flange | +-4 |
| `bolt_hole` | 13.462 mm | S1 Fig. 7, about 9 px holes (fits a 1/2 in bolt clearance) | +-0.1 in |
| `bolt_circle` | 284.48 mm | S1 Fig. 7, holes about 0.4 in in from the rim | +-0.4 in |
| `ring_counts` | 6, 12, 18, 26 count | S1 Fig. 7, counted rings round a center port (sum 62 matches Table 1) | outer ring +-2 |
| `ring_pitch` | 19.05 mm | S1 Fig. 7, four rings across the 3.35 in face radius | +-0.08 in |
| `elem_hole` | 10.16 mm | S1 Fig. 7, element rings about 50 of 690 px across the face | +-0.08 in |
| `cavity_ribs` | 18 count | S1 Fig. 7, radial partitions in the acoustic-cavity ring (about 9 visible on the near half) | +-4 |
| `post_od` | 7.874 mm | est.: plausible LOX post OD inside the 0.40 in face hole | +-0.05 in |
| `lox_bore` | 5.334 mm | est.: plausible swirl-coax LOX post bore | +-0.05 in |
| `recess` | 2.54 mm | est.: typical swirl-coax post recess | +-0.05 in |
| `faceplate_t` | 6.35 mm | est.: plausible faceplate | +-0.1 in |
| `fuel_cavity_h` | 12.7 mm | est.: plausible fuel plenum behind the faceplate | +-0.2 in |
| `ipp_t` | 19.05 mm | est.: inter-propellant plate thick enough to carry the LOX swirl inlets (S1 text) | +-0.25 in |
| `dome_h` | 63.5 mm | est.: LOX dome cavity height | +-0.7 in |
| `cavity_depth` | 25.4 mm | est.: acoustic cavity depth (quarter-wave cavities are typically 1-2 in) | +-0.5 in |
| `lox_inlet` | 25.4 mm | est.: LOX inlet bore on the dome crown (off-center; the torch tube takes the axis) | +-0.25 in |
| `fuel_inlet` | 25.4 mm | est.: GH2 inlet bore into the manifold ring; the inlet flange is the round boss at the top left of S1 Fig. 7 | +-0.25 in |
| `igniter_port` | 7.62 mm | S1 Fig. 7, dark hole at the face center (est. size) | +-0.1 in |

## What the evidence pins down

- Dc 7.5 in and 62 swirl-coax elements (S1 Table 1)
- the element face is a disc inside a ring of partitioned acoustic cavities that ends at Dc (S1 Fig. 7)
- a wide bolted flange about 1.6 x Dc across with about 36 bolts (S1 Fig. 7)
- the build split: AM core and dome, forged fuel manifold ring welded on (S1 text)

## Still guessed

- ring radii and the outer ring count (26 +-2)
- flange thickness and ring height (photo is an oblique view)
- everything behind the face
- **Plausible, not from evidence:** internal layout: faceplate, fuel plenum, inter-propellant plate and LOX dome stack (S1 names the parts but shows no section); LOX swirl inlets in the inter-propellant plate are not drawn
- **Plausible, not from evidence:** fuel manifold annulus, its 24 radial feeds and the GH2 inlet bore; the LOX inlet on the dome crown
- **Plausible, not from evidence:** LOX post OD, bore and recess; acoustic cavity depth
- **Plausible, not from evidence:** two GHe-cooled transducer housings on the ring (S1 names them; positions guessed)

## Model and FT-1

- Bounding box 305.7 × 305.3 × 135.2 mm, volume 2864.8 cm³ (24179.0 g in IN625 by handbook density; 7649.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.108x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0817 (up axis z, height 134.62 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.108 (up axis z, height 134.62 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0627 (up axis z, height 134.62 mm)
- Fine features: smallest wall 0.137 mm at 0.108 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.123 mm at 0.108 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 15 mm-tall, 35 mm-wide segment of the face holding 3-4 full elements with their posts and fuel plenum, on the D40 plate

## Printing it on FT-1

At about 305 mm across the injector is far beyond FT-1 (best whole-part scale about 0.12). Useful prints:
- **Element segment, full size:** a 35 mm-wide, 15 mm-tall block of the face and plenum holding three or four
  swirl-coax elements (10 mm face holes, 8 mm posts, 5.3 mm LOX bores, 1.1 mm fuel gaps) on the D40 plate. The
  1.1 mm annular gap is near the limit for powder removal; print it face-up.
- **Acoustic-cavity ring coupon:** a 60 mm arc of the partitioned cavity ring, 11 mm tall, on the T3 plate.
Inconel 625 is a stand-in candidate; AlSi10Mg or 316L serve for geometry checks.
