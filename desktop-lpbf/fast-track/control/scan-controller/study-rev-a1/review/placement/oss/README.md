# The placement check on open-source boards

`../scripts/placement_check.py` is meant to be a general gate: it should work on boards it was not written for. This
folder runs it on 17 public KiCad boards and records what it found and whether each finding is real. It also holds a
data-sheet rules file for one of them (Libre Solar BMS C1), and shows that planted faults fail the check for the right
reason. Checker: `../scripts/` with the fixes of section 4 applied (fix G with one change, see there), levels as
review ratings, and explicit decouple rules taking over the generic check. KiCad 9.0.8's pcbnew module. The reports in
`out/` are from that checker. Section 1's verdicts were made on the checker before the fixes (`3e878e7a`), and they
are what the fixes were written from.

Nothing from the third-party repositories is copied here. The board files stay in their own clones, cited by URL and
commit. The reports in `out/` hold only measurements, reference designators and net names.

| File | What it is |
|---|---|
| `run_oss.py` | runs the checker on every board in its list (or on one file) and writes `out/` |
| `plant_fault.py` | plants a fault in a copy of a board: moves parts about 35 mm away, or marks one not fitted |
| `rules/generic-only.json` | the generic rules alone, at their defaults |
| `rules/generic-olimex.json` | the same, plus `unfitted_value_regex` for Olimex's `NA(...)` values (needs fix A below) |
| `rules/libresolar-bms-c1.json` | the BMS C1's own rules, from its data sheets (section 2) |
| `out/summary-generic.md`, `.json` | section 1's table; `out/<board>-generic.md` and `.json` are the per-board reports |
| `out/libresolar-bms-c1-own-rules.md`, `.json` | section 2 |
| `out/planted-*.md`, `.json` | section 3, current checker |
| `out/patched-planted.txt` | section 3, run when the fixes were first tried (kept as the record) |
| `out/patched-vs-current-generic.txt` | every result on the 17 boards that changed with the fixes (section 4; kept as the record) |
| `suggested/kicad_board.diff`, `suggested/placement_check.diff` | the fixes as diffs against `3e878e7a`; applied in `5829d950`, fix G with the change in section 4 |

## How to rerun

The boards are untrusted data. Clone them outside this checkout, never run anything from them, and run Python with
`-I`. Clone each repository into `/tmp/oss/<folder>` (folder names are in `BOARDS` in `run_oss.py`) and check out the
commit in the table:

```bash
mkdir -p /tmp/oss && cd /tmp/oss
git clone https://github.com/LibreSolar/bms-c1 libresolar-bms-c1 && git -C libresolar-bms-c1 checkout 7c2dcc1c4f26
# ... likewise for each row of the table
# Raspberry Pi RP2350 minimal (2024): unzip this archive into /tmp/oss/rpi-rp2350-minimal-2024/
#   https://web.archive.org/web/20251127004935id_/https://datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip
#   (sha256 a72b03e753b83c49e5cf5edb9e1a5f7b31b2b2ea10433833a3bb8ba9e3d546cf)
cd -    # back to this folder
python3 -I run_oss.py                                   # section 1 -> out/summary-generic.md (about 30 s)
python3 -I run_oss.py --only libresolar-bms-c1 --rules rules/libresolar-bms-c1.json --tag own-rules   # section 2
```

Section 3. Copies go to `/tmp`, and the clone is never written:

```bash
cp /tmp/oss/libresolar-bms-c1/kicad/bms-c1.kicad_pcb /tmp/bms-c1-original.kicad_pcb
python3 -I plant_fault.py /tmp/bms-c1-original.kicad_pcb /tmp/bms-c1-cout-moved.kicad_pcb --move C17,C18 --distance 35
python3 -I plant_fault.py /tmp/bms-c1-original.kicad_pcb /tmp/bms-c1-u4-dnp.kicad_pcb --dnp U4
python3 -I plant_fault.py /tmp/bms-c1-original.kicad_pcb /tmp/bms-c1-u1-dnp.kicad_pcb --dnp U1
for b in original cout-moved u4-dnp u1-dnp; do for m in routed unrouted; do
  X=""; [ $m = unrouted ] && X="--extra --unrouted"
  python3 -I run_oss.py --board /tmp/bms-c1-$b.kicad_pcb --name planted-$b-$m --rules rules/generic-only.json --tag generic $X
  python3 -I run_oss.py --board /tmp/bms-c1-$b.kicad_pcb --name planted-$b-$m --rules rules/libresolar-bms-c1.json --tag own-rules $X
done; done
```

