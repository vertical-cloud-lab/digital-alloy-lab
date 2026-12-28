# NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzle for the 1.2K lbf LOX/GH2 workhorse (PH034): reconstruction

Water-cooled channel-wall nozzle extension tested on MSFC Test Stand 115 behind the 1.2K lbf GRCop-84 workhorse chamber (LOX/GH2, 750-800 psig, MR up to 6.7): the liner's water-jet-milled channels are closed out by laser-wire deposition with no filler, and EB-welded forward and aft manifolds feed them. Nozzle 1 (SS347) 4 starts, 160 s; nozzle 2 (Inconel 625) 9 starts, 880 s (S1, S4).

Catalog row `nasa-1k-lbf-gh2-lwdc-channel-nozzles` in [`../catalog.md`](../catalog.md). Process DED-wire-laser, material IN625. **Fidelity C**: the outer shape (12-lobe forward flange and bolt circle, straight conical body, aft manifold ring, coolant tube ring and the inlet and outlet tubes) is scaled from NASA's photo of a finished nozzle (S4 Fig. 8); the scale comes from the 1.2K chamber it bolts to (bore = the liner's 63.6 mm exit, cross-checked against that chamber's 181.8 mm aft flange, agreeing within 9 %), so sizes carry +-6 %; the inner cone, channels and manifold cavities are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-1k-lbf-gh2-lwdc-channel-nozzles.step`](nasa-1k-lbf-gh2-lwdc-channel-nozzles.step), [`nasa-1k-lbf-gh2-lwdc-channel-nozzles.stl`](nasa-1k-lbf-gh2-lwdc-channel-nozzles.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 3 hot-fire record; Figs. 31-32 |
| S4 | [Channel Wall Nozzle Manufacturing and Hot-Fire Testing Using a Laser Wire Direct Closeout Technique for Liquid Rocket Engines (AIAA-2018-4860, NTRS copy)](https://ntrs.nasa.gov/citations/20180006343) (NASA MSFC, 2018) | US-gov public domain | Table 1 nozzle configuration; TCA text (bolted to the aft end of the 1.2K GRCop-84 chamber); proof test over 1,800 psig; Fig. 8 photo of a finished nozzle (shape scaled from it); Figs. 6-11 |
| S5 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | Fig. 27: the 1.2K slip-jacket chamber whose exit is this nozzle's inlet (see nasa-grcop84-1-2k-workhorse-liners) |
| S6 | [1.2K GRCop-42 slip-jacket chamber reconstruction in this folder (nasa-grcop42-slip-jacket-liner-2k, grade C from a NASA figure)](../nasa-grcop42-slip-jacket-liner-2k/RECONSTRUCTION.md) (this repository, 2026-12) | derived from US-gov public domain figures | aft flange OD 181.8 mm, used as a cross-check of the photo scale |

Committed reference images (public domain or openly licensed only):

- [`ref-ntrs-20180006343-fig8-nozzle.jpg`](ref-ntrs-20180006343-fig8-nozzle.jpg): S4 Fig. 8: a finished LWDC nozzle (lobed forward flange, radial inlet tubes, aft coolant tube ring); the photo the shape is scaled from (S4; US-gov public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4 Fig. 8 shows a finished nozzle from above at about 24 deg (the lobed flange's ellipse is 0.41 as tall as wide).
   Widths were measured in pixels; heights were divided by cos 24 deg.
2. Scale: the forward bore (103 px) is the 1.2K liner's exit, 63.6 mm, in that liner's grade C reconstruction
   (0.617 mm/px); the lobed flange (323 px) bolts to the chamber's aft flange, 181.8 mm in the slip-jacket
   chamber's reconstruction (0.563 mm/px). The mean, 0.59 mm/px, is used (+-6 %).
3. Outer body: a straight cone from 101 mm just aft of the flange to 145 mm at the aft manifold, 84 mm long; aft
   manifold ring, a 3/8 in coolant tube ring and two outlet tubes; two radial inlet tubes near the flange.
4. Inside: a straight cone from the 63.6 mm inlet to an exit 4.9 mm inside the outer surface (est. wall stack), so
   about a 20 deg half angle and an exit area ratio near 19; 60 channels and manifold cavities are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `px_bore` | 103 px | S4 Fig. 8 (696 x 504 px): forward bore across, 103 px (measured) | +-3 px |
| `px_flange` | 323 px | S4 Fig. 8: lobed forward flange across the lobe tips, 323 px (measured) | +-4 px |
| `inlet_id` | 63.6 mm | the 1.2K liner's exit diameter in its grade C reconstruction (area ratio 4.2 on a 31.1 mm throat); S4: each nozzle bolted to the aft end of the 1.2K GRCop-84 chamber | +-3 % |
| `mm_per_px` | 0.59 mm/px | S4 Fig. 8 scale: bore 103 px = 63.6 mm gives 0.617 mm/px; lobed flange 323 px against the 1.2K chamber's 181.8 mm aft flange (S6) gives 0.563 mm/px; mean taken | +-6 % |
| `elev` | 24 deg | S4 Fig. 8: camera elevation from the flange ellipse (132 px tall, 323 px wide); heights divided by cos 24 deg | +-4 deg |
| `flange_t` | 6.4 mm | S4 Fig. 8: flange edge about 10 px (scaled); 1/4 in plate | +-1.5 |
| `flange_lobes` | 12 count | S4 Fig. 8: 12 bolt lobes (counted) | exact |
| `bolt_bc` | 165.2 mm | S4 Fig. 8: outermost bolt holes 280 px apart (scaled) | +-6 % |
| `bolt_hole` | 8.7 mm | S4 Fig. 8: holes about 15 px (scaled); 5/16 in bolts | +-1.5 |
| `lobe_r` | 12 mm | S4 Fig. 8: lobe radius about 20 px (scaled) | +-2 |
| `disk_r` | 76 mm | S4 Fig. 8: flange body between the lobes about 0.8 of the tip radius (scaled) | +-5 |
| `outer_r_top` | 50.7 mm | S4 Fig. 8: body just aft of the flange, half-width 86 px (scaled) | +-6 % |
| `outer_r_base` | 72.6 mm | S4 Fig. 8: body at the aft manifold, half-width 123 px (scaled) | +-6 % |
| `body_len` | 84 mm | S4 Fig. 8: flange to aft manifold 130 px, divided by cos 24 deg (scaled) | +-8 % |
| `aft_ring_t` | 8 mm | S4 Fig. 8: aft manifold ring about 12 px tall (scaled) | +-3 |
| `aft_ring_r` | 80 mm | S4 Fig. 8: aft manifold ring, half-width about 135 px (scaled) | +-6 % |
| `torus_r` | 102.9 mm | S4 Fig. 8: coolant tube ring 365 px across outside (scaled), less half the tube | +-6 % |
| `tube_od` | 9.5 mm | S4 Fig. 8: tubes about 16 px (scaled); 3/8 in tube | +-2 |
| `hot_wall` | 0.9 mm | est. | +-0.3 |
| `chan_h` | 2 mm | est. | unknown |
| `chan_w_inlet` | 1.5 mm | est. | unknown |
| `chan_count` | 60 count | plausible, not published | unknown |
| `exit_id` | 135.4 mm | derived: outer diameter at the aft manifold less a 4.9 mm wall stack (0.9 mm hot wall, 2 mm channel, 2 mm LWDC closeout, est.) | +-8 % |
| `eps_exit` | 19 - | derived: inlet area ratio 4.2 (the liner's exit) times (exit / inlet)^2 | +-15 % |
| `half_angle` | 20 deg | derived: straight cone from the inlet to the exit (the photo shows a straight conical exterior) | +-3 deg |

## What the evidence pins down

- inlet 63.6 mm (the 1.2K liner's exit, area ratio 4.2); S4: bolted to the aft end of the 1.2K chamber
- about 145 mm across the body at the aft manifold, 98 mm long, a 20 deg cone to an exit of about 135 mm (area ratio about 19)
- 12-lobe forward flange about 191 mm across the lobes, bolts on a 165 mm circle
- liner: forged CRES 347 (nozzle 1) or arc-deposited Inconel 625 (nozzle 2); channels water-jet milled; closeout by laser wire deposition (S4 Table 1)
- proof tested over 1,800 psig for 30 s (S4)

## Still guessed

- the photo scale (+-6 %)
- inner contour (a straight cone is assumed)
- channel layout
- manifold cavities
- **Plausible, not from evidence:** 60 water-jet-milled channels (1.5 mm wide at the inlet, 2 mm deep, 0.9 mm hot wall)
- **Plausible, not from evidence:** straight inner cone from the inlet to the exit
- **Plausible, not from evidence:** forward and aft manifold cavities and the tube bores
- **Plausible, not from evidence:** manifolds (EB-welded on the real part, S4) drawn integral

## Model and FT-1

- Bounding box 341.8 × 214.9 × 102.4 mm, volume 528.0 cm³ (4456.2 g in IN625 by handbook density; 1409.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.107x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.107 (up axis z, height 102.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.105 (up axis z, height 102.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0608 (up axis z, height 102.4 mm)
- Fine features: smallest wall 0.0967 mm at 0.107 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.161 mm at 0.107 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the inlet ring with the forward flange and manifold, cut to 11 mm tall (190 mm flange: a 60 deg sector on the T3 plate)

## Printing it on FT-1

About 190 mm across the flange lobes and 100 mm long: beyond FT-1 whole (scale about 0.2). A 60 deg sector of the
inlet end, 11 mm tall, with its 1.5 mm channels, fits the T3 plate. FT-1 is a powder-bed machine, so this checks
the channel geometry, not the LWDC process.
