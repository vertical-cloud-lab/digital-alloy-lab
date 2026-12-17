# Internally cooled 6 mm surgical bone drill (Toolcraft / IFW, 1.4404 stainless, laser melted then ground): reconstruction

A bone-drilling instrument whose coolant channels run inside the drill to the cutting edge, which in S1's tests cut the bone temperature by up to 70 percent against a conventional drill.

Catalog row `toolcraft-ifw-bone-drill-internal-cooling` in [`../catalog.md`](../catalog.md). Process LPBF, then ground, material 316L. **Fidelity D**: Only two numbers are stated (6 mm drill diameter, 1.2 mm circular cooling channels; S1). The length, shank, flute shape, helix and point are estimates from a typical 6 mm surgical twist drill; the article's photos were not available to scale.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`toolcraft-ifw-bone-drill-internal-cooling.step`](toolcraft-ifw-bone-drill-internal-cooling.step), [`toolcraft-ifw-bone-drill-internal-cooling.stl`](toolcraft-ifw-bone-drill-internal-cooling.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printed medical drills keep bone cool during surgery](https://additivemanufacturing.media/articles/3d-printed-medical-drills-keep-bone-cool-during-surgery) (Additive Manufacturing (Gardner), reporting Toolcraft and IFW TU Dortmund, 2017) | copyrighted, cited only | prototype modeled on a conventional 6 mm bone drill; internal circular cooling channels 1.2 mm in diameter with flow and return pipes; 1.4404 stainless steel; diameters from 5 mm possible by laser melting; ground to final shape; tests at 0.07 and 0.35 mm/rev with water coolant |
| S2 | [Metal additively manufactured bone drill with integrated cooling channels improves surgical processes](https://www.metal-am.com/metal-additively-manufactured-bone-drill-integrated-cooling-channels-improves-surgical-processes/) (Metal AM magazine, 2017) | copyrighted, cited only | same project (page refused the runner; only a search snippet was read) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the 6 mm diameter and the 1.2 mm circular channels; the channels are two parallel bores 1.2 mm off the axis.
2. A 40 mm fluted section is a 6 mm round with two flute notches, built as 20 stacked slices turned one full turn in all (est.), the channel holes
   turning with them, so the channels follow the flutes (a staircase approximation of the helix). A 30 mm plain shank carries straight channels.
3. The tip is trimmed to a 118 deg cone (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `drill_dia` | 6 mm | S1 (stated): prototype modeled on a conventional 6 mm bone drill | +-0.05 mm |
| `channel_dia` | 1.2 mm | S1 (stated): internal circular cooling channels 1.2 mm in diameter | +-0.1 mm |
| `channel_offset` | 1.2 mm | est.: channel axes 1.2 mm off the drill axis so two 1.2 mm channels clear the flutes | +-0.3 mm |
| `flute_len` | 40 mm | est.: working length of a 6 mm surgical twist drill | +-10 mm |
| `shank_len` | 30 mm | est.: shank to the hand-piece coupling | +-10 mm |
| `shank_dia` | 6 mm | est.: same as the drill diameter (S1 does not give the shank) | +-1 mm |
| `flute_r` | 1.45 mm | est.: radius of the two flute notches | +-0.3 mm |
| `twist_deg` | 360 deg | est.: about one turn over the flute length (a 30 deg helix angle on a 6 mm drill gives about 33 mm lead; 40 mm / 33 mm = 1.2 turns) | +-90 deg |
| `point_len` | 1.8 mm | est.: 118 deg point on a 6 mm drill: 3 / tan(59 deg) | +-0.3 mm |

## What the evidence pins down

- drill diameter 6 mm and 1.2 mm channels (S1)
- 1.4404 (316L) laser melted and ground (S1)

## Still guessed

- channel layout (S1 mentions flow and return pipes), flute and point geometry, overall length
- how the coolant enters the shank
- **Plausible, not from evidence:** flute shape (two circular notches) and one-turn helix
- **Plausible, not from evidence:** straight shank with the same channels
- **Plausible, not from evidence:** channels are left open at the tip cone; the real drill joins flow and return behind the tip
- **Plausible, not from evidence:** 118 deg point and total length of about 70 mm

## Model and FT-1

- Bounding box 6.0 × 6.0 × 70.0 mm, volume 1.6 cm³ (12.5 g in 316L by handbook density; 4.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.62 (up axis x, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.51 (up axis x, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.297 (up axis x, height 6.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole drill at full size (about 70 x 6 x 6 mm lying along the T3 plate)

## Printing it on FT-1

The drill is about 70 mm long and 6 mm across: it fits the T3 plate lying flat (108 mm), not the D40 or D25 beds, except
as a 25 mm tip section. The 1.2 mm channels are above FT-1's 0.8 mm hole line, so this tests whether coolant channels
open on a 6 mm round. Print the drill tilted or upright on the T3 plate (11 mm tall, so tilted or a short section) with
supports; 316L is the real alloy (1.4404).