Section 4. The fixes are applied now. To see the checker before them, copy `../scripts/kicad_board.py` and
`placement_check.py` as of commit `3e878e7a` to `/tmp/before/scripts/`, and run the commands above with
`--checker /tmp/before/scripts/placement_check.py --out /tmp/before-out`. The Olimex boards with fix A:
`python3 -I run_oss.py --only olimex-esp32-evb-L olimex-esp32-poe-M2 olimex-esp32-poe-iso-O --rules rules/generic-olimex.json --tag olimex`.

## 1. Generic rules on every board that loads

`rules/generic-only.json` runs the five generic rules at their defaults, with nothing board-specific. Gate: must and
should.

| Board | Repository | Commit | Cu layers | Checks | Pass | Fail before the fixes | Fail now |
|---|---|---|---|---|---|---|---|
| Libre Solar BMS C1 (rev v0.4.2) | https://github.com/LibreSolar/bms-c1 | `7c2dcc1c4f26` | 4 | 26 | 25 | 0 | 0 |
| SparkFun XRP Controller | https://github.com/sparkfun/SparkFun_XRP_Controller | `86c4cd7fbc40` | 6 | 65 | 63 | 0 | 0 |
| Great Scott Gadgets HackRF One | https://github.com/greatscottgadgets/hackrf | `6166455ade26` | 4 | 180 | 179 | 1 | 0 |
| Great Scott Gadgets Cynthion | https://github.com/greatscottgadgets/cynthion-hardware | `40cbd9df5fc5` | 6 | 118 | 118 | 0 | 0 |
| Glasgow Interface Explorer revC3 | https://github.com/GlasgowEmbedded/glasgow | `dea426cd629d` | 4 | 150 | 150 | 0 | 0 |
| mjbots moteus x1 | https://github.com/mjbots/moteus | `5d9c6693123a` | 6 | 86 | 85 | 1 | 0 |
| mjbots moteus (hw/r5) | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 56 | 53 | 2 | 1 |
| mjbots moteus c1 | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 50 | 48 | 0 | 0 |
| mjbots mjuart | https://github.com/mjbots/moteus | `5d9c6693123a` | 4 | 5 | 3 | 2 | 2 |
| Antmicro Jetson Nano Baseboard | https://github.com/antmicro/jetson-nano-baseboard | `d8d0b2d71ab4` | 8 | 104 | 96 | 7 | 3 |
| Bitaxe Gamma | https://github.com/bitaxeorg/bitaxeGamma | `f04c421e28d2` | 4 | 63 | 54 | 9 | 8 |
| Opulo LumenPnP motherboard | https://github.com/opulo-inc/lumenpnp | `64cf68d5b798` | 4 | 128 | 114 | 14 | 10 |
| Olimex ESP32-PoE rev M2 | https://github.com/OLIMEX/ESP32-POE | `a48aefca610e` | 4 | 31 | 27 | 4 | 2 |
| Olimex ESP32-PoE-ISO rev O | https://github.com/OLIMEX/ESP32-POE-ISO | `c19307ecd8a9` | 4 | 33 | 28 | 5 | 3 |
| Olimex ESP32-EVB rev L | https://github.com/OLIMEX/ESP32-EVB | `a3ec2f448109` | 2 | 37 | 33 | 3 | 2 |
| Raspberry Pi RP2350A minimal (2024) | Wayback copy of datasheets.raspberrypi.com/rp2350/Minimal-KiCAD.zip | zip `a72b03e7...` | 2 | 35 | 35 | 0 | 0 |
| Raspberry Pi RP2350B minimal (2024) | same archive | zip `a72b03e7...` | 2 | 41 | 41 | 0 | 0 |
| **Total, 17 boards** | | | | **1258** | **1182** | **48** | **31** |

