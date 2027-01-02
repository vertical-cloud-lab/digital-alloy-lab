# SLM A357 aluminum solid target holder for an IBA Cyclone 18/18 cyclotron (Sir Charles Gairdner Hospital, Perth; 64Cu production): reconstruction

Holds the electroplated target (64Ni on a 15 mm Au foil) at the end of a pneumatic shuttle on an IBA Cyclone 18/18 cyclotron, with the beam degraded from 18 to 11.5 MeV, so that a hospital can make the PET radionuclide 64Cu. Water reaches the back of the target through two 45 deg channels; a thermocouple on the axis touches the target; the body floats in two ceramic bearings with a lead ballast that turns the water ports level. S1 replaced it with a sterling silver copy for 2.2 times the thermal conductivity.

Catalog row `scgh-perth-a357-slm-cyclotron-solid-target-holder` in [`../catalog.md`](../catalog.md). Process SLM on a ReaLizer, annealed 500 C for 4 h and furnace cooled; O-ring grooves, thermocouple hole and target seat machined, material A357 cast aluminum alloy (Al-7Si-0.6Mg). **Fidelity C**: Every size is scaled from S1's section drawing (Fig. 1), set at 10.6 px/mm by two sizes S1 states and the drawing shows (the 10 mm collimator bore and the 15 mm Au foil, which agree within 3 %). The fins come from Fig. 4b's photo and its 5 mm scale bar. Their slot behind the target, and the holder being one piece from the rear shaft to the head, are inferred (S1's Fig. 2 draws its sterling silver successor as one piece).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`scgh-perth-a357-slm-cyclotron-solid-target-holder.step`](scgh-perth-a357-slm-cyclotron-solid-target-holder.step), [`scgh-perth-a357-slm-cyclotron-solid-target-holder.stl`](scgh-perth-a357-slm-cyclotron-solid-target-holder.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Enhancement and Validation of a 3D-Printed Solid Target Holder at a Cyclotron Facility in Perth, Australia (Instruments 3 (2019) 12)](https://doi.org/10.3390/instruments3010012) (Chan S, Cryer D, Price RI (Sir Charles Gairdner Hospital; University of Western Australia), 2019-02) | CC BY 4.0 | read in full on the publisher's open page: the earlier holder was SLM-printed in A357 on a ReaLizer and annealed 500 C / 4 h; Fig. 1 is a section of the A357 target assembly, with the 10 mm graphite collimator, the 15 mm Au target foil (sec. 2), the 8 mm ID water lines, two ceramic bearings and a lead ballast; Fig. 4b photographs the A357 holder's water cavity with a 5 mm scale bar; the O-ring grooves, the thermocouple hole and the target seat were machined after printing |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Fig. 1 is a section of the A357 target assembly. It is scaled at 10.6 px/mm from two sizes S1 states: the 10 mm
   collimator bore (108 px) and the 15 mm Au foil (157 px); the two ceramic bearings then read 55.7 x 12.3 mm, close to a
   standard 6006 bearing (30 x 55 x 13 mm).
2. The holder is traced as a 27 mm shaft that runs in the bearings (thermocouple sleeve bore from the rear, a flat pocket
   for the lead ballast underneath), a 53 mm flange, and a 33.6 mm head that ends in a 2.45 mm rim around a 16.6 mm
   pocket for the foil and the Nb cover. Inside the head is a stepped coaxial cavity (26.4 then 16 mm) that stops 7 mm
   behind the target seat.
3. Two 11.5 mm channels run at 45 deg from water ports on the head's surface, between two O-ring grooves, to flats 10 mm
   from the axis just behind the seat. Fig. 4b shows a row of 11 fins at the end of a channel (about 0.3 mm thick at 0.85
   mm on its 5 mm scale bar); they are placed in a 3 mm slot, 1.5 mm behind the target, that joins the two channel ends, the
   middle fin lying in Fig. 1's section plane.
4. A 1.6 mm bore for the 1.5 mm thermocouple runs along the axis from the sleeve bore to the target seat.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `scale` | 10.6 px/mm | S1 Fig. 1 (scaled): the 10 mm collimator bore spans 108 px and the 15 mm Au foil 157 px (10.8 and 10.5 px/mm); their mean is used | +-2 % |
| `foil_d` | 15 mm | S1 sec. 2 (stated): Au foil 125 um thick, 15 mm across, with a 7 mm Ni layer | exact |
| `len_total` | 83.3 mm | S1 Fig. 1 (scaled): rear end to the front rim, 883 px | +-2 % |
| `shaft_d` | 27 mm | S1 Fig. 1 (scaled): rear shaft between the two ceramic bearings, 285 px (its top edge is drawn 1.1 mm nearer the axis than its bottom edge; modeled round) | +-0.6 mm |
| `shaft_len` | 45.6 mm | S1 Fig. 1 (scaled): rear end (x 567 px) to the flange (x 1050 px) | +-1 mm |
| `flange_d` | 53 mm | S1 Fig. 1 (scaled): flange 559 px tall | +-1 mm |
| `flange_t` | 2.1 mm | S1 Fig. 1 (scaled): flange 22 px thick | +-0.3 mm |
| `head_d` | 33.6 mm | S1 Fig. 1 (scaled): head between the shuttle's walls, 356 px | +-0.7 mm |
| `head_len` | 33.2 mm | S1 Fig. 1 (scaled): flange to the target seat, 352 px | +-0.7 mm |
| `pocket_d` | 16.6 mm | S1 Fig. 1 (scaled): rim bore around the foil, 176 px; holds the 15 mm foil and the Nb cover | +-0.4 mm |
| `rim_h` | 2.45 mm | S1 Fig. 1 (scaled): front rim 26 px proud of the target seat | +-0.3 mm |
| `cav1_d` | 26.4 mm | S1 Fig. 1 (scaled): rear step of the coaxial cavity in the head, 280 px | +-0.6 mm |
| `cav1_len` | 8.4 mm | S1 Fig. 1 (scaled): 89 px | +-0.3 mm |
| `cav2_d` | 16 mm | S1 Fig. 1 (scaled): front step of the coaxial cavity, 170 px | +-0.4 mm |
| `cav2_len` | 17.6 mm | S1 Fig. 1 (scaled): 187 px; it stops 7.0 mm behind the target seat | +-0.4 mm |
| `ch_d` | 11.5 mm | S1 Fig. 1 (scaled): the 45 deg water channel's walls are 172 px apart along the axis (11.5 mm square to it); Fig. 4b's round view down the channel reads about 12.6 mm on its 5 mm scale bar | +-0.8 mm |
| `ch_angle` | 45 deg | S1 Fig. 1 (scaled): both channel walls run at 43-46 deg to the beam axis, matching the 45 deg water fittings | +-2 deg |
| `ch_end_r` | 10 mm | S1 Fig. 1 (scaled): each channel ends on a flat 106 px from the axis, just outside the target pocket, and its front wall reaches the target seat plane | +-0.3 mm |
| `ch_axis_x` | -8.58 mm | S1 Fig. 1 (scaled): where the channel axis meets the 10 mm flat, measured from the target seat | +-0.5 mm |
| `groove_w` | 2.6 mm | S1 Fig. 1 (scaled): two O-ring grooves on the head, 25-30 px wide, one each side of the water port (S1: O-ring grooves machined after printing) | +-0.3 mm |
| `groove_dp` | 1.65 mm | S1 Fig. 1 (scaled): 17.5 px deep | +-0.2 mm |
| `tc_d` | 1.6 mm | S1 sec. 2 (stated): type-K thermocouple 1.5 mm across, on the axis, touching the target; bore drawn about 17 px inside its outlines | +-0.2 mm |
| `tc_sleeve_d` | 6.4 mm | S1 Fig. 1 (scaled): thermocouple sleeve bore at the rear, 68 px | +-0.3 mm |
| `tc_sleeve_len` | 28.2 mm | S1 Fig. 1 (scaled): 299 px from the rear end | +-0.5 mm |
| `ballast_len` | 13.1 mm | S1 Fig. 1 (scaled): flat pocket for the lead ballast under the shaft, 139 px long | +-0.5 mm |
| `ballast_dp` | 3.1 mm | S1 Fig. 1 (scaled): pocket floor 33 px above the shaft's underside | +-0.4 mm |
| `fin_n` | 11 - | S1 Fig. 4b (counted): a row of 11 thin fins seen at the end of the A357 holder's water channel | +-1 |
| `fin_t` | 0.3 mm | S1 Fig. 4b (scaled on its 5 mm bar): fins about 0.3 mm thick | +-0.1 mm |
| `fin_pitch` | 0.85 mm | S1 Fig. 4b (scaled on its 5 mm bar): about 0.85 mm apart | +-0.1 mm |
| `fin_slot` | 3.0 deep, 1.5 behind the seat mm | guessed: the fins are placed in a slot behind the target that joins the two channel ends, so water crosses the back of the target; the section plane cuts the middle fin, which is why Fig. 1 shows that region solid; 3 mm deep so every passage meets both channels | placement guessed |

## What the evidence pins down

- 10 mm collimator and 15 mm Au foil, which set the drawing scale (S1)
- A357 by SLM on a ReaLizer, annealed 500 C / 4 h (S1 sec. 2)
- type-K thermocouple 1.5 mm on the axis, touching the target (S1)
- a row of thin fins at the end of the water channel (S1 Fig. 4b)
- O-ring grooves, thermocouple hole and target seat machined after printing (S1)

## Still guessed

- the fin slot's depth and exact place, and the fins' length
- how the coaxial cavity joins the water path (Fig. 1 shows it apart from the two channels; modeled closed except for the thermocouple bore)
- the ballast pin hole
- everything out of the section plane (the part is modeled as turned about the beam axis except the channels, slot and ballast pocket)
- **Plausible, not from evidence:** one piece from the rear shaft to the head, as S1 draws the SS925 successor (Fig. 1 shades the head and the shaft differently)
- **Plausible, not from evidence:** fin slot 3 mm deep, 1.5 mm behind the target seat, joining the two channel ends
- **Plausible, not from evidence:** round shaft (the drawing's top and bottom edges differ by 1.1 mm)
- **Plausible, not from evidence:** 0.4 mm chamfers, 1.5 mm rear fillet

## Model and FT-1

- Bounding box 83.3 × 53.0 × 53.0 mm, volume 49.0 cm³ (None g in A357 cast aluminum alloy (Al-7Si-0.6Mg) by handbook density; 130.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.283x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.208 (up axis z, height 52.98 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.283 (up axis z, height 52.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.236 (up axis y, height 53.0 mm)
- Fine features: smallest wall 0.3 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.0849 mm at 0.283 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.55 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.156 mm at 0.283 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the head's front 11 mm (rim, target pocket, fin slot and the ends of both channels), 33.6 mm round, standing on its rear face on D40

## Printing it on FT-1

The whole holder is 83 x 53 x 53 mm, too big for any FT-1 bed. The front 11 mm of the head is 33.6 mm round and fits D40
standing up: it holds the target pocket, the 3 mm fin slot behind it with eleven 0.3 mm fins and 0.55 mm passages, and
the ends of both 45 deg channels, the features S1 found hard to clear and finish in SLM A357 (Fig. 4b). Aluminum is one
of FT-1's alloys, so the piece is the same alloy family as the original.
