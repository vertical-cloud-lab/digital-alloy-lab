# UC Davis / CMU molten-salt to sCO2 primary heat exchanger (Gen 2), one printed unit of five plate pairs, Haynes 282 (LPBF): reconstruction

Primary heat exchanger of a concentrating-solar power plant: it moves heat from 720 C molten chloride salt from storage into the supercritical-CO2 power cycle at 200 bar. The sCO2 flows through pin-filled plates fed by aerodynamic headers that sit in the salt stream, so stacks can be added in height (S1, S2).

Catalog row `ucdavis-cmu-molten-salt-sco2-primary-hx` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290 at Carnegie Mellon), material Haynes 282. **Fidelity B**: S1 and S2 state the plate length, taper and height, both channel widths, the wall, and the sCO2 pin diameter and pitches, and S1 that each printed unit has five hot-cold plate pairs. The header length is labeled in S1's CAD figure and its height is scaled from it; the salt-side lattice spacing, the plate-end height, the header wall and the ports are plausible, and pin fillets and flow ribs are not modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ucdavis-cmu-molten-salt-sco2-primary-hx.step`](ucdavis-cmu-molten-salt-sco2-primary-hx.step), [`ucdavis-cmu-molten-salt-sco2-primary-hx.stl`](ucdavis-cmu-molten-salt-sco2-primary-hx.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additively Manufactured Molten Salt to Supercritical Carbon Dioxide Heat Exchanger (final technical report, DOE SETO award DE-EE0008536)](https://www.osti.gov/biblio/2448103) (University of California, Davis with Carnegie Mellon University (OSTI 2448103, doi 10.2172/2448103), 2024) | US government-funded report; cited, no figure copied | Table 22 (sCO2 pins: ST 2.46, D 1.2, SL 2.13 mm, wall 0.5 mm, pin height 1.8 mm, fillets 0.8-0.4 mm); Table 26 (LHE 18 cm, H 5 cm, salt and sCO2 channel widths 1.80 mm, salt-side pin 1.00 mm, wall 0.50 mm); Fig. 47 (Gen 2 CAD: 24 cm long with headers, 5 cm plates, header 4.3 cm, 26 plates, 17 cm header length); Sec. VII and Fig. 84: four PHE units of five hot-cold plate pairs printed in Haynes 282 on an EOS M290 at CMU, pressure tested to 200 bar at 720 C, then stacked and welded with side headers for the hot-air test |
| S2 | [A Scalable Compact Additively Manufactured Molten Salt to Supercritical Carbon Dioxide Heat Exchanger for Solar Thermal Application (ASME J. Sol. Energy Eng.)](https://www.osti.gov/biblio/2441277) (UC Davis and CMU (accepted manuscript on OSTI, id 2441277); doi 10.1115/1.4063081, 2023) | copyrighted, cited only | Sec. 2: stack 24 cm long including the headers; pin-array plates 18 cm long with 2.3 cm diverging and converging sections and a 13.4 cm rectangular section 5 cm tall; 26 plates for 20.7 kW; salt channel 1.8 mm with a lattice of slanted pin fins tilted 45 deg in both the flow and the transverse direction; elongated ribs near the pin-array entrance; aerodynamically shaped sCO2 headers inside the salt flow path |
| S3 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (Sec. VII) says four PHE units of five hot-cold plate pairs were printed in Haynes 282 and welded into the
   tested stack; one middle unit (no flange) is modeled.
2. Each sCO2 plate is 180 mm long: a 134 x 50 mm rectangular section with 23 mm tapers at both ends (S2), two 0.5 mm
   walls around a 1.8 mm channel (S1 Tables 22 and 26). Plates repeat every 4.6 mm, leaving 1.8 mm salt channels.
3. The channel holds 1.2 mm pins on a 2.46 mm transverse and 2.13 mm longitudinal staggered pitch (S1 Table 22): 63 rows,
   1,228 pins per plate over the rectangular section. The salt channels hold 1.0 mm struts at 45 deg (S1 Table 26, S2);
   their 4 mm spacing and the alternating lean are plausible. Pins and struts are separate solids 0.05 mm into the walls.
4. The headers are elliptical tubes across the stack, 43 mm along the flow (labeled in S1 Fig. 47a) and 31 mm tall
   (scaled from Fig. 47c), centered so the unit is 240 mm long; the plates' channels open into them. The 2 mm wall and
   the 12 mm ports are plausible.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pairs` | 5 count | S1 Sec. VII (stated: each printed PHE unit has five hot-cold pairs of plates) | 0 |
| `plate_len` | 180 mm | S1 Table 26 and S2 Sec. 2 (stated: 18 cm) | 0 |
| `rect_len` | 134 mm | S2 Sec. 2 (stated: 13.4 cm rectangular section) | 0 |
| `taper_len` | 23 mm | S2 Sec. 2 (stated: 2.3 cm diverging and converging sections) | 0 |
| `plate_h` | 50 mm | S1 Table 26 and S2 Sec. 2 (stated: 5 cm) | 0 |
| `co2_gap` | 1.8 mm | S1 Table 22 (pin height 1.8 mm) and Table 26 (WC 1.80 mm) | 0 |
| `salt_gap` | 1.8 mm | S1 Table 26 and S2 Sec. 2 (stated: 1.8 mm) | 0 |
| `wall` | 0.5 mm | S1 Tables 22 and 26 (stated) | 0 |
| `pair_pitch` | 4.6 mm | derived: 1.8 + 1.8 + 2 x 0.5 mm | 0 |
| `pin_d` | 1.2 mm | S1 Table 22 (stated) | 0 |
| `pin_st` | 2.46 mm | S1 Table 22 (stated: transverse pitch, ST/D 2.05) | 0 |
| `pin_sl` | 2.13 mm | S1 Table 22 (stated: longitudinal pitch, SL/D 1.775) | 0 |
| `salt_pin_d` | 1 mm | S1 Table 26 (stated: salt-side pin 1.00 mm) | 0 |
| `salt_tilt` | 45 deg | S2 Sec. 2 (stated: tilted 45 deg in the flow and in the transverse direction) | 0 |
| `salt_pitch` | 4 mm | plausible: salt-side lattice spacing (not stated) | +-1.5 |
| `overall_len` | 240 mm | S1 Fig. 47a and S2 Sec. 2 (stated: 24 cm including the headers) | 0 |
| `header_len` | 43 mm | S1 Fig. 47a (labeled 4.3 cm along the flow direction) | +-1 |
| `header_h` | 31 mm | S1 Fig. 47c, measured: the header is 0.62 of the labeled 5 cm plate height | +-3 |
| `plate_end_h` | 28 mm | plausible: plate height where the tapers enter the headers | +-4 |
| `header_wall` | 2 mm | plausible (S1 Fig. 47b shows internal pillars and arches, not modeled) | +-1 |
| `port_od` | 12 mm | plausible: sCO2 port on each header | +-4 |
| `port_id` | 8 mm | plausible | +-3 |
| `model_pins` | 6140 count | count in this model (5 plates of 1,228) | 0 |
| `model_struts` | 1408 count | count in this model (4 salt gaps) | 0 |

## What the evidence pins down

- four printed PHE units of five hot-cold plate pairs, Haynes 282 on an EOS M290 at CMU, each pressure tested to 200 bar at 720 C, then welded into a stack with hot-air side headers (S1)
- plates 180 mm long with 23 mm tapers and a 134 x 50 mm rectangular section; 1.8 mm sCO2 and salt channels; 0.5 mm walls (S1, S2)
- sCO2 pins 1.2 mm on ST 2.46 and SL 2.13 mm, 1.8 mm tall (S1)
- salt-side lattice of 1.0 mm pins tilted 45 deg (S1, S2)
- 24 cm overall with the headers; headers 4.3 cm along the flow (S1 Fig. 47)
- the full design: 26 plate pairs, 20.7 kW (S2)

## Still guessed

- salt-side lattice spacing and pattern
- header cross-section and its internal supports
- port size and position
- the integrated flange of the two end units
- **Plausible, not from evidence:** salt-side struts on a 4 mm grid, each leaning 45 deg one way (S2 states the 45 deg tilt in both directions, not the spacing or pattern)
- **Plausible, not from evidence:** plates tapering to 28 mm where they enter the headers
- **Plausible, not from evidence:** elliptical headers 43 x 31 mm with 2 mm walls, no internal pillars or arches
- **Plausible, not from evidence:** a 12 mm port on top of each header
- **Plausible, not from evidence:** no pins or flow ribs in the tapers, no pin fillets
- **Plausible, not from evidence:** the fifth salt channel (against the next unit or the shroud) not drawn

## Model and FT-1

- Bounding box 240.0 × 50.0 × 36.2 mm, volume 78.6 cm³ (651.5 g in Haynes 282 by handbook density; 209.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.304x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.304 (up axis z, height 36.2 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 36.2 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0867 (up axis z, height 36.2 mm)
- Fine features: smallest wall 0.152 mm at 0.304 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.383 mm at 0.304 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: two plates and the salt channel between them over a 50 x 46 mm area (7.4 mm thick), full size on the T3 plate

## Printing it on FT-1

The unit (240 x 50 x 33 mm with ports) exceeds every FT-1 bed in height. Print two plates and the salt channel between
them, laid flat: 50 x 46 mm and 7.4 mm tall on T3. It holds about 940 of the report's 1.2 mm pins (two plates) in
closed 1.8 mm channels and about 140 of the 45 deg struts; the cut edges open the channels for powder removal. Haynes 282 is not an FT-1 alloy,
so print the geometry in 316L first.
