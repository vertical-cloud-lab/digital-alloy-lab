# Airbus Defence and Space satellite titanium retaining bracket (feed and sub-reflector panel to satellite body; EOS DMLS titanium): wedge block with panel slot, from one close-up photo: reconstruction

One of three titanium brackets on an Airbus Defence and Space telecom satellite that tie the carbon panel of the feed and sub-reflector assembly to the satellite body. Besides carrying the load (20 kN), the bracket acts as a thermal break between the -180 to +150 C carbon structure and the body; the bonded panel joint was the weak point of the earlier, conventionally made bracket (S1).

Catalog row `airbus-satellite-titanium-retaining-bracket` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS, EOSINT M 280), material Ti-6Al-4V. **Fidelity C**: one clear close-up photo (S1) gives the shape; the scale rests on reading its nuts as M5 and its blade as 3 mm (+-30 %), and hidden faces (back, underside, bolt pattern) are guesses.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`airbus-satellite-titanium-retaining-bracket.step`](airbus-satellite-titanium-retaining-bracket.step), [`airbus-satellite-titanium-retaining-bracket.stl`](airbus-satellite-titanium-retaining-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Airbus Defence and Space: satellite titanium brackets (EOS customer success story, web page and PDF CS_M_Aerospace_Airbus_en.pdf)](https://www.eos.info/industries/customer-success-stories/airbus-space-satellite-titanium-brackets) (EOS GmbH / Airbus Defence and Space, 2017 (PDF dated 2017-10-05)) | copyrighted, cited only (photos kept in the private cache) | close-up photo of a bracket holding the edge of a carbon honeycomb panel; satellite render with the feed assemblies; text: three brackets per satellite, titanium on an EOSINT M 280, -180 to +150 C service, withstand 'a margin of 330 C under a force of 20 kN', about 300 g lighter, cost down more than 20 %, assembly of feed and sub-reflector units five days shorter, three brackets made in under a month |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's close-up photo (377 x 476 px) shows the bracket from the front left with the panel edge in place.
2. Scale: the two hex nuts (about 20 px) read as M5 and the blade rising from the slot (about 7 px) as 3 mm, giving
   about 0.4 mm per pixel; the block is then about 110 mm tall.
3. The side profile (front block, top corner cut square to the panel, sloped back) is extruded across the width;
   two grooves split the back into three fins; the panel slot, the front keyhole recess and M5 holes in the groove
   floors and base flanges are cut out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px` | 0.4 mm/px | S1 close-up photo: the hex nuts (about 20 px across) read as M5 (8 mm across flats) and the blade rising from the slot (about 7 px) as 3 mm (est.) | +-30 % |
| `height` | 110 mm | S1 photo: about 275 px from the base to the top of the front block, x PX | +-30 % |
| `depth` | 90 mm | S1 photo: sloped back about 2.5 x the front block depth (est., foreshortened) | +-35 % |
| `front_d` | 25 mm | S1 photo: solid front block before the grooves begin (est.) | +-35 % |
| `width` | 44 mm | S1 photo: three fins and two grooves (est.) | +-35 % |
| `fin_t` | 8 mm | S1 photo: fins about 20 px wide (est.) | +-3 mm |
| `groove_w` | 10 mm | est.: wide enough for an M5 socket head in each groove | +-3 mm |
| `back_h` | 12 mm | S1 photo: the sloped back runs nearly down to the base (est.) | +-5 mm |
| `chamfer` | 18 mm | S1 photo: top front corner cut square to the panel (est.) | +-6 mm |
| `panel_angle` | 40 deg | S1 photo: the panel rises at about 35-45 deg from the slot (est.) | +-10 deg |
| `slot_w` | 6 mm | est.: panel edge insert plus bond line | +-2 mm |
| `slot_d` | 22 mm | est. | +-8 mm |
| `base_t` | 6 mm | est. | +-2 mm |
| `base_w` | 70 mm | est.: base plate wider than the body for two side bolts each side | +-15 mm |
| `hole` | 5.5 mm | est.: M5 clearance | +-1 mm |
| `keyhole` | 45 mm | S1 photo: tapered recess on the front face, about 110 px long (est.) | +-30 % |

## What the evidence pins down

- a solid wedge-shaped titanium block, sloped and grooved at the back, a keyhole recess in the front face, the carbon honeycomb panel edge bonded into a slot at the top (S1 photo)
- three brackets per satellite, EOSINT M 280, 20 kN with a 330 C margin, about 300 g lighter (S1)

## Still guessed

- all dimensions within +-30 %
- how the base is bolted to the satellite body
- **Plausible, not from evidence:** scale (+-30 %)
- **Plausible, not from evidence:** depth of the sloped back and the base plate
- **Plausible, not from evidence:** bolt pattern
- **Plausible, not from evidence:** alloy (S1 says titanium; Ti-6Al-4V assumed)

## Model and FT-1

- Bounding box 70.0 × 100.0 × 110.0 mm, volume 229.6 cm³ (1017.0 g in Ti-6Al-4V by handbook density; 613.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.214x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis x, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.214 (up axis x, height 70.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.15 (up axis x, height 70.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 10 mm slice through the front block with the panel slot (about 44 x 25 x 10 mm, fits the T3 plate full size)

## Printing it on FT-1

About 70 x 100 x 110 mm, so it does not fit FT-1 full size. A slice through the panel slot fits the T3 plate. The
part is titanium; FT-1 would print it in AlSi10Mg, so only the geometry carries over.
