# EBM titanium complete-arch framework on four implants (Revilla-Leon et al. 2018; typical mandibular bar framework): reconstruction

The titanium substructure of a screw-retained complete-arch prosthesis that splints four implants in an edentulous lower jaw; the teeth and gums are added over it in acrylic or ceramic. S1 is the only study in the catalog to compare EBM and SLM for the same dental framework.

Catalog row `revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework` in [`../catalog.md`](../catalog.md). Process EBM (Arcam); SLM twin (3D Systems), material Ti-6Al-4V. **Fidelity D**: S1's abstract states the case (an edentulous mandible with four implant analogs and a screw-retained interim restoration), the two processes and the measured discrepancy, but no framework dimensions; the full text was not opened. The arch, implant layout, bar section, cylinders and screw channels are a typical four-implant mandibular framework (estimated), so D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework.step`](revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework.step), [`revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework.stl`](revilla-leon-arcam-ebm-ti-complete-arch-four-implant-framework.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Discrepancy of complete-arch titanium frameworks manufactured using selective laser melting and electron beam melting additive manufacturing technologies (J Prosthet Dent 120(6):942-947)](https://doi.org/10.1016/j.prosdent.2018.02.010) (Revilla-Leon M, Ceballos L, Martinez-Klemm I, Ozcan M, 2018) | copyrighted, cited only (abstract read on PubMed, https://pubmed.ncbi.nlm.nih.gov/30006219/) | abstract: a completely edentulous mandibular definitive cast with 4 implant analogs and a replica of a screw-retained interim restoration; six titanium frameworks made by SLM (3D Systems) or EBM (Arcam); 3D discrepancies between 60 +- 18 um and 69 +- 30 um, not significantly different. No dimensions |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://www.elsevier.com/books/T/A/9780323263238) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean mandibular crown widths (via dental.MAND_TEETH), used to check the arch length to the first molars |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the case and the processes, no sizes. The framework is drawn as a typical four-implant
   mandibular bar.
2. The arch (46 mm wide, 30 mm deep, p = 2.6, estimated) is 81.5 mm long along its centerline, about the
   sum of the mean crown widths from first molar to first molar (S2).
3. Two anterior implants sit 10 mm either side of the midline and two posterior ones 10 mm short of the framework's
   ends (10 mm cantilevers). The spans between implants are 20.5, 18.7, 20.5 mm, and the
   distal implants are 39.7 mm apart.
4. A 5.0 x 4.0 mm bar with 1.0 mm rounded top edges follows the arch. Each implant gets a 5.5 mm cylinder, 6.5 mm
   tall, bored with a 2.5 mm screw access down to a seat 1.5 mm above the platform and a 1.6 mm shank hole.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arch_width` | 46 mm | est.: mandibular ridge-crest width at the distal of the first molars (a typical adult edentulous arch) | +-5 mm |
| `arch_depth` | 30 mm | est.: midline to the line through the framework's distal ends; with the 46 mm width and p = 2.6 the half arch is about 41 mm long, close to the 42.5 mm of mean crown widths from the central incisor to the first molar (S2) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounded anterior arch) | +-0.4 |
| `s_anterior` | 10 mm | est.: anterior implants about 10 mm from the midline along the arch (lateral incisor to canine region), as in common four-implant layouts between the mental foramina | +-3 mm |
| `cantilever` | 10 mm | est.: distal extension past the posterior implants (a usual limit is 10-15 mm) | +-3 mm |
| `bar_h` | 5 mm | est.: framework bar height (substructure of a screw-retained complete-arch prosthesis) | +-1.5 mm |
| `bar_w` | 4 mm | est.: framework bar width | +-1.5 mm |
| `bar_edge_r` | 1 mm | est.: rounded top edges of the bar section | +-0.5 mm |
| `cyl_od` | 5.5 mm | est.: framework cylinder over a 4.8 mm multi-unit abutment platform | +-0.5 mm |
| `cyl_h` | 6.5 mm | est.: cylinder height above the platform, carrying the screw channel up through the veneer | +-1.5 mm |
| `access_dia` | 2.5 mm | est.: screw access for a multi-unit prosthetic screw head | +-0.3 mm |
| `shank_dia` | 1.6 mm | est.: clearance for an M1.4 prosthetic screw | +-0.2 mm |
| `seat_z` | 1.5 mm | est.: screw-head seat above the abutment platform | +-0.5 mm |

## What the evidence pins down

- a complete-arch titanium framework on four implants in an edentulous mandible, screw-retained (S1)
- built by EBM on an Arcam machine and by SLM on a 3D Systems machine; 3D discrepancy 60-69 um, the two processes not significantly different (S1)

## Still guessed

- every dimension
- the framework's real shape (likely cut back from the interim restoration)
- the titanium grade (S1: titanium; Arcam's usual powder is Ti-6Al-4V)
- **Plausible, not from evidence:** the mandibular arch (46 mm wide, 30 mm deep, p = 2.6) and the four-implant layout
- **Plausible, not from evidence:** parallel abutments with their platforms in one plane
- **Plausible, not from evidence:** a 5 x 4 mm bar of constant section (a framework cut back from the interim restoration's shape would vary along the arch)
- **Plausible, not from evidence:** the cylinders and screw channels on multi-unit abutments

## Model and FT-1

- Bounding box 49.8 × 32.6 × 6.5 mm, volume 1.7 cm³ (7.6 g in Ti-6Al-4V by handbook density; 4.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.44 (up axis z, height 6.5 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.699 (up axis z, height 6.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.416 (up axis y, height 32.58 mm)
- Fine features: none flagged
- Full-size section that fits: one anterior cylinder with 10 mm of bar either side (about 22 x 6 x 6.5 mm), or the whole framework at full size on the T3 plate

## Printing it on FT-1

At about 50 x 33 x 6.5 mm the whole framework fits FT-1's T3 plate at full size, lying on its platform face, within
11 mm of height; it is too wide for the D40 plate. The screw-head seats are the only downward overhangs. The thinnest
wall is the cylinder around the screw access (1.5 mm). Ti-6Al-4V by EBM is the real route; 316L or 17-4PH are FT-1's
stand-ins, and an FT-1 framework scanned against the design repeats S1's discrepancy measurement.
