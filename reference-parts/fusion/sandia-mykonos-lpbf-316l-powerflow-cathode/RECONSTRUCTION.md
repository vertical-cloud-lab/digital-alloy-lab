# Sandia fully LPBF 316L power-flow cathode (base and hollow tip) tested on the Mykonos LTD at about 800 kA (grade C): reconstruction

Cathode of the experimental high-field region of a pulsed-power load: carries the full drive current.

Catalog row `sandia-mykonos-lpbf-316l-powerflow-cathode` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity C**: slide 11's SEM section sizes the hollow tip (its field width is printed on it), and the slide's section drawing of base and tip is scaled from that tube; the ribs, flange thickness and screw hole are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `sandia-mykonos-lpbf-316l-powerflow-cathode.step` and `sandia-mykonos-lpbf-316l-powerflow-cathode.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hybrid metalized polymer core hardware: design and initial results for prototype mass optimized pulsed power hardware (IEEE Pulsed Power Conference 2023, slides, SAND2023-05568C, unclassified unlimited release)](https://www.sandia.gov/app/uploads/sites/293/2025/04/Rose-PPC-Presentation-2023-SAND2023-05568C.pdf) (Sandia National Laboratories, 2023-06) | U.S. government work, cited only | slides 2-3: next-generation drivers must run at more than twice Z's ~20 MA in ~100 ns, so load hardware must be mass optimized to limit debris; slide 7: Mykonos LTD delivers 0.5-0.9 MA in practice; slide 10: fully LPBF cathode bases with ~1 mm and 200 um walls; slide 11: third series prints both cathode base and tip by LPBF, tip solid and hollow, section drawing and photos, 'first fully additive powerflow cathode with Z-like current densities'; slide 12: as printed plus electropolish ~1.8 um Ra, mechanical polish ~0.75 um, both ~0.2 um; slide 13: cathode tip transmitted ~800 kA, essentially non-perturbative for both solid and hollow cores with 500 um of 316L; slide 14: load inductance limits the peak to 750-800 kA (that shot ~775 kA) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Scaled from slide 11: the SEM section's 4.702 mm field width sizes the hollow tube at 2.9 mm with a 2.0 mm bore, and the section drawing, scaled from that tube, gives a 316L hollow cone 104 mm across and 65 mm long (1 mm wall, from slide 10) narrowing to 9.4 mm, on a 109 mm lip. The tube runs 16 mm, flares over 7.7 mm and ends in the 8.4 mm rod the bracket clamps. Six internal ribs and the flange's bolt holes are estimates.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_d` | 2.9 mm | S1 slide 11 SEM section of the hollow tip, sized by its 4.702 mm field width | +-0.1 |
| `tip_wall` | 0.45 mm | S1 slide 11 SEM: 2.0 mm bore in the 2.9 mm tube (slide 13 says 500 um of 316L) | +-0.05 |
| `tip_l` | 16 mm | S1 slide 11 drawing, scaled from the 2.9 mm tube: tube length to the flare | +-2 |
| `flare_l` | 7.7 mm | S1 slide 11 drawing, scaled: flare from the tube to the rod | +-1.5 |
| `rod_d` | 8.4 mm | S1 slide 11 drawing, scaled: the rod the bracket clamps (slide 13 photo) | +-1 |
| `rod_l` | 22 mm | S1 slide 11 drawing, scaled: rod length shown (the drawing is cut at the right) | +-4 |
| `base_d` | 104 mm | S1 slide 11 drawing, scaled from the 2.9 mm tube: cone diameter at the base | +-10 |
| `cone_l` | 65 mm | S1 slide 11 drawing, scaled: cone length | +-6 |
| `apex_d` | 9.4 mm | S1 slide 11 drawing, scaled: cone diameter where the tube leaves it | +-1.5 |
| `shell` | 1 mm | S1 slide 10: the fully LPBF 'thick' cathode base had ~1 mm walls (taken for this base, est.) | +-0.5 |
| `flange_d` | 109 mm | S1 slide 11 drawing, scaled: lip at the cone's base | +-10 |
| `flange_t` | 4 mm | est. | +-2 |
| `n_ribs` | 6 count | est.: internal ribs; the section drawing cuts webs near the base (S1 slide 11) | +-2 |
| `cross_hole` | 3 mm | est.: hole for the bracket's clamping screw (slide 11 drawing, slide 13 photo) | +-1 |

## What the evidence pins down

- base and tip printed by LPBF (S1)
- hollow tip with 500 um of 316L, also printed solid (S1)
- the tube is 2.9 mm across with a 2.0 mm bore (S1 slide 11 SEM)
- a hollow cone about 104 mm across and 65 mm long, then the tube, a flare and a clamped rod (S1 slide 11 drawing, scaled)
- transmitted about 800 kA on Mykonos, essentially non-perturbative (S1)
- electropolished and mechanically polished to about 0.2 um Ra (S1)

## Still guessed

- the base's internal webs
- how the tip joins the base
- cone sizes to +-10 %
- **Plausible, not from evidence:** six internal ribs
- **Plausible, not from evidence:** the flange's thickness and bolt holes
- **Plausible, not from evidence:** the rod's screw hole

## Model and FT-1

- Bounding box 114.7 × 108.9 × 109.0 mm, volume 31.0 cm³ (246.3 g in 316L by handbook density; 82.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.138x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.101 (up axis y, height 108.89 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.138 (up axis y, height 108.89 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis y, height 108.89 mm)
- Fine features: smallest wall 0.062 mm at 0.138 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.276 mm at 0.138 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the hollow 2.9 mm tube with its flare and rod, lying flat

## Printing it on FT-1

Does not fit FT-1 whole (109 mm across). A full-size piece of the tip, from the cone's apex through the hollow tube and flare to the rod, lies along the bed: it tests the 0.45 mm tube wall in 316L like the original.
