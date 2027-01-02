# Titanium lattice sport eyewear frame (Rudy Project Performance 40, LPBF; typical sport-frame size): reconstruction

A sport frame that holds the lenses in front of the eyes; the printed lattice makes it light while keeping it stiff (S1).

Catalog row `rudy-project-sisma-titanium-lattice-eyewear` in [`../catalog.md`](../catalog.md). Process LPBF (Sisma system), material titanium (grade not stated; drawn as Ti-6Al-4V). **Fidelity D**: stated: LPBF titanium with a weight-saving lattice (S1). No dimension, lattice cell or machine model was given; the size is that of a typical sport frame and the lattice is a coarse stand-in.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`rudy-project-sisma-titanium-lattice-eyewear.step`](rudy-project-sisma-titanium-lattice-eyewear.step), [`rudy-project-sisma-titanium-lattice-eyewear.stl`](rudy-project-sisma-titanium-lattice-eyewear.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Anniversary eyewear blends heritage with advanced manufacturing](https://3dprintingindustry.com/news/anniversary-eyewear-blends-heritage-with-advanced-manufacturing-248762/) (3D Printing Industry, 2026-02-06) | copyrighted, cited only | Performance 40 titanium lattice frame, LPBF, Sisma; 100 units; the lattice cuts weight while keeping rigidity; product photos not scaled |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives only the process, material and lattice idea. A typical sport frame is drawn: 136 mm front, two 56 x 38 mm
   lens openings, a 14 mm bridge gap.
2. A 7 x 6 mm brow bar carries the lattice: one 2.0 mm channel along its length crossed by 2.0 mm through channels at
   4.2 mm pitch.
3. Two 125 mm temples carry a window row and a core channel in the same way.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 136 mm | est.: overall front width of a sport frame (typical 130-145 mm) | +-6 % |
| `lens_w` | 56 mm | est.: lens opening width | +-5 mm |
| `lens_h` | 38 mm | est.: lens opening height | +-4 mm |
| `bridge` | 14 mm | est.: nose bridge gap | +-3 mm |
| `plate_t` | 3.5 mm | est.: front plate thickness | +-1 mm |
| `brow_h` | 7 mm | est.: height of the thick brow bar that carries the lattice | +-2 mm |
| `brow_t` | 6 mm | est.: brow bar thickness (front to back) | +-1.5 mm |
| `temple_len` | 125 mm | est.: temple length (straight arm printed in one piece) | +-10 mm |
| `temple_h` | 8 mm | est.: temple height | +-1.5 mm |
| `temple_t` | 3.6 mm | est.: temple thickness | +-0.6 mm |
| `pore` | 2 mm | est.: lattice pore width (real unit cell not published) | +-0.7 mm |
| `pitch` | 4.2 mm | est.: lattice pitch | +-1 mm |

## What the evidence pins down

- LPBF titanium, lattice used to cut weight while keeping rigidity, a 100-unit run (S1)

## Still guessed

- all sizes
- the lattice unit cell
- the hinge or joint
- the lens shape
- **Plausible, not from evidence:** a flat front with a thick brow bar and two rounded-rectangle lens openings
- **Plausible, not from evidence:** a brow-bar lattice of one internal channel crossed by 2.0 mm through channels at 4.2 mm pitch
- **Plausible, not from evidence:** straight 125 mm temples with a window row and an internal channel
- **Plausible, not from evidence:** all sizes

## Model and FT-1

- Bounding box 136.0 × 50.0 × 126.8 mm, volume 16.4 cm³ (None g in titanium (grade not stated; drawn as Ti-6Al-4V) by handbook density; 43.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.22x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.193 (up axis y, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.118 (up axis z, height 126.75 mm)
- Fine features: smallest channel/hole 0.44 mm at 0.22 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 40 mm length of the brow bar, at full size

## Printing it on FT-1

The frame is about 136 x 50 mm in front and 127 mm deep, so it does not fit FT-1 whole; print a 40 mm length of the
brow bar at full size, or the front alone at about 0.8x. Walls of 2.0 mm and pores of 2.0 mm are above the 0.40 and
0.8 mm lines.
