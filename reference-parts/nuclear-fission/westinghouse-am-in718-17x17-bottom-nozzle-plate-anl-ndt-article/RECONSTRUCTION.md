# Additively manufactured Alloy 718 fuel-assembly nozzle plate (8 x 8 x 2/3 in), used as an NDE demonstration article: reconstruction

Perforated fuel-assembly nozzle plate (17x17 PWR layout) that would seat the guide thimbles and pass coolant through its flow holes; here a printed article used to show that pulsed thermal tomography can image an AM nuclear part (S1)

Catalog row `westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article` in [`../catalog.md`](../catalog.md). Process AM (process not stated; LPBF likely), material Alloy 718. **Fidelity C**: The plate size (8 x 8 x 2/3 in) is stated on S1 slide 19. The hole layout is counted from the slide's whole-plate photo: 31 rows on a half-pitch grid, alternating 31 and 16 holes, with 24 ringed guide-thimble features at the standard 17x17 positions, so it is drawn on the 17x17 rod pitch (S2). Hole and feature diameters are scaled from the photo against that pitch. The model has 632 flow holes; blob analysis of the photo finds about 646 hole-like spots, within 2 %.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article.step`](westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article.step), [`westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article.stl`](westinghouse-am-in718-17x17-bottom-nozzle-plate-anl-ndt-article.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Pulsed Thermal Tomography Nondestructive Examination of Additively Manufactured Reactor Materials and Components (Advanced Methods for Manufacturing annual webinar, December 17-18, 2019)](https://www.energy.gov/sites/default/files/2020/05/f74/ne-pulsed-thermal-tomography-042320.pdf) (Argonne National Laboratory / US DOE Office of Nuclear Energy, Advanced Methods for Manufacturing program, 2019-12) | US-gov public domain | Slide 19 'Imaging of AM IN718 Nozzle Plate': '8in x 8in x 2/3in (17mm) Westinghouse plate', 21 s imaging time; photographs of the whole plate and a close-up (hole rows and guide-thimble features counted and scaled from the whole-plate photo), PTT plane slices at 1-4 mm depth and vertical reconstructions (holes run through); slide 20 3D imaging |
| S2 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | 17x17 fuel assembly: 8.426 x 8.426 in overall, 0.496 in rod pitch (the lattice the plate's hole pattern follows) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 slide 19 gives the size and a photo of the whole plate. Blob analysis of that photo finds 31 hole rows on a half-pitch grid (30 row spacings over the 15 pitches between the outer rows), alternating rows of 31 holes (between rod rows) and 16 holes (on rod rows, between the rods): the plate has a hole at every half-pitch node except under the rods. Around each of the 24 guide-thimble features (a dark bore in a textured ring, at the standard 17x17 positions in `nf_common.GT_17x17`) the four nearest half-pitch holes are missing; around the center position all eight are missing and a small hole sits at the center. The pattern is drawn on the 17x17 rod pitch (S2) and centered on the stated 8 in plate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_width` | 203.2 mm | S1 slide 19 (stated, 8 in, both sides) — plate width (square) | +-1 |
| `plate_thickness` | 17 mm | S1 slide 19 (stated, 2/3 in, 17 mm) — plate thickness | +-0.5 |
| `pitch` | 12.5984 mm | S2 Table 4.1-1 (17x17 rod pitch 0.496 in, stated); the S1 photo shows the 24 guide-thimble features at the standard 17x17 positions on this lattice — lattice (rod) pitch | +-0.01 |
| `hole_rows` | 31 count | S1 slide 19 photo, counted: 31 rows of holes on a half-pitch grid, alternating full rows of 31 holes (between rod rows) and rows of 16 holes (on rod rows, between the rods); i.e. half-pitch nodes from -7.5 to +7.5 pitches, every node except the rod positions — hole rows (and columns) on the half-pitch grid | +-0 |
| `flow_hole_d` | 4.6 mm | S1 slide 19 photo: hole about 0.73 of the half-pitch hole spacing (blob analysis of the whole-plate photo, threshold edge allowed for) — flow-hole diameter (the research row estimated 6.5 mm) | +-0.6 |
| `gt_bore` | 5.4 mm | S1 slide 19 photo: dark center of each guide-thimble feature about 0.43 of the pitch — guide-thimble feature through-bore | +-1 |
| `gt_ring_od` | 11.3 mm | S1 slide 19 photo: textured (lattice) ring about 0.9 of the pitch across — guide-thimble lattice ring outer diameter | +-1.5 |
| `gt_keepout` | 0.6 pitch | S1 slide 19 photo: the four half-pitch neighbors of each guide-thimble feature have no hole, the diagonal ones do — hole keep-out radius around a guide-thimble feature | +-0.1 |
| `center_keepout` | 0.75 pitch | S1 slide 19 photo: all eight half-pitch neighbors of the center (instrument) position are blank — hole keep-out radius around the center | +-0.1 |
| `center_hole` | 1.5 mm | S1 slide 19 photo: a small dot at the plate center — center (instrument position) hole | +-0.7 |
| `ring_depth` | 1 mm | est.: the printed lattice ring is drawn as a 1 mm recess; its depth and cell size are not visible — depth of the recess standing for the lattice ring | +-1 |
| `corner_r` | 2 mm | est.: S1 photo shows nearly square corners — plate corner radius | +-2 |

## What the evidence pins down

- 8 x 8 in plate, 2/3 in (17 mm) thick, Alloy 718, printed by Westinghouse (S1)
- flow holes on a half-pitch grid at every node except the rod positions, from -7.5 to +7.5 pitches (S1 photo, counted)
- 24 guide-thimble features at the standard 17x17 positions, no large feature at the center (S1 photo)
- holes run through the full thickness (S1 vertical PTT reconstructions)

## Still guessed

- plate width: the photo puts the plate at 17.0 pitches across, 214 mm on the 17x17 pitch, so the stated "8 in" may be rounded from the 8.426 in assembly width (or the article is a scaled demo); the model keeps the stated 8 in
- flow-hole diameter (+-0.6 mm) and the guide-thimble bore and ring sizes
- a small lattice patch near one corner and two round marks at the left corners in the photo, not modeled
- **Plausible, not from evidence:** the printed lattice ring around each guide-thimble bore drawn as a 1 mm deep annular recess (lattice cells not modeled)
- **Plausible, not from evidence:** the 1.5 mm hole at the center (instrument) position

## Model and FT-1

- Bounding box 203.2 × 203.2 × 17.0 mm, volume 512.1 cm³ (4194.0 g in Alloy 718 by handbook density; 1367.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.231x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.231 (up axis z, height 17.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.125 (up axis z, height 17.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0738 (up axis x, height 203.2 mm)
- Fine features: smallest wall 0.231 mm at 0.231 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.347 mm at 0.231 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 25 x 25 mm patch (2 x 2 pitches) around one guide-thimble feature on D40, 15 of the 17 mm thick; or an 8 x 3-pitch strip on T3 at 11 mm

## Printing it on FT-1

The 203 mm plate fits FT-1 only at about 0.23x on T3 (47 mm square, 4 mm thick), where the 1.7 mm ligaments between holes would be 0.4 mm and the thinnest web, about 1 mm between a lattice ring and its diagonal holes, 0.23 mm: both near FT-1's limit. Print a full-size patch instead: 2 x 2 pitches around one guide-thimble feature on the D40 plate (15 mm of the 17 mm thickness), or a 101 x 38 mm strip on T3 at 11 mm thick. The 4.6 mm through-holes are self-supporting with the plate flat on the bed; they show whether FT-1 can hold the 1.7 mm ligaments of a debris-filtering plate.
