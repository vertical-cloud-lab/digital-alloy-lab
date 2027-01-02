# DIII-D LLAMA Lyman-alpha camera head: printed Inconel septum with an embedded 6 mm water loop, and its printed Inconel shutter: reconstruction

Water-cooled printed backbone of DIII-D's in-vessel Lyman-alpha pinhole camera, with its printed shutter.

Catalog row `diii-d-llama-am-inconel-septum-and-shutter` in [`../catalog.md`](../catalog.md). Process metal AM (process not stated; LPBF, est.), material Inconel (grade not stated). **Fidelity C**: the 6 mm cooling loop and the pinhole sizes are stated in S1 and S2; the septum's length, width and thickness, the tube diameter, the loop path and the shutter are scaled from S1 fig. 1 (2.5 cm scale bar).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-llama-am-inconel-septum-and-shutter.step` and `diii-d-llama-am-inconel-septum-and-shutter.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A 1D Lyman-alpha profile camera for plasma edge neutral studies on the DIII-D tokamak (Rev. Sci. Instrum. 92, 033523)](https://doi.org/10.1063/5.0024115) (MIT Plasma Science and Fusion Center; Princeton Plasma Physics Laboratory, 2021-03) | copyrighted, cited only (DOE accepted manuscript: https://www.osti.gov/biblio/1779094) | sec. II: printed Inconel septum with an embedded 6 mm cooling loop welded into the flange, 850 kPa water; curved printed Inconel shutter driven by a pneumatic actuator through the septum; 2 x 8 mm pinhole; fig. 1b-d CAD (2.5 cm scale bar) and photo; fig. 3 air side |
| S2 | [Upgrade of the Lyman-alpha diagnostic system on DIII-D for main chamber edge neutral studies (Rev. Sci. Instrum. 95)](https://doi.org/10.1063/5.0219488) (MIT Plasma Science and Fusion Center and partners, 2024) | copyrighted, cited only (DOE accepted manuscript: https://www.osti.gov/biblio/2447387) | ALPACA head about 43 cm x 7 cm in vacuum on a 4 5/8 in ConFlat, same printed Inconel septum design; HFS pinhole 1 x 8 mm; two LLAMA heads swapped between campaigns |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 150 x 44 x 12 mm plate on the head's axis with a 44 mm front cap. A 6 mm U-loop runs along both long edges and across the front, leaving through two tube stubs at the flange end; a 4 mm channel for the shutter rod runs along the middle. Each face has a detector-box seat at mid-length and a pinhole boss near the front with an 8 mm slot (2 mm wide). The shutter is a 1.5 mm band on the outer tube's radius, shown closed over the pinholes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `len` | 150 mm | est.: S1 fig. 1b-c, flange face to the front cap, scaled from the 2.5 cm bar (147-158 mm) | +-15 |
| `tube_d` | 48 mm | est.: S1 fig. 1c, head height with the fig. 1b scale bar | +-6 |
| `wid` | 44 mm | est.: the septum spans the tube bore (tube minus about 2 x 2 mm wall) | +-6 |
| `thk` | 12 mm | est.: edge-on width in S1 fig. 1b; must enclose the 6 mm loop | +-3 |
| `loop_d` | 6 mm | S1 sec. II: embedded 6 mm cooling loop | +-0 |
| `loop_edge` | 6.5 mm | est.: loop legs along the long edges (S1 fig. 1c, blue path) | +-3 |
| `loop_front` | 10 mm | est.: loop turns across the plate behind the front cap | +-5 |
| `stub_len` | 12 mm | est.: tube ends past the plate, welded into the flange (S1) | +-6 |
| `stub_od` | 9 mm | est. | +-2 |
| `rod_d` | 4 mm | est.: channel for the shutter push rod along the septum (S1) | +-1.5 |
| `cap_t` | 4 mm | est.: front end cap (S1 fig. 1b) | +-2 |
| `pin_w` | 2 mm | S1 sec. II: LFS pinhole 2 x 8 mm (pinholes are waterjet cut in rotatable mounts) | +-0 |
| `pin_h` | 8 mm | S1 sec. II, S2 table I | +-0 |
| `mount_x` | 130 mm | est.: pinhole and mirror region near the front (S1 fig. 1b) | +-10 |
| `box_l` | 34 mm | est.: detector-box seat, mid-length (S1 fig. 1b) | +-8 |
| `box_w` | 26 mm | est. | +-6 |
| `box_x` | 70 mm | est. | +-15 |
| `shut_w` | 10 mm | est.: shutter band, S1 fig. 1b-c | +-3 |
| `shut_t` | 1.5 mm | est. | +-0.5 |
| `shut_arc` | 150 deg | est.: band wraps the pinhole side of the tube | +-30 |

## What the evidence pins down

- printed Inconel septum with an embedded 6 mm water loop, pressurized to 850 kPa, tube ends welded into the flange (S1)
- curved printed Inconel shutter, slid by a pneumatic actuator through the septum (S1)
- in DIII-D since 2019; two heads swapped between campaigns; ALPACA twin installed 2024 (S1, S2)

## Still guessed

- the overall plate size (scaled, +-10 %)
- loop routing
- mirror and detector mounts
- **Plausible, not from evidence:** U-shaped loop along both long edges
- **Plausible, not from evidence:** front end cap printed with the septum
- **Plausible, not from evidence:** detector-box seats and pinhole bosses as simple pads and recesses
- **Plausible, not from evidence:** shutter band arc and width

## Model and FT-1

- Bounding box 166.0 × 48.0 × 50.2 mm, volume 75.1 cm³ (None g in Inconel (grade not stated) by handbook density; 200.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.229x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.229 (up axis y, height 47.97 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.212 (up axis y, height 47.97 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.123 (up axis y, height 47.97 mm)
- Fine features: smallest channel/hole 0.459 mm at 0.229 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 100 x 44 x 11 mm slab of the septum with both loop legs and the rod channel

## Printing it on FT-1

150 mm long: print a full-size 11 mm slab of the plate's middle (the 6 mm loop legs and the rod channel inside 12 mm of metal), lying flat, or the whole septum at about 0.7 scale on T3.
