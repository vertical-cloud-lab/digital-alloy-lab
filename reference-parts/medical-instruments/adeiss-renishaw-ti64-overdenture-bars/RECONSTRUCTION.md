# SLM Ti-6Al-4V mandibular implant overdenture bar, internal-lattice version (ADEISS workflow, Renishaw AM 400): reconstruction

A bone-anchored titanium bar screwed onto dental implants to splint them and retain a removable overdenture. ADEISS printed 18 of them (12 solid, 6 lattice) in one 7 h build to compare AM with milling; the lattice version saves metal and the drainage holes let loose powder out of the cavity.

Catalog row `adeiss-renishaw-ti64-overdenture-bars` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: S1 states two dimensions (2 mm implant through-holes, 0.75 mm drainage holes) and the construction (hollow bar, circular-section internal lattice, drainage holes in the anterior walls), but not the bar's length, section, implant count or lattice cell. Those are estimated on a mean-size lower arch with four implants. S1's Figs. 2-3 were not scaled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`adeiss-renishaw-ti64-overdenture-bars.step`](adeiss-renishaw-ti64-overdenture-bars.step), [`adeiss-renishaw-ti64-overdenture-bars.stl`](adeiss-renishaw-ti64-overdenture-bars.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D fabrication workflow: solid and lattice-structured titanium alloy dental implant overdenture bars (Dental Tribune, from Oral Health / CAD/CAM International 14(1), 2023)](https://www.dental-tribune.com/news/3d-fabrication-workflow-solid-and-lattice-structured-titanium-alloy-dental-implant-overdenture-bars/) (Kalman L, 2023-09-07) | copyrighted, cited only | text: bar for a patient's lower jaw, milled from Ti-6Al-4V; the AM design was thickened for post-processing and given 2 mm through-holes for the implants; the lattice version has circular-section internal lattice struts and 0.75 mm drainage holes in the anterior walls; Renishaw AM 400, 30-50 um powder; 18 bars (12 solid, 6 lattice) in 7 h 6 min; polished to Ra under 1 um. Figs. 2-3 (lattice, front, top and section views) were not scaled. The number of implants and the bar's size are not stated |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean arch size, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean mandibular arch for the bar's curve |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives no bar size, so the bar is a 4.0 x 5.0 mm section (thickened for post-processing, as S1 says) swept along a
   50 x 30 mm lower arch over an arc of about 50 mm, with four implant sites.
2. The bar is hollowed to a 0.9 mm wall. In each cross-section every 1.6 mm two 0.6 mm round struts cross the cavity
   diagonally: a representative circular-strut lattice (S1's actual cell is not given).
3. 3.4 mm tubes surround the four 2 mm screw holes, which pass the full height of the bar.
4. The cavity stops 4 stations short of each end, leaving closed end caps.
5. Five 0.75 mm drainage holes go through the labial wall at mid-height so powder can be blown out, as S1 describes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `screw_hole` | 2 mm | S1 (stated): 2 mm through-holes for the implant screws | +-0.1 mm |
| `drain_hole` | 0.75 mm | S1 (stated): 0.75 mm drainage holes in the anterior walls of the lattice bar | +-0.05 mm |
| `arch_width` | 50 mm | est.: lower arch through the implant sites, narrower than the 56 mm tooth arch (S2) | +-5 mm |
| `arch_depth` | 30 mm | est.: depth of that arch | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent | +-0.4 |
| `t_span` | 0.78  | est.: bar runs over t = +-0.78 of the arch half-width (an arc of about 50 mm), with a short cantilever beyond the distal implants | +-0.1 |
| `implant_t` | 0.5  | est.: four implants at t = +-0.20 and +-0.50 (an All-on-4-type layout; S1 gives no count) | +-0.1 |
| `bar_w` | 4 mm | est.: bar width, 'thickened' relative to a 3 mm milled bar (S1) | +-0.5 mm |
| `bar_h` | 5 mm | est.: bar height | +-0.7 mm |
| `wall` | 0.9 mm | est.: outer wall of the hollow lattice bar | +-0.2 mm |
| `sleeve_od` | 3.4 mm | est.: tube around each screw hole (2 mm hole plus 0.7 mm wall) | +-0.3 mm |
| `strut_d` | 0.6 mm | est.: lattice strut diameter (circular section, S1) | +-0.1 mm |
| `cell` | 1.6 mm | est.: lattice cell length along the bar | +-0.4 mm |

## What the evidence pins down

- a hollow Ti-6Al-4V implant bar with an internal circular-strut lattice (S1)
- 2 mm screw through-holes and 0.75 mm drainage holes in the anterior walls (S1)
- Renishaw AM 400, 30-50 um powder, 400 W, 70 um spot; 18 bars in 7 h 6 min; polished to Ra under 1 um (S1)

## Still guessed

- the bar's length, section and implant count
- the lattice cell and strut size
- the exact position and number of the drainage holes
- build orientation and supports
- **Plausible, not from evidence:** a 50 mm arc, 4.0 x 5.0 mm bar with four implants at t = +-0.2 and +-0.5
- **Plausible, not from evidence:** a 0.9 mm outer wall and two crossing diagonal struts of 0.6 mm per station every 1.6 mm, standing in for S1's unspecified lattice (representative, not the real cell)
- **Plausible, not from evidence:** 3.4 mm tubes keep the screw holes separate from the cavity
- **Plausible, not from evidence:** five 0.75 mm drainage holes spaced along the labial wall

## Model and FT-1

- Bounding box 42.6 × 18.6 × 5.0 mm, volume 0.8 cm³ (3.6 g in Ti-6Al-4V by handbook density; 2.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.2 (up axis z, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.84 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.488 (up axis z, height 5.0 mm)
- Fine features: smallest channel/hole 0.75 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bar at full size (about 43 x 19 x 5 mm), on the T3 plate

## Printing it on FT-1

The bar is about 43 x 19 x 5 mm and lies flat on the T3 plate (the D40 plate is too small). The 0.9 mm walls and 0.6 mm
struts are above FT-1's 0.40 mm line; the 0.75 mm drainage holes are near FT-1's hole limit (0.8 mm) and may not clear
powder, which is S1's own concern. Print it upright with supports under the tube ends, or lying on its side. Ti-6Al-4V
is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
