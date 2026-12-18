# Topology-optimized tapping ring for a deck or tank opening, DED-Arc (NMIS, MariLight 2), tested and certified by Lloyd's Register: reconstruction

Reinforcing ring welded into an opening cut in a vessel's deck or tank, giving a secure access point (S2); MariLight 2 aimed to have it in service by 2027 (S1).

Catalog row `nmis-marilight2-ded-arc-tapping-ring` in [`../catalog.md`](../catalog.md). Process DED-Arc (wire-arc directed energy deposition) at the NMIS Digital Factory (S1, S3), material Low-carbon steel. **Fidelity D**: no dimension or alloy is published (S1-S3); the layout follows the project photo of a DED-Arc ring (S2), which shows nothing of known size, so every dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nmis-marilight2-ded-arc-tapping-ring.step` and `nmis-marilight2-ded-arc-tapping-ring.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MariLight 2: advancing sustainable maritime through large-scale additive manufacturing (LSAM), case study](https://nmis.scot/what-we-do/case-studies/marilight2advancingsustainablemaritimethroughlarge-scaleadditivemanufacturinglsam/) (National Manufacturing Institute Scotland (NMIS), 2025) | copyrighted, cited only | DED-Arc tapping ring, topology-optimized by Altair; hydrostatic and leak tests at Malin's facility witnessed by Lloyd's Register, no leaks under sustained pressure, met the maritime acceptance criteria; aimed at service by 2027; funded by the Department for Transport's Clean Maritime Demonstration Competition (read through the lab's network) |
| S2 | [MariLight 2.0 completes second phase, proving AM's maritime potential](https://www.metal-am.com/marilight-2-0-completes-second-phase-proving-ams-maritime-potential/) (Metal AM magazine, 2025-08-28) | copyrighted, cited only (photos courtesy Malin Marine Consultants/NMIS) | the tapping ring 'used to reinforce openings cut into vessel decks or tanks and provide secure access points'; photo of a flat DED-Arc ring with four inward lobes on a fixture table, with a person's hands beside it (read for layout and a rough size; nothing of known size) |
| S3 | [Malin Marine Consultants and NMIS complete MariLight 2.0 with verified emissions and lead time reductions](https://3dprintingindustry.com/news/malin-marine-consultants-and-nmis-complete-marilight-2-0-with-verified-emissions-and-lead-time-reductions-243943/) (3D Printing Industry, 2025-09-02) | copyrighted, cited only | made by DED-Arc at the NMIS Digital Factory; Lloyd's Register witnessed the trials and certified the ring (as quoted) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A flat ring with a round opening and four inward lobes, blended at their roots, as in the project photo (S2). The size is a rough estimate from the hands beside the ring, so the grade is D. Blind tapped holes in the lobes stand for the cover studs a tapping ring carries; the photo shows the ring as deposited, before machining.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 380 mm | est.: the S2 photo; the ring spans about four hand widths (no object of known size) | +-80 mm |
| `t` | 15 mm | est.: the S2 photo shows a flat ring a few weld beads high | +-8 mm |
| `open_d` | 245 mm | est.: S2 photo, the opening between lobes is about 0.65 of the outside diameter | +-50 mm |
| `tip_gap` | 140 mm | est.: S2 photo, opposite lobe tips about 0.37 of the outside diameter apart | +-40 mm |
| `n_lobes` | 4 lobes | S2 photo: four inward lobes at about 90 deg | +-0 |
| `lobe_w` | 95 mm | est.: S2 photo, a lobe is about a quarter of the outside diameter wide | +-30 mm |
| `tap_d` | 10.2 mm | est.: tap drill for an M12 stud in each lobe; the photo shows the ring before machining, with no holes | +-3 mm |
| `tap_depth` | 12 mm | est.: blind tapped hole, so the deck or tank stays tight | +-4 mm |
| `root_r` | 12 mm | est.: blend where a lobe meets the ring (topology-optimized shapes have no sharp roots) | +-8 mm |

## What the evidence pins down

- a topology-optimized tapping ring that reinforces an opening in a vessel's deck or tank (S2)
- made by DED-Arc at NMIS (S1, S3); hydrostatic and leak tests witnessed by Lloyd's Register, no leaks, met the acceptance criteria (S1); certified by Lloyd's Register (S3)
- flat ring with four inward lobes (S2 photo)

## Still guessed

- every dimension
- the alloy
- whether and where the ring is tapped
- how it is welded in
- **Plausible, not from evidence:** a flat ring 380 mm across and 15 mm thick (est.)
- **Plausible, not from evidence:** a 245 mm opening with four inward lobes, tips 140 mm apart
- **Plausible, not from evidence:** blind M12 tapped holes in the lobes for an access cover's studs (assumed from the name)
- **Plausible, not from evidence:** ship structural steel (est.; the alloy is not published)

## Model and FT-1

- Bounding box 380.0 × 378.9 × 15.0 mm, volume 1219.1 cm³ (9570.0 g in Low-carbon steel by handbook density; 3255.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.124x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.124 (up axis z, height 15.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0942 (up axis z, height 15.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0547 (up axis z, height 15.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slab through one lobe and the ring band (108 x 47 mm) fits T3 and shows the lobe root

## Printing it on FT-1

About 380 x 380 x 15 mm: too big for FT-1. Whole at about 0.12x on T3; or a full-size 11 mm slab through a lobe and the ring band on T3. The real part is a DED-Arc steel build, so an FT-1 print tests the shape, not the process.

## Notes

One of the few printed hull-structure parts tested under a class society's eye: Lloyd's Register witnessed the hydrostatic and leak tests and then certified the ring (S1, S3). The project reports cuts of up to 10 % in emissions and 90 % in lead time and up to 13 % in vessel weight (S1, S2); those are project-level figures, not the ring's. BAE Systems and Caley Ocean Systems were partners (S1). The photo's caption does not say the ring shown is the tested part; it is the project's only DED-Arc component.
