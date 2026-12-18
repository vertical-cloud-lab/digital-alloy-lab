# Shaft-locking collar (lock ring) for a pump motor, machined from an LPBF 316L near-net-shape pre-form (Surry): reconstruction

Shaft-locking collar on the motor of a non-safety-critical pump at the Surry nuclear plant, held by a radial set screw; the demonstration stocks printed near-net pre-forms that a repair shop machines when a spare is ordered (S1)

Catalog row `ornl-emc-lpbf-316l-pump-motor-lock-ring-surry` in [`../catalog.md`](../catalog.md). Process LPBF pre-form (GE Concept Laser M2), machined, material 316L. **Fidelity D**: S1 gives no dimension. The form and proportions are read from S1 Fig. 13b (the machined ring) and Fig. 13a (the pre-forms), but the absolute size rests on an assumed 5/16 in set screw, checked only against an upper bound from the printer plate, so the scale is a guess (+-12 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-emc-lpbf-316l-pump-motor-lock-ring-surry.step`](ornl-emc-lpbf-316l-pump-motor-lock-ring-surry.step), [`ornl-emc-lpbf-316l-pump-motor-lock-ring-surry.stl`](ornl-emc-lpbf-316l-pump-motor-lock-ring-surry.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively Manufactured Components for Nuclear Power Applications (ORNL/TM-2026/4722)](https://www.osti.gov/biblio/3413706) (Oak Ridge National Laboratory, DOE-NE AMMT program (work package 'Component Manufacturing and Demonstrations from AM 316 SS', FY26), 2026-08) | US-gov public domain | Abstract and Sec. 1 (pre-forms for EMC, shaft-locking collar for a pump at the Surry Nuclear Power Plant); Sec. 3 'AM pre-forms for EMC' (lock ring on a motor powering a non-safety-critical pump, GE Concept M2 L-PBF, 134 h, ASTM A276/A276N-25 chemistry and tensile met, one ring machined and provided for installation, follow-on 450 lb thrust runner pre-form); Fig. 13a two as-printed 316L lock ring pre-forms and four mechanical test blanks; Fig. 13b one machined lock ring awaiting shipment for installation in a pump motor (report p. 14) |
| S2 | [Dominion Energy is 3D printing parts for Virginia nuclear plants](https://www.whro.org/environment/2026-03-05/dominion-energy-is-3d-printing-parts-for-virginia-nuclear-plants) (WHRO Public Media (also carried by WVTF), 2026-03-05) | copyrighted, cited only | Surry in-house printing program: plastic circuit breaker locking devices, wrench, labels, shields; no metal parts; 'does not include any parts that directly interact with nuclear reactors' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Revolved profile of the machined ring in S1 Fig. 13b. The camera elevation (29 deg) comes from the top-rim ellipse; the height, the step position, the upper-band and bore diameters are then ratios to the outer diameter read off the photo. The absolute scale assumes a 5/16 in set screw (about 16 screw diameters across the ring), which keeps the ring inside the 143 mm bound set by printing two pre-forms and four test blanks on one Concept Laser M2 plate. The radial set-screw hole (tap drill) and the second, smaller radial hole are drilled 90 deg apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 130 mm | est.: S1 Fig. 13b, the ring is about 16 set-screw diameters across (684 px against about 44 px at the front, where the screw sits nearer the camera); with a 5/16 in (7.9 mm) socket set screw that is about 130 mm; S1 states no dimension — machined ring outer diameter (lower band, the largest) | +-15 |
| `preform_od_bound` | 143 mm | est.: two pre-forms and four test blanks shared one 134 h build [S1] on a GE Concept Laser M2 (245 x 245 mm plate, maker data), so each ring is at most 0.586 x 245 mm across (two circles on the plate diagonal) — pre-form outer diameter, upper bound (record only) | bound |
| `set_screw_d` | 7.9 mm | est.: 5/16 in socket set screw, the size that makes the photo scale agree with the plate bound (the research row assumed 3/8 in, giving a larger ring than the plate allows) — set-screw thread diameter (the photo scale) | +-1.6 |
| `height` | 36 mm | S1 Fig. 13b scaled: camera elevation 29 deg from the top-rim ellipse (0.49 height/width), front height then 0.28 of the outer diameter — ring height (axial) | +-8 |
| `upper_od_ratio` | 0.94 ratio | S1 Fig. 13b: upper band 643 px against 684 px for the lower band — upper band outer diameter / lower band outer diameter | +-0.02 |
| `upper_h` | 11 mm | S1 Fig. 13b: the step sits 0.30 of the height below the top (left silhouette and front edge) — upper band height | +-4 |
| `bore_ratio` | 0.9 ratio | S1 Fig. 13b: plain bore 580 px across inside the 643 px upper band — bore diameter / upper band outer diameter | +-0.03 |
| `cbore_ratio` | 0.95 ratio | S1 Fig. 13b: the small internal step near the top, 610 px across — top counterbore diameter / upper band outer diameter | +-0.02 |
| `cbore_depth` | 4 mm | S1 Fig. 13b: internal step a little below the top rim — top counterbore depth | +-2 |
| `step_chamfer` | 2 mm | est.: S1 Fig. 13b shows a rounded or chamfered shoulder at the step — chamfer at the step shoulder | +-1 |
| `bottom_chamfer` | 1 mm | est.: machined edge break — chamfer on the bottom outer edge | +-0.5 |
| `screw_tap_d` | 6.6 mm | est.: 5/16-18 UNC tap drill (6.6 mm) — set-screw tapped hole (tap drill drawn) | +-1 |
| `screw_z` | 12.5 mm | S1 Fig. 13b: set screw at mid-height of the lower band — set-screw hole height above the bottom face | +-4 |
| `pin_hole_d` | 5 mm | S1 Fig. 13b: a smaller radial hole in the upper band, about 90 deg from the set screw (scaled roughly) — second radial hole diameter | +-1.5 |

## What the evidence pins down

- thin ring with a narrower upper band, an outward step and a wider lower band; plain bore with a small counterbore at the top (S1 Fig. 13b)
- one radial tapped hole with a socket set screw in the lower band and a smaller radial hole in the upper band about 90 deg away (S1 Fig. 13b)
- proportions from the photo: height 0.28 and upper band 0.94 of the outer diameter, bore 0.90 of the upper band (camera elevation 29 deg)
- pre-form outer diameter at most about 143 mm (two rings and four blanks on one 245 mm plate, S1 and maker data)

## Still guessed

- absolute size: everything scales with the assumed set screw (3/8 in would make the ring about 155 mm, larger than the plate bound allows)
- whether the lower band is cylindrical or slightly conical (the research row read a flared skirt; the photo silhouette looks nearly straight)
- the as-printed pre-form (straight lower band plus a conical upper band and support stubs, S1 Fig. 13a) is not modeled; this is the machined ring
- **Plausible, not from evidence:** 5/16 in set screw (sets the scale)
- **Plausible, not from evidence:** chamfers at the bottom edge and the step shoulder
- **Plausible, not from evidence:** the second radial hole drawn as a plain 5 mm hole

## Model and FT-1

- Bounding box 129.9 × 130.0 × 36.0 mm, volume 113.0 cm³ (898.7 g in 316L by handbook density; 301.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.306x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.275 (up axis z, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.16 (up axis z, height 36.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 20-degree segment of the ring with the set-screw hole, laid on its outer face (36 x 23 mm, 11 mm tall) on T3

## Printing it on FT-1

The ring is about 130 mm across and 36 mm tall, so FT-1 takes it whole only at about 0.3x (T3). A full-size 20-degree segment laid on its outer face (about 36 x 23 x 11 mm) fits T3 and keeps the real wall and step profile and the tapped hole. The real part is a pre-form with machining stock, so an FT-1 test of the pre-form route would print the stepped profile oversize and machine it.
