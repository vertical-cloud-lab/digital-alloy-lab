# Trident II D5 connector backshell (assumed 38999 size 13 straight backshell): reconstruction

Protects cable connectors inside the Trident II D5 missile; in 2016 the first additively manufactured part to fly on it (S1).

Catalog row `trident-ii-d5-connector-backshell` in [`../catalog.md`](../catalog.md). Process Metal powder-bed AM, material Aluminum alloy (AlSi10Mg stand-in). **Fidelity D**: only the 'about an inch across' size and the aluminum alloy are published (S1); everything else is a plausible standard backshell shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`trident-ii-d5-connector-backshell.step`](trident-ii-d5-connector-backshell.step), [`trident-ii-d5-connector-backshell.stl`](trident-ii-d5-connector-backshell.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Big Time Savings on Small Part: First 3-D printed component flies on U.S. Navy's Trident II D5 missile](https://news.lockheedmartin.com/2016-03-18-Big-Time-Savings-on-Small-Part-First-3-D-printed-Component-Flies-on-U-S-Navys-Trident-II-D5-Missile) (Lockheed Martin, 2016-03-18) | copyrighted, cited only | text: 'about an inch across', aluminum alloy, protects cable connectors in the missile |
| S2 | [MIL-DTL-38999 Series III circular connector, shell size 13 (generic envelope)](https://quicksearch.dla.mil/) (US DoD / connector industry, n/a) | standard (dimensions used as order-of-magnitude only; no drawing copied) | rear accessory thread about 0.8125-20 UNEF and shell OD about 21 mm for size 13 (assumption, not from S1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states only 'about an inch across' and aluminum. The largest diameter is set to 25.4 mm.
2. A straight circular-connector backshell is revolved from a half profile: a coupling ring at the connector end, a taper
   to a neck, a cable-clamp saddle and a 7 mm cable bore, with one cross hole for a saddle screw. The thread is not
   modeled (a plain bore at the 0.8125-20 UNEF major diameter, assumed).
3. All proportions are estimates; treat this as a size-correct stand-in.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_dia` | 25.4 mm | S1 'about an inch across' (stated) — taken as the largest diameter | +-3 mm |
| `thread_major` | 20.6 mm | assumed connector series: 38999 size 13 rear thread 0.8125-20 UNEF (S2, assumption) | +-1 mm |
| `ring_len` | 9 mm | est.: coupling ring depth | +-2 mm |
| `body_len` | 30 mm | est.: straight backshell | +-6 mm |
| `neck_od` | 15 mm | est. | +-2 mm |
| `cable_bore` | 7 mm | est.: 7 mm wire bundle | +-1.5 mm |
| `wall` | 1.2 mm | est.: thinnest wall of a printed aluminum shell | unknown |
| `clamp_od` | 19 mm | est.: strain-relief clamp saddle | +-3 mm |
| `clamp_len` | 7 mm | est. | +-2 mm |
| `screw_hole` | 2.2 mm | est.: M2.5 clearance for the saddle screws | unknown |

## What the evidence pins down

- the part is about 25 mm across, so it fits FT-1's D40 or T3 plates at full size

## Still guessed

- the real shape, thread, keying, cable bore, wall thickness and length
- **Plausible, not from evidence:** every feature: coupling ring, tapered body, neck, saddle clamp and its screw hole
- **Plausible, not from evidence:** the connector series (38999 size 13)

## Model and FT-1

- Bounding box 25.5 × 25.5 × 30.0 mm, volume 6.7 cm³ (None g in Aluminum alloy (AlSi10Mg stand-in) by handbook density; 17.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.591x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.433 (up axis x, height 25.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.591 (up axis x, height 25.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.554 (up axis y, height 25.4 mm)
- Fine features: none flagged
- Full-size section that fits: the backshell split along its axis, one 12.7 mm-tall half at full size, flat on the D40 plate (15 mm builds)

## Printing it on FT-1

The whole part is 25.5 mm across and 30 mm long, so no axis-aligned orientation fits FT-1's 15 mm (D40) or 11 mm (T3)
build height at full size (best whole-part scale 0.59 on D40). Two useful prints:
- **Half backshell at full size:** cut along the axis, each half is 25.5 x 30 x 12.7 mm and lies flat on the D40 plate
  (15 mm builds), with the 1.2 mm wall and the bore open to the build plate. Prints both halves to check the ring, taper and
  saddle at true size, then join them.
- **Whole part at 0.59 scale** (15 mm across) as a geometry check; the 1.2 mm walls drop to 0.7 mm, still above the
  0.4 mm threshold.
Best full-size candidate in the defense set. Use AlSi10Mg.
