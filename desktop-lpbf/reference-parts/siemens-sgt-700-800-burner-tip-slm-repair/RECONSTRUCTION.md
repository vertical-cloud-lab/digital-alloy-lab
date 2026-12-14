# Siemens SGT-700/SGT-800 DLE burner tip rebuilt by LPBF on the retained burner body (Finspong repair): reconstruction

Exit end (tip) of the 3rd-generation DLE burner shared by the SGT-700 and SGT-800 industrial gas turbines, where the pilot fuel enters (S3). Rather than replacing a worn burner, Siemens Finspong machines off about 20 mm of damaged tip and grows a new one on the retained 800 mm burner in an enlarged LPBF machine with optical alignment, in commercial fleet use since about 2013 (S2, S4).

Catalog row `siemens-sgt-700-800-burner-tip-slm-repair` in [`../catalog.md`](../catalog.md). Process LPBF repair (built onto the machined burner body), material Hastelloy X. **Fidelity D**: only the rebuilt height (about 20 mm) and the 800 mm burner are stated (S2); the tip diameter, wall and pilot-fuel features are estimates; S2 Fig. 6 (CC BY 4.0) is a schematic.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`siemens-sgt-700-800-burner-tip-slm-repair.step`](siemens-sgt-700-800-burner-tip-slm-repair.step), [`siemens-sgt-700-800-burner-tip-slm-repair.stl`](siemens-sgt-700-800-burner-tip-slm-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Industrialization and current field experience of additively manufactured gas turbine components]() (Siemens (conference paper, as cited in the catalog row; not read for this reconstruction), 2018) | copyrighted, cited only | catalog row source: about 20 mm tip rebuilt on an about 800 mm burner body; Siemens-internal qualification, inspection and fleet experience |
| S2 | [Streamlined frameworks for advancing metal based additive manufacturing technologies (Fu, Haberland, Klapdor, Rule, Piegert)](https://doi.org/10.22261/JGPPS.QJLS4L) (Siemens, Journal of the Global Power and Propulsion Society 2:317-328, 2018) | CC BY 4.0 | p.325 and Fig. 6: first commercially established AM repair in industrial gas turbines; about 20 mm of the damaged tip removed and rebuilt on the burner body; machine enlarged for the 800 mm-tall burner, with optical measurement; about 10x faster; Fig. 6 schematic steps a-h (tip drawn as a short ring with a circle of small holes) |
| S3 | [SGT-700 DLE combustion system extended fuel capabilities (Blomstedt, Larsson), 15-IAGT-101](https://www.eiseverywhere.com/file_uploads/59e549711e9e08aa66e5ab3e38f144ea_101Finalpaper.pdf) (Siemens Industrial Turbomachinery AB, IAGT Symposium, 2015) | copyrighted, cited only | 3rd-generation DLE burner: cone split in four, mixing tube downstream of the cone, pilot fuel entering at the burner tip; same burner in SGT-700 (18 burners, annular combustor) and SGT-800 (30 burners); Fig. 2 burner cutaway |
| S4 | [Siemens: 3D printing for turbine repair (burner)](https://www.eos.info/industries/customer-success-stories/energy/siemens-3d-printing-turbine-repair-burner) (EOS customer case study, n.d.) | copyrighted, cited only | customized EOSINT M 280 with a larger build chamber, camera and optical measurement; 800 mm burner; 90 % less repair time |

Committed reference images (public domain or openly licensed only):

- [`ref-jgpps-2018-fig6-burner-tip-repair.png`](ref-jgpps-2018-fig6-burner-tip-repair.png): S2 Fig. 6: schematic of the burner tip repair for SGT-700 and SGT-800 by AM (steps a-h) (S2; CC BY 4.0 (Fu et al., JGPPS 2018))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S2 states the rebuilt length (about 20 mm) and the 800 mm burner; S4 the machine (customized EOSINT M 280).
2. S3 identifies the burner: a four-piece cone, a mixing tube downstream and pilot fuel entering at the tip; so the
   rebuilt tip is taken as the mixing tube's exit ring with the pilot-fuel features.
3. The 120 mm OD is an estimate from the SGT-800's 30 burners round an annular combustor (est. 1.5 m mean
   diameter, 157 mm pitch); the gallery, 24 face holes (S2 Fig. 6 shows a circle of them) and feed passages are
   plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `rebuilt_height` | 20 mm | S2 p.325 (stated: about 20 mm of tip removed and rebuilt) | +-3 |
| `burner_height` | 800 mm | S2 p.325 and S4 (stated: 800 mm burner) — the retained body, not drawn | +-20 |
| `tip_od` | 120 mm | est.: mixing-tube exit that fits the SGT-800's 30 burners on an annular combustor of about 1.5 m mean diameter (pitch about 157 mm) | +-30 % |
| `tip_wall` | 10 mm | est.: wall thick enough to carry the pilot-fuel gallery | +-3 |
| `gallery_w` | 3 mm | plausible: annular pilot-fuel gallery in the tip wall (S3: pilot fuel enters at the tip) | unknown |
| `gallery_h` | 4 mm | plausible | unknown |
| `pilot_holes` | 24 count | S2 Fig. 6, a circle of small holes on the tip face (count est.) | +-8 |
| `pilot_hole_dia` | 1.2 mm | est. | +-0.4 |
| `feed_passages` | 4 count | plausible: passages from the retained body into the gallery | unknown |
| `feed_dia` | 2.5 mm | plausible | unknown |

## What the evidence pins down

- about 20 mm of tip rebuilt by LPBF on the retained 800 mm burner body (S2, S4)
- the 3rd-generation DLE burner (four-piece cone, mixing tube, pilot fuel at the tip) common to the SGT-700 (18 burners) and SGT-800 (30 burners) (S3)
- repair about 10x faster, 90 % less repair time (S2, S4)

## Still guessed

- tip diameter and the real pilot-fuel layout
- the retained burner body (not drawn)
- **Plausible, not from evidence:** 120 mm OD and 10 mm wall
- **Plausible, not from evidence:** the pilot-fuel gallery, 24 face holes and 4 feed passages (S3 says pilot fuel enters at the burner tip; S2 Fig. 6 shows a circle of small holes)
- **Plausible, not from evidence:** material Hastelloy X (S2 does not name the alloy)

## Model and FT-1

- Bounding box 119.9 × 120.0 × 20.0 mm, volume 64.4 cm³ (529.0 g in Hastelloy X by handbook density; 171.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.392x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.392 (up axis z, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.298 (up axis z, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.173 (up axis z, height 20.0 mm)
- Fine features: smallest channel/hole 0.47 mm at 0.392 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 60 deg arc of the tip ring (gallery, face holes), 20 mm tall cut to 11 mm, on the T3 plate

## Printing it on FT-1

The rebuilt tip is a 120 mm ring 20 mm tall: too wide for FT-1 whole. A 60 deg arc cut to 11 mm tall (from the
face down, keeping the gallery and the 1.2 mm holes) fits the T3 plate. The repair itself, growing onto an
existing part, is outside FT-1's scope: it needs a machine that holds the 800 mm burner.
