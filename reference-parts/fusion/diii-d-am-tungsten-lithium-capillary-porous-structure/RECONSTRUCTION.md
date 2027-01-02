# DIII-D printed tungsten capillary porous structure for liquid lithium, DiMES head (grade C): reconstruction

Porous tungsten surface that holds liquid lithium in place under divertor plasma.

Catalog row `diii-d-am-tungsten-lithium-capillary-porous-structure` in [`../catalog.md`](../catalog.md). Process Laser powder bed (S2 says selective laser sintering for the porous layer), material W. **Fidelity C**: S2 (CC BY 4.0) draws the head in section and photographs it with a 50 mm scale bar; its text gives the 1.5 mm porous layer, the 1.5 mm thermocouple hole 0.5 mm under the surface and the 0.7 g lithium capacity. The rest is scaled from the two figures.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-am-tungsten-lithium-capillary-porous-structure.step` and `diii-d-am-tungsten-lithium-capillary-porous-structure.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Lithium transport and stability in capillary porous structures exposed to tokamak divertor conditions (APS DPP 2025, invited UI04.5)](https://meetings-archive.aps.org/dpp/2025/ui04/5) (APS Division of Plasma Physics, 2025-11) | copyrighted, cited only (page behind a browser check; read via search summary) | AM W CPS with Li at the strike point |
| S2 | [Overview of advanced plasma-facing materials testing for Fusion Pilot Plants at DIII-D (Nucl. Mater. Energy 46, 102064)](https://doi.org/10.1016/j.nme.2026.102064) (Sandia, PPPL, General Atomics and partners, 2026) | CC BY 4.0 (read in full from OSTI's public copy, osti.gov/biblio/3013633; figures from the publisher's image files; not redistributed here) | fig. 2b section drawing, fig. 2c photo with a 50 mm scale bar, the porous layer, thermocouple hole, lithium fill and exposure conditions |
| S3 | [Using 3D-printed tungsten to optimize liquid metal divertor targets for flow and thermal stresses (Nucl. Fusion 59, 054001)](https://doi.org/10.1088/1741-4326/ab0a76) (Eindhoven University of Technology, DIFFER and partners, 2019) | copyrighted, cited only (not read: the repository copy sits behind a browser check) | the tree-like channel design S2 says the CPS follows |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The printed support is a revolve of the outline in S2 fig. 2b, scaled so the head is 50 mm across (fig. 2c): a 25.2 mm body with a rounded side groove stepping in to a neck, a 3.1 mm bottom flange, and a 45 degree conical seat with a skirt where the steel base sits. Under the 1.5 mm porous cover (drawn solid) a 5 mm layer of 48 tapered channels, 2.6 mm wide at the reservoir and 0.5 mm under the cover on a 3.8 mm grid, rises from a 0.4 mm open reservoir 34 mm across. Channels and reservoir hold about 0.5 g of lithium and a 30 % porous cover about 0.25 g, close to S2's 0.7 g capacity. A 3.8 mm bore takes the steel tube up to the cover and the 1.5 mm thermocouple hole ends 0.5 mm under the surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 50 mm | S2 fig. 2c: the 50 mm scale bar spans the head (DiMES heads are about 48 mm) | +-2 |
| `height` | 25.2 mm | S2 fig. 2b, scaled from the diameter: 27.1 mm head less the 1.9 mm steel base plate | +-3 |
| `cover_d` | 36 mm | S2 fig. 2c: the exposed CPS disk, 0.72 of the head diameter | +-2 |
| `cover_t` | 1.5 mm | S2: fine porous 1.5 mm top layer (pores about 23 um), drawn solid here | +-0 |
| `ledge` | 1 mm | est.: ledge the cover sits on, so the reservoir is 2 mm narrower | +-0.5 |
| `chan_h` | 5 mm | S2 fig. 2b, scaled: height of the tree-like channel layer | +-1 |
| `chan_pitch` | 3.8 mm | S2 fig. 2b, scaled: about 11 channels across the drawn section | +-0.8 |
| `chan_d_bot` | 2.6 mm | est.: channel width where it meets the reservoir | +-1 |
| `chan_d_top` | 0.5 mm | est.: channel width under the porous layer | +-0.3 |
| `res_gap` | 0.4 mm | est.: open reservoir under the channels, sized so channels and reservoir hold about 0.5 g of lithium and a 30 % porous top layer about 0.25 g, near S2's 0.7 g capacity | +-0.3 |
| `tube_d` | 3.8 mm | S2 fig. 2b, scaled: the steel base's central tube, up to the porous layer | +-0.5 |
| `tc_d` | 1.5 mm | S2: dedicated hole for a 1.5 mm thermocouple | +-0 |
| `tc_depth` | 0.5 mm | S2: thermocouple tip 0.5 mm beneath the surface | +-0 |
| `cone_r` | 13.2 mm | S2 fig. 2b, scaled: base radius of the steel cone the support sits on | +-1.5 |
| `cone_ang` | 45 deg | S2 fig. 2b, scaled: cone flank angle from the base plane | +-5 |
| `skirt_h` | 4.4 mm | S2 fig. 2b, scaled: the steel base's vertical skirt under the cone, above its 1.9 mm plate | +-1 |
| `groove_top` | 12.5 mm | S2 fig. 2b, scaled: top of the side groove above the support's base | +-1.5 |
| `groove_r` | 4.5 mm | S2 fig. 2b, scaled: rounded top of the groove, which steps in to the neck | +-1.5 |
| `flange_h` | 3.1 mm | S2 fig. 2b, scaled: bottom flange | +-1 |
| `flange_r` | 24.5 mm | S2 fig. 2b, scaled: bottom flange radius | +-1 |

## What the evidence pins down

- printed tungsten CPS filled with lithium, exposed at DIII-D's divertor strike point (S1, S2)
- about 50 mm across, 36 mm exposed lithium surface (S2 fig. 2c)
- removable 1.5 mm porous tungsten top layer with pores about 23 um (S2)
- tree-like channels from a lithium reservoir (S2, after S3), on a stainless steel base with a central tube and cone (S2 fig. 2b)
- 1.5 mm thermocouple hole ending 0.5 mm beneath the surface; 0.5 g of lithium in a 0.7 g capacity (S2)

## Still guessed

- the channel branching (drawn as single tapered holes)
- heights to about +-3 mm
- **Plausible, not from evidence:** the channels as straight tapered holes on a square grid (S2 draws tree-like channels)
- **Plausible, not from evidence:** the reservoir gap and channel sizes, set so the voids hold about 0.7 g of lithium
- **Plausible, not from evidence:** the groove and flange proportions

## Model and FT-1

- Bounding box 50.0 × 50.0 × 25.2 mm, volume 38.0 cm³ (733.2 g in W by handbook density; 101.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.595x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.436 (up axis z, height 25.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.595 (up axis z, height 25.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis z, height 25.2 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.298 mm at 0.595 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the top 10 mm as a 50 x 25 mm half disk, full size

## Printing it on FT-1

50 mm across and 25 mm tall: too tall for FT-1 whole. Two full-size pieces fit the T3 bed: the top 10 mm as a half disk (porous cover, channels, reservoir and rim), and a 10 mm slab through the axis laid on its side, which shows the whole outline with the cone seat. The 0.5 mm channel tips are below FT-1's 0.8 mm powder-clearing flag, so the half disk is a channel-resolution test. Tungsten needs a heated bed; FT-1 prints a steel surrogate.
