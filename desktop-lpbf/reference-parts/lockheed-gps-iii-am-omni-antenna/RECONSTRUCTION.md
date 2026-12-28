# Lockheed Martin GPS III omnidirectional TT&C antenna (one-piece additively manufactured 6061-type aluminum, GPS III SV10): reconstruction

The omnidirectional antenna of the GPS III satellites' telemetry, tracking and command subsystem, which keeps the satellite in contact with ground control in any attitude (S1). Lockheed Martin printed it in one piece of a 6061-based aluminum alloy instead of hand-soldering several parts, qualified it in thermal and vibration tests, and integrated the first flight unit on GPS III SV10; GPS IIIF satellites are to use it too (S1).

Catalog row `lockheed-gps-iii-am-omni-antenna` in [`../catalog.md`](../catalog.md). Process LPBF (est.; sources say additive manufacturing), material 6061-RAM2. **Fidelity D**: the sources give the function, the one-piece aluminum construction and a teardrop shape but no dimension; the size is an S-band estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-gps-iii-am-omni-antenna.step`](lockheed-gps-iii-am-omni-antenna.step), [`lockheed-gps-iii-am-omni-antenna.stl`](lockheed-gps-iii-am-omni-antenna.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Omnidirectional GPS antenna 3D printed by Lockheed Martin](https://www.voxelmatters.com/omnidirectional-gps-antenna-3d-printed-by-lockheed-martin.md) (VoxelMatters, 2023-02-07) | copyrighted, cited only | 6061-based aluminum alloy, one piece replacing hand-soldered parts, GPS III SV10 |
| S2 | [3D-Printed GPS Antenna a Pathfinder for Future Satellites](https://www.lockheedmartin.com/en-us/news/features/2023/3d-printed-gps-antenna-a-pathfinder-for-future-satellites.html) (Lockheed Martin, 2023) | copyrighted, cited only | teardrop-shaped omni antenna; photo (page refused the runner) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function (TT&C omni), the alloy family and the one-piece construction; S2 describes a teardrop shape.
2. No dimension is public. The radiator is sized for an assumed 2.2 GHz S-band link (wavelength about 136 mm):
   165 mm tall, 90 mm maximum diameter, narrowing to a 28 mm neck over a coaxial feed bore.
3. A 110 mm flange with six M4 holes (est.) carries it; the shell wall is 2 mm (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wavelength` | 136.3 mm | est.: S-band TT&C (about 2.2 GHz) assumed | +-15 % |
| `height` | 165 mm | est.: about 1.2 wavelengths overall, a common size for a broadband omni radiator | +-50 mm |
| `max_dia` | 90 mm | est.: teardrop maximum diameter, about 0.65 wavelength | +-30 mm |
| `neck_dia` | 28 mm | est.: narrow end of the teardrop where the coaxial feed enters | +-10 mm |
| `wall` | 2 mm | est.: printed radiator wall | +-1 mm |
| `flange_dia` | 110 mm | est.: mounting flange | +-20 mm |
| `flange_t` | 5 mm | est. | +-2 mm |
| `coax_bore` | 12 mm | est.: TNC/SMA-class coaxial feed bore | +-4 mm |
| `bolt_dia` | 4.4 mm | est.: M4 clearance holes, six on a 94 mm circle | +-1 mm |

## What the evidence pins down

- one-piece printed aluminum body replacing a hand-soldered assembly (S1)
- teardrop outline (S2)

## Still guessed

- size, wall and internal features (S1 says the part can only be made by AM, so it has internal geometry not drawn here)
- the feed and connector
- **Plausible, not from evidence:** every dimension (S-band sizing)
- **Plausible, not from evidence:** a hollow teardrop radiator fed by a coaxial bore through the neck
- **Plausible, not from evidence:** the mounting flange and its bolt pattern
- **Plausible, not from evidence:** 6061-RAM2: S1 says a 6061-based aluminum alloy

## Model and FT-1

- Bounding box 109.9 × 110.0 × 165.0 mm, volume 118.7 cm³ (320.6 g in 6061-RAM2 by handbook density; 317.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.136x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.1 (up axis x, height 109.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.136 (up axis x, height 109.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.114 (up axis y, height 109.97 mm)
- Fine features: smallest wall 0.273 mm at 0.136 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.6 mm at 0.136 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the teardrop at 0.22x (about 24 x 24 x 36 mm) on the D40 plate, or a full-size 11 mm ring slice of the flange and neck

## Printing it on FT-1

The whole antenna (110 x 110 x 165 mm, est.) is far larger than FT-1's beds. A 0.22x model fits the D40 plate
lying on its side; the closed teardrop dome needs internal supports or a drain hole. FT-1 prints AlSi10Mg, not the
6061-type alloy of the flight part, so the print is a shape check.
