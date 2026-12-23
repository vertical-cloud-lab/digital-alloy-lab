# Copper-nickel angle valve body (PL114), USS Pennsylvania (SSBN 735): LPBF on an EOS M400 at the Navy's AM Center of Excellence: reconstruction

Angle valve in a copper-nickel piping system of an Ohio-class SSBN (the system is not named in S1); printed in place of a cast or forged body.

Catalog row `amcoe-ssbn735-cuni-angle-valve-pl114` in [`../catalog.md`](../catalog.md). Process Laser powder bed fusion (EOS M400), machined (est.), material CuNi 70/30 (C71500). **Fidelity D**: no photo, size or drawing is published (S1 is text only); a typical NPS 1-1/2 copper-nickel angle valve body with B16.11 socket ends and a bolted bonnet is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `amcoe-ssbn735-cuni-angle-valve-pl114.step` and `amcoe-ssbn735-cuni-angle-valve-pl114.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [AUSTAL USA Expands Advanced Technology Operations](https://seapowermagazine.org/austal-usa-expands-advanced-technology-operations/) (Seapower Magazine (Navy League), 2024-08-19) | copyrighted, cited only | copper-nickel angle valve (PL114), the AM CoE's 100th part, EOS M400 laser powder bed fusion, requested by Puget Sound Naval Shipyard for USS Pennsylvania (SSBN 735); text only |
| S2 | [ASME B16.11, Forged fittings, socket-welding and threaded (socket dimensions for NPS 1-1/2)](https://www.asme.org/codes-standards/find-codes-standards/b16-11-forged-fittings-socket-welding-threaded) (ASME, 2021) | standard, cited only | socket bore and minimum socket depth for NPS 1-1/2 |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 gives the valve type, alloy family, machine, boat and requester, and nothing about the geometry. The model is a typical small angle valve: a round body 105 mm across with the inlet port entering from below and the outlet leaving sideways, both 95 mm from the center and ending in NPS 1-1/2 socket ends (B16.11: 49.0 mm bore, 13 mm deep); a 38 mm seat in a partition above the inlet, a 62 mm disc chamber above it and a 120 mm bonnet flange with six tapped stud holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nps_od` | 48.3 mm | standard: NPS 1-1/2 pipe OD (assumed size; S1 gives none) | size assumed |
| `socket_d` | 49 mm | S2: B16.11 socket bore for NPS 1-1/2 (48.3 mm pipe) | +-0.3 mm |
| `socket_depth` | 13 mm | S2: B16.11 minimum socket depth for NPS 1-1/2 | min |
| `port_od` | 70 mm | est.: socket end OD with a 10 mm wall around the socket | +-8 mm |
| `bore` | 38 mm | est.: NPS 1-1/2 Sch 80 bore | +-4 mm |
| `c_to_e` | 95 mm | est.: center to end of a small angle valve, both ports | +-15 mm |
| `body_d` | 105 mm | est.: round body around the seat and disc chamber | +-15 mm |
| `bonnet_flange_d` | 120 mm | est.: bonnet flange for six 1/2 in studs | +-15 mm |
| `bonnet_flange_t` | 16 mm | est.: bonnet flange thickness | +-4 mm |
| `bonnet_bore` | 62 mm | est.: bonnet bore for the disc and its guide | +-8 mm |
| `seat_d` | 38 mm | est.: full-port seat for NPS 1-1/2 | +-5 mm |
| `n_studs` | 6 studs | est.: six studs on the bonnet flange | +-2 |
| `stud_tap` | 10.7 mm | est.: tap drill for 1/2 in studs | +-1 mm |
| `wall` | 8 mm | est.: LPBF CuNi body wall after machining | +-3 mm |

## What the evidence pins down

- an angle valve in copper-nickel, printed by laser powder bed fusion on an EOS M400 (S1)
- for USS Pennsylvania (SSBN 735), requested by Puget Sound Naval Shipyard; the center's 100th part (S1)

## Still guessed

- every dimension
- end connections
- bonnet and trim
- the system it serves
- **Plausible, not from evidence:** NPS 1-1/2 size and socket ends (B16.11)
- **Plausible, not from evidence:** round body, inlet from below and outlet to the side, seat partition and disc chamber
- **Plausible, not from evidence:** six tapped stud holes for a bolted bonnet
- **Plausible, not from evidence:** 70/30 CuNi (S1: copper-nickel)

## Model and FT-1

- Bounding box 155.0 × 120.0 × 151.0 mm, volume 758.3 cm³ (6779.0 g in CuNi 70/30 (C71500) by handbook density; 2024.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.125x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0917 (up axis y, height 119.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.125 (up axis y, height 119.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis y, height 119.99 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slab through both port axes (108 x 47 mm around the seat and the elbow of the flow path) fits T3 at full size

## Printing it on FT-1

About 120 x 155 x 151 mm in the model: larger than FT-1's beds. Print a full-size 11 mm slab through both port axes around the seat (the turn of the flow path and the seat partition), or the whole body at about 0.12x on D40. CuNi is the material to test (see ANCHORS.md, anchor 1).

## Notes

Only the type (angle valve), alloy family, machine, boat and requester are published. The system is not named; the part is kept because nothing in the source ties it to the reactor or propulsion plant (as for the CVN 80 manifold).
