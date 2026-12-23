# F-22 Raptor cockpit kick-panel bracket (LPBF titanium, Hill AFB, 2018): reconstruction

A small secondary bracket in the F-22's cockpit kick-panel assembly. The aluminum original corroded and was replaced in 80 % of depot visits; the printed titanium one was the first metal AM part installed on an operational F-22 (December 2018), to be monitored in service before fleet-wide use (S1).

Catalog row `f22-cockpit-kick-panel-bracket` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity C**: plan-view shape and proportions from a public-domain U.S. Air Force photo of the installed part (S2), scaled from an assumed 1/4 in hole (+-25 %); the height and the wing curvature are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`f22-cockpit-kick-panel-bracket.step`](f22-cockpit-kick-panel-bracket.step), [`f22-cockpit-kick-panel-bracket.stl`](f22-cockpit-kick-panel-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [First metallic 3D printed part installed on F-22](https://www.af.mil/News/Article-Display/Article/1734558/first-metallic-3d-printed-part-installed-on-f-22/) (U.S. Air Force, 75th Air Base Wing Public Affairs, 2019-01-17) | U.S. government work (public domain); read through the lab network 2026-12-13 | the part (a bracket in the cockpit kick panel assembly, replacing a corrosion-prone aluminum part), process (laser powder bed fusion, titanium), installation (December 2018), validation plan |
| S2 | [Photo 190116-F-OD616-0001: the printed part beside the aluminum part it replaces](https://media.defense.gov/2019/Jan/17/2002080684/2000/2000/0/190116-F-OD616-0001.JPG) (U.S. Air Force, 2019-01-16) | U.S. Air Force photo, public domain (committed, downsized to 1200 px) | plan-view shape: flat top pad with a through hole, concave sloped wings, chamfered front; all sizes scaled from the hole |
| S3 | [F-22 Raptor fitted with 3D printed titanium part](https://3dprintingindustry.com/news/f-22-raptor-fitted-with-3d-printed-titanium-part-147384/) (3D Printing Industry, 2019-01-18) | copyrighted, cited only | names the part as a cockpit kick panel bracket |

Committed reference images (public domain or openly licensed only):

- [`ref-usaf-190116-F-OD616-0001.jpg`](ref-usaf-190116-F-OD616-0001.jpg): the printed bracket installed in the kick panel (plan view), downsized to 1200 px (S2; U.S. Air Force photo, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 is a near plan view (the floor's fastener heads are round), so the bracket's outline is read straight off
   the photo: 760 x 375 px overall, a 275 x 225 px flat pad, a 62 px hole.
2. The scale comes from assuming the hole is a 1/4 in fastener clearance (6.35 mm): 0.102 mm/px, +-25 %. The pin
   beside it (about 60 px) is consistent with a 1/4 in pin.
3. Heights are not visible in a plan view. The front chamfer's 150 px band is read as a 45 deg face, which with a
   3 mm land gives about 18 mm; the wings are drawn as concave arcs down to a 4 mm land at each end, following
   their shading.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hole_dia` | 6.35 mm | assumed 1/4 in fastener clearance; 62 px in S2 — sets the photo scale (0.102 mm/px) | +-1.5 mm |
| `length` | 77.52 mm | S2, 760 px end to end (plan view) | +-25 % |
| `width` | 38.25 mm | S2, 375 px from the back face to the front edge | +-25 % |
| `pad_len` | 28.05 mm | S2, flat top pad 275 px long | +-25 % |
| `pad_wid` | 22.95 mm | S2, flat top pad 225 px deep | +-25 % |
| `height` | 18 mm | est.: the 150 px front chamfer read as 45 deg, plus a 3 mm vertical land | +-6 mm |
| `end_height` | 4 mm | est.: the wings run down to a low land at each end | +-2 mm |
| `wing_radius` | 30 mm | S2, the concave shading of each wing (est. radius) | +-10 mm |

## What the evidence pins down

- the topology: a flat pad with one through hole between two concave sloped wings, a chamfered front, a flat back face against the kick-panel structure
- length to width to pad proportions (S2, +-3 %)

## Still guessed

- absolute scale (hinges on the hole being 1/4 in)
- height and any features on the hidden back and bottom faces
- whether the hole is countersunk
- **Plausible, not from evidence:** the height (18 mm) and the 3 mm front land: the photo is a near plan view and does not show them
- **Plausible, not from evidence:** Ti-6Al-4V: S1 says titanium powder, not the grade

## Model and FT-1

- Bounding box 77.6 × 38.3 × 18.1 mm, volume 31.4 cm³ (139.3 g in Ti-6Al-4V by handbook density; 83.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.611x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.414 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.268 (up axis y, height 38.25 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bracket at 0.6x on the T3 plate, or a full-size 11 mm-tall slice of the pad and one wing

## Printing it on FT-1

At about 78 x 38 x 18 mm the bracket is 7 mm too tall for the T3 plate's 11 mm builds. Print it at 0.6x lying as
installed, or full size as an 11 mm slice through the pad and one wing; both keep the concave wing, which builds
without supports up to about 45 deg. In AlSi10Mg it is a shape check only; the real part is titanium.
