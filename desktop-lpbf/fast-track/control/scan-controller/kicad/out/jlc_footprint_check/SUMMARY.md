# JLC footprint check: scan-controller.kicad_pcb

Generated 2026-12-21T19:24:32Z by `jlc_footprint_check.py`. Board `scan-controller.kicad_pcb`, CPL `out/jlc/scan-controller-cpl.csv`. JLC footprints: JLCEDA/EasyEDA official library (https://easyeda.com), cached in `/tmp/dl/easyeda`. Rotations are JLC's (counterclockwise-positive seen from the top, same sense as KiCad). Offsets are in KiCad's frame (x right, y down).

Parts in CPL: 190; fitted against a JLC footprint: 190; schematic symbols read for pin names: 229.

Confidence is for the rotation only: high = pin-numbered fit, unambiguous, pin numbering consistent; medium = rotation clear but pin 1/polarity rests on JLC's pin names or partly different pin numbers; low = polarity or pin mapping could not be verified, or the fit is ambiguous.

## Rotation changes (CPL -> JLC)

None.

## Position offsets above 0.20 mm (JLC's footprint origin is not KiCad's)

| Part | Offset x, y mm (KiCad frame) | CPL Mid X, Mid Y now | Mid X, Mid Y at JLC's origin |
|---|---|---|---|
| A1 | -0.312, -0.002 | 138.888, 84.502 | 138.576, 84.504 |
| J1 | 2.540, 0.000 | 150.500, 10.000 | 153.040, 10.000 |
| J2 | -16.620, 1.420 | 37.000, 10.680 | 20.380, 9.260 |
| J3 | 5.715, 0.000 | 99.000, 8.000 | 104.715, 8.000 |
| J4 | 7.620, 0.000 | 128.500, 8.000 | 136.120, 8.000 |
| J9 | 0.000, 1.270 | 53.750, 65.605 | 53.750, 64.335 |
| JP1 | -0.000, 1.270 | 160.790, 69.230 | 160.790, 67.960 |
| JP2 | -1.270, 0.000 | 88.880, 72.750 | 87.610, 72.750 |
| U22 | -0.723, -0.000 | 107.277, 37.000 | 106.554, 37.000 |

## Flagged or uncertain parts (rotation unchanged)

- **A1** (C41407547, COMM-SMD_L51.0-W21.0-P2.54_SC0916): JLC 180 = CPL, confidence medium. CPL position (138.888, 84.502) does not match the board (139.200, 84.500); pin numbers differ: KiCad-only ['D1', 'D2', 'D3'], JLC-only ['41', '42', '43']
- **C1** (C45162, CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD): JLC 180 = CPL, confidence low. polar part but polarity not verifiable from pin names (KiCad {'1': '~', '2': '~'}, JLC {'1': '1', '2': '2'}); fitted by pin number
- **D5** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 270 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D6** (C2287, LED0603-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D9** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D11** (C113958, SMA_L4.4-W2.6-LS5.0-RD): JLC 90 = CPL, confidence medium. JLC's pin names (1/2) carry no polarity; taken from C113957, which uses the same JLC footprint (pin 1 = cathode, pin 2 = anode/+)
- **D20** (C32677, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR): JLC 0 = CPL, confidence high. CPL position (52.565, 17.100) does not match the board (52.620, 17.100)
- **D21** (C32677, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR): JLC 270 = CPL, confidence high. CPL position (48.215, 17.315) does not match the board (48.215, 17.260)
- **D22** (C32677, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR): JLC 270 = CPL, confidence high. CPL position (44.195, 17.315) does not match the board (44.195, 17.260)
- **D23** (C32677, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR): JLC 270 = CPL, confidence high. CPL position (40.175, 17.315) does not match the board (40.175, 17.260)
- **D25** (C32677, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR): JLC 270 = CPL, confidence high. CPL position (32.135, 17.315) does not match the board (32.135, 17.260)
- **J1** (C441204, CONN-TH_2P-P5.08_KF2EDGR-5.08-2P): JLC 0 = CPL, confidence high. CPL position (150.500, 10.000) does not match the board (147.960, 10.000)
- **J2** (C77838, DSUB-TH_DS1037-25FNAKT74-0CC): JLC 0 = CPL, confidence medium. CPL position (37.000, 10.680) does not match the board (53.620, 12.100); pin numbers differ: KiCad-only ['0'], JLC-only ['26', '27']
- **J3** (C441184, CONN-TH_4P-P3.81_KF2EDGR-3.81-4P): JLC 0 = CPL, confidence high. CPL position (99.000, 8.000) does not match the board (93.285, 8.000)
- **J4** (C441185, CONN-TH_5P-P3.81_KF2EDGR-3.81-5P): JLC 0 = CPL, confidence high. CPL position (128.500, 8.000) does not match the board (120.880, 8.000)
- **J9** (C492401, HDR-TH_2P-P2.54-V-M): JLC 270 = CPL, confidence high. CPL position (53.750, 65.605) does not match the board (53.750, 66.875)
- **JP1** (C492401, HDR-TH_2P-P2.54-V-M): JLC 270 = CPL, confidence high. CPL position (160.790, 69.230) does not match the board (160.790, 70.500)
- **JP2** (C492401, HDR-TH_2P-P2.54-V-M): JLC 180 = CPL, confidence high. CPL position (88.880, 72.750) does not match the board (90.150, 72.750)
- **Q1** (C8545, SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR): JLC 180 = CPL, confidence high. CPL position (93.546, 26.365) does not match the board (93.525, 26.365)
- **Q2** (C8545, SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR): JLC 180 = CPL, confidence high. CPL position (82.383, 21.050) does not match the board (82.362, 21.050)
- **SW2** (C318884, SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5): JLC 0 = CPL, confidence low. pin numbers differ: KiCad-only [], JLC-only ['3', '4']; pin-numbered fit fails (best 1.125 mm, at 270) although the pad geometry fits (0.025 mm): JLC numbers these pads differently, so the rotation comes from pad geometry and pin 1/polarity needs a manual check; rotations [0, 180] fit equally (residuals tie); kept the one closest to the CPL value
- **U11** (C7666, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (78.033, 82.000) does not match the board (78.000, 82.000)
- **U13** (C7666, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (88.033, 82.000) does not match the board (88.000, 82.000)
- **U22** (C347258, SOT-89-3_L4.5-W2.5-P1.50-LS4.2-BR): JLC 180 = CPL, confidence high. CPL position (107.277, 37.000) does not match the board (108.000, 37.000)
- **U25** (C11334, SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (84.099, 36.000) does not match the board (84.000, 36.000)
- **U27** (C99395, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (87.033, 22.000) does not match the board (87.000, 22.000)
- **U30** (C6186, SOT-223-3_L6.5-W3.4-P2.30-LS7.0-BR): JLC 180 = CPL, confidence medium. CPL position (62.820, 38.500) does not match the board (63.000, 38.500); pin numbers differ: KiCad-only [], JLC-only ['4']
- **U50** (C16360, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (66.033, 69.000) does not match the board (66.000, 69.000)
- **U54** (C7666, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR): JLC 180 = CPL, confidence high. CPL position (88.033, 61.500) does not match the board (88.000, 61.500)

Pad-center residual above 0.10 mm (JLC's land pattern differs from KiCad's; the smallest share of a JLC pad lying on its KiCad pad is given):

- 0.500 mm, CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD: C1 (pads land >= 83%)
- 0.385 mm, COMM-SMD_L51.0-W21.0-P2.54_SC0916: A1 (pads land >= 81%)
- 0.330 mm, SO-8_L4.9-W3.9-P1.27-LS6.0-BL-EP: U1 (pads land >= 79%)
- 0.280 mm, SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR: U25 (pads land >= 80%)
- 0.250 mm, IND-SMD_L6.0-W6.0: L1 (pads land >= 77%)
- 0.230 mm, SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL: U33, U34, U35, U36, U38 (pads land >= 90%)
- 0.213 mm, SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR: U55, U56, U57 (pads land >= 89%)
- 0.211 mm, SMB_L4.6-W3.6-LS5.3-RD: D2 (pads land >= 100%)
- 0.200 mm, SMA_L4.3-W2.6-LS5.2-RD: D1 (pads land >= 90%)
- 0.192 mm, SMA_L4.4-W2.6-LS5.0-RD: D10, D11 (pads land >= 100%)
- 0.183 mm, SOT-89-3_L4.5-W2.5-P1.50-LS4.2-BR: U22 (pads land >= 82%)
- 0.159 mm, SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR: U11, U13, U27, U50, U54 (pads land >= 91%)
- 0.154 mm, SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR: D20, D21, D22, D23, D25 (pads land >= 99%)
- 0.150 mm, VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR: U10, U12, U51, U52 (pads land >= 100%)
- 0.125 mm, SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL: U26, U32 (pads land >= 99%)
- 0.118 mm, C1206: C4, C5, C20, C32, C60, C61, C62 (pads land >= 76%)

Symmetric nonpolar two-pin parts and pin headers fit equally at two rotations 180 degrees apart; the one closest to the CPL value was kept (noted per part in result.json): 120 parts.

## Collisions (JLC bodies overlapping, area > 0.01 mm^2)

None.

## Near misses (JLC bodies closer than 0.25 mm, not overlapping)

None.

## JLC bodies over another part's KiCad pads (area > 0.01 mm^2)

None.

JLC bodies extending past the board outline (KiCad courtyard outside the outline in brackets): J1 12.03 mm^2 (6.51), J2 245.05 mm^2 (416.76).

Rerun: `python3 -I jlc_footprint_check.py scan-controller.kicad_pcb out/jlc/scan-controller-bom.csv out/jlc_footprint_check`
