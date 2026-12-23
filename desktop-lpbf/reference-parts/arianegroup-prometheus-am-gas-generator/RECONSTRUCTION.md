# Prometheus LOX/CH4 full-AM gas generator: integral 7-element swirl injector head and chamber: reconstruction

Gas generator of Prometheus, the ESA / CNES / ArianeGroup reusable LOX/methane engine demonstrator (~1 MN, 100 bar, S3): it burns a small fuel-rich share of the propellants to drive the single-shaft turbopump's turbine in an open cycle. Two DLR Lampoldshausen campaigns in 2017-2018 logged more than 1,300 s (S1).

Catalog row `arianegroup-prometheus-am-gas-generator` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: the injector topology (seven coax swirl elements, peripheral fuel distribution ring, one radial inlet) is read from S2 Fig. 12 on the assumption that it is the Prometheus GG injector; every size is an engine-level estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arianegroup-prometheus-am-gas-generator.step`](arianegroup-prometheus-am-gas-generator.step), [`arianegroup-prometheus-am-gas-generator.stl`](arianegroup-prometheus-am-gas-generator.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Prometheus: Precursor of New Low-Cost Rocket Engine Family (as cited in the Edison answer)]() (ArianeGroup / CNES / ESA, 2019) | copyrighted, cited only | full-AM gas generator; two DLR Lampoldshausen campaigns 2017-2018, more than 1,300 s (catalog row) |
| S2 | [Design and testing of liquid rocket engine injectors for additive manufacturing (EUCASS2017-306)](https://www.eucass.eu/doi/EUCASS2017-306.pdf) (Airbus Safran Launchers (Soller et al.), 2017) | copyrighted, cited only | Sec. 2.4 and Fig. 12: an integral LOX/LCH4 gas-generator injector with coax swirl elements (formerly seven machined injectors EB-welded to the manifolds), CFD of its fuel manifold (seven elements, a peripheral distribution ring, one radial inlet); Fig. 13 flow check; hot fire planned autumn 2017 |
| S3 | [Prometheus (rocket engine)](https://en.wikipedia.org/wiki/Prometheus_(rocket_engine)) (Wikipedia, 2026) | copyrighted, cited only | LOX/CH4 gas-generator cycle, about 980 kN sea-level thrust, 100 bar |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology from S2 Fig. 12, an integral LOX/LCH4 GG injector by the same group (seven coax swirl elements, a
   peripheral fuel distribution ring with about 16 slots, one radial inlet; hot fire planned for autumn 2017),
   taken as the Prometheus GG injector (assumption).
2. Size (est.): GG flow about 9 kg/s (3 % of the engine flow implied by S3), about 1.3 kg/s per element, 14 mm
   swirl cups, which at S2 Fig. 12's ratio (cups 0.11 x the manifold) gives a 127 mm manifold and a 110 mm
   chamber.
3. Chamber (est.): 260 mm long, 6 mm uncooled wall, a 12-bolt flange to the turbine duct, an igniter boss.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `elements` | 7 count | S2 Fig. 12 (seven swirl elements: one central, six on a ring), taken as the Prometheus GG injector (assumption: same group, same propellants, hot fire planned 2017) | exact if the assumption holds |
| `gg_flow` | 9 kg/s | est.: about 3 % of a 980 kN, 100 bar engine's ~310 kg/s (S3 thrust, est. 320 s Isp) | +-40 % |
| `chamber_id` | 110 mm | est.: S2 Fig. 12 element cups about 0.11 x the manifold diameter, with ~14 mm cups for ~1.3 kg/s per element (est.) | +-25 % |
| `chamber_len` | 260 mm | est.: GG residence length | +-30 % |
| `chamber_wall` | 6 mm | est.: uncooled IN718 wall at ~900 K gas | +-2 mm |
| `element_ring_d` | 60.5 mm | S2 Fig. 12, outer elements on a ring about 0.55 x the manifold diameter | +-10 % |
| `element_cup_d` | 13.97 mm | S2 Fig. 12, swirl cups about 0.11 x the manifold diameter | +-15 % |
| `manifold_d` | 127 mm | est.: fuel manifold diameter (chamber + distribution ring, S2 Fig. 12) | +-25 % |
| `dist_slots` | 16 count | S2 Fig. 12: about 16 feed slots in the peripheral distribution ring | +-3 |
| `head_h` | 70 mm | est.: injector head height (fuel manifold + LOX dome) | +-20 mm |
| `inlet_d` | 32 mm | est.: radial fuel inlet (S2 Fig. 12 shows one) and axial LOX inlet bores | +-10 mm |
| `outlet_flange_od` | 190 mm | est.: hot-gas flange to the turbine inlet duct | +-30 mm |

## What the evidence pins down

- seven coax swirl elements, a peripheral distribution ring with about 16 slots and a single radial fuel inlet (S2 Fig. 12)
- LOX/CH4, gas-generator cycle engine of about 980 kN at 100 bar (S3)

## Still guessed

- all dimensions (scale from a ~9 kg/s GG flow estimate)
- whether S2's GG injector is the Prometheus one
- mixture ratio, pressure and temperature of the GG
- **Plausible, not from evidence:** chamber diameter, length and wall; the turbine-side flange; the axial LOX inlet and the igniter boss
- **Plausible, not from evidence:** IN718 and LPBF: the AM process and alloy are not published for this part
- **Plausible, not from evidence:** the injector and chamber printed as one piece ('full-AM' in S1 could also mean separate printed parts)

## Model and FT-1

- Bounding box 214.6 × 190.3 × 380.2 mm, volume 1576.5 cm³ (12911.5 g in IN718 by handbook density; 4209.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.079x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0579 (up axis y, height 189.91 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.079 (up axis y, height 189.91 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0514 (up axis y, height 189.91 mm)
- Fine features: smallest wall 0.198 mm at 0.079 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.474 mm at 0.079 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 36 mm-diameter core of the injector face with the central swirl element, 15 mm tall, on the D40 plate

## Printing it on FT-1

The gas generator (about 0.2 m across, 0.4 m long) is beyond FT-1. Print the central swirl element and its share of
the face plate full size (36 mm core on the D40 plate) to check the swirl cup and tangential slots, or the
whole head at 0.25x as a shape model.
