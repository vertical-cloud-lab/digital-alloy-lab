# Patient-specific titanium skull cap, dachshund (Guelph OVC / ADEISS; typical dachshund skull): reconstruction

Replaces the dorsal skull of a dachshund after removal of a multilobular osteochondrosarcoma, protecting the brain; it fit without shaping (S1).

Catalog row `adeiss-ovc-patches-dachshund-titanium-cranial-plate` in [`../catalog.md`](../catalog.md). Process metal 3D printing at ADEISS (likely LPBF), material titanium (grade not stated; drawn as Ti-6Al-4V). **Fidelity D**: stated: about 70 % of the top of the skull, fit without shaping (S1). The skull size, curvature, thickness and holes are estimated from a typical dachshund; no dimension of the plate was found.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`adeiss-ovc-patches-dachshund-titanium-cranial-plate.step`](adeiss-ovc-patches-dachshund-titanium-cranial-plate.step), [`adeiss-ovc-patches-dachshund-titanium-cranial-plate.stl`](adeiss-ovc-patches-dachshund-titanium-cranial-plate.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3-D printing research opens new possibilities for cancer surgeries](https://www.uoguelph.ca/news/archive/2018/09/3d-printing-research-opens-new-possibilities-for-cancer-surgeries) (University of Guelph news, 2018-09-24) | copyrighted | text only; quotes: about 70 per cent of the top surface / asleep for about five hours / fit into place perfectly |
| S2 | [Ontario researchers 3D-print piece of new skull for dog with cancer (search snippet)](https://amp.cbc.ca/lite/story/1.4835250) (CBC News / Canadian Press, 2018-09) | copyrighted | search snippet only; quotes: It took two hours to map out the plans and send them to the printer, and within two weeks, the titanium skull cap was ready. |
| S3 | [Schedule feasibility and workflow for additive manufacturing of titanium plates for cranioplasty in canine skull tumors](https://doi.org/10.1186/s12917-020-02343-1) (BMC Vet Res 16:180 (James J, Oblak ML, zur Linden AR, et al.), 2020-06-06) | CC BY 4.0 | workflow and plate CAD for 3 dogs (see row adeiss-ovc-canine-cranioplasty-ti64-plate-workflow); quotes: Total planning time was approximately 2 h with a manufacturing time of 2 weeks |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the coverage (about 70 % of the top of the skull); the skull top is assumed 95 x 52 mm, so the plan
   outline is an ellipse scaled by sqrt(0.7).
2. The surface is a cylinder (R 26 mm, across) intersected with a sphere (R 65 mm, along), as a 1.2 mm shell.
3. Sixteen 2.0 mm holes sit around the edge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `skull_len` | 95 mm | est.: dorsal length of the cranium plus frontal region of a dachshund skull | +-15 % |
| `skull_wid` | 52 mm | est.: width over the zygomatic region of a dachshund | +-15 % |
| `frac` | 0.7 fraction | S1 (stated): about 70 % of the top surface of the skull | +-0.1 |
| `Rc` | 26 mm | est.: transverse radius of a dachshund calvarium | +-20 % |
| `Rs` | 65 mm | est.: sagittal radius | +-25 % |
| `t` | 1.2 mm | est.: plate thickness (not stated) | +-0.5 mm |
| `n_holes` | 16 count | est.: screw holes around the edge | +-5 |
| `hole_d` | 2 mm | est.: 1.5-2.0 mm CMF screw clearance | +-0.4 mm |

## What the evidence pins down

- covers about 70 % of the top surface of the skull (S1)

## Still guessed

- skull size
- plate thickness
- outline
- screw count and size
- **Plausible, not from evidence:** a double-curved cap (cylinder x sphere) standing in for the CT-derived skull surface
- **Plausible, not from evidence:** an elliptic outline (70 % of the area of an assumed 95 x 52 mm skull top)
- **Plausible, not from evidence:** 16 screw holes around the edge

## Model and FT-1

- Bounding box 79.5 × 43.5 × 15.1 mm, volume 3.7 cm³ (None g in titanium (grade not stated; drawn as Ti-6Al-4V) by handbook density; 9.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.729x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.729 (up axis z, height 15.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.45 (up axis z, height 15.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.262 (up axis z, height 15.09 mm)
- Fine features: none flagged
- Full-size section that fits: the cap at 0.6x, or its rear half at full size

## Printing it on FT-1

About 79 x 43 x 15 mm at full size; does not fit FT-1 whole, so print at 0.73x on the T3 plate or print a
half. Shell and holes are above the 0.40 and 0.8 mm lines.