The remaining checks are info lines. "Fail now" is the checker with the section 4 fixes, whose per-board reports
are in `out/` (its check counts differ slightly, since some checks turn to info lines). 9 of the 17 boards pass with
the generic rules alone. Full commit hashes are in `out/summary-generic.json`. Where a repository holds
several revisions, the latest one was checked, and older ones were skipped: Olimex's earlier revisions, moteus c1
r1.0 to r1.2 and x1 r1, and Glasgow revA to revC2. Panelized copies (SparkFun's `Production/` folders) were skipped too.

Not checked:
- KiCad 10 files (format 20260206), which KiCad 9 can't read: Glasgow revD0 and revD1, Raspberry Pi's current RP2350A
  minimal (R4-S1), and both SparkFun IoT RedBoard ESP32-P4 boards.
- KiCad 4 and 5 files, outside the brief: Prusa's MINI Buddy board, Libre Solar's MPPT 2420 HC, Glasgow's test jig,
  and HackRF's add-on boards.
- Not routed: mjbots' `aux2-hall-sample`.

### Each failure, judged from the board

Verdicts:
- **true**: the board really lacks what the rule asks for.
- **marginal**: at most about 3 mm over a generic limit, where no data sheet gives a number.
- **unclear**: the part's data sheet isn't public.
- **false positive**: the checker is wrong. The table names the fix that removes it; the fixes are in section 4.

Measurements are the checker's own geometry, KiCad's connectivity for every "no copper path", and renders where needed.
The generic limits are a gap of 5 mm and 12 mm of copper for decoupling, 6 and 15 mm for inductors, 20 mm for
capacitors serving something, and 20 mm of copper for protection.

**Tally: 12 true, 8 marginal, 6 unclear, 22 false positives.** The fixes remove 17 of the 22, or 18 with
`rules/generic-olimex.json`. On two marginal ones the fixes correct the reason, which was "no copper path". The
fixes add no failure on any of the 17 boards.

| Board | Check | Verdict | Why |
|---|---|---|---|
| HackRF One | U15 pin 5 on VBUS: "no capacitor on this net" | false positive (C1) | U15 is an ESD array (Murata LXES1TBCC2-004, value "TVS"). Its supply pin only biases the clamp diodes, and VBUS has no capacitor anywhere, so nothing is misplaced |
| moteus x1 | D3.1 (SMBJ51D) on V+: 28.7 mm of copper from J1.P, Q3.3 nearer (26.5 mm) | false positive (D2) | a clamp on the input bus among the bridge transistors it protects. Being "nearer the connector than every transistor" is the wrong test for a rail clamp |
| moteus hw/r5 | L1.1 to C5 on +5V, 0.8 mm apart: "no copper path" (must) | false positive (K1) | KiCad shows the net fully routed. L1.1 is a 1.5 x 3.6 mm pad whose end overlaps a +5V pour island, but its center is 1.25 mm outside the island's box, and the model only tests pads whose center is within 1 mm. Fixed: 2.9 mm of copper, pass |
| moteus hw/r5 | U2 (TLV70233) pin 1: C5 at 5.6 mm, "no copper path" | marginal (reason fixed by K1) | same bug. Fixed: 6.7 mm of copper, so the 5.6 mm gap is still 0.6 mm over |
| mjuart | U1 (FT231XQ) VCC pin 12 on +5V: C2 at 6.3 mm, 13.1 mm of copper | marginal | 1.3 mm over the gap and 1.1 mm over the copper limit, on a 24.6 x 14.1 mm board |
| mjuart | U1 VCCIO pin 20 on +3V: C6 at 7.9 mm, 10.3 mm of copper | marginal | VCCIO is tied to 3V3OUT (pin 10), and C6 is the only capacitor on +3V |
| Jetson baseboard | IC2 (TPD8S009) pin 13: C34 at 9.7 mm | false positive (C1) | a pure HDMI ESD array |
| Jetson baseboard | IC7 (HD3SS3220) pin 30 on 5V0_SYS: C34 (47 uF) at 5.5 mm | marginal | 0.5 mm over. The nearest capacitors are bulk (47 uF, then 10 uF at about 8 mm); the nearest 100 nF is about 12 mm away |
| Jetson baseboard | IC18 (TPD8S009) pin 13: C27 at 6.2 mm | false positive (C1) | as IC2 |
| Jetson baseboard | IC13 (SN74LVC1G126) pin 5: C34 (47 uF) at 5.8 mm | marginal | 0.8 mm over; the nearest 100 nF (C71) is about 7 mm away |
| Jetson baseboard | IC11 (SN74LV1T125) pin 5 to C5, 0.8 mm apart: "no copper path" | false positive (K2) | a 0.23 mm track ends 0.115 mm from C5's pad: its round end touches the pad, its center line doesn't. Fixed: 1.1 mm of copper, pass |
| Jetson baseboard | IC5 (FT232R) pin 1 on 1V8_DBG: C66 at 11.2 mm, 15.3 mm of copper | true | C66 is the only capacitor on 1V8_DBG, 11 mm from the pin it serves |
| Jetson baseboard | D9 (ESD5B5) on 5V0_SYS: 59.2 mm of copper from J6.49, IC13 nearer | false positive (D2) | a rail clamp beside the rail's bulk capacitors (C64 at 0.8 mm, C59 at 2.6 mm, both 47 uF), nowhere near a connector on that rail (J6.49 is 48.7 mm away in a straight line) |
| Bitaxe Gamma | C22 (1 uF) on /ESP32/EN: nearest fitted user U4.3 at 23.9 mm (must) | false positive (B) | the EN delay RC (R16 10k, C22 1 uF), with C22 at the button SW1, counted as a supply by the 0.5 uF test. The placement does break Espressif's "make the CHIP_EN trace as short as possible", but that is a named rule's business (as U5-EN-RC on the BMS) |
| Bitaxe Gamma | U10 (EMC2101) pin 1 on /3V3: nearest capacitor C49 at 38.2 mm | true | the fan controller has no bypass capacitor of its own |
| Bitaxe Gamma | U9 (SN74AVC4T774) pin 16: C47 at 5.3 mm, "no copper path" | marginal (reason fixed by K2) | a 0.508 mm track's center line passes 0.05 mm outside C47's pad, so its edge overlaps the pad. Fixed: 7.4 mm of copper, so the gap is 0.3 mm over |
| Bitaxe Gamma | U8 (BM1370) VDD1_0, VDD2_0, VDD3_0, VDD2_1, VDD1_1: 1 uF at 5.0 to 6.4 mm | unclear (5 checks) | the stacked-domain capacitors sit just outside the package; Bitmain's data sheet isn't public, so nothing sets a limit |
| Bitaxe Gamma | U8 pin 31 on /VDD: C40 at 8.0 mm, 13.5 mm of copper | unclear | the core rail, fed through L1 (300 nH); no data sheet |
| LumenPnP | U2 (pin 8 on /Power/VIN) and U3 (pin 5 on Net-(C10-Pad2)) | false positive (C2), 2 checks | FDS4435BZ P-MOSFETs with U references (pin functions S, G, D) |
| LumenPnP | U14 (XGZP6857D) VDD pin 2: C119 at 4.9 mm, 13.5 mm of copper | true (minor) | the capacitor is near, but its copper detours to 13.5 mm, which is what the copper limit is for |
| LumenPnP | U1, U19, U20, U21 (value "~") on VDC | false positive, no generic fix (4 checks) | the schematic (`mosfet.kicad_sch`, one sheet used four times) says these are PESD24VS2UT ESD diodes, but their board value is empty. Nothing on the board marks them as protection, so the remedy is `"skip"` in a rules file |
| LumenPnP | U27 (PESD3V3S2UT) on +3.3V | false positive (C1) | ESD diodes |
| LumenPnP | U5 (STM32F407) VDD pin 11: C32 at 5.7 mm | marginal | 0.7 mm over; C32 is also the nearest capacitor to VBAT (pin 6) |
| LumenPnP | U5 VDD pin 19, VREF+ pin 21, VDDA pin 22: C28 at 8.5, 7.5 and 7.0 mm | true (3 checks) | no capacitor on that side of the package, where the crystal sits. ST's AN4488 wants 100 nF at each VDD pin, and 1 uF plus 10 nF at VDDA and VREF+ |
| LumenPnP | U18 (SN74LVC2G34) pin 5 on +5V: C12 at 21.4 mm | true | the buffer has no bypass capacitor |
| LumenPnP | U24 (PESD3V3S2UT) on RESET: "U24.1 is nearer the connector" | false positive (D1) | the clamp counted itself as the IC ahead of it. Fixed: 30.6 mm from J2.10 with no IC pin nearer, pass |
| Olimex ESP32-PoE M2 | U6 (ESP32-WROOM-32E) pin 2 on +3.3V: nearest capacitor at 59.7 mm | true | no capacitor at the module's supply pin, where Espressif's reference circuit has 10 uF and 0.1 uF. The board works only because the module carries its own |
| Olimex ESP32-PoE M2 | U9 (TPS2378) VDD pin 1: C27 at 16.1 mm | true | both input capacitors of the PoE interface are far from it: C27 (15 uF electrolytic, VDD to RTN) at 16.1 mm, and C24 (100 nF, VDD to VSS) at about 20 mm |
| Olimex ESP32-PoE M2 | U9 VSS pins 4 and 9 (net "Spare2") | false positive (C3), 2 checks | VSS is the controller's own return (the PoE input's negative side), not a supply |
| Olimex ESP32-PoE-ISO O | U6 pin 2 on +3.3V: nearest capacitor at 39.3 mm | true | as on the M2 |
| Olimex ESP32-PoE-ISO O | U5 (TX4138 buck) Vin pin 3: C27 at 6.3 mm | true | the only input capacitor from Vin to the buck's ground is a 15 uF electrolytic, 6.3 mm away. C24, the one ceramic, goes to VSS instead |
| Olimex ESP32-PoE-ISO O | U2 (TPS2378) VDD pin 1: C27 at 13.5 mm | marginal | with fix C3 the VDD-to-VSS capacitor C24 counts: 6.3 mm, 12.0 mm of copper |
| Olimex ESP32-PoE-ISO O | U2 VSS pins 4 and 9 | false positive (C3), 2 checks | as on the M2 |
| Olimex ESP32-EVB L | U3 (ESP32-WROOM-32E) pin 2 on +3.3V: nearest capacitor at 51.4 mm | true | as on the PoE boards |
| Olimex ESP32-EVB L | U8 "NA(NCP303LSN27T1G(SOT-23-5))" on /ESP_EN | false positive (A) | Olimex marks unfitted parts by value (`NA(...)` or `NA/...`, 12 to 16 parts per board), not with KiCad's DNP flag. The checker takes them as fitted, which can also make a check pass wrongly. Use `rules/generic-olimex.json` with fix A |
| Olimex ESP32-EVB L | U2 (TPS62A02A) pin 3 to C37, 1.5 mm apart: "no copper path" | false positive (K2) | a 1.27 mm track ends 0.39 mm from U2.3's pad, so its round end overlaps the pad. Fixed: 1.3 mm of copper, pass |

