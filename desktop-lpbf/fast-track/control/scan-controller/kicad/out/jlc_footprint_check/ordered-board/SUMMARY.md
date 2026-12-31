# JLC footprint check: scan-controller.kicad_pcb

**The board and CPL as ordered** (PR 555, as merged into `claude/desktop-lpbf-fast-track` at ef2f4339), before the PS1/PS2 fix.

Generated 2026-12-21T19:25:14Z by `jlc_footprint_check.py`. Board `scan-controller.kicad_pcb`, CPL `out/jlc/scan-controller-cpl.csv`. JLC footprints: JLCEDA/EasyEDA official library (https://easyeda.com), cached in `/tmp/dl/easyeda`. Rotations are JLC's (counterclockwise-positive seen from the top, same sense as KiCad). Offsets are in KiCad's frame (x right, y down).

Parts in CPL: 190; fitted against a JLC footprint: 190; schematic symbols read for pin names: 229.

Confidence is for the rotation only: high = pin-numbered fit, unambiguous, pin numbering consistent; medium = rotation clear but pin 1/polarity rests on JLC's pin names or partly different pin numbers; low = polarity or pin mapping could not be verified, or the fit is ambiguous.

## Rotation changes (CPL -> JLC)

| Part | LCSC | JLC package | CPL -> JLC | Confidence | Basis |
|---|---|---|---|---|---|
| A1 | C41407547 | COMM-SMD_L51.0-W21.0-P2.54_SC0916 | 270 -> 180 | medium | residual 0.385 mm, next rotation +24.75 mm; pin numbers differ: KiCad-only ['D1', 'D2', 'D3'], JLC-only ['41', '42', '43']; pin names worded differently, no renumbering evident |
| D20 | C32677 | SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | 180 -> 0 | high | residual 0.154 mm, next rotation +1.60 mm; pin names worded differently, no renumbering evident |
| D21 | C32677 | SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | 90 -> 270 | high | residual 0.154 mm, next rotation +1.60 mm; pin names worded differently, no renumbering evident |
| D22 | C32677 | SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | 90 -> 270 | high | residual 0.154 mm, next rotation +1.60 mm; pin names worded differently, no renumbering evident |
| D23 | C32677 | SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | 90 -> 270 | high | residual 0.154 mm, next rotation +1.60 mm; pin names worded differently, no renumbering evident |
| D25 | C32677 | SOT-23-3_L3.0-W1.7-P0.95-LS2.9-BR | 90 -> 270 | high | residual 0.154 mm, next rotation +1.60 mm; pin names worded differently, no renumbering evident |
| J9 | C492401 | HDR-TH_2P-P2.54-V-M | 0 -> 270 | high | residual 0.000 mm, next rotation +1.80 mm; 90/270 equivalent (symmetric) |
| JP1 | C492401 | HDR-TH_2P-P2.54-V-M | 0 -> 270 | high | residual 0.000 mm, next rotation +1.80 mm; 90/270 equivalent (symmetric) |
| JP2 | C492401 | HDR-TH_2P-P2.54-V-M | 270 -> 180 | high | residual 0.000 mm, next rotation +1.80 mm; 0/180 equivalent (symmetric) |
| PS1 | C512048 | PWRM-TH_BXXXXS-1WR3 | 0 -> 270 | high | residual 0.000 mm, next rotation +4.02 mm; pin names worded differently, no renumbering evident |
| PS2 | C7465188 | PWRM-TH_B0512S-1WR3_C3019592 | 0 -> 270 | high | residual 0.000 mm, next rotation +4.02 mm; pin names worded differently, no renumbering evident |
| Q1 | C8545 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 0 -> 180 | high | residual 0.059 mm, next rotation +1.64 mm; pin names agree at 3 comparable pins |
| Q2 | C8545 | SOT-23-3_L2.9-W1.3-P1.90-LS2.4-BR | 0 -> 180 | high | residual 0.059 mm, next rotation +1.64 mm; pin names agree at 3 comparable pins |
| U1 | C477928 | SO-8_L4.9-W3.9-P1.27-LS6.0-BL-EP | 0 -> 270 | high | residual 0.330 mm, next rotation +3.89 mm; pin names agree at 9 comparable pins |
| U10 | C77273 | VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR | 0 -> 180 | high | residual 0.150 mm, next rotation +2.08 mm; pin names worded differently, no renumbering evident |
| U11 | C7666 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.159 mm, next rotation +1.92 mm; pin names agree at 2 comparable pins |
| U12 | C77273 | VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR | 0 -> 180 | high | residual 0.150 mm, next rotation +2.08 mm; pin names worded differently, no renumbering evident |
| U13 | C7666 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.159 mm, next rotation +1.92 mm; pin names agree at 2 comparable pins |
| U20 | C16496 | SMD-8_L9.8-W6.6-P2.54-LS10.3-BL | 270 -> 180 | high | residual 0.035 mm, next rotation +7.83 mm; pin names worded differently, no renumbering evident |
| U21 | C16496 | SMD-8_L9.8-W6.6-P2.54-LS10.3-BL | 270 -> 180 | high | residual 0.035 mm, next rotation +7.83 mm; pin names worded differently, no renumbering evident |
| U22 | C347258 | SOT-89-3_L4.5-W2.5-P1.50-LS4.2-BR | 0 -> 180 | high | residual 0.183 mm, next rotation +2.06 mm; pin names agree at 3 comparable pins |
| U23 | C428891 | SOIC-16_L10.3-W7.5-P1.27-LS10.3-BL | 270 -> 180 | high | residual 0.100 mm, next rotation +7.72 mm; pin names worded differently, no renumbering evident |
| U24 | C524800 | VSSOP-8_L3.0-W3.0-P0.65-LS5.0-BL | 0 -> 270 | high | residual 0.019 mm, next rotation +3.15 mm; pin names agree at 8 comparable pins |
| U25 | C11334 | SOT-23-3_L2.9-W1.6-P1.90-LS2.8-BR | 0 -> 180 | high | residual 0.280 mm, next rotation +1.55 mm; pin names agree at 3 comparable pins |
| U26 | C79274 | SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL | 0 -> 270 | high | residual 0.125 mm, next rotation +3.99 mm; pin names worded differently, no renumbering evident |
| U27 | C99395 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.159 mm, next rotation +1.92 mm; pin names agree at 5 comparable pins |
| U30 | C6186 | SOT-223-3_L6.5-W3.4-P2.30-LS7.0-BR | 0 -> 180 | medium | residual 0.000 mm, next rotation +2.66 mm; pin numbers differ: KiCad-only [], JLC-only ['4']; pin names agree at 3 comparable pins |
| U31 | C528653 | SOIC-16_L10.3-W7.5-P1.27-LS10.3-BL | 270 -> 180 | high | residual 0.100 mm, next rotation +7.72 mm; pin names worded differently, no renumbering evident |
| U32 | C428879 | SOIC-8_L4.9-W3.9-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.125 mm, next rotation +3.99 mm; pin names worded differently, no renumbering evident |
| U33 | C8963 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.230 mm, next rotation +3.95 mm; pin names agree at 8 comparable pins |
| U34 | C8963 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.230 mm, next rotation +3.95 mm; pin names agree at 8 comparable pins |
| U35 | C8963 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.230 mm, next rotation +3.95 mm; pin names agree at 8 comparable pins |
| U36 | C8963 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.230 mm, next rotation +3.95 mm; pin names agree at 8 comparable pins |
| U38 | C8963 | SOIC-8_L5.0-W4.0-P1.27-LS6.0-BL | 270 -> 180 | high | residual 0.230 mm, next rotation +3.95 mm; pin names agree at 8 comparable pins |
| U41 | C359074 | OPTO-SMD-4_L4.4-W4.1-P2.54-LS7.0-BL | 90 -> 0 | high | residual 0.000 mm, next rotation +4.80 mm |
| U42 | C359074 | OPTO-SMD-4_L4.4-W4.1-P2.54-LS7.0-BL | 90 -> 0 | high | residual 0.000 mm, next rotation +4.80 mm |
| U43 | C359074 | OPTO-SMD-4_L4.4-W4.1-P2.54-LS7.0-BL | 90 -> 0 | high | residual 0.000 mm, next rotation +4.80 mm |
| U44 | C359074 | OPTO-SMD-4_L4.4-W4.1-P2.54-LS7.0-BL | 90 -> 0 | high | residual 0.000 mm, next rotation +4.80 mm |
| U50 | C16360 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.159 mm, next rotation +1.92 mm; pin names agree at 2 comparable pins |
| U51 | C77273 | VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR | 0 -> 180 | high | residual 0.150 mm, next rotation +2.08 mm; pin names worded differently, no renumbering evident |
| U52 | C77273 | VSSOP-8_L2.4-W2.1-P0.50-LS3.2-BR | 0 -> 180 | high | residual 0.150 mm, next rotation +2.08 mm; pin names worded differently, no renumbering evident |
| U53 | C98856 | VSSOP-8_L2.3-W2.0-P0.50-LS3.1-BR | 0 -> 180 | high | residual 0.003 mm, next rotation +2.13 mm; pin names agree at 2 comparable pins |
| U54 | C7666 | SOT-23-5_L3.0-W1.7-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.159 mm, next rotation +1.92 mm; pin names agree at 2 comparable pins |
| U55 | C22046 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.213 mm, next rotation +1.87 mm; pin names agree at 2 comparable pins |
| U56 | C128412 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.213 mm, next rotation +1.87 mm; pin names worded differently, no renumbering evident |
| U57 | C22046 | SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR | 0 -> 180 | high | residual 0.213 mm, next rotation +1.87 mm; pin names agree at 2 comparable pins |

## Position offsets above 0.20 mm (JLC's footprint origin is not KiCad's)

| Part | Offset x, y mm (KiCad frame) | CPL Mid X, Mid Y now | Mid X, Mid Y at JLC's origin | CPL |
|---|---|---|---|---|
| A1 | -0.312, -0.002 | 139.200, 84.500 | 138.888, 84.502 | to change |
| J1 | 2.540, 0.000 | 147.960, 10.000 | 150.500, 10.000 | to change |
| J2 | -16.620, 1.420 | 53.620, 12.100 | 37.000, 10.680 | to change |
| J3 | 5.715, 0.000 | 93.285, 8.000 | 99.000, 8.000 | to change |
| J4 | 7.620, 0.000 | 120.880, 8.000 | 128.500, 8.000 | to change |
| J9 | 0.000, 1.270 | 53.750, 66.875 | 53.750, 65.605 | to change |
| JP1 | -0.000, 1.270 | 160.790, 70.500 | 160.790, 69.230 | to change |
| JP2 | -1.270, 0.000 | 90.150, 72.750 | 88.880, 72.750 | to change |
| U22 | -0.723, -0.000 | 108.000, 37.000 | 107.277, 37.000 | to change |

## Flagged or uncertain parts (rotation unchanged)

- **C1** (C45162, CAP-SMD_BD10.0-L10.3-W10.3-LS11.3-FD): JLC 180 = CPL, confidence low. polar part but polarity not verifiable from pin names (KiCad {'1': '~', '2': '~'}, JLC {'1': '1', '2': '2'}); fitted by pin number
- **D5** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 270 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D6** (C2287, LED0603-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D9** (C2286, LED-SMD_L1.6-W0.8-R-RD): JLC 0 = CPL, confidence medium. JLC numbers the pins differently: KiCad pad 1 (K) = JLC pin 2 (K), KiCad pad 2 (A) = JLC pin 1 (A); fitted by pin function
- **D11** (C113958, SMA_L4.4-W2.6-LS5.0-RD): JLC 90 = CPL, confidence medium. JLC's pin names (1/2) carry no polarity; taken from C113957, which uses the same JLC footprint (pin 1 = cathode, pin 2 = anode/+)
- **J2** (C77838, DSUB-TH_DS1037-25FNAKT74-0CC): JLC 0 = CPL, confidence medium. pin numbers differ: KiCad-only ['0'], JLC-only ['26', '27']
- **SW2** (C318884, SW-SMD_4P-L5.1-W5.1-P3.70-LS6.5-TL_H1.5): JLC 0 = CPL, confidence low. pin numbers differ: KiCad-only [], JLC-only ['3', '4']; pin-numbered fit fails (best 1.125 mm, at 270) although the pad geometry fits (0.025 mm): JLC numbers these pads differently, so the rotation comes from pad geometry and pin 1/polarity needs a manual check; rotations [0, 180] fit equally (residuals tie); kept the one closest to the CPL value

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

- C33 x PS2: 1.450 mm^2 (layer99 / layer99)
- C18 x PS1: 0.437 mm^2 (layer99 / layer99)
- C19 x PS1: 0.437 mm^2 (layer99 / layer99)

## Near misses (JLC bodies closer than 0.25 mm, not overlapping)

None.

## JLC bodies over another part's KiCad pads (area > 0.01 mm^2)

- PS1 body over C18 pad 1: 1.130 of 1.391 mm^2
- PS1 body over C19 pad 1: 1.130 of 1.391 mm^2
- PS2 body over C33 pad 1: 0.796 of 1.391 mm^2
- PS2 body over C33 pad 2: 0.796 of 1.391 mm^2

JLC bodies extending past the board outline (KiCad courtyard outside the outline in brackets): J1 12.03 mm^2 (6.51), J2 245.05 mm^2 (416.76).

Rerun: `python3 -I /tmp/jlcfp/jlc_check.py scan-controller.kicad_pcb out/jlc/scan-controller-bom.csv out/jlc_footprint_check/ordered-board`
