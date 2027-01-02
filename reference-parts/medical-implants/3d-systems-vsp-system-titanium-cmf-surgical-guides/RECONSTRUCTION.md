# 3D Systems VSP titanium fibula cutting guide (typical shape; Ti-6Al-4V, Direct Metal Printing): reconstruction

Screwed onto the patient's fibula (or jaw) during a free-flap reconstruction, it guides the saw so the bone graft is cut to the planned segment lengths and angles, then is removed.

Catalog row `3d-systems-vsp-system-titanium-cmf-surgical-guides` in [`../catalog.md`](../catalog.md). Process LPBF (3D Systems Direct Metal Printing), material Ti-6Al-4V. **Fidelity D**: each guide is patient specific and the sources give no dimensions; the envelope is a typical fibula cutting guide and the shape a plausible one

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `3d-systems-vsp-system-titanium-cmf-surgical-guides.step`, `3d-systems-vsp-system-titanium-cmf-surgical-guides.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K192192, VSP System](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K192192.pdf) (US FDA (510(k) summary), 2020-02-26) | US-gov public record | 510(k) summary K192192: Ti-6Al-4V cutting, marking and positioning guides from the virtual plan |
| S2 | [510(k) summary K210347, VSP System](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K210347.pdf) (US FDA (510(k) summary), 2021-04-26) | US-gov public record | 510(k) summary K210347: materials and processes, Direct Metal Printing of Ti-6Al-4V |
| S3 | [510(k) summary K261826, VSP System (Titanium Palatal Splint)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261826.pdf) (US FDA (510(k) summary), 2026-06-03) | US-gov public record | 510(k) summary K261826: titanium palatal splint (not modeled) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A cylindrical saddle (wrapping 140 deg round a 15 mm bone stand-in), two flanges with 1.0 mm slots that stop short of the saddle's edges so the guide stays one piece, and three drill barrels.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 40 mm | est.: guide length along the fibula (research hints) | +-15 |
| `bone_r` | 7.5 mm | est.: radius of the cylinder standing in for the fibula (about 15 mm across) | +-2 |
| `t` | 2 mm | est.: saddle thickness (research hints) | +-1 |
| `wrap` | 140 deg | est.: angle the saddle wraps round the bone | +-30 |
| `slot_w` | 1 mm | est.: slot for a thin maxillofacial saw blade (research hints) | +-0.3 |
| `flange_t` | 5 mm | est.: flange thickness along the bone (the blade's guided depth) | +-2 |
| `flange_h` | 3.5 mm | est.: flange height above the saddle | +-2 |
| `seg` | 20 mm | est.: graft segment length between the two cuts | +-8 |
| `slot_wrap` | 100 deg | est.: angle each slot spans, leaving the saddle's edges whole so the guide is one piece | +-20 |
| `barrel_od` | 3.6 mm | est.: drill barrel | +-0.8 |
| `barrel_h` | 3 mm | est.: barrel height above the saddle | +-1 |
| `drill_d` | 1.6 mm | est.: drill hole for 1.5-2.0 mm screws | +-0.3 |

## What the evidence pins down

- patient-specific Ti-6Al-4V cutting, drilling, marking and positioning guides for maxillofacial and graft bone, made by Direct Metal Printing (S1, S2)

## Still guessed

- every dimension and the layout of slots and barrels
- **Plausible, not from evidence:** fibula guide chosen as the representative
- **Plausible, not from evidence:** saddle, flange and barrel sizes
- **Plausible, not from evidence:** two cuts 20 mm apart
- **Plausible, not from evidence:** a cylinder in place of the patient's bone surface

## Model and FT-1

- Bounding box 40.0 × 24.4 × 10.4 mm, volume 2.5 cm³ (11.0 g in Ti-6Al-4V by handbook density; 6.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.05 (up axis z, height 10.43 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.817 (up axis z, height 10.43 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.512 (up axis y, height 24.43 mm)
- Fine features: none flagged
- Full-size section that fits: The whole guide.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall). Print the whole guide standing on its saddle edges, with supports only under the flanges' overhangs, and check that a 1.0 mm slot stays open.

## Regulatory route

- Regulator: FDA 510(k) K192192 (2020-02-26); K210347 (2021-04-26)
