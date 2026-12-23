# Spacebus Neo reaction wheel bracket (Thales Alenia Space, LPBF aluminum, Eutelsat Konnect, 2019): reconstruction

One of four brackets that hold the reaction wheels (attitude control) on Thales Alenia Space's all-electric Spacebus Neo telecom platform, each wheel tilted on its own bracket; the four are printed as two mirror-image pairs. Printed in aluminum on an in-house Concept Laser Xline 2000R, the bracket is 30 % lighter, about 10 % cheaper and 1-2 months quicker than the machined design and carries integrated connector and cable fittings. The first four flew on Eutelsat Konnect (launched January 2020) (S1).

Catalog row `thales-spacebus-neo-reaction-wheel-bracket` in [`../catalog.md`](../catalog.md). Process LPBF (Concept Laser Xline 2000R, in-house), material AlSi10Mg. **Fidelity C**: envelope stated (466 x 367 x 403 mm, S1; S3 gives 267 for the middle figure); topology (truss pyramid, four two-hole pads in a tilted plane, splayed legs) read off Thales's photo of the four Konnect brackets (S2) and fitted to that envelope; member sizes and the tilt are photo estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`thales-spacebus-neo-reaction-wheel-bracket.step`](thales-spacebus-neo-reaction-wheel-bracket.step), [`thales-spacebus-neo-reaction-wheel-bracket.stl`](thales-spacebus-neo-reaction-wheel-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Thales Alenia Space takes 3D printing into series production (press release)](https://www.thalesgroup.com/en/news-centre/press-releases/thales-alenia-space-takes-3d-printing-series-production) (Thales Alenia Space / Thales Group, 2019-03-21) | copyrighted, cited only (read through the lab network 2026-12-13; also on thalesaleniaspace.com) | 466 x 367 x 403 mm, aluminum, four per Spacebus Neo as two sets of symmetrical parts, connector and cable fittings integrated, about 10 % cheaper, 1-2 months shorter, 30 % lighter; Xline 2000R (800 x 400 x 500 mm chamber); first four integrated on Eutelsat Konnect |
| S2 | [Thales Alenia Space takes 3D printing into series production for satellites (with Thales photos)](https://3dprintingindustry.com/news/thales-alenia-space-takes-3d-printing-into-series-production-for-satellites-151775/) (3D Printing Industry, 2019-03) | copyrighted, cited only (photos kept in the private cache) | photo 'the four 3D printed bracket for the Eutelsat KONNECT satellite' (four truss pyramids, each with four two-hole pads in a tilted diamond and splayed legs) and a photo of a wheel installed on a printed bracket |
| S3 | [Thales Alenia Space series production (news)](https://www.voxelmatters.com/thales-alenia-space-series-production/) (VoxelMatters, 2019-03) | copyrighted, cited only | gives 466 x 267 x 403 mm (middle figure differs from S1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Envelope from S1: 466 x 367 x 403 mm (S3 prints 267 for the middle figure). Read as 367 mm across the wheel
   interface, 466 mm feet to feet along the tilt and 403 mm tall.
2. S2's photo of the four Konnect brackets shows truss pyramids: four machined pads with two holes each at the corners
   of a diamond in a tilted plane, struts from each pad to the center and between neighboring pads, and legs splayed
   down to the panel.
3. Pad radius (158 mm) is set so the width fits 367 mm; the tilt (45 deg) follows the installed-wheel photo in S2;
   the top pad's edge is placed at the 403 mm height and the feet at the 466 mm depth.
4. Member radii are photo estimates (legs about 12 mm, webs about 10 mm); no mass is published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `env_x` | 367 mm | S1 (stated 466 x 367 x 403 mm; S3 gives 267 for this figure) — read as the width across the wheel interface | +-1 mm (S3: -100 mm) |
| `env_y` | 466 mm | S1 (stated) — read as the depth along the tilt, feet to feet | +-1 mm |
| `env_z` | 403 mm | S1 (stated) — read as the height above the panel | +-1 mm |
| `pad_r` | 158 mm | S2 photo: pads at the corners of a diamond nearly as wide as the bracket; set so the width matches env_x | +-15 mm |
| `tilt` | 45 deg | S2 photos: the wheel interface (and the installed wheel's axis) about 45 deg from the panel | +-10 deg |
| `pad_l` | 52 mm | S2 photo: machined pads about 0.14 x the bracket width | +-10 mm |
| `pad_w` | 30 mm | S2 photo | +-8 mm |
| `pad_t` | 10 mm | est.: pad thickness | +-4 mm |
| `pad_hole` | 6.6 mm | est.: M6 clearance, two per pad (S2 photo shows two holes per pad) | +-1 mm |
| `foot` | 30 mm | est.: foot pad size | +-8 mm |
| `foot_t` | 8 mm | est.: foot pad thickness | +-3 mm |
| `foot_hole` | 6.6 mm | est.: M6 clearance, one per foot | +-1 mm |
| `leg_r` | 6 mm | S2 photo: legs about 0.03 x the bracket width (12 mm) | +-2 mm |
| `web_r` | 5 mm | S2 photo: cross and diamond struts slightly thinner than the legs | +-2 mm |

## What the evidence pins down

- envelope (S1) and the count: four per satellite, two mirror-image pairs (S1)
- topology: four machined two-hole pads forming the wheel interface on a tilted plane, cross and diamond struts between them, legs splayed to the panel (S2 photo)

## Still guessed

- tilt (45 deg), pad and foot sizes, fasteners
- leg count and foot positions (eight legs to four feet drawn; the photo suggests five or six legs per part)
- **Plausible, not from evidence:** the alloy grade (S1 says aluminum; AlSi10Mg or AlSi7Mg are the usual LPBF grades, not stated)
- **Plausible, not from evidence:** which stated length is which axis
- **Plausible, not from evidence:** the integrated connector and cable fittings (S1) are not drawn
- **Plausible, not from evidence:** member paths drawn straight; the real members are freeform with oval slots near the pads (S2 photo)

## Model and FT-1

- Bounding box 367.0 × 466.0 × 403.0 mm, volume 498.3 cm³ (1330.5 g in AlSi10Mg by handbook density; 1330.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0409x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.03 (up axis x, height 367.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0409 (up axis x, height 367.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0373 (up axis x, height 367.0 mm)
- Fine features: smallest channel/hole 0.27 mm at 0.0409 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one two-hole wheel-interface pad with its strut roots (about 60 x 40 x 11 mm) on the T3 plate

## Printing it on FT-1

At 0.47 m the bracket is far beyond FT-1's beds (best whole-part scale about 0.025x). Print a full-size pad with its
strut and leg roots (about 60 x 40 x 11 mm) on the T3 plate, or a foot with its leg roots. Aluminum matches FT-1's
AlSi10Mg.
