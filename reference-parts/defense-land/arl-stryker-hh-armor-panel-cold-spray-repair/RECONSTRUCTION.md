# Stryker high hard steel armor body panel, cold spray structural repair (12 x 12 in ballistic test panel): reconstruction

Corroded high hard steel armor body panels (side, roof and floor) of the Stryker: S1 repairs them on the vehicle by cold spray instead of cutting the panel out and welding in a new one, the only approved repair for corrosion beyond allowable depths. The model is S1's ballistic test panel.

Catalog row `arl-stryker-hh-armor-panel-cold-spray-repair` in [`../catalog.md`](../catalog.md). Process High-pressure cold spray repair (VRC Gen III; CrC-Ni or CrC-NiCr deposit), material Armor steel. **Fidelity B**: every dimension is stated in S1: 12 x 12 in test panels, 7.3 mm thick, with 1 mm of steel removed and replaced by cold spray. What is modeled is the ballistic test panel, not a Stryker hull panel, whose size S1 does not give; the model is one solid, so the 1 mm deposit is the top of the plate rather than a separate body.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`arl-stryker-hh-armor-panel-cold-spray-repair.step`](arl-stryker-hh-armor-panel-cold-spray-repair.step), [`arl-stryker-hh-armor-panel-cold-spray-repair.stl`](arl-stryker-hh-armor-panel-cold-spray-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Structural Repair for Stryker HH Steel Body Panels Using Cold Spray (Proceedings of the 2019 Ground Vehicle Systems Engineering and Technology Symposium, GVSETS; reissued as SAE Technical Paper 2024-01-3814)](https://doi.org/10.4271/2024-01-3814) (US Army Research Laboratory with VRC Metal Systems; published by the NDIA Michigan Chapter, 2019-08-13) | copyrighted (abstract read at SAE; full text read through the excerpts in the Edison trajectory, S3) | section 2.1: CrC-Ni (WIP-C1) and CrC-NiCr (WIP-C2) powders, ASTM grade HH steel from Anniston Army Depot, nitrogen at 650 psi and 700 C; section 3.3: 12 x 12 in HH steel armor test panels, 7.3 mm thick, 1 mm removed and replaced by cold spray; figure 3: V50 as a share of the baseline |
| S2 | [Cold Spray gains momentum as Army's ultimate repair technique](https://www.dvidshub.net/news/371256/cold-spray-gains-momentum-armys-ultimate-repair-technique) (US Army CCDC Army Research Laboratory Public Affairs, on DVIDS, 2020-06-02) | US government work (public domain) | the repair of high hard armor listed among the cold spray applications ARL was transitioning; Stryker armor and corrosion |
| S3 | [Edison literature search: gap check for missing parts (edison/gap-check-missing-parts/)](../edison/gap-check-missing-parts/answer.md) (Edison Scientific, 2026-12-17) | search summary | pointer to S1, with excerpts of its pages 3 to 7 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 section 3.3 states the test article: 12 x 12 in high hard steel armor panels, originally 7.3 mm thick. 1 mm of
   steel was removed from the surface and replaced with cold spray, back to full thickness, then the panels were V50
   tested against armor-piercing rounds and fragment-simulating projectiles.
2. The 1 mm depth was chosen because Anniston Army Depot finds most corrosion pits 1 mm deep or less (S1); the model
   is a single 304.8 x 304.8 x 7.3 mm plate whose top 1 mm stands for the deposit.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `side` | 304.8 mm | S1 section 3.3: '12" x 12" high hard steel armor test panels' (stated) | +-1 mm (nominal) |
| `thick` | 7.3 mm | S1 section 3.3: 'The original panel thickness was 7.3 mm' (stated); the panels were repaired back to full thickness | +-0.1 mm |
| `repair` | 1 mm | S1 section 3.3: panels 'prepared by first removing 1mm of steel from the surface, then replacing that material with the Cold Sprayed material' (stated) — the top 1 mm of the plate; S1 does not say whether the whole face or a central area was milled, so the model cannot show the layer's edge | +-0.1 mm |

## What the evidence pins down

- the test panel: 12 x 12 in high hard steel, 7.3 mm thick (S1)
- the repair: 1 mm milled off, then rebuilt to full thickness by high-pressure cold spray of CrC-Ni (WIP-C1) or CrC-NiCr (WIP-C2) (S1)

## Still guessed

- the outline of the milled area
- the deposit's finish (ground flush, est.)
- **Plausible, not from evidence:** the repair layer covering the whole face (S1 says only 'from the surface')

## Model and FT-1

- Bounding box 304.8 × 304.8 × 7.3 mm, volume 678.2 cm³ (5323.8 g in Armor steel by handbook density; 1810.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.154x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.154 (up axis z, height 7.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0831 (up axis z, height 7.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0492 (up axis x, height 304.8 mm)
- Fine features: none flagged
- Full-size section that fits: a full-thickness 107 x 46 x 7.3 mm strip of the panel on the T3 plate; whole, the panel fits only at about 0.15x

## Printing it on FT-1

At 305 x 305 x 7.3 mm the panel fits FT-1 whole only at about 0.15x. At full size, a 107 x 46 mm strip keeps the whole
7.3 mm thickness and lies flat on the T3 plate. FT-1 prints one alloy, so the strip stands for the panel's section,
not for the cold spray layer (the top 1 mm in the real repair); it tests a thick, flat, featureless plate.
