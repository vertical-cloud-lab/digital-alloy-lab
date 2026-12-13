# NASA MSFC laser wire direct closeout (LWDC) channel-wall nozzle for the 1.2K lbf LOX/GH2 workhorse (PH034): reconstruction

Water-cooled channel-wall nozzle extension tested on MSFC Test Stand 115 behind the 1.2K lbf GRCop-84 slip-jacket chamber (LOX/GH2, 750-800 psig, MR up to 6.7): the liner's water-jet-milled channels are closed out by laser-wire deposition with no filler, and EB-welded forward and aft manifolds feed them. Nozzle 1 (SS347) 4 starts, 160 s; nozzle 2 (Inconel 625) 9 starts, 880 s (S1, S4).

Catalog row `nasa-1k-lbf-gh2-lwdc-channel-nozzles` in [`../catalog.md`](../catalog.md). Process DED-wire-laser, material IN625. **Fidelity D**: the inlet follows from the 1.2K chamber it bolts to (S4, and that chamber's grade C reconstruction); the exit area ratio, length, channel layout and manifolds are not published and are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`nasa-1k-lbf-gh2-lwdc-channel-nozzles.step`](nasa-1k-lbf-gh2-lwdc-channel-nozzles.step), [`nasa-1k-lbf-gh2-lwdc-channel-nozzles.stl`](nasa-1k-lbf-gh2-lwdc-channel-nozzles.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive Manufacturing of Liquid Rocket Engine Combustion Devices: A Summary of Process Developments and Hot-Fire Testing Results (AIAA-2018-4625)](https://ntrs.nasa.gov/citations/20180006344) (NASA MSFC, 2018) | US-gov public domain | Table 3 hot-fire record; Figs. 31-32 |
| S4 | [Channel Wall Nozzle Manufacturing and Hot-Fire Testing Using a Laser Wire Direct Closeout Technique for Liquid Rocket Engines (AIAA-2018-4860, NTRS copy)](https://ntrs.nasa.gov/citations/20180006343) (NASA MSFC, 2018) | US-gov public domain | Table 1 nozzle configuration; TCA text (bolted to the aft end of the 1.2K GRCop-84 slip-jacket chamber); proof test over 1,800 psig; Figs. 6-9 |
| S5 | [Development and Hot-fire Testing of Additively Manufactured Copper Combustion Chambers (AIAA-2017-4670)](https://ntrs.nasa.gov/citations/20170008950) (NASA MSFC / GRC, 2017) | US-gov public domain | Fig. 27: the 1.2K slip-jacket chamber whose exit is this nozzle's inlet (see nasa-grcop84-1-2k-workhorse-liners) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The inlet is the 1.2K slip-jacket liner's exit from its reconstruction (S5 Fig. 27 scaled from the stated 2.25 in
   bore): 63.6 mm, area ratio 4.2 on a 31.1 mm throat.
2. Exit area ratio 16 and a 150 mm quadratic-Bezier bell (24 deg to 9 deg) are estimates.
3. Wall: 0.9 mm hot wall, 2 mm channels, 2 mm closeout (estimates); 60 channels; manifolds at both ends.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `Dt` | 31.07 mm | 1.2K workhorse liner reconstruction (S5 Fig. 27 scaled from the stated 2.25 in bore) | +-3 % |
| `inlet_id` | 63.6 mm | the liner's exit diameter in the same reconstruction (area ratio 4.2); S4: the nozzle bolts to the aft end of that chamber | +-3 % |
| `eps_exit` | 16 - | est.: plausible for a sea-level-tested extension at 750-800 psig (Pc/Pa about 55) | +-5 |
| `inlet_angle` | 24 deg | est.: continues the liner's 26 deg divergence | +-4 deg |
| `exit_angle` | 9 deg | est. | +-4 deg |
| `length` | 150 mm | est.: plausible bell length for this area ratio | +-40 |
| `hot_wall` | 0.9 mm | est. | +-0.3 |
| `chan_h` | 2 mm | est. | unknown |
| `outer_wall` | 2 mm | est.: LWDC closeout and jacket | +-1 |
| `chan_w_inlet` | 1.5 mm | est. | unknown |
| `chan_count` | 60 count | plausible, not published | unknown |
| `manifold_w` | 10 mm | est. | +-4 |
| `manifold_h` | 8 mm | est. | +-3 |
| `flange_od` | 110 mm | est.: bolted to the chamber's aft ring (S4) | +-15 |
| `flange_t` | 10 mm | est. | +-3 |
| `bolts` | 12 count | est. | +-4 |
| `bolt_hole` | 6.6 mm | est.: M6 / 1/4 in bolts |  |

## What the evidence pins down

- inlet 63.6 mm, the 1.2K liner's exit (area ratio 4.2): S4 says each nozzle bolted to the aft end of the 1.2K GRCop-84 slip-jacket chamber
- liner: forged CRES 347 (nozzle 1) or arc-deposited Inconel 625 (nozzle 2); channels water-jet milled; closeout by laser wire deposition (S4 Table 1)
- proof tested over 1,800 psig for 30 s (S4)

## Still guessed

- everything downstream of the inlet
- **Plausible, not from evidence:** exit area ratio 16 and the bell shape
- **Plausible, not from evidence:** 60 water-jet-milled channels (1.5 mm wide at the inlet, 2 mm deep, 0.9 mm hot wall) and the LWDC closeout thickness
- **Plausible, not from evidence:** manifolds (EB-welded on the real part, S4) drawn integral
- **Plausible, not from evidence:** flange and bolt pattern

## Model and FT-1

- Bounding box 146.5 × 146.6 × 150.5 mm, volume 269.1 cm³ (2271.0 g in IN625 by handbook density; 718.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.103x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0752 (up axis x, height 146.22 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.103 (up axis x, height 146.22 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.103 (up axis x, height 146.22 mm)
- Fine features: smallest wall 0.0923 mm at 0.103 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.154 mm at 0.103 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the inlet ring with the forward flange and manifold, cut to 11 mm tall (110 mm OD exceeds T3's 47 mm depth, so a 90 deg sector)

## Printing it on FT-1

About 150 mm long and 140 mm across at the exit: beyond FT-1 whole (scale about 0.10). A 90 deg sector of the inlet
end, 11 mm tall, with its 1.5 mm channels, fits the T3 plate. FT-1 is a powder-bed machine, so this checks the
channel geometry, not the LWDC process.
