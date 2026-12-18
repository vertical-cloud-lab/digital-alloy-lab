# McGill five-injector premix/micromix hydrogen injector array (IN625, LPBF): reconstruction

Fuel-injection array of a hydrogen-capable gas-turbine burner research rig: each of five injectors mixes primary premixed fuel with a micromix stage so that the fuel split can be tuned from 0 to 100% micromix (S1).

Catalog row `mcgill-nrc-premix-micromix-h2-injector-array` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290), material IN625. **Fidelity D**: S1 states five injectors, each with primary premix injection and secondary micromix passages, the alloy, machine and rig flows; no dimension was read from a figure. The plate, the bores, the fuel galleries and the hole patterns are plausible shapes sized for a laboratory rig.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mcgill-nrc-premix-micromix-h2-injector-array.step`](mcgill-nrc-premix-micromix-h2-injector-array.step), [`mcgill-nrc-premix-micromix-h2-injector-array.stl`](mcgill-nrc-premix-micromix-h2-injector-array.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Characterization of a 5-nozzle array using premix/micromix injection](https://doi.org/10.1016/j.jaecs.2024.100260) (Applications in Energy and Combustion Science, 2024) | CC BY 4.0 | five-injector array in IN625 by LPBF on an EOS M290; primary premix injection plus secondary micromix passages for hydrogen-rich fuels; atmospheric rig, hydrogen, natural gas and air up to about 2,500 SLPM; surface roughness 5-20 um supported and 40-80 um unsupported; effective areas within +-4% between units; external mating surfaces machined; read through the Edison literature answer |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the concept, alloy, machine and rig flows; no dimensions.
2. A 132 x 34 x 14 mm plate carries five 10 mm premix passages; around each is an annular cavity feeding eight 1.0 mm
   radial primary holes and a second cavity feeding twelve 0.8 mm axial micromix holes that exit on the downstream face.
3. Two 4 mm galleries along the plate feed the two stages through short ducts; the primary gallery is entered
   from one end and the micromix gallery from the other.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `injectors` | 5 count | S1 (stated: five-nozzle array) | 0 |
| `pitch` | 26 mm | est. | +-8 |
| `plate_y` | 34 mm | est. | +-10 |
| `plate_t` | 14 mm | est. | +-4 |
| `bore` | 10 mm | est.: premix air passage per injector | +-3 |
| `primary_holes` | 8 count | plausible: primary radial fuel holes per injector | +-4 |
| `primary_dia` | 1 mm | plausible | +-0.4 |
| `micromix_holes` | 12 count | plausible: secondary micromix axial holes per injector | +-6 |
| `micromix_dia` | 0.8 mm | plausible | +-0.3 |
| `gallery_dia` | 4 mm | plausible: fuel galleries along the plate | +-1 |

## What the evidence pins down

- five-injector array combining primary premix and secondary micromix injection (S1)
- IN625 by LPBF on an EOS M290; external mating surfaces machined (S1)
- roughness 5-20 um on supported surfaces, 40-80 um unsupported; effective areas within +-4% between units (S1)
- rig flows up to about 2,500 SLPM of hydrogen, natural gas and air (S1)

## Still guessed

- all dimensions
- fuel-hole counts and sizes
- the gallery and cavity layout
- any swirl features in the premix passage
- **Plausible, not from evidence:** 132 x 34 x 14 mm plate with five 10 mm premix passages on a 26 mm pitch
- **Plausible, not from evidence:** eight 1.0 mm radial primary fuel holes per injector from an annular cavity
- **Plausible, not from evidence:** twelve 0.8 mm axial micromix holes per injector at the exit face
- **Plausible, not from evidence:** two 4 mm fuel galleries along the plate, one for primary and one for micromix fuel, entered from opposite ends

## Model and FT-1

- Bounding box 132.0 × 34.0 × 14.0 mm, volume 51.8 cm³ (437.2 g in IN625 by handbook density; 138.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.786x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.786 (up axis z, height 14.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.27 (up axis y, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.157 (up axis y, height 34.0 mm)
- Fine features: smallest channel/hole 0.629 mm at 0.786 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: one injector with both fuel cavities, a 24 x 24 x 14 mm block around one bore (diagonal 34 mm), full size in the D40 circle

## Printing it on FT-1

The array is 132 mm long: print a 24 x 24 mm block around one injector (diagonal 34 mm) at full size on the D40 plate; it is 14 mm
tall, which fits D40 (15 mm) but not T3 (11 mm). The 0.8 mm micromix holes sit at FT-1's powder-clearing threshold; print
the holes vertical (exit face up) so they stay round. IN625 is a nickel alloy outside FT-1's first alloys.
