# Boiler combustion monitoring system wallbox (Wasp class and USS Blue Ridge): Inconel, wider cooling-air gap (typical wallbox, size est.): reconstruction

Furnace-wall fitting of the boiler combustion monitoring system on a conventional steam propulsion boiler (S1); not a nuclear plant.

Catalog row `nswcpd-lhd-lcc-bcms-boiler-wallbox` in [`../catalog.md`](../catalog.md). Process Additive manufacturing (process not stated), S1, material IN625. **Fidelity D**: S1 describes the function (a path for a furnace camera lens tube and an inspection light, protected by cooling air), the alloy family (Inconel) and the wider cooling gap, but gives no photo or dimension; every dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `nswcpd-lhd-lcc-bcms-boiler-wallbox.step` and `nswcpd-lhd-lcc-bcms-boiler-wallbox.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NSWCPD engineers use additive manufacturing to modernize boiler monitoring system](https://www.navsea.navy.mil/Media/News/Article-View/Article/4515044/nswcpd-engineers-use-additive-manufacturing-to-modernize-boiler-monitoring-syst/) (NAVSEA (NSWC Philadelphia Division), 2026-06-11) | US-gov public domain | wallbox function, ships, carbon steel to Inconel, wider cooling-air gap; text only |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the function is published. A wallbox stands in: a mounting plate, a thin-walled air plenum behind it, a camera lens tube and an inspection-light tube, each in a sleeve into the furnace wall with an annulus of cooling air around it; 3 mm walls.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `plate_w` | 220 mm | est.: mounting plate on the boiler casing | +-40 mm |
| `plate_h` | 180 mm | est. | +-40 mm |
| `plate_t` | 8 mm | est. | +-3 mm |
| `box_w` | 130 mm | est.: air plenum box behind the plate | +-30 mm |
| `box_h` | 130 mm | est. | +-30 mm |
| `box_d` | 90 mm | est.: plenum depth | +-25 mm |
| `wall` | 3 mm | est.: thin Inconel AM walls | +-1 mm |
| `lens_bore` | 50 mm | est.: furnace camera lens tube passes through | +-12 mm |
| `lens_sleeve` | 80 mm | est.: sleeve bore in the plate, leaving a cooling-air annulus; S1 says the redesign widens this gap | +-15 mm |
| `light_bore` | 26 mm | est.: inspection light tube | +-6 mm |
| `light_sleeve` | 40 mm | est. | +-8 mm |
| `air_port` | 32 mm | est.: cooling-air inlet nipple | +-8 mm |
| `tube_len` | 150 mm | est.: sleeve length into the furnace wall | +-40 mm |
| `bolt_d` | 11 mm | est.: mounting bolt clearance | +-2 mm |

## What the evidence pins down

- wallbox passes a furnace camera lens tube and an inspection light while camera and light stay outside (S1)
- redesigned in Inconel from carbon steel, with a larger cooling-air gap (S1)
- six Wasp-class ships and USS Blue Ridge, conventional steam boilers (S1)

## Still guessed

- every dimension and the layout
- Inconel grade and the AM process
- how cooling air enters and leaves
- **Plausible, not from evidence:** 220 x 180 mm mounting plate with four bolts
- **Plausible, not from evidence:** a thin-walled air plenum behind the plate with a cooling-air inlet
- **Plausible, not from evidence:** lens and light sleeves into the furnace with an air annulus around the lens tube
- **Plausible, not from evidence:** IN625 as the Inconel (S1 does not say which)

## Model and FT-1

- Bounding box 220.0 × 185.0 × 248.0 mm, volume 814.4 cm³ (6873.8 g in IN625 by handbook density; 2174.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0811x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0595 (up axis y, height 185.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0811 (up axis y, height 185.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0733 (up axis y, height 185.0 mm)
- Fine features: smallest wall 0.243 mm at 0.0811 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the whole wallbox (220 x 185 x 248 mm) is too big for FT-1; a full-size 100 x 45 mm slice through the plate, plenum wall and the lens sleeve's cooling annulus, 11 mm thick, fits T3

## Printing it on FT-1

About 220 x 185 x 248 mm: only a full-size slice fits FT-1. Print a slice through the lens sleeve, its tube and the plenum wall in IN718/IN625-like alloy to test 3 mm walls and the annular cooling gap (the feature S1 says was redesigned).

## Notes

A placeholder until a photo or drawing appears. Individuals named in S1 are omitted.
