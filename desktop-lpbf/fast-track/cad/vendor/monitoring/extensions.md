# Issue 353's extensions: what was done, and notes for the rest

The extensions listed in issue 353's plan, read 2026-12-10. Prices are Thorlabs' as read that day, through the site's
own product data.

| | Extension | State |
|---|---|---|
| E1 | a second photodiode band (two-color) | not done: a design and its parts below |
| E2 | an optical-tomography filter slider | not done: notes below |
| E3 | a thermal camera behind an IR window | a note below; not drawn |
| E4 | the laser's step response at S2 | done: `parts.csv` row L9b, drawn in S2 ([`FIDELITY.md`](FIDELITY.md#l9b-the-step-response-fixture-at-s2-new-issue-353s-extension-e4)) |
| E5 | `ftctl`'s envelope check and the `/control` log | done: `control/ftctl/envelope.py`, 67 tests |
| E6 | the buffered split of MON4's output | a note below, for the front-end board |

## E6: the buffered split of MON4's output

`control/README.md` §4 splits the coaxial photodiode's output between the PicoScope (MON8) and the closed-loop box
(MON10). These are the numbers the split has to meet.

| | What it gives or takes | Source |
|---|---|---|
| PDA36A2 output | 0-10 V into Hi-Z (over 5 kΩ), 0-5 V into 50 Ω, through a 50 Ω series resistor; 100 mA at most. Two 50 Ω loads (25 Ω) let about 135 mA flow and damage its output driver. Bandwidth by gain: 12 MHz (0 dB), 1.6 MHz (10), 1 MHz (20), 260 kHz (30), 90 kHz (40), 28 kHz (50), 9 kHz (60), 3 kHz (70). Over 12 in. of cable, Thorlabs advises a 50 Ω end. | spec sheet ttn135069-d02 (`media.thorlabs.com`, sha256 `2396a122…`) |
| PicoScope 4824A input | 1 MΩ ∥ 19 pF; ±10 mV to ±50 V in 12 ranges; 20 MHz; 12 bits; ±100 V overvoltage; 80 MS/s with up to four channels on, 40 MS/s with more | Pico's specifications page |
| Red Pitaya STEMlab 125-14 Gen 2, IN1 | 1 MΩ / 10 pF; ±1 V (LV) or ±20 V (HV), set by jumper; DC-60 MHz; 14 bits; absolute maximum ±6 V on LV, ±30 V on HV | [Red Pitaya's Gen 2 page](https://redpitaya.readthedocs.io/en/latest/developerGuide/hardware/GEN2/125-14_Gen2/top.html) |

Why not a BNC tee straight to both:
- **It can break the Red Pitaya.** On LV, its full-scale input is ±1 V, and the PDA36A2 can put out 10 V, past the
  6 V absolute maximum. On HV, a 0-10 V signal uses about 4,100 of the 14-bit range's counts (2.4 mV each), against
  about 7,400 on LV after a 0.09 divider.
- **It makes a ground loop.** The PicoScope's ground is the PC's, through USB. The Red Pitaya's is its own supply's
  and the Ethernet's. A tee joins the two through both cables' shields, on the one channel the closed loop reads.
- **A fault spreads.** A wrong jumper, or a fault in the box, would also corrupt the monitoring record, which should
  stay independent of the controller it audits.

**The split, for the front-end board** (MON10; the circuit is not designed yet):
1. The photodiode's cable ends at the box's isolated "PD in" bulkhead (Pomona 3846), so its shield doesn't touch the
   box. The input is Hi-Z, so the PDA36A2 keeps its 0-10 V range and never sees 50 Ω.
2. A unity-gain buffer drives "PD to the PicoScope" through 50 Ω. With the scope's 1 MΩ input, the record is the
   detector's own 0-10 V.
3. A second stage scales by 0.09 (10 V becomes 0.9 V) into IN1 on LV, clamped below the 6 V maximum.
4. Both stages need the bandwidth of the gain in use: 1 MHz at 20 dB, and 12 MHz to keep the 0 dB setting.

Without the box (MON10 is an option at qty 0), the photodiode goes straight to the PicoScope, as now.

## E3: a thermal camera (note; not drawn)

| | |
|---|---|
| Camera | Teledyne FLIR Lepton 3.5: 160 × 120, 57° horizontal field, 8-14 µm, 8.7 Hz (the "commercial application exportable" rate), NETD under 50 mK. Scene range −10 to 140 °C (high gain, ±5 °C or 5 %) or −10 to 400 °C (low gain, ±10 °C or 10 %). 11.8 × 12.7 × 7.2 mm in its socket. ([Lepton series data sheet](https://www.acalbfi.com/file/12305/Lepton-Series-Datasheet-3.pdf)) |
| Window | Fused silica, which every port has now, stops long-wave IR, so the camera can't share a port. It needs its own, with a germanium window AR-coated for 8-12 µm (for example, Edmund's Ø25 × 3 mm with a DLC coat). Germanium absorbs 1070 nm, so the port stays closed to the beam even with the camera off it. But the window takes the scattered laser light as heat, and germanium transmits less as it warms, so a MON6 patch on the port should watch its temperature. Zinc selenide passes 1070 nm, so it would need a blocker as well. |
| What it would see | From the camera's port, about 190 mm from the plate, a pixel spans about 1.3 mm. That gives the plate's and the spread layer's temperature field: preheat uniformity, and cooling after each layer. It can't see the melt pool. Metal powder's emissivity is low and changes as it sinters, so its readings are relative unless calibrated against MON6's plate thermocouple. |
| Resume | 1. A third port block (MK-19c, as MK-19b, bored for the Ge window) and a Ø28 hole in the door. 2. A mount for the Lepton on its breakout board. 3. A `parts.csv` row. 4. A check of the sight line with `ft_checks.py FT-0 FT-1 FT-1V`. |

## E1: a second photodiode band (not done)

MON4 reads one band (the FBH700-40). A second band at 880 or 900 nm would give a two-color ratio, which doesn't depend
on emissivity, if the emissivity is gray between the two. The parts are chosen and their STEP files measured, but
`photodiode_branch()` doesn't place them yet.

| Part | Use | Price, origin |
|---|---|---|
| DMLP805 | the split: reflects the 700 nm band, passes 880-900 | $331.76, USA |
| CM1-DCH | its cage cube | $205.91, USA |
| FBH880-40 or FBH900-40 | the second band | $193.82, USA |
| PDA36A2, and an AC254-050-B, P500K, SM1 tubes as MON4's | the second detector, with its own doublet and pinhole | $400.01 (PDA36A2), USA; the doublet CHN |

**The constraint:** the PDA36A2 is 3 mm off the gantry's −x diagonal brace, so the straight run can't get longer.
The cube belongs in the collimated space, after the FESH1000 and before the doublet. The straight path would then
carry the 880-900 nm band to the present detector, with the FBH880-40 in place of the FBH700-40. The 700 nm band
would turn 90° to its own doublet, pinhole and detector. **It doesn't fit as the branch stands** (checked
2026-12-10). The collimated space runs from MK-22a's face to the doublet, 8 to 22.4 mm from the block, and the two
filters and their rings fill it. The space after the doublet holds 12.4 mm of converging beam. The CM1-DCH is 38.1 mm
along the axis (its STEP), so the run would grow by about 25 to 38 mm, into the brace.

**Resume:** choose one of two layouts.
- (a) Turn the present arm 90° at the cube, so the detector leaves by a side port. Check the space toward +z first,
  over the mirror block.
- (b) Move the gantry's −x diagonal brace. The frame is shared, so the merge session would have to agree.

Then build it in `photodiode_branch()` (CM1-DCH STEP 23383-e0w, staged). Run `optics_check.py` for each band's
field on the plate; both pinholes have to see the same field, so align them to the same spot. Then run
`ft_checks.py S1 S2 FT-0 FT-1 FT-1V`, because MON4 is fitted from S1.

## E2: an optical-tomography filter slider (not done)

This is a layer-long exposure in the near IR through the layer camera, to record each layer's heat as a map.
- **The HQ camera's IR filter.** It has one, about 1.1 mm thick. Raspberry Pi's documentation
  ([`ir-filter.adoc`](https://github.com/raspberrypi/documentation/blob/master/documentation/asciidoc/accessories/camera/ir-filter.adoc))
  says removing it can't be undone and voids the warranty. A band at 880 or 900 nm needs the filter out, on this
  camera or a second one. With it out, the layer images also take in 700-1000 nm, but the white LEDs put out little
  there, so the same camera could do both.
- **The port's FESH1000 stays.** It is the port's laser block, and it passes up to 1000 nm.
- **The slider.** It goes between MK-19b and the lens. A Thorlabs ELL9K (SM1-threaded, four positions, with its
  interface board, $428.67, DEU, in stock overseas; the two-position ELL6K is discontinued) would let the Pi switch
  between the open position, for layer images, and an FBH880-40, for OT, each layer. Its bar slides sideways
  through its four positions, so it needs clear room across the port as well as along the camera's axis.
- **What it moves.** The ELL9K's STEP (dtn000391-e0w, the bundle with its interface board) spans 221.6 × 115.1 ×
  15.2 mm. The slider adds about 15 mm along the axis, and its four positions at 31 mm pitch need about 124 mm across.
  A scratch check raised FT-1's camera by 16.7 mm (the slider and two gaps) in `camera_stack()`. The box door still
  opens 26°, and the latch still meets the lens collar first. The slider's own body wasn't drawn in that check.

**Resume:** draw the ELL9K from its STEP and add it to `camera_stack()` as a gap of about 16.7 mm before `s_lens`. The
camera's post follows. Then run the sight lines, the door swing with the slider drawn, and the camera's numbers
(`ft_checks.py FT-0 FT-1 FT-1V`). The camera's distance grows by the same 16.7 mm, so redo the table below as well.

## The camera's distance, with the real pupils (for the merge session)

`camera_geometry` in `ft_model.py` still adds 25 mm for the lens's entrance pupil above the window. The real lenses'
pupils (`camera_stack()`'s `s_pupil`) give:

| | Pupil | Distance | µm/px across | Field | Scheimpflug |
|---|---|---|---|---|---|
| FT-1T3, 8 mm | 34.1 | 221.1 (was 212.0) | 41.3 (was 39.5) | 167 × 125 (was 160 × 120) | 1.60° (was 1.67°) |
| FT-0 and the Ø40/Ø25 swaps, 16 mm | 39.5 | 223.9 (was 209.5) | 20.1 (was 18.7) | 82 × 61 (was 76 × 57) | 3.15° (was 3.39°) |
| FT-1V, 25 mm | 34.6 | 308.3 (was 298.7) | 17.6 (was 17.0) | 71 × 53 (was 69 × 52) | 2.26° (was 2.34°) |

These numbers are cited in the top-level README, `cad/README.md` and `process/out/ft1t3-optics.md`. The wedge
angles feed `fab/parts.py`'s MK-20c. So the change belongs to the merge, where all of those are regenerated. On
this branch it would touch every one of them.

**Resume:** in `camera_geometry`, replace `+ 25.0` with the lens's `s_pupil`, iterated once, because the
Scheimpflug angle moves the pupil by under 0.1 mm. Then regenerate the shared outputs.
