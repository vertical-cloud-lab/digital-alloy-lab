# SLM 2-DOF laparoscopic gripper wrist and jaws, 5 mm wide (TU Delft thesis on designing for post-processing): reconstruction

The 5 mm tip of a laparoscopic instrument with two steering degrees of freedom and a gripper, printed in one go and then finished in a centrifugal disc machine to remove roughness without shrinking it below the 5 mm trocar limit.

Catalog row `tudelft-bite-printed-2dof-laparoscopic-gripper` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), then mass finishing, material 316L. **Fidelity D**: Only the abstract was read: the 5 mm width limit, SLM printing, mass finishing that removed about 0.05 mm. The housing, knuckle, jaw and pin sizes, the alloy and the joint form are estimates, so the geometry is a plausible 2-DOF 5 mm wrist-and-jaw, not the thesis' design.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tudelft-bite-printed-2dof-laparoscopic-gripper.step`](tudelft-bite-printed-2dof-laparoscopic-gripper.step), [`tudelft-bite-printed-2dof-laparoscopic-gripper.stl`](tudelft-bite-printed-2dof-laparoscopic-gripper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Designing for Post-Processing: A Case Study of a 3D Printed Surgical Instrument](https://resolver.tudelft.nl/uuid:7c2e5cc4-abf4-425e-98fa-f4ca5490529c) (Bruins M, TU Delft MSc thesis, 2021-02-11) | copyrighted, cited only | abstract only: laparoscopic instruments are limited to 5 mm width, bordering SLM limits; centrifugal disc finishing removed about 0.05 mm below the target width |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's abstract gives the 5 mm width limit and the finishing loss of about 0.05 mm; the model is a 4.95 mm cylinder.
2. A 10 mm housing carries a clevis, a 8 mm knuckle carries a clevis turned 90 deg, and two 10 mm jaws on a third pin are drawn
   closed; all joints 1 mm pins with 0.2 mm clearance and four 0.5 mm cable holes (est.).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 5 mm | S1 abstract (stated): instrument width limited to 5 mm | exact (limit) |
| `finish_loss` | 0.05 mm | S1 abstract (stated): mass finishing took the surface about 0.05 mm below the target width | +-0.02 mm |
| `housing_len` | 10 mm | est.: distal housing with the yaw clevis | +-3 mm |
| `knuckle_len` | 8 mm | est.: pitch knuckle between housing and jaw base | +-2 mm |
| `jaw_len` | 10 mm | est.: jaw length from the pivot (compare 12 mm of the Delft bipolar grasper jaw) | +-3 mm |
| `jaw_t` | 1.4 mm | est.: jaw thickness | +-0.3 mm |
| `pin_d` | 1 mm | est.: pivot pin bore | +-0.2 mm |
| `cable_d` | 0.5 mm | est.: cable hole diameter | +-0.1 mm |
| `slot_w` | 3.4 mm | est.: clevis slot width for the next link | +-0.3 mm |
| `gap` | 0.2 mm | est.: print-in-place clearance | +-0.05 mm |
| `tooth` | 0.5 mm | est.: serration depth on the jaws | +-0.2 mm |

## What the evidence pins down

- the instrument is 5 mm wide (4.95 mm after finishing), printed by SLM (S1)

## Still guessed

- everything except the 5 mm width
- the thesis' actual joint form and alloy
- **Plausible, not from evidence:** the joint layout (pitch and yaw clevis pins, two jaws on a third pin)
- **Plausible, not from evidence:** all lengths and thicknesses
- **Plausible, not from evidence:** 316L
- **Plausible, not from evidence:** cable holes and jaw serrations

## Model and FT-1

- Bounding box 5.0 × 5.0 × 26.2 mm, volume 0.3 cm³ (2.5 g in 316L by handbook density; 0.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.22 (up axis x, height 4.95 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.35 (up axis y, height 4.95 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.784 (up axis y, height 4.95 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole wrist and jaws at full size (about 5 x 5 x 26 mm) on the D25 sleeve (lying 15 mm) or the D40 plate

## Printing it on FT-1

The assembly is about 5 mm across and about 26 mm long, so it fits D40 and T3 flat (and D25 as a 15 mm piece). The 0.2 mm joint
clearance and 0.5 mm cable holes are near FT-1's resolution, so print-in-place may fuse the joints; print the four bodies
separately if so. As a pair with the other Delft tip designs it tests whether FT-1 reaches the 5 mm instrument class.
