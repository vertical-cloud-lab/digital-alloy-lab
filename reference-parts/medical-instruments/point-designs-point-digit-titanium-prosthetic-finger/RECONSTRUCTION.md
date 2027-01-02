# Point Digit passive ratcheting prosthetic finger (Point Designs; extended, 90 mm, honeycomb-filled phalanges): reconstruction

A passive prosthetic finger for partial-hand amputees: a user presses it against an object to ratchet it into one of ten flexion positions, and a button or full flexion returns it to extension. Printed by metal laser sintering, first in maraging steel and later in Ti-6Al-4V ELI, its phalanges are hollow with honeycomb inside.

Catalog row `point-designs-point-digit-titanium-prosthetic-finger` in [`../catalog.md`](../catalog.md). Process DMLS (LPBF), material Ti-6Al-4V ELI. **Fidelity D**: S1 states the 80-100 mm length range, the 45 g mass, the ten ratchet levels and the internal honeycomb, but gives no drawing or cross-section. Width, thickness, phalanx lengths, wall, honeycomb cell and the base are estimated. The ratchet, linkage, button and spring are not drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`point-designs-point-digit-titanium-prosthetic-finger.step`](point-designs-point-digit-titanium-prosthetic-finger.step), [`point-designs-point-digit-titanium-prosthetic-finger.stl`](point-designs-point-digit-titanium-prosthetic-finger.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The Point Digit: a passive, ratcheting prosthetic finger manufactured using metal laser sintering technology (MEC17)](https://www.unb.ca/ibme/_assets/documents/past-docs/MEC17-papers/segil-the-point-digit.pdf) (Segil J, Huddle S, Sliker L, Weir R, 2017) | copyrighted, cited only | abstract: purely mechanical finger, ten ratchet levels, 250 lb (1.1 kN) static load; most parts printed on an EOS M270 in MS1 maraging steel (first version); internal honeycomb keeps strength and cuts weight; average mass 45 g assembled; length scalable 80-100 mm; kinematic linkage couples the three joints; mounting bracket |
| S2 | [Partial hand prosthetics company scales manufacturing with help of 3D Systems](https://www.3dsystems.com/customer-stories/partial-hand-prosthetics-company-scales-manufacturing-help-3d-systems) (3D Systems, n.d.) | copyrighted, cited only | later version printed in LaserForm Ti Gr23 (A) (Ti-6Al-4V ELI), 30 % lighter; photos (not copied) |
| S3 | [21 CFR 890.3420 External limb prosthetic component](https://www.ecfr.gov/current/title-21/section-890.3420) (eCFR / US FDA, 2025) | US-gov public domain | classification (Class I) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the length range, the mass and the honeycomb; 90 mm (mid-range) is used.
2. The length is split into an 8 mm base block and proximal, middle and distal phalanges (34, 22, 20 mm) with 2 mm joint
   gaps (three, 2 mm). Each phalanx is a 16 x 14 mm box with a 1.2 mm skin, its cavity filled with 3.0 mm hexagonal cells (0.7 mm septa)
   whose axes run across the finger.
3. The distal tip is rounded.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 90 mm | S1 (stated): scalable 80-100 mm; mid-range model | range 80-100 mm |
| `width` | 16 mm | est.: adult finger width (the paper's range covers 25-75th percentile male and 50-100th female finger lengths) | +-3 mm |
| `thick` | 14 mm | est.: finger thickness, dorsal to palmar | +-3 mm |
| `base_len` | 8 mm | est.: mounting-bracket end block (S1 mentions the bracket only) | +-5 mm |
| `prox_len` | 34 mm | est.: anatomic proportions (proximal about 38 %, middle 25 %, distal 22 % of finger length) | +-5 mm |
| `mid_len` | 22 mm | est.: anatomic proportions | +-4 mm |
| `dist_len` | 20 mm | est.: anatomic proportions | +-4 mm |
| `joint_gap` | 2 mm | est.: clearance at each joint | +-1 mm |
| `skin` | 1.2 mm | est.: phalanx wall, a print-robust shell around the honeycomb | +-0.5 mm |
| `cell_ff` | 3 mm | est.: honeycomb cell across flats (S1 says only 'internal honeycomb') | +-1.5 mm |
| `cell_wall` | 0.7 mm | est.: honeycomb septum | +-0.3 mm |
| `pin_d` | 2 mm | est.: joint pin bore (the pins and linkage are not drawn) | +-0.5 mm |
| `mass_stated` | 45 g | S1 (stated): 45 g average fully assembled | stated |

## What the evidence pins down

- a finger 80-100 mm long with three phalanges, internal honeycomb and a mounting bracket (S1)
- a mass target of 45 g assembled (S1)

## Still guessed

- every cross-section (the model weighs about 50 g in Ti-6Al-4V vs the stated 45 g assembled)
- the ratchet and linkage geometry
- the honeycomb cell
- the bracket
- **Plausible, not from evidence:** a straight extended pose with plain rectangular phalanges
- **Plausible, not from evidence:** a hexagonal honeycomb at 3.0 mm cells
- **Plausible, not from evidence:** the base block and joint gaps
- **Plausible, not from evidence:** the phalanx length split
- **Plausible, not from evidence:** the part is drawn as one fused solid (the real finger is a pinned assembly)

## Model and FT-1

- Bounding box 90.0 × 16.0 × 14.0 mm, volume 11.3 cm³ (50.1 g in Ti-6Al-4V ELI by handbook density; 30.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.395 (up axis y, height 16.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.23 (up axis y, height 16.0 mm)
- Fine features: none flagged
- Full-size section that fits: the 34 mm proximal phalanx at full size on the D40 plate, or the whole finger at 0.75x on T3

## Printing it on FT-1

At full size the finger (90 x 16 x 14 mm) is 14 mm thick, over the T3 plate's 11 mm build, so print it at 0.75x
(about 68 x 12 x 10.5 mm) lying flat on the T3 plate, or print one phalanx (the 34 mm proximal one) at full size on
its side on the D40 plate (15 mm tall). The honeycomb septa (0.7 mm at full size, 0.5 mm at 0.75x) and the 1.2 mm skin
are above FT-1's 0.4 mm 'near the limit' line. Ti-6Al-4V ELI is the real alloy.
