# Patient-specific porous titanium scaffold with integrated plate for an antebrachial defect in a dog (Utrecht University; mean-size drawing): reconstruction

Bridges a bone defect in a dog's forearm too large to heal: a porous titanium scaffold pressed into the gap (with a tunnel for bone graft or BMP) and held by plates; in the second dog the plate was printed as part of the scaffold. Micro-CT of one implant showed bone bridging through the tunnel (S1).

Catalog row `utrecht-canine-porous-titanium-antebrachial-scaffold` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: stated (S1): 70 % porosity, 500-600 um pores, dodecahedron unit cell, an inner scaffold tunnel, a plate designed into the scaffold in dog 2. Not stated and estimated: the defect length, scaffold diameter, tunnel size, plate size and holes. The lattice is drawn at about three times the real pore size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`utrecht-canine-porous-titanium-antebrachial-scaffold.step`](utrecht-canine-porous-titanium-antebrachial-scaffold.step), [`utrecht-canine-porous-titanium-antebrachial-scaffold.stl`](utrecht-canine-porous-titanium-antebrachial-scaffold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive titanium manufacturing to repair critically sized antebrachial bone defects in two dogs](https://doi.org/10.1055/s-0043-1769011) (Janssens S, Willemsen K, Magre J, Meij B, VCOT Open 6(1):e75-e83, 2023) | CC BY 4.0 | press-fit porous titanium, 70 % porous, 500-600 um pores, dodecahedron unit cell; inner scaffold tunnel; dog 1 held by two plates, dog 2 with a titanium plate designed into the scaffold; (abstract and snippets read; the full text was not reachable) |
| S2 | [Active materials for 3D printing in small animals: current modalities and future directions for orthopedic applications](https://www.mdpi.com/1422-0067/23/3/1045) (Int J Mol Sci 23(3):1045, 2022) | CC BY 4.0 | review text naming the same ulnar implant as selective laser melted porous Ti-6Al-4V |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives 70 % porosity and 500-600 um pores in a dodecahedron lattice, plus an inner tunnel; sizes are not in the
   abstract, so a 40 x 14 mm scaffold with a 4 mm tunnel is drawn.
2. Three orthogonal channel arrays at a coarse 1.6 mm pitch (1.0 mm channels) stand in for the lattice; 70 % porosity
   needs channel width about 0.63 of the pitch.
3. A 0.8 mm skin and 3 mm solid end rings bound the lattice; an 8 x 2.2 mm plate with two 2.5 mm holes beyond each
   end is united to one side (dog 2's integrated plate).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pore` | 0.55 mm | S1 (stated 500-600 um pores); drawn at a coarse pitch, see cell | +-0.05 mm |
| `porosity` | 70 % | S1 (stated 70 % porous) | exact |
| `length` | 40 mm | est.: critical-size antebrachial defect, not stated (catalog row) | +-50 % |
| `dia` | 14 mm | est.: scaffold outer diameter for a medium-to-large dog ulna | +-40 % |
| `tunnel` | 4 mm | est.: inner scaffold tunnel for graft or BMP (S1 states the tunnel, not its size) | +-2 mm |
| `cell` | 1.6 mm | est.: drawn cell pitch, about 2.9x the real pore size, so the model stays small; the real cell is a dodecahedron at 0.87 mm-scale pitch (70 % porosity with 0.55 mm pores) | +-0.3 mm |
| `channel` | 1 mm | est.: drawn channel width at the coarse pitch (about 70 % porosity is 0.63 of the pitch) | +-0.2 mm |
| `plate_w` | 8 mm | est.: 2.4 mm-class locking plate width | +-1.5 mm |
| `plate_t` | 2.2 mm | est.: plate thickness | +-0.5 mm |
| `plate_ext` | 18 mm | est.: plate length beyond each scaffold end | +-6 mm |
| `plate_holes` | 2 count | est.: screw holes per plate end | +-1 |
| `hole` | 2.5 mm | est.: 2.4 mm locking screw hole | +-0.2 mm |

## What the evidence pins down

- 70 % porosity, 500-600 um pores, dodecahedron cell, inner tunnel, integrated plate (S1)

## Still guessed

- length, diameter and tunnel size
- plate size and hole count
- the real lattice cell
- **Plausible, not from evidence:** a straight cylindrical scaffold; the real ones follow each dog's defect
- **Plausible, not from evidence:** a representative cubic channel lattice at a 1.6 mm pitch with 1.0 mm channels instead of the real 0.55 mm pores in dodecahedron cells
- **Plausible, not from evidence:** a 0.8 mm skin and 3 mm solid end rings; plate of 8 x 2.2 mm with two holes beyond each end

## Model and FT-1

- Bounding box 14.0 × 15.6 × 76.0 mm, volume 4.6 cm³ (20.4 g in Ti-6Al-4V by handbook density; 12.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis x, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.471 (up axis x, height 14.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.274 (up axis x, height 14.0 mm)
- Fine features: smallest channel/hole 0.786 mm at 0.786 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole scaffold with its plate at full size (about 76 x 14 x 17 mm)

## Printing it on FT-1

The scaffold and plate are about 76 mm long and 17 mm across: lay them on the T3 plate (11 mm tall limits this to
a half section; print the scaffold standing at 40 mm only on bigger beds). The 1.0 mm channels and 0.8 mm skin are
above FT-1's lines; the real 0.55 mm pores are not, so this is a coarse stand-in.
