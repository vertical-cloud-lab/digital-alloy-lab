# WAAMpeller: wire-arc printed NAB propeller for the Damen Stan Tug 1606 (RAMLAB, Promarin, Autodesk, Bureau Veritas): reconstruction

Main propeller of a 16 m Damen Stan Tug 1606, turning inside a nozzle; the first printed ship propeller to get class approval (Bureau Veritas, 2017).

Catalog row `damen-ramlab-waampeller-stan-tug-1606` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), then machined and ground, material NAB (C95800). **Fidelity C**: diameter, blade count and mass stated (S1); hub, bore and blade outline scaled from a face-on photo (S2); sections, pitch and thickness are those of a ducted tug propeller.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `damen-ramlab-waampeller-stan-tug-1606.step` and `damen-ramlab-waampeller-stan-tug-1606.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Metal-AM: World's first metal additively manufactured ship propeller nears completion](https://www.metal-am.com/worlds-first-metal-additively-manufactured-ship-propeller-nears-completion/) (Metal AM magazine, 2017-09) | copyrighted, cited only | 1,350 mm diameter, 400 kg, triple-bladed, Promarin design used on the Damen Stan Tug 1606, NAB, WAAM at RAMLAB (page blocked the runner; text from a search summary) |
| S2 | [3D printed WAAMpeller verified](https://3dprint.com/195791/3d-printed-waampeller-verified/) (3DPrint.com, 2017-11) | copyrighted, cited only | photo 'Mounting WAAMpeller at Damen': the propeller face-on, held by a worker, used to scale the hub, bore and blade outline |
| S3 | [Damen Shipyards Group develop first 3D printed ship propeller with RAMLAB](https://3dprintingindustry.com/news/damen-shipyards-group-develop-first-3d-printed-ship-propeller-ramlab-113433/) (3D Printing Industry, 2017-05) | copyrighted, cited only | project start; the earlier figures (1,300 mm, about 180 kg) and the Stan Tug 1606 photo |
| S4 | [First class-approved 3D printed ship's propeller unveiled](https://www.maritime-executive.com/article/first-class-approved-3d-printed-ships-propeller-unveiled) (The Maritime Executive, 2017-11) | copyrighted, cited only | Bureau Veritas approval; about 1.35 m and 200 kg for the unveiled propeller; unveiling photo shows the propeller in its nozzle on the tug |
| S5 | [The Wageningen Propeller Series (G. Kuiper)](https://search.worldcat.org/search?q=ti%3AThe+Wageningen+propeller+series+au%3AKuiper) (MARIN, 1992) | copyrighted, cited only | chord and thickness conventions behind the blade sections (shape of its class) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The propeller generator in `_lib/marine_shapes.py` lofts planar blade sections at 11 radii on a constant-pitch helix and unions three blades on a tapered hub. Diameter, blade count and mass come from S1. In S2's face-on photo the tip circle spans about 324 px, so 4.2 mm/px; the hub is about 49 px (205 mm) and the bore about 22 px (90 mm). The blade outline is wide to the tip, as on Kaplan-type (Ka) blades for nozzles, so the chord follows a Ka-type distribution with a blade area ratio of 0.65. Sections between root and tip are wrapped on their cylinders; the tip is flat-cut, as on a Ka blade that runs inside a nozzle.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 1350 mm | S1 (stated) | +-5 mm |
| `Z` | 3 blades | S1 (stated: triple-bladed) | exact |
| `mass` | 400 kg | S1 (stated) — the model weighs less (see Notes): the stated mass may include the as-printed machining stock | +-10 % |
| `hub_d` | 205 mm | S2 photo, scaled from D (tip circle about 324 px = 1,350 mm; hub about 49 px) | +-25 mm |
| `hub_len` | 260 mm | est.: about 1.3 hub diameters, typical of a fixed-pitch tug propeller | +-60 mm |
| `bore_d` | 90 mm | S2 photo, scaled (bore about 22 px); a taper bore in reality, drawn straight | +-20 mm |
| `bar` | 0.65  | est.: blade area ratio of a ducted tug propeller; matches the S2 outline (tip chord about 0.68 R) | +-0.1 |
| `pitch_ratio` | 1  | est.: typical P/D of a ducted tug propeller (Ka-type blade in a 19A nozzle) | +-0.2 |
| `skew` | 8 deg | est.: low skew, as on Ka-type ducted blades (S2 outline is nearly symmetric) | +-8 |
| `t_root` | 60 mm | est.: about 0.045 D at 0.2 R, the thick root of a ducted tug propeller (S5 conventions) | +-15 mm |
| `t_tip` | 9 mm | est.: truncated Ka-type tip with a working edge in the nozzle | +-4 mm |

## What the evidence pins down

- 1,350 mm, three blades, about 400 kg, NAB, WAAM, Bureau Veritas approved, 2017 (S1, S4)
- hub about 205 mm across with a bore about 90 mm, wide blade tips (S2 photo)

## Still guessed

- pitch distribution, rake, skew and section thickness
- hub length and bore taper
- **Plausible, not from evidence:** blade sections (flat face, circular-arc back), constant pitch P/D 1.0, low skew
- **Plausible, not from evidence:** Ka-type chord distribution (wide, truncated tip) fitted to the photo outline
- **Plausible, not from evidence:** straight bore drawn for the real taper bore and keyway

## Model and FT-1

- Bounding box 426.9 × 1344.3 × 1273.9 mm, volume 27600.9 cm³ (210870.6 g in NAB (C95800) by handbook density; 73694.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0258x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0258 (up axis x, height 426.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0252 (up axis x, height 426.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0146 (up axis x, height 426.87 mm)
- Fine features: smallest wall 0.232 mm at 0.0258 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm tip-chord coupon from the outer blade at full thickness exceeds T3's 11 mm height; print the whole propeller at 0.05x (68 mm) on D40, or a full-size 11 mm slice of the trailing edge

## Printing it on FT-1

At full size (1.35 m, 400 kg of NAB) this is a WAAM part, not an FT-1 one. On FT-1: the whole propeller at about 0.026x fits the Ø40 plate (35 mm across, 7 mm tall), or a 0.08x model fits T3 only if laid flat (it is too tall); the useful full-size test is a coupon cut through the blade's thin outer edge (9-20 mm thick), which tests NAB's edge definition and porosity where cavitation erosion starts.

## Notes

The model weighs about 210 kg in NAB, about half the 400 kg in S1 but close to the about 200 kg that S4 gives for the unveiled, class-approved propeller. Earlier reports gave about 180 kg for the planned 1,300 mm propeller (S3). The 400 kg figure may be the printed blank before machining or the first (display) prototype, as the catalog row reads it. Blade thickness was not inflated to match it.
