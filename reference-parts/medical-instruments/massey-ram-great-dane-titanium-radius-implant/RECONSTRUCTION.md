# Patient-specific porous titanium radius endoprosthesis (Massey / RAM, Great Dane; 350 mm): reconstruction

Bridges the gap left when 60-70 % of a Great Dane's radius is removed for bone cancer and carries the dog's weight; porous zones let bone grow into it (S1, S2).

Catalog row `massey-ram-great-dane-titanium-radius-implant` in [`../catalog.md`](../catalog.md). Process LPBF (SLM), material Ti-6Al-4V. **Fidelity D**: stated: about 350 mm long, about 300 g, porous honeycomb zones, SLM titanium (S2, S4). Section, plate, screws and lattice are estimated; a photo exists but was not scaled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`massey-ram-great-dane-titanium-radius-implant.step`](massey-ram-great-dane-titanium-radius-implant.step), [`massey-ram-great-dane-titanium-radius-implant.stl`](massey-ram-great-dane-titanium-radius-implant.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing gives the dog a bone implant](https://www.rnz.co.nz/news/national/315090/3d-printing-gives-the-dog-a-bone-implant) (RNZ, 2016-10-07) | copyrighted | text, photo; quotes: about 60 to 70 percent of the dog's radius bone had to be removed / just over three weeks |
| S2 | [Great Dane gets 3D printed leg (3DPrint.com)](https://3dprint.com/151769/great-dane-3d-printed-leg/) (3DPrint.com, 2016-10) | copyrighted | text, implant photo; quotes: It was about 350mm long / weighed about 300 grams |
| S3 | [Custom titanium implants a Kiwi first (search snippet)](https://www.newshub.co.nz/home/new-zealand/2016/04/custom-titanium-implants-a-kiwi-first.html) (Newshub, 2016-04) | copyrighted | search snippet; quotes: selective laser melting instrument |
| S4 | [Clinical outcomes of patient-specific porous titanium endoprostheses in dogs with tumors of the mandible, radius, or tibia: 12 cases (2013-2016)](https://doi.org/10.2460/javma.251.5.566) (J Am Vet Med Assoc 251(5):566-579 (Bray JP et al.); abstract read via Europe PMC, 2017) | copyrighted | abstract (figures not read); quotes: printed by means of selective laser melting in titanium-6 aluminum-4 vanadium alloy / 6 dogs with mandibular tumors, 5 with tumors of the distal aspect of the radius, and 1 with a tumor in the distal aspect of the tibia / major complications resulted in revision of the implant or amputation of the limb in 5 dogs / at least 3 of these complications were considered a consequence of faulty implant design or manufacturing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 gives length (about 350 mm) and mass (about 300 g); everything else is estimated.
2. A 12 mm stem (45 mm), a 22 x 17 mm rounded shaft and a 80 x 20 x 4 mm distal plate with five 3.6 mm holes make up the
   350 mm length.
3. Two 70 mm lengths of the shaft are cut with three orthogonal channel arrays (4.5 mm pitch, 2.6 mm pores) inside a
   1.5 mm skin; the rest of the shaft is solid.
4. The CAD volume is 59.3 cm3, about 263 g in Ti-6Al-4V (4.43 g/cm3), within 12 % of the stated 300 g.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 350 mm | S2 (stated): about 350 mm long | +-5 % |
| `mass` | 300 g | S2 (stated): about 300 g (a check, not drawn to) | +-10 % |
| `stem_len` | 45 mm | est.: proximal stem into the remaining radius | +-15 mm |
| `stem_d` | 12 mm | est.: stem diameter for a Great Dane radius canal | +-3 mm |
| `plate_len` | 80 mm | est.: distal plate over the carpus/metacarpus | +-25 mm |
| `plate_w` | 20 mm | est.: distal plate width | +-4 mm |
| `plate_t` | 4 mm | est.: distal plate thickness | +-1 mm |
| `n_holes` | 5 count | est.: distal screw holes | +-2 |
| `hole_d` | 3.6 mm | est.: clearance for 3.5 mm screws | +-0.3 mm |
| `shaft_w` | 22 mm | est.: medio-lateral width of a giant-breed radius shaft | +-4 mm |
| `shaft_h` | 17 mm | est.: cranio-caudal depth | +-3 mm |
| `skin` | 1.5 mm | est.: dense outer skin over the lattice | +-0.5 mm |
| `cell` | 4.5 mm | est.: representative lattice pitch (real honeycomb cell not published) | +-2 mm |
| `pore` | 2.6 mm | est.: representative pore width | +-1 mm |

## What the evidence pins down

- overall length 350 mm; mass about 300 g (S2); porous zones; SLM titanium

## Still guessed

- shaft section
- plate and stem
- lattice pitch and zone position
- screw count and size
- **Plausible, not from evidence:** a straight rounded-rectangle shaft; the real implant is shaped to the dog's radius from CT
- **Plausible, not from evidence:** two 70 mm cubic channel-lattice zones (4.5 mm pitch, 2.6 mm pores) standing in for the honeycomb
- **Plausible, not from evidence:** a round proximal stem and a flat distal plate with five holes

## Model and FT-1

- Bounding box 350.0 × 22.0 × 18.0 mm, volume 59.3 cm³ (262.8 g in Ti-6Al-4V by handbook density; 158.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.33x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.33 (up axis y, height 22.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0594 (up axis z, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 70 mm lattice zone of the shaft at full size

## Printing it on FT-1

At 350 mm the implant does not fit FT-1 (print a 100 mm lattice zone with a piece of the shaft on the T3 plate, full
size, lying on its side). The 1.5 mm skin and 2.6 mm pores are above the 0.40 and 0.8 mm lines.
