# Rudder stock (Ø639 x 5,720 mm) of the polar research ship RRS Sir David Attenborough, lower cone and upper journal rebuilt by class-approved laser cladding (Lloyd's Register, 2022): reconstruction

Rudder stock: the shaft that carries the rudder blade on its lower cone and is turned by the steering gear at its upper end; the ship is the UK's polar research vessel, classed by Lloyd's Register (S1).

Catalog row `marineshaft-lr-rrs-sir-david-attenborough-rudder-stock` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of the machined lower cone and upper journal, with micro welding of smaller spots; machined after cladding, material HSLA steel. **Fidelity D**: S1 states the stock's diameter (639 mm) and length (5,720 mm), its stated envelope, but not its cones, journals or nut end, so a typical rudder stock of that envelope is drawn (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-lr-rrs-sir-david-attenborough-rudder-stock.step` and `marineshaft-lr-rrs-sir-david-attenborough-rudder-stock.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Damaging ship's propulsion and steering equipment](https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/damaging-ships-propulsion-and-steering-equipment) (Ship Technology (MarineShaft's press release), 2022-08) | copyrighted, cited only | 'At a yard stay at Orskov Yard in Denmark this summer, damage to the rudder equipment was confirmed'; 'MarineShaft has approval to carry out class approved laser cladding and micro welding', used 'for parts that do not tolerate regular welding, which was the case for the rudder stock from 'Sir David Attenborough''; 'The rudder stock's lower cone had been damaged'; 'The dimension of the rudder stock was Ø639 x 5720 mm'; damaged areas machined on the lower cone and the upper journal; liquid penetrant inspection before laser cladding; spots repaired by micro welding; after machining, 'NDT tests were carried out, ensuring that everything went according to class regulations, which in this case was LR'; 'Both techniques do not require PWHT after welding'; the page invites readers to SMM 2022 (6-9 September 2022) and its images are filed in August 2022 |
| S2 | [Polar research vessel "Sir David Attenborough" ready for Antarctica adventures](https://naftikachronika.gr/wp-content/mag/09.2022/files/basic-html/page156.html) (Naftika Chronika (MarineShaft's note, reprinted), September 2022, p. 156, 2022-09) | copyrighted, cited only | the same text as S1 ('The dimension of the rudder stock was Ø639 x 5720 mm'), with a photo of the stock in MarineShaft's workshop, seen obliquely from its lower end: a threaded nut end next to the lower cone (blue with penetrant), a step to the body, and a long taper to a splined upper end; the view's perspective is too strong to scale lengths from |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A solid stock revolved from one profile at the stated 639 mm and 5,720 mm: nut thread, lower cone, body and upper cone, at the proportions used for the catalog's other rudder stock. The clad layers were machined back to the original surfaces, so they lie inside the drawn surface and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 639 mm | S1 stated: Ø639 (the stock's largest diameter) | stated |
| `L` | 5720 mm | S1 stated: 5720 mm long | stated |
| `cone_len` | 1080 mm | est.: lower cone into the rudder blade, about 1.7 D (as on other stocks in this catalog) | +-30 % |
| `taper` | 0.0833333 ratio | est.: 1:12 on diameter | 1:8 to 1:15 |
| `nut_d` | 400 mm | est.: threaded end for the rudder nut, about 0.63 D | +-20 % |
| `nut_len` | 260 mm | est. | +-30 % |
| `up_cone_len` | 650 mm | est.: upper cone for the steering gear's rotor, above the upper journal | +-30 % |
| `up_taper` | 0.0666667 ratio | est.: 1:15 on diameter | 1:10 to 1:20 |

## What the evidence pins down

- the rudder stock of RRS Sir David Attenborough, Ø639 x 5720 mm (S1)
- damage to the lower cone; the lower cone and the upper journal machined and rebuilt by class-approved laser cladding, with micro welding of smaller spots, and no PWHT (S1)
- liquid penetrant inspection before cladding and NDT after machining, to Lloyd's Register's rules (S1)

## Still guessed

- the cones' lengths and tapers
- the nut end
- the cladding alloy and layers
- the stock's steel
- **Plausible, not from evidence:** a 1,080 mm lower cone at 1:12 above a 400 mm nut thread, and a 650 mm upper cone at 1:15 (not stated); S2's photo shows the same order of features (nut thread, lower cone, body, tapered upper end) but cannot be scaled, and its upper end is splined, which is not drawn
- **Plausible, not from evidence:** the upper journal drawn at the body's 639 mm; its own diameter is not stated
- **Plausible, not from evidence:** no keyways, liners or bearing sleeves drawn
- **Plausible, not from evidence:** forged steel drawn as HSLA steel (7.85 g/cm3); not stated

## Model and FT-1

- Bounding box 5720.0 × 638.4 × 638.7 mm, volume 1723037.2 cm³ (13525841.6 g in HSLA steel by handbook density; 4600509.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0172x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0172 (up axis y, height 638.44 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0062 (up axis y, height 638.44 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0036 (up axis y, height 638.44 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through the clad lower cone (cladding over the stock steel, about 100 x 40 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad cone (cladding over steel, up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

S1 also says the connection between the rudder blade and the stock was damaged; its repair is not described. The ship's name and class society come from S1 alone; the cladding alloy is not stated.
