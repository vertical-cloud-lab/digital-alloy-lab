# Gunner's ratchet (M242 gun service multitool, ASLAV), cold-spray printed by the Australian Army's 1CSSB, Mount Bundey 2020: reconstruction

Hand tool for servicing the M242 25 mm chain gun on the Australian Light Armoured Vehicle: a ratchet socket at one end and an open-end jaw at the other. It takes part in no firing function. 1CSSB designed a replacement, printed it on the WarpSPEE3D in under an hour and finished it on CNC during the 2020 Mount Bundey trial, which showed it could be replaced on demand in the field (S1).

Catalog row `aslav-m242-gunners-ratchet-spee3d-1cssb-2020` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), finished on CNC, material Not stated (dark gray as-sprayed metal). **Fidelity C**: outline read from SPEE3D's face-on photo of the printed ratchet held in a hand (S1), scaled from the gripping fingers (about 0.33 mm/px, +-15 %). The thickness, the jaw angle and the bores under the ratchet insert are not visible and are estimates; the alloy is not published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aslav-m242-gunners-ratchet-spee3d-1cssb-2020.step`](aslav-m242-gunners-ratchet-spee3d-1cssb-2020.step), [`aslav-m242-gunners-ratchet-spee3d-1cssb-2020.stl`](aslav-m242-gunners-ratchet-spee3d-1cssb-2020.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Australian Army proves metal 3D printing can strengthen sovereign capability](https://www.spee3d.com/australian-army-proves-metal-3d-printing-can-strengthen-sovereign-capability/) (SPEE3D, 2020-09-04) | copyrighted, cited only (photos kept out of the repo) | 'In one of the case studies during the trial, the team printed a Gunner's ratchet. This specialised multitool is currently used by Defence in the service of the M242 Australian Light Armoured Vehicle Machine Gun'; 'The 1CSSB design was 3D printed in under an hour'; photo (800 x 1067 px) of the printed ratchet held upright in a bare hand, read for the outline and scaled from the fingers; a second photo shows it being finished on a CNC machine |
| S2 | [Australian Army push engineering boundaries in their latest metal 3D printing field trial](https://www.defence.gov.au/news-events/releases/2020-08-18/australian-army-push-engineering-boundaries-their-latest-metal-3d-printing-field-trial) (Australian Department of Defence, 2020-08-18) | copyrighted, cited only | trial context, read from its Internet Archive copy (the page refuses the runner): 1CSSB's second WarpSPEE3D deployment, 17 to 28 August 2020, with a field machine shop for post-print machining and heat treatment; it does not name the ratchet |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo shows the tool face-on, held upright in a bare hand. Its outline is read at about a dozen heights
   (head about 155 px across, neck about 120 px, grip about 85 px, jaw end about 235 px, total about 835 px), and
   drawn as a spline mirrored about the shank axis.
2. Scale: the three gripping fingertips stack at about 62-65 px, and a curled adult finger is about 18-20 mm wide,
   so about 0.31 mm/px; the 19 mm-class socket agrees. 0.33 mm/px is taken (+-15 %), for a tool 275.6 mm
   long. Nail widths would read larger (about 0.45 mm/px), but they are foreshortened.
3. The jaw (about 26 mm across the tips, 28 mm deep) is turned 15 deg, the usual open-end offset. The two holes,
   the oval insert seat and a through bore for the ratchet mechanism are placed from the photo; the commercial
   insert and socket are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 275.6 mm | S1, about 835 px from the jaw tips to the top of the head at 0.33 mm/px (finger pitch about 62-65 px for an 18-20 mm finger) — sets the scale of the rest | +-15 % |
| `head_d` | 51.2 mm | S1, the rounded ratchet head about 155 px across | +-15 % |
| `shank_w_grip` | 28.1 mm | S1, the shank about 85 px wide at the grip | +-15 % |
| `shank_w_neck` | 39.6 mm | S1, about 120 px where the head narrows into the shank | +-15 % |
| `jaw_head_w` | 77.5 mm | S1, the jaw end about 235 px across at its widest | +-15 % |
| `jaw_opening` | 26.4 mm | S1, the open-end jaw about 80 px wide at the tips — the fastener it fits is not published | +-20 % |
| `jaw_depth` | 28.1 mm | S1, about 85 px from the tips to the bottom of the jaw | +-20 % |
| `jaw_angle` | 15 deg | est.: the usual 15 deg open-end offset; S1 shows the jaw turned slightly off the shank axis | +-10 deg |
| `hole_d` | 8.2 mm | S1, two small holes with brass-colored rims about 25 px across | +-25 % |
| `hole_pitch` | 52.8 mm | S1, the two holes about 160 px apart, either side of the jaw | +-15 % |
| `hole_y` | 34.6 mm | S1, the holes about 105 px above the jaw tips | +-20 % |
| `insert_l` | 41.2 mm | S1, the black oval ratchet insert about 125 px long | +-15 % |
| `insert_w` | 28.1 mm | S1, the insert about 85 px wide | +-15 % |
| `insert_depth` | 3 mm | est.: a shallow seat for the insert's plate | +-2 mm |
| `drive_bore` | 18 mm | est.: a through bore for the ratchet mechanism under the 19 mm-class socket (S1) | +-5 mm |
| `thickness` | 10 mm | est.: a flat wrench of this length; S1's view is face-on, so the thickness is hidden (the visible edge band suggests about 8-14 mm) | +-40 % |
| `edge_chamfer` | 1.5 mm | S1, a darker band along the edges read as a machined edge break | +-1 mm |

## What the evidence pins down

- a flat wrench about 3 hand-breadths long: a rounded head carrying a commercial ratchet insert (black oval plate and 12-point socket), a tapering shank, and a widened jaw end with an open-end jaw flanked by two small holes (S1)
- printed in under an hour and finished on CNC (S1)
- designed by 1CSSB to replace the in-service tool, which is costly and slow to source (S1)

## Still guessed

- the alloy (dark gray as sprayed: stainless steel or aluminum)
- the thickness
- the fastener the jaw fits
- what the brass-rimmed holes hold (pins, inserts or lightening holes)
- **Plausible, not from evidence:** the 10 mm thickness
- **Plausible, not from evidence:** the 15 deg jaw offset
- **Plausible, not from evidence:** the insert seat depth and the drive bore
- **Plausible, not from evidence:** a plain edge chamfer in place of the darker edge band

## Model and FT-1

- Bounding box 77.5 × 275.6 × 10.0 mm, volume 99.4 cm³ (None g in Not stated (dark gray as-sprayed metal) by handbook density; 265.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.392x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.392 (up axis z, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.13 (up axis x, height 77.5 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0754 (up axis x, height 77.5 mm)
- Fine features: none flagged
- Full-size section that fits: the jaw end, about 78 x 47 x 10 mm, flat on the T3 plate

## Printing it on FT-1

At about 275.6 x 77.5 x 10 mm the tool doesn't fit FT-1's beds whole, but it
is flat and only 10 mm thick, so full-size pieces lie flat on the T3 plate: the jaw end with the open-end jaw
and both holes (about 78 x 47 x 10 mm), and the ratchet head with its insert seat and drive bore (about 51 x 46 x
10 mm). The real tool is cold-sprayed and CNC finished in an unstated alloy; an LPBF copy in 316L or AlSi10Mg tests
the outline, the jaw and the hole positions.
