# Printed titanium tail section of Riptide's deep-rated 7.5 in micro-UUV (DARPA Phase II SBIR, 1,500 m design depth): reconstruction

Pressure-hull tail section of a 7.5 in unmanned underwater vehicle for 1,500 m, holding the thruster end of the vehicle (S1, S2).

Catalog row `riptide-darpa-deep-uuv-printed-titanium-tail-section` in [`../catalog.md`](../catalog.md). Process Metal 3D printing, titanium; process not stated (S1, S2), material Ti-6Al-4V. **Fidelity C**: The 7.5 in diameter is stated (S1, S2); length, spigot, side port, hub and rib count are scaled from it in Riptide's photo of the first-article tail (S2 fig. 4). Wall, end plate and rib depth are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `riptide-darpa-deep-uuv-printed-titanium-tail-section.step` and `riptide-darpa-deep-uuv-printed-titanium-tail-section.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sea-Air-Space 2018: Riptide to test compact UUV for DARPA](https://www.shephardmedia.com/news/uv-online/sea-air-space-2018-riptide-test-compact-uuv-darpa/) (Shephard Media, 2018-04-09) | copyrighted, cited only | DARPA Phase II SBIR; 7.5 in diameter; aluminum mid-body, nose and tail of 3-D printed titanium; one UUV built, two more for sea testing |
| S2 | [Taking UUVs faster, further and deeper (Riptide Autonomous Solutions)](https://www.marinetechnologynews.com/news/taking-faster-further-deeper-561623) (Marine Technology News, 2018-06-14) | copyrighted, cited only (figure 4 photo: Riptide) | 1,500 m design objective, 7.5 in diameter; figure 4 compares the standard printed nylon (300 m) tail with the first-article printed titanium (1,500 m) tail section, whose volume was reduced for cost; seal and pressure tests of the hull sections passed; first vehicle in first-article testing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A cup: a 190.5 mm cylinder closed at one end, with a machined 173 mm seal spigot carrying two O-ring grooves at the open end, eight radial ribs from a central hub, a radial side port and an end-plate bolt circle. Proportions are scaled from the stated 7.5 in diameter in Riptide's photo (S2 fig. 4).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 190.5 mm | S1, S2: 7.5 in vehicle diameter (stated) | +-1 mm |
| `L` | 168 mm | S2 fig. 4: length 0.88 x the diameter (scaled from the stated 7.5 in) | +-12 mm |
| `spigot_d` | 173 mm | S2 fig. 4: machined seal spigot at the open end, 0.91 x the diameter (scaled) | +-8 mm |
| `spigot_l` | 35 mm | S2 fig. 4: spigot band 0.18 x the diameter (scaled) | +-8 mm |
| `groove_w` | 4 mm | est.: O-ring groove width (two grooves show in S2 fig. 4) | +-1.5 mm |
| `groove_h` | 2.5 mm | est.: O-ring groove depth | +-1 mm |
| `wall` | 8 mm | est.: titanium wall for the 1,500 m design depth (S2), about 15 MPa outside pressure, by thin-shell hoop stress with a factor of 2 | +-3 mm |
| `end_t` | 12 mm | est.: closed end plate | +-4 mm |
| `hub_d` | 55 mm | S2 fig. 4 (lower right): central hub 0.29 x the diameter (scaled) | +-10 mm |
| `hub_bore` | 22 mm | est.: shaft or wiring bore through the hub (a hole shows in S2 fig. 4) | +-6 mm |
| `n_ribs` | 8 count | S2 fig. 4 (lower right): eight radial ribs (counted) | exact |
| `rib_t` | 5 mm | est.: rib thickness | +-2 mm |
| `rib_l` | 100 mm | est.: ribs run from the closed end about 0.6 of the length | +-40 mm |
| `port_d` | 17 mm | S2 fig. 4 (left): radial side port, 0.09 x the diameter (scaled) | +-5 mm |

## What the evidence pins down

- 7.5 in diameter, 1,500 m design depth (S1, S2)
- a short cup-shaped section with a sealed spigot, eight radial ribs to a central hub and a side port (S2 fig. 4)
- volume reduced for cost against the 300 m nylon tail (S2)
- seal and pressure tests of the hull sections passed (S2)

## Still guessed

- wall and end-plate thickness
- rib depth
- the titanium alloy and the printing process
- hole sizes
- **Plausible, not from evidence:** 8 mm wall and 12 mm end plate (est.)
- **Plausible, not from evidence:** ribs 5 mm thick running 100 mm from the end plate (est.)
- **Plausible, not from evidence:** four end-plate bolt holes (est.)
- **Plausible, not from evidence:** Ti-6Al-4V as a stand-in (S1 and S2 say only titanium)

## Model and FT-1

- Bounding box 190.5 × 190.4 × 168.0 mm, volume 1976.2 cm³ (8754.5 g in Ti-6Al-4V by handbook density; 5276.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0893x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0655 (up axis z, height 168.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0893 (up axis z, height 168.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0893 (up axis z, height 168.0 mm)
- Fine features: smallest channel/hole 0.589 mm at 0.0893 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab through the end plate, a rib and the wall fits T3 at full size (the wall-to-end-plate corner is the pressure-critical region)

## Printing it on FT-1

190 x 190 x 168 mm: no. Whole at about 0.09x on D40 (its 168 mm length against 15 mm), or full-size slabs: an 11 mm slab of end plate, rib and wall on T3.

## Notes

A DARPA-funded development vehicle, not a weapon. The nose was also printed titanium (S1); only the tail is pictured with a scale. Riptide was later acquired by BAE Systems.
