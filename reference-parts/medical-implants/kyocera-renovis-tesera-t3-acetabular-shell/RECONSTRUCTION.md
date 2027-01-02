# Kyocera (Renovis) Tesera T3 acetabular shell, 54 mm cluster-hole (EBM Ti-6Al-4V ELI): reconstruction

The cementless acetabular component of a total hip: it is pressed into the reamed acetabulum, held by bone ingrowth into its porous outer layer and optional screws, and carries the snap-locked polyethylene liner the femoral head turns in.

Catalog row `kyocera-renovis-tesera-t3-acetabular-shell` in [`../catalog.md`](../catalog.md). Process EBM (shell and porous structure built together), material Ti-6Al-4V ELI. **Fidelity B**: the 54 mm outer diameter is a stated catalog size (S3, S4), which fixes the hemispherical envelope; the wall, porous layer, holes and liner lock are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kyocera-renovis-tesera-t3-acetabular-shell.step`, `kyocera-renovis-tesera-t3-acetabular-shell.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K132312, Renovis Tesera Trabecular Technology (T3) Acetabular Shell System](https://www.accessdata.fda.gov/cdrh_docs/pdf13/K132312.pdf) (US FDA (510(k) summary), 2014-04-11) | US-gov public record | EBM Ti-6Al-4V ELI (F3001), shell and porous structure built together and thicker than the A400's; no-hole and cluster-hole shells 44-66 mm; snap-lock liners |
| S2 | [510(k) summary K201660, KMTI Hip Replacement System, Tesera Trabecular Technologies (T3) Acetabular Shell System](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K201660.pdf) (US FDA (510(k) summary), 2020-07-16) | US-gov public record | Kyocera clearance pairing the shell with the Initia stem (context) |
| S3 | [GUDID records for Initia T3 (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=device_description:"Initia+T3"+AND+device_description:"Shell"&limit=100) (US FDA / NLM GUDID, 2026-12) | US-gov public record | Initia T3 hemispherical shells, no-hole, cluster-hole and multi-hole, 40-66 mm in 2 mm steps |
| S4 | [GUDID record: T3 Acetabular Hemispherical Shell, Cluster Hole, 54mm (Tesera; also listed as Initia T3)](https://api.fda.gov/device/udi.json?search=company_name:%22Kyocera%22+AND+device_description:%22Cluster%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 54 mm cluster-hole shell as a catalog size; the record lists no other dimension |
| S4 | [GUDID record: T3 Acetabular Hemispherical Shell, Cluster Hole, 54mm (Tesera; also listed as Initia T3)](https://api.fda.gov/device/udi.json?search=company_name:%22Kyocera%22+AND+device_description:%22Cluster%22) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | the 54 mm cluster-hole shell as a catalog size; the record lists no other dimension |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

medlib.acetabular_shell from the stated 54 mm OD and an estimated 5 mm wall, with the apical hole, a tapered seat band and scallops; a snap-lock groove cut as a thin disk just below the band; three radial cluster holes, spaced so neighbors keep at least 1.5 mm of metal at the inner surface (the build checks it).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 54 mm | S4 (stated: 54 mm cluster-hole shell), inside S1's 44-66 mm range | +-0.1 |
| `wall` | 5 mm | est.: overall wall; S1 says the dense substrate and the porous layer are both thicker than the A400's | +-1 |
| `porous_layer` | 1.5 mm | est.: porous layer depth (recorded only; drawn solid) | +-0.5 |
| `n_holes` | 3 count | est.: a cluster of three screw holes, typical of cluster-hole shells (S1 names the configuration, not the count) | +-1 |
| `hole_d` | 6.9 mm | est.: clearance for 6.5 mm bone screws | +-0.3 |
| `apex_hole_d` | 6 mm | est.: threaded apical hole for the impactor | +-1.5 |
| `rim_band` | 4.5 mm | est.: liner seat band at the rim | +-2 |
| `rim_taper` | 9 deg | est.: seat taper half-angle | +-3 |
| `groove_depth` | 0.8 mm | est.: radial depth of the snap-lock groove for the liner (S1 states a snap lock, not its form) | +-0.4 |
| `groove_h` | 1.5 mm | est.: groove height | +-0.5 |
| `n_scallops` | 8 count | est.: anti-rotation scallops for the liner | +-4 |

## What the evidence pins down

- 54 mm outer diameter (S4)
- cluster-hole configuration (S1, S4)
- EBM Ti-6Al-4V ELI, shell and porous layer built together (S1)

## Still guessed

- wall and porous-layer thickness
- hole count and positions
- the liner lock geometry
- lattice pore size and porosity
- **Plausible, not from evidence:** 5 mm wall with a 1.5 mm porous layer (drawn solid)
- **Plausible, not from evidence:** three cluster holes, at least 6.5 mm of metal between them at the inner surface
- **Plausible, not from evidence:** apical hole
- **Plausible, not from evidence:** liner seat band, snap-lock groove and eight scallops

## Model and FT-1

- Bounding box 54.0 × 54.0 × 26.8 mm, volume 17.6 cm³ (77.9 g in Ti-6Al-4V ELI by handbook density; 47.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.559x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.41 (up axis z, height 26.83 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.559 (up axis z, height 26.83 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.385 (up axis z, height 26.83 mm)
- Fine features: none flagged
- Full-size section that fits: the polar cap inside a 35.8 mm circle (about 14 mm tall, with the apical hole and parts of the cluster holes) fits D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.55x, on D40 (39.8 mm, 15 mm tall). Worth printing at full size: the polar cap with the apical hole and the cluster holes, cut flat and laid rim side down.

## Regulatory route

- Regulator: FDA 510(k) K132312 (2014-04-11); K200328 (2020-03-11); K201660 (2020-07-16)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/pole-cap-36mm.stl` ([preview](print/pole-cap-36mm.png)) | 35.7 x 35.7 x 14 | D40 | the polar cap at full size, inside a 35.7 mm circle and 14.9 mm tall: the dome's porous outer layer on the dense wall, the apical hole and the edges of the nearest screw holes |
