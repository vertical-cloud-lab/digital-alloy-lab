# TF33-P103 anti-ice gasket, printed metal (OC-ALC, Tinker AFB): reconstruction

Gasket in the anti-ice air system of the TF33-P103 turbofan (E-3 AWACS, B-52, E-8 JSTARS): S1 calls it 'a critical part of safe and efficient operation of the TF33 engine'. Guidance changed from reusing the gaskets after visual inspection to discarding them, the demand caused a shortage, and OC-ALC reverse engineered and printed 30 of them; an engine acceptance test run passed in 2020 (S1).

Catalog row `tf33-anti-ice-gasket` in [`../catalog.md`](../catalog.md). Process metal AM, material alloy not published. **Fidelity C**: outer and inner diameters are scaled from a US Air Force photo of two printed gaskets on a legal-size form, mapped onto the paper plane (about +-3-4 %); the heights of the bore and the outer band are read off the same photo at an angle (+-20-35 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tf33-anti-ice-gasket.step`](tf33-anti-ice-gasket.step), [`tf33-anti-ice-gasket.stl`](tf33-anti-ice-gasket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tinker AFB units produce first 3D printed engine component](https://www.af.mil/News/Article-Display/Article/2298254/tinker-afb-units-produce-first-3d-printed-engine-component/) (US Air Force (72nd Air Base Wing Public Affairs), af.mil, 2020-08-03) | US government work, public domain | OC-ALC (76th PMXG, REACT lab, AFLCMC Propulsion Sustainment Division) printed an anti-ice gasket for the TF33-P103 (E-3, B-52, E-8); 30 printed; engine acceptance test run passed; lead time 120-136 to 14-21 days; 'a basic component' |
| S2 | [Photo 200612-F-FT183-003, printed anti-ice gaskets on a table (in S1)](https://media.defense.gov/2020/Jul/31/2002469546/-1/-1/0/200612-F-FT183-003.JPG) (Oklahoma City Air Logistics Complex courtesy photo, via media.defense.gov, 2020-06-12) | U.S. Air Force photo, public domain (committed) | two printed gaskets lying on a printed 8.5 x 14 in form, the scale for the reconstruction |

Committed reference images (public domain or openly licensed only):

- [`ref-af-200612-F-FT183-003-gaskets.jpg`](ref-af-200612-F-FT183-003-gaskets.jpg): S2: two printed TF33 anti-ice gaskets on a printed 8.5 x 14 in form (the scale used here) (S2; U.S. Air Force photo, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 (US Air Force photo in S1) shows two printed gaskets lying on a printed form. The form's edges were fitted
   with straight lines (the bottom-right corner, off the frame, extrapolated) and the photo mapped onto the paper
   plane.
2. Legal paper (8.5 x 14 in) is the only common size that makes both rings round (85.4 x 85.8 mm); letter makes
   them 67 x 85 mm ellipses. Both rings measure 85.4-85.8 mm across and 69.8 mm at the top inner edge.
3. From the view angle (38.5 deg, from the rings' ellipses) and the local scale (5.36 px/mm): bore about 7.4 mm
   tall, outer band about 2.7 mm, with a wide conical face between them.
4. One revolved trapezoid section.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `paper` | 355.6 mm | S2, legal paper 8.5 x 14 in: the only common size that makes the rings round after mapping the photo onto the paper plane — letter would give 67 x 85 mm ellipses | +-0 (identification) |
| `od` | 85.5 mm | S2, both rings 85.4-85.8 mm across on the paper plane (legal-size scale) | +-3 % |
| `id` | 69.8 mm | S2, top inner edge 69.8 mm across | +-4 % |
| `h_inner` | 7.4 mm | S2, the bore seen through the far side of the front ring is about 31 px tall at 5.36 px/mm and a 38.5 deg view (cos 0.78) | +-20 % |
| `h_outer` | 2.7 mm | S2, thin cylindrical band at the outer edge, about 11 px at the near side | +-35 % |

## What the evidence pins down

- a flat metal ring about 86 mm across with a 70 mm bore (S2)
- a wide conical (beveled) top face from a tall bore down to a thin outer band, blued with layout dye for inspection (S2)
- 30 printed for the TF33-P103, engine acceptance test run passed (S1)

## Still guessed

- the alloy and the AM process (S1 says only 'additively manufactured metal')
- surface finish and any machining after printing (the faces look machined in S2)
- tolerances of the sealing face
- **Plausible, not from evidence:** a pure cone for the sealing face (the photo shows one wide bevel; a narrow land at the bore cannot be ruled out)
- **Plausible, not from evidence:** a flat bottom face

## Model and FT-1

- Bounding box 85.4 × 85.5 × 7.4 mm, volume 9.5 cm³ (None g in alloy not published by handbook density; 25.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.55x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis z, height 7.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.419 (up axis z, height 7.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.243 (up axis z, height 7.4 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size half ring (86 x 43 x 7.4 mm) on the T3 plate, or the whole ring at about 0.45x on the D40 plate

## Printing it on FT-1

At about 86 mm across and 7.4 mm tall the gasket does not fit FT-1 whole at full size (T3 is 51 mm wide, D40
39.8 mm). A full-size half ring fits the T3 plate (86 x 43 mm, 7.4 mm tall) and keeps the real section: a 7.8 mm
wide ring whose conical sealing face runs from 7.4 mm down to 2.7 mm, which tests flat, low-angle upskin surfaces
and roundness. The alloy is not published; 316L stands in for geometry.
