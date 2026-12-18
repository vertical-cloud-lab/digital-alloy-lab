# BvS10 / Beowulf two-material component, printed by BAE Systems Hagglunds: reconstruction

A component of the BvS10 and Beowulf articulated all-terrain vehicles (function not published), printed by BAE Systems Hagglunds in two materials so that the bulk and the working surfaces can each have the properties they need, something the article says conventional methods cannot do (S1). It was shown with the Microfactory spares at Ornskoldsvik in April 2026.

Catalog row `bae-hagglunds-bvs10-beowulf-two-material-waam-part` in [`../catalog.md`](../catalog.md). Process Two-material AM (wire arc DED, est.), machined, material Carbon steel. **Fidelity D**: shape read from EDR Magazine's uncaptioned photo placed beside the BvS10/Beowulf paragraph (S1; the attribution is ours); the photo has no scale object, so the size rests on reading the small tapped hole as M8 (+-35 %). Both materials are unpublished: a steel bar with layers of a second alloy on the beveled ends is assumed, and the mass is computed for steel.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`bae-hagglunds-bvs10-beowulf-two-material-waam-part.step`](bae-hagglunds-bvs10-beowulf-two-material-waam-part.step), [`bae-hagglunds-bvs10-beowulf-two-material-waam-part.stl`](bae-hagglunds-bvs10-beowulf-two-material-waam-part.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [BAE Systems Hagglunds Microfactory: a new way to fully support customers on the battlefield](https://www.edrmagazine.eu/bae-systems-hagglunds-microfactory-a-new-way-to-fully-support-customers-on-the-battlefield) (EDR Magazine, 2026-05-04) | copyrighted, cited only (photos kept out of the repo) | 'A smaller component for the BvS10 and the Beowulf was also showcased; its peculiarity was that it was made of two different materials, which allows to optimise mechanical performances and surface coating'; uncaptioned photo BSH_AM_06 beside that paragraph (our attribution): a curved bar, machined all over, with a counterbored stepped hole near one end, a small tapped hole near the other, a shallow relief on the underside and beveled end faces of a lighter, matte material |
| S2 | [BAE Systems Hagglunds and Saab: Additive Manufacturing, the future of spare parts](https://www.edrmagazine.eu/bae-systems-hagglunds-and-saab-additive-manufacturing-the-future-of-spare-parts) (EDR Magazine, 2024-11-07) | copyrighted, cited only | program context only |
| S3 | [3D printing: Sweden wants to produce spare parts close to the front line](https://militaeraktuell.at/en/3d-printing-sweden-wants-to-produce-spare-parts-close-to-the-front-line/) (Militaer Aktuell, 2026-02-21) | copyrighted, cited only | program context: the FMV microfactory (four joined containers, a six-axis metal printer for objects up to 1 m and 300 kg), an FMV test and trial project handed to the Swedish Armed Forces in 2026; no photo of this part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo beside the BvS10/Beowulf paragraph shows a curved bar about 6-7 times as long as it is wide, machined
   all over, with beveled ends whose faces are a lighter, matte material, a counterbored stepped hole near one end
   and a tapped hole near the other.
2. Reading the tapped hole as M8 gives a length of about 170 mm; width and thickness are ratios from the photo.
3. The second material is drawn as a 3 mm layer on each beveled end face, a separate body fused to the bar.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arc_len` | 170 mm | est.: S1's photo has no scale object; if the small tapped hole is M8 (about 40 px against a part about 870 px long), the bar is about 170 mm long — sets the scale; other lengths are ratios read from S1 photo BSH_AM_06 | +-35 % |
| `radius` | 300 mm | S1, the bar's centerline bends through about 30 degrees over its length | +-40 % |
| `width` | 40 mm | S1, the bar is about 0.24 of its length wide | +-25 % |
| `thick` | 22 mm | S1, about 0.13 of its length thick | +-30 % |
| `bevel` | 20 mm | S1, each end is beveled over about 0.12 of the length; the bevel faces are the second material | +-30 % |
| `cbore` | 20 mm | S1, the counterbore is about half the bar's width | +-25 % |
| `hole` | 11 mm | S1, the through hole inside the counterbore (stepped), est. | +-25 % |
| `tap` | 6.8 mm | S1, a small tapped hole (M8 tap drill, assumed) | +-2 mm |
| `relief` | 2.5 mm | S1, a shallow relief along part of the underside | +-1.5 mm |

## What the evidence pins down

- a smaller BvS10/Beowulf component made of two different materials (S1)
- in S1's photo: a curved, machined bar with a counterbored hole, a tapped hole and beveled ends of a different-looking material

## Still guessed

- absolute size
- what the part does and where it fits
- both alloys
- **Plausible, not from evidence:** the curvature radius and the bevel angle
- **Plausible, not from evidence:** the second material as a 3 mm layer on the bevels
- **Plausible, not from evidence:** hole sizes and depths
- **Plausible, not from evidence:** the underside relief

## Model and FT-1

- Bounding box 178.9 × 51.1 × 22.0 mm, volume 131.7 cm³ (1033.9 g in Carbon steel by handbook density; 351.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.5x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.5 (up axis z, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.2 (up axis z, height 22.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.116 (up axis z, height 22.0 mm)
- Fine features: none flagged
- Full-size section that fits: one beveled end with its two-material layer: an 11 mm slice about 45 x 40 mm, on T3

## Printing it on FT-1

At about 170 x 50 x 22 mm the bar fits the T3 plate at about 0.5x lying flat (11 mm build height). A full-size piece
of one beveled end (about 45 x 40 x 11 mm) fits T3; FT-1 prints one alloy, so the two-material layer is shape only.
