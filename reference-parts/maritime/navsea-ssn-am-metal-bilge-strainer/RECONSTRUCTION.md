# Bilge strainer for US Navy attack submarines (SSN): metal AM, approved by NAVSEA (2023): reconstruction

Strainer on a submarine's bilge suction, keeping debris out of the drain pump's suction (S1 names it a bilge strainer; its mounting is not shown).

Catalog row `navsea-ssn-am-metal-bilge-strainer` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated; the bowl's form and surface suggest laser powder bed fusion), material 316L. **Fidelity D**: the form (a hemispherical bowl with a plain rim and staggered round holes) is read from NAVSEA's photo (S1), but nothing in it can be read for scale, so the 150 mm size, the wall and the holes are estimates for a bilge suction strainer.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `navsea-ssn-am-metal-bilge-strainer.step` and `navsea-ssn-am-metal-bilge-strainer.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing: NAVSEA 05 Additive Manufacturing Overview (Surface Navy Association 2023 symposium)](https://www.navsea.navy.mil/Portals/103/Images/Exhibits/SNA%202023/SNA2023_Wed%201500_Additive%20Manufacturing_AUDIO.pdf) (NAVSEA, 2023-01) | US-gov public domain (Distribution Statement A) | slide 2 caption 'Approved metal bilge strainer for SSN'; the photo (177 x 135 px as embedded) shows a gray hemispherical bowl about 165 px across with about ten round holes across its middle and a steel rule at the photo's lower-left edge, too blurred to read |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

NAVSEA's slide (S1) shows the part once, as a 177 x 135 px photo. Read at 4x: a gray bowl about 165 px across, close to a hemisphere, with round holes on a staggered pattern (about 10-11 across the middle row, holes about 55-60 % of the pitch) up to a plain band below a narrow rim. A steel rule lies at the photo's lower-left edge, but its graduations cannot be read. The model is a 150 mm spherical shell cut at 0.47 of its diameter, 5 mm thick, with a pole hole and staggered rings of radial 10 mm holes at 15 mm pitch, and a flat 8 mm lip for seating.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer_d` | 150 mm | est.: a bowl for a 2-3 in bilge suction; the rule beside it in S1's photo cannot be read (its apparent width, if 1/2-1 in, would put the bowl at about 150-300 mm) | +-50 mm |
| `depth_ratio` | 0.47 - | S1 photo: close to a hemisphere (depth about 0.45-0.5 of the diameter) | +-0.05 |
| `wall` | 5 mm | S1 photo: the rim lip is about 3-4 % of the diameter across | +-2 mm |
| `hole_d` | 10 mm | S1 photo: holes about 55-60 % of their pitch; about 10-11 across the middle row | +-3 mm |
| `pitch` | 15 mm | S1 photo: about 10-11 holes across the 150 mm bowl's middle row, staggered rows | +-3 mm |
| `plain_band` | 12 mm | S1 photo: plain band below the rim, about the height of one row of holes | +-5 mm |
| `lip_w` | 8 mm | est.: flat seating lip around the rim, a little wider than the wall | +-3 mm |
| `lip_t` | 4 mm | est.: lip thickness | +-2 mm |

## What the evidence pins down

- a hemispherical perforated bowl, open at the top, with round holes on a staggered pattern up to a plain band below the rim (S1 photo)
- metal, AM, approved by NAVSEA for attack submarines (S1 caption)

## Still guessed

- absolute size
- alloy and process
- how it is held in the bilge suction (lip, bolts or a housing)
- **Plausible, not from evidence:** 150 mm outside diameter (+-50 mm)
- **Plausible, not from evidence:** 112 holes of 10 mm on rings at 15 mm pitch
- **Plausible, not from evidence:** a flat seating lip around the rim
- **Plausible, not from evidence:** 316L (S1 says only 'metal'; the photo shows a gray surface)

## Model and FT-1

- Bounding box 165.7 × 165.7 × 70.3 mm, volume 127.0 cm³ (1009.8 g in 316L by handbook density; 339.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.213x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.156 (up axis z, height 70.33 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.213 (up axis z, height 70.33 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.126 (up axis z, height 70.33 mm)
- Fine features: none flagged
- Full-size section that fits: a 108 x 47 x 11 mm slab across the rim and the upper rows of holes, or the whole bowl at about 0.24x on D40

## Printing it on FT-1

About 166 x 166 x 71 mm in the model: larger than FT-1's beds. The whole bowl fits at about 0.2x on D40, but the holes then shrink to 2 mm. A full-size piece is better: an 11 mm-tall ring cut from the rim down, or a curved patch of the shell with a few holes, which tests the perforated overhang of a bowl built rim-down or pole-down.

## Notes

The alloy, process, size, boat and approval route are not published. Only NAVSEA's caption identifies the part; the same slide's deck drain (USS Laboon), alarm horn (DDG) and fuse cover (LHDs) look polymer and are not cataloged, and its CVN 75 drain strainer orifice valve is screened out (naval nuclear propulsion).
