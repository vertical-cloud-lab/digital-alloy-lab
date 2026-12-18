# MAN marine engine cooling-water manifold (elbow distributor), LPBF bronze re-make by Replique: reconstruction

Cooling-water distributor bolted to a MAN marine engine: water enters through the flange and leaves by a hose spigot; the top R1/2 port takes a plug or sensor. Re-made by LPBF when the cast part went out of stock.

Catalog row `man-truck-bus-replique-bronze-cooling-water-manifold` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), threads and sealing face machined, material CuSn10 bronze (m4p Brz10). **Fidelity B**: main dimensions read off the part's engineering drawing shown in S1 (95, [72], R12/R11.5, Ø40, Ø25, 15 deg, R1/2, 13, 25, 49, Ø45, Ø37); plate thickness, boss sizes and spigot length scaled from S1's photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `man-truck-bus-replique-bronze-cooling-water-manifold.step` and `man-truck-bus-replique-bronze-cooling-water-manifold.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Bronze manifolds a marine engine](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles/articles/Bronze-manifolds-a-marine-engine.html) (Formnext magazine (Mesago), 2023-12-14) | copyrighted, cited only | image 'MAN-Kruemmer-Drawing' (the original part drawing with a CAD render): dimensions read off it; image 'MAN-Kruemmer' (printed manifolds on a table): flange plate, bolt bosses, top boss and spigot proportions; 10 + 10 units, m4p Brz10, SLM |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1's drawing image shows the original part drawing partly covered by a render. Legible: overall flange length 95 and bolt spacing [72] (basic), lobe radii R12 and R11.5, a '60' in the plan view (read as the central diameter), the section with the Ø40 face bore, a 15 deg taper to Ø25, heights 25 and 49, an R1/2 thread 13 long, and the spigot's Ø45 and Ø37. The '25' is read as the spigot axis height and the 15 deg as the cone half-angle (so the cone reaches Ø25 at 28 mm). S1's photo shows the part standing on its flange with raised bosses at the bolt lobes, a machined top boss and the spigot leaving sideways; plate thickness (about 10 mm), boss height (16 mm), top boss (Ø30) and spigot length (70 mm from the axis) are scaled from it against the Ø45 spigot.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fl_len` | 95 mm | S1 drawing (stated: 95) | +-0.5 mm |
| `bolt_pitch` | 72 mm | S1 drawing (basic dimension [72]) | exact |
| `lobe_r` | 11.75 mm | S1 drawing: R12 and R11.5 at the two lobes (mean); consistent with 72 + 2 x 11.75 = 95.5 | +-0.3 mm |
| `fl_center_d` | 60 mm | S1 drawing: '60' in the plan view, read as the flange's central diameter — the plan view's R40 and R10 (blend radii) are not modeled | +-5 mm |
| `plate_t` | 10 mm | S1 photo: flange plate about a fifth of the 49 mm height | +-3 mm |
| `boss_h` | 16 mm | S1 photo: bolt-lobe bosses about 1.6 x the plate | +-4 mm |
| `bolt_hole` | 11 mm | est.: M10 clearance; the drawing's hole is about 0.45 of the lobe width | +-1.5 mm |
| `bore_face` | 40 mm | S1 drawing (stated: Ø40 at the mounting face) | +-0.3 mm |
| `bore` | 25 mm | S1 drawing (stated: Ø25) | +-0.3 mm |
| `taper` | 15 deg | S1 drawing (stated: 15 deg, read as the cone half-angle from Ø40 to Ø25) | +-1 |
| `spigot_z` | 25 mm | S1 drawing: '25' in the section, read as the spigot axis height above the mounting face | +-3 mm |
| `height` | 49 mm | S1 drawing (stated: 49, mounting face to the top of the R1/2 boss) | +-0.5 mm |
| `thread_len` | 13 mm | S1 drawing (stated: 13, the R1/2 boss/thread length) | +-0.5 mm |
| `r12_tap` | 18.6 mm | standard: tap drill of an R1/2 (1/2 in BSPT) female thread; thread not drawn | +-0.3 mm |
| `top_boss_d` | 30 mm | S1 photo: machined top boss about 0.65 of the spigot OD | +-3 mm |
| `spigot_od` | 45 mm | S1 drawing (stated: Ø45) | +-0.3 mm |
| `spigot_id` | 37 mm | S1 drawing (stated: Ø37) | +-0.3 mm |
| `spigot_len` | 70 mm | S1 photo: spigot end about 1.5 spigot diameters from the body axis (perspective) | +-8 mm |

## What the evidence pins down

- two-bolt flange 95 mm long with bolts 72 mm apart, Ø40 face bore tapering at 15 deg to Ø25 (S1 drawing)
- R1/2 port on top with 13 mm thread, 49 mm overall height, Ø45/Ø37 hose spigot (S1 drawing)
- m4p Brz10 bronze, LPBF, 10 + 10 units for MAN marine engines, 2023 (S1)

## Still guessed

- flange plate and boss thickness
- spigot length and exact direction
- bolt hole size
- **Plausible, not from evidence:** flange outline as a Ø60 disc plus a bridge to the bolt lobes (the drawing's R10 blends and R40 arc not modeled)
- **Plausible, not from evidence:** elbow drawn as a ball joining the vertical neck and the horizontal spigot; spigot perpendicular to the bolt line

## Model and FT-1

- Bounding box 100.0 × 95.5 × 49.0 mm, volume 74.5 cm³ (654.4 g in CuSn10 bronze (m4p Brz10) by handbook density; 199.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.306x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.225 (up axis z, height 49.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.306 (up axis z, height 49.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.194 (up axis z, height 49.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole manifold (about 92 x 95 x 49 mm) exceeds T3's 11 mm height; print it at 0.22x whole, or a full-size 11 mm slab through the flange with both bolt lobes (95 x 47 mm) on T3

## Printing it on FT-1

The real part is already an LPBF bronze part about 95 x 92 x 49 mm, so it would fit FT-1's T3 only in plan: its 49 mm height exceeds the 11 mm build height. Print the 95 x 24 mm flange-and-lobe slab (11 mm) at full size to test bolt-hole and sealing-face accuracy, or the whole manifold at about 0.22x on T3 or D40.

## Notes

The drawing's R1/2 is a British taper pipe thread (1/2 in BSPT), drawn here as its tap drill.