False positives by cause:

| Cause | Count | Fix |
|---|---|---|
| path model | 3 | K1, K2 |
| ESD arrays judged as loads | 4 | C1 |
| ESD diodes with an empty value | 4 | rules-file `skip` only |
| VSS pins on a net not named like a ground | 4 | C3 |
| transistors with U references | 2 | C2 |
| rail clamps judged as connector protection | 2 | D2 |
| a clamp ahead of itself | 1 | D1 |
| an EN delay capacitor taken for a supply | 1 | B |
| unfitted parts marked by value | 1 | A |

## 2. Libre Solar BMS C1: its own rules from its data sheets

Board: https://github.com/LibreSolar/bms-c1 at `7c2dcc1c4f266ce2a977c386ddaa4319f1ed1095` (rev v0.4.2, 4 layers).
It carries a BQ76952 battery monitor, an LMR38010 buck to 3.3 V, an ESP32-C3-MINI-1 module, and two transceivers:
an SN65HVD230 (CAN, on connector J4) and an SN65HVD75 (RS-485).

Data sheets read; the layout clauses are quoted in each rule's `source`:

- TI LMR38010, SNVSC73B: https://www.ti.com/lit/ds/symlink/lmr38010.pdf. Sections 9.2.2.6, 9.5.1, 9.5.1.1 and Figure 9-16.
- TI BQ76952, SLUSE13B: https://www.ti.com/lit/ds/symlink/bq76952.pdf. Sections 16.2 and 18.1, and Figure 16-2.
- Espressif ESP32-C3-MINI-1 data sheet v2.3 (Figure 9-1), and the ESP32-C3 Hardware Design Guidelines (schematic
  checklist): https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/
