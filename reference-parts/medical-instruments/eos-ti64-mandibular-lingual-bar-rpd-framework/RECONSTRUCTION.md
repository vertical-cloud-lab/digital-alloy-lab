# DMLS Ti-6Al-4V mandibular lingual-bar removable partial denture framework (EOS EOSINT M280; trueness study): reconstruction

The metal skeleton of a removable partial denture: the lingual bar joins both sides of the lower arch, rests and clasps hold it on the remaining teeth, and the grids carry the acrylic saddles and denture teeth. S1 scanned DMLS titanium frameworks against the CAD to compare them with CoCr, polymer and cast frameworks (Ti DMLS mean deviation 42.3 um).

Catalog row `eos-ti64-mandibular-lingual-bar-rpd-framework` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material Ti-6Al-4V ELI. **Fidelity D**: S1 names the framework's parts (lingual bar, Bonwill clasp, I-bar, circumferential clasp, rests, retention grids) and the build (EOSINT M280, 60 um layers) but states no dimension. The arch, bar section, rests, clasps and grids are typical values on a mean-size mandible, all estimated. S1's Fig. 1 could not be scaled. Drawn as a Kennedy class I design with the bar, a rest, a minor connector and a circumferential clasp on each second premolar, and a grid over each ridge; the Bonwill and I-bar clasps are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`eos-ti64-mandibular-lingual-bar-rpd-framework.step`](eos-ti64-mandibular-lingual-bar-rpd-framework.step), [`eos-ti64-mandibular-lingual-bar-rpd-framework.stl`](eos-ti64-mandibular-lingual-bar-rpd-framework.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Evaluation of trueness and precision of removable partial denture metal frameworks manufactured with digital technology and different materials (J Adv Prosthodont 15(2):55-62)](https://doi.org/10.4047/jap.2023.15.2.55) (Ciocca L, Maltauro M, Pierantozzi E, Breschi L, Montanari A, Anderlucci L, Meneghello R, 2023) | CC BY-NC 4.0 (cited only; no figure reproduced) | Methods: a lingual bar major connector with a Bonwill double clasp, I-bar, circumferential clasp, occlusal rests and retention grids; Ti-6Al-4V grade 23 on an EOSINT M280 (340 W, 1200 mm/s, 60 um layers). Fig. 1 shows the framework with eight scan areas. No framework dimensions are stated |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (mean tooth sizes, via _lib/dental.py)](https://www.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-1-4557-2848-1) (Nelson SJ, 2015) | copyrighted, cited only | mean mandibular tooth widths used to place the second premolars on the arch |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 names the parts of the framework but gives no dimensions, so the arch is a mean mandible from the tooth-size
   table (56 x 38 mm, rounded front) and each part takes a typical size.
2. The lingual bar is a 4.5 x 2.2 mm half-pear section swept along the arch 6.2 mm inside the tooth centers from one
   second premolar to the other.
3. On each second premolar: a 2.6 x 3.4 x 1.1 mm occlusal rest, a 1.8 mm minor connector down the lingual surface and
   a post to the bar, and a tapered circumferential clasp arm (1.4 to 0.8 mm) around the buccal surface.
4. Over each edentulous ridge (first and second molar), a 6.5 mm wide grid of 1.3 x 0.9 mm struts linked to the
   minor connector.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arch_width` | 56 mm | est.: mean mandibular arch width across the second molars, 55-60 mm (S2 tooth sizes) | +-4 mm |
| `arch_depth` | 38 mm | est.: mean arch depth, incisors to the molar line | +-4 mm |
| `arch_exp` | 2.6  | est.: arch curve exponent, rounder than a parabola | +-0.4 |
| `bar_h` | 4.5 mm | est.: lingual-bar height, typically 4-5 mm (catalog note; not stated in S1) | +-0.7 mm |
| `bar_t` | 2.2 mm | est.: lingual-bar half-pear thickness at its base, typically 2 mm | +-0.4 mm |
| `bar_inset` | 6.2 mm | est.: bar line 6.2 mm lingual to the tooth-center arch (about 1 mm clear of the teeth) | +-1 mm |
| `bar_z` | -7.6 mm | est.: bar top about 3 mm below the gingival margin (tooth height 8 mm) | +-1 mm |
| `rest_w` | 2.6 mm | est.: occlusal rest, mesiodistal | +-0.5 mm |
| `rest_l` | 3.4 mm | est.: occlusal rest, buccolingual | +-0.5 mm |
| `rest_t` | 1.1 mm | est.: occlusal rest thickness | +-0.2 mm |
| `minor_w` | 1.8 mm | est.: minor connector diameter (round) | +-0.3 mm |
| `clasp_w0` | 1.4 mm | est.: circumferential clasp arm diameter at the shoulder | +-0.2 mm |
| `clasp_w1` | 0.8 mm | est.: clasp arm diameter at the retentive tip | +-0.2 mm |
| `mesh_w` | 6.5 mm | est.: retention grid width over the ridge | +-1 mm |
| `mesh_bar` | 1.3 mm | est.: grid strut width | +-0.2 mm |
| `mesh_t` | 0.9 mm | est.: grid strut thickness | +-0.2 mm |
| `mesh_pitch` | 3.2 mm | est.: grid rung spacing | +-0.5 mm |

## What the evidence pins down

- a lingual bar major connector with rests, clasps and retention grids on a mandibular framework (S1)
- Ti-6Al-4V grade 23, EOSINT M280, 340 W, 1200 mm/s, 60 um layers (S1)

## Still guessed

- every dimension, the arch size and the abutment teeth
- the real clasp mix and saddle layout
- build orientation and supports (not stated)
- **Plausible, not from evidence:** Kennedy class I layout (bilateral free-end saddles), second premolar abutments only
- **Plausible, not from evidence:** 4.5 x 2.2 mm half-pear lingual bar
- **Plausible, not from evidence:** the clasps, rests and retention grids and their sizes
- **Plausible, not from evidence:** the omitted Bonwill double clasp and I-bar of S1's framework

## Model and FT-1

- Bounding box 65.1 × 35.8 × 15.3 mm, volume 0.7 cm³ (3.1 g in Ti-6Al-4V ELI by handbook density; 1.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.719x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.719 (up axis z, height 15.3 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.545 (up axis z, height 15.3 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.319 (up axis y, height 35.76 mm)
- Fine features: none flagged
- Full-size section that fits: one distal half (rest, minor connector, clasp and grid) at full size on the T3 plate, or the whole framework at 0.72x

## Printing it on FT-1

The framework is 65 x 36 x 15 mm, taller than the T3 plate's 11 mm, so print the whole thing at 0.72x on T3, or one
distal half (rest, clasp, grid and the bar stub) at full size. The clasp tips (0.8 mm) and 0.9 mm grid struts are above
FT-1's 0.40 mm line. Dental labs print RPD frameworks tilted about 45 deg; Ti-6Al-4V is the real alloy, with 316L or
17-4PH as FT-1's stand-ins.
