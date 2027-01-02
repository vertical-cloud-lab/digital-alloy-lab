# 3D-printed titanium beak prosthesis, loggerhead sea turtle Akut-3 (BTech Innovation; typical 45 kg turtle): reconstruction

Replaces the beak a loggerhead lost to a boat propeller so it can bite and feed itself again; it bolts to the remaining jaw bone and moves with the skull (S1).

Catalog row `btech-innovation-akut3-loggerhead-titanium-jaw` in [`../catalog.md`](../catalog.md). Process metal 3D printing (process not named), material titanium (grade not stated; drawn as Ti-6Al-4V). **Fidelity D**: stated: medical-grade titanium, 18 bolts (S3), CT-based design, 45 kg turtle (S1). No dimension was published; beak size, wall and flange are estimated, and the real implant replaces both jaws.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`btech-innovation-akut3-loggerhead-titanium-jaw.step`](btech-innovation-akut3-loggerhead-titanium-jaw.step), [`btech-innovation-akut3-loggerhead-titanium-jaw.stl`](btech-innovation-akut3-loggerhead-titanium-jaw.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Robo-turtle receives species' first 3D printed jaw implant](https://3dprintingindustry.com/news/robo-turtle-receives-species-1st-3d-printed-jaw-implant-49051/) (3D Printing Industry, 2015-05-14) | copyrighted | text; quotes: the 45-kg turtle / medical-grade titanium |
| S2 | [Injured sea turtle gets his bite back](https://www.nbcnews.com/tech/innovation/injured-sea-turtle-gets-his-bite-back-3-d-printed-n362251) (NBC News, 2015-05) | copyrighted | read in full on 2026-12-18: CT scans of the skull, a custom-fitted titanium jaw and beak (quote: printed a custom-fitted jaw and beak out of titanium). The 18-bolt count is not in it: it came from a search snippet across other 2015 coverage |
| S3 | [3-D Printer Used To Create Titanium Turtle Jaw](https://www.scubadiving.com/3-d-printer-used-to-create-titanium-turtle-jaw) (Scuba Diving, 2015-09-16) | copyrighted | read on 2026-12-18 in the Wayback copy of 2025-08-21: a series of 18 titanium bolts fixes the prosthesis to the remaining jaw bone; two-and-a-half hour surgery |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S3 gives the fixation (18 titanium bolts) and S1 the material and the turtle's mass (45 kg); a loggerhead of that size has
   a head about 100 mm wide, so a 55 x 80 x 32 mm upper beak is drawn.
2. The beak is a 3 mm half-spheroid shell with a 12 mm hooked tip and a 5 mm half-ring flange at the rear holding 18 holes
   of 3 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 55 mm | est.: beak length of a 45 kg loggerhead (head about 100 mm wide) | +-25 % |
| `wid` | 80 mm | est.: beak width at the base | +-25 % |
| `height` | 32 mm | est.: beak height | +-25 % |
| `wall` | 3 mm | est.: shell wall | +-1 mm |
| `n_bolts` | 18 count | S3 (stated): a series of 18 titanium bolts connects the prosthesis to the remaining bone | exact |
| `bolt_hole` | 3 mm | est.: bolt hole diameter | +-0.8 mm |
| `flange_t` | 5 mm | est.: rear flange thickness | +-1.5 mm |

## What the evidence pins down

- titanium; fixed to the remaining jaw bone with 18 bolts (S3)

## Still guessed

- size
- wall
- bolt position and diameter
- tip shape
- lower jaw
- **Plausible, not from evidence:** a half-spheroid shell with a hooked tip standing in for the upper beak (the real implant also has a lower jaw)
- **Plausible, not from evidence:** a rear half-ring flange carrying the 18 bolt holes
- **Plausible, not from evidence:** 3 mm shell, 55 x 80 x 32 mm size

## Model and FT-1

- Bounding box 64.9 × 92.0 × 47.2 mm, volume 21.2 cm³ (None g in titanium (grade not stated; drawn as Ti-6Al-4V) by handbook density; 56.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.318x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.233 (up axis z, height 47.16 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.318 (up axis z, height 47.16 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.226 (up axis x, height 64.86 mm)
- Fine features: none flagged
- Full-size section that fits: the whole beak at full size

## Printing it on FT-1

About 65 x 92 x 47 mm; it does not fit FT-1 at full size (print at 0.32x on the D40 plate, or a
half beak). The 3 mm wall and 3 mm holes are above the 0.40 and 0.8 mm lines. Print open side down on supports.
