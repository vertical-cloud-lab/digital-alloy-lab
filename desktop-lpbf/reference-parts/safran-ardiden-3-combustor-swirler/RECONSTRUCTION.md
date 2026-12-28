# Safran Ardiden 3 combustor swirler (SLM; shape after the conventional AM injector in Safran's ERF 2016 paper): reconstruction

Air swirler of the Ardiden 3 (Ka-62, AC352) turboshaft's reverse-flow annular combustor: it sits round a fuel nozzle in the combustor dome and swirls the primary air through rows of radial ports to atomize the fuel and anchor the flame. Safran said in 2015 that its Bordes SLM line would make them (S1).

Catalog row `safran-ardiden-3-combustor-swirler` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material IN625. **Fidelity D**: no published image or dimension of the Ardiden 3 swirler; the shape follows the printed conventional-combustor injector in S2 Fig. 10, which we infer is this kind of part, with all sizes estimated (+-30 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-ardiden-3-combustor-swirler.step`](safran-ardiden-3-combustor-swirler.step), [`safran-ardiden-3-combustor-swirler.stl`](safran-ardiden-3-combustor-swirler.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran Turbomeca Invests in AM for Helicopter Engines](https://www.digitalengineering247.com/article/safran-turbomeca-invests-in-am-for-helicopter-engines/additive-manufacturing) (Digital Engineering 24/7, 2015-01-19) | copyrighted, cited only | SLM 'will also be used to manufacture Ardiden 3 combustor swirlers' (via search excerpt); Bordes SLM machine qualified for series production |
| S2 | [The Safran Helicopter Engine Spinning Flame Combustor Concept to Meet Customer Needs](https://dspace-erf.nlr.nl/server/api/core/bitstreams/af0d0c39-2cde-40ad-9cdf-3193f03e8251/content) (Safran Helicopter Engines, 42nd European Rotorcraft Forum, Lille, 2016) | copyrighted, cited only | Fig. 10 (left): AM fuel injector of a conventional (axial-flow-dome) combustor: a machined front plate and spigot on an as-built body ringed by two rows of rectangular radial swirl ports |
| S3 | [Turbomeca Ardiden (EASA TCDS E.103 data as summarized)](https://en.wikipedia.org/wiki/Turbomeca_Ardiden) (Wikipedia, 2026) | CC BY-SA 4.0 (text) | engine: two centrifugal compressor stages, reverse-flow annular combustor, 1 HP + 2 PT stages, about 1,244-1,285 mm long, 215-227 kg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. No Ardiden 3 swirler image or dimension is public. S2 Fig. 10 (left) shows a printed fuel injector for a
   conventional combustor: a machined front plate and spigot on an as-built body ringed by two staggered rows of
   square ports. We take it as the pattern for this swirler (inference, not stated by Safran).
2. Size from the injector beside it in the same photo (about 1.2 x its 28 mm tube, allowing for perspective):
   34 mm OD, 26 mm long (+-30 %).
3. Ports: 2 rows of 12, 3 mm square, offset 6 mm from the radial line so the air enters tangentially.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 34 mm | S2 Fig. 10, about 1.2 x the 28 mm injector tube beside it (perspective-corrected est.) | +-30 % |
| `body_od` | 32 mm | S2 Fig. 10, the as-built swirler band sits just inside the machined plate | +-30 % |
| `length` | 26 mm | S2 Fig. 10, about 0.75 x the OD including the spigot | +-30 % |
| `plate_t` | 4 mm | S2 Fig. 10, machined front plate about 0.12 x OD | +-1.5 |
| `spigot_od` | 14 mm | S2 Fig. 10, about 0.41 x OD | +-3 |
| `spigot_id` | 10.5 mm | S2 Fig. 10, bore about 0.31 x OD | +-2 |
| `spigot_len` | 6 mm | S2 Fig. 10 | +-2 |
| `cavity_dia` | 22 mm | plausible: mixing chamber inside the swirler band | unknown |
| `nozzle_hole` | 8 mm | plausible: back-plate hole for the fuel nozzle tip | unknown |
| `rows` | 2 count | S2 Fig. 10, two staggered rows of ports |  |
| `ports_per_row` | 12 count | S2 Fig. 10, 6-7 ports visible per half turn | +-2 |
| `port_w` | 3 mm | S2 Fig. 10, square ports about 0.09 x OD | +-1 |
| `port_offset` | 6 mm | est.: tangential offset of each port from the radial line, giving swirl | +-2 |

## What the evidence pins down

- the Ardiden 3 swirlers are made by SLM at Bordes (S1)
- the Ardiden 3 combustor is reverse-flow annular (S3), so it takes swirler-type injection systems in the dome (inferred)
- S2 Fig. 10's conventional AM injector: machined front plate and spigot, as-built body with two staggered rows of square radial swirl ports

## Still guessed

- everything dimensional
- number of swirlers per combustor
- the fuel nozzle seated in it
- **Plausible, not from evidence:** the identification of S2 Fig. 10's left part with the Ardiden 3 swirler
- **Plausible, not from evidence:** absolute size
- **Plausible, not from evidence:** internal mixing chamber, back-plate nozzle hole, port count and tangential offset
- **Plausible, not from evidence:** material IN625 (S1: nickel superalloy powder for the Bordes SLM parts)

## Model and FT-1

- Bounding box 34.0 × 34.0 × 26.0 mm, volume 10.2 cm³ (86.2 g in IN625 by handbook density; 27.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.577x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis z, height 26.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis z, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.577 (up axis z, height 26.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole swirler (34 mm OD, 26 mm long) split in two 13 mm halves on the D40 plate, or 0.55x whole

## Printing it on FT-1

At 34 mm across the swirler fits the D40 plate's diameter but is 26 mm long; print it in two 13 mm halves split
across the ports, or whole at 0.55x (ports 1.7 mm). Build with the axis vertical so the square ports grow as
short horizontal tunnels (3 mm roofs, bridgeable). The spigot bore and nozzle hole are simple vertical holes.
