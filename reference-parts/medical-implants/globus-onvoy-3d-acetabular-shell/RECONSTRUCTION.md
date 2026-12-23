# Globus Medical ONVOY 3D acetabular shell 1235.0454S, 54 mm, cluster hole (AM titanium alloy, K243456): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous surface and optional screws through the cluster holes, and carries the polyethylene or dual mobility liner that the femoral head articulates in.

Catalog row `globus-onvoy-3d-acetabular-shell` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM per ASTM F3001; the summary names no machine), material Ti-6Al-4V ELI. **Fidelity B**: the outer diameter of the modeled size (54 mm) is stated in its GUDID record (S2); the wall, the hole cluster, the liner seat and the porous structure are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `globus-onvoy-3d-acetabular-shell.step`, `globus-onvoy-3d-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [ONVOY Acetabular System 510(k) summary (K243456)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243456.pdf) (US FDA, 2025-06-06) | US-gov public record | additively manufactured from titanium alloy powder per ASTM F3001; cluster-hole design; takes polyethylene and CoCr dual mobility liners |
| S2 | [FDA GUDID device record 1235.0454S, ONVOY 3D Acetabular Shell, Cluster Hole, 54mm (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22ONVOY%22+AND+device_description:shell&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 54 mm outer diameter of 1235.0454S (series 42-74 mm) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Hemispherical shell at the 54 mm OD stated for 1235.0454S (S2) with an estimated 5 mm wall (medlib.acetabular_shell), an apical hole, a liner taper band with 12 scallops, and three radial screw holes clustered in one quadrant (one at 24 deg from the pole, two at 46 deg, 26 deg either side); the build checks that the holes keep at least 1.5 mm of metal between them.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S2 GUDID 1235.0454S (stated: ONVOY 3D Acetabular Shell, Cluster Hole, 54mm) | exact |
| `wall` | 5 mm | est.: comparable additive shells measure 5-6.4 mm overall (Trident II 4.96 mm, Delta TT 5.97 mm) | +-1 |
| `n_holes` | 3 count | est.: a cluster of three screw holes in the dome (S1 says cluster-hole; count not stated) | +-1 |
| `hole_polar_top` | 24 deg | est.: the cluster's upper hole, near the pole; layout not published | +-8 |
| `hole_polar_low` | 46 deg | est.: the cluster's two lower holes, flanking the upper one | +-8 |
| `hole_az_spread` | 26 deg | est.: azimuth of each lower hole either side of the cluster's center line | +-8 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: apical threaded hole for the inserter, typical of the cup family | +-1.5 |
| `rim_band` | 5 mm | est.: liner taper seat at the rim (S1 names polyethylene and CoCr dual mobility liners) | +-2 |
| `rim_taper` | 9 deg | est.: liner taper half-angle | +-3 |
| `n_scallops` | 12 count | est.: anti-rotation scallops for the polyethylene liner | +-4 |

## What the evidence pins down

- OD 54 mm (S2 GUDID 1235.0454S)
- additive titanium alloy per ASTM F3001 (S1)
- cluster-hole design (S1)

## Still guessed

- wall and porous-layer thickness
- hole count and positions within the cluster
- apical hole, liner taper and scallops
- **Plausible, not from evidence:** 5 mm wall
- **Plausible, not from evidence:** three screw holes clustered in one quadrant of the dome, at least 3.1 mm of metal between neighbors at the inner surface
- **Plausible, not from evidence:** an apical inserter hole
- **Plausible, not from evidence:** liner taper band and anti-rotation scallops
- **Plausible, not from evidence:** porous outer structure drawn solid in the envelope

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.8 cm³ (78.9 g in Ti-6Al-4V ELI by handbook density; 47.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.7 mm circle, 14.8 mm tall, fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.55x, on D40 (39.8 mm, 15 mm tall). Print the full-size polar cap in `print/` (`pole-cap-36mm.stl`) on D40: it carries the apical hole, the upper hole of the screw cluster and parts of the two lower ones, and shows the dome's curvature at the stated 54 mm size; the porous structure is not published, so no lattice coupon is given.

## Regulatory route

- Regulator: FDA 510(k) K243456 (2025-06)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
