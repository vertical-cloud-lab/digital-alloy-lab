# Full-scale WAAM propeller blade for military use in aluminum bronze (Naval Group, Centrale Nantes, 2018): reconstruction

One blade of a naval propeller; the 2018 demonstration showed WAAM can make a blade of this size, ahead of the hollow stainless blades of 2019 (S1).

Catalog row `naval-group-ecn-2018-waam-blade-demonstrator` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), copper-aluminum (aluminum bronze) wire, material NAB (C95800). **Fidelity D**: S1-S3 state full scale, a large complex-geometry blade, a copper-aluminum alloy and a mass over 300 kg, with no dimensions; the blade is a skewed bolted blade whose size is picked from the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `naval-group-ecn-2018-waam-blade-demonstrator.step` and `naval-group-ecn-2018-waam-blade-demonstrator.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Naval Group et l'Ecole Centrale de Nantes impriment les propulseurs de demain (press kit)](https://ec-nantes.fr/presse/presse-kit/naval-group-et-lecole-centrale-de-nantes-impriment-les-propulseurs-de-demain) (Ecole Centrale de Nantes / Naval Group, 2018-06) | copyrighted, cited only | full-scale ('a l'echelle 1') large, complex-geometry blade by WAAM; more than 300 kg |
| S2 | [Naval Group and Centrale Nantes (3Dnatives)](https://www.3dnatives.com/naval-group-et-centrale-nantes-26062018/) (3Dnatives, 2018-06-26) | copyrighted, cited only | copper-aluminum alloy; mass over 300 kg; WAAM process image; no dimensions |
| S3 | [3D printed military propeller (3DPrint.com)](https://3dprint.com/217390/3d-printed-military-propeller/) (3DPrint.com, 2018-06-22) | copyrighted, cited only | 300 kg blade, WAAM with a robot, image via Centrale Nantes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

cpp_blade from the shared library: an eight-bolt palm on the hub surface and a skewed blade (5-blade propeller, P/D 1.0, EAR 0.8, 35 deg tip skew) of a 2.8 m propeller. The diameter is the one at which the solid blade comes to about 300 kg in aluminum bronze, the stated mass.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 2800 mm | est.: propeller diameter chosen so that one solid NAB blade of this form is about 300 kg (S1-S3 give the mass, not the size) | +-35 % |
| `blades` | 5 count | est.: five-blade naval propeller | +-2 |
| `hub_d` | 640 mm | est.: hub 0.23 D | +-20 % |
| `palm_d` | 400 mm | est.: bolted palm | +-25 % |
| `palm_t` | 55 mm | est.: palm thickness | +-15 mm |
| `bolts` | 8 count | est.: bolts in the palm | +-2 |
| `bolt_d` | 34 mm | est.: M30 clearance | +-3 mm |
| `bolt_circle` | 320 mm | est.: bolt circle in the palm | +-30 mm |
| `pitch_ratio` | 1 mm | est.: naval propeller P/D | +-0.2 |
| `bar` | 0.8 mm | est.: expanded area ratio of a quiet naval propeller | +-0.15 |
| `skew` | 35 deg | est.: highly skewed blade ('complex geometry', quiet naval propeller) | +-10 |

## What the evidence pins down

- a full-scale blade of a naval propeller, large with complex geometry (S1)
- WAAM in a copper-aluminum alloy; over 300 kg (S1-S3)

## Still guessed

- diameter and every blade parameter
- whether the blade was a solid or had a palm
- machining stock
- **Plausible, not from evidence:** propeller diameter, blade count, hub, pitch, skew and the bolted palm (S1-S3 show a blade on a robot cell, not a design)
- **Plausible, not from evidence:** alloy grade C95800 (nickel-aluminum bronze) for 'copper-aluminum alloy'

## Model and FT-1

- Bounding box 624.6 × 1275.3 × 1055.2 mm, volume 37991.3 cm³ (290253.7 g in NAB (C95800) by handbook density; 101436.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0227x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0176 (up axis x, height 624.63 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0227 (up axis x, height 624.63 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0142 (up axis z, height 1055.18 mm)
- Fine features: smallest wall 0.182 mm at 0.0227 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.772 mm at 0.0227 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across the blade at 0.7R (about 100 x 40 mm) fits T3 and tests the thin trailing region of a bronze blade

## Printing it on FT-1

About 1.1 m tall: it does not fit FT-1. A full-size 11 mm chordwise slice of the tip region (where the blade is under 10 mm thick) fits T3; NAB is not a usual LPBF alloy, so a test would use CuNi or Al-bronze powder.

## Notes

Precursor of the later Naval Group propeller work; unlike the 2019 RAMSSES blades (stainless, hollow), this one is solid aluminum bronze (S1-S3).
