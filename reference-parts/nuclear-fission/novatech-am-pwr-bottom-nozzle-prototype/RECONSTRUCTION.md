# Monolithic AM PWR bottom nozzle with integral debris filter and fuel-rod locking: 5 x 5-rod Phase I prototype section, Alloy 718 (NovaTech): reconstruction

Bottom end fitting of a 17x17 PWR fuel assembly that also filters debris and locks the fuel rods in place; NovaTech printed 5 x 5-rod sections to test the concept (S1).

Catalog row `novatech-am-pwr-bottom-nozzle-prototype` in [`../catalog.md`](../catalog.md). Process AM (process not stated; LPBF likely, est.) [S1], material Alloy 718. **Fidelity D**: Only the lattice (12.598 mm pitch, S3) and the 5 x 5-rod size of the Phase I prototypes (S1) are public; the internal filter, the seats and the locking feature are redacted (patent pending) and are drawn as a plausible three-level filter with rod seats.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`novatech-am-pwr-bottom-nozzle-prototype.step`](novatech-am-pwr-bottom-nozzle-prototype.step), [`novatech-am-pwr-bottom-nozzle-prototype.stl`](novatech-am-pwr-bottom-nozzle-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3-D Printing of Nuclear Fuel Assembly Nozzles and End Spacer Grids (AMM Technical Review Meeting webinar, Dec 17-18, 2019)](https://www.energy.gov/sites/prod/files/2020/05/f74/ne-3D-printing-fuel-assembly-042320.pdf) (NovaTech / US DOE Office of Nuclear Energy, 2020-04-23) | US-gov public domain | objectives, requirements, Phase I/II tests, HFIR plan |
| S2 | [Preliminary Research into the Viability of Additive Manufacturing of Nuclear Fuel Assembly Components (DOE-NOVATECH-15902-1, Phase I final report)]() (NovaTech, 2017) | US-gov public domain | cited in [S1]; not located |
| S3 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | 17x17: rod pitch 0.496 in, overall 8.426 x 8.426 in, 24 guide thimbles + 1 instrument thimble, 2250 psia |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The block is a 5 x 5-rod section on the AP1000 17x17 pitch (S3). Inside, flow enters through 2.0 mm inlet holes on a 4.2 mm grid, crosses a plenum, passes a filter plate whose 1.2 mm holes sit on the same grid shifted half a step (a tortuous path with no straight line through), crosses a second plenum and leaves through exits at the 16 nodes between rods. Each rod sits in a seat with a hexagonal locking pocket. All of the interior is plausible: NovaTech's design is redacted (S1).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `assembly_nozzle_envelope` | 214.02 mm | S3 Table 4.1-1 (8.426 in, stated) — full 17x17 nozzle envelope (context; the printed prototypes are 5 x 5-rod sections) | +-0.3 |
| `rod_pitch` | 12.598 mm | S3 Table 4.1-1 (0.496 in, stated) — rod pitch | +-0.01 |
| `n_rods` | 5 rods per side | S1 (Phase I prototypes are 5 x 5-rod sections of a 17x17 nozzle, stated) — prototype rods per side | +-0 |
| `5x5_prototype_width` | 62.99 mm | est.: 5 x 12.598 mm pitch — 5x5 prototype width | +-1 |
| `height` | 32 mm | est.: not stated; a 5 x 5 section of a nozzle-height block with three filter levels — prototype height | +-12 |
| `rim` | 2 mm | est.: side wall of the section — side wall | +-1 |
| `plate_bot` | 6 mm | est. — inlet plate thickness | +-2 |
| `plate_mid` | 4 mm | est. — filter plate thickness | +-2 |
| `plate_top` | 8 mm | est.: must hold the rod seat and its locking pocket — top (seat) plate thickness | +-3 |
| `z_mid` | 13 mm | est.: bottom of the filter plate (7 mm plenum above the inlet plate) — filter plate bottom height | +-3 |
| `inlet_hole` | 2 mm | est.: S1 calls for a filtering flow path of small holes or tortuous channels; sizes not public — inlet hole diameter | +-1 |
| `filter_hole` | 1.2 mm | est.: finer than the inlet holes and staggered from them — filter hole diameter | +-0.5 |
| `hole_pitch` | 4.2 mm | est.: one third of the rod pitch — inlet and filter hole pitch | +-1 |
| `exit_hole` | 3.5 mm | est.: exit between four rods, where the bundle flow area is — exit hole diameter at the nodes | +-1 |
| `post_d` | 8 mm | est.: solid column under each rod seat — post diameter | +-2 |
| `seat_d` | 7 mm | est.: bore for the turned lower end cap (S1: end caps lathe-turned and wobble-broached) — rod seat bore | +-1 |
| `seat_depth` | 6 mm | est. — rod seat depth | +-2 |
| `lock_af` | 5 mm | est.: hexagonal locking pocket for a broached end-cap feature (shape not public) — locking pocket across flats | +-1 |
| `lock_depth` | 4 mm | est. — locking pocket depth below the seat | +-2 |

## What the evidence pins down

- 5 x 5-rod sections of a 17x17 bottom nozzle printed in Inconel 718 as Phase I prototypes (S1)
- the full nozzle must fit the existing envelope (8.426 in square, S3) and combines the debris filter with fuel-rod locking (S1)
- rod-locking end caps made by lathe turning plus wobble broaching (S1)

## Still guessed

- the whole internal layout: filter form, hole sizes, plenums
- the locking feature
- height
- **Plausible, not from evidence:** flow path drawn as an inlet plate (2.0 mm holes), a plenum, a filter plate (1.2 mm holes on a grid shifted half a step, so no straight line through) and a second plenum under the seat plate
- **Plausible, not from evidence:** rod seats as 7 mm bores with a 5 mm hexagonal locking pocket for a broached end-cap feature
- **Plausible, not from evidence:** solid posts under the seats; exits at the 16 nodes between four rods; the 32 mm height

## Model and FT-1

- Bounding box 63.0 × 63.0 × 32.0 mm, volume 84.6 cm³ (692.7 g in Alloy 718 by handbook density; 225.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.402x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.344 (up axis z, height 32.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.402 (up axis z, height 32.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.238 (up axis x, height 62.99 mm)
- Fine features: smallest channel/hole 0.482 mm at 0.402 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole 63 x 63 mm section is the prototype; on FT-1 print a 3 x 3-rod part of it (38 x 38 x 15 mm, cut down from 32 mm) on D40

## Printing it on FT-1

The 5 x 5 section is 63 x 63 x 32 mm: too wide for T3 (47 mm) and D40. A 3 x 3-rod piece (about 38 x 38 mm) fits D40 if cut to 15 mm tall, which keeps the seat plate and the filter plate. The 1.2 mm filter holes are fine for LPBF; the plenum roofs are flat 5 mm spans that need either supports or a printable roof (for example 45-degree chamfers), which a real design would have.
