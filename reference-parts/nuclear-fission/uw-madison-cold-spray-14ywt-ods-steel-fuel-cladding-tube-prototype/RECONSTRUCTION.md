# Freestanding ODS ferritic steel (14YWT) fuel cladding tube made by cold spray, prototype: reconstruction

Fuel rod cladding tube for Generation IV reactors: holds the fuel and fission products at higher temperature and radiation damage than LWR cladding sees (S1)

Catalog row `uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype` in [`../catalog.md`](../catalog.md). Process cold spray (solid-state powder deposition), freestanding tube in a single pass, then heat treated, material ODS steel (14YWT). **Fidelity C**: The 1.2 mm wall is stated (S1). Length and outside diameter are scaled from S1 Fig. 1, a photo of the tube lying on a ruler whose inch and centimeter scales can be told apart by their 2.54:1 spacing even though the digits are not legible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype.step`](uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype.step), [`uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype.stl`](uw-madison-cold-spray-14ywt-ods-steel-fuel-cladding-tube-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Development of Innovative Manufacturing Approach for Oxide-Dispersion Strengthened (ODS) Steel Cladding Tubes using a Low Temperature Spray Process (Advanced Methods for Manufacturing Newsletter, Issue 12, pp. 8-10)](https://www.energy.gov/sites/default/files/2021/02/f82/ne-amm-newletter-sep-2020.pdf) (University of Wisconsin-Madison with University of California-Berkeley, Oak Ridge National Laboratory and Los Alamos National Laboratory / US DOE Office of Nuclear Energy NEET AMM program, 2020-09) | copyrighted, cited only | p. 8-9 text: cold-spray-manufactured 14YWT ODS steel tube and flats, ~1.2 mm wall in a single pass, 0.03% porosity, post-deposition heat treatment 800-1100 C, heavy-ion irradiation to 110 dpa at 500 C, FeCrAl and Cr cold-spray coatings in development; Fig. 1 photo of the tube and flats next to a ruler and an SEM cross-section of the tube wall (200 um scale bar); Fig. 2 TEM images as-deposited and after 1100 C / 1 h |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain tube: the stated 1.2 mm wall, with the length and outside diameter read off S1 Fig. 1 against the ruler under the tube. The ruler's upper and lower scales are 2.54:1 apart (137 and 54 px per major division in a 4x copy), so one is inches and the other centimeters with mm labels; the tube spans 8.2 in (208 mm) and is about 11 mm across.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 1.2 mm | S1 p. 8 (stated, "about 1.2 mm", achieved in a single pass) — wall thickness | +-0.2 |
| `length` | 208 mm | S1 Fig. 1 photo, scaled from the ruler under the tube: its two scales are 2.54:1 apart, so inch and centimeter; the tube spans 8.2 in (about 1120 px at 137 px per inch in a 4x copy) — tube length | +-6 |
| `od` | 11 mm | S1 Fig. 1 photo, same ruler: the tube is about 59 px tall in the 4x copy at 5.4 px per mm (edges blurred by about 1.5 mm at the published resolution) — outside diameter (the research row estimated 9.5 mm) | +-1.5 |

## What the evidence pins down

- freestanding straight tube with a uniform wall of about 1.2 mm (S1)
- about 208 mm long and 11 mm outside diameter (S1 Fig. 1, ruler-scaled)
- 14YWT ODS ferritic steel from gas-atomized powder; heat treated at 800-1100 C after deposition (S1)

## Still guessed

- outside diameter +-1.5 mm (blurred edges in a 344 px wide published figure)
- wall uniformity and ovality
- the ODS flats in the same figure are not modeled
- **Plausible, not from evidence:** square-cut plain ends (no end plugs or chamfers are visible at the published resolution)

## Model and FT-1

- Bounding box 208.0 × 11.0 × 11.0 mm, volume 7.7 cm³ (59.9 g in ODS steel (14YWT) by handbook density; 20.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.545x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.545 (up axis z, height 11.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.172 (up axis z, height 11.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0999 (up axis z, height 11.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 15 mm long ring of the tube standing on D40, or a 100 mm length lying on T3 (11 mm tall)

## Printing it on FT-1

The 208 mm tube fits FT-1 whole only at about 0.55x on T3, where the 1.2 mm wall would be 0.65 mm. Full size, a 100 mm length lying on the T3 plate is just 11 mm tall (the plate's limit), or a ring stands on D40. Printing it tests a thin-walled cladding geometry in LPBF, not the cold-spray route; FT-1 has no ODS powder, so use 316L.
