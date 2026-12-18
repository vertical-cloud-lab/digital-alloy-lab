# Piston head of a large-bore two-stroke engine, ring grooves rebuilt by robotized laser cladding (Wärtsilä QuantiServ QS 50K, 2018): reconstruction

Piston head (crown) of a large-bore two-stroke main engine, the type that drives container ships: its ring grooves carry the piston rings that seal the combustion chamber, and wear there sets when the piston must be reconditioned (S1, S2).

Catalog row `wartsila-quantiserv-qs50k-two-stroke-piston-head-ring-grooves` in [`../catalog.md`](../catalog.md). Process Robotized powder laser cladding (DED) of the piston ring grooves, in place of hard chromium plating; machined after cladding (est.), material HSLA steel. **Fidelity D**: S1 gives only the class's envelope (pistons often 1 m across, up to 1,400 kg) and names the clad surfaces (the ring grooves), so a typical crown of that envelope is drawn (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wartsila-quantiserv-qs50k-two-stroke-piston-head-ring-grooves.step` and `wartsila-quantiserv-qs50k-two-stroke-piston-head-ring-grooves.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Doubling the lifetime of a piston head](https://www.wartsila.com/insights/article/doubling-the-lifetime-of-a-piston-head) (Wärtsilä (company article), 2018-03-29) | copyrighted, cited only | QS 50K, by 'robotised laser cladding technology', 'fuses a new and longer lasting coating to the surface of the piston ring grooves', applied 'as a powder and fused with lasers', for piston heads disassembled from an engine 'even non-Wärtsilä ones'; pistons 'often one-metre in diameter and weigh up to 1,400 kg'; tested on a container ship and in power plants in Jamaica and the Canary Islands, where after '15,000 running hours, the results are very promising' ('excellent running behaviour and very low piston wear rates'); 'QS 50K stands for minimum 50,000 hours', against about 24,000 hours for chromium-6 plating; two-year warranty; 'The coating procedure takes one day'; developed at the Reconditioning knowledge centre in Kruiningen, the Netherlands, and offered in Dubai, Shanghai, Singapore, Canada and Genoa in 2018-2019 |
| S2 | [QuantiServ introduces robotised laser technology that drastically increases the lifespan of 2-stroke engine pistons](https://www.wartsila.com/media/news/15-01-2018-quantiserv-introduces-robotised-laser-technology-that-drastically-increases-the-lifespan-of-2-stroke-engine-pistons-2100946) (Wärtsilä (press release), 2018-01-15) | copyrighted, cited only | 'recondition large bore 2-stroke engine pistons using robot-controlled lasers'; it 'replaces the old chromium layer's galvanic application' and causes 'less thermal shock to the base material'; 'We have field-tested the new technology on container vessels, and after 15,000 running hours, the results are very promising'; available in a number of Wärtsilä's remanufacturing workshops in 2018 (also reported by The Maritime Executive, 2018-01-15) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

One profile revolved about the axis: a 1,000 mm crown with a shallow top dish, four ring grooves and an open cooling space underneath. The model weighs about 1,290 kg, under the stated 1,400 kg upper bound. The clad layer is machined to the groove size, so it is the drawn groove surface and is not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 1000 mm | S1 stated: pistons 'often one-metre in diameter' | +-15 % (often) |
| `mass` | 1400 kg | S1 stated: 'weigh up to 1,400 kg' (an upper bound; used to check the model) | upper bound |
| `H` | 450 mm | est.: crown height | +-25 % |
| `cav_d` | 800 mm | est.: cooling space under the crown, open below | +-15 % |
| `cav_h` | 350 mm | est.: cooling space height, leaving a 60 to 100 mm crown | +-20 % |
| `dish` | 40 mm | est.: depth of the crown's shallow combustion dish | +-50 % |
| `dish_d` | 800 mm | est.: dish diameter | +-15 % |
| `n_grooves` | 4 count | est.: ring grooves (often four or five on large two-stroke pistons) | 4 to 5 |
| `top_land` | 60 mm | est.: crown top to the first groove | +-40 % |
| `groove_h` | 20 mm | est.: ring groove height | +-30 % |
| `groove_pitch` | 45 mm | est.: groove to groove | +-30 % |
| `groove_depth` | 25 mm | est.: radial depth of each groove | +-30 % |

## What the evidence pins down

- robotized laser cladding of the piston ring grooves of large-bore two-stroke engines, replacing chromium plating (S1, S2)
- pistons 'often one-metre in diameter and weigh up to 1,400 kg' (S1)
- field-tested on a container ship for 15,000 running hours with very low wear; minimum 50,000 hours claimed against about 24,000 for chromium-6 plating; two-year warranty; one day to coat (S1, S2)

## Still guessed

- the crown's shape and every size but the diameter
- the cladding alloy and thickness
- which engines were field-tested
- **Plausible, not from evidence:** a 1,000 mm crown 450 mm tall with an 800 mm cooling space under it and a 40 mm dish on top (not stated)
- **Plausible, not from evidence:** four ring grooves 20 mm high and 25 mm deep at 45 mm pitch below a 60 mm top land
- **Plausible, not from evidence:** no piston rod flange, bolt holes or cooling-oil passages drawn
- **Plausible, not from evidence:** crown steel drawn as HSLA steel (7.85 g/cm3); large two-stroke crowns are usually CrMo steel (not stated)

## Model and FT-1

- Bounding box 1000.0 × 1000.0 × 450.0 mm, volume 164656.4 cm³ (1292552.7 g in HSLA steel by handbook density; 439632.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0333x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0244 (up axis z, height 450.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0333 (up axis z, height 450.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0208 (up axis z, height 450.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm radial slab through one clad ring groove and its lands (about 100 x 50 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size radial slab through one ring groove (up to 110 x 49 x 11 mm) fits T3 and would carry the clad groove walls; the part itself is a laser-cladding reconditioning.

## Notes

The sources name no vessel, engine or class society. The same coating was tested in two power plants (S1); only the container ship counts here.
