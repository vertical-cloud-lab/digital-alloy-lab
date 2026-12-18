# Patient-specific porous titanium ulnar scaffold with a printed caudal plate (Utrecht University, dog 2; mean-size drawing): reconstruction

Bridges a bone defect in a dog's forearm too large to heal: a porous titanium scaffold pressed into the gap (with a tunnel for bone graft or BMP) and held by plates; in the second dog the plate was printed as part of the scaffold. Micro-CT of one implant showed bone bridging through the tunnel (S1).

Catalog row `utrecht-canine-porous-titanium-antebrachial-scaffold` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: S1, read in full, states the 70 % porosity, 500-600 um pores and dodecahedron cell, dog 2's defect (about 12 mm), and that its implant joined the porous part to a printed 6-hole 2.7 mm plate on the caudal side, fixed with five 2.7 mm and two 2.4 mm screws (two through the porous part). Its shape is shown only in a render and in radiographs without a scale, so the scaffold's section, the plate's width, thickness and hole spacing are estimated. Dog 1's implant (stated 20 x 18 mm, two central canals) is not drawn: its photo and micro-CT do not fix its third dimension. The lattice is drawn at about three times the real pore size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utrecht-canine-porous-titanium-antebrachial-scaffold.step`](utrecht-canine-porous-titanium-antebrachial-scaffold.step), [`utrecht-canine-porous-titanium-antebrachial-scaffold.stl`](utrecht-canine-porous-titanium-antebrachial-scaffold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive titanium manufacturing to repair critically sized antebrachial bone defects in two dogs](https://doi.org/10.1055/s-0043-1769011) (Janssens S, Willemsen K, Magre J, Meij B, VCOT Open 6(1):e75-e83, 2023) | CC BY 4.0 | full text read in Utrecht University's repository copy: both implants press-fit porous Ti-6Al-4V ELI (grade 23), 70 % porous, 500-600 um pores, dodecahedron unit cell, printed on a 3D Systems ProX DMP 320; dog 1's implant 20 mm long and 18 mm wide with two central canals for graft (Fig. 2A photo, Fig. 2D micro-CT), held by two commercial plates; dog 2's defect about 12 mm, its implant a porous bridging part (one graft hole, two holes for 2.4 mm screws) joined to a printed 6-hole 2.7 mm plate on the caudal side, fixed with five 2.7 mm and two 2.4 mm screws (Fig. 4B render, Fig. 5A), polished and HIP-treated |
| S2 | [Active materials for 3D printing in small animals: current modalities and future directions for orthopedic applications](https://www.mdpi.com/1422-0067/23/3/1045) (Int J Mol Sci 23(3):1045, 2022) | CC BY 4.0 | review text naming the same ulnar implant as selective laser melted porous Ti-6Al-4V |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 70 % porosity and 500-600 um pores in a dodecahedron lattice, dog 2's 12 mm defect, and the printed
   6-hole 2.7 mm caudal plate with five 2.7 mm and two 2.4 mm screws. A 12 x 14 mm scaffold with a 4 mm graft hole is
   drawn.
2. Three orthogonal channel arrays at a coarse 1.6 mm pitch (1.0 mm channels) stand in for the lattice; 70 % porosity
   needs channel width about 0.63 of the pitch.
3. A 0.8 mm skin and 3 mm solid end rings bound the lattice. An 8 x 2.5 mm plate along one side carries five 2.9 mm
   holes at a 7 mm pitch, two beyond one end of the scaffold and three beyond the other (Fig. 4B's layout; its sixth
   hole, over the scaffold, is not drawn), and two 2.5 mm holes for the 2.4 mm screws pass through plate and scaffold.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pore` | 0.55 mm | S1 (stated 500-600 um pores); drawn at a coarse pitch, see cell | +-0.05 mm |
| `porosity` | 70 % | S1 (stated 70 % porous) | exact |
| `length` | 12 mm | S1 (stated): dog 2's defect was about 12 mm | +-2 mm |
| `dia` | 14 mm | est.: scaffold outer diameter for a medium-to-large dog ulna | +-40 % |
| `tunnel` | 4 mm | est.: the porous part's central graft hole (S1 states one hole, not its size) | +-2 mm |
| `cell` | 1.6 mm | est.: drawn cell pitch, about 2.9x the real pore size, so the model stays small; the real cell is a dodecahedron at 0.87 mm-scale pitch (70 % porosity with 0.55 mm pores) | +-0.3 mm |
| `channel` | 1 mm | est.: drawn channel width at the coarse pitch (about 70 % porosity is 0.63 of the pitch) | +-0.2 mm |
| `plate_w` | 8 mm | est.: width of a 2.7 mm-system plate (S1 states a 6-hole 2.7 mm plate) | +-1.5 mm |
| `plate_t` | 2.5 mm | est.: plate thickness | +-0.5 mm |
| `plate_holes` | 6 count | S1 (stated): a 6-hole plate; Fig. 4B shows two holes beyond one end of the porous part, one over it and three beyond the other (the one over it is not drawn) | exact |
| `hole_pitch` | 7 mm | est.: hole spacing | +-1.5 mm |
| `hole` | 2.9 mm | est.: clearance for S1's 2.7 mm screws | +-0.2 mm |
| `hole_24` | 2.5 mm | est.: clearance for the two 2.4 mm screws S1 says pass through the porous part | +-0.2 mm |

## What the evidence pins down

- 70 % porosity, 500-600 um pores, dodecahedron cell (S1)
- a defect of about 12 mm; a printed 6-hole 2.7 mm plate on the caudal side, two holes for 2.4 mm screws and one graft hole in the porous part (S1)

## Still guessed

- the scaffold's section and the graft hole's size
- the plate's width, thickness and hole spacing
- the real lattice cell
- **Plausible, not from evidence:** a straight cylindrical scaffold, 14 mm across; the real one follows the dog's ulna
- **Plausible, not from evidence:** a representative cubic channel lattice at a 1.6 mm pitch with 1.0 mm channels instead of the real 0.55 mm pores in dodecahedron cells
- **Plausible, not from evidence:** a 0.8 mm skin and 3 mm solid end rings; an 8 x 2.5 mm plate with holes at a 7 mm pitch

## Model and FT-1

- Bounding box 14.0 × 15.9 × 50.0 mm, volume 2.1 cm³ (9.2 g in Ti-6Al-4V by handbook density; 5.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis x, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.715 (up axis x, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.415 (up axis x, height 14.0 mm)
- Fine features: smallest channel/hole 0.786 mm at 0.786 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the 12 mm scaffold alone, standing on its end on the D25 bed at full size; the whole implant (50 x 15.9 x 14 mm) is over T3's 11 mm height in every orientation, so print it at 0.79x

## Printing it on FT-1

The implant is 50 mm long, 14 mm across the scaffold and 15.9 mm deep with the plate, so it is over T3's 11 mm height
in every orientation (0.79x fits). The scaffold alone (12 mm long, 14 mm across) stands on the D25 bed at full size. The 1.0 mm channels and 0.8 mm skin are above FT-1's lines; the
real 0.55 mm pores are not, so this is a coarse stand-in.
