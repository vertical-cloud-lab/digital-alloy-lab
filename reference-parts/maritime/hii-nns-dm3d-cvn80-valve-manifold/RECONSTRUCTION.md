# Valve manifold body, aircraft carrier Enterprise (CVN 80): laser-powder DED by DM3D for Newport News Shipbuilding: reconstruction

Distribution manifold in a pump room of a Ford-class carrier: one supply header feeding four valved outlets; the first AM valve manifold on a carrier, and the pattern for CVN 81's manifolds (S1).

Catalog row `hii-nns-dm3d-cvn80-valve-manifold` in [`../catalog.md`](../catalog.md). Process Laser-powder DED (DM3D DMD), machined, material HSLA steel. **Fidelity C**: length and assembly mass stated (S1, S3, S4); the header, four valve bosses, four outlet nozzles and the inlet flange are scaled from HII's photo (S1). The alloy is not stated: steel is assumed for the mass check.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `hii-nns-dm3d-cvn80-valve-manifold.step` and `hii-nns-dm3d-cvn80-valve-manifold.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HII Installs First Additively Manufactured Valve Manifold Assembly on Aircraft Carrier at Newport News Shipbuilding](https://hii.com/news/hii-installs-first-additively-manufactured-valve-manifold-assembly-on-aircraft-carrier-at-newport-news-shipbuilding) (HII, 2025-03-04) | copyrighted, cited only | 'approximately five feet long and 1,000 pounds'; single source of fluid to multiple points; pump room of CVN 80; photo DCS_25_18_83 (the installed manifold side-on, 5443 x 3629 px) used for the layout and proportions |
| S2 | [DM3D powers first 3D printed valve manifold assembly installed on US Navy aircraft carrier](https://www.aviationpros.com/aircraft-maintenance-technology/engines-parts/press-release/55275393/dm3d-powers-first-3d-printed-valve-manifold-assembly-installed-on-us-navy-aircraft-carrier) (DM3D Technology (via Aviation Pros), 2025-03-18) | copyrighted, cited only | DM3D's DMD (laser-powder DED) process |
| S3 | [HII installs first additively manufactured valve manifold on US Navy aircraft carrier](https://www.metal-am.com/hii-installs-first-additively-manufactured-valve-manifold-on-us-navy-aircraft-carrier/) (Metal AM, 2025-03-06) | copyrighted, cited only | about 1.5 m and 450 kg; DED; the same HII photos |
| S4 | [Navy Expands 3D Printing to Frontline Fleet Operations in 2025](https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025) (NSWC Carderock / NAVSEA via DVIDS, 2026-01-21) | US-gov public domain | 1.5 m, 450 kg (992 lb) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from HII's photo DCS_25_18_83 (S1), downscaled to 1000 px: the header spans 782 px from its closed end to the inlet flange face, taken as the stated 5 ft (1,524 mm), so 1.95 mm/px at the header axis. The header is about 142 px tall (drawn as an NPS 10 pipe OD, 273 mm). The four valve centers span 453 px over three gaps; the gaps grow left to right (131, 149, 173 px) because the camera is nearer the right end, so the valves are drawn at an equal 300 mm pitch and the end gaps corrected the same way (330 mm to the closed end, 260 mm to the flange). Bonnet flanges read about 135 px across and the outlet nozzles about 78 px, with their flange joints 110-125 px below the header axis. The wall (25 mm) makes the steel body about 70 % of the stated 450 kg, leaving the rest for four bonnets, yokes, stems and discs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 1524 mm | S1 (stated: approximately five feet), S3/S4 (1.5 m); taken as closed end to inlet flange face | +-80 mm |
| `mass_assembly` | 450 kg | S1 (stated: 1,000 lb), S4 (450 kg); includes the four bonnets, yokes and trim | +-10 % |
| `header_od` | 273 mm | S1 photo: header about 142 px tall (277 mm); drawn as NPS 10 OD (ASME B36.10, 273 mm) | +-25 mm |
| `wall` | 25 mm | est.: set so the body is about 70 % of the stated assembly mass in steel (the rest is bonnets and trim) | +-8 mm |
| `n_valves` | 4 valves | S1 photo: four globe valves on top, four outlet nozzles below | exact |
| `pitch` | 300 mm | S1 photo: valve centers 453 px apart over three gaps, perspective-corrected | +-30 mm |
| `x_first` | 330 mm | S1 photo: 139 px from the closed end to the first valve, on the far (smaller) side of the frame | +-40 mm |
| `boss_d` | 250 mm | S1 photo: valve bonnet flanges about 135 px across (263 mm); bosses drawn a little smaller | +-25 mm |
| `boss_rise` | 25 mm | S1 photo: the bonnet flanges sit just above the header's top line | +-10 mm |
| `bonnet_bore` | 150 mm | est.: opening for the valve disc and bonnet | +-25 mm |
| `stud_bc` | 215 mm | est.: bonnet stud circle inside the 250 mm boss | +-15 mm |
| `n_studs` | 8 studs | S1 photo: 8-10 bonnet studs per valve | +-2 |
| `stud_hole` | 17.5 mm | est.: tap drill for 3/4 in studs | +-3 mm |
| `nozzle_od` | 150 mm | S1 photo: outlet nozzles about 78 px across | +-20 mm |
| `seat_d` | 100 mm | est.: 4 in outlet port, the valve seat at the bottom of the header | +-15 mm |
| `outlet_face_z` | 240 mm | S1 photo: outlet flange joints about 110-125 px below the header axis | +-25 mm |
| `outlet_nps` | 4 in | est.: outlet flanges about 110 px (215 mm) across; drawn as ASME B16.5 Class 150 NPS 4 (229 mm) | +-1 size (NPS 3 to 5) |
| `inlet_fl_od` | 360 mm | S1 photo: inlet flange about 180 px across | +-30 mm |
| `inlet_fl_t` | 35 mm | est. | +-8 mm |
| `inlet_bc` | 318 mm | est.: 12 bolts (S1 photo shows about 8 on the visible half) | +-15 mm |
| `inlet_holes` | 22 mm | est.: 7/8 in bolts | +-3 mm |
| `end_t` | 40 mm | est.: closed left end under a blue protective cap in S1's photo | +-10 mm |

## What the evidence pins down

- about 1.5 m long, about 450 kg as an assembly, DED by DM3D, installed in a pump room of CVN 80 in 2025 (S1-S4)
- a straight header with four bolted-bonnet globe valves on top, four flanged outlets below, a flanged inlet at one end and a closed other end (S1 photo)

## Still guessed

- wall thickness, ports and internal trim
- the alloy
- the welded T-bar and lug on the front (not drawn)
- **Plausible, not from evidence:** valve discs seat on the outlet ports at the bottom of the header (stem through the top boss)
- **Plausible, not from evidence:** 25 mm walls
- **Plausible, not from evidence:** ASME B16.5 Class 150 NPS 4 outlet flanges; 12-bolt inlet flange
- **Plausible, not from evidence:** closed left end
- **Plausible, not from evidence:** steel (the alloy is not stated; HSLA steel used for the mass)

## Model and FT-1

- Bounding box 1524.0 × 359.8 × 419.9 mm, volume 42123.1 cm³ (330666.4 g in HSLA steel by handbook density; 112468.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0306x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0306 (up axis y, height 359.78 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0231 (up axis z, height 419.94 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0134 (up axis z, height 419.94 mm)
- Fine features: smallest channel/hole 0.535 mm at 0.0306 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab across one valve station (boss, header wall and seat port), trimmed to 108 x 47 mm, fits T3 at full size; the whole body does not fit even at 0.1x

## Printing it on FT-1

At 1.5 m and several hundred kilograms this is a DED part, not an FT-1 one. On FT-1: the whole body at about 0.07x on T3 (about 105 x 40 mm), or a full-size 108 x 47 x 11 mm slab through one valve station's wall, which tests a 25 mm DED-scale wall section at LPBF resolution.

## Notes

Nothing in the sources ties the pump room to the reactor plant; the fluid is not named. Only the printed body is modeled: bonnets, yokes, stems, the blue end cap and the welded T-bar are not.
