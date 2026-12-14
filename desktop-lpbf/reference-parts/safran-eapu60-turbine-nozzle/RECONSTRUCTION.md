# Safran Power Units eAPU60 turbine nozzle (SLM Hastelloy X, EASA-certified 2017): reconstruction

Turbine nozzle (stator) of the eAPU60, Safran Power Units' 60 kWe 'more electric' auxiliary power unit for the Leonardo AW189 helicopter (S2): it turns and accelerates the combustor gas onto the turbine wheel. The SLM Hastelloy X nozzle replaced an eight-piece Inconel casting assembly with four parts, 35 % lighter, and in 2017 was the first APU major part made by AM to be certified by EASA (S1).

Catalog row `safran-eapu60-turbine-nozzle` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material Hastelloy X. **Fidelity D**: topology and proportions (vane row between bands, center disc and hub, rim lugs, about 34 vanes) read off one perspective press photo (S1, copyrighted); no dimension is published, so the 180 mm rim diameter, the airfoil and all heights are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-eapu60-turbine-nozzle.step`](safran-eapu60-turbine-nozzle.step), [`safran-eapu60-turbine-nozzle.stl`](safran-eapu60-turbine-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Safran gains EASA certification for 3D-printed turbine component](https://www.aerospacetestinginternational.com/news/industry-news/safran-gains-easa-certification-for-3d-printed-turbine-component.html) (Aerospace Testing International, 2017-06-21) | copyrighted, cited only (read through the lab network 2026-12-13) | SLM, Hastelloy X, 4 components instead of 8, 35 % lighter than the Inconel casting, endurance tests at Toulouse; the article photo (3_-3d-part-Safran.jpg) shows the part: vane row, bands, center disc, lugs |
| S2 | [More-electrical APU set to enter service on AW189](https://backend.ainonline.com/aviation-news/business-aviation/2013-10-19/more-electrical-apu-set-enter-service-aw189) (Aviation International News, 2013-10-19) | copyrighted, cited only | the eAPU60 application (Leonardo AW189); up to 60 kWe (via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's only geometry is its photo (perspective, about 45 deg from the axis). Diameters were measured as horizontal
   spans of the ellipses in a 2x zoom (rim 770 px): vane row 0.94, inner band 0.60, hub 0.21, bore 0.16 x D.
2. Vanes counted on the photo: about 20 on the far half and 15 on the near half, taken as 34.
3. Scale is an estimate: 180 mm rim diameter for a 60 kWe-class APU turbine (+-30 %). Heights come from the band
   height in the photo corrected for the view angle (about 0.17 D).
4. Each vane is a circular-arc camber airfoil (axial inflow, 68 deg exit, 20 mm chord, 13 % thickness, 0.6 mm
   trailing edge) drawn with splines and extruded radially between the bands.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rim_dia` | 180 mm | est.: plausible for the nozzle of a 60 kWe-class APU turbine; S1 gives no dimension | +-30 % |
| `vane_tip_r` | 84.6 mm | S1 photo, vane row outer edge 0.94 x the rim diameter | +-3 % of D |
| `vane_hub_r` | 54 mm | S1 photo, inner band 0.60 x the rim diameter | +-3 % of D |
| `hub_r` | 18.9 mm | S1 photo, central hub ring 0.21 x D | +-3 % of D |
| `bore_r` | 14.4 mm | S1 photo, central bore 0.16 x D | +-3 % of D |
| `vane_count` | 34 count | S1 photo, about 20 vanes on the far half and 15 on the near half | +-3 |
| `vane_chord` | 20 mm | est.: solidity about 1.6 at mid span | +-5 |
| `exit_angle` | 68 deg | est.: typical nozzle exit angle; S1 shows strongly turned vanes | +-6 deg |
| `vane_tmax` | 2.6 mm | est.: 13 % of chord | +-1 |
| `vane_te` | 0.6 mm | est.: trailing edge thickness | +-0.2 |
| `band_height` | 28 mm | S1 photo, outer band about 0.17 x D tall (corrected for the view angle) | +-25 % |
| `inner_band_t` | 3.5 mm | est. | +-1.5 |
| `outer_band_t` | 3.5 mm | est. | +-1.5 |
| `flare_r` | 4 mm | S1 photo, the outer band flares to a flange at its lower edge | +-2 |
| `disc_t` | 2 mm | est.: center disc (heat shield, split in two halves in S1's photo) | +-1 |
| `lug_count` | 6 count | S1 photo, lugs at the rim (5 visible) | +-1 |
| `lug_w` | 14 mm | S1 photo, about 0.08 x D | +-30 % |

## What the evidence pins down

- an annular axial nozzle: one row of about 34 thin, strongly turned vanes between an inner band at 0.60 D and the outer band at 0.94 D (S1 photo)
- a center disc over the inner band with a hub ring and bore (0.21 D and 0.16 D)
- rim lugs on the outer band, which flares to a flange at its lower edge
- Hastelloy X by SLM; 4 parts replace 8; 35 % lighter than the cast Inconel nozzle (S1)

## Still guessed

- absolute size
- vane profile, twist and exact count
- cooling (none visible)
- mounting features on the hidden face
- **Plausible, not from evidence:** the 180 mm rim diameter (scale)
- **Plausible, not from evidence:** airfoil section: circular-arc camber turning 68 deg, NACA-like thickness, 20 mm chord, constant along the span
- **Plausible, not from evidence:** band heights and thicknesses, the flange flare
- **Plausible, not from evidence:** lug size and the sixth lug
- **Plausible, not from evidence:** how the four components are split (S1's photo shows split lines across the center disc and the outer band)

## Model and FT-1

- Bounding box 184.4 × 184.4 × 30.3 mm, volume 170.0 cm³ (1397.4 g in Hastelloy X by handbook density; 453.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.255x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.255 (up axis z, height 30.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.193 (up axis z, height 30.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.112 (up axis z, height 30.0 mm)
- Fine features: smallest wall 0.153 mm at 0.255 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a six-vane sector of the vane row cut as an 11 mm axial slice through the throats, on the T3 plate

## Printing it on FT-1

At about 195 mm across the nozzle is far beyond FT-1 (0.2x would leave 0.12 mm trailing edges). Print a six-vane
sector full size as an 11 mm axial slice through the throat region on the T3 plate: it keeps the 0.6 mm trailing
edges (near FT-1's limit), the 2.6 mm thick vanes and both bands. Build with the axis vertical so each vane
grows as a leaning wall; at a 68 deg exit angle the pressure side overhangs, so check the slice orientation.
Hastelloy X is the real alloy; 316L or IN625 are closer stand-ins than AlSi10Mg.
