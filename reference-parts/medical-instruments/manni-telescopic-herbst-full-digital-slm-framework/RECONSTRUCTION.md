# Full-digital Manni Telescopic Herbst: laser-melted upper molar-band / transpalatal-arch frame and lower premolar-band substructure (Boggio et al. 2025): reconstruction

A fixed functional (Herbst-type) appliance for Class II malocclusion: telescoping hinges welded to upper molar bands and a lower premolar frame push the mandible forward, while a full-coverage lower splint limits incisor proclination. S1 prints both metal frameworks by laser melting from intraoral scans.

Catalog row `manni-telescopic-herbst-full-digital-slm-framework` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity D**: S1 states the band shell (0.5 mm), the cement offset (0.05 mm), the transpalatal arch (1.5 mm bar, 1 mm off the mucosa) and which teeth carry bands, but has no drawing with a scale: the arches, band heights, occlusal-rest size, vault height and the lower substructure's outline are estimates. Hinges are bought parts, not drawn. D, with stated cross-sections.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`manni-telescopic-herbst-full-digital-slm-framework.step`](manni-telescopic-herbst-full-digital-slm-framework.step), [`manni-telescopic-herbst-full-digital-slm-framework.stl`](manni-telescopic-herbst-full-digital-slm-framework.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Full-Digital Manni Telescopic Herbst: structural innovation and digital manufacturing (Front Dent Med 6:1639784)](https://doi.org/10.3389/fdmed.2025.1639784) (Boggio A, Cozzani M, Anelli D, Gastaldi G, Manni A, 2025) | CC BY 4.0 (cited only; no figure reproduced) | Methods text: upper bands on the first molars, 0.5 mm shell, 0.05 mm cement offset, extended distally into occlusal rests on the second molars; transpalatal arch a 1.5 mm bar 1 mm from the palatal mucosa; lower bands on the first and second premolars with the same shell and offset, laser-melted CoCr or titanium substructure; hinges (American Orthodontics) 18, 21, 24 or 27 mm, laser-welded on; splint about 1.5 mm in the molar region (acrylic, not metal). Figs. 2-3 show the designs without a scale |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean crown sizes (MAX_TEETH, MAND_TEETH in _lib/dental.py) used to place and size the bands |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's text fixes the cross-sections: 0.5 mm band shells with 0.05 mm offset, a 1.5 mm transpalatal bar 1 mm from
   the mucosa, rests on the second molars, and lower bands on the first and second premolars.
2. Mean crowns (S2) are placed on 60 x 42 mm (upper) and 56 x 38 mm (lower) arches.
3. Upper: first-molar bands, a flat rest from each over the second molar, and a 1.5 mm bar arching from one band's
   palatal face to the other's, its crown 1 mm (plus the bar radius) below an estimated 15 mm vault.
4. Lower: four premolar bands joined by a 1.5 mm lingual bar 1 mm off the teeth with short arms to each band.
5. The hinges (18-27 mm) and the acrylic splint are not drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `band_t` | 0.5 mm | S1 text (stated): band shell thickness 0.5 mm | +-0.02 mm |
| `bond_gap` | 0.05 mm | S1 text (stated): 0.05 mm cement offset | exact |
| `tpa_dia` | 1.5 mm | S1 text (stated): transpalatal arch, a 1.5 mm diameter bar | exact |
| `tpa_clear` | 1 mm | S1 text (stated): 1 mm clearance from the palatal mucosa | exact |
| `vault_z` | 15 mm | est.: palatal mucosa at the midline about 15 mm above the occlusal plane at the first molars | +-3 mm |
| `up_band_h` | 4.5 mm | est.: occluso-gingival height of an upper molar band | +-1.0 mm |
| `up_band_z0` | 0.5 mm | est.: band's occlusal edge 0.5 mm above the occlusal plane | +-0.5 mm |
| `rest_w` | 2.5 mm | est.: width of the occlusal rest on the second molar (S1: 'occlusal rests', no size) | +-1 mm |
| `rest_t` | 0.8 mm | est.: rest thickness (an occlusal rest is thin so as not to raise the bite) | +-0.3 mm |
| `lo_band_h` | 4 mm | est.: occluso-gingival height of a lower premolar band | +-1.0 mm |
| `lo_band_z0` | 0.5 mm | est.: lower band's occlusal edge 0.5 mm from the occlusal plane | +-0.5 mm |
| `lo_bar_w` | 1.5 mm | est.: lower lingual substructure bar width; the splint is about 1.5 mm in the molar region (S1) and the metal sits inside it | +-0.4 mm |
| `lo_bar_gap` | 1 mm | est.: lower substructure stands 1 mm off the lingual tooth surfaces | +-0.5 mm |
| `up_w` | 60 mm | est.: mean adult maxillary arch width (S2) | +-4 mm |
| `up_d` | 42 mm | est.: mean adult maxillary arch depth (S2) | +-4 mm |
| `lo_w` | 56 mm | est.: mean adult mandibular arch width (S2) | +-4 mm |
| `lo_d` | 38 mm | est.: mean adult mandibular arch depth (S2) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent | +-0.3 |
| `band_clear` | 0.3 mm | est.: each lower premolar band is narrowed so neighboring bands clear each other by 0.3 mm | +-0.2 mm |
| `jaw_gap` | 10 mm | est.: the lower frame is drawn 10 mm below the upper one so the two do not overlap in the picture (they are separate printed pieces) | n/a |
| `hinge_len_range` | 27 mm | S1 text (stated): hinges 18, 21, 24, 27 mm (bought, welded on, not drawn) | exact |

## What the evidence pins down

- 0.5 mm band shells with 0.05 mm cement offset, a 1.5 mm transpalatal bar 1 mm off the palate, bands on upper first molars and lower first and second premolars (S1)

## Still guessed

- the patient's arches and palatal vault
- band heights and outlines
- the lower substructure's true shape, the hinge housings and the splint (acrylic)
- **Plausible, not from evidence:** occlusal rests as flat 2.5 x 0.8 mm tabs from the molar band to the second molar's center
- **Plausible, not from evidence:** the lower substructure as a 1.5 mm round lingual bar on four premolar bands (the real one is a shaped mesh/plate under the acrylic splint)
- **Plausible, not from evidence:** the transpalatal arch as a smooth arch, with a vault 15 mm above the occlusal plane
- **Plausible, not from evidence:** the two frames drawn 10 mm apart in height, each on its own arch

## Model and FT-1

- Bounding box 63.4 × 28.8 × 27.5 mm, volume 0.5 cm³ (4.3 g in CoCr by handbook density; 1.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.545x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.4 (up axis z, height 27.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.545 (up axis z, height 27.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.328 (up axis z, height 27.5 mm)
- Fine features: smallest wall 0.273 mm at 0.545 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: one upper first-molar band with its rest and the first 12 mm of the transpalatal bar, at full size on the D40 plate

## Printing it on FT-1

The upper frame is about 64 x 15 x 14 mm and the lower about 50 mm across, so neither fits the T3 plate's
11 mm height at full size standing up; print the upper frame lying on its back at full size on T3, or one
first-molar band with its rest and bar start on the D40 plate. The 0.5 mm band shells are just above FT-1's 0.40 mm
near-limit line; the 1.5 mm bars are well above it and need supports. CoCr is the real alloy; 316L or 17-4PH are
FT-1 stand-ins.
