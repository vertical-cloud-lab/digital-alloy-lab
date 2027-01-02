# Safer Plug Ti-6Al-4V gateway manifold for a 6-inch pipeline isolation tool (LPBF, 1 mm internal channels): reconstruction

Hydraulic manifold inside a pipeline isolation tool (a plug set in a live pipe): it routes control fluid through internal channels to the actuators; printing it in titanium put the channels inside one part (S1).

Catalog row `safer-plug-ti64-isolation-tool-manifold` in [`../catalog.md`](../catalog.md). Process LPBF, material Ti-6Al-4V. **Fidelity D**: S1 states the material, the process, that the manifold fits a tool for 6 in pipe and that internal channels go down to 1 mm; no dimension or drawing was read. The body size, ports, galleries and fine channels are plausible, sized to sit inside a 152 mm pipe.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safer-plug-ti64-isolation-tool-manifold.step`](safer-plug-ti64-isolation-tool-manifold.step), [`safer-plug-ti64-isolation-tool-manifold.stl`](safer-plug-ti64-isolation-tool-manifold.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [A review on additive manufacturing and its way into the oil and gas industry](https://doi.org/10.1039/C8RA03194K) (RSC Advances, 2018) | open access; CC BY per Europe PMC and OpenAlex (publisher page not checked); cited only | Safer Plug titanium gateway manifold for a pipeline isolation tool: LPBF Ti-6Al-4V, internal hydraulic channels down to 1 mm, section views of the CAD; the tool fits 6 in pipe; read through the Edison literature answer |
| S2 | [Edison literature search: oil and gas](../edison/oil-gas/answer.md) (this repository, edison/oil-gas/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the alloy, process, the 6 in tool and 1 mm channel size; no dimensions.
2. A 100 x 60 mm ring with a 26 mm bore carries six 4 mm ports on a 72 mm circle; alternate ports drop to galleries
   at two levels (z = 22 and 38 mm), 3 mm channels join the ports of a level, and 1 mm channels cross between levels and
   leave radially through the rim.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_dia` | 100 mm | est.: must sit inside a tool for 6 in (152 mm) pipe | +-30 % |
| `body_h` | 60 mm | est. | +-30 % |
| `center_bore` | 26 mm | est.: through bore for the tool's actuator rod | +-8 |
| `ports` | 6 count | plausible | +-2 |
| `port_pcd` | 72 mm | plausible | +-8 |
| `port_dia` | 4 mm | plausible: control-fluid port | +-1 |
| `gallery_dia` | 3 mm | plausible: main gallery | +-1 |
| `fine_dia` | 1 mm | S1 (stated: channels down to 1 mm) | +-0.2 |

## What the evidence pins down

- titanium gateway manifold with internal hydraulic channels down to 1 mm (S1)
- LPBF Ti-6Al-4V; fits a pipeline isolation tool for 6 in pipe (S1)

## Still guessed

- body size and bore
- port count and positions
- gallery routing
- how many 1 mm channels and where they go
- **Plausible, not from evidence:** 100 mm x 60 mm body with a 26 mm through bore
- **Plausible, not from evidence:** six 4 mm ports on a 72 mm circle, alternating onto two 3 mm gallery levels
- **Plausible, not from evidence:** 1 mm crossover and radial outlet channels
- **Plausible, not from evidence:** O-ring grooves on both faces

## Model and FT-1

- Bounding box 100.0 × 100.0 × 60.0 mm, volume 432.9 cm³ (1917.7 g in Ti-6Al-4V by handbook density; 1155.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.25x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.183 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.25 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.208 (up axis z, height 60.0 mm)
- Fine features: smallest channel/hole 0.25 mm at 0.25 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 35.8 mm circle, 15 mm tall, cut at a port and gallery with its 1 mm crossover, full size on D40

## Printing it on FT-1

The manifold is 100 mm across and does not fit FT-1 whole. Cut a 35 x 15 mm block through one port, gallery and 1 mm
crossover: 1 mm channels are right at FT-1's powder-clearing threshold (0.8 mm), a direct test for titanium. Print the
channels vertical.