- TI SN65HVD230, SLOS346O, sections 12 and 13.1. TI SN65HVD75, SLLSE11H, sections 11 and 12.1.
- Nexperia PESD2CANFD (v.4, 2020-08-11), section 10.
- onsemi ESD5B5.0ST1G has no layout section, so TI's ESD layout guide SLVA680A stands in.
- Also TI SLYT614 (buck layout) and AN-1229 / SNVA054C (catch diode).

Almost every clause says "as close as possible" without a number. Where one does, the limit is one of three
engineering tiers, fixed before the board was measured and labeled as such in each rule:

| Tier | For | Gap | Copper | Loop |
|---|---|---|---|---|
| A | the converter's hot loop and bootstrap | 2 mm | 5 mm | 15 mm |
| B | IC bypass and filter parts | 3 mm | 8 mm | 20 mm |
| C | RC delays and bulk capacitors | 10 mm | 20 mm | |

Two figures are the only numbers these data sheets give, and they are used as written: LMR38010's "minimum 4 x 3
array of 10-mil thermal vias", and the TI transceivers' "at least two vias for VCC and ground connections of bypass
capacitors and protection devices".

**Levels** follow the scan controller's convention (`scripts/scan_rules.py`): a level is how bad a miss would be.
- **should**: a miss would cost a bench day or a respin. 7 rules: the buck's high-frequency input and bootstrap
  capacitors, its two output capacitors at the inductor, the BQ76952's REG18 capacitor and the Kelvin pair from the
  shunt. Also the generic rules.
