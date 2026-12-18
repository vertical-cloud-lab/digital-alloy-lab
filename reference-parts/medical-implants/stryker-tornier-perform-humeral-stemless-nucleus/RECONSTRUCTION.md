# Stryker Tornier Perform Humeral System - Stemless, size 1 four-fin nucleus (AM titanium, K220418): reconstruction

The humeral anchor of a stemless anatomic total shoulder: impacted into the metaphysis flush with the humeral cut, its four fins resist rotation, and it holds the head coupler that carries the humeral head.

Catalog row `stryker-tornier-perform-humeral-stemless-nucleus` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; process not named), material Ti-6Al-4V. **Fidelity D**: S1 gives the four-fin design and S2 four sizes, but no dimensions are published; sizes are typical of stemless humeral anchors

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `stryker-tornier-perform-humeral-stemless-nucleus.step`, `stryker-tornier-perform-humeral-stemless-nucleus.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K220418, Tornier Perform Humeral System - Stemless](https://www.accessdata.fda.gov/cdrh_docs/pdf22/K220418.pdf) (US FDA (510(k) summary), 2022-09-14) | US-gov public record | new titanium nucleus components, additively manufactured with a four-fin design; used with a humeral head coupler and modular heads; cementless; tests (fatigue, displacement FEA, static nucleus, taper) |
| S2 | [GUDID records for Tornier nucleus components (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=device_description:"nucleus"+AND+company_name:"Tornier") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID DWM001A-DWM004A: US Anatomic Nucleus, four sizes (no dimensions) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A tapered core cone with a short chamfered tip; four fins as polygons in radial planes, each with a round window, fused to the core; a 3 deg female socket bored from the top (plain CadQuery). The build checks 1.5 mm of metal around the socket.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fin_n` | 4 count | S1 (stated: four-fin design) | exact |
| `fin_span` | 28 mm | est.: fin span at the humeral cut for size 1 | +-5 |
| `depth` | 18 mm | est.: depth below the cut | +-5 |
| `fin_tip_r` | 6.5 mm | est.: radius the fins taper to at the nucleus' tip | +-1.5 |
| `fin_t` | 1.8 mm | est.: fin thickness | +-0.5 |
| `fin_window_d` | 2.8 mm | est.: one round window in each fin for bone through-growth (at least 1.5 mm of metal all round it) | +-1 |
| `core_top_d` | 12 mm | est.: core diameter at the cut | +-2 |
| `core_tip_d` | 8 mm | est.: core diameter at the tip | +-2 |
| `socket_d` | 7.5 mm | est.: mouth of the female socket for the head coupler (S1) | +-1.5 |
| `socket_depth` | 9 mm | est. | +-2 |

## What the evidence pins down

- four fins (S1)
- additively manufactured titanium nucleus (S1)
- four sizes (S2)
- used with a head coupler and modular heads, cementless (S1)

## Still guessed

- every dimension
- fin shape and windows
- the coupler interface
- any porous surface (not described)
- **Plausible, not from evidence:** a 28 mm fin span and 18 mm depth
- **Plausible, not from evidence:** a tapered 12 to 8 mm core with a female socket for the head coupler
- **Plausible, not from evidence:** fins with a sloped lower edge and one round window each
- **Plausible, not from evidence:** the alloy is taken as Ti-6Al-4V (S1 says titanium)

## Model and FT-1

- Bounding box 28.0 × 28.0 × 18.0 mm, volume 1.6 cm³ (6.9 g in Ti-6Al-4V by handbook density; 4.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.833x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis z, height 18.01 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.833 (up axis z, height 18.01 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.741 (up axis z, height 18.01 mm)
- Fine features: none flagged
- Full-size section that fits: the nucleus trimmed to the top 14.5 mm (28 mm across) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.83x, on D40 (39.8 mm, 15 mm tall). At full size, trim the tip and print it cut face down, so the fins grow straight up as thin walls.

## Regulatory route

- Regulator: FDA 510(k) K220418 (2022-09-14)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/collar-and-fins-15mm.stl` ([preview](print/collar-and-fins-15mm.png)) | 28 x 28 x 14.7 | D40 | the implant at full size without the last 3.3 mm of its tip, collar down: the four windowed fins as thin walls |
