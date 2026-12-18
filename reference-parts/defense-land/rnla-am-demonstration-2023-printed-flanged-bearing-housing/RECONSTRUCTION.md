# Printed replica of a worn vehicle flanged housing (Royal Netherlands Army AM demonstration, 2023): reconstruction

A flanged housing (bearing or hub housing, est.) from a Royal Netherlands Army vehicle, shown as a printed and machined replica beside the worn original at the army's June 2023 international demonstration of on-site battle damage repair with 3D printed parts (S1, S2). The vehicle and assembly are not named.

Catalog row `rnla-am-demonstration-2023-printed-flanged-bearing-housing` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated), machined, material 316L. **Fidelity D**: the front view in the Dutch Ministry of Defence photo (S1) gives the flange outline, the hole pattern and the stepped bore; the scale rests on reading the brochure under the part as 210 mm wide (+-30 %), and the axial length is not shown. Part, vehicle, process and alloy are not published: 316L is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rnla-am-demonstration-2023-printed-flanged-bearing-housing.step`](rnla-am-demonstration-2023-printed-flanged-bearing-housing.step), [`rnla-am-demonstration-2023-printed-flanged-bearing-housing.stl`](rnla-am-demonstration-2023-printed-flanged-bearing-housing.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A look at Defence 12 - 18 June (item: repairing an eliminated vehicle on site using 3D printed parts)](https://ministryofdefence.nl/latest/news/2023/06/21/a-look-at-defence-12-18-june) (Netherlands Ministry of Defence (Defensie), 2023-06-21) | copyrighted (Dutch government site; reuse terms not checked), cited only (photo kept out of the repo) | photo captioned 'A 3D-print and the original part.' (amvillage-3897.jpg, 6048 x 4024 px): the rusted original flanged housing beside a printed, fully machined replica, both standing on brochures, front view: four corner lobes with two bolt holes each, small extra holes, a large bore with an inner stepped ring; 'A part can be printed within 15 minutes' |
| S2 | [Landmacht toont nieuwe methoden om gevechtsschade te repareren](http://web.archive.org/web/20260818022334/https://www.defensie.nl/actueel/nieuws/2023/06/16/landmacht-toont-nieuwe-methoden-om-gevechtsschade-te-repareren) (Netherlands Ministry of Defence (Defensie), 2023-06-16) | copyrighted, cited only | event context: international demonstration with 15 countries, organized by the Royal Netherlands Army (the page returned 404 on 2026-12-18, so the link goes to the Internet Archive's copy of 2026-08-18) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's front view gives the flange outline (four corner lobes with two bolt holes each), the round body and the
   stepped bore as ratios of the flange width: body 0.87, front seat 0.72, inner ring opening 0.52.
2. The flange width (about 172 mm) comes from the brochure under the part, read as 210 mm wide.
3. The axial length, flange thickness and seat depth are not visible and are estimated.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 172 mm | S1 photo: the flange spans about 320 px; the brochure under it, read as 210 mm wide (A4 short side or A5 long side, assumed), spans about 390 px (0.54 mm/px) — sets the scale; every other length is a ratio read from the same photo | +-30 % |
| `body_od` | 150 mm | S1, the round body is about 0.87 of the flange width across | +-15 % |
| `length` | 80 mm | est.: the photo is a front view and does not show the axial length (about half the flange width assumed) | +-40 % |
| `flange_t` | 14 mm | est. | +-40 % |
| `bore` | 90 mm | S1, the inner stepped ring's opening is about 0.52 of the flange width | +-15 % |
| `seat_d` | 124 mm | S1, the front recess (bearing or seal seat) is about 0.72 of the flange width across | +-15 % |
| `seat_depth` | 30 mm | est.: the inner ring sits about a third of the way in | +-40 % |
| `lobe_r` | 20 mm | S1, each corner lobe is about 0.23 of the flange width across | +-25 % |
| `bolt_d` | 11 mm | S1, two bolt holes per lobe, each about 0.065 of the flange width (M10 clearance, est.) | +-3 mm |

## What the evidence pins down

- a short round housing with a four-lobed flange, two bolt holes per lobe and a large stepped bore (S1)
- a printed, fully machined replica of a worn original, shown at the June 2023 demonstration (S1)

## Still guessed

- absolute size
- the axial length
- which vehicle and assembly it belongs to
- the alloy
- **Plausible, not from evidence:** the axial length and flange thickness
- **Plausible, not from evidence:** the depth of the seat and the inner ring
- **Plausible, not from evidence:** the small extra holes (left out)
- **Plausible, not from evidence:** the webs joining the lobes to the body

## Model and FT-1

- Bounding box 172.0 × 172.0 × 80.0 mm, volume 718.6 cm³ (5712.8 g in 316L by handbook density; 1918.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.156x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.138 (up axis z, height 80.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.156 (up axis z, height 80.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0904 (up axis z, height 80.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm ring slice of the flange with two lobes, about 110 x 47 mm, on T3

## Printing it on FT-1

At about 172 x 172 x 80 mm the housing needs about 0.27x to fit the T3 plate whole. A full-size 11 mm slice of the
flange (cut to 110 x 47 mm, two lobes and the seat edge) fits T3. The alloy is unknown; 316L is a stand-in.
