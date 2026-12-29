# JLC footprint check: scan-controller.kicad_pcb

Generated 2026-12-26T06:01:13Z by `jlc_footprint_check.py`. Board `scan-controller.kicad_pcb`, CPL `<staged>/scan-controller-cpl.csv`. JLC footprints: JLCEDA/EasyEDA official library (https://easyeda.com), cached in `/tmp/dl/easyeda`. Rotations are JLC's (counterclockwise-positive seen from the top, same sense as KiCad). Offsets are in KiCad's frame (x right, y down).

Parts in CPL: 192; fitted against a JLC footprint: 192; schematic symbols read for pin names: 232.

Confidence is for the rotation only: high = pin-numbered fit, unambiguous, pin numbering consistent; medium = rotation clear but pin 1/polarity rests on JLC's pin names or partly different pin numbers; low = polarity or pin mapping could not be verified, or the fit is ambiguous.

## Rotation changes (CPL -> JLC)

None.

## Position offsets above 0.20 mm (JLC's footprint origin is not KiCad's)

| Part | Offset x, y mm (KiCad frame) | CPL Mid X, Mid Y now | Mid X, Mid Y at JLC's origin | CPL |
|---|---|---|---|---|
| A1 | -0.312, -0.002 | 138.888, -15.498 | 138.888, -15.498 | already at JLC's origin |
| J1 | 2.540, 0.000 | 150.500, -90.000 | 150.500, -90.000 | already at JLC's origin |
| J2 | -16.620, 1.420 | 37.000, -89.320 | 37.000, -89.320 | already at JLC's origin |
| J3 | 5.715, -0.000 | 99.000, -92.000 | 99.000, -92.000 | already at JLC's origin |
| J4 | 7.620, -0.000 | 128.500, -92.000 | 128.500, -92.000 | already at JLC's origin |
| J9 | 0.000, 1.270 | 53.750, -34.395 | 53.750, -34.395 | already at JLC's origin |
| JP1 | -0.000, 1.270 | 160.790, -30.770 | 160.790, -30.770 | already at JLC's origin |
| JP2 | -1.270, 0.000 | 88.880, -27.250 | 88.880, -27.250 | already at JLC's origin |
| U22 | -0.723, -0.000 | 107.277, -63.000 | 107.277, -63.000 | already at JLC's origin |

## Flagged or uncertain parts (rotation unchanged)

- **A1** (C41407547, COMM-SMD_L51.0-W21.0-P2.54_SC0916): JLC 180 = CPL, confidence medium. pin numbers differ: KiCad-only ['D1', 'D2', 'D3'], JLC-only ['41', '42', '43']
- **C1** (C45162, CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD): JLC 180 = CPL, confidence low. polar part but polarity not verifiable from pin names (KiCad {'1': '~', '2': '~'}, JLC {'1': '1', '2': '2'}); fitted by pin number
- **D5** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 270 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D6** (C2287, LED0603-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D9** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D11** (C113958, SMA_L4.4-W2.6-LS5.0-RD): JLC 90 = CPL, confidence medium. JLC's pin names (1/2) carry no polarity; taken from C113957, which uses the same JLC footprint (pin 1 = cathode, pin 2 = anode/+)
- **J2** (C77838, DSUB-TH_DS1037-25FNAKT74-0CC): JLC 0 = CPL, confidence medium. pin numbers differ: KiCad-only ['0'], JLC-only ['26', '27']
- **SW2** (C318884, SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5): JLC 0 = CPL, confidence low. pin numbers differ: KiCad-only [], JLC-only ['3', '4']; pin-numbered fit fails (best 1.125 mm, at 270) although the pad geometry fits (0.025 mm): JLC numbers these pads differently, so the rotation comes from pad geometry and pin 1/polarity needs a manual check; rotations [0, 180] fit equally (residuals tie); kept the one closest to the CPL value
- **U30** (C6186, SOT-223-3_L6.5-W3.4-P2.30-LS7.0-BR): JLC 180 = CPL, confidence medium. pin numbers differ: KiCad-only [], JLC-only ['4']

Pad-center residual above 0.10 mm (JLC's land pattern differs from KiCad's; the smallest share of a JLC pad lying on its KiCad pad is given):

- 0.500 mm, CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD: C1 (pads land >= 83%)
- 0.385 mm, COMM-SMD_L51.0-W21.0-P2.54_SC0916: A1 (pads land >= 81%)
- 0.330 mm, SO-8_L4.9-W3.9-P1.27-LS6.0-BL-EP: U1 (pads land >= 79%)
- 0.280 mm, SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR: U25 (pads land >= 80%)
- 0.250 mm, IND-SMD_L6.0-W6.0: L1 (pads land >= 77%)
- 0.230 mm, SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL: U33, U34, U35, U36, U38 (pads land >= 90%)
- 0.220 mm, SOP-8_L9.8-W6.6-P2.54-LS10.3-BL: U21 (pads land >= 94%)
- 0.213 mm, SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR: U55, U56, U57 (pads land >= 89%)
- 0.211 mm, SMB_L4.6-W3.6-LS5.3-RD: D2 (pads land >= 100%)
- 0.200 mm, SMA_L4.3-W2.6-LS5.2-RD: D1 (pads land >= 90%)
- 0.192 mm, SMA_L4.4-W2.6-LS5.0-RD: D10, D11 (pads land >= 100%)
- 0.183 mm, SOT-89-3_L4.5-W2.5-P1.50-LS4.2-BR: U22 (pads land >= 82%)
- 0.159 mm, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR: U11, U13, U27, U54 (pads land >= 91%)
- 0.154 mm, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR: D20, D21, D22, D23, D25 (pads land >= 99%)
- 0.150 mm, VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR: U10, U12, U51, U52 (pads land >= 100%)
- 0.125 mm, SOIC-8_L7.5-W5.9-P1.27-LS11.5-BL-1: U20 (pads land >= 75%)
- 0.125 mm, SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL: U26, U32 (pads land >= 99%)
- 0.118 mm, C1206: C4, C5, C20, C32, C60, C61, C62 (pads land >= 76%)

Symmetric nonpolar two-pin parts and pin headers fit equally at two rotations 180 degrees apart; the one closest to the CPL value was kept (noted per part in result.json): 123 parts.

## Collisions (JLC bodies overlapping, area > 0.01 mm^2)

None.

## Near misses (JLC bodies closer than 0.25 mm, not overlapping)

None.

## JLC bodies over another part's KiCad pads (area > 0.01 mm^2)

None.

JLC bodies extending past the board outline (KiCad courtyard outside the outline in brackets): J1 12.03 mm^2 (6.51), J2 245.05 mm^2 (416.76).

Rerun: `python3 -I jlc_footprint_check.py scan-controller.kicad_pcb <staged>/scan-controller-bom.csv out/jlc_footprint_check`
