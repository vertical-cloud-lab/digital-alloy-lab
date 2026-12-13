# GE/CFM LEAP additive fuel nozzle tip (D-grade reconstruction): reconstruction

Tip of the LEAP engine's fuel nozzle: fuel passages and an air swirler make the fuel spray that burns in the combustor; GE prints it as one piece, from about 20 brazed and welded parts.

Catalog row `ge-leap-fuel-nozzle-tip` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome (GE9X's near-identical tip is CoCr). **Fidelity D**: only 'walnut-sized' and 'one piece replacing about 20 welded parts' are public; the envelope is scaled from a walnut and every internal feature is a plausible type-shape.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-leap-fuel-nozzle-tip.step`](ge-leap-fuel-nozzle-tip.step), [`ge-leap-fuel-nozzle-tip.stl`](ge-leap-fuel-nozzle-tip.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The transformation: the 3D walnut-sized part that changed how GE builds jet engines](https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines) (GE Aerospace, 2018) | copyrighted, cited only | walnut size; one piece replacing about 20 brazed and welded parts |
| S2 | [US8806871B2 Fuel nozzle (unitary swirler and distributor made by rapid manufacturing)](https://patents.google.com/patent/US8806871B2/en) (patent, Google Patents, 2014) | US patent (public domain drawings) | general layout of a laser-sintered nozzle with swirler and distributor passages; not confirmed as the LEAP tip |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Envelope from the 'walnut-sized' description (S1 photos, copyrighted, not committed). Internals follow the general layout of S2 (a unitary swirler and a unitary distributor with passages, made by laser sintering): a central air bore with twisted swirl vanes, and an annular fuel gallery that ends in small orifices at the front lip. No LEAP drawing or CAD is public, so all internals are D-grade.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `body_dia` | 26 mm | S1 photos: walnut-sized (about 30-35 mm); body set to 26 mm | +-5 mm |
| `body_len` | 34 mm | S1 photos, scaled against a walnut | +-6 mm |
| `stem_dia` | 14 mm | est.: plausible for this part type, not published | unknown |
| `stem_len` | 12 mm | est.: plausible for this part type, not published | unknown |
| `air_bore` | 9 mm | est.: plausible for this part type, not published | unknown |
| `swirl_outer` | 15 mm | est.: plausible for this part type, not published | unknown |
| `vane_count` | 10 count | est.: plausible for this part type, not published | +-4 |
| `vane_t` | 0.8 mm | est.: plausible for this part type, not published | unknown |
| `vane_len` | 7 mm | est.: plausible for this part type, not published | unknown |
| `gallery_r_in` | 8 mm | est.: plausible for this part type, not published | unknown |
| `gallery_r_out` | 10 mm | est.: plausible for this part type, not published | unknown |
| `orifice_dia` | 0.9 mm | est.: plausible for this part type, not published | unknown |
| `orifice_count` | 12 count | est.: plausible for this part type, not published | +-6 |

## What the evidence pins down

- envelope of about 26 x 46 mm (walnut-sized)
- one monolithic piece (no joints)

## Still guessed

- every internal passage and orifice size
- the real swirler and the pilot/main fuel circuits
- material (CoCr from the GE9X listing, not named for LEAP)
- **Plausible, not from evidence:** central air bore, swirler vane count and twist, annular fuel gallery, orifice pattern and sizes
- **Plausible, not from evidence:** stem (mount) end

## Model and FT-1

- Bounding box 26.0 × 26.0 × 46.0 mm, volume 13.7 cm³ (None g in cobalt-chrome (GE9X's near-identical tip is CoCr) by handbook density; 36.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.577x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.423 (up axis x, height 25.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.577 (up axis x, height 25.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.411 (up axis y, height 25.99 mm)
- Fine features: smallest channel/hole 0.52 mm at 0.577 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the front 14 mm (lip, swirler and orifices) at full size on the D40 plate

## Printing it on FT-1

At 46 mm long the tip is taller than any FT-1 build (11 or 15 mm), so the whole part needs 0.3x or less. A full-size print of the front 14 mm (swirler vanes and the 0.9 mm fuel orifices, cut off at the gallery) on the D40 plate tests the fine features; the real orifices are probably smaller than FT-1 allows.
