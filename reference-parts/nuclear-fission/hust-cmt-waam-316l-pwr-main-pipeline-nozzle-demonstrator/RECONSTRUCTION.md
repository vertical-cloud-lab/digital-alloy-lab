# 316L branch nozzle deposited by CMT wire-arc AM directly on a curved PWR main-pipeline section (feasibility demonstrator): reconstruction

Branch nozzle on a PWR reactor coolant main pipeline, grown in place by wire-arc AM to avoid forging and welding a separate nozzle (S1, est. role)

Catalog row `hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator` in [`../catalog.md`](../catalog.md). Process WAAM (CMT wire-arc DED) on a non-planar spatial path, material 316L. **Fidelity D**: Only the abstract is public (S1); it gives no dimension of the pipe or the nozzles. The model is a typical-class branch nozzle stub grown on a section of a PWR hot-leg-sized pipe, as the research row suggests.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator.step`](hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator.step), [`hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator.stl`](hust-cmt-waam-316l-pwr-main-pipeline-nozzle-demonstrator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fabrication of 316L nuclear nozzles on the main pipeline with large curvature by CMT wire arc additive manufacturing and self-developed slicing algorithm](https://doi.org/10.1016/j.msea.2021.141539) (Huazhong University of Science and Technology; Materials Science and Engineering: A, vol. 820, article 141539 (Elsevier), 2021-07) | copyrighted, cited only | abstract (read via the Semantic Scholar record): 316L nozzles deposited directly on a large-curvature PWR main pipeline by WAAM-CMT; delta-ferrite fractions; 25 C and 350 C tensile results vs ASTM A370 |
| S2 | [OpenAlex work record for DOI 10.1016/j.msea.2021.141539](https://api.openalex.org/works/doi:10.1016/j.msea.2021.141539) (OpenAlex, 2021-06-04) | CC0 (metadata) | institutions (Huazhong University of Science and Technology; State Key Laboratory of Materials Processing and Die & Mould Technology) and online publication date 2021-06-04 |
| S3 | [A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors](https://doi.org/10.3390/cryst12070918) (Nuclear Power Institute of China (Crystals 2022, 12, 918, MDPI), 2022-06-28) | CC BY 4.0 | Section 2, p. 3: cites this work as WAAM fabrication of 316L nuclear nozzles on a large-curvature PWR pipe with a self-developed slicing algorithm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 60 deg, 360 mm long arc of a hot-leg-sized pipe wall (736.6 mm ID, 63.5 mm wall) with a 90 mm OD, 15 mm wall nozzle stub standing 80 mm on the crown. The nozzle solid runs 10 mm into the pipe wall so the two are one solid, and its bore is cut only above the pipe's outer surface, so the bottom of the bore follows the saddle-shaped surface the first CMT layers were laid on. All sizes are typical-class estimates (S1 is abstract-only).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pipe_id` | 736.6 mm | est.: typical 3-loop PWR hot leg (29 in ID); the paper's pipe size is not known from the abstract (S1) — main pipeline inside diameter | +-150 (could be a reduced mock-up) |
| `pipe_wall` | 63.5 mm | est.: typical PWR main coolant pipe wall (about 2.5 in) — main pipeline wall thickness | +-25 |
| `nozzle_od` | 90 mm | est.: small branch nozzle plausible for a laboratory WAAM feasibility build — nozzle outside diameter | +-50 |
| `nozzle_h` | 80 mm | est. — nozzle height above the pipe crown | +-50 |
| `nozzle_wall` | 15 mm | est.: several CMT bead widths — nozzle wall thickness | +-8 |
| `seg_len` | 360 mm | est.: pipe section about two nozzle diameters either side of the nozzle (research row) — length of the pipe section modeled | +-100 |
| `seg_angle` | 60 deg | est.: only a 60 deg arc of the pipe wall around the crown is modeled, to keep the nozzle legible; the specimen may be a full pipe ring or a reduced mock-up — arc of the pipe wall modeled | +-60 |
| `fuse_depth` | 10 mm | est.: the nozzle solid is run 10 mm into the pipe wall so the deposit and the pipe are one solid (no bore through the pipe wall is stated) — nozzle overlap into the pipe wall (modeling only) | +-5 |

## What the evidence pins down

- 316L nozzles deposited directly on the outer surface of a large-curvature PWR main pipeline by CMT WAAM with a self-developed spatial slicing path (S1)
- studied as deposited: delta-ferrite fractions, no hot cracks, tensile at 25 C and 350 C above the ASTM A370 criteria (S1)

## Still guessed

- every dimension: pipe and nozzle sizes, nozzle count and spacing, whether the pipe is full size or a mock-up
- "large curvature" in the title suggests a pipe that is small relative to the nozzle, or a bend; on the hot-leg-sized pipe drawn here the saddle under the nozzle is only 2.4 mm deep
- whether the pipe wall is bored through under the nozzle (not stated; drawn solid)
- wire-arc bead texture on the nozzle (not modeled)
- **Plausible, not from evidence:** pipe 736.6 mm ID with a 63.5 mm wall (a typical 3-loop PWR hot leg)
- **Plausible, not from evidence:** nozzle 90 mm OD, 15 mm wall, 80 mm tall, one per specimen, on the crown
- **Plausible, not from evidence:** a 60 deg arc of the pipe wall, 360 mm long, standing for the pipe the nozzles were deposited on

## Model and FT-1

- Bounding box 360.0 × 431.8 × 192.8 mm, volume 9862.5 cm³ (78406.9 g in 316L by handbook density; 26332.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0637x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.057 (up axis z, height 192.84 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0637 (up axis z, height 192.84 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0417 (up axis x, height 360.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 35 mm piece of the nozzle wall where it meets the pipe (15 mm wall on a curved base), 15 mm tall, on D40

## Printing it on FT-1

The demonstrator is hundreds of millimeters across, far beyond FT-1, and it is a wire-arc part: its 15 mm walls and bead texture come from a process FT-1 does not use. If a coupon is wanted, print a full-size 35 mm piece of the nozzle wall on its curved base on D40 to compare LPBF 316L with the as-deposited WAAM structure reported in S1.
