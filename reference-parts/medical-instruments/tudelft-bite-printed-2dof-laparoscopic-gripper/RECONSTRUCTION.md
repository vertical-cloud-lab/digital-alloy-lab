# Jaw (gripper 1) of an SLM 2-DOF laparoscopic gripper with a sinusoidal helical gear and an open cable guide, 5 mm (TU Delft thesis on designing for mass finishing): reconstruction

The jaw of a 5 mm laparoscopic grasper with two steering degrees of freedom, actuated by cables. The jaw rolls on its partner through a sinusoidal helical gear (chosen over involute teeth because the polishing media can reach it), and its cable wraps an open, egg-shaped guide on the outside of the part so that centrifugal disc finishing can polish every surface the cable or the other parts touch. The whole instrument was meant to need only SLM, support removal, heat treatment and mass finishing.

Catalog row `tudelft-bite-printed-2dof-laparoscopic-gripper` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), then centrifugal disc mass finishing, material 316L stainless steel. **Fidelity B**: The thesis' Appendix E has a dimensioned drawing of this jaw (gripper 1) and of the gear and cable guide it uses, and the model follows those dimensions. The egg-shaped cable guide, the channel wall under it and the center of the R4.50 arc are dimensioned by radii without located centers, so they were traced from the drawing (+-0.05 mm). The 0.2 mm inside radius of the cable path and edge breaks are left out. It is one of the instrument's printed parts; the center bodies, shaft and handle are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tudelft-bite-printed-2dof-laparoscopic-gripper.step`](tudelft-bite-printed-2dof-laparoscopic-gripper.step), [`tudelft-bite-printed-2dof-laparoscopic-gripper.stl`](tudelft-bite-printed-2dof-laparoscopic-gripper.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Designing for Post-Processing: A Case Study of a 3D Printed Surgical Instrument](https://resolver.tudelft.nl/uuid:7c2e5cc4-abf4-425e-98fa-f4ca5490529c) (Bruins M, TU Delft MSc thesis, 2021-02-11) | TU Delft repository, no license stated; cited only, drawings not reproduced | read in full: requirements (5 mm trocar, cable actuation, fully SLM printable), the sinusoidal helical gear, the 0.4 mm cable paths with a 0.2 mm inside radius, mass finishing, SS 316L on an EOS M280 (test pieces), and the Appendix E drawings of gripper 1, gear type 2 and cable guide C (PDF pp. 70-82) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The jaw's drawing (S1 Appendix E, 'gripper 1', 5:1) gives the outline: a 5.00 wide head on the gear center, an R4.50 arc on
   the outer side, sawtooth teeth (1.00 pitch, 0.50 deep) from 4.18 below the gear center, and an 8.00 x 5.00 ellipse at the
   tip, 20.33 from the gear center. That outline is extruded 5.00 and cut by the side view: the 1.70 head plate set 0.80 in
   from one face, and 45 deg steps 13.65 and 17.14 from the tip.
2. The gear layer (1.30 mm) is the type-2 curve r = 3.675 - 0.3 cos(12t) from the 'gear types' drawing, twist-extruded 30 deg
   so that its face toward the cable layer matches the drawn profile, and kept above the gear center and inside the 5.00 width.
3. The cable layer (0.40 mm) keeps only the egg-shaped guide ('cable guide C': 3.02 above, 1.20 + R1.85 below the gear center,
   sides R3.39) and the head below a 0.40 mm channel under the egg. Both outlines were traced from the 900 dpi page at
   167 px/mm and checked against the stated radii (bottom 3.00 vs 1.20 + 1.85 = 3.05; top 2.99 vs 3.02).
4. Nothing is offset for finishing: the model is the drawing, and the thesis reports surfaces 0.05-0.1 mm under size after
   mass finishing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 5 mm | S1 drawing 'gripper 1', front view (dimensioned): head width; R1 limits the tip to a 5 mm trocar | exact |
| `thick` | 5 mm | S1 drawing 'gripper 1', side view (dimensioned): jaw thickness | exact |
| `tip_from_gear` | 20.33 mm | S1 drawing 'gripper 1' (dimensioned): gear center to jaw tip | exact |
| `teeth_start` | 4.18 mm | S1 drawing 'gripper 1' (dimensioned): gear center to the top of the toothed face | exact |
| `first_root` | 4.75 mm | S1 drawing 'gripper 1' (dimensioned): gear center to the first tooth | exact |
| `tooth_pitch` | 1 mm | S1 drawing 'gripper 1' (dimensioned) | exact |
| `tooth_depth` | 0.5 mm | S1 drawing 'gripper 1' (dimensioned); placed across the jaw center line (traced) | exact |
| `tip_ellipse` | 8.00 x 5.00 mm | S1 drawing 'gripper 1' (dimensioned 8.00; the 5.00 width is the head width) | exact |
| `head_arc_r` | 4.5 mm | S1 drawing 'gripper 1' (dimensioned R4.50); its center, about (1.26, 0.13) mm from the gear center, is read from the leader and the arc's ends | R exact, center +-0.05 mm |
| `plate` | 1.7 mm | S1 drawing 'gripper 1', side view (dimensioned): head plate = 0.40 cable layer + 1.30 gear layer | exact |
| `plate_inset` | 0.8 mm | S1 drawing 'gripper 1', side view (dimensioned): plate face to jaw face | exact |
| `cable_layer` | 0.4 mm | S1 drawing 'gripper 1' side view and drawing 'cable guide C' (dimensioned 0.40); text: each cable path is 0.4 mm wide with a 0.2 mm inside radius | exact |
| `step_1` | 13.65 mm | S1 drawing 'gripper 1', side view (dimensioned): 45 deg step on the cable-layer side, from the tip | exact |
| `step_2` | 17.14 mm | S1 drawing 'gripper 1', side view (dimensioned): 45 deg step on the far side, from the tip | exact |
| `gear` | r = 3.675 - 0.3 cos(12t) mm | S1 drawing 'gear types' (equation given): type 2, 12 waves on a 7.35 mm circle, 0.3 mm amplitude, turned 30 deg over the 1.3 mm width | exact |
| `egg` | 3.02 / 1.20 / R1.85 / R3.39 mm | S1 drawing 'cable guide C' (dimensioned); outline traced from the drawing (top 2.99, sides +-2.08, bottom -3.00 from the gear center) | +-0.03 mm |
| `channel_wall` | 0.4 mm | S1 drawing 'cable guide C' (dimensioned 0.40): channel under the egg; the wall traced from the drawing, meeting the head sides 1.68 below the gear center | +-0.05 mm |
| `finish_loss` | 0.05 mm | S1 abstract and ch. 6: mass finishing left surfaces 0.05-0.1 mm under size; not applied (model is the drawing) | 0.05-0.1 mm |

## What the evidence pins down

- 5.00 x 5.00 section and 20.33 mm from the gear center to the tip (S1 drawing)
- the 1.70 mm head plate: a 0.40 mm cable layer and a 1.30 mm helical gear layer, 0.80 mm in from one face
- teeth 1.00 pitch, 0.50 deep from 4.18 mm below the gear center; an 8.00 x 5.00 elliptical tip
- 45 deg steps 13.65 and 17.14 mm from the tip
- gear type 2: r = 3.675 - 0.3 cos(12t), 30 deg helix over 1.3 mm
- 316L stainless steel, printed by SLM and mass finished (S1)

## Still guessed

- the 0.2 mm inside radius of the cable path (left out)
- the helix hand
- the as-finished size: mass finishing took surfaces 0.05-0.1 mm under the drawing
- **Plausible, not from evidence:** the hand of the 30 deg gear helix (the drawing gives the angle; the twist direction here was not checked)
- **Plausible, not from evidence:** the traced egg and channel outlines between the dimensioned radii

## Model and FT-1

- Bounding box 24.3 × 5.0 × 5.0 mm, volume 0.2 cm³ (None g in 316L stainless steel by handbook density; 0.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.2 (up axis y, height 5.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.47 (up axis z, height 5.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.856 (up axis z, height 5.0 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole jaw at full size (about 24.3 x 5.0 x 5.0 mm) lying on its side on T3 or D40

## Printing it on FT-1

The jaw is about 24.3 x 5.0 x 5.0 mm, so it fits every FT-1 bed lying down. It tests the 5 mm instrument class: the 0.4 mm cable
layer, the 0.3 mm gear waves and the 0.5 mm teeth sit at FT-1's feature limit. The thesis printed its jaws 20 or 60 deg to the
plate and saw a 0.5 mm plate curl from thermal stress, so compare a flat and a tilted piece.
