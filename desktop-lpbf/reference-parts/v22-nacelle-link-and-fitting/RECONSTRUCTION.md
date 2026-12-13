# V-22 Osprey nacelle link and fitting assembly (titanium): reconstruction

One of four link and fitting assemblies that attach a V-22 engine nacelle to the primary wing structure; the first safety-critical printed part to fly on a Navy aircraft, July 2016 (S1).

Catalog row `v22-nacelle-link-and-fitting` in [`../catalog.md`](../catalog.md). Process Powder-bed AM (process not stated), material Titanium (Ti-6Al-4V assumed). **Fidelity D**: S1 and S2 name the assembly and its role only; no dimension, drawing or usable photo was reviewed (the NAVAIR photo page returned HTTP 403).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`v22-nacelle-link-and-fitting.step`](v22-nacelle-link-and-fitting.step), [`v22-nacelle-link-and-fitting.stl`](v22-nacelle-link-and-fitting.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [NAVAIR marks first flight with 3-D printed, safety-critical parts](https://dsiac.dtic.mil/articles/navair-marks-first-flight-with-3-d-printed-safety-critical-parts) (DSIAC (reprint of US Navy article), 2016-08-02) | US-gov public domain (Navy release) | names the assembly: one of four that attach the engine nacelle to the primary wing structure; titanium; no dimensions |
| S2 | [NAWCAD members enable Osprey flight with 3D-printed parts](https://www.jbmdl.jb.mil/News/Article-Display/Article/883173/nawcad-members-enable-osprey-flight-with-3d-printed-parts/) (Joint Base McGuire-Dix-Lakehurst (US DoD), 2016) | US-gov public domain | printed at NAWCAD Lakehurst; link and fitting assembly |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Only the assembly name and role are published. A 180 mm hollow link with a 40 mm eye at each end and a 110 x 70 mm base fitting with two clevis ears around the link's first eye stand in; sizes are guesses for a load path of this class.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `link_len` | 180 mm | est.: nacelle-to-wing tension/compression link | +-60 mm |
| `link_od` | 26 mm | est. | +-8 mm |
| `link_bore` | 14 mm | est.: hollow link | +-6 mm |
| `eye_od` | 40 mm | est. | +-10 mm |
| `eye_w` | 22 mm | est. | +-6 mm |
| `pin` | 12 mm | est. | +-4 mm |
| `fit_l` | 110 mm | est. | +-40 mm |
| `fit_w` | 70 mm | est. | +-25 mm |
| `fit_h` | 55 mm | est. | +-20 mm |
| `fit_t` | 8 mm | est. | +-3 mm |
| `bolt` | 9 mm | est. | +-3 mm |

## What the evidence pins down

- it is one of four link-and-fitting assemblies attaching the V-22 engine nacelle to the wing; titanium

## Still guessed

- every dimension
- **Plausible, not from evidence:** a hollow link with an eye at each end and a base-plate fitting with two clevis ears
- **Plausible, not from evidence:** all dimensions and the pin and bolt layout

## Model and FT-1

- Bounding box 285.0 × 70.0 × 75.0 mm, volume 208.5 cm³ (None g in Titanium (Ti-6Al-4V assumed) by handbook density; 556.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis y, height 70.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.124 (up axis z, height 75.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0718 (up axis z, height 75.0 mm)
- Fine features: none flagged
- Full-size section that fits: the clevis end of the link (one 40 mm eye with 40 mm of tube) at full size on the T3 plate

## Printing it on FT-1

The assembly is about 285 x 70 x 75 mm, far beyond FT-1 at full size. Print the **link's eye and first 50 mm of tube** (40 x 22 x 40 mm, lying down) full size on the T3 plate: it checks the hollow tube and pin bore. The 12 mm pin bore and 12 mm wall are well above the resolution limits. Titanium is not an FT-1 alloy yet.
