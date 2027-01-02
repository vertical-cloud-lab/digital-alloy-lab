# Baker Hughes topology-optimized acoustic receiver prongs for an LWD tool ('wriggling worms'): reconstruction

Part of the receiver array of a logging-while-drilling sonic tool, which listens to acoustic waves through the formation while drilling. The prong shape was optimized for how the sound travels (S1).

Catalog row `baker-hughes-lwd-acoustic-receiver-prongs` in [`../catalog.md`](../catalog.md). Process Metal AM (type not stated; LPBF, est.), material Steel (grade not stated). **Fidelity D**: S1 gives only a description: straight prongs redesigned by topology optimization into shapes like wriggling worms. The base, the number, size and wave of the prongs are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`baker-hughes-lwd-acoustic-receiver-prongs.step`](baker-hughes-lwd-acoustic-receiver-prongs.step), [`baker-hughes-lwd-acoustic-receiver-prongs.stl`](baker-hughes-lwd-acoustic-receiver-prongs.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D Printing in the Oil Field Kicks Into Production Mode](https://jpt.spe.org/3d-printing-oil-field-kicks-production-mode) (Journal of Petroleum Technology (SPE), 2016-07-31) | copyrighted, cited only | Baker Hughes LWD acoustic receiver prongs: straight vertical prongs redesigned by topology optimization based on sound-wave behavior; the printed prongs look like 'a bunch of wriggling worms' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 describes the redesign in words only.
2. The model is a 34 mm base with a sensor pocket and six 1.6 mm prongs swept along wavy splines (two periods, 1.4 mm amplitude, phases staggered), with pads at the tips.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 34 mm | est.: receiver mount base | +-10 |
| `base_w` | 16 mm | est. | +-5 |
| `base_t` | 4 mm | est. | +-2 |
| `n_prongs` | 6 count | est.: 'a bunch' (S1) | +-3 |
| `prong_d` | 1.6 mm | est.: prong diameter | +-0.6 |
| `prong_len` | 22 mm | est. | +-8 |
| `amp` | 1.4 mm | est.: lateral amplitude of the waves | +-0.8 |
| `periods` | 2 count | est. | +-1 |
| `pad_d` | 3 mm | est.: contact pad at each prong tip | +-1 |
| `pocket_d` | 8 mm | est.: sensor (piezo) pocket | +-3 |

## What the evidence pins down

- prongs in an LWD acoustic receiver, redesigned from straight by topology optimization based on sound-wave behavior and printed (S1)
- their look: 'a bunch of wriggling worms' (S1)

## Still guessed

- everything about the geometry
- what the prongs connect to
- the alloy
- **Plausible, not from evidence:** 34 x 16 x 4 mm base with an 8 mm sensor pocket
- **Plausible, not from evidence:** six 1.6 mm prongs, 22 mm tall, waving 1.4 mm about two periods, each with a 3 mm pad

## Model and FT-1

- Bounding box 34.0 × 16.0 × 27.5 mm, volume 2.4 cm³ (18.8 g in Steel (grade not stated) by handbook density; 6.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.864x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.688 (up axis y, height 16.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.864 (up axis y, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.545 (up axis z, height 27.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part at 0.86x on D40; or, at full size, an 11 mm slice lying down holding three prongs on T3

## Printing it on FT-1

At 34 x 16 x 27.5 mm, the part is too tall for FT-1's beds (11-15 mm) in any orientation; at 0.86x it fits D40 standing up. Standing
up, the 1.6 mm wavy prongs test thin curved overhangs without supports, which is what topology-optimized shapes demand; at full
size, an 11 mm slice lying down on T3 holds three prongs.
