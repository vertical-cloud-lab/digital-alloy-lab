# AAV hydrostatic steer unit PTO yoke shifter, steel, printed by DMLS (MCSC and JHU APL, 2017): reconstruction

Shift yoke in the AAV's steering drive: moved by the driver's linkage, it slides a collar that connects or disconnects the power take-off feeding the hydrostatic steer unit, which is disconnected when the vehicle is towed. MCSC and JHU APL redesigned it for AM, printed it in steel by DMLS and drove an AAV fitted with it at the Ladysmith, Va. test site in 2017 (S1).

Catalog row `usmc-aav-steel-yoke-shifter-dmls` in [`../catalog.md`](../catalog.md). Process LPBF (DMLS), redesigned for AM, material 17-4PH. **Fidelity D**: no photo, drawing or dimension of the yoke is public; S1 gives only its job (it engages and disengages the PTO input to the HSU). It is drawn as a generic shift yoke: a fork riding in a clutch-collar groove, on a hub that slides on a shift rail, with a roll-pin hole. The steel grade is not published; 17-4PH, a common DMLS steel for such parts, is assumed for the mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `usmc-aav-steel-yoke-shifter-dmls.step` and `usmc-aav-steel-yoke-shifter-dmls.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Marine Corps acquisition command ensures 3-D parts are safe, certified](https://www.dvidshub.net/news/printable/241029) (Marine Corps Systems Command (DVIDS), 2017-07-13) | US-gov public domain | the part and its job: 'The yoke shifter is part of an assembly actuated by the driver of the AAV, and engages and disengages the power take-off from providing input to the Hydrostatic Steer Unit' (disengaged when the AAV is towed); redesigned for AM and made by direct metal laser sintering with JHU APL; installed and driven at the AAV product director's Engineering Maintenance Test Site in Ladysmith, Virginia; 'an essential part to ensure the vehicle can steer and function properly'; the only photo shows Marines learning 3D printing |
| S2 | [Marine Corps acquisition command ensures 3-D parts are safe, certified (MCSC news)](https://www.marcorsyscom.marines.mil/News/News-Article-Display/Article/1246732/marine-corps-acquisition-command-ensures-3-d-parts-are-safe-certified/) (Marine Corps Systems Command, 2017-07-13) | US-gov public domain | the same release on MCSC's site, read through a browser on a university network on 2026-12-18 (the site refuses the runner); its two photos show a Marine calibrating a printer at a training course, not the yoke |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the function only. A shift yoke of this kind is a fork that rides in the groove of a sliding collar,
   on a hub fixed to a shift rail parallel to the shaft.
2. Drawn: a fork for a 94 mm collar groove (arms 14 mm wide, 8 mm thick, running 12 mm past the center line, with
   10 mm shoes at the tips), a 32 mm hub 40 mm long on a 16 mm rail with a 6 mm roll-pin hole, a web and two
   gussets standing in for the AM redesign.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `collar_d` | 94 mm | est.: groove diameter of a sliding clutch collar on a PTO input shaft of this class | +-35 % |
| `fork_w` | 14 mm | est.: radial width of the fork arms | +-30 % |
| `fork_t` | 8 mm | est.: fork thickness, the width of the collar groove it rides in | +-30 % |
| `arc_extra` | 12 mm | est.: the arms run about 12 mm past the collar's center line so the fork cannot jump off | +-50 % |
| `rail_offset` | 76 mm | est.: shift-rail axis from the shaft axis (rail just outside the collar) | +-30 % |
| `hub_od` | 32 mm | est.: hub on the shift rail | +-25 % |
| `hub_len` | 40 mm | est.: hub length along the rail, for a stable sliding fit | +-30 % |
| `rail_d` | 16 mm | est.: shift-rail bore | +-25 % |
| `pin_d` | 6 mm | est.: cross hole for a roll pin fixing the yoke to the rail | +-2 mm |
| `pad_t` | 10 mm | est.: thickened shoes at the fork tips, where the collar loads it | +-30 % |

## What the evidence pins down

- the part's job: shifting the PTO that drives the AAV's hydrostatic steer unit in and out (S1)
- steel, redesigned for AM and printed by DMLS with JHU APL; installed and driven on an AAV at the Ladysmith, Va. test site in 2017, the Marine Corps' first printed steel vehicle part (S1)

## Still guessed

- the geometry and size
- the steel grade
- how the driver's linkage connects
- **Plausible, not from evidence:** the whole shape: fork, shoes, hub, web and gussets (the AM redesign is not shown)
- **Plausible, not from evidence:** a rail-mounted yoke (it could instead pivot on a cross shaft, like a clutch release fork)
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 124.0 × 104.0 × 40.0 mm, volume 48.2 cm³ (376.3 g in 17-4PH by handbook density; 128.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.275x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis z, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.257 (up axis z, height 40.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 40.0 mm)
- Fine features: none flagged
- Full-size section that fits: the hub with its rail bore and pin hole and the web: about 40 x 32 x 40 mm, cut to 11 mm slices on T3

## Printing it on FT-1

At about 124 x 104 x 40 mm the yoke needs about 0.28x to fit the T3 plate whole (its 11 mm build height). Full size, one fork
arm with its shoe lies flat within the T3 plate's 11 mm height (the fork is 8-10 mm thick), and the hub can be
printed upright on the D40 plate if cut to 15 mm.
