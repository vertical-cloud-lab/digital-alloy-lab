# Prometheus turbopump: printed pump main casing (IN718, EOS M400, biggest one-run M400 part): reconstruction

Main casing of a pump in Prometheus's single-shaft turbopump (ESA / CNES / ArianeGroup LOX/methane demonstrator of about 1 MN, 100 bar, S3): it carries the impeller's discharge in a volute to the engine feed line and holds the bearings and seals of the rotor. ESA reported it as the biggest part built on an EOS M400 in one run (S2).

Catalog row `arianegroup-prometheus-am-turbopump-parts` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity C**: outline scaled from ESA's photo of the casing on its EOS M400 plate (400 mm, S2), but the image is 216 px wide and in perspective (+-15-20 %); the volute, bores and ribs are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arianegroup-prometheus-am-turbopump-parts.step`](arianegroup-prometheus-am-turbopump-parts.step), [`arianegroup-prometheus-am-turbopump-parts.stl`](arianegroup-prometheus-am-turbopump-parts.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Prometheus: Precursor of New Low-Cost Rocket Engine Family (as cited in the Edison answer)]() (ArianeGroup / CNES / ESA, 2019) | copyrighted, cited only | printed impellers, turbine disks, housings and casings; cavitation tests (catalog row) |
| S2 | [Prometheus casing prototype (image and caption)](https://www.esa.int/ESA_Multimedia/Images/2017/12/Prometheus_casing_prototype) (ESA, 2017-12) | ESA Standard Licence (copyrighted, cited only; copy in the private vendor cache) | the pump main casing on its build plate; 'the biggest part produced with an M400 ALM machine at one time', Inconel powder, built in one run; proportions read from the 216 px image |
| S3 | [Prometheus (rocket engine)](https://en.wikipedia.org/wiki/Prometheus_(rocket_engine)) (Wikipedia, 2026) | copyrighted, cited only | LOX/CH4 gas-generator cycle, about 980 kN sea-level thrust, 100 bar |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2's image shows the casing standing on its build plate; the plate is an EOS M400 plate, 400 mm wide (machine
   spec), about 150 px in the image, so 2.7 mm/px (+-15 %, perspective).
2. Read off: top ring about 110 px across (293 mm) and the casing about 95 px tall (253 mm) above the
   diamond-shaped members (read as build supports).
3. Plausible inside: a volute spiral (12 swept steps) at 0.6 of the height with a tangential discharge, an inlet
   cone with eight ribs, a 24-bolt top flange.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate` | 400 mm | EOS M 400 build plate 400 x 400 mm (machine spec); about 150 px wide in S2 | +-0 |
| `casing_od` | 293.333 mm | S2, top ring about 110 px across, scaled from the plate | +-15 % |
| `casing_h` | 253.333 mm | S2, casing about 95 px tall above the support zone (the diamond-shaped members below are read as build supports, not part) | +-20 % |
| `flange_t` | 18 mm | est.: top flange | +-6 mm |
| `wall` | 6 mm | est.: casing wall | +-2 mm |
| `volute_r0` | 14 mm | est.: volute section radius at the tongue | +-5 mm |
| `volute_r1` | 38 mm | est.: volute section radius at the discharge | +-10 mm |
| `eye_d` | 120 mm | est.: pump inlet (eye) diameter | +-25 mm |
| `outlet_d` | 70 mm | est.: discharge bore | +-15 mm |
| `ribs` | 8 count | S2: diamond-shaped members around the lower casing (read as supports; drawn as 8 ribs) | +-4 |
| `bolts` | 24 count | est.: top flange bolts | +-6 |

## What the evidence pins down

- the part is the pump main casing, printed in IN718 in one M400 run, the biggest part made on the M400 at one time (S2)
- outside diameter about 293 mm and height about 253 mm (S2, scaled from the 400 mm plate)

## Still guessed

- internal hydraulics (which pump: LOX or methane), wall thickness, interfaces
- the other printed turbopump parts (impellers, turbine disks, housings) are not drawn
- **Plausible, not from evidence:** the volute: a spiral passage growing from 14 to 38 mm section radius with a tangential discharge, fed through a 12 mm diffuser slot all round the bore
- **Plausible, not from evidence:** inlet cone, eye and bore sizes; top flange bolting; eight ribs standing in for the diamond-shaped members seen in S2 (which may be build supports)

## Model and FT-1

- Bounding box 364.0 × 422.3 × 255.0 mm, volume 2897.8 cm³ (23733.3 g in IN718 by handbook density; 7737.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0592x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0434 (up axis z, height 253.33 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0592 (up axis z, height 253.33 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0458 (up axis z, height 253.33 mm)
- Fine features: smallest wall 0.355 mm at 0.0592 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 mm-long, 10 mm-tall slice of the volute wall and tongue on the T3 plate

## Printing it on FT-1

At about 0.36 m across the casing is far beyond FT-1 (best whole-part scale about 0.1 on the D40 plate). A 0.1x
model shows the volute and ribs; a full-size 10 mm slice of the volute and tongue on the T3 plate checks thin
overhanging passages.
