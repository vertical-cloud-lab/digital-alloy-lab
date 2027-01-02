# Para-athlete gym training attachment, EBM titanium (HPSNZ / Zenith Tecnica), placeholder hook terminal: reconstruction

Terminal attachment of an upper-limb training prosthesis that lets the athlete hold and load gym equipment with a fuller range of movement than off-the-shelf devices (S1).

Catalog row `zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment` in [`../catalog.md`](../catalog.md). Process EBM, material Ti-6Al-4V. **Fidelity D**: S1 and S2 state only that the attachment is EBM titanium (Arcam Q10plus and Q20plus) for upper-limb gym training; there are no dimensions and no shape. This is a placeholder: a socket-adapter disk with a stud, a stem and an open hook for a 25 mm barbell grip, all estimated. It is not a copy of the real device: D. The alloy grade is not stated (Ti-6Al-4V is an estimate).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment.step`](zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment.step), [`zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment.stl`](zenith-tecnica-hpsnz-ebm-titanium-para-athlete-gym-training-attachment.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Kiwi companies build 3D printed training prosthetics for female para athletes](https://3dprint.com/240973/kiwi-companies-build-3d-printed-training-prosthetics-for-female-para-athletes/) (3DPrint.com, 2019-04-10) | copyrighted | maker, process, machines, purpose; photos; process and machines used; nothing on shape |
| S2 | [Zenith Tecnica and HPSNZ collaborate on AM equipment for para athletes](https://www.metal-am.com/zenith-tecnica-and-hpsnz-collaborate-on-am-equipment-for-para-athletes/) (Metal AM magazine, 2019-04-12) | copyrighted | read on 2026-12-18 in the Wayback copy of 2025-10-14: EBAM titanium prosthetics for two para athletes, for training |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 and S2 give no dimensions or shape. The model is a placeholder terminal device.
2. A 50 x 6 mm socket-adapter disk carries a 12 x 12 mm stud on the socket side and four 4.5 mm bolt holes.
3. A 20 mm stem rises 36 mm from the disk to a C-shaped hook (27 mm bore for a 25 mm bar, 8 mm wall, 25 mm wide)
   that opens sideways through a 26 mm gap.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bar_d` | 25 mm | est.: women's Olympic barbell grip diameter (25 mm); S1 gives no bar, no size | +-3 mm |
| `disk_d` | 50 mm | est.: socket-adapter disk diameter | +-10 mm |
| `disk_t` | 6 mm | est.: disk thickness | +-2 mm |
| `stud_d` | 12 mm | est.: threaded stud (socket attachment), shown as a plain cylinder | +-3 mm |
| `stud_l` | 12 mm | est.: stud length | +-4 mm |
| `stem_d` | 20 mm | est.: stem diameter | +-4 mm |
| `stem_l` | 36 mm | est.: stem length | +-10 mm |
| `hook_wall` | 8 mm | est.: hook radial wall (C ring) | +-2 mm |
| `hook_w` | 25 mm | est.: hook width along the bar | +-5 mm |
| `bolt_d` | 4.5 mm | est.: four socket bolt holes on a 34 mm circle | +-0.5 mm |

## What the evidence pins down

- EBM titanium on Arcam Q10plus and Q20plus (S1)
- a one-off gym-training attachment for para-athletes (S1, S2)

## Still guessed

- the whole geometry, which S1 and S2 do not give
- what it holds: a bar, a handle or a strap
- the alloy grade
- **Plausible, not from evidence:** the whole form: a disk with stud, a stem and a sideways-open C hook
- **Plausible, not from evidence:** a 25 mm bar and a 27 mm hook bore
- **Plausible, not from evidence:** four socket bolt holes on a 34 mm circle

## Model and FT-1

- Bounding box 50.0 × 50.0 × 94.0 mm, volume 39.3 cm³ (174.2 g in Ti-6Al-4V by handbook density; 105.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.3x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis x, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.3 (up axis x, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.22 (up axis y, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole placeholder, about 50 x 50 x 94 mm; print the 6 mm disk with stem root on the D40 plate

## Printing it on FT-1

This is a D-grade placeholder, so only its generic features test the printer: 8 mm walls, 4.5 mm holes, a 27 mm
bore. The hook's inner ring is an overhang when the stem is vertical, so print with the ring axis vertical.
At 50 x 50 x 94 mm it does not fit FT-1's beds whole; print a scaled copy.