- **later**: the other 26 rules, listed under the verdict and never failing the gate.

No rule is must. A reviewer who counts the current reading as a safety matter would raise the Kelvin pair to must.

**Result:** 59 checks (33 named rules plus the 26 generic ones): 42 pass, 10 fail, 7 info. **Gate (must, should):
passed.**
- All 7 should rules pass: C40 0.9 mm from VIN with a 6.1 mm loop; C24 0.4 mm from BOOT and SW; C17 1.1 mm and C18
  3.4 mm from the inductor; REG18's C20 1.3 mm; and the Kelvin pair at 12.8 and 12.2 mm with no layer change.
- Six of the info lines are the generic supply check deferring to an explicit decouple rule (new in `3e878e7a`). The
  seventh is D12, whose copper is a pour the path model doesn't follow.
- Among the later rules, these pass: the bulk input capacitor, the feedback divider (0.4 and 0.9 mm from FB), the
  catch diode, the module's 3V3 capacitors, both transceivers' bypass capacitors and the USB ESD diodes.

**The 10 failures are all `later`:**

| Rule | Measured | Verdict |
|---|---|---|
| U3-thermal-vias (min 12) | "0 vias in the pad" | **The board deviates from the data sheet, and the checker under-counts.** The footprint has 6 plated holes of 0.2 mm in the pad, where 9.5.1.1 asks for at least 12 of 10 mil. The data sheet's own land pattern calls the vias optional, and at this board's load the consequence is small. The checker counts only board vias, so it says 0. With fix E it says 6, still a fail |
| U4-BAT-cap, U4-BAT-HF | 6.0 and 4.2 mm; loops 30.5 and 28.5 mm | **The rule is wrong.** The data sheet asks only for "a capacitor from the pin to VSS", with no distance. My loop limit can't be met by any placement: VSS (pin 17) is on the far side of the package from BAT (pin 47), so the return alone runs about 20 mm |
| U4-SRP-filter-cap, U4-SRN-filter-cap | C28 at 3.7 and 3.8 mm, 4.5 mm of copper | **The rule is stricter than the data sheet.** The clause is "close to the device, rather than close to the sense resistor". C28 is 4.5 mm of copper from the pins, the shunt is more than 12 mm away beyond the filter resistors, and C27 (100 pF) sits in front at 2.2 mm. The board does what the data sheet asks; tier B's 3 mm is tighter than a two-capacitor stack allows |
| U5-EN-RC | C47 32.1 mm from EN, 36.2 mm of copper | **The board deviates from the guideline.** The EN delay capacitor sits at the reset button S2, so 36 mm of EN trace runs to the module, against Espressif's "make the CHIP_EN trace as short as possible" |
| U1-VCC-cap-vias, U2-VCC-cap-vias, D8-ground-vias | 1 via each | **The board deviates from the data sheet (minor).** C21, C36 and D8 each have one ground via within 1 mm, where both TI transceiver data sheets ask for at least two |
| D8-CANL-at-J4 | 15.8 mm of copper from J4.2, about 6 mm on to U1 | **The board deviates (minor).** D8 is 8.2 mm from J4.2 in a straight line but 2.8 mm from U1.6. It sits nearer the transceiver than the connector, against "as close to the connector as possible" (Nexperia, TI) and SLVA680's protected IC "much further from the TVS than the TVS is to the connector". CAN_H passes (10.4 mm) |

