# AECC minimalist lightweight micro turbojet, 160 kgf class, mostly printed (static structure): reconstruction

A small expendable-class turbojet for target drones (and, AECC suggests, other military drones), developed by the Aero Engine Corporation of China with most of its mass printed: all rotating parts and components making up over three quarters of its weight (S2). It first flew in Inner Mongolia to 4,000 m in mid-2025 (S3) and later powered a target drone for 30 minutes at 6,000 m and Mach 0.75 (S1, S2).

Catalog row `aecc-3d-printed-turbojet-drone` in [`../catalog.md`](../catalog.md). Process metal AM (process not disclosed; LPBF assumed), material IN718. **Fidelity D**: only the thrust class (160 kgf), the printed share (all rotating parts and over 3/4 of the weight) and flight data are published (S2, S3); the engine is drawn as a generic single-spool turbojet of that class, sized from a commercial engine of the same thrust (S4).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`aecc-3d-printed-turbojet-drone.step`](aecc-3d-printed-turbojet-drone.step), [`aecc-3d-printed-turbojet-drone.stl`](aecc-3d-printed-turbojet-drone.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Chinese 3D printed turbojet engine offers new power option for military drones](https://scmp.com/news/china/science/article/3332792/chinese-3d-printed-turbojet-engine-offers-new-power-option-military-drones) (South China Morning Post, 2025) | copyrighted, cited only | the catalog row: flight on a target drone, 30 min to 6,000 m at Mach 0.75 |
| S2 | [China's 3D-printed micro turbojet engine completes flight test (Xinhua)](https://www.chinadaily.com.cn/a/202511/14/WS69168e89a310d6866eb297a0.html) (China Daily, 2025-11-14) | copyrighted, cited only | 160 kg thrust class; all rotating parts and components making up over three quarters of the engine's weight are 3D printed; 30 min flight to 6,000 m at Mach 0.75 (search summary) |
| S3 | [A 3D printed micro turbojet takes to the skies in China](https://www.3dnatives.com/en/a-3d-printed-micro-turbojet-takes-to-the-skies-in-china-100720254/) (3Dnatives, 2025-07) | copyrighted, cited only | 'Minimalist Lightweight Micro Turbojet', maiden flight in Inner Mongolia to 4,000 m, maximum thrust 160 kg, topology optimization used; process and material not disclosed |
| S4 | [PBS TJ150 jet engine (reference engine of the same thrust class)](https://www.pbs.cz/en/Aerospace/Aircraft-Engines/Jet-Engine-PBS-TJ150) (PBS Aerospace, c. 2024) | copyrighted, cited only | class reference only: 1,500 N, 272 mm outer diameter, 520 to 636 mm long and 17.1 to 19.6 kg depending on variant (PBS pages and data sheet, via search summary) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The sources give the thrust class (160 kgf, about 1.57 kN), the printed share and flight data, and say topology
   optimization was used; no dimension, process or alloy is public.
2. The engine is drawn as the static printed structure of a generic single-spool centrifugal turbojet of that class:
   270 mm casing (like the 1.5 kN PBS TJ150, S4), 620 mm long, 1.5 mm walls, a 23-vane diffuser ring, a 17-vane
   nozzle-guide-vane ring, intake and exhaust struts, all one solid as a printed casing could be.
3. The rotating parts are left out (they would be separate solids). Treat the model as the right class of part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 1569 N | S2, S3 (stated): 160 kgf thrust class |  |
| `printed_share` | 0.75 - | S2 (stated): over three quarters of the weight printed, incl. all rotating parts |  |
| `case_od` | 270 mm | est.: same class as the PBS TJ150 (S4, 272 mm) | +-20 % |
| `length` | 620 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; the PBS TJ150 (S4) is 520 to 636 mm long | +-25 % |
| `wall` | 1.5 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; printed nickel-alloy casing wall | +-0.5 |
| `inlet_hub_d` | 70 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; front bearing housing | +-25 % |
| `n_inlet_struts` | 4 - | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value |  |
| `diff_r_in` | 92 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; diffuser vane ring inner radius (compressor tip about 85 mm) | +-20 % |
| `n_diff_vanes` | 23 - | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value |  |
| `vane_t` | 1.6 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value | +-0.5 |
| `tunnel_d` | 64 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; shaft tunnel | +-25 % |
| `ngv_r_in` | 62 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value; nozzle guide vanes, turbine tip about 100 mm radius | +-20 % |
| `ngv_r_out` | 102 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value | +-20 % |
| `n_ngv` | 17 - | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value |  |
| `nozzle_exit_d` | 190 mm | est.: sized for a 160 kgf (1.57 kN) single-spool turbojet with a centrifugal compressor; no published value | +-20 % |

## What the evidence pins down

- 160 kgf thrust class (S2, S3)
- over 3/4 of the engine's weight printed, including every rotating part (S2)
- topology optimization used (S3)

## Still guessed

- every dimension (about 270 mm x 620 mm, from the PBS TJ150's class)
- the compressor type and stage counts
- alloys
- wall and ring thicknesses: the drawn static structure is 1.89 L, 15.5 kg in IN718, against 17 to 20 kg for a whole 1.5 kN engine (S4), so the real printed walls are likely thinner or partly lighter alloys
- **Plausible, not from evidence:** the whole layout: bellmouth casing, four intake struts and front bearing hub, 23-vane diffuser ring, shaft tunnel, 17-vane nozzle-guide-vane ring, exhaust cone on four struts
- **Plausible, not from evidence:** IN718 and LPBF: AECC has not disclosed the process or the alloy (S3)
- **Plausible, not from evidence:** the rotating parts (compressor wheel, turbine wheel, shaft), which S2 says are printed, are not drawn

## Model and FT-1

- Bounding box 620.0 × 281.7 × 281.9 mm, volume 1893.1 cm³ (15504.6 g in IN718 by handbook density; 5054.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0532x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.039 (up axis y, height 281.73 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0532 (up axis y, height 281.73 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0313 (up axis z, height 281.87 mm)
- Fine features: smallest wall 0.0798 mm at 0.0532 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: one sector of the diffuser vane ring (about 40 mm axial, 3 vanes) or an 11 mm ring slice through the NGVs, both full size on the T3 plate

## Printing it on FT-1

At about 280 x 280 x 620 mm the engine is far beyond FT-1. Print a full-size 11 mm-tall sector of a vane ring (vanes
1.6 to 2.4 mm thick between 1.5 mm walls) on the T3 plate to test thin-vane quality; a whole engine at FT-1 scale
would make every wall sub-resolution.
