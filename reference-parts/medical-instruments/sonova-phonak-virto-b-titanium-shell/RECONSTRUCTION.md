# Sonova Phonak Virto B-Titanium custom hearing-aid shell (LPBF titanium, 0.2 mm wall; mean-size IIC/CIC-like shell, patient-specific in reality): reconstruction

The patient-specific housing of an in-the-canal hearing aid: it holds the receiver, circuit and battery deep in the ear canal. The thin titanium wall frees interior space so the aid can be smaller than an acrylic one (S1).

Catalog row `sonova-phonak-virto-b-titanium-shell` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V ELI. **Fidelity D**: Only the 0.2 mm wall is stated (S1; acrylic 0.4 mm). The shell is made from each patient's ear impression, so there is no single geometry. The outline (18 mm long, 9 x 7 mm at the faceplate, tapering to 5.5 x 4.6 mm, with a 2.5 mm bend) is a typical-size estimate. The alloy is not stated (S1 says medical-grade titanium); Ti-6Al-4V ELI is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sonova-phonak-virto-b-titanium-shell.step`](sonova-phonak-virto-b-titanium-shell.step), [`sonova-phonak-virto-b-titanium-shell.stl`](sonova-phonak-virto-b-titanium-shell.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [What are the benefits of using titanium in hearing aids? (Ask the Experts)](https://www.audiologyonline.com/ask-the-experts/what-benefits-using-titanium-in-21277) (AudiologyOnline, answered by a Phonak educational trainer, 2017-09-19) | copyrighted, cited only | titanium shell wall 0.2 mm vs 0.4 mm for acrylic; 26 % smaller than the Virto V-Nano; 30 % more interior space; faceplate saves 1.2 mm of height |
| S2 | [Phonak launches titanium additively manufactured hearing aid](https://www.metal-am.com/phonak-launches-titanium-additively-manufactured-hearing-aid/) (Metal AM magazine, 2017) | copyrighted, cited only | titanium shell produced by selective laser melting; read on 2026-12-18 in the Wayback copy of 2025-10-05 (the live page returns 403) |
| S3 | [21 CFR 874.3300 Air-conduction hearing aid](https://www.ecfr.gov/current/title-21/section-874.3300) (eCFR / US FDA, 2022) | US-gov public domain | classification (Class I) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states only the wall: 0.2 mm titanium (acrylic: 0.4 mm).
2. A typical in-the-canal shell outline is lofted through four ellipses (faceplate 9 x 7 mm, mid-canal 8 x 6.4 mm, tip
   5.5 x 4.6 mm, 18 mm long, bent 2.5 mm sideways); the inside is the same loft inset by 0.2 mm, open at the faceplate.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wall` | 0.2 mm | S1 (stated): the titanium shell is 0.2 mm thick (acrylic 0.4 mm) | +-0.05 mm |
| `length` | 18 mm | est.: faceplate to canal tip of an ITC/CIC-size shell, from typical custom hearing aids | +-25 % |
| `face_a` | 9 mm | est.: faceplate opening 9 mm wide (outer), about the width of a size-10 battery plus walls | +-20 % |
| `face_b` | 7 mm | est.: faceplate opening 7 mm tall (outer) | +-20 % |
| `mid_a` | 8 mm | est.: mid-canal section 8 x 6.4 mm (outer) | +-20 % |
| `mid_b` | 6.4 mm | est.: mid-canal section 8 x 6.4 mm (outer) | +-20 % |
| `tip_a` | 5.5 mm | est.: canal-tip section 5.5 x 4.6 mm (outer) | +-20 % |
| `tip_b` | 4.6 mm | est.: canal-tip section 5.5 x 4.6 mm (outer) | +-20 % |
| `bend` | 2.5 mm | est.: the canal axis bends 2.5 mm sideways over its length, as ear canals do | +-100 % |

## What the evidence pins down

- wall thickness 0.2 mm in titanium, made by selective laser melting; launched 2017 (S1, S2)

## Still guessed

- every outer dimension
- the faceplate, vents and ports
- the alloy
- **Plausible, not from evidence:** the whole outer shape: lofted ellipses of typical size with a gentle bend, not a scanned canal
- **Plausible, not from evidence:** the open faceplate end with no faceplate rim, vent, receiver port or microphone ports
- **Plausible, not from evidence:** a closed, flat canal tip (real shells have an acoustic port)
- **Plausible, not from evidence:** Ti-6Al-4V ELI as the alloy

## Model and FT-1

- Bounding box 9.7 × 7.0 × 18.0 mm, volume 0.1 cm³ (0.3 g in Ti-6Al-4V ELI by handbook density; 0.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.57 (up axis y, height 7.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.75 (up axis y, height 7.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.1 (up axis x, height 9.75 mm)
- Fine features: smallest wall 0.2 mm full size: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole shell at full size (18 x 9 x 7 mm, printed lying on its side on the D25 or D40 plate)

## Printing it on FT-1

The shell is 18 x 9 x 7 mm and prints lying on its side on any FT-1 plate. Its 0.2 mm wall is right at FT-1's
'below resolution' line (0.20 mm, est.), so a print is a stress test; print a 0.4 mm wall version first (the acrylic
equivalent in S1). The cavity must be emptied of powder through the open faceplate end.
