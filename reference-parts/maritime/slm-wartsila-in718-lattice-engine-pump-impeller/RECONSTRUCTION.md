# Pump impeller with an internal lattice for a Wärtsilä marine engine, IN718 LPBF (SLM Solutions, SLM 280 PS): reconstruction

Impeller of an engine-driven pump on a Wärtsilä marine engine; the engine and the pumped fluid are not named (S1).

Catalog row `slm-wartsila-in718-lattice-engine-pump-impeller` in [`../catalog.md`](../catalog.md). Process LPBF on an SLM 280 PS (S1), material IN718. **Fidelity D**: S1 gives the alloy, machine, lattice concept and engine test but no photo or dimension; the impeller is a typical engine-pump impeller sized under the machine's plate, and the lattice is drawn schematically.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `slm-wartsila-in718-lattice-engine-pump-impeller.step` and `slm-wartsila-in718-lattice-engine-pump-impeller.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Creating cutting-edge AM impellers for the marine industry](https://www.sme.org/technologies/articles/2023/june/creating-cutting-edge-am-impellers-for-the-marine-industry/) (SME (article by SLM Solutions), 2023-06-14) | copyrighted, cited only | Wärtsilä needed a robust pump impeller; IN718 on an SLM 280 PS; a lattice inside the impeller aligned with the cylindrical axis and rotationally symmetric; tested more than 500 h in a real-scale laboratory engine at different loads, 120 °C and over 2,600 rpm, no wear or defects; early testing phase. No dimension or photo of the part |
| S2 | [SLM 280 Production Series (build envelope 280 x 280 x 365 mm)](https://web.archive.org/web/20200806182545/https://www.slm-solutions.com/en/products/machines/slmr280-production-series/) (SLM Solutions, accessed 2026-12) | copyrighted, cited only (as indexed by a web search) | the 280 x 280 mm build area that bounds the impeller's diameter |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The shared closed-impeller shape (backward-curved blades between a back disc and a front shroud) at a size that fits the SLM 280, with a cavity in the back disc spanned by axial struts to stand for the lattice S1 describes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D2` | 200 mm | est.: outlet diameter of an engine-driven pump impeller, under the SLM 280's 280 mm plate (S2) | +-35 % |
| `b2` | 16 mm | est.: outlet width, 0.08 D2 | +-30 % |
| `eye_d` | 100 mm | est.: eye diameter | +-25 % |
| `hub_d` | 60 mm | est.: hub diameter | +-25 % |
| `bore` | 25 mm | est.: shaft bore | +-8 mm |
| `blades` | 7 count | est.: seven backward-curved blades | +-2 |
| `blade_t` | 4 mm | est.: blade thickness | +-1.5 mm |
| `back_t` | 14 mm | est.: back disc, thickened to hold the lattice (S1: the lattice is inside the impeller) | +-5 mm |
| `shroud_t` | 4 mm | est.: front shroud | +-1.5 mm |
| `cav_h` | 8 mm | est.: height of the lattice cavity inside the back disc | +-3 mm |
| `strut_d` | 3 mm | est.: lattice beams drawn as axial struts (S1: aligned with the cylindrical axis) | +-1 mm |

## What the evidence pins down

- a pump impeller for Wärtsilä's marine engines, in IN718 on an SLM 280 PS (S1)
- an internal lattice aligned with the axis of rotation, rotationally symmetric for balance (S1)
- more than 500 h in a laboratory engine at 120 °C and over 2,600 rpm, no wear or defects (S1)

## Still guessed

- every dimension
- blade count and shape
- the lattice's cell type and where in the impeller it is
- which engine pump it serves (cooling water is a guess from the 120 °C test)
- **Plausible, not from evidence:** a closed impeller 200 mm across with seven backward-curved blades (est.)
- **Plausible, not from evidence:** a lattice cavity inside a 14 mm back disc, with 60 axial struts on three rings (est.)
- **Plausible, not from evidence:** a 25 mm shaft bore (est.)

## Model and FT-1

- Bounding box 200.0 × 200.0 × 46.8 mm, volume 521.2 cm³ (4268.3 g in IN718 by handbook density; 1391.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.235x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.235 (up axis z, height 46.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 46.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 46.8 mm)
- Fine features: smallest channel/hole 0.705 mm at 0.235 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 39 mm core of the back disc with its struts fits D40 at full size; or the whole impeller at about 0.25x

## Printing it on FT-1

About 200 x 200 x 40 mm: too big for FT-1. Whole at about 0.25x on T3 or D40, or a full-size disc of the back plate's lattice zone, which tests closed IN718 lattice cavities and powder removal.

## Notes

The test conditions are the only requirements published: 120 °C and over 2,600 rpm for more than 500 h. The lattice is rotationally symmetric so the part stays balanced. No installation is reported.
