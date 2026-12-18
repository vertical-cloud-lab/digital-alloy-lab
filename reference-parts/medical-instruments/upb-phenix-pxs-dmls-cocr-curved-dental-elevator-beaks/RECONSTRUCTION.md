# Curved dental elevator beak, DMLS CoCr, lightened variant with six 0.2 to 0.5 mm holes (UPB / Phenix): reconstruction

Working beak of a dental elevator: wedged between tooth and bone to cut the periodontal ligament and loosen the tooth. The holes lighten the beak and cut powder and build time (S1).

Catalog row `upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material CoCr. **Fidelity D**: S1 states: CoCr powder ST2724G on a Phenix PXS/PXM Dental, two curved-elevator beak variants (threaded tail and cylindrical tail), and a lightened beak with 6 holes of 0.2 to 0.5 mm; Fig. 1 has no scale and overall beak sizes are not published. Every size here (blade 4 x 10 mm, neck, tail, hole positions and which hole is which size) is an estimate for a typical curved elevator: D.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks.step`](upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks.step), [`upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks.stl`](upb-phenix-pxs-dmls-cocr-curved-dental-elevator-beaks.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sintering the beaks of the elevator manufactured by direct metal laser sintering (DMLS) process from Co-Cr alloy](https://hrcak.srce.hr/file/231957) (Metalurgija 55(4):663-666 (Băilă DI, Doicin CV, Cotruț CM, Ulmeanu ME, Ghionea IG, Tarbă CI), 2016) | open access (Hrcak); license not stated | Fig. 1 beaks photo; Table 1 alloy; Table 2 process stages; FEM and corrosion results; six hole sizes and the 42 mm2 loaded area used for the beak's size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives material, machine, the six 0.2 to 0.5 mm holes and a loaded area (20 N over 42 mm2); no overall size.
2. The blade is a 90 deg segment of a 3 mm radius tube (1 mm wall), 10 mm long, concave side up, with an elliptical tip.
3. A 3 mm round neck (8 mm) and a 4 mm cylindrical tail (10 mm) run back along the same axis.
4. Six holes, 0.2 to 0.5 mm, are cut straight through the blade in two rows of three.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `hole_min` | 0.2 mm | S1 (stated): the lightened beak has 6 holes with diameters from 0.2 to 0.5 mm | exact |
| `hole_max` | 0.5 mm | S1 (stated): same sentence | exact |
| `blade_w` | 4 mm | est.: typical curved elevator blade width (S1 gives no size) | +-1.5 mm |
| `blade_len` | 10 mm | est.: concave working length; S1's loaded area of 42 mm2 (20 N) is about 6.5 mm square, so a blade 4 wide by 10 long covers it | +-3 mm |
| `blade_t` | 1 mm | est.: curved blade wall thickness | +-0.4 mm |
| `blade_r` | 3 mm | est.: outer radius of the blade's curve (3 mm gives a 4.2 mm chord on a 90 deg arc) | +-1 mm |
| `arc` | 90 deg | est.: arc of the concave blade | +-20 deg |
| `neck_dia` | 3 mm | est.: shank (neck) diameter | +-0.8 mm |
| `neck_len` | 8 mm | est.: neck length | +-3 mm |
| `tail_dia` | 4 mm | est.: cylindrical tail diameter (the S1 variant with a cylindrical tail, handle press fit) | +-1 mm |
| `tail_len` | 10 mm | est.: tail length | +-4 mm |

## What the evidence pins down

- CoCr by DMLS with six holes of 0.2 to 0.5 mm in one beak variant (S1)
- a loaded beak area of about 42 mm2 under 20 N (S1)

## Still guessed

- every outer dimension of the beak
- hole positions and which diameter goes where
- the tail's real form (S1 has both threaded and cylindrical)
- **Plausible, not from evidence:** a concave 90 deg tube-segment blade with a rounded tip on a short round neck and a cylindrical tail
- **Plausible, not from evidence:** the six holes as a 2 x 3 grid of 0.2, 0.25, 0.3, 0.35, 0.4 and 0.5 mm through holes
- **Plausible, not from evidence:** the cylindrical-tail variant is the one drawn (S1 also has a threaded-tail variant)

## Model and FT-1

- Bounding box 27.7 × 4.2 × 4.0 mm, volume 0.2 cm³ (1.8 g in CoCr by handbook density; 0.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.75 (up axis z, height 4.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.29 (up axis z, height 4.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.747 (up axis z, height 4.0 mm)
- Fine features: smallest channel/hole 0.2 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole beak, about 28 x 5 x 5 mm, at full size on the D25 sleeve

## Printing it on FT-1

The six 0.2 to 0.5 mm through holes are the FT-1 resolution test: at a 76 um spot the 0.2 and 0.25 mm holes are
likely to close, which is the point. Print the beak lying on its side with supports under the blade's curve.
