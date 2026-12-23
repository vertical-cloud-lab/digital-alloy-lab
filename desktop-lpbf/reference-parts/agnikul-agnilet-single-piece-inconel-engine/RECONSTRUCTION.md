# Agnikul Agnilet single-piece printed semi-cryogenic engine (6.2 kN, Inconel, LPBF): reconstruction

The Agnilet is the engine of Agnikul's Agnibaan launcher: a 6.2 kN LOX / aviation-turbine-fuel engine printed as a single Inconel piece with its injector plate, igniter, chamber, nozzle and fuel-cooled channels, no welds or fasteners (S1, S2). One Agnilet flew the Agnibaan SOrTeD suborbital mission on 30 May 2024; clusters of them are planned for the orbital vehicle (S2 FIG. 9).

Catalog row `agnikul-agnilet-single-piece-inconel-engine` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: the outline and features (injector plate with element ring, side inlet block, mounting lug, throat, base manifold with a side port) are read from the patent's overall view (S2 FIG. 5, perspective, no dimensions); the scale comes from a throat sized for 6.2 kN at an estimated 35 bar; the patent's 5-6 kg engine mass suggests the real engine is up to 1.3x larger.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`agnikul-agnilet-single-piece-inconel-engine.step`](agnikul-agnilet-single-piece-inconel-engine.step), [`agnikul-agnilet-single-piece-inconel-engine.stl`](agnikul-agnilet-single-piece-inconel-engine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Agnikul wins US patent for its new single-piece 3D printed Inconel engine](https://3dprintingindustry.com/news/agnikul-wins-us-patent-for-its-new-single-piece-3d-printed-inconel-engine-243417/) (3D Printing Industry, 2025) | copyrighted, cited only | single-piece Inconel engine, no welds, joints or fasteners; ~1 m Inconel engine |
| S2 | [Manufacturing of a single piece rocket engine (US 12,313,024 B2)](https://patents.google.com/patent/US12313024B2/en) (Agnikul Cosmos Pvt Ltd, 2025-05-27) | US patent (public domain drawings) | claims: injector plate, chamber, igniter, nozzle and regenerative channels in one LPBF part; Inconel 718 or CuCrZr; about 5-6 kg against 20-25 kg conventional; under 96 h to make; FIG. 5 overall engine (proportions read here); FIG. 6 depowdering orientations |
| S3 | [3D printed rocket (Agnikul's Agnibaan SOrTeD)](https://spectrum.ieee.org/3d-printed-rocket) (IEEE Spectrum, 2024) | copyrighted, cited only | EOS metal printer, about three days per engine, Inconel; 6.2 kN per engine (via search summary) |

Committed reference images (public domain or openly licensed only):

- [`ref-us12313024-fig5.png`](ref-us12313024-fig5.png): US 12,313,024 B2 drawing sheet with FIG. 5, the overall single-piece engine (downsized) (S2; US patent drawing (public domain))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 FIG. 5 (patent perspective view) gives the outline against the chamber's outside diameter: plate 1.14x,
   throat outside 0.5x, exit about 1.18x, cylinder 0.93x and nozzle 0.79x long; plus the inlet block, lug, base
   manifold with a side port, and a ring of channels in the wall (detail 508).
2. Scale (est.): At = F / (Cf Pc) with F = 6.2 kN (S3), Pc = 35 bar (est.), Cf = 1.45 (eps 5, sea level) gives
   Dt = 39.5 mm.
3. Check: S2 gives 5-6 kg for the engine; the model is about 2.3 kg in IN718 (part.yaml), so the scale may be
   low by up to 1.3x (equivalent to Pc near 20 bar) or the real walls and head are heavier.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 6.2 kN | S3 and Agnikul's vehicle page: 6.2 kN per engine (stated), taken as sea level | +-5 % |
| `pc` | 35 bar | est.: chamber pressure not published | +-30 % |
| `gamma` | 1.22 - | est.: LOX / kerosene-type fuel | +-0.03 |
| `eps` | 5 - | S2 FIG. 5: exit inside about 2.25 x the throat (read), close to sea-level optimum at 35 bar | +-1.5 |
| `cf_eff` | 0.97 - | est. | +-0.02 |
| `contraction` | 4.5 - | S2 FIG. 5: chamber about 2 x the throat outside diameter | +-1 |
| `cyl_ratio` | 0.93 - | S2 FIG. 5: cylinder about 0.93 x the chamber outside diameter long | +-0.15 |
| `nozzle_ratio` | 0.79 - | S2 FIG. 5: nozzle about 0.79 x the chamber outside diameter long | +-0.15 |
| `conv_angle` | 35 deg | S2 FIG. 5 | +-8 deg |
| `plate_ratio` | 1.14 - | S2 FIG. 5: injector plate about 1.14 x the chamber outside diameter | +-0.08 |
| `hot_wall` | 0.8 mm | est. | unknown |
| `chan_h` | 1.5 mm | est. | unknown |
| `closeout` | 1.5 mm | est. | unknown |
| `chan_n` | 40 count | est.: S2 FIG. 5 detail 508 shows a ring of channels in the wall, count not legible | unknown |
| `chan_frac` | 0.5 - | est. | unknown |
| `plate_t` | 16 mm | est.: injector plate with its fuel manifold | +-5 mm |
| `elements_outer` | 8 count | S2 FIG. 5: eight marks on the outer ring of the injector plate | +-2 |
| `elements_inner` | 8 count | S2 FIG. 5 detail 502: a ring of about eight orifices round the central element | +-2 |
| `orifice_d` | 1.2 mm | est.: element orifice | unknown |
| `mass_check` | 5.5 kg | S2: engine about 5-6 kg (stated); the model's IN718 mass is compared against it | +-0.5 |

## What the evidence pins down

- one printed piece containing injector plate, igniter, chamber, nozzle and regenerative channels (S2 claim 6)
- outline ratios against the chamber diameter (S2 FIG. 5)
- throat 39 mm from At = F / (Cf Pc), Cf = 1.45
- mass check: the model weighs about 2.3 kg in IN718, under half the patent's 5-6 kg, so the real engine is likely larger (a chamber pressure nearer 20 bar would scale it about 1.3x) or much thicker-walled than drawn

## Still guessed

- chamber pressure and every absolute dimension
- channel count and the injector element design (S2 claims pintle, coaxial or showerhead)
- the ~1 m single-piece engine (Agnite) named in S1 is not drawn
- **Plausible, not from evidence:** chamber pressure (35 bar), hence the absolute size
- **Plausible, not from evidence:** 40 channels of 1.5 mm under a 0.8 mm wall
- **Plausible, not from evidence:** element orifices, plate manifold, igniter bore, inlet block and lug sizes

## Model and FT-1

- Bounding box 131.7 × 130.1 × 220.3 mm, volume 286.7 cm³ (2347.7 g in IN718 by handbook density; 765.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.115x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0846 (up axis y, height 130.08 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.115 (up axis y, height 130.08 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0842 (up axis x, height 131.46 mm)
- Fine features: smallest wall 0.0922 mm at 0.115 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.138 mm at 0.115 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole engine at about 0.11x on the D40 plate, or a full-size 36 mm core of the injector plate

## Printing it on FT-1

At roughly 130 mm across and 0.22 m tall, the Agnilet is the smallest whole engine in this batch, yet still over FT-1's
beds at full size. A full-size 36 mm core of the injector plate (15 mm tall) on the D40 plate tests the 1.2 mm
orifices; a full-size 10 mm ring of the throat with its 1.5 mm channels fits the D40 plate too.
