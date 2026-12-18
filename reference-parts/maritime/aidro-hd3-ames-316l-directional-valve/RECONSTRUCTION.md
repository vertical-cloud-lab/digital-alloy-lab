# Aidro HD3-AMES directional-control and counterbalance valve body, 316L (marine hydraulics): reconstruction

Directional control and counterbalance (load holding) of hydraulic actuators, such as cranes and winches, on corrosion-exposed decks (S1).

Catalog row `aidro-hd3-ames-316l-directional-valve` in [`../catalog.md`](../catalog.md). Process LPBF (Aidro, now Danfoss), material 316L. **Fidelity D**: S1 gives masses only (stackable valve 5 kg conventional, 1.3 kg printed); the valve is drawn as an NG6 subplate block at about the printed mass with the standard NG6 port and bolt pattern (S3).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `aidro-hd3-ames-316l-directional-valve.step` and `aidro-hd3-ames-316l-directional-valve.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Aidro 316L HD3-AMES valves: stackable valve 5 to 1.3 kg, valve block 0.8 to 0.3 kg |
| S2 | [Edison Scientific search summary (this repo)](edison/marine-alloys-qualification/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table rows on Aidro |
| S3 | [ISO 4401 / CETOP RP121H size 03 (NG6) mounting interface (standard)](https://www.iso.org/standard/36118.html) (ISO, 2005) | copyrighted, cited only | NG6 interface: four ports, mounting bolt pattern about 40.5 x 30.2 mm (M5) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

`block_with_ports()` with the ISO 4401 size 03 (NG6) bolt pattern (40.5 x 30.2 mm) and four 7.5 mm ports on the underside, a 20 mm cartridge bore on top, side ports and connecting passages. The model's mass is in part.yaml, to compare with S1's 1.3 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 1.3 kg | S1 text: stackable valve 5 kg conventional to 1.3 kg printed | stated |
| `L` | 100 mm | est.: a stackable NG6 valve body about 100 mm long; volume fitted to S1's 1.3 kg in 316L | +-25 % |
| `W` | 40 mm | S3: NG6 interface width (40 mm class) | +-10 % |
| `H` | 46 mm | est.: height to fit a cartridge and the passages | +-25 % |
| `port_d` | 7.5 mm | S3: NG6 port diameter about 7.5 mm | +-10 % |
| `port_depth` | 18 mm | est.: port depth before passages | +-30 % |
| `cart_d` | 20 mm | est.: counterbalance cartridge bore on the top face | +-30 % |
| `cart_depth` | 30 mm | est.: cartridge bore depth | +-30 % |
| `mount_d` | 5.5 mm | S3: M5 clearance holes for the mounting bolts | +-10 % |
| `bolt_x` | 40.5 mm | S3: NG6 mounting hole spacing along the length | +-5 % |
| `bolt_y` | 30.2 mm | S3: NG6 mounting hole spacing across | +-5 % |

## What the evidence pins down

- 316L LPBF stackable valve for corrosive, shock-prone marine service; 1.3 kg printed against 5 kg conventional (S1)

## Still guessed

- the geometry beyond the NG6 interface
- internal routing
- port sizes of the side ports
- **Plausible, not from evidence:** a 100 x 40 x 46 mm block with a top cartridge bore
- **Plausible, not from evidence:** four interface ports with internal passages and two side ports
- **Plausible, not from evidence:** all passage routing

## Model and FT-1

- Bounding box 100.0 × 40.0 × 46.0 mm, volume 160.9 cm³ (1279.4 g in 316L by handbook density; 429.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.326x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.275 (up axis y, height 40.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.326 (up axis z, height 46.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.197 (up axis z, height 46.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the ports and cartridge bore (100 x 40 mm) fits T3 (112 x 51 mm)

## Printing it on FT-1

The 46 mm tall block is too tall for FT-1; print an 11 mm full-size slice on T3 through the interface ports, or the block at 0.32x on D40.

## Notes

Aidro was acquired by Danfoss; no ship is named for this valve in S1.
