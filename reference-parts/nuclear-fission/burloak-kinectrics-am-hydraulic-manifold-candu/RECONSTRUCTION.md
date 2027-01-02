# LPBF 17-4PH pressure-retaining hydraulic manifold (obsolescence replacement demonstrator): reconstruction

Pressure-retaining hydraulic manifold for a CANDU plant system, printed as an obsolescence replacement demonstrator [S1][S2]

Catalog row `burloak-kinectrics-am-hydraulic-manifold-candu` in [`../catalog.md`](../catalog.md). Process LPBF (PBF-LB, EOS M290), heat treatment and CNC machining, material 17-4PH. **Fidelity D**: No dimension is published; only the proof pressure (2,812 psig) is stated (S1). Kinectrics' photo of the printed and conventional manifolds side by side (S1 Fig. 2) fixes the features (round body, milled flat with two stacked ports, window, D-shaped head with three ports, grooved lower band), but the scale rests on an assumed ~1 in port size (+-30 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`burloak-kinectrics-am-hydraulic-manifold-candu.step`](burloak-kinectrics-am-hydraulic-manifold-candu.step), [`burloak-kinectrics-am-hydraulic-manifold-candu.stl`](burloak-kinectrics-am-hydraulic-manifold-candu.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Suitability for metal additive manufacturing in nuclear applications (project case study)](https://www.kinectrics.com/projects/suitability-for-metal-additive-manufacturing-in-nuclear-applications) (Kinectrics, 2025) | copyrighted, cited only | 17-4PH, EOS M290, NADCAP heat treatment (its capabilities include HIP), CNC, 2,812 psig proof test, density, photo of printed vs conventional manifold |
| S2 | [Kinectrics and Burloak Technologies demonstrate suitability for metal additive manufacturing in nuclear applications](https://www.kinectrics.com/media-center/news-releases/2025-kinectrics-burloak-technologies-demonstrate-suitability-for-metal-additive-manufacturing-in-nuclear-applications) (Kinectrics, 2025-09-18) | copyrighted, cited only | pressure-retaining manifold, CANDU obsolescence focus, partnership since 2021 |
| S3 | [Kinectrics and Burloak address obsolescence with nuclear-grade AM parts](https://www.metal-am.com/kinectrics-and-burloak-address-obsolescence-with-nuclear-grade-am-parts/) (Metal AM magazine (Inovar Communications), 2025-09-22) | copyrighted, cited only | 17-4 PH on an EOS M290 PBF-LB machine at Burloak's AS9100 and ISO 9001 certified facility; internal passageways; NADCAP heat treatment, five-axis CNC machining, ISO 17025 lab testing and metrology; CANDU obsolescence first, SMRs later; photo of the printed and conventional manifolds (read through the lab's network on 2026-12-18) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Kinectrics' case study shows the printed manifold beside the conventionally made one (S1 Fig. 2) but gives no dimensions; the researcher sized it from the ports (assumed ~1 in class hydraulic ports, about a quarter of the body width) to ~100 mm across and ~240 mm long, which fits the EOS M290 (325 mm build height). The model is a 100 mm round body with a 12 mm-deep milled flat carrying two spot-faced 27 mm ports and a slotted window, the front half cut down 30 mm at the top to leave a D-shaped head with a main port, two small ports and two bolt holes, a drilled gallery from the head port down to the side ports, and an annular groove near the base. The section plane runs through the gallery.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_outer_diameter` | 100 mm | est.: S1 Fig. 2, large threaded ports are about one third of the body width; assuming ~1 in. class hydraulic ports — body outer diameter | +-30 |
| `body_length` | 240 mm | est.: S1 Fig. 2 length/diameter about 2.2-2.5; must fit the EOS M290 build height (325 mm) — body length | +-70 |
| `large_side_ports` | 2 count | S1 Fig. 2 (two stacked ports on one milled flat) — large side ports | exact |
| `proof_test_pressure` | 19.39 MPa | S1 (stated 2,812 psig) — proof test pressure | +-0.01 |
| `design_pressure` | 15.51 MPa | est.: S1 test pressure / 1.25 = 2,250 psig — design pressure | +-0.1 |
| `flat_depth` | 12 mm | est.: S1 Fig. 2, the milled flat with the two large ports is set well into the round body — depth of the milled flat | +-5 |
| `flat_z0` | 45 mm | est.: S1 Fig. 2, the flat starts above the lower grooved band — flat lower end above the base | +-15 |
| `flat_z1` | 205 mm | est.: S1 Fig. 2, the flat runs up to just under the top head — flat upper end | +-20 |
| `port_d` | 27 mm | est.: ~1 in class hydraulic port (SAE 1-1/16-12 UN thread minor diameter ~25.6 mm), about a quarter of the body width in S1 Fig. 2 — large port bore | +-6 |
| `port_spot_d` | 40 mm | est.: spot face around each large port (S1 Fig. 2) — large port spot-face diameter | +-8 |
| `port_spot_depth` | 2 mm | est. — spot-face depth | +-1 |
| `port_reach` | 5 mm | est.: the large ports are drilled just past the body axis to meet the gallery — large port depth past the axis | +-5 |
| `port_z1` | 90 mm | est.: S1 Fig. 2, lower large port — lower large port height | +-20 |
| `port_z2` | 135 mm | est.: S1 Fig. 2, upper large port about 1.7 port diameters above the lower — upper large port height | +-20 |
| `window_w` | 18 mm | est.: S1 Fig. 2, long milled window above the ports — upper window width | +-6 |
| `window_z0` | 160 mm | est.: S1 Fig. 2 — upper window lower end | +-20 |
| `window_z1` | 200 mm | est.: S1 Fig. 2 — upper window upper end | +-20 |
| `window_depth` | 25 mm | est.: S1 Fig. 2 shows a deep window — upper window depth from the flat | +-10 |
| `head_step` | 30 mm | est.: S1 Fig. 2, the D-shaped top plate stands above the cut-down front half — height of the D-shaped head above the step | +-10 |
| `gallery_d` | 12 mm | est.: drilled internal gallery joining the top port and the two side ports (not visible; typical of hydraulic manifolds) — internal gallery bore | +-4 |
| `gallery_x` | -12 mm | est.: gallery set behind the axis so it lies inside the D-shaped head — gallery position (x) | +-6 |
| `top_port_d` | 16 mm | est.: S1 Fig. 2, largest of the three ports on the D-shaped top — top main port | +-5 |
| `top_port_depth` | 25 mm | est. — top main port depth | +-10 |
| `top_small_port_d` | 10 mm | est.: S1 Fig. 2, two smaller ports on the top — top small ports | +-4 |
| `top_small_port_depth` | 20 mm | est. — top small port depth | +-8 |
| `top_small_port_x` | -30 mm | est.: S1 Fig. 2 layout on the D-shaped top — top small ports, x | +-8 |
| `top_small_port_y` | 22 mm | est.: S1 Fig. 2 layout on the D-shaped top — top small ports, +-y | +-8 |
| `top_bolt_d` | 6.6 mm | est.: M6 clearance holes on the top plate (S1 Fig. 2) — top bolt holes | +-2 |
| `top_bolt_depth` | 15 mm | est. — top bolt hole depth | +-5 |
| `top_bolt_x` | -40 mm | est.: S1 Fig. 2 layout — top bolt holes, x | +-6 |
| `top_bolt_y` | 15 mm | est.: S1 Fig. 2 layout — top bolt holes, +-y | +-6 |
| `groove_z` | 30 mm | est.: S1 Fig. 2, annular groove band near the lower end — lower groove position | +-10 |
| `groove_w` | 8 mm | est.: S1 Fig. 2 — lower groove width | +-4 |
| `groove_depth` | 5 mm | est.: S1 Fig. 2 — lower groove depth | +-3 |

## What the evidence pins down

- cylindrical machined-bar style body, length about 2.2-2.5 x diameter (S1 Fig. 2)
- a milled flat carrying two stacked large ports, a long window above them, a D-shaped head with three ports and bolt holes, and a grooved band near the base (S1 Fig. 2)
- 17-4PH by PBF-LB on an EOS M290, heat-treated, machined; hydrostatic proof test at 2,812 psig for 10 min (S1)

## Still guessed

- absolute size (100 mm diameter, 240 mm long, from an assumed port size)
- all internal passages
- which CANDU system it serves (not named)
- **Plausible, not from evidence:** internal gallery joining the top port and the two side ports (the galleries are not visible)
- **Plausible, not from evidence:** port sizes and depths, hole layout on the head
- **Plausible, not from evidence:** only the main features are drawn: the photo shows further small holes, pockets and slots around the body

## Model and FT-1

- Bounding box 100.0 × 100.0 × 240.0 mm, volume 1579.0 cm³ (12316.3 g in 17-4PH by handbook density; 4216.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.138x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.11 (up axis x, height 100.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.138 (up axis x, height 100.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.08 (up axis x, height 100.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through the two large ports and the gallery, trimmed to 108 x 47 mm, on the T3 plate

## Printing it on FT-1

At about 100 x 100 x 240 mm the manifold is beyond FT-1 (best about 0.14x, on the D40 plate). The drilled-gallery junctions are what an AM manifold changes: print the full-size slab through the ports and gallery on T3 (bores lying flat need a teardrop roof or supports), or the D-shaped head (100 x 50 mm) as a coupon.
