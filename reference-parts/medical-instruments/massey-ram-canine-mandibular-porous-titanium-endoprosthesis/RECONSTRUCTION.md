# Patient-specific porous Ti-6Al-4V mandibular endoprosthesis (Massey University / RAM, canine, mean large-dog mandible): reconstruction

Restores the continuity of a dog's lower jaw after the tumor-bearing segment is removed: a porous titanium segment that bone can grow into, screwed to the two remaining jaw ends. Part of Massey University's 12-dog series; six cases were mandibular (S1).

Catalog row `massey-ram-canine-mandibular-porous-titanium-endoprosthesis` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V. **Fidelity D**: stated (S1): Ti-6Al-4V by selective laser melting, porous zones, screws into the remaining mandible. No dimension of any implant was found (the full text is paywalled), so the gap length, mandible section, flanges, screws and lattice are all estimated on a mean large-dog mandible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`massey-ram-canine-mandibular-porous-titanium-endoprosthesis.step`](massey-ram-canine-mandibular-porous-titanium-endoprosthesis.step), [`massey-ram-canine-mandibular-porous-titanium-endoprosthesis.stl`](massey-ram-canine-mandibular-porous-titanium-endoprosthesis.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the mandible, radius, or tibia: 12 cases (2013-2016)](https://doi.org/10.2460/javma.251.5.566) (Bray JP et al., J Am Vet Med Assoc 251(5):566-579, 2017) | copyrighted, cited only | abstract only: selective laser melting in Ti-6Al-4V; 6 mandibular cases; screws of appropriate size and length into the remaining mandible; thermoplastic cutting jig |
| S2 | [Custom titanium implants a Kiwi first](https://web.archive.org/web/20241006163842/https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html) (Newshub, 2016-04-09) | copyrighted, cited only | archived copy (2024-10-06; Newshub closed in 2024) read in full: a Doberman's jaw section replaced by a 3D-printed titanium implant made in New Zealand (no dimensions); quotes: one of only eight animals (six dogs, two cats) / selective laser melting instrument |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the process and material; nothing in S1 or S2 gives a dimension. The segment length (60 mm) is the
   catalog's estimate for a segmental mandibulectomy in a large dog; the 26 x 13 mm section is a mean large-dog
   mandibular body.
2. The segment is a rounded-rectangle bar with a 1 mm dense skin, solid 6 mm collars at the cuts, and a porous core
   made by three orthogonal channel arrays (2.4 mm pitch, 1.4 mm pores) in single compound cuts.
3. A 2 mm lateral flange with three 2.9 mm holes (for 2.7 mm screws) continues each end onto the remaining jaw.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `gap` | 60 mm | est.: segmental mandibulectomy length in a large dog (catalog row: 60 mm, not stated) | +-50 % |
| `body_h` | 26 mm | est.: dorso-ventral height of a large-dog (Doberman) mandibular body, mean of typical values | +-20 % |
| `body_w` | 13 mm | est.: medio-lateral width of the mandibular body | +-20 % |
| `collar` | 6 mm | est.: solid collar at each end of the porous segment, where it meets cut bone | +-2 mm |
| `flange_len` | 22 mm | est.: plate flange length along the remaining mandible, three screws | +-5 mm |
| `flange_t` | 2 mm | est.: flange thickness, a 2.7 mm-class plate | +-0.5 mm |
| `flange_w` | 9 mm | est.: flange width | +-2 mm |
| `screw_hole` | 2.9 mm | est.: 2.7 mm cortical screw clearance (S1 states only 'screws of appropriate size') | +-0.3 mm |
| `screw_pitch` | 7 mm | est.: hole pitch on the flange | +-1 mm |
| `cell` | 2.4 mm | est.: representative lattice pitch (the real honeycomb cell size is not published) | +-1 mm |
| `pore` | 1.4 mm | est.: pore width of the representative lattice | +-0.5 mm |
| `skin` | 1 mm | est.: dense outer skin over the porous core | +-0.5 mm |

## What the evidence pins down

- material, process, porous zones and screw fixation to the remaining mandible (S1)

## Still guessed

- every dimension: gap length, mandible size, flange and screw size, lattice cell
- **Plausible, not from evidence:** a straight segment; real implants follow each dog's own curved mandible from CT
- **Plausible, not from evidence:** a representative cubic channel lattice (2.4 mm pitch, 1.4 mm pores) in a 1 mm dense skin, standing in for the honeycomb zones
- **Plausible, not from evidence:** one lateral flange with three screw holes at each end

## Model and FT-1

- Bounding box 92.0 × 14.8 × 26.0 mm, volume 13.2 cm³ (58.3 g in Ti-6Al-4V by handbook density; 35.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.743x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.743 (up axis y, height 14.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.389 (up axis z, height 26.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.226 (up axis z, height 26.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 30 mm length of the porous segment with one flange, at full size

## Printing it on FT-1

The whole implant is about 92 x 15 x 26 mm: it does not fit the 11 mm-tall T3 plate at full size (print it at
0.74x, or print the central 30 mm of the porous segment and one flange on the D40 plate). The 1.0 mm skin is well above the 0.40 mm
line; the 1.4 mm pores are open to depowdering. Ti-6Al-4V is the real material.
