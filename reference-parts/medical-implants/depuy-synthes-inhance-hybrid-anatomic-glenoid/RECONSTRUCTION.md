# DePuy Synthes INHANCE Hybrid Anatomic Glenoid, printed porous central post of the Medium (26.5 mm) glenoid (AM Ti-6Al-4V, K212933; polyethylene not modeled): reconstruction

The ingrowth anchor of a cemented anatomic glenoid: the polyethylene face articulates with the humeral head, and the post sits in a drilled hole in the glenoid vault so bone grows into its porous surface.

Catalog row `depuy-synthes-inhance-hybrid-anatomic-glenoid` in [`../catalog.md`](../catalog.md). Process additive manufacturing (S1; process not named), material Ti-6Al-4V. **Fidelity D**: the glenoid sizes are stated (S1, S2) but nothing about the printed post is; its size and shape are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `depuy-synthes-inhance-hybrid-anatomic-glenoid.step`, `depuy-synthes-inhance-hybrid-anatomic-glenoid.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K212933, INHANCE Hybrid Anatomic Glenoid Implants](https://www.accessdata.fda.gov/cdrh_docs/pdf21/K212933.pdf) (US FDA (510(k) summary), 2022-06-08) | US-gov public record | the additively manufactured Ti-6Al-4V central fixation post, the polyethylene compression molded onto it, the five glenoid sizes (Medium 26.5 mm), the post disassembly test |
| S2 | [GUDID records for INHANCE (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:"INHANCE") (US FDA / NLM GUDID, 2026-12) | US-gov public record | GUDID 5100-26-522: Hybrid Uniti Glenoid Medium, 26.5 mm, cemented |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved-style post from cylinders: a chamfered head flange, a narrower neck (the undercut the polyethylene is molded around) and a post with a filleted tip, with four flutes cut along it (plain CadQuery). The polyethylene body and its fixation ring are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `glenoid_d` | 26.5 mm | S1 and S2 (stated: Medium glenoid diameter); sets the scale of the post only | exact |
| `post_d` | 9 mm | est.: central post diameter, about a third of the glenoid's | +-2 |
| `post_len` | 12 mm | est.: post length proud of the polyethylene's back face | +-3 |
| `tip_r` | 2.5 mm | est.: rounded tip | +-1 |
| `flute_n` | 4 count | est.: shallow anti-rotation flutes | +-2 |
| `flute_w` | 1.6 mm | est.: flute width | +-0.5 |
| `flute_depth` | 0.8 mm | est.: flute depth | +-0.3 |
| `neck_d` | 6 mm | est.: neck inside the polyethylene, under the head flange (the undercut the molding locks on; S1 reports a post disassembly test) | +-1.5 |
| `neck_len` | 2.5 mm | est. | +-1 |
| `head_d` | 12 mm | est.: head flange molded into the polyethylene | +-2 |
| `head_t` | 1.8 mm | est. | +-0.5 |

## What the evidence pins down

- one additively manufactured Ti-6Al-4V central fixation post per glenoid (S1)
- polyethylene compression molded onto it (S1)
- Medium glenoid 26.5 mm (S1, S2)

## Still guessed

- every dimension of the post
- the porous structure (S1 only says it matches K202716 and K203108)
- how the post locks into the polyethylene
- **Plausible, not from evidence:** a 9 mm post standing 12 mm proud, rounded tip, four shallow flutes
- **Plausible, not from evidence:** a 12 mm head flange and 6 mm neck inside the polyethylene
- **Plausible, not from evidence:** the porous structure is drawn solid

## Model and FT-1

- Bounding box 12.0 × 12.0 × 16.3 mm, volume 1.0 cm³ (4.2 g in Ti-6Al-4V by handbook density; 2.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis x, height 11.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.25 (up axis x, height 11.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.12 (up axis y, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole post is small enough to print at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on D40 (39.8 mm, 15 mm tall) and D25 (24.8 mm, 15 mm tall). Print it head down so the post grows straight up and the flutes stay open.

## Regulatory route

- Regulator: FDA 510(k) K212933 (2022-06-08)
