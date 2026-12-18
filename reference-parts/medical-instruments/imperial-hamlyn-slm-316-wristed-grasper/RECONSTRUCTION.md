# SLM 316 tip of a 3 mm wristed robotic grasper (Imperial College Hamlyn Centre), straight pose: reconstruction

The distal wrist and jaw of a tendon-driven 3 mm surgical instrument whose links were printed in one go, with force sensing built into the printed structure.

Catalog row `imperial-hamlyn-slm-316-wristed-grasper` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material 316L. **Fidelity D**: Stated in S1 (via the catalog row): the 3 mm shaft OD, 0.35 mm tendons and the joint offsets. The link and jaw lengths, tongue and clevis details, jaw teeth and channel diameters are estimates, because the figures were not available to scale; most of the geometry is therefore estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`imperial-hamlyn-slm-316-wristed-grasper.step`](imperial-hamlyn-slm-316-wristed-grasper.step), [`imperial-hamlyn-slm-316-wristed-grasper.stl`](imperial-hamlyn-slm-316-wristed-grasper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Design of a Smart 3D-printed Wristed Robotic Surgical Instrument with Embedded Force Sensing and Modularity](https://doi.org/10.1109/IROS.2016.7759542) (Imperial College London (Hamlyn Centre), IEEE/RSJ IROS 2016, 2016) | copyrighted (accepted manuscript on Imperial Spiral), cited only | sec. III-IV and figs. 7-8 as extracted in the catalog row: shaft OD 3 mm / ID 2.5 mm, tendons 0.35 mm, wrist tendons about 0.5 mm from the joint axis, jaw tendon about 8 mm from the jaw pivot, actuation cantilever about 0.8 mm; grasper links, tendon separator and couplings SLM stainless steel 316; ABS base by FDM |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the 3 mm shaft OD and 0.35 mm tendons, so every link is a 3 mm cylinder with four 0.6 mm channels at 1 mm radius (est.).
2. Wrist base, wrist link and fixed grasper link are 5-6 mm each, linked by clevis slots and tongues with 0.8 mm pins, joint 2
   turned 90 deg to joint 1 (est.). A fixed jaw and a separate moving jaw 8 mm long follow, with 0.15 mm clearance.
3. Drawn straight, as four separate bodies in one file.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 3 mm | S1 sec. III (stated): shaft OD 3 mm; the SLM tip links are sized to the shaft | stated |
| `tendon_d` | 0.35 mm | S1 sec. III (stated): 0.35 mm 7x7 stainless strand | stated |
| `channel_d` | 0.6 mm | est.: tendon channel = 0.35 mm strand plus 0.25 mm clearance for powder removal | +-0.1 mm |
| `channel_r` | 1 mm | est.: channel circle radius from the axis (1.5 mm wall minus 0.5 mm) | +-0.2 mm |
| `wrist_axis_off` | 0.5 mm | S1 sec. IV (stated): wrist tendons about 0.5 mm from the joint rotation axis | +-0.1 mm |
| `base_len` | 6 mm | est.: scaled from S1 fig. 8 against the 3 mm shaft | +-1.5 mm |
| `link_len` | 5 mm | est.: scaled from S1 fig. 8 against the 3 mm shaft | +-1.5 mm |
| `jawlink_len` | 5 mm | est.: body of the fixed grasper link | +-1.5 mm |
| `jaw_len` | 8 mm | est.: jaw beyond the pivot; S1 puts the jaw tendon about 8 mm from the pivot | +-2 mm |
| `pin_d` | 0.8 mm | est.: pivot pin | +-0.2 mm |
| `clevis_slot` | 1.2 mm | est.: slot for the next link's 0.9 mm tongue plus clearance | +-0.2 mm |
| `tongue_t` | 0.9 mm | est.: tongue thickness | +-0.2 mm |
| `gap` | 0.15 mm | est.: print-in-place clearance, as the Delft non-assembly grasper (0.15 mm) | +-0.05 mm |

## What the evidence pins down

- 3 mm outer diameter links on a 3 mm / 2.5 mm shaft, 0.35 mm tendons (S1)
- SLM 316 stainless links (S1)

## Still guessed

- every length, the actual joint form (S1 gives radii 10.3 and 8 mm for the rolling surfaces)
- jaw profile
- **Plausible, not from evidence:** link lengths
- **Plausible, not from evidence:** clevis-and-tongue joints at 90 deg to each other (S1's joints are tendon-driven rolling or pin joints)
- **Plausible, not from evidence:** 0.6 mm tendon channels in four places
- **Plausible, not from evidence:** fixed and moving jaws as 2.4 x 1.4 mm bars with 1 mm teeth
- **Plausible, not from evidence:** 316L for the 316 SLM stainless steel

## Model and FT-1

- Bounding box 3.0 × 3.0 × 24.3 mm, volume 0.1 cm³ (1.1 g in 316L by handbook density; 0.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.67 (up axis x, height 3.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.46 (up axis y, height 3.05 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.851 (up axis y, height 3.05 mm)
- Fine features: smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole tip (about 24 mm long, 3 mm across) at full size on the D40 plate or T3

## Printing it on FT-1

The tip is about 24 mm long and 3 mm across, so it fits the D40 and T3 beds lying flat, or the D25 sleeve standing up (15 mm tall
means a 15 mm section or a tilt). The 0.6 mm channels are below FT-1's 0.8 mm hole line (near the limit) and the 0.15 mm gaps and 0.9 mm tongues are the real
test of print-in-place resolution. Print the four bodies separately if the gaps fuse.
