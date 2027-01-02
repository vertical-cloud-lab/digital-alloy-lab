# 4WEB SI Joint Truss System screw, printed truss shell, 12 x 50 mm (sizes read from catalog numbers; Ti6Al4V, K252834): reconstruction

Driven across the sacroiliac joint from the side or the back of the pelvis to compress and hold the joint while it fuses; bone grows through its truss windows, and its finer head thread pulls the ilium against the sacrum.

Catalog row `4web-medical-si-joint-truss-system-sjts` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; process not named), material Ti-6Al-4V. **Fidelity D**: no size is stated in a public source; diameter and length are read from a GUDID catalog number (S5) and the rest is scaled from the maker's rendering (S2) or estimated

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `4web-medical-si-joint-truss-system-sjts.step`, `4web-medical-si-joint-truss-system-sjts.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K252834, Sacroiliac Joint Truss System (SJTS)](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K252834.pdf) (US FDA (510(k) summary), 2026-01-28) | US-gov public record | cannulated, fenestrated Ti6Al4V screws; fully threaded design with compression threads on the proximal head; three diameters |
| S2 | [SI Joint Truss System product page](https://4webmedical.com/product/si-joint-truss-system) (4WEB Medical, 2026) | copyrighted, cited only | 3D printed shell with titanium core; dual pitch threads; truss fenestrations; self-harvesting; the rendering the proportions are scaled from |
| S3 | [4WEB Medical Receives 510(k) Clearance to Market its New SI Joint Truss System](https://www.prnewswire.com/news-releases/4web-medical-receives-510k-clearance-to-market-its-new-si-joint-truss-system-302697510.html) (4WEB Medical (PR Newswire), 2026-02-25) | copyrighted, cited only | two designs, three diameters each; 4WEB's 3D printing history |
| S4 | [openFDA 510(k) record K252834](https://api.fda.gov/device/510k.json?search=k_number:K252834) (US FDA (openFDA), 2026-12-18) | US-gov public record | decision date 2026-01-28, applicant 4Web Medical, product code OUR, traditional 510(k) |
| S5 | [GUDID records, 4WEB Medical SJTS screws (21 records, product code OUR)](https://api.fda.gov/device/udi.json?search=version_or_model_number:SJTS*&limit=100) (US FDA (GUDID, via openFDA), 2026-12) | US-gov public record | catalog number SJTS-S-1250-SP (read as 12 x 50 mm, est.) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A revolved profile (bore, shell, ring fins at two pitches, tapered tip) with triangular truss windows cut through the shell wall in each bay, three tip flutes and a drive slot.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `major_d` | 12 mm | est.: read from GUDID catalog number SJTS-S-1250-SP (S5; the record states no size) | +-1 |
| `length` | 50 mm | est.: read from GUDID catalog number SJTS-S-1250-SP (S5; the record states no size) | +-5 |
| `shell_od` | 10 mm | est.: thread fins about 1 mm high on the shell (S2 rendering) | +-1 |
| `bore_d` | 6 mm | est.: bore for the titanium core, about 0.6 of the shell OD in S2's rendering | +-1 |
| `pitch` | 5 mm | est.: fin spacing in S2's rendering, about 0.4 of the diameter | +-1.5 |
| `head_pitch` | 2.5 mm | est.: finer compression thread on the head (S1 and S2 state compression threads / dual pitch; value not stated) | +-1 |
| `head_len` | 10 mm | est.: proximal head thread length | +-3 |
| `tip_len` | 6 mm | est.: tapered self-harvesting tip | +-2 |
| `fin_base` | 1.4 mm | est.: thread fin width at the root | +-0.4 |
| `n_around` | 6 count | est.: truss units around the circumference (S2 rendering shows about three per visible side) | +-2 |
| `window_scale` | 0.68 ratio | est.: window size as a fraction of its truss triangle, leaving struts about 1 mm wide | +-0.1 |
| `slot_w` | 2.5 mm | est.: drive slot width | +-1 |
| `slot_d` | 3 mm | est.: drive slot depth | +-1 |
| `flute_w` | 1.5 mm | est.: self-harvesting flute width (S2 names the feature) | +-0.5 |

## What the evidence pins down

- three diameters and a range of lengths exist (S1, S3)
- cannulated and fenestrated Ti6Al4V (S1)
- printed shell with titanium core, dual pitch threads, truss fenestrations (S2)

## Still guessed

- diameter and length (catalog-number reading)
- shell, bore and fin sizes
- truss window layout
- thread pitches
- tip and drive geometry
- how the core is joined to the shell
- **Plausible, not from evidence:** a printed truss shell with triangulated windows between thread bands (S2 rendering)
- **Plausible, not from evidence:** ring fins standing in for the helical shaft thread and a finer-pitch head thread (the stated dual pitch)
- **Plausible, not from evidence:** a tapered tip with three self-harvesting flutes
- **Plausible, not from evidence:** a slotted drive end
- **Plausible, not from evidence:** the titanium core (S2) is a separate part and is not modeled; its bore is left open

## Model and FT-1

- Bounding box 12.0 × 12.0 × 50.0 mm, volume 2.2 cm³ (9.9 g in Ti-6Al-4V by handbook density; 6.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.917x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.917 (up axis y, height 12.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.706 (up axis x, height 12.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.41 (up axis x, height 12.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 30 mm long piece through the truss section (about 30 x 12 x 12 mm) lies on D40 at full size

## Printing it on FT-1

The whole part does not fit FT-1 at full size; the largest scale that fits is 0.91x, on T3 (112 x 51 mm, 11 mm tall). A full-size piece of the truss section, laid on its side, shows whether the triangular windows and 1 mm struts print open; the thin fins are the other feature to check.

## Regulatory route

- Regulator: FDA 510(k) K252834 (2026-01-28)

## FT-1 pieces cut from this model

Cut by [`../make_print_sections.py`](../make_print_sections.py); the STL and STEP files are in the release zip, and each piece's `.json` beside its preview records the fit.

| Piece | Size (mm) | Bed | What it tests |
|---|---|---|---|
| `print/end-15mm.stl` ([preview](print/end-15mm.png)) | 12 x 12 x 14.8 | D40 | the lowest 14.9 mm of the implant at full size, printed standing on its cut face: the truss windows, thread fins and the end of the shell |
