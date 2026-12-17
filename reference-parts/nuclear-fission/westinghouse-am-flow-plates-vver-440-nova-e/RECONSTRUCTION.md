# Top flow plate of the VVER-440 fuel assembly, LPBF 316L (Westinghouse, NOVA E fuel; serial production): reconstruction

Top end plate of a VVER-440 fuel assembly: passes the coolant out of the 126-rod bundle and holds the rods down if they try to lift in an accident (S4).

Catalog row `westinghouse-am-flow-plates-vver-440-nova-e` in [`../catalog.md`](../catalog.md). Process LPBF (est.; process not stated); Westinghouse prints 316L on an EOS M 290 (S4); solution heat treated (S2), material 316L. **Fidelity D**: Only assembly-level data are stated (126 rods, S2; 12.2 mm triangular pitch and 9.1 mm rods, S5). The plate itself is drawn from a photo without a scale object (S1): concentric hexagonal ribs over the rod rings, six spokes and six corner pins. All plate sizes are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`westinghouse-am-flow-plates-vver-440-nova-e.step`](westinghouse-am-flow-plates-vver-440-nova-e.step), [`westinghouse-am-flow-plates-vver-440-nova-e.stl`](westinghouse-am-flow-plates-vver-440-nova-e.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Westinghouse Produces 1,000th Additive Manufacturing Component for VVER-440 Fuel](https://info.westinghousenuclear.com/news/westinghouse-produces-1000-additive-manufacturing-component-for-vver-440-fuel) (Westinghouse Electric Company, 2024-03-20) | copyrighted, cited only | 1,000th AM fuel flow plate; serial production; photo of hexagonal flow plate |
| S2 | [A New VVER-440 Fuel Design for Energy Security in the European Union and Ukraine (WNE 2025 innovation award entry)](https://www.world-nuclear-exhibition.com/content/dam/sitebuilder/ref/wne/wne-2025/innovation-awards/pdf%20westinghouse.pdf.coredownload.604555296.pdf) (Westinghouse Electric Sweden AB, 2025) | copyrighted, cited only | NOVA E-5 data (3.2 m, 214 kg, 126 rods, 8 grids); section 'Additively Manufactured Top- and Bottom Flow Plates'; >1,500 made; Figures 3 and 5 |
| S3 | [TopFuel 2018 paper A0205 (Loviisa VVER-440 fuel)](https://old.euronuclear.org/events/topfuel/topfuel2018/fullpapers/TopFuel2018-A0205-fullpaper.pdf) (European Nuclear Society TopFuel 2018, 2018) | copyrighted, cited only | NOT OPENED (server refused); search summary: GEN-II VVER-440 assembly 126 rods, rod pitch 12.3 mm |
| S4 | [Additive Manufacturing at Westinghouse (2023 NRC Workshop on AMTs for Nuclear Applications), ADAMS ML23324A243](https://www.nrc.gov/docs/ML2332/ML23324A243.pdf) (Westinghouse Electric Company / US NRC, 2023-10) | copyrighted, cited only | EOS M 290 (250 x 250 x 325 mm build volume; 718, 316L, 304, 17-4PH, MS-1); TPD installed Byron 1 March 2020, outage 25 inspection, removal expected after Cycle 27; StrongHold AM thresholds; VVER-440 AM top flow plate; AM PWR bottom nozzle (Spire) tests |
| S5 | [EP 2428964 A1, Working cassette for a nuclear reactor (VVER-440 type, background section)](https://patents.google.com/patent/EP2428964A1/en) (Novosibirsk Chemical Concentrates Plant, Mashinostroitelny Zavod and TVEL (applicants), 2012-03-14) | copyrighted, cited only | background: standard VVER-440 cassette of 126 rods, 9.1 mm OD, triangular step 12.2 mm, eleven honeycomb spacers; an embodiment uses a 145.5 mm turn-key (across-flats) size |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rod rings are fixed by the stated 12.2 mm triangular pitch (S5) and the 126-rod count (S2): ring k of the lattice is a hexagon of circumradius k x 12.2 mm, and the model puts one 3 mm rib over each of the six rings, so every rod end sits under a rib. The open frame, six spokes from the hub to the corners and the six corner pins follow the Westinghouse photo (S1, not committed); "combines 7 pieces into 1" and "eliminates welding of pins" (S4) read as a plate plus six pins printed as one part. The bottom flow plate (the trefoil lattice in the same photo) is not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fuel_rod_count` | 126 count | S2 (stated) — fuel rod count: 6 rings around the central tube (6+12+18+24+30+36 = 126) | +-0 |
| `fuel_assembly_length` | 3200 mm | S2 (3.2 m, stated) — fuel assembly length (context) | +-50 |
| `rod_pitch_triangular` | 12.2 mm | S5 (12.2 mm step, stated for the standard VVER-440 cassette) — rod pitch (triangular); sets the rib spacing | +-0.1 |
| `plate_across_flats` | 141 mm | est.: fits inside a casing of ~144-145.5 mm across flats (145.5 mm per a patent embodiment [S5]) minus wall — plate across flats | +-4 |
| `fuel_rod_od` | 9.1 mm | S5 (stated) — fuel rod OD (context: the ribs pass over the rod ends) | +-0.05 |
| `n_ribs` | 6 count | est.: photo (S1) shows 5-6 concentric hexagonal ribs; one rib over each of the 6 rod rings — concentric hexagonal ribs | +-1 |
| `rib_w` | 3 mm | est.: photo (S1), ribs narrow compared with the 10.6 mm spacing between rod rings — rib width | +-1 |
| `rib_h` | 12 mm | est.: photo (S1), ribs about 4x as tall as they are wide — rib and spoke height | +-5 |
| `rim_w` | 4 mm | est.: photo (S1), outer frame a little wider than the ribs — outer rim width | +-1.5 |
| `rim_h` | 16 mm | est.: photo (S1), outer frame taller than the ribs — outer rim height | +-6 |
| `spoke_w` | 4 mm | est.: photo (S1), six radial spokes a little wider than the ribs — spoke width | +-1.5 |
| `hub_od` | 18 mm | est.: central boss around the central tube (tube size not in the opened sources) — hub outer diameter | +-4 |
| `hub_bore` | 11 mm | est.: central tube bore (not in the opened sources) — hub bore | +-2 |
| `pin_d` | 6 mm | est.: photo (S1), pins at the six corners; S4 says the printed plate replaces 7 pieces and the welding of pins — corner pin diameter | +-2 |
| `pin_h` | 18 mm | est.: photo (S1) — corner pin height above the rim | +-8 |

## What the evidence pins down

- VVER-440 hexagonal assembly with 126 rods in six rings around a central tube on a 12.2 mm triangular pitch (S2, S5)
- printed in 316L; one printed plate replaces 7 pieces and eliminates the welding of pins; retains the fuel rods in accident scenarios (S4)
- concentric hexagonal ribs tied by six radial spokes with pins at the corners (photo, S1)
- serial production since 2023 (Rivne 2 region), over 1,500 flow plates made (S1, S2, S4)

## Still guessed

- across flats (+-4 mm), rib and rim heights (+-5 mm)
- rib, spoke and rim widths (+-1.5 mm)
- pin size and the hub and central-tube bore
- **Plausible, not from evidence:** one hexagonal rib over each of the six rod rings (the ribs retain the rods, S4), 3 mm wide and 12 mm tall
- **Plausible, not from evidence:** outer rim, hub and corner pins sized from the photo by eye
- **Plausible, not from evidence:** no notches, holes or chamfers beyond the pin tips

## Model and FT-1

- Bounding box 164.2 × 143.0 × 34.0 mm, volume 104.0 cm³ (827.1 g in 316L by handbook density; 277.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.324x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.324 (up axis z, height 34.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.218 (up axis z, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.127 (up axis z, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 60-degree sector from the hub to one corner pin (about 82 x 47 x 34 mm), cut to 11 mm tall for T3; or the corner with its pin and two rib ends on D40

## Printing it on FT-1

The plate is about 141 mm across flats: beyond FT-1. A full-size sector or a corner with its pin is the useful piece: the 3 x 12 mm ribs and the pin printed integrally are what removed the welds (S4). The 316L ribs are easy for LPBF; the pin tops need no support when printed upright.
