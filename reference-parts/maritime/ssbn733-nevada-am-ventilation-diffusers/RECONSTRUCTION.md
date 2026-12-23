# Ventilation diffuser (one of ten), USS Nevada (SSBN 733): metal AM, typical round multi-cone diffuser: reconstruction

Supply-air diffuser at the end of a ventilation duct in the compartments of an Ohio-class ballistic missile submarine (est. from the part name).

Catalog row `ssbn733-nevada-am-ventilation-diffusers` in [`../catalog.md`](../catalog.md). Process Metal AM (process not stated), material 316L. **Fidelity D**: no photo, dimension, alloy or process is published (S1-S3); the shape is a typical round multi-cone supply diffuser for a 6 in duct.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ssbn733-nevada-am-ventilation-diffusers.step` and `ssbn733-nevada-am-ventilation-diffusers.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy's MIB Program Celebrates Year of Focused Effort to Strengthen Maritime Industrial Capability and Capacity](https://www.dvidshub.net/news/549872/navys-mib-program-celebrates-year-focused-effort-strengthen-maritime-industrial-capability-and-capacity) (Maritime Industrial Base Program via DVIDS, 2025-10-02) | US-gov public domain | 'installation of 10 additively manufactured diffusers on USS Nevada (SSBN 733)' |
| S2 | [Navy removes bureaucratic barriers to accelerate 3D printing and accelerate sub ...](https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/) (US Navy (navy.mil), 2026-08-21) | US-gov public domain | AM metal parts in service aboard USS Washington and USS Nevada (parts not named) |
| S3 | [NSWCPD Honors Employees at Third Quarter Awards Ceremony](https://www.navsea.navy.mil/Media/News/Article-View/Article/4213160/nswcpd-honors-employees-at-third-quarter-awards-ceremony/) (NAVSEA (NSWC Philadelphia Division), 2025-06-11) | US-gov public domain | 'Ventilation Diffusors' provisioned among the first metal AM parts in the supply system (link to Nevada inferred) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Nothing about the shape is published. A round multi-cone ceiling diffuser stands in: a collar for a 6 in duct, three nested cones flaring to a 10 in face, four radial vanes and a center hub. The similar MDMC covers for USS Kentucky (separate part) are louvered disks about 5-6 in across, which suggests the Nevada parts may be smaller.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `neck_od` | 152.4 mm | est.: a 6 in round supply duct, common for compartment terminals | +-50 mm |
| `neck_h` | 45 mm | est.: collar that slips over the duct | +-15 mm |
| `face_od` | 254 mm | est.: face about 1.7x the neck, typical of round multi-cone diffusers | +-60 mm |
| `depth` | 40 mm | est.: cone stack below the ceiling line | +-15 mm |
| `n_cones` | 3 cones | est.: outer cone and two inner cones | +-1 |
| `sheet_t` | 2 mm | est.: printed cone wall (sheet-metal diffusers use 1-1.5 mm) | +-0.8 mm |
| `n_vanes` | 4 vanes | est.: radial vanes tying the cones together | +-2 |
| `hub_d` | 24 mm | est.: center disc with a hole for the hanger rod or screw | +-8 mm |
| `hole` | 6.5 mm | est.: M6 clearance | +-1 mm |
| `screw_holes` | 4.5 mm | est.: four #8 screw holes in the collar | +-1 mm |

## What the evidence pins down

- ten AM diffusers installed on USS Nevada (SSBN 733), the first significant Navy procurement of metal AM parts (S1); AM metal parts in service on Nevada (S2)

## Still guessed

- the whole geometry
- alloy and process
- whether these are the 'Ventilation Diffusors' NSWCPD provisioned (S3)
- **Plausible, not from evidence:** round multi-cone diffuser, 6 in neck, 10 in face, three cones, four vanes, center hub
- **Plausible, not from evidence:** 2 mm printed walls
- **Plausible, not from evidence:** 316L as a stand-in alloy (not stated)

## Model and FT-1

- Bounding box 258.0 × 258.0 × 85.0 mm, volume 171.1 cm³ (1360.0 g in 316L by handbook density; 456.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.139x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.129 (up axis z, height 85.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.139 (up axis z, height 85.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0806 (up axis z, height 85.0 mm)
- Fine features: smallest wall 0.278 mm at 0.139 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.625 mm at 0.139 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole diffuser (254 mm) is far wider than T3; a full-size 100 x 45 mm wedge of the cone stack, 11 mm of its depth, fits T3

## Printing it on FT-1

About 254 x 254 x 85 mm. The whole diffuser fits FT-1 only at about 0.14x on D40; a full-size wedge of the cone stack tests 2 mm cone walls at 30-45 deg overhang, the hard part of printing a diffuser.

## Notes

A placeholder until a photo or drawing appears: replace the stand-in with the real shape then.