One pass came for the wrong reason. U3-FB-away-from-SW passed because the switch node has no tracks (it is all
pour), and `apart` ignores pours. Measured by hand, the FB trace runs 3.3 mm from the SW pour on F.Cu, so the board is
fine. With fix F the check measures the pour itself: 3.34 mm, pass.

Outside placement, and not judged here:
- The input capacitance is 2 x 2.2 uF nominal, where LMR38010's 9.2.2.6 asks for at least 4.7 uF effective.
- The ESP32 antenna keep-out needs a rule type the checker doesn't have.
- D12 (SMCJ70A, across the battery terminals) has no named rule, because its data sheet wasn't read.

## 3. Planted faults (copies of the BMS C1 in /tmp)

`plant_fault.py` moved C17 35.0 mm and C18 40.0 mm, each to a free spot: on the board, clear of every courtyard,
track and via. C18 found nothing free between 31 and 39 mm. It also set the DNP flag on U4, and then on U1. The
original copy's sha256 matches the clone, and the clone's `git status` is clean.

The gate is the default (must and should) throughout. In the generic file, the inductor and serves rules default to
must. In the BMS file they are should, as are the rules for C17 and C18.

| Board | Mode | Generic rules | BMS rules |
|---|---|---|---|
| original | routed | passed | passed (10 `later` misses listed) |
| original | `--unrouted` | **failed** on one `should` check that is not a planted fault: D12 on /BAT+, 24.9 mm of estimated copper from P1.1, with Q2.2 nearer. On the routed board this check is info (the copper is a pour the path model doesn't follow) | **failed** on the same D12 check, nothing else |
| C17 and C18 moved 35 and 40 mm | routed | **failed**: `auto:inductor:L2:+3V3` (must); the nearest capacitor to ground is C19, 20.7 mm away with 35.5 mm of copper | **failed**: `U3-COUT-at-L2` and `U3-COUT2-at-L2` (should), 30.3 and 26.7 mm apart, "no copper path on one net" (the moved pads left their tracks); plus the inductor rule |
| same | `--unrouted` | **failed**: the same rule, 25.8 mm of estimated copper; plus D12 | **failed**: the two output-capacitor rules (37.9 and 33.4 mm estimated) and the inductor rule; plus D12 |
| U4 (BQ76952) marked not fitted | routed and unrouted | **failed**: `auto:serves:C20`, `C25`, `C29` (must), "every part on this net is unfitted (nearest: U4.24, 1.3 mm)"; unrouted, D12 too | **failed**: the same three (should). The named U4 rules are skipped as "not fitted: U4" |
| U1 (SN65HVD230) marked not fitted | routed | before fix G: passed, **not caught**. Now **failed**: `auto:serves:C21` | the same |
| same | `--unrouted` | before fix G: failed only on D12, **not caught**. Now **failed**: `auto:serves:C21`, plus D12 | the same |

Every planted fault that was caught failed on the rule meant for it. The original passes the routed gate in both rule
sets.

**The U1 case is a blind spot.** C21 sits 0.5 mm from the unfitted U1, but U2 (also on +3V3) is 9.9 mm away, inside
the rule's 20 mm reach. The rule's docstring says "A capacitor placed beside a part that is not fitted fails here",
but the code doesn't do that. Fix G makes it: "C21 (100nF) on +3V3: placed 0.5 mm from U1.3, which is not fitted;
the nearest fitted user is U2.8 at 9.9 mm".

**With the fixes, now applied** (the `out/planted-*` reports; `out/patched-planted.txt` is the run that tested
them), U1 is caught in all four runs, and every other result above stays the same. That includes the unrouted D12 failure. D2 can't see that /BAT+ is a supply rail, because the
net has no capacitor to ground. I tried treating every surge-type TVS (SMxJ, P6KE) as a rail clamp and dropped it:
on our board it also stopped judging the SMAJ clamps on the signal outputs AOUT and GATE_OUT (D10, D11). For the BMS,
the remedy is a named rule for D12 or `"skip": ["D12"]`. Neither is written here, because the SMCJ70A data sheet
wasn't read.

## 4. Fixes to the checker (applied)

The diffs in `suggested/` were written against `3e878e7a` and are now applied to `../scripts/`, with one change to
G: it fires only when a fitted user is within the rule's reach (farther than that, the plain check already fails the
capacitor at the rule's level), and it has its own level, `placed_for_level` (default: the rule's level). Without the
first change, G also caught C4 and C5 on the scan controller, and would have reported them at G's level instead of
the rule's.

