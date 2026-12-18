# AEDC Hypervelocity Wind Tunnel 9 petal orifice liner (refractory metal, laser powder bed fusion): reconstruction

Liner of the orifice between the two burst diaphragms that serve as Tunnel 9's high-speed valve (S5). Burst diaphragms open in petals, which the name suggests this orifice receives (our reading). It sees gas at several thousand degrees, up to about 3,000 F, in very cyclic high-pressure, high-temperature service on high-Mach runs (S4, S5). Facility hardware for hypersonic ground testing, not flight or weapon hardware.

Catalog row `aedc-tunnel9-refractory-petal-orifice-liner` in [`../catalog.md`](../catalog.md). Process LPBF (laser powder bed fusion), material Refractory metal (alloy not stated). **Fidelity B**: outside and inside diameters and length are stated by the Air Force (S4, 'around' 3 in, 2 in and nominally 3 in); the four-lobed flared entry, the step and the small radial port are read from the public-domain close-up (S4) and are proportions, not stated dimensions.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aedc-tunnel9-refractory-petal-orifice-liner.step`](aedc-tunnel9-refractory-petal-orifice-liner.step), [`aedc-tunnel9-refractory-petal-orifice-liner.stl`](aedc-tunnel9-refractory-petal-orifice-liner.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Building upon success: Tunnel 9 team looks to take 3D printing program to next dimension](https://www.aftc.af.mil/News/Article/3129652/building-upon-success-tunnel-9-team-looks-to-take-3d-printing-program-to-next-d/) (Air Force Test Center (aftc.af.mil), 2022-08-15) | US-gov public domain | the same story as S5; this page refuses the runner (HTTP 403, also to curl through a university network tunnel) and was read through a browser on that network on 2026-12-18; its photo caption matches S4's ('an outside diameter of around 3 inches, an inside diameter of around 2 inches and is nominally 3 inches in length') |
| S2 | [US Air Force explores hypersonics 3D printing at Arnold's base](https://3dprint.com/293433/us-air-force-explores-hypersonics-3d-printing-at-arnolds-base/) (3DPrint.com, 2022) | copyrighted, cited only | second account of the size and material |
| S3 | [Tunnel 9 team adopts metal 3D printing for high Mach applications](https://www.metal-am.com/tunnel-9-teams-adopts-metal-3d-printing-for-high-mach-applications/) (Metal AM magazine, 2022-08-19) | copyrighted, cited only | read through a browser on a university network on 2026-12-18 (the site refuses the runner): laser powder bed fusion (PBF-LB), in an R&D project begun in Feb. 2020; the liner sits between the two burst diaphragms that Tunnel 9 uses as a high-speed valve; about 7.62 cm OD, 5.08 cm ID and 7.62 cm long, matching S4 |
| S4 | [DVIDS photo 7370509: close-up of an additively manufactured petal orifice liner (U.S. Air Force photo)](https://www.dvidshub.net/image/7370509/building-upon-success-tunnel-9-team-looks-take-3d-printing-program-next-dimension) (DVIDS, 2022-08) | US-gov public domain (not committed) | caption: 'refractive metal part', 'around 3 inches' OD, 'around 2 inches' ID, 'nominally 3 inches in length', reaches several thousand degrees; the photo looks down the bore: a faceted, four-lobed flared entry, a step into the round bore and one small radial port in the bore wall |
| S5 | [Building upon success, Tunnel 9 team looks to take 3D printing program to next dimension (DVIDS news 427263, the AEDC story in full)](https://www.dvidshub.net/news/427263/building-upon-success-tunnel-9-team-looks-take-3d-printing-program-next-dimension) (Arnold Engineering Development Complex, via DVIDS, 2022-08-15) | US-gov public domain | the role: 'situated between the two burst diaphragms that Tunnel 9 uses to act as a high-speed valve', 'integral to high Mach number tunnel runs'; laser-powder bed fusion of a refractory metal, from an R&D project launched in February 2020 with two contractor teams; 'very cyclic, high-pressure and -temperature conditions', 'up to 3,000 degrees Fahrenheit'; it 'has outperformed its wrought-built counterpart that has been used for decades' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The size is stated in the Air Force's photo caption (S4): about 3 in outside diameter, 2 in inside diameter and
   nominally 3 in long.
2. The close-up looking down the bore (S4) shows a flared entry with four faceted lobes, a small step into the round
   bore and one small radial port near the step; these are drawn from their proportions in the photo.
3. The far end is not visible and is drawn plain.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 76.2 mm | S4 caption, 'around 3 inches' outside diameter (stated) | +-5 % |
| `id` | 50.8 mm | S4 caption, 'around 2 inches' inside diameter (stated) | +-5 % |
| `length` | 76.2 mm | S4 caption, 'nominally 3 inches in length' (stated) | +-3 % |
| `flare_d` | 69.85 mm | S4 photo, the four-lobed entry flares out to about 0.92 of the outside diameter | +-0.15 in |
| `flare_depth` | 22.86 mm | S4 photo, the flare reaches about 0.3 of the length before the step into the bore (est. from the shading) | +-0.3 in |
| `lobes` | 4 lobes | S4 photo, four petal lobes around the entry (the diaphragm's petals fold into them, est.) |  |
| `step` | 1.524 mm | S4 photo, a small step where the flare meets the bore | +-0.03 in |
| `port_d` | 1.5 mm | S4 photo, one small radial port in the bore wall near the step (about 0.03 of the bore) | +-0.5 mm |

## What the evidence pins down

- a thick-walled refractory ring, about 3 in OD x 2 in ID x 3 in long (S4)
- a flared, lobed entry at one end and a small port in the bore (S4 photo)
- made by laser powder bed fusion (S5)

## Still guessed

- the refractory alloy
- the lobe count and exact flare profile
- any features at the hidden end
- **Plausible, not from evidence:** the lobes as a square-section loft blending into the bore
- **Plausible, not from evidence:** the port's position and the flare depth

## Model and FT-1

- Bounding box 76.2 × 76.2 × 76.2 mm, volume 184.1 cm³ (None g in Refractory metal (alloy not stated) by handbook density; 491.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.197x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.144 (up axis x, height 76.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.197 (up axis x, height 76.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.197 (up axis z, height 76.2 mm)
- Fine features: smallest channel/hole 0.295 mm at 0.197 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole liner at 0.46x on the D40 plate, or a full-size 15 mm ring slice of the lobed entry (76 mm OD) on the T3 plate at 0.6x

## Printing it on FT-1

At 76 x 76 x 76 mm the liner fits FT-1 whole only at about 0.15-0.2x (the build heights limit it). Useful pieces: an
11-15 mm thick slice through the lobed entry, which at full size spans 76 mm (too wide for the T3 plate's 47 mm and the
D40's 35.8 mm) so print it at 0.6x on the T3 plate, or half of it at full size. The real part is a refractory metal
(alloy not stated); FT-1's AlSi10Mg or 316L can test the geometry only.
