# JLCDFM on the released Gerbers: what each result is, and whether it matters (issue 551, 2026-12-25)

**Only one of JLCDFM's results matters for these five boards: vias in SMD pads.** It is an assembly-yield risk,
handled by inspecting the joints in [`../../../bring-up/CHECKLIST.md`](../../../bring-up/CHECKLIST.md) and testing the
gate chain before any laser is connected. Every other red result is same-net copper, spacing that doesn't matter to
how JLC solders this board, or silkscreen. Nothing is a short, and none of the released files needs to change.

Sterling ran JLCDFM (https://jlcdfm.com/) on the released Gerbers by hand. This review did not upload anything to it;
it reproduces each result from the files. Distances are **measured** from the released Gerbers and drill file (zip
sha256 `5414f062…8828`). Refs and nets come from `kicad/scan-controller.kicad_pcb`, which was only read. The solder
figures are an **estimate (model)**. Coordinates are mm in the Gerber frame, Y up. JLCDFM doesn't publish its rule
thresholds: JLC's help says each check shows its own alert levels inside the tool, and that a list keeps only the 50
lowest-level results (https://jlcpcb.com/help/article/DFM-Analysis-Result-View-Help). So each result was matched by
computing the candidate distances.

| Item | JLCDFM | What it is on this board | Our measurement | Matters? | Action |
|---|---|---|---|---|---|
| Via placed within a pad | warning, 203 on top copper | 294 of 343 vias have their hole in 290 SMD pads, on 159 parts, all on the pad's own net. The holes are open on top, tented on the bottom and unfilled; 287 are under paste. | 294 touch a pad; 280 lie entirely inside one; 273 lie entirely under paste. The 203 was not reproduced (§1). | **Yes: the one real assembly risk.** JLC paused on Dec 24 for this. | Accepted for this order (the order gate's one override). Inspect and test per the bring-up checklist. Rev A1: vias off the pads. |
| Via to pad | 0 and 0.03 mm | The 0.03 mm result is the GND via next to D5 pad 1 (GND): its ring overlaps the pad and its hole is 0.03 mm outside it. The 0 mm results are 18 vias whose ring touches a pad of their **own** net, hole outside the pad. | D5:1, hole edge 0.032 mm from the pad. 9 rings at 0.000 mm and 9 within 0.002 mm. The closest **different-net** via is 0.153 mm from a pad. | No short (the Dec 23 netlist check found 0). The D5 via is effectively another via in a pad: no mask web that thin can be made (JLC's minimum is 0.10 mm, published). | The DRC rule's minimum is now 0.10 mm, so the D5 via counts (291). Inspect D5 with the gate LEDs. |
| Mask opening to trace | 0.03 mm | 13 tracks within 0.05 mm of their **own** pad's opening (mask expansion is 0, so the opening is the pad) | 0.003-0.048 mm, for example U12:8 0.003, U53:3 0.027, D5:1 0.032. None of another net. The closest **different-net** track is 0.152 mm away. | No. JLC asks 0.09 mm between a mask opening and a neighboring trace (published) so that solder can't bridge to it; here every such trace is the pad's own net. | None |
| Through-hole to SMD | 19 results, closest 1.43 mm | Reproduced as pad edge to pad edge under 2.0 mm, mounting holes left out: 19 pairs | 1.425 mm at J4:1-4 to R41-R44 (same nets); 1.45 mm at J3 to D10 and D11; 6 different-net pairs at 1.51-1.99 mm | No. JLC solders through-hole parts from the bottom: its capabilities page says by wave, its FAQ says parts marked for wave soldering are assembled by hand. Either way the SMD parts are all on the top, and this board has none on the bottom. | Look for solder balls at J3, J4, J7, JP1 and JP2 |
| Silkscreen to pad and hole | red | KiCad already clipped the legend at every mask opening (6.8 of 495 mm²). Clipped: 79 labels and the GATE PERMIT frame, which crosses the J9:1-2 and J7:4 holes. 15 items sit over tented vias. | 81 items touch an opening; 125 are within 0.15 mm. No polarity or pin-1 mark is clipped. | No. Labels lose at most a third (J4, 32 %). | Check polarity with [`../../2026-12-23/placement/CHECKLIST.md`](../../2026-12-23/placement/CHECKLIST.md) |

**Most at risk are the gate chain's 0.5 mm-pitch toe vias:** U10 pins 1 and 5; U12 pins 1, 4 and 5; U51 pin 1;
U52 pin 8; U53 pins 1, 4, 5 and 8.

- Each barrel holds **3.0-4.4 times** the solder the stencil puts on the pad (estimate).
- Each sits **0.15 mm** from a pad of a different net (measured).

**Next are the SOT-23-5/6 gates U11, U13, U27, U50 and U54-U57:** 1.7-2.4 times, with a 0.35 mm gap.

**U57 pins 4 (`GATE_FINAL`) and 5 (`+3V3`) both have vias.**

- Each joint gets about 0.047 mm³ of solder, against 0.079-0.113 mm³ of barrel (estimate).
- The two openings are 0.35 mm apart (measured).
- A ball or bridge there holds `GATE_FINAL` high, which is the unsafe failure
  ([`../../../sim/spice/FAULTS.md`](../../../sim/spice/FAULTS.md)).

## Method

- **Gerbers.** The released zip was unzipped in `/tmp` and parsed with the Dec 23 converter
  (`../../2026-12-23/netlist/parse_gerbers.py`): F_Cu, F_Mask, F_Paste, B_Mask, the drill file and F_Silkscreen.
  The legend's clear block is KiCad's "subtract mask from silk".
- **Labels.** `dump_pcb.py` (pcbnew 9.0.8) reads refs and nets.
- **Matching.** `build_model.py` ties every F_Cu flash to its pad or via: 733 pads and 343 vias, none left over.
- **Checks and outputs:**
  - `checks.py` runs items 1-5 into `checks.json`.
  - `wicking.py` runs the model into `wicking.json` and `wicking_joints.csv`.
  - `figures.py` makes the figures; `results_json.py` makes `results.json`.

## 1. Via placed within a pad

![](fig1_via_in_pad.png)

**All 294 vias are on the pad's own net.**

- The top mask opens only the 733 pads, so a via is bare only inside a pad's opening.
- The bottom mask opens only the 102 through-hole pads, so every via is tented on the bottom.

**What we tried for JLCDFM's 203.** None of these definitions gives 203:

| Definition | Vias | Pads |
|---|---|---|
| hole touches the pad | 294 | 290 |
| center in the pad | 291 | 288 |
| hole entirely in the pad | 280 | 277 |
| ring entirely in the pad | 280 | 277 |
| ring in with ≥ 0.01 mm to spare | 176 | 173 |
| hole under paste | 287 | 283 |
| hole entirely under paste | 273 | 270 |
| ring touches, hole doesn't | 9 | 9 |

Splitting by aperture attribute, copper pour, pad size or via size doesn't give it either. The order gate's
`via_in_smd_pad` counts 291: the 294 less U1's four locked thermal vias, plus the D5 via of §2.

**Where the vias are.**

- By part: A1 32; U23 and U31 11 each; U32 7; U37 6; U1 and U57 5 each.
- By kind: capacitors 66, resistors 39, diodes and LEDs 34.
- **No paste:** 7 test points (TP3, TP10, TP16, TP21, TP31, TP42, TP45), so there the via costs nothing at assembly.
- **More than one via per pad:** C45:2 (2 vias) and U1's exposed pad (4).
- **Hole only partly in the pad:** the 11 VSSOP toe vias (55-68 %), U24:5 and U24:8 (2-3 %), and C45:2 (11 %).

## 2. Via to pad

![](fig2_via_to_pad.png)

**0.03 mm.** The GND via at (101.037, −39.549) overlaps D5 pad 1 (GND) with its ring.

- Its hole is 0.032 mm from the pad (0.036 mm from KiCad's pad polygon).
- A mask web that thin won't hold, so treat this hole as another via in a pad. The DRC rule's minimum is 0.10 mm for
  that reason, and the order gate counts it.

**0 mm: rings touching their own-net pad.**

- Touching: D5:1, U10:8, U12:3, U51:2, U41:4-U44:4 and U1:2.
- Within 0.002 mm: SW2:2 (2 vias), the U41-U44 pin 3 vias, and U41:2, U43:2 and U44:2.
- Their holes are 0.10-0.15 mm outside the pad, under the mask.

**Different nets.** No via comes within 0.15 mm of another net's pad. The closest is `NARM` to TP40:1 (`+12V_L`) at
0.1525 mm.

## 3. Mask opening to trace

![](fig3_mask_to_trace.png)

The mask expansion is 0, so each opening is its pad. Tracks that leave or pass their own pad, to a via or a neighbor
pin, come close:

| Pad (net) | Gap (mm) |
|---|---|
| U12:8 (+3V3) | 0.003 |
| U38:8 (+3V3_H) | 0.010 |
| U51:8 (+3V3) | 0.016 |
| C20:1 (+3V3_H) | 0.022 |
| C19:1 (+5V_H) | 0.025 |
| U34:3 (+3V3_H) | 0.027 |
| U53:3 (BTN_RC) | 0.027 |
| D5:1 (GND) | 0.032 |
| U24:2 (VREF_2V5) | 0.039 |
| U1:1 (GND) | 0.045 |
| C6:2 (BUCK_SW) | 0.048 |

- All are the pad's own net, on the same top-copper island.
- JLC's 0.09 mm opening-to-trace rule (published, https://jlcpcb.com/capabilities/pcb-capabilities) keeps solder off a
  neighboring trace. A mask shift here can bare a sliver of the same net, which can't short anything.

## 4. Through-hole to SMD

![](fig4_th_to_smd.png)

**19 pairs under 2.0 mm:**

- **Same net:**
  - J4:1-4 to R41:1-R44:1, 1.425 mm.
  - J3:1 to D11:1 and J3:3 to D10:1, 1.45.
  - J3:4 to R30:2, 1.60.
  - J1:1 to F1:1, 1.675.
  - J6:1 to C13:1 and JP2:1 to C62:2, 1.85.
  - J9:1 to SW2:1, 1.90.
  - J7:1 to R16:2 and J7:2 to R17:2, 1.925.
- **Different net:**
  - J3:4 (GND_L) to R30:1 (AOUT), 1.51.
  - J3:2 to TP43, 1.70.
  - JP1:1 (SERVICE) to A1:39 (VSYS), 1.86.
  - JP2:1 to U53:1 (DWELL_WIN), 1.975.
  - J7:1 (AUX1) to U13:2 and U13:3, 1.99.

With the mounting holes counted, MH3 to R37 (1.275) and MH2 to C32 (1.33) would come first, so JLCDFM leaves them
out.

**Why it doesn't matter here.** JLC's pages give two methods for through-hole parts: its PCBA capabilities page says
they are wave soldered (https://jlcpcb.com/capabilities/pcb-assembly-capabilities), and its FAQ says parts marked for
wave soldering are assembled by hand (https://jlcpcb.com/help/article/PCB-Assembly-FAQs). Both work from the bottom
side. The spacing rule protects SMD parts on the bottom from the wave, a selective nozzle or the iron, and this board
has none. A hole's top fillet reaches a few tenths of a millimeter past its ring (estimate), well short of 1.43 mm.

## 5. Silkscreen

![](fig5_silkscreen.png)

- **Labels:** 79 are clipped, by at most a third: J4 32 %, D3 29 %, D8 29 %, Q2 24 %.
- **The GATE PERMIT frame:** the only clipped line art. It crosses the J9:1-2 and J7:4 holes.
- **Silk over tented vias:** 15 items, including D5's bracket. About 0.3 mm of its 1.6 mm top bar may not print.
- **Polarity marks:** none of the 41 pin-1 triangles, diode bars, LED brackets or C1's "+" is clipped or within
  0.15 mm of an opening.

## 6. Vias in pads: estimate (model)

**Inputs:**

- **Measured:** paste aperture area (F_Paste), drill diameter, tented bottom.
- **Stencil 0.12 mm (assumed):** JLC picks 0.10, 0.12, 0.15, 0.18 or 0.20 mm by design and states no PCBA default
  (https://jlcpcb.com/capabilities/pcb-stencil-manufacturing). The ratios scale as 0.12/t.
- **Estimates:**
  - SAC305 paste at 50 % metal by volume, with 100 % transfer.
  - Barrel 1.6 mm long, bore 0.25-0.30 mm (25 µm plating), giving 0.079-0.113 mm³.
  - γ ≈ 0.5 N/m and θ ≈ 35°, giving about 6.5 kPa of capillary suction against 0.1 kPa of gravity head.

**If the tent leaks: the barrel fills.**

- It takes up to all the free solder.
- The joint keeps only the solder in gaps narrower than about the bore radius, under the lead.
- So the fillets go first. Leads that are lifted then open, and 0603 parts can tombstone.

**If the tent holds: only part of the solder goes.**

- Compressing the trapped air lets in about 6 % of the barrel, plus 5 % as the gas cools.
- That is 19-37 % of a small joint's solder.

**Trapped air.**

- It expands 74 % from room temperature to a 245 °C peak (JLC states 240 ± 5 °C for Standard PCBA, published):
  0.058-0.083 mm³ per via.
- The part after melting (5.7 %, a 0.2 mm bubble, 10-17 % of a small joint) goes into the joint.
- That leaves a void, or a burst that throws solder balls. Those balls bridge 0.15 mm gaps and can bridge 0.35 mm
  gaps.

| Footprint | Pads | Solder (mm³) | Barrel ÷ solder | Lost if sealed | Other-net gap (mm) |
|---|---|---|---|---|---|
| VSSOP-8 0.5 mm (U10, U12, U51-U53) | 11 | 0.026 | 3.0 (to 4.4) | 35 % | 0.15 |
| R 0603 | 33 | 0.044 | 1.8-3.5 | 21-35 % | 0.85 |
| C 0603 | 40 | 0.049 | 1.6-3.2 | 18-37 % | 0.65 |
| SOT-23-5/6 (U11, U13, U27, U50, U54-U57) | 25 | 0.046 | 1.7 (to 2.4) | 19 % | 0.35 |
| LED 0603 | 9 | 0.047 | 1.7 | 19 % | 0.70 |
| VSSOP-8 0.65 mm (U24; hole only 2-3 % in the pad) | 2 | 0.048 | 1.6 | 19 % | 0.15 |
| SOT-23 | 19 | 0.052 | 1.5 | 17 % | 0.66 |
| SOIC-8, SOIC-16W, SO-4, SOD-123, HSOP-8 | 68 | 0.06-0.28 | 1.0-1.4 | 12-16 % | 0.65 |
| 0805 | 15 | 0.083 | 0.9-1.0 | 11 % | 0.80 |
| 1206/1210 | 15 | 0.11-0.18 | 0.4-0.8 | 5-8 % | 0.98 |
| Power parts (U2, U30, D2, D10, D11, U20-U22) | 12 | 0.17-0.44 | 0.2-0.5 | 2-5 % | 0.35 |
| Pico 2 (A1), L1, C1 | 34 | 0.50-0.60 | 0.13-0.16 | 2 % | 0.94 |

The barrel can hold at least the joint's solder at 207 of the 283 pasted joints. The full ranking is in
`wicking_joints.csv`.

**Gate chain (55 pads with a via; R12, R60-R62 and C60 have none):**

| Parts | Pins with a via | Barrel ÷ solder | Gap (mm) |
|---|---|---|---|
| U10, U12, U51, U52, U53 | U10: 1, 5. U12: 1, 4, 5. U51: 1. U52: 8. U53: 1, 4, 5, 8. | 3.0-4.4 | 0.15 |
| **U57** | 1, 2, 3, **4 GATE_FINAL, 5 +3V3** | 1.7-2.4 | 0.35 |
| U11, U13, U27, U50, U54, U55, U56 | U11: 1, 2, 3, 5. U13: 3. U27: 2, 4. U50: 1, 2, 3, 5. U54: 1, 5. U55: 3, 5, 6. U56: 1, 2, 4, 5. | 1.7-2.4 | 0.35 |
| R8, R9, R13, R31-R35, R63-R65; C63, C64; Q2 | one pad each | 1.5-2.6 | 0.65-0.85 |
| C61, C62, U20, U21 | — | 0.4-0.9 | 0.76-0.98 |

What to inspect and test, and which faults matter, is in [`../../../bring-up/CHECKLIST.md`](../../../bring-up/CHECKLIST.md)
and [`../../../sim/spice/FAULTS.md`](../../../sim/spice/FAULTS.md). In short: look at the bottom side for solder in
via holes (that barrel filled, and its top joint lost its fillets), inspect the top at 10× or better, and ohm U57:4
to U57:5 before power-up.

## Published facts

- **JLCDFM:** no published thresholds found. The 2.0 mm through-hole-to-SMD limit is inferred from reproducing 19
  pairs at 1.43 mm.
- **Through-hole parts:** wave soldered (https://jlcpcb.com/capabilities/pcb-assembly-capabilities), or by hand for
  parts marked for wave soldering (https://jlcpcb.com/help/article/PCB-Assembly-FAQs).
- **Mask:** minimum web 0.10 mm (green, 1 oz); 0.09 mm from an opening to a neighboring trace; 1:1 openings
  accepted (https://jlcpcb.com/capabilities/pcb-capabilities).
- **Stencil:** JLC's choice of 0.10-0.20 mm (https://jlcpcb.com/capabilities/pcb-stencil-manufacturing).
- **Via filling:** resin plugging and capping is the default only from 6 layers up
  (https://jlcpcb.com/capabilities/pcb-capabilities, https://jlcpcb.com/help/article/via-in-pad-pofv-guide).
- **Reflow:** 240 ± 5 °C for Standard PCBA (https://jlcpcb.com/capabilities/pcb-assembly-capabilities).

## Files

- **Scripts:**
  - `dump_pcb.py` runs on system python3 with pcbnew: `python3 dump_pcb.py ../../../kicad/scan-controller.kicad_pcb /tmp/jdfm/work/pcb.json`.
  - The rest run in a venv with gerbonara, shapely, scipy and matplotlib, after unzipping the Gerbers to
    `/tmp/jdfm/gerb`. Each uses `python -I -B <script> /tmp/jdfm/work .`, except `parse_layers.py`, which takes
    `/tmp/jdfm/gerb /tmp/jdfm/work`, and `results_json.py`, which takes `.`.
  - Order: `parse_layers.py`, `build_model.py`, `checks.py`, `wicking.py`, `figures.py`, `results_json.py`.
- **Results:** `checks.json`, `wicking.json`, `wicking_joints.csv`, `results.json`.
- **Figures:** `fig1_via_in_pad.png` to `fig5_silkscreen.png`.
  - Colors: copper blue, mask openings orange, paste hatched aqua, silk yellow, clipped silk gray, holes black.