With the fixes, the 17 boards give 31 failures instead of 48, or 30 with `rules/generic-olimex.json`. Nothing that
passed now fails. The only checks that disappear or turn to info are the intended ones (`out/patched-vs-current-generic.txt`).

| Fix | File, function | Board that shows it | Change |
|---|---|---|---|
| K1 | kicad_board.py, `Net.__init__` | moteus hw/r5 (L1.1 on +5V) | a pad joins a pour island when its outline overlaps the island's box, not only when its center is within 1 mm of it |
| K2 | kicad_board.py, `Net.__init__` | Olimex EVB (U2.3), Jetson (C5.1), Bitaxe (C47.1) | a track's width counts where it meets a pad. An end within half a width of the pad joins it, and a track passing within half its width of a pad is cut there |
| A | placement_check.py, `Checker.__init__` | Olimex boards (`NA(...)` values) | optional rules key `unfitted_value_regex`: parts whose value matches are taken as not fitted |
| B | `is_rail` | Bitaxe C22, BMS C47, Olimex C20 and C31 | a net whose only typed pins are enable or reset inputs (EN, CHIP_PU, NRST ...) is a control line, not a supply, however big its capacitor |
| C1 | `generic_supply_pin_decoupling` | HackRF U15, Jetson IC2 and IC18, LumenPnP U27 and U23 | skip pure ESD clamp arrays: a TVS-like value and no output, OUT or EN pin. Glasgow's TPD3S014 load switch is still checked |
| C2 | `generic_supply_pin_decoupling` | LumenPnP U2 and U3 | skip transistors with U references (pin functions only G, D, S, B, C, E) |
| C3 | `generic_supply_pin_decoupling` | Olimex M2 U9, ISO U2 | an IC's pins with a ground-like function (VSS ...) are its return, not a supply, and a capacitor from the supply to that return counts |
| D1 | `generic_protection_at_connector` | LumenPnP U24 | the clamp is not "ahead" of itself |
| D2 | `generic_protection_at_connector` | moteus x1 D3, Jetson D9 | a clamp on a supply rail is listed, not judged, unless the rules say `"rails": "judge"`. Where it belongs depends on what it clamps, so write a named rule |
| E | `rule_vias` | BMS C1 U3.9 | count the footprint's own plated holes in the pad: it said 0, and there are 6 |
| F | `rule_apart` | BMS C1, FB against SW | the second net's pours count, by their outlines (a switch node is often all pour) |
| G | `generic_capacitor_serves_something` | planted BMS C1 with U1 unfitted | a capacitor within 2 mm of an unfitted IC fails when the nearest fitted user is more than 5 mm away and more than three times farther |
| H | `report_md` | any `--unrouted` run | the header's "skipped" count also covers rules that need routed copper, not only unfitted parts |
| I | `judge`, `add` | BMS C1 U3-thermal-vias, U1-VCC-cap-vias | for a minimum (via counts, clear band), `judge` swapped value and limit so the ratio would come out above 1. The report's Limit column then showed the measured count ("vias 1e-09" for no vias, "x limit 12000000000.0"), and the JSON had the two swapped. The fix keeps them as measured and required, and computes limit / value in `add`. No status or ratio changes on any board |

**Effect on our board** (`../../round2/round2.kicad_pcb` with `rules/scan-controller.json`). The checker before the
fixes gave 166 pass, 56 fail, 71 info and 1 skip, with 7 gate findings. With the fixes:
- K1, K2 and A to F change no result's status. 32 measurements move by more than 0.05, and every one goes down:
  copper lengths by up to 1.5 mm, and one resistance estimate by 2.4 mOhm. The cause is track ends whose width reaches
  a pad, which now join it.
- **G turns one check from pass to fail:** `auto:serves:C30`, "C30 (100nF) on +3V3_H: placed 1.3 mm from U37.2,
  which is not fitted; the nearest fitted user is U36.3 at 5.2 mm". It is right: U37 is the Z-channel RS-422 driver,
  not fitted, and so is its TVS D24, but its bypass capacitor C30 is fitted (`kicad/design.py:241` has no
  `dnp=(sig == "Z")` for it). That is harmless, so the scan controller's rules file sets `placed_for_level` to
  `later`. The gate still fails round 2 and rev A on exactly the 7 checks of finding No. 1, and passes the corrected
  placement.
