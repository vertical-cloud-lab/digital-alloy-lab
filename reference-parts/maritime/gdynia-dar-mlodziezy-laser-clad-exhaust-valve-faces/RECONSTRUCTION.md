# Exhaust valves with laser-clad cobalt-base faces in the AL 20/24 engine of the sail training ship Dar Młodzieży (L12 sound after 3,000 h; N failed after 2,000 h; 2007-2009): reconstruction

Exhaust valve of a ship's four-stroke diesel engine: its face seals against the seat insert in the cylinder head and runs in hot, corrosive exhaust gas, which wears and burns it (S1, S2).

Catalog row `gdynia-dar-mlodziezy-laser-clad-exhaust-valve-faces` in [`../catalog.md`](../catalog.md). Process Laser cladding (DED) of cobalt-base powder on the valve face with a 2.3 kW diode laser (three sublayers of two tracks), ground to 1.2 mm at 30 degrees, material HSLA steel. **Fidelity D**: S1 and S2 give the engine's 200 mm bore, the 30 degree face and the 1.2 mm layer but no size of the valve itself, so a typical exhaust valve for that bore is drawn (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `gdynia-dar-mlodziezy-laser-clad-exhaust-valve-faces.step` and `gdynia-dar-mlodziezy-laser-clad-exhaust-valve-faces.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The Impact of Material Selection on Durability of Exhaust Valve Faces of a Ship Engine – A Case Study (Bazychowska, Smoleńska and Kończewicz)](https://doi.org/10.12913/22998624/124074) (Advances in Science and Technology Research Journal 14 (3), 2020) | open access; cited only | valve faces clad with two cobalt-base alloys (L12, Stellite 12 type; N, similar to Stellite 21) by the HPDL ROFIN DL020 diode laser; faces ground at 30 degrees; 'The thickness of the welded layer after grinding was 1.2 mm'; 'Both valves were installed in the ship's engine'; the engine 'AL 20/24 on the ship Dar Młodzieży': 'in-line engine, 8-cyliners; cylinder diameter 200 mm; piston stroke 240 mm', 136 kW per cylinder; installed 27 October 2007 (engine log books 102 to 113); 'After 2000 hours of operation, the valve marked N was damaged. The valve marked L12 showed no damage and was in operation for the next 1000 hours' |
| S2 | [Failure analysis of the exhaust valve face in diesel marine engine (Smoleńska and Kończewicz)](https://doi.org/10.2478/v10077-010-0006-0) (Advances in Materials Science 10 (2), 2010) | open access; cited only | the failed valve 'was damaged after 2000 hours of service'; valve head of X40CrSiMo10-2 steel; cladding by a high power diode laser at 1.0 kW, three sublayers of two tracks each, about 6 mm wide; cobalt-base powder |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

One profile revolved about the valve axis: flat combustion face, margin, a 30 degree seat face (the stated angle), a straight tulip neck and the stem. Every size is scaled from the stated 200 mm bore. The clad layer (1.2 mm after grinding) is part of the drawn face.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 200 mm | S1 stated: cylinder diameter 200 mm (the engine's bore; not drawn) | stated |
| `face_angle` | 30 deg | S1 stated: faces ground at 30 degrees | stated |
| `clad_t` | 1.2 mm | S1 stated: clad layer 1.2 mm thick after grinding (not drawn separately) | stated |
| `head_d` | 66 mm | est.: about a third of the 200 mm bore, for a four-valve head | +-15 % |
| `margin` | 3 mm | est.: margin (edge) thickness of the head | +-40 % |
| `face_w` | 8 mm | est.: width of the seat face along its slope | +-30 % |
| `stem_d` | 14 mm | est.: stem diameter | +-20 % |
| `neck_z` | 35 mm | est.: where the tulip neck meets the stem, from the head's bottom face | +-30 % |
| `L` | 300 mm | est.: overall valve length | +-20 % |

## What the evidence pins down

- two exhaust valves with laser-clad cobalt-base faces installed in the 8-cylinder AL 20/24 engine of the Dar Młodzieży on 27 October 2007 (S1)
- L12 (Stellite 12 type) sound after 3,000 h; N failed after 2,000 h (S1, S2)
- faces clad with a high power diode laser on X40CrSiMo10-2 and ground to 1.2 mm at 30 degrees (S1, S2)
- the engine's 200 mm bore and 240 mm stroke (S1)

## Still guessed

- every size of the valve
- the seat insert it runs against
- **Plausible, not from evidence:** a 66 mm head with a 3 mm margin, an 8 mm face, a tulip neck and a 14 mm stem, 300 mm long (not stated)
- **Plausible, not from evidence:** valve steel X40CrSiMo10-2 drawn at steel density (7.85 g/cm3)
- **Plausible, not from evidence:** the 1.2 mm clad layer drawn as part of the face

## Model and FT-1

- Bounding box 66.0 × 66.0 × 300.0 mm, volume 88.8 cm³ (696.8 g in HSLA steel by handbook density; 237.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.167x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.167 (up axis x, height 65.96 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.118 (up axis y, height 65.98 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0685 (up axis y, height 65.98 mm)
- Fine features: none flagged
- Full-size section that fits: the whole valve head fits FT-1: an 11 mm radial slab through the head and clad face (about 33 x 35 x 11 mm) fits T3

## Printing it on FT-1

The valve (66 x 300 mm) is too long for FT-1's beds at full size, but its head is not: a full-size slab or the head cut off at the neck (66 mm across, about 35 mm tall) fits T3 or, cut down, the D40 plate. The clad face itself is a 1.2 mm cobalt layer.

## Notes

The same 2020 paper reports remanufactured exhaust valve trims run 210 hours in an L22 engine and a 3AL.25 engine, without naming their installations; they are not cataloged. A research field trial, not a class-approved repair.
