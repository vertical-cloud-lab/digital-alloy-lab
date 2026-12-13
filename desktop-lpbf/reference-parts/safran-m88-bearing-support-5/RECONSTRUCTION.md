# Safran M88 (Rafale) bearing support five (LPBF nickel alloy, serial production, 2026): reconstruction

A bearing support of the Safran M88, the Rafale's turbofan: the structure that holds bearing 5 and carries its loads to the casing. Safran prints it in a nickel alloy by L-PBF at its Additive Manufacturing Campus at more than 60 a year, saying casting could not supply it with equivalent sovereignty (S1).

Catalog row `safran-m88-bearing-support-5` in [`../catalog.md`](../catalog.md). Process LPBF, material IN718. **Fidelity D**: the source names the part, the alloy family, the process and the rate but gives no image or dimension; the ring-and-strut shape and every size are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`safran-m88-bearing-support-5.step`](safran-m88-bearing-support-5.step), [`safran-m88-bearing-support-5.stl`](safran-m88-bearing-support-5.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AMAA 2026: Safran scales additive manufacturing across flight-critical engine parts](https://3dprintingindustry.com/news/amaa-2026-safran-scales-additive-manufacturing-across-flight-critical-engine-parts-252495/) (3D Printing Industry, 2026-07-07) | copyrighted, cited only | M88 bearing support five, nickel L-PBF, more than 60 per year |
| S2 | [La fabrication additive facilite le ramp-up du M88](https://one.safran-group.com/13/en/section-section-62b9c3af56738/la-fabrication-additive-facilite-le-ramp-up-du-m88) (Safran One, 2022) | copyrighted, cited only | context: AM accessory gearbox rear case (not drawn) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives only the part name, nickel L-PBF and the rate. Everything else is an estimate.
2. Drawn as a 420 mm, 4 mm-wall outer ring with an 18 mm bolted flange (24 M6 holes), ten 6 mm radial struts and a
   150 mm bearing seat with a shoulder; one strut carries a 5 mm oil bore into the seat.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer_dia` | 420 mm | est.: outer mounting ring of a rear bearing support in a 0.7 m class engine | +-100 mm |
| `outer_t` | 4 mm | est.: outer ring wall | +-1.5 mm |
| `flange_w` | 18 mm | est.: radial width of the bolted flange | +-6 mm |
| `length` | 90 mm | est.: axial length | +-30 mm |
| `seat_dia` | 150 mm | est.: bearing seat bore (roller bearing outer race) | +-40 mm |
| `hub_t` | 8 mm | est.: hub wall around the seat | +-3 mm |
| `struts` | 10 - | est.: number of radial struts | +-4 |
| `strut_t` | 6 mm | est.: strut thickness | +-2 mm |
| `oil_hole` | 5 mm | est.: oil feed bore through one strut | +-2 mm |
| `bolt` | 6.6 mm | est.: M6 clearance, 24 bolts | +-1 mm |

## What the evidence pins down

- an M88 bearing support printed in a nickel alloy by L-PBF at more than 60 per year (S1)

## Still guessed

- all geometry
- which bearing position and engine module
- the alloy
- **Plausible, not from evidence:** the whole shape: outer ring with a bolted flange, ten radial struts, a bearing hub with a shoulder and an oil bore
- **Plausible, not from evidence:** every dimension (M88 class)
- **Plausible, not from evidence:** IN718: the source says a nickel alloy

## Model and FT-1

- Bounding box 455.6 × 455.8 × 90.0 mm, volume 1303.3 cm³ (10674.3 g in IN718 by handbook density; 3479.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.103x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.103 (up axis z, height 90.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0785 (up axis z, height 90.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0456 (up axis z, height 90.0 mm)
- Fine features: smallest channel/hole 0.516 mm at 0.103 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slice of the hub, one strut and the outer ring (a 60 x 140 mm segment needs 0.75x on the T3 plate)

## Printing it on FT-1

The support (about 0.46 m across, est.) is beyond FT-1. A wedge through the hub, one strut and the outer ring at
0.75x fits the T3 plate as an 11 mm slice; the 4 mm walls stay well above FT-1's limits.
