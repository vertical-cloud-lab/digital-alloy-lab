# Sandia fully LPBF 316L power-flow cathode (base and hollow tip) tested on the Mykonos LTD at about 800 kA (stand-in shape): reconstruction

Cathode of the experimental high-field region of a pulsed-power load: carries the full drive current.

Catalog row `sandia-mykonos-lpbf-316l-powerflow-cathode` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity D**: the material, process, the hollow tip's 500 um wall, the ~1 mm walls of the printed bases and the shot currents are stated (S1); no dimensions are published, so the shape is a stand-in from the photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `sandia-mykonos-lpbf-316l-powerflow-cathode.step` and `sandia-mykonos-lpbf-316l-powerflow-cathode.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Hybrid metalized polymer core hardware: design and initial results for prototype mass optimized pulsed power hardware (IEEE Pulsed Power Conference 2023, slides, SAND2023-05568C, unclassified unlimited release)](https://www.sandia.gov/app/uploads/sites/293/2025/04/Rose-PPC-Presentation-2023-SAND2023-05568C.pdf) (Sandia National Laboratories, 2023-06) | U.S. government work, cited only | slides 2-3: next-generation drivers must run at more than twice Z's ~20 MA in ~100 ns, so load hardware must be mass optimized to limit debris; slide 7: Mykonos LTD delivers 0.5-0.9 MA in practice; slide 10: fully LPBF cathode bases with ~1 mm and 200 um walls; slide 11: third series prints both cathode base and tip by LPBF, tip solid and hollow, section drawing and photos, 'first fully additive powerflow cathode with Z-like current densities'; slide 12: as printed plus electropolish ~1.8 um Ra, mechanical polish ~0.75 um, both ~0.2 um; slide 13: cathode tip transmitted ~800 kA, essentially non-perturbative for both solid and hollow cores with 500 um of 316L; slide 14: load inductance limits the peak to 750-800 kA (that shot ~775 kA) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Stand-in: a 316L hollow cone 100 mm across and 45 mm long with a 1 mm wall and six 1 mm internal ribs, on a 110 mm flange with six bolt holes. An 8 mm neck and a short taper lead to a 3 mm tip, 25 mm long, hollow with a 0.5 mm wall and closed at its end.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tip_wall` | 0.5 mm | S1 slide 13: hollow tip with 500 um of 316L | +-0 |
| `shell` | 1 mm | S1 slide 10: the fully LPBF 'thick' cathode base had ~1 mm walls (taken for this base, est.) | +-0.5 |
| `base_d` | 100 mm | est.: cone base diameter from the slide photos | +-30 |
| `cone_l` | 45 mm | est.: cone length | +-15 |
| `apex_d` | 8 mm | est.: cone diameter at the neck | +-3 |
| `neck_l` | 10 mm | est.: neck length | +-5 |
| `tip_d` | 3 mm | est.: tip outer diameter (S1 slide 11 micrograph of the hollow tip) | +-1.5 |
| `tip_l` | 25 mm | est.: tip length in the experimental high-field region | +-10 |
| `flange_d` | 110 mm | est.: mounting flange | +-20 |
| `flange_t` | 5 mm | est. | +-2 |
| `n_ribs` | 6 count | est.: internal ribs seen in the section drawing (S1 slide 11) | +-2 |

## What the evidence pins down

- base and tip printed by LPBF (S1)
- hollow tip with 500 um of 316L, also printed solid (S1)
- transmitted about 800 kA on Mykonos, essentially non-perturbative (S1)
- electropolished and mechanically polished to about 0.2 um Ra (S1)

## Still guessed

- every outside dimension
- rib layout
- how the tip joins the base
- **Plausible, not from evidence:** a 100 mm hollow cone with six internal ribs and a 110 mm flange
- **Plausible, not from evidence:** a 3 mm hollow tip 25 mm long on a short neck

## Model and FT-1

- Bounding box 87.5 × 109.9 × 110.0 mm, volume 28.6 cm³ (227.2 g in 316L by handbook density; 76.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.171x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.126 (up axis x, height 87.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.171 (up axis x, height 87.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.171 (up axis x, height 87.5 mm)
- Fine features: smallest wall 0.0857 mm at 0.171 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.343 mm at 0.171 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the neck and the hollow 3 mm tip, lying flat

## Printing it on FT-1

Does not fit FT-1 whole (110 mm flange). A full-size piece of the neck and hollow tip is cut (print/), lying along the bed: it tests the 0.5 mm tube wall and the closed tip end, in 316L like the original.
