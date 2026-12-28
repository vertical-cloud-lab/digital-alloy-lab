# ESA / Airbus printed Pt-Rh 10 N thruster chamber and nozzle (plausible axisymmetric reconstruction): reconstruction

Combustion chamber and nozzle of a spacecraft hydrazine monopropellant thruster: hydrazine decomposes in a catalyst bed in the chamber and the hot gas expands through the nozzle; Pt-Rh withstands 1200 C+.

Catalog row `esa-printed-platinum-rhodium-10n-chamber` in [`../catalog.md`](../catalog.md). Process LPBF, material platinum-rhodium. **Fidelity D**: S1 and S2 give thrust class, material and test record but no dimensions; sizes are derived from 10 N, an assumed 8 bar and a conical nozzle.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`esa-printed-platinum-rhodium-10n-chamber.step`](esa-printed-platinum-rhodium-10n-chamber.step), [`esa-printed-platinum-rhodium-10n-chamber.stl`](esa-printed-platinum-rhodium-10n-chamber.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printed platinum thruster chamber and nozzle](https://esa.int/ESA_Multimedia/Images/2015/06/3D-printed_platinum_thruster_chamber_and_nozzle) (ESA, 2015-06) | copyrighted, cited only (photo not used; page returned 404 at fetch, content from search summaries) | first 3D-printed platinum-rhodium chamber and nozzle for a 10 N hydrazine thruster; laser powder-bed fusion |
| S2 | [Hot fire tests completed on world's first 3D-printed spacecraft thruster (trade press)](https://phys.org/news/2015-06-hot-world-3d-printed-platinum-thruster.html) (Aerospace Technology / Phys.org, 2015-06) | copyrighted, cited only | Airbus Lampoldshausen test: 618 ignitions, over an hour of firing, throat to 1253 C; powder by Heraeus, process oversight by Fraunhofer institutes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. F = CF * Pc * At with an assumed Pc = 8 bar and CF = 1.6 gives At = 7.8 mm^2, a throat diameter of 3.15 mm.
2. Chamber 12 mm bore x 26 mm; 45 deg convergent; 15 deg half-angle conical diverging nozzle to an exit radius of
   throat radius x sqrt(40) = 10.0 mm; 0.6 mm wall; a 24 mm injector flange; a throat ring for the hot spot.
3. No evidence beyond the press record; every size is plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `thrust` | 10 N | S1 (10 N class) | exact |
| `p_c` | 8 bar | plausible chamber pressure for a hydrazine 10 N thruster | +-3 |
| `cf` | 1.6 - | plausible vacuum-ish thrust coefficient for a conical nozzle | +-0.2 |
| `chamber_id` | 12 mm | plausible catalyst-bed diameter | +-3 |
| `chamber_len` | 26 mm | plausible catalyst-bed length | +-8 |
| `contraction` | 45 deg | plausible half-angle of the convergent | +-10 |
| `div_half` | 15 deg | plausible half-angle of the conical nozzle | +-3 |
| `eps` | 40 - | plausible expansion ratio for a 10 N thruster | +-15 |
| `wall` | 0.6 mm | plausible thin Pt-Rh wall (an expensive metal, thin by design) | +-0.3 |
| `flange_od` | 24 mm | plausible injector flange | +-5 |
| `flange_thk` | 2.5 mm | plausible | +-1 |

## What the evidence pins down

- 10 N class hydrazine thruster chamber and nozzle printed in platinum-rhodium (S1)
- hot-fire record: 618 ignitions, throat up to 1253 C (S2)

## Still guessed

- all dimensions, wall thickness, catalyst-bed retention, injector interface
- **Plausible, not from evidence:** throat radius 1.58 mm from F = CF Pc At (assumed Pc 8 bar, CF 1.6); chamber 12 x 26 mm; 45 deg convergent, 15 deg conical nozzle, expansion ratio 40, 0.6 mm wall, injector flange, throat ring

## Model and FT-1

- Bounding box 24.0 × 24.0 × 64.3 mm, volume 2.3 cm³ (None g in platinum-rhodium by handbook density; 6.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.525x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.459 (up axis x, height 23.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.525 (up axis y, height 23.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.305 (up axis y, height 23.99 mm)
- Fine features: smallest wall 0.315 mm at 0.525 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the injector flange and first 15 mm of the chamber (24 mm across), full size on the D40 plate

## Printing it on FT-1

The part is 24 mm across the flange and 64 mm long. The 15 mm builds of the D40 plate take the whole part
only at 0.23 scale if stood upright; the helper's 0.52x is for a best orientation (walls would then be 0.3 mm).
Better: print the flange and first 15 mm of the chamber (24 mm across, 0.6 mm wall) at full size on
the D40 plate to check thin-wall quality in the bore, or the throat region (z = 22 to 37 mm) at full size to see the
1.6 mm radius throat and its 0.6 mm wall. Build with the flange down, axis vertical: the 15 deg diverging cone
(a 75 deg overhang from vertical) is printable only as a thin shell and will be rough. Platinum-rhodium is not an
FT-1 alloy: use 316L or IN625 as a stand-in for geometry.
