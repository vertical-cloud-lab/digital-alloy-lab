# NASA RAMPT 40 in (1,016 mm) x 38 in (965 mm) blown-powder DED integral-channel nozzle, NASA HR-1: reconstruction

Manufacturing demonstrator for RAMPT: a 40K-lbf-class regeneratively cooled channel-wall nozzle whose liner, channels and closeout were deposited in one blown-powder DED operation in NASA HR-1 (hydrogen-resistant Fe-Ni superalloy), meant to attach to a GRCop-42 L-PBF chamber and replace brazed-tube or slotted-and-closed nozzles. Built at RPM Innovations in about 30 days (S11). Not hot-fired at this scale as of 2020-2021.

Catalog row `nasa-rampt-bpded-regen-nozzle-40in` in [`../catalog.md`](../catalog.md). Process DED-powder, material NASA HR-1. **Fidelity C**: the outer profile (inlet ring, groove, shoulder, bell and exit bead ring) is scaled from NASA's side photo on S1 slide 8, using the stated 40 in diameter (radial scale) and 38 in height (axial scale); the channel count at the inlet is counted from the channel ends exposed under the inlet ring on the same slide's close-up; the hot wall (1 mm) is S12's minimum LP-DED wall; the channel height, the outer wall, the inner contour near the inlet ring, the bifurcation and the aft manifold are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-rampt-bpded-regen-nozzle-40in.step`](nasa-rampt-bpded-regen-nozzle-40in.step), [`nasa-rampt-bpded-regen-nozzle-40in.stl`](nasa-rampt-bpded-regen-nozzle-40in.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap (RAMPT slides)](https://ntrs.nasa.gov/citations/20205005682) (NASA MSFC, 2020-08-24) | US-gov public domain | slide 8: '40 in dia and 38 in height' caption on a side photo of the nozzle standing on its exit (profile scaled from it) and a close-up of the inlet ring with the channel ends exposed below it (channel count); slide 7: 40K-lbf nozzle |
| S11 | [Lightweight Thrust Chamber Assemblies using Multi-Alloy Additive Manufacturing and Composite Overwrap (AIAA paper, NTRS copy)](https://ntrs.nasa.gov/citations/20205004830) (NASA MSFC, 2020) | US-gov public domain | Fig. 10 and text: 40 in (1016 mm) x 38 in (965 mm), various channel sizes and transitions, about 30 days, deviations under 0.02 in; Fig. 7 40k-lbf JBK-75 nozzle; Fig. 28 |
| S12 | [Process Development and Hot-fire Testing of Additively Manufactured NASA HR-1 for Liquid Rocket Engine Applications](https://ntrs.nasa.gov/citations/20210018424) (NASA MSFC, 2021) | US-gov public domain | 40 in / 38 in nozzle; LP-DED minimum wall 0.040 in (1 mm); bifurcated channels as the diameter grows; constant land with continuously varying channel width (65 % MTD) |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20205005682-slide8-nozzle.jpg`](ref-ntrs-20205005682-slide8-nozzle.jpg): S1 slide 8: the nozzle standing on its exit (captioned 40 in dia and 38 in height); profile scaled from it (S1; US-gov public domain)
- [`ref-ntrs-20205005682-slide8-inlet-channels.jpg`](ref-ntrs-20205005682-slide8-inlet-channels.jpg): S1 slide 8: inlet ring with the channel ends exposed in the groove below it; channel count from it (S1; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Stated: 40 in diameter and 38 in height (S1 slide 8 caption, S11, S12).
2. S1 slide 8's side photo (nozzle standing on its exit on a black background) was measured in pixels: the exit bead
   ring is the widest feature (567 px = 40 in), and the inlet ring's center line to the bead's widest line is 521 px
   (= 38 in). The bell's outer half-width was read every 50 px on both edges and scaled.
3. The inner wall is the outer surface less a 5.5 mm wall stack (1 mm hot wall from S12, 3 mm channel and 1.5 mm
   closeout, estimates), with a steeper expansion inside the inlet ring and shoulder, to an inlet bore of about
   290 mm read from the ring's inner edge.
4. The close-up on the same slide shows the channel ends in an open groove under the inlet ring: 11.2 px pitch near
   the middle on a ring of about 381 px radius gives about 214 channels (216 drawn), about as wide as their lands.
5. One bifurcation half way down (S12: channels bifurcate as the diameter grows) is plausible; channels are drawn
   on a 45 deg sector only. The open groove under the inlet ring exposes their ends as on the close-up; the aft
   manifold cavity in the exit bead is plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od_max` | 1016 mm | S1 slide 8, S11, S12: '40 in (1016 mm)' diameter (stated); on the photo it is the largest diameter, the bead ring at the exit end | +-0.5 in |
| `height` | 965.2 mm | S1, S11, S12: '38 in (965 mm)' (stated) | +-0.5 in |
| `px_od` | 567 px | S1 slide 8 photo (606 x 702 px): exit bead ring 567 px across (measured) | +-4 px |
| `px_h` | 521 px | S1 slide 8 photo: inlet-ring center line (y 79) to the exit bead's widest line (y 600), 521 px (measured) | +-6 px |
| `mm_px_r` | 1.7919 mm/px | derived: radial scale = 40 in / 567 px | +-1 % |
| `mm_px_z` | 1.8526 mm/px | derived: axial scale = 38 in / 521 px (3 % larger than the radial scale: the camera is above the nozzle and close to it) | +-2 % |
| `outer_profile` | see build.py  | S1 slide 8 photo: half-widths (px) of the outer surface every 50 px down the bell, measured on both edges and averaged, then scaled | +-2 % (+-8 mm) |
| `inlet_ring_od` | 339 mm | S1 slide 8 photo: inlet ring 189 px across (scaled) | +-3 % |
| `inlet_id` | 290 mm | S1 slide 8: inner edge of the inlet ring is 0.81 of its outer edge on the close-up and 0.89 on the side photo; 290 mm taken (scaled) | +-15 |
| `ring_h` | 40 mm | S1 slide 8 photo: inlet ring side about 20 px plus its top face (scaled) | +-8 |
| `groove_h` | 16 mm | S1 slide 8 close-up: open groove under the ring exposing the channel ends (scaled from the ring) | +-5 |
| `exit_id` | 897 mm | derived: the bell's inner wall extended through the exit bead at its last measured slope | +-3 % |
| `chan_count_inlet` | 216 count | S1 slide 8 close-up: channel ends under the inlet ring at an 11.2 px pitch on a 381 px ring radius, so 2 pi x 381 / 11.2 = 214; 216 drawn (counted/scaled) | +-8 % |
| `chan_count_exit` | 432 count | S12: channels bifurcate as the diameter grows (stated); one bifurcation half way down is plausible, not published | unknown |
| `z_bifurcate` | 480 mm | plausible: where the inlet channels reach about 5.7 mm wide | unknown |
| `chan_w_inlet` | 2.3 mm | S1 slide 8 close-up: channel ends and lands about equal at the inlet (pitch 4.6 mm at 216 channels; scaled) | +-0.6 |
| `hot_wall` | 1 mm | S12: LP-DED minimum wall 0.040 in (1 mm) (stated as typical; taken as the hot wall) | +-0.3 |
| `chan_h` | 3 mm | est. | unknown |
| `outer_wall` | 1.5 mm | est. | +-0.5 |
| `chan_w_after_split` | 2.56 mm | derived: 432 channels with the inlet land (2.8 mm) restored at the split (S12: constant land, varying width; each set is drawn at constant angular width) | follows the plausible layout |

## What the evidence pins down

- 40 in (1,016 mm) largest diameter and 38 in (965 mm) height (stated)
- photo profile: inlet ring about 339 mm across, bell 428 mm across near the top to 874 mm above the exit bead; inner exit about 897 mm; inlet-to-exit area ratio of this piece about 9.6
- about 216 channels at the inlet (counted from S1 slide 8's close-up, +-8 %)
- integral channels formed during deposition, no closeout; about 30 days of deposition; within 0.02 in (0.51 mm) of nominal after build (S11, S12)
- no bolt holes on the inlet ring (S1 slide 8 close-up)

## Still guessed

- inlet bore (+-15 mm) and the contour inside the ring
- channel height, outer wall and the bifurcation
- manifold design
- **Plausible, not from evidence:** 216 channels 2.3 mm wide at the inlet (constant angular width, about 4.8 mm at z = 480 mm), one bifurcation to 432 channels 2.6 mm wide; S12 says the real nozzles keep a constant land, vary the width and bifurcate as the diameter grows; channels drawn only on a representative 45 deg sector to keep the 1 m model light
- **Plausible, not from evidence:** inner contour inside the inlet ring and shoulder
- **Plausible, not from evidence:** aft manifold cavity in the exit bead ring
- **Plausible, not from evidence:** 3 mm channel height and 1.5 mm outer wall

## Model and FT-1

- Bounding box 1015.0 × 1015.5 × 965.2 mm, volume 21611.6 cm³ (170731.4 g in NASA HR-1 by handbook density; 57702.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0155x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0114 (up axis z, height 965.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0155 (up axis z, height 965.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0155 (up axis z, height 965.2 mm)
- Fine features: smallest wall 0.0155 mm at 0.0155 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.0356 mm at 0.0155 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 10 mm-tall ring sector of the inlet wall (about 100 mm of arc, 2.3 mm channels) on the T3 plate

## Printing it on FT-1

A 1 m nozzle: nothing close to whole on FT-1. A full-size 11 mm-tall, 100 mm arc of the wall with its channels on the
T3 plate shows the integral-channel cross section (FT-1 is a powder-bed machine, so this checks geometry, not the
DED process). NASA HR-1 is not an FT-1 alloy; 316L is the nearest stand-in.

## Notes

Channels are drawn on a 45 deg sector only; the rest of the wall is solid.
