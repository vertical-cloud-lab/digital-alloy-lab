# Navy valve actuator: aluminum 6061 hydraulic valve body with its internal sealing bore rebuilt by cold spray (repair, not a new part): reconstruction

Hydraulic valve actuator on a Navy ship (ship and system not named); its worn sealing bore was rebuilt by cold spray instead of replacing the body (S1, S2).

Catalog row `psns-navy-valve-actuator-6061-cold-spray-bore-repair` in [`../catalog.md`](../catalog.md). Process High-pressure cold spray of gas-atomized 6061 powder (VRC Gen III) inside the bore, then machined (S1, S2), material Al 6061. **Fidelity D**: Only the bore (about 100 mm across, nearly 200 mm deep) and the alloy are stated (S1, S2); the body's outer form, ports and the length of the repaired surface are not published.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `psns-navy-valve-actuator-6061-cold-spray-bore-repair.step` and `psns-navy-valve-actuator-6061-cold-spray-bore-repair.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Navy valve actuator repair using cold spray (Widener, Hrabe, Stamey, Hoiland, Carter, Champagne)](https://asm.confex.com/asm/itsc15/webprogram/Paper39053.html) (ASM International Thermal Spray Conference (ITSC 2015), abstract, 2015) | copyrighted, cited only | aluminum 6061 hydraulic valve body; internal sealing bores about 100 mm across and nearly 200 mm deep; gas-atomized 6061 powder, VRC Gen III high-pressure cold spray; adhesion 75.7 MPa average against a 69 MPa minimum (ASTM C633, glue failures); returned to service. Authors from SDSMT, VRC Metal Systems, Puget Sound Naval Shipyard, Mid-America Aviation and ARL |
| S2 | [Application of high-pressure cold spray for an internal bore repair of a Navy valve actuator (Widener, Carter, Ozdemir, Hrabe, Hoiland, Stamey, Champagne, Eden)](https://doi.org/10.1007/s11666-015-0366-4) (Journal of Thermal Spray Technology 25(1-2):193-201, 2016) | copyrighted, cited only (abstract as indexed by a web search; paper not read) | sprayed with a 45 degree nozzle 65 mm long; average adhesion 71.4 MPa; passed all bench-top service tests, qualified as an approved repair, now in service |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A typical block-type valve body: a blind 100 mm bore 195 mm deep from a flanged face, two ports into the bore, and the rebuilt sealing band shown as sprayed. Only the bore and alloy come from the sources.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore_d` | 100 mm | S1, S2: internal bore about 100 mm in diameter (stated) | +-5 mm |
| `bore_depth` | 195 mm | S1, S2: nearly 200 mm deep (stated) | +-10 mm |
| `L` | 250 mm | est.: body length along the bore (the bore is nearly 200 mm deep) | +-50 mm |
| `W` | 170 mm | est.: body width around a 100 mm bore | +-40 mm |
| `H` | 170 mm | est.: body height | +-40 mm |
| `repair_l` | 90 mm | est.: length of the sealing surface that was rebuilt (S1, S2 do not say) | +-50 mm |
| `repair_t` | 1 mm | est.: cold-spray build-up on the bore wall before machining back | +-0.5 mm |
| `port_d` | 20 mm | est.: hydraulic ports into the bore | +-8 mm |
| `flange_t` | 20 mm | est.: mounting flange at the bore's mouth | +-8 mm |

## What the evidence pins down

- aluminum 6061 hydraulic valve body; bore about 100 mm across and nearly 200 mm deep (S1, S2)
- 6061 powder by high-pressure cold spray through a 45 degree nozzle (S1, S2)
- adhesion 75.7 MPa average against a 69 MPa minimum (S1); passed bench-top service tests, qualified as an approved repair, in service (S2)

## Still guessed

- the body's outer form and size
- ports
- where in the bore the repair is and how long
- the ship and system (treated as non-nuclear, est.)
- **Plausible, not from evidence:** a 250 x 170 x 170 mm block with a mounting flange at the bore's mouth (est.)
- **Plausible, not from evidence:** two 20 mm ports (est.)
- **Plausible, not from evidence:** a 90 mm repaired band, shown 1 mm proud as sprayed (the real repair is machined to size)

## Model and FT-1

- Bounding box 220.0 × 220.0 × 250.0 mm, volume 6046.1 cm³ (16324.4 g in Al 6061 by handbook density; 16143.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0682x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.05 (up axis x, height 220.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0682 (up axis x, height 220.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0653 (up axis y, height 220.0 mm)
- Fine features: none flagged
- Full-size section that fits: a 39 mm disk of body wall with a 1 mm sprayed layer on the curved bore face fits D40; it is a cold spray coupon, not an LPBF part

## Printing it on FT-1

250 x 220 x 220 mm: no. Cold spray is not an LPBF process; on FT-1 the useful piece is a full-size wall coupon in AlSi10Mg to compare with sprayed 6061.

## Notes

One of the first cold spray repairs qualified for a Navy ship part, a few years before Norfolk Naval Shipyard's own repairs (the USS Wyoming and USS Seawolf actuators in this catalog). Puget Sound Naval Shipyard co-authored it. Kept on the same basis as those: the sources say a hydraulic valve actuator and nothing that places it in a reactor or propulsion plant; drop it if it turns out to be.
