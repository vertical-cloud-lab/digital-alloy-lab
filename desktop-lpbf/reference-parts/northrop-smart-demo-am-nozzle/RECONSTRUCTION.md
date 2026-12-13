# Northrop Grumman 2024 SMART Demo solid rocket motor (30 in): additively manufactured nozzle structure (housing), traced from the maker's cutaway: reconstruction

SMART Demo (Solid Motor Annual Rocket Technology) is Northrop Grumman's internally funded series of solid rocket motor demonstrators, each designed, built and static-fired within about a year at Promontory, Utah. The 2024 motor (30 in across, 150 in long, 38,000 lbf) has an additively manufactured 'high-strength nozzle structure': the housing that holds the throat insert and liners, carries the nozzle's pressure and thrust loads into the case's aft polar boss and holds the exit cone (S5). The 2023 motor had an AM titanium structure in its nozzle (S2).

Catalog row `northrop-smart-demo-am-nozzle` in [`../catalog.md`](../catalog.md). Process AM (process not published), material Ti-6Al-4V. **Fidelity C**: the motor that carried the AM nozzle structure is stated to be 30 in in diameter and 150 in long (S5 p. 2), and the housing's profile is traced from the maker's cutaway of that motor, scaled from the 30 in case. The cutaway is marked 'Not to Scale': its length/diameter agrees with the stated numbers to 2-3 % and the scaled 123 mm throat matches a thrust/pressure estimate, but the housing's radii, length and wall (about 20 mm) carry +-20 %. The forward flange and bolts are not in the source (estimates); the alloy is titanium only by association with the 2023 motor (S2).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`northrop-smart-demo-am-nozzle.step`](northrop-smart-demo-am-nozzle.step), [`northrop-smart-demo-am-nozzle.stl`](northrop-smart-demo-am-nozzle.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Northrop Grumman tests rocket motor with AM nozzle](https://www.metal-am.com/northrop-grumman-tests-rocket-motor-with-am-nozzle/) (Metal AM magazine, 2025-09) | copyrighted, cited only (page refused the runner, 403; read from a search summary) | second SMART Demo static test at Promontory, Utah, with an additively manufactured primary nozzle |
| S2 | [Northrop Grumman tests new solid rocket motor (SMART Demo, 2023-12-07)](https://spacenews.com/?p=213768) (SpaceNews, 2023-12) | copyrighted, cited only (read from a search summary; 429 on fetch) | static fire on 7 December 2023 at Promontory, about half a minute; additively manufactured parts including a titanium structure in the nozzle; internally funded |
| S3 | [Northrop Grumman tests solid rocket motor](https://www.digitalengineering247.com/article/northrop-grumman-tests-solid-rocket-motor) (Digital Engineering 24/7, 2023-12) | copyrighted, cited only (search summary) | nozzle structure components and long-lead tooling made by AM; developed in under a year; lead times cut 75 % across the demo's technologies |
| S4 | [Solid Motor Annual Rocket Technology (SMART) Demonstrator](https://northropgrumman.com/space/smart-demo) (Northrop Grumman, 2025) | copyrighted, cited only | annual design-build-test series; additively manufactured motor components and tooling |
| S5 | [2024 SMART Demo datasheet (approved for public release)](https://media.northropgrumman.com/e1b04591-29f4-4c4b-926c-b3850018c858/SMART-Demo-datasheet-2024_Original%20file.pdf) (Northrop Grumman, 2025) | copyrighted, cited only | p. 2: cutaway of the 2024 motor (marked 'Not to Scale') with the 'Additively Manufactured Nozzle Structure' labeled, traced and scaled for the housing profile; Motor Specifications table: 4,200 lbm propellant, 40 s burn, 38,000 lbf max vacuum thrust, total length 150 in, motor diameter 30 in; AM components list 'high-strength nozzle structure' |
| S6 | [2025 SMART Demo datasheet (NG25-2002)](https://media.northropgrumman.com/5a6931e5-3bdc-4d91-9ec6-b427002e47b8/smart-demo-data-sheet_2025_v15_Original%20file.pdf) (Northrop Grumman, 2025) | copyrighted, cited only | 2025 motors BAMM 2.0 and SMASH!22, building on previous projects; BAMM 2.0 lists additively manufactured components |
| S7 | [Northrop solid rocket motor test (BAMM!29 2.0)](https://thedefensepost.com/2026/02/02/northrop-solid-rocket-motor-test/) (The Defense Post, 2026-02-02) | copyrighted, cited only | BAMM!29 2.0 is a 29 in motor, static-fired two months after SMASH!22 (22 in); both in the program's third year |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The 2024 datasheet (S5 p. 2) states the motor's diameter (30 in) and total length (150 in) and labels its
   'Additively Manufactured Nozzle Structure' in a cutaway marked 'Not to Scale'.
2. The cutaway was rendered at 300 dpi. The case spans 425 +- 5 px, so 1 px = 1.79 mm; the motor's length in the
   figure is 2,079 px, 4.89 diameters against 5.00 stated, so the figure is close to proportional.
3. The light-gray band touched by the AM nozzle structure arrow was traced every 5 px (top and bottom averaged):
   a cone from about 380 mm outside diameter at the forward end to 280 mm at the throat plane, then a cylinder to
   where the exit cone takes over, about 250 mm long, with a wall of 18-25 mm. Those radii are revolved.
4. Checks: the scaled gas-side throat is 123 mm; 38,000 lbf at a thrust coefficient of 1.6-1.7 and 1,000-1,500 psi
   gives 117-140 mm. The scaled exit (430 mm) gives an area ratio of about 12.
5. A forward attach flange with 24 M12 holes is added as a plausible feature; the cutaway shows none.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `motor_dia` | 762 mm | S5 p. 2 Motor Specifications (stated: 30 in, the 2024 motor with the AM nozzle structure) | +-0.5 in |
| `motor_len` | 3810 mm | S5 p. 2 (stated: total length 150 in) — check only: the cutaway's length/diameter is 4.89 vs 5.00 stated | +-0.5 in |
| `throat_dia` | 123 mm | S5 p. 2 cutaway, scaled from the 30 in case (68.5 px gas-side throat) — check: 38,000 lbf max vacuum thrust (S5) at Cf 1.6-1.7 and 1,000-1,500 psi gives 117-140 mm | +-20 % (figure marked not to scale) |
| `exit_dia` | 430 mm | S5 p. 2 cutaway, scaled (gas side at the exit plane; not part of the print) — area ratio about 12 | +-20 % |
| `fwd_ro` | 190 mm | S5 p. 2 cutaway, scaled: outer radius at the forward end | +-20 % |
| `fwd_ri` | 170 mm | S5 p. 2 cutaway, scaled: inner radius at the forward end | +-20 % |
| `aft_ro` | 140 mm | S5 p. 2 cutaway, scaled: outer radius of the aft (cylindrical) part | +-20 % |
| `thr_ri` | 115 mm | S5 p. 2 cutaway, scaled: inner radius at the thickest point (near the throat plane), where the liner and throat insert sit | +-20 % |
| `cone_len` | 161 mm | S5 p. 2 cutaway, scaled: length of the conical forward part | +-20 % |
| `len` | 251 mm | S5 p. 2 cutaway, scaled: overall length of the band (forward end to where the exit cone takes over) | +-20 % |
| `aft_lip` | 10 mm | est.: the band thins to a feather edge in the cutaway; a 10 mm aft lip is assumed | +-5 |
| `flange_t` | 15 mm | est.: forward attach flange to the aft polar boss (not drawn in the source) | +-5 |
| `flange_w` | 40 mm | est. | +-10 |
| `flange_bolts` | 24 count | est. | +-8 |
| `bolt_hole` | 13 mm | est.: M12 clearance | +-2 |

## What the evidence pins down

- motor diameter 30 in and total length 150 in, 38,000 lbf max vacuum thrust, 40 s burn (S5 p. 2, stated)
- which part of the nozzle is the AM structure: the housing band around the entrance and throat, from the aft dome to the start of the exit cone (S5 p. 2 cutaway, labeled)
- housing about 380 mm across at the forward end, 280 mm aft, 250 mm long; throat about 123 mm, exit about 430 mm (scaled from S5 p. 2)
- an AM primary nozzle on the second SMART Demo motor, static-fired at Promontory, Utah (S1)

## Still guessed

- the true proportions (the cutaway is marked not to scale)
- the attach features, wall thickness and any stiffening or lattice
- the AM process and alloy
- the liners, throat insert and exit cone are not part of the print and are left out
- **Plausible, not from evidence:** the forward attach flange (24 x M12 on a ring outside the forward end): the cutaway shows no flange
- **Plausible, not from evidence:** the 10 mm aft lip (the band thins to a feather edge under the exit cone in the cutaway)
- **Plausible, not from evidence:** Ti-6Al-4V: S2 says the 2023 motor's AM nozzle structure was titanium; the 2024 alloy is not stated

## Model and FT-1

- Bounding box 460.0 × 458.7 × 251.0 mm, volume 5138.4 cm³ (22762.9 g in Ti-6Al-4V by handbook density; 13719.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0598x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0438 (up axis z, height 251.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0598 (up axis z, height 251.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0452 (up axis z, height 251.0 mm)
- Fine features: smallest channel/hole 0.777 mm at 0.0598 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a 10 mm-tall, 100 mm-long arc of the cylindrical aft part (280 mm across, 20 mm wall) on the T3 plate

## Printing it on FT-1

At about 0.46 m across the flange and 0.25 m long the housing is beyond FT-1. A full-size 100 mm arc of the
cylindrical aft part, 10 mm tall with its 20 mm wall, fits the T3 plate; titanium is not an FT-1 alloy, so 316L or
AlSi10Mg stand in for a geometry check.
