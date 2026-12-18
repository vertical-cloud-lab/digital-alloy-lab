# Experimental 3D-printed PWR fuel assembly components at Goesgen: representative SLM material test segment (Framatome; parts not named): reconstruction

Material test sample carried inside a fuel rod position of a PWR fuel assembly, to measure how printed 316L and Alloy 718 behave under irradiation in coolant (S5); representative of the unnamed Goesgen components (S1).

Catalog row `framatome-am-fuel-assembly-components-goesgen` in [`../catalog.md`](../catalog.md). Process SLM (selective laser melting, S5); the components are stainless steel and nickel-based alloy (S1), i.e. 316L and Alloy 718 (S5), material 316L. **Fidelity D**: No public source names or shows the parts installed at Goesgen. This is a representative part, not a reconstruction: Framatome's 2020 NRC deck (S5) describes SLM 316L and Alloy 718 samples in Material Test Rods, inserted in 2019 in the active region of an unnamed commercial plant and pulled after 1, 3 and 5 cycles, which matches the dates, cycle count and alloys of the Goesgen program (S1); the segment shape and every size are drawn as plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`framatome-am-fuel-assembly-components-goesgen.step`](framatome-am-fuel-assembly-components-goesgen.step), [`framatome-am-fuel-assembly-components-goesgen.stl`](framatome-am-fuel-assembly-components-goesgen.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D-printed fuel parts complete initial irradiation cycle](https://world-nuclear-news.org/articles/3d-printed-fuel-parts-complete-initial-irradiation) (World Nuclear News, 2020-11-05) | copyrighted, cited only | installation 2019, five-cycle program, materials, Erlangen lab |
| S2 | [Framatome press release on the Gosgen first irradiation cycle](https://www.framatome.com/medias/?p=2792) (Framatome, 2020-11-04) | copyrighted, cited only | NOT OPENED: refused the runner, and on 2026-12-18 the lab's network too (403, 'Maintenance en cours') |
| S3 | [3D-printed fuel parts complete initial irradiation cycle](https://www.world-nuclear-news.org/articles/3d-printed-fuel-parts-complete-initial-irradiation) (World Nuclear News, 2020-11-05) | copyrighted, cited only | same article as S1 under the www host, read through the lab's network on 2026-12-18: installed in 2019 for a five-cycle program in a qualification project; stainless steel and nickel-based alloy components; Erlangen prototyping lab since 2015; EU and US DOE program support |
| S4 | [A successful irradiation for Framatome's 3D-printed nuclear fuel elements](https://www.euronuclear.org/news/framatome-3d-nuclear-fuel-elements/) (European Nuclear Society, 2020) | copyrighted, cited only | experimental stainless and nickel-based components, 2019, five cycles |
| S5 | [Framatome Additive Manufacturing Overview: Applications, Challenges and Progress (US NRC Advanced Manufacturing Technologies Workshop), ADAMS ML20342A033](https://www.nrc.gov/docs/ML2034/ML20342A033.pdf) (Framatome / US NRC, 2020-12-07) | copyrighted, cited only | material program from 2016 on 316L and Alloy 718: selective laser melting samples in Material Test Rods (MTRs) in the active region of a commercial plant, three segment types (Standard, Cylinder, Universal), multiple segments in multiple rods; inserted 2019, sample sets removed after 1, 3 and 5 cycles (2020, 2022, 2024) for hot-cell examination; the plant is not named |
| S6 | [BEAVRS: Benchmark for Evaluation and Validation of Reactor Simulations, specification rev. 2.0.2 (Westinghouse 4-loop PWR, 17x17 assemblies)](https://github.com/mit-crpg/BEAVRS) (MIT Computational Reactor Physics Group, 2018) | MIT license (benchmark repository) | typical PWR fuel rod: cladding inner radius 0.40005 cm, outer radius 0.45720 cm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The parts at Goesgen are not named in any opened source (S1; S2 could not be opened). The NRC-hosted Framatome deck (S5) is the only public description of Framatome printed items in a commercial core in 2019-2024: SLM samples in segments of Material Test Rods (Standard, Cylinder and Universal types), with the same insertion year, five-cycle plan and alloys as Goesgen. The model is one plausible segment: a 7.8 mm round bar that slides into a typical PWR cladding (8.00 mm inside, S6), with a 3 mm miniature tensile gauge between 10 mm shoulders, a reference flat on one shoulder and a stacking spigot and socket. It stands in for the class; it is not the Framatome part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `clad_id` | 8.001 mm | S6 (cladding inner radius 0.40005 cm, stated for a 17x17 rod); Goesgen's own rod size is not in the opened sources — inner diameter of a typical PWR fuel-rod cladding (the segment must slide in) | +-0.01 |
| `clad_od` | 9.144 mm | S6 (cladding outer radius 0.45720 cm, stated) — cladding outer diameter (context) | +-0.01 |
| `seg_d` | 7.8 mm | est.: 0.2 mm diametral clearance inside the cladding — segment diameter | +-0.2 |
| `seg_len` | 40 mm | est.: segment length not stated (S5 shows multiple segments per rod) — segment length | +-15 |
| `shoulder_len` | 10 mm | est. — end shoulder length | +-4 |
| `gauge_d` | 3 mm | est.: miniature round tensile gauge (S5 lists mechanical testing) — gauge diameter | +-1 |
| `fillet_r` | 2 mm | est.: largest fillet that fits between the 3 mm gauge and the 7.8 mm shoulder — shoulder fillet radius | +-0.5 |
| `spigot_d` | 4 mm | est.: stacking spigot so segments line up end to end in the rod — stacking spigot diameter | +-1 |
| `spigot_h` | 2 mm | est. — spigot height (socket 0.2 mm deeper) | +-1 |
| `flat_depth` | 0.8 mm | est.: a flat on one shoulder for surface-condition and dimensional checks (S5 lists both) — reference flat depth | +-0.4 |

## What the evidence pins down

- experimental fuel assembly components in stainless steel and nickel-based alloy, installed at Goesgen in 2019 for a five-cycle program; first cycle completed in 2020 (S1)
- Framatome's in-reactor material program: SLM 316L and Alloy 718 samples in Material Test Rods, three segment types (Standard, Cylinder, Universal), sample sets after 1, 3 and 5 cycles (2020, 2022, 2024) with hot-cell exams (S5)

## Still guessed

- what the Goesgen parts are
- segment shapes and sizes
- the rod and cladding size used at Goesgen
- **Plausible, not from evidence:** the whole part: one round sample segment of a Material Test Rod, sized to slide into a typical PWR cladding (S6), with a miniature tensile gauge, a reference flat and a stacking spigot and socket
- **Plausible, not from evidence:** the identification of the Goesgen components with the MTR samples of S5 (matching dates, cycles and alloys; the deck does not name the plant)

## Model and FT-1

- Bounding box 42.0 × 7.8 × 7.8 mm, volume 1.1 cm³ (8.7 g in 316L by handbook density; 2.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.41 (up axis z, height 7.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.844 (up axis y, height 7.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.49 (up axis y, height 7.8 mm)
- Fine features: none flagged
- Full-size section that fits: the whole segment fits FT-1 lying down on T3 (42 x 7.8 x 7.8 mm)

## Printing it on FT-1

The segment is 42 x 7.8 x 7.8 mm and fits T3 full size lying down, or D25 standing (15 mm cut). Print it in 316L standing up as an SLM test bar would be, or lying down to compare orientations (S5 shows samples placed at several orientations in a segment). The 3 mm gauge is easy for LPBF.
