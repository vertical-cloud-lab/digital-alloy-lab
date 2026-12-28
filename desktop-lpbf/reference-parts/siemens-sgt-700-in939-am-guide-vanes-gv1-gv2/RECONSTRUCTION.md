# Siemens Energy SGT-700 GV1 turbine guide vane (LPBF IN939, radial in-wall cooling channels): reconstruction

First-stage turbine guide vane (nozzle) of the Siemens Energy SGT-700 33 MW industrial gas turbine: it turns the combustor gas onto the first rotor. Siemens redesigned it for LPBF in IN939 with radial cooling channels in the airfoil wall; three instrumented vanes entered a customer engine in March 2021 and a full set in 2022, and the AM GV2 behind it raised turbine efficiency 0.6 % (S1).

Catalog row `siemens-sgt-700-in939-am-guide-vanes-gv1-gv2` in [`../catalog.md`](../catalog.md). Process LPBF, material IN939. **Fidelity D**: the cooling layout (radial in-wall channels round the profile fed from both platforms, internal cavity, trailing-edge exit) and the section and meridional shapes follow S1 Fig. 6 (CC BY 4.0), but no dimension is published: span, chord, platform and channel sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-700-in939-am-guide-vanes-gv1-gv2.step`](siemens-sgt-700-in939-am-guide-vanes-gv1-gv2.step), [`siemens-sgt-700-in939-am-guide-vanes-gv1-gv2.stl`](siemens-sgt-700-in939-am-guide-vanes-gv1-gv2.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Gas turbines performance improvement enabled by additive manufacturing (Navrotsky, Piegert, Fedorov, Naryzhnyy)](https://doi.org/10.1051/e3sconf/202566301011) (Siemens Energy, E3S Web of Conferences 663, 01011 (IGTC 2025), 2025) | CC BY 4.0 | Fig. 5 GV1 and GV2 in the engine; Fig. 6 GV1 cooling concept (meridional view with air fed at both platforms, airfoil section with in-wall channels along LE, PS and SS, TE exit); Fig. 12 full GV1 ring and a single vane; Fig. 19 GV2; text: IN939, three instrumented GV1 at positions 25-27 (March 2021), full set 2022, 28,000 h and 63 starts on vane 26, channel oxidation at most 100 um; GV2 cantilevered with sub-millimeter channels, +0.6 % turbine efficiency, 30,000 h and 70 starts; walls under 0.5 mm a manufacturing challenge (read via a Wayback copy; publisher site refused the runner) |
| S2 | [Streamlined frameworks for advancing metal based additive manufacturing technologies](https://doi.org/10.22261/JGPPS.QJLS4L) (Siemens, Journal of the Global Power and Propulsion Society, 2018) | CC BY 4.0 | context: Siemens AM qualification framework |

Committed reference images (public domain or openly licensed only):

- [`ref-e3s-2025-fig6-gv1-cooling.png`](ref-e3s-2025-fig6-gv1-cooling.png): S1 Fig. 6: GV1 cooling concept, meridional view and airfoil section with in-wall channels (S1; CC BY 4.0 (Navrotsky et al., E3S Web Conf. 663, 01011, 2025))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (CC BY 4.0) gives the concept, not dimensions: Fig. 6 shows the vane's meridional outline (span about 0.95 x
   the axial chord, hooked platforms, air fed at both platforms) and an airfoil section with about 38 in-wall
   channels round the LE, SS and PS and a trailing-edge exit.
2. Sizes are estimates for a 33 MW engine's first vane: 62 mm span, 70 mm chord, 36 vanes on a 350 mm mean radius.
3. The section is a circular-arc camber (axial inflow, 72 deg exit) with a thick (28 %) NACA-like thickness;
   channels (1.0 mm) are spaced evenly round an offset of the profile 1.6 mm inside it; the cavity is an offset
   3.4 mm inside; 12 trailing-edge slots stand in for the pin bank.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `span` | 62 mm | est.: SGT-700 first-stage vane; S1 Fig. 6 shows span about 0.95 x the axial chord | +-30 % |
| `chord` | 70 mm | est.: S1 Fig. 6 meridional view (axial chord about 1.05 x span) with the section's stagger | +-30 % |
| `turning` | 72 deg | S1 Fig. 6 section, axial inflow to about 72 deg exit (read off the drawing) | +-8 deg |
| `tmax` | 0.28 - | S1 Fig. 6 section, thick leading edge (read off the drawing) | +-0.04 |
| `te_thk` | 1.6 mm | est.: cooled trailing edge with an exit slot (S1 Fig. 6 arrow) | +-0.5 |
| `vane_count` | 36 count | S1: instrumented vanes at positions 25-27 so at least 27; S1 Fig. 12 ring about 18 on half (est.) | +-4 |
| `mean_radius` | 350 mm | est. | +-60 |
| `platform_t` | 5 mm | S1 Fig. 6, about 0.08 x span | +-2 |
| `hook_h` | 9 mm | S1 Fig. 6, hooks at both ends of each platform | +-3 |
| `channel_count` | 38 count | S1 Fig. 6 section: about 38 channel dots round the profile | +-6 |
| `channel_dia` | 1 mm | est.: S1 says GV2's channels are sub-millimeter; GV1's taken as 1.0 mm | +-0.3 |
| `channel_depth` | 1.6 mm | S1 Fig. 6: channels just under the hot surface (centerline depth est.) | +-0.5 |
| `cavity_wall` | 3.4 mm | est.: internal cavity inside the channel ring | +-1 |
| `te_exits` | 12 count | S1 Fig. 6, trailing-edge exit (pin bank per text); count est. | +-4 |

## What the evidence pins down

- singlet vane in IN939 with radial in-wall channels along the LE, PS and SS whose pitch is optimized round the profile, fed at the outer and inner platforms, emptying into an internal cavity and out through the trailing edge (S1 text and Fig. 6)
- at least 27 vanes in the row (S1 positions 25-27)
- field record: 28,000 h and 63 starts on vane 26; channel oxidation at most 100 um (S1)

## Still guessed

- absolute size
- the true section (Fig. 6 is an 'abstract geometry')
- the GV2 vane (cantilevered, sub-millimeter channels) is not drawn
- film holes, coating
- **Plausible, not from evidence:** all sizes (62 mm span, 70 mm chord, 1.0 mm channels 1.6 mm under the surface, 36 vanes at 350 mm)
- **Plausible, not from evidence:** flat rectangular platforms with simple hooks (the real platforms are conical and shaped to the neighboring vanes)
- **Plausible, not from evidence:** channels drawn straight through both platforms; the cavity fed through the inner platform; 12 trailing-edge slots in place of the pin bank

## Model and FT-1

- Bounding box 67.6 × 61.1 × 89.0 mm, volume 84.3 cm³ (687.1 g in IN939 by handbook density; 225.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.246x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.18 (up axis y, height 61.09 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.246 (up axis y, height 61.09 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.193 (up axis x, height 67.59 mm)
- Fine features: smallest wall 0.27 mm at 0.246 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.246 mm at 0.246 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: an 11 mm span slice of the airfoil (70 mm chord, 38 channels, cavity, TE slots) full size on the T3 plate

## Printing it on FT-1

The vane (about 80 x 61 x 90 mm with hooks) is beyond FT-1 whole. The useful print is a full-size 11 mm slice of
the airfoil on the T3 plate (70 mm chord fits the 108 mm length): 38 channels of 1.0 mm, 1.6 mm under the
surface, leave about 1.1 mm walls, near what S1 calls challenging (under 0.5 mm in places). Print the slice with
the channels vertical so they stay round and can be cleared of powder.
