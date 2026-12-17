# Keppel / AML3D deck-mounted Panama chock, SWL 150 t (WAAM ER70S-6 steel, DNV verified): reconstruction

Closed fairlead welded to the deck edge, through which mooring and towing lines (including Panama Canal lines) are led; 150 t safe working load. Billed as the world's largest printed shipboard fitting (2021).

Catalog row `aml3d-keppel-panama-chock-150t` in [`../catalog.md`](../catalog.md). Process WAAM (AML3D WAM, ER70S-6 wire), machined, material Low-carbon steel. **Fidelity C**: shape and proportions from DNV's two photos of the printed chock (S1); absolute size set so the solid weighs the stated 1,450 kg (S1).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aml3d-keppel-panama-chock-150t.step` and `aml3d-keppel-panama-chock-150t.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Keppel receives DNV verification certificate for the world's largest 3D printed shipboard fitting](https://www.dnv.com/news/2021/keppel-receives-dnv-verification-certificate-for-the-world-s-largest-3d-printed-shipboard-fitting-206884/) (DNV, 2021-09-14) | copyrighted, cited only | 1,450 kg, deck-mounted type, SWL 150 t, ER70S-6, proof load +20 %; photos 'panama-chock-testing(2)-in-singapore-laboratory' (the chock on timbers, and an inspection sheet with five views) used for shape and proportions |
| S2 | [Additive Manufacturing enters the maritime mainstream](https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/) (DNV, 2022-03-24) | copyrighted, cited only | WAAM-produced non-class Panama chock, 'a special type of hawse hole' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1's first photo shows the chock on timbers, face-on but oblique: the straight deck edge spans about 555 px and the height about 370 px (1.45:1); the throat spans about 178 px (0.45 of the height); the lip around the throat is about as wide as the throat radius. The inspection sheet (second photo) shows the side view, about 0.55 of the height thick, rounded bell-mouth lips on both faces, and an open box split by a web in the sloping side. The body is the hull of the lip circle and the deck edge, extruded through the thickness, with a revolved bell-mouth throat and two pockets in the sloping face. The model is built at a 1 m height, its volume measured, and scaled by (1,450 kg / (7.85 g/cm3 x V))^(1/3) so the solid weighs the stated mass.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 1450 kg | S1 (stated) — the model is scaled so its solid volume x 7.85 g/cm3 gives this | +-2 % |
| `H` | 766 mm | S1 mass: overall height (deck to top of the lip) solved so the solid weighs 1,450 kg — value filled in at build time; see part.yaml | +-10 % |
| `base_len` | 1.45 x H | S1 photo 1: straight deck edge about 1.45 x the height (555 px vs 370 px, oblique view) | +-0.15 |
| `hole_d` | 0.45 x H | S1 photo 1: throat about 178 px of 370 px height | +-0.05 |
| `lip_r` | 0.45 x H | S1 photos: the round end follows the hole with a ring about as wide as the throat radius | +-0.05 |
| `thick` | 0.55 x H | S1 photo 2 (side panels): face-to-face thickness along the line about 0.55 x the height | +-0.1 |
| `bell_r` | 0.12 x H | S1 photo 2: generously rounded throat (bell mouth) on both faces | +-0.04 |
| `pocket` | 0.22 x H | S1 photo 2 (lower right panel): open box with a central web in the sloping side; pocket depth about 0.22 x H | +-0.08 |

## What the evidence pins down

- deck-mounted Panama chock, SWL 150 t, 1,450 kg, ER70S-6 WAAM by AML3D for Keppel, DNV verification 2021 (S1)
- D-shaped body: round lip around the throat, flat deck base, a sloping side with an open box and a web (S1 photos)
- proof load tested to 20 % above the working load; yield strength twice the cast original's (S1)

## Still guessed

- exact throat size and shape, lip radius
- pocket layout and wall thickness
- weld preparation at the deck edge
- **Plausible, not from evidence:** round throat (the real one may be slightly oval, like the 250 x 310 mm minimum often quoted for Panama chocks)
- **Plausible, not from evidence:** flat faces; the photos show slightly concave (waisted) faces between the flared lips
- **Plausible, not from evidence:** two pockets either side of a central web in the sloping side, depth guessed

## Model and FT-1

- Bounding box 1110.7 × 421.3 × 766.0 mm, volume 184727.8 cm³ (1450113.2 g in Low-carbon steel by handbook density; 493223.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0293x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0261 (up axis y, height 421.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0293 (up axis y, height 421.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0175 (up axis z, height 765.96 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab of the lip with the bell-mouth radius (about 108 x 47 mm) fits T3; or the whole chock at 0.07x

## Printing it on FT-1

A 1.45 t WAAM part; on FT-1 print the whole chock at about 0.07x on T3 (lying on a face), or a full-size 11 mm coupon through the lip and bell mouth, which carries the line load and wear.

## Notes

Panama chocks are often quoted with a minimum opening of about 250 x 310 mm (Panama Canal rules, from memory, not checked here); the scaled throat here is round, see part.yaml for its size.
