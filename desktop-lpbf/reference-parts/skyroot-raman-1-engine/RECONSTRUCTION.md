# Skyroot Raman-1 restartable hypergolic vacuum engine (~0.9 kN), printed (envelope reconstruction): reconstruction

Raman-1 is the restartable hypergolic thruster of Skyroot's Vikram-1 orbital adjustment module (fourth stage): four of them, with one Raman-2 and four Raman Mini, give about 5.26 kN in vacuum for final orbit insertion and corrections (S2). Vikram-1 reached orbit on 18 July 2026 (S1).

Catalog row `skyroot-raman-1-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: no figure or dimension found; the envelope is sized from the stated 890 N with an estimated 8.5 bar chamber pressure and vacuum area ratio 40, so every dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`skyroot-raman-1-engine.step`](skyroot-raman-1-engine.step), [`skyroot-raman-1-engine.stl`](skyroot-raman-1-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Skyroot's Vikram-1 reaches orbit on India's first fully 3D printed rocket engine](https://3dprintingindustry.com/news/skyroots-vikram-1-reaches-orbit-on-indias-first-fully-3d-printed-rocket-engine-253353/) (3D Printing Industry, 2026) | copyrighted, cited only | Vikram-1 orbit, July 18, 2026; four Raman-1 engines (MMH/NTO) on the fourth stage; machine, alloy and part count not disclosed (via search summary) |
| S2 | [Raman Engine](https://en.wikipedia.org/wiki/Raman_Engine) (Wikipedia, 2026) | copyrighted, cited only | Raman-1 890 N; Raman-2 820 N sea level / 1,500 N vacuum; 3D printed injector plate; Vikram-1 fourth stage 4 x Raman-1 + 1 x Raman-2 + 4 x Raman Mini, about 5.26 kN; first test 12 August 2020 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Thrust 890 N (S2), taken as vacuum. Chamber pressure 8.5 bar (est., the value reported for Raman-2), area ratio
   40 (est.): Cf = 1.79, At = F / (Cf Pc) = 585 mm^2, Dt = 27.3 mm.
2. Contraction ratio 6 and L* 0.8 m (est.) give a 115 mm cylinder; 80 % bell to area ratio 40.
3. Plausible construction: fuel-cooled channels from a manifold at area ratio 6 up to the head, solid bell beyond,
   printed injector head with 18 doublet orifices and two inlets.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 0.89 kN | S2: Raman-1 890 N (stated), taken as vacuum | +-10 % |
| `pc` | 8.5 bar | est.: the nominal 8.5 bar reported for Raman-2 (search summary) applied to Raman-1 | +-30 % |
| `gamma` | 1.24 - | est.: hypergolic MMH or UDMH / NTO | +-0.03 |
| `eps` | 40 - | est.: vacuum engine | +-15 |
| `cf_eff` | 0.97 - | est. | +-0.02 |
| `contraction` | 6 - | est.: small storable engine | +-2 |
| `lstar` | 800 mm | est.: L* for hypergolic storables | +-200 mm |
| `conv_angle` | 40 deg | est. | +-8 deg |
| `hot_wall` | 0.8 mm | est. | unknown |
| `chan_h` | 1.2 mm | est. | unknown |
| `closeout` | 1 mm | est. | unknown |
| `chan_n` | 36 count | est.: plausible regenerative channels to area ratio 6 | unknown |
| `chan_frac` | 0.5 - | est. | unknown |
| `eps_cooled` | 6 - | est.: channels end at a manifold at area ratio 6; the bell beyond is solid (radiation-cooled) | +-3 |
| `head_t` | 22 mm | est.: printed injector head (S2: injector plate printed) | +-6 mm |
| `orifice_d` | 0.7 mm | est.: impinging-doublet orifice | unknown |

## What the evidence pins down

- about 890 N per Raman-1, hypergolic, restartable, four on Vikram-1's orbital adjustment module (S1, S2)
- throat about 27 mm from At = F / (Cf Pc) at the estimated 8.5 bar (Cf 1.79)

## Still guessed

- chamber pressure, area ratio, cooling scheme and every dimension
- which parts are printed (S2 names the injector plate; S1 says fully printed)
- **Plausible, not from evidence:** the whole geometry: contour, regenerative channels to area ratio 6 and a solid radiation-cooled bell beyond, injector head with doublet orifices and two inlet bosses, valve mounting pad
- **Plausible, not from evidence:** IN718 (Skyroot has not disclosed the alloy, S1)

## Model and FT-1

- Bounding box 178.4 × 178.5 × 395.0 mm, volume 462.3 cm³ (3786.1 g in IN718 by handbook density; 1234.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0841x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0616 (up axis x, height 178.44 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0841 (up axis x, height 178.44 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0501 (up axis x, height 178.44 mm)
- Fine features: smallest wall 0.0673 mm at 0.0841 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.7 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.0589 mm at 0.0841 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a full-size 36 mm core of the injector head (15 mm tall) on the D40 plate

## Printing it on FT-1

The engine (about 0.2 m across the bell, 0.4 m long) does not fit FT-1 whole. The injector head's 0.7 mm doublet
orifices are near FT-1's limit for open holes, which makes a full-size 36 mm core of the head on the D40 plate a
good resolution test.
