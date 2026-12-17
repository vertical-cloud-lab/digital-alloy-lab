# Additive Orthopaedics Locking Lattice plate (55 mm, six locking holes, AM Ti-6Al-4V ELI): reconstruction

A bone plate screwed across a foot or ankle fusion or fracture with locking screws; the open web lowers stiffness and lets tissue grow through.

Catalog row `additive-orthopaedics-locking-lattice-plate` in [`../catalog.md`](../catalog.md). Process additive manufacturing (process not named), material Ti-6Al-4V ELI. **Fidelity D**: the sources give no dimensions; the envelope is a typical size for this kind of implant and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `additive-orthopaedics-locking-lattice-plate.step`, `additive-orthopaedics-locking-lattice-plate.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K170214 Locking Lattice Plate](https://www.accessdata.fda.gov/cdrh_docs/pdf17/K170214.pdf) (FDA, 2017-04-13) | US-gov public record | 510(k) summary: Ti-6Al-4V ELI plates and screws, additive |
| S2 | [510(k) summary K183011 Patient Specific 3D Locking Lattice Plates](https://www.accessdata.fda.gov/cdrh_docs/pdf18/K183011.pdf) (FDA, 2019-01-10) | US-gov public record | patient-specific plates 30-80 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded bar with six through holes and open windows between them for the lattice web.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 55 mm | S2 midpoint of the stated 30-80 mm range (est.) | +-25 |
| `W` | 12 mm | est.: plate width | +-2 |
| `t` | 2.5 mm | est.: plate thickness | +-0.5 |
| `n_holes` | 6 count | est.: locking holes | +-2 |
| `hole_d` | 3.4 mm | est.: locking hole for about 3.5 mm screws | +-0.5 |
| `web_w` | 3 mm | est.: lattice web window width | +-1 |

## What the evidence pins down

- Ti-6Al-4V ELI, additively manufactured, patient-specific plates 30-80 mm (S1, S2)

## Still guessed

- width, thickness, hole count and diameter, the lattice pattern
- **Plausible, not from evidence:** width and thickness
- **Plausible, not from evidence:** six holes
- **Plausible, not from evidence:** web windows as the lattice
- **Plausible, not from evidence:** flat plate (no contour)

## Model and FT-1

- Bounding box 55.0 × 12.0 × 2.5 mm, volume 1.4 cm³ (6.2 g in Ti-6Al-4V ELI by handbook density; 3.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.99 (up axis z, height 2.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.65 (up axis z, height 2.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.378 (up axis z, height 2.5 mm)
- Fine features: none flagged
- Full-size section that fits: The whole plate, flat.

## Printing it on FT-1

Fits FT-1 at full size flat (55 x 12 x 2.5 mm).

## Regulatory route

- Regulator: FDA 510(k) K170214 (2017-04-13); K183011 (2019-01-10)
