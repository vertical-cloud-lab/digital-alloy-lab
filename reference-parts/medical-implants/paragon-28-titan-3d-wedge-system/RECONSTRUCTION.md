# Paragon 28 TITAN 3-D Wedge, Cotton 6 mm (P03-COT-1006-S; AM Ti-6Al-4V): reconstruction

Holds a Cotton (medial cuneiform, dorsal opening) osteotomy open for flatfoot correction in place of an allograft wedge, with bone growing into it; a screw can pass through its opening across the osteotomy.

Catalog row `paragon-28-titan-3d-wedge-system` in [`../catalog.md`](../catalog.md). Process powder bed fusion (inferred from ASTM F2924; process not named), material Ti-6Al-4V. **Fidelity D**: only the 6 mm correction height is stated (S4); the footprint is a typical medial-cuneiform size and the shape follows the brochure's description (S2)

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `paragon-28-titan-3d-wedge-system.step`, `paragon-28-titan-3d-wedge-system.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K162241, TITAN 3-D Wedge System](https://www.accessdata.fda.gov/cdrh_docs/pdf16/K162241.pdf) (US FDA (510(k) summary), 2017-04-03) | US-gov public record | 510(k) summary: Ti-6Al-4V per ASTM F2924 (powder bed fusion), predicates, tests |
| S2 | [TITAN 3-D Wedge System brochure (P28-T3WS-01 Rev D)](https://paragon28.com/app/uploads/2023/12/P28-T3WS-01-RevD.pdf) (Paragon 28, 2023-12) | copyrighted, cited only | brochure p. 2: dorsal-to-plantar taper of the Cotton wedge, spikes on both faces, central screw opening, smooth back face; screws 3.5 and 4.0 mm |
| S3 | [TITAN 3-D Wedge System surgical technique guide (P03-STG-1001 Rev F, CE marked)](https://paragon28.com/app/uploads/2026/02/P03-STG-1001_RevF_TITAN3DWedgeSystem_STG_CEMarked.pdf) (Paragon 28, 2026-02) | copyrighted, cited only | technique guide: Cotton 5-8 mm and Evans 6-12 mm corrections, screw passed through the opening |
| S4 | [GUDID records for TITAN 3-D Wedge System (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"TITAN 3-D Wedge System") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID P03-COT-1006-S 'TITAN 3-D Wedge, Cotton, 6mm': the modeled size (thick-end height) |
| S5 | [510(k) summary K231496, TITAN 3-D Wedge System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K231496.pdf) (US FDA (510(k) summary), 2023-08-22) | US-gov public record | MR safety testing for the same wedges |
| S6 | [Paragon 28 launches 12 titanium wedges to address flatfoot deformities](https://www.odtmag.com/contents/view_breaking-news/2017-04-07/paragon-28-launches-12-titanium-wedges-to-address-flatfoot-deformities/) (ODT Magazine, 2017-04-07) | copyrighted, cited only | Launch news |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.wedge (thin plantar end at -x, thick dorsal end at +x) with a U-shaped opening cut from the plantar end; V grooves cut across both bone faces in two directions leave pyramidal spikes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `t_big` | 6 mm | S4 GUDID P03-COT-1006-S (stated 6 mm; the correction height at the dorsal end) | +-0.2 |
| `t_small` | 1.5 mm | est.: thin plantar edge of an opening wedge, about a quarter of the dorsal height | +-1 |
| `L` | 18 mm | est.: dorsal-to-plantar depth, a typical medial-cuneiform osteotomy (research hints) | +-3 |
| `W` | 14 mm | est.: width across the cuneiform (research hints) | +-3 |
| `screw_d` | 4 mm | S2/S3 (stated): the opening passes a 3.5 or 4.0 mm Mini-Monster screw | exact |
| `slot_w` | 5 mm | est.: opening width, the 4.0 mm screw plus clearance | +-1 |
| `slot_l` | 9 mm | est.: opening length from the plantar end, about half the depth (S2 photo shows two legs) | +-3 |
| `corner_r` | 2 mm | est.: rounded corners in plan | +-1 |
| `spike_pitch` | 2 mm | est.: spike spacing on the bone faces (S2 shows spikes; size not stated) | +-0.5 |
| `spike_h` | 0.6 mm | est.: spike height | +-0.3 |

## What the evidence pins down

- Cotton wedge, 6 mm correction (S4)
- taper, spikes on both faces, smooth back face, central screw opening for a 3.5 or 4.0 mm screw (S2, S3)
- Ti-6Al-4V per ASTM F2924 (S1)

## Still guessed

- footprint and thin-end height
- the scaffold's cell, strut and pore sizes (not published)
- **Plausible, not from evidence:** 18 x 14 mm footprint
- **Plausible, not from evidence:** thin-end height
- **Plausible, not from evidence:** opening size
- **Plausible, not from evidence:** spike size and pitch
- **Plausible, not from evidence:** the open scaffold is drawn solid in the envelope

## Model and FT-1

- Bounding box 18.0 × 14.0 × 6.0 mm, volume 0.7 cm³ (2.9 g in Ti-6Al-4V by handbook density; 1.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.83 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.69 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.07 (up axis y, height 14.0 mm)
- Fine features: none flagged
- Full-size section that fits: The whole wedge, on its side.

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print the whole wedge lying on a trapezoidal side face, so both spiked faces build as walls without support.

## Regulatory route

- Regulator: FDA 510(k) K162241 (2017-04-03); K231496 (2023-08-22)
