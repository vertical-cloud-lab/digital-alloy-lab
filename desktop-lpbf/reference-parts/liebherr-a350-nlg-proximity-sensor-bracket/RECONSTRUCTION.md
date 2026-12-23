# A350 NLG proximity sensor bracket (inverted-U AM design, sized by estimate): reconstruction

Holds the proximity sensor that detects gear position on the A350 nose landing gear; first titanium AM system part qualified on an Airbus aircraft.

Catalog row `liebherr-a350-nlg-proximity-sensor-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: topology from Liebherr's own render of the AM design (S2): an inverted U with a top strap carrying three holes, two curved sculpted legs and feet with one and two bolt lugs. Nothing is stated: the image has no scale object, so the proportions are read off the render and the size (height 70 mm, +-50 %) is estimated by reading the feet's 5 to 8 px holes as #10 clearance holes. Web and lip thicknesses, hole sizes and the foot orientation are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`liebherr-a350-nlg-proximity-sensor-bracket.step`](liebherr-a350-nlg-proximity-sensor-bracket.step), [`liebherr-a350-nlg-proximity-sensor-bracket.stl`](liebherr-a350-nlg-proximity-sensor-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Liebherr-Aerospace starts serial production of 3D printed components](https://www.aviationpros.com/aircraft-maintenance-technology/aircraft-technology/maintenance-providers/accessory-maintenance/press-release/12440689/liebherr-aerospace-transportation-sas-liebherr-aerospace-starts-serial-production-of-3d-printed-components) (Liebherr, 2019-01-17) | copyrighted, cited only | context and stated facts only; no image committed |
| S2 | [Liebherr-Aerospace Starts Serial Production of 3D Printed Components (press information, with the image liebherr-aerospace-sensor-bracket-nose-landing-gear.jpg)](https://www-assets.liebherr.com/media/bu-media/lhbu-corp/news/corp_news_2019/corp_01_23/corp_f_2019_01_17/liebherr-press-information-liebherr-start-3d-printed-series-production-jan2019.pdf) (Liebherr-Aerospace & Transportation SAS, 2019-01) | copyrighted, cited only (image kept in the private cache) | topology (inverted U, top strap with three holes, curved sculpted legs, feet with one and two bolt lugs) and proportions; stated weight reduction -29 % and stiffness increase 100 % versus the conventional design |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Inverted U drawn from Liebherr's render (S2): a 56 x 14 x 3.5 mm top strap with three 4.2 mm holes, two legs swept as circular arcs from the strap ends down and outward to the feet (5 mm outward bow), each a channel with a 2.5 mm web outside and 4.5 x 2 mm lips along both edges, widening from 14 to 24 mm deep, and flat feet with one 5 mm hole (left) and two (right). All sizes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 70 mm | est.: Liebherr's render (S2) has no scale object; reading the feet's bolt holes (5 to 8 px) as #10 clearance holes gives about 0.85 mm/px and a height near 70 mm; the hole size itself is assumed | +-50 % |
| `strap_l` | 56 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height; strap about 0.8 of the height | +-50 % |
| `strap_d` | 14 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height | +-50 % |
| `strap_t` | 3.5 mm | est.: plausible, no published value | +-50 % |
| `strap_hole` | 4.2 mm | est.: plausible, no published value; three equal holes in a row as in S2 (#8 clearance assumed) | +-30 % |
| `strap_pitch` | 13 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height | +-50 % |
| `foot_span` | 84 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height; left foot hole to right foot holes about 1.2 times the height | +-50 % |
| `leg_bow` | 5 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height; legs bow outward | +-60 % |
| `leg_web` | 2.5 mm | est.: plausible, no published value | +-50 % |
| `lip_h` | 4.5 mm | est.: plausible, no published value; S2 shows raised edges on the legs, read as stiffening lips | +-60 % |
| `lip_t` | 2 mm | est.: plausible, no published value | +-50 % |
| `foot_d` | 24 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height; the legs widen toward the feet | +-50 % |
| `foot_t` | 4 mm | est.: plausible, no published value | +-50 % |
| `bolt_dia` | 5 mm | est.: #10 clearance assumed for the feet (S2 shows one hole on the left foot, two on the right) | +-30 % |
| `lug_r` | 6.5 mm | est.: plausible, no published value | +-40 % |
| `lug_dy` | 8 mm | est.: proportion read off Liebherr's render of the AM design (S2, 425 x 195 px image, no scale object), scaled to the estimated height; the right foot holes sit one behind the other | +-50 % |

## What the evidence pins down

- Liebherr shows the AM design next to the conventional machined bracket and states -29 % weight and 100 % more stiffness (S2); the A350 XWB nose landing gear brackets were the first Airbus system parts qualified for printed titanium, in serial production from January 2019 (S1, S2)

## Still guessed

- all dimensions (no scale object in S2); the leg cross-section (read as a web with edge lips); the feet are drawn flat with vertical bolts, though S2 may show them inclined; the use of the three strap holes (sensor and its screws assumed)
- **Plausible, not from evidence:** inverted-U bracket with a three-hole top strap, curved channel legs (2.5 mm web, 2 mm lips) and two bolted feet, in the proportions of the S2 render

## Model and FT-1

- Bounding box 97.0 × 29.0 × 70.0 mm, volume 15.3 cm³ (67.8 g in Ti-6Al-4V by handbook density; 40.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.38x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.38 (up axis y, height 28.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.331 (up axis y, height 28.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.213 (up axis z, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top strap (56 x 14 x 3.5 mm) with its three holes and the first 6 mm of each leg (under 11 mm tall), full size on T3

## Printing it on FT-1

At 97 x 29 x 70 mm the bracket does not fit FT-1 at full size; laid on its side it goes on T3 at about 0.38 scale (the 2 mm lips become 0.8 mm, the 2.5 mm webs 0.95 mm and the 4.2 mm strap holes 1.6 mm, all printable). Print the top strap with its three holes and 6 mm leg stubs (56 x 14 x 9.5 mm) full size on T3 as the section. Titanium is not an FT-1 alloy yet; use AlSi10Mg or 316L.
