# Hollow thruster blade with an internal titanium honeycomb, laser powder bed fusion (Kongsberg Maritime): reconstruction

Blade of a thruster propeller; the hollow honeycomb core cuts the mass of a titanium blade while keeping its stiffness (S1).

Catalog row `kongsberg-slm-hollow-thruster-blade-ti-honeycomb` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting), titanium, material Ti-6Al-4V. **Fidelity D**: S1 says a hollow thruster blade with an internal titanium honeycomb made by selective laser melting, lighter than solid; it gives no dimensions or image, so the blade (a Ka-type form on a bolted palm), the skin and the honeycomb are plausible.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-slm-hollow-thruster-blade-ti-honeycomb.step` and `kongsberg-slm-hollow-thruster-blade-ti-honeycomb.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing enters the maritime mainstream](https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/) (DNV, 2022-03-24) | copyrighted, cited only | Kongsberg Maritime: a hollow thruster blade with an internal titanium honeycomb made by selective laser melting, lighter than a solid one; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

blade_loft (Ka-type chord) from the shared library for the outer surface on a bolted palm; an internal cavity lofted through the same sections, inset by the 5 mm skin on each face and about 11 mm plus 2 percent of D at the edges, filled with a plausible hexagonal honeycomb (22 mm cells, 1.2 mm walls, spanwise). Cavity volume 1978 cm3, honeycomb solid 253 cm3.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 1400 mm | est.: propeller of a mid-size azimuth thruster (S1 gives no size) | +-40 % |
| `blades` | 4 count | est.: four-blade thruster propeller | +-1 |
| `hub_d` | 280 mm | est.: hub of a CPP thruster, 0.2 of the diameter | +-20 % |
| `palm_d` | 200 mm | est.: blade palm diameter | +-25 % |
| `palm_t` | 30 mm | est.: palm thickness | +-10 mm |
| `bolts` | 6 count | est.: bolts on the palm | +-2 |
| `bolt_d` | 22 mm | est.: M20 clearance | +-2 mm |
| `pitch_ratio` | 1.1 mm | est.: thruster propeller P/D | +-0.2 |
| `bar` | 0.6 mm | est.: expanded area ratio of a Ka-type thruster blade | +-0.15 |
| `skew` | 0 deg | est.: unskewed thruster blade | +-10 |
| `skin` | 5 mm | est.: LPBF skin thickness on each face (plausible: a few millimeters for a printed Ti shell) | +-2 mm |
| `cell` | 22 mm | est.: honeycomb cell, flat to flat | +-6 mm |
| `cell_wall` | 1.2 mm | est.: honeycomb wall thickness, about the LPBF minimum | +-0.3 mm |

## What the evidence pins down

- a hollow thruster blade (S1)
- an internal honeycomb structure in titanium (S1)
- made by selective laser melting, lighter than a solid blade (S1)

## Still guessed

- everything about size and shape
- honeycomb cell type, size and orientation
- skin thickness and the powder-removal openings
- **Plausible, not from evidence:** blade outline, size, pitch, palm and bolt circle
- **Plausible, not from evidence:** 5 mm skin, 22 mm hex cells with 1.2 mm walls running along the span
- **Plausible, not from evidence:** Ti-6Al-4V as the alloy (S1: titanium)

## Model and FT-1

- Bounding box 280.8 × 422.7 × 525.1 mm, volume 3914.9 cm³ (17343.0 g in Ti-6Al-4V by handbook density; 10452.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0534x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0392 (up axis x, height 280.81 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0534 (up axis x, height 280.81 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0355 (up axis y, height 422.73 mm)
- Fine features: smallest wall 0.0641 mm at 0.0534 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: a full-size 11 mm slice across the blade (a 5 mm skin, honeycomb of 22 mm cells; about 100 x 40 mm) fits T3 and tests the 1.2 mm honeycomb walls

## Printing it on FT-1

The blade is about 540 mm long; it does not fit FT-1. A full-size 11 mm-thick slice of the skin and honeycomb at mid-span fits T3 and tests whether 1.2 mm hex walls and a 5 mm skin print in Ti-6Al-4V on the lab's machine. Powder removal needs openings (not drawn).

## Notes

All geometry is an assumption of the stated features; the source says only that the blade is hollow with an internal titanium honeycomb. The cavity is drawn closed.
