# Closed-loop control: what the machine needs so its software can act on its sensors (2026-12-09)

Sterling reversed [`decisions.md`](../decisions.md) item 14 on 2026-12-09: "Assume we'll move to closed loop control and have
the ability to do that as soon as we have the appropriate sensors installed. We may not necessarily prioritize that, but we
will have the capability. By extension, we should also be planning for sensors that would allow said closed loop control."
Until then the rule (issue 305, 2026-12-05) was that monitoring stays open-loop: it records, flags and asks for a hold or a
stop, and never changes the laser, the scan path or a setting during a build.

This note is the plan for the capability. It covers the sensors (§2), the control hardware (§3), the software and its
interlocks (§4), what to cut before machining (§5), export control (§6) and FT-1 (§7). [`monitoring.md`](../monitoring.md),
[`sync-and-data.md`](sync-and-data.md) and README [§3.8](../README.md#38-in-situ-monitoring-closed-loop-capable) point here.

**Status: a plan.** Nothing is bought, drawn or tested, no software is written, and nobody has been contacted. The
literature numbers come from a search on 2026-12-09 (sources at the end). Prices are rounded to the nearest $500: list
prices where a source is given, otherwise estimates.

## 0. Short answer

1. **Capability, not priority.** The machine is built so closed-loop control can be switched on once its sensors are
   installed. The default stays open-loop (mode 0), and each step past it is turned on by a person (§4).
2. **Three modes, in order** (§1, §4):
   - **supervised:** the software proposes a change at the layer boundary and a person accepts it;
   - **layer to layer:** the software applies changes itself, inside limits a person set before the build;
   - **within a layer:** a dedicated controller trims the laser power along the path from the coaxial sensors.
3. **The sensors are mostly in the plan already** (§2). The two-color coaxial photodiodes (monitoring step 5) are the input
   that published in-layer loops use. The coaxial camera (step 6), the layer camera (step 3) and the coaxial photodiode maps
   serve the layer-to-layer mode. AE (step 4) serves only the supervised mode, because its events come late. What is
   missing:
   - a real-time controller between the photodiodes and the laser;
   - optionally a coaxial InGaAs channel (step 8, route A);
   - a thermal camera behind an IR window, for interlayer temperature;
   - a fast (≥ 10 kHz) coaxial camera, if the camera is ever to act within a layer.
4. **The laser's analog input, not the electronics, limits the fastest loop** (§3).
   - The RTC6 can change power during a running list, scale it by speed or position, and switch list branches on digital
     inputs, but it has no analog input.
   - SCANLAB's Open Interface Extension (OIE) adds a 100 kHz sensor-driven power loop to an RTC6. It lists only heads with
     position read-back, which the basiCube 20 lacks, and has no published price.
   - The open route is the one NIST, Aconity and Bremen used: a small FPGA box between the photodiodes and the laser's analog
     input, with the RTC6 keeping the path and the gate.
   - The time from sample to light comes to about 65–100 µs, and the laser takes 50–60 µs of it (NIST's measurement on an IPG
     YLR-1000-SM). The YLR-500-U3's own analog response is not public: measure it.
5. **The interlocks a person controls** (§4.3):
   - The laser safety chain is unchanged.
   - A **closed-loop enable key switch** wires the laser's power input straight to the scan card's recipe output whenever its
     key is out or the controller's watchdog trips.
   - A **hardware ceiling** on the power signal.
   - A **limits envelope** signed before each build, which can be narrowed during the build but never widened.
6. **Before machining** (§5):
   - check that the coaxial cage has room for a fourth cube (step 8 route A already assumes it);
   - check room for a larger coaxial camera body;
   - decide whether to cut a second, blanked lid port for a thermal camera or a fringe projector.

   The window bosses and the guard's bulkhead are separate plates, so IR windows and more feedthroughs later need new small
   parts, not re-machining.
7. **Export control** (§6). With closed-loop control the full machine meets all four elements of ECCN 2B910, so treat it as
   2B910 equipment.
   - Building and using it at BYU needs no license.
   - The lab's public design, software and data are outside the EAR.
   - What still matters: shipping the machine or its parts abroad, non-public vendor information, and answering vendors'
     end-use questions truthfully.
   - The question to BYU's export-control office is drafted in
     [`drafts/export-control-closed-loop.md`](../drafts/export-control-closed-loop.md) for Sterling to send.
8. **Cost.**
   - The controller and the enable hardware are a new option line in the BOM, T6, at qty 0. It is $1,500 by the open route (a
     Red Pitaya board, estimate) and $18,000 by NIST's NI CompactRIO route.
   - A thermal camera with its IR window is about $4,000–5,500 (retail listings, estimate). It is not in the BOM.
   - Neither changes the BOM total.

## 1. What "closed-loop" means here

Item d of ECCN 2B910 reads "a closed loop control system designed to modify the consolidation source parameters, build path,
or equipment settings during the build cycle in response to feedback from 'in-process monitoring' equipment". So the
capability means software that can change, during a build:
- **the laser:** its power along the path, and its gate;
- **the build path:** the next layer's vectors, a re-melt, a skipped region, the order of vectors;
- **the machine's settings:** the dwell between layers, a second spread, the plate heater's set point within a band.

| Mode | What it may change | When | Who decides | Main inputs | Time budget |
|---|---|---|---|---|---|
| **0. Open-loop** (default; today) | nothing: it logs, flags, holds or stops (sync-and-data.md §4.3) | n/a | a person, after any hold | all | n/a |
| **1. Supervised** | proposes: the next layer's power or speed in a region, a re-melt of the layer just scanned, a longer dwell, a second spread, skipping a failed coupon | at a layer boundary, with the build held | a person accepts or rejects each proposal on the HMI | layer camera, coaxial maps, AE events, thermal camera | a person's time; the dwell grows and is logged |
| **2. Layer to layer** | the same changes, applied without asking if they are inside the envelope; outside it, the change becomes a mode-1 proposal and the build holds | each layer boundary | the envelope a person signed before the build | as mode 1 | within the ~8 s recoat, otherwise the build holds until it is done |
| **3. Within a layer** | laser power along the path, as a bounded correction to the recipe's power; optionally a pre-planned list branch (skip or repeat a vector) | continuously while lasing | the envelope plus the enable key | coaxial photodiodes, a coaxial pyrometer, later a ≥ 10 kHz coaxial camera | sample to light ≤ ~150 µs (NIST's goal at 1 m/s) |

**Path changes stay at the layer boundary.** The basiCube 20 lags its command by 0.25 ms, and the RTC6 runs its list ahead
of the mirrors. Within a layer, the path can change only by branches planned into the list (the RTC6 executes list commands
conditionally on its digital inputs) or by the small offsets and rotations SCANLAB's serial "online positioning" applies.
Anything larger is a new list for the next layer, or a re-melt list run before the recoat.

**What the published loops show** (Sources):
- In-layer loops have been run only with coaxial photodiodes or pyrometers and coaxial cameras, and almost always on laser
  power: 10–46 µs with a pyrometer and an FPGA (Renken 2019; Kavas 2024; Lin 2026), about 118 µs with a 10 kHz camera and an
  FPGA frame grabber (NIST, Yeung 2025), and under 400 µs with a 2 kHz camera and the scan card's library (RPI, Shkoruta
  2022).
- Layer-to-layer loops have used:
  - a coaxial camera setting each vector's duty cycle for the next layer (Politecnico di Milano, Vasileska 2020, 2022);
  - an off-axis thermal camera setting per-layer power or dwell (Kavas 2023, 2025);
  - optical tomography setting local power in the next layer (EOS Smart Fusion, Nahr 2025);
  - height maps triggering a re-melt (Ikeshoji 2023).
- No closed loop in LPBF was found for acoustic emission, spectrometers, back-reflection or eddy current (review: Papatheodorou
  2025).
- No closed-loop LPBF paper found used an aluminum alloy. An FPGA melt-pool monitor was validated on AlSi10Mg (Clijsters
  2014), and inline coherent imaging tracked keyholes in Al 6061 (Fleming 2023), both monitoring only.
- **Spatter limits a plain loop on a photodiode.** Craeghs et al. (2010) had to drop their PI loop's bandwidth to about 100 Hz
  (660 rad/s) because at 3,600 rad/s it chased spatter. Expect to filter, and to set targets per vector class rather than per
  sample.

## 2. Sensors

Mounting positions are the ones in the model (`LPBF_MONITORING=1`, [`monitoring.md`](../monitoring.md) §9). The coaxial path:
- the DMSP1000 at cube 1 reflects 1070 nm into the basiCube and passes 520–985 nm up the cage;
- cube 2 (DMSP950) sends 955–990 nm to the coaxial camera;
- cube 3 (DMLP805) splits the rest onto photodiode A (700/40 nm) and photodiode B (900/40 nm).

"Steps" are [`monitoring.md`](../monitoring.md) §4's.

| Sensor | Loops it can serve | Where it mounts | Bandwidth | Latency budget for its loop | Cost (nearest $500) | Steps 0–6 today | What to add |
|---|---|---|---|---|---|---|---|
| **Two-color coaxial photodiodes** (2 × PDA36A2, 700/40 and 900/40 nm) | in-layer power (the main input); layer-to-layer maps | cube 3 on the coaxial cage, above the optics bridge | PDA36A2: 12 MHz at 0 dB down to 3 kHz at 70 dB; 260 kHz at 30 dB | in-layer: ≤ ~150 µs sample to light, of which the photodiode takes ~1 µs | $2,000 (step 5: $2,179) | step 5 (photodiode A is T2's) | a buffered split of each output to the controller as well as the digitizer; a ratio calibration (step 2's spectral check first) |
| **Coaxial InGaAs pyrometer** (1.5–1.7 µm) | in-layer power; cooling through the solidification range | step 8 route A: an InGaAs photodiode behind the DMSP1000, which leaks 3–30 % at 1625–1725 nm, on a fourth cube in the camera arm | a fast pyrometer: 100 kHz sampling, t95 6–9 µs (IGA 740 class, Aconity's KG740) | as above | $2,000 for route A (step 8: $2,160); a calibrated fast pyrometer is not priced | not in 0–6 (step 8, T5) | room for the fourth cube (§5); check that the leak gives enough signal before buying a pyrometer |
| **Coaxial camera** | layer-to-layer: pool size per vector, then the next layer's power or duty cycle; in-layer only at ≥ 10 kHz | cube 2's arm (955–990 nm), IMX296 on a 75 mm lens, 7.4 µm/px | IMX296 ~500 fps (2 ms a frame, 2.2 mm of travel at 1.1 m/s); NIST: 10 kHz, 20 µs exposure | layer-to-layer: the analysis must finish within the ~8 s recoat; in-layer: ~120 µs (NIST) | $1,000 (step 6: $987); a NIST-type 10 kHz camera with an FPGA frame grabber, over $18,500 before the camera | step 6 | nothing for layer-to-layer. For in-layer: a camera with on-board thresholding, or a Camera Link/CoaXPress camera with an FPGA grabber in the scan PC (not the Pi), and room for its body (§5) |
| **Layer camera** (Pi HQ, 12 MP) | layer-to-layer: spreading defects to a second spread or a hold; optical tomography (OT) to the next layer's local power; bulges to a re-melt or a skipped part | lid port at (75, −45, 136), 33° off vertical, 25–31 µm/px | a still per spread and per lasing; video at 40–120 fps | the ~8 s recoat | $1,000–1,500 (step 3); an OT filter under $500 | step 3 | for OT, an 880/50-class bandpass on a slider or a second camera, and frames summed over the lasing (BAM's OT is one long exposure per layer at 880/50 nm) |
| **Thermal camera** (LWIR, Optris Xi 410 class, 384 × 240, 8–14 µm) | layer-to-layer: interlayer temperature to the next layer's power or dwell (Kavas 2023, 2025), or to the plate heater's set point | a lid port with an IR window and an IR cover slide: fused silica blocks LWIR and MWIR; sapphire passes MWIR to ~5 µm, CaF₂ to ~8 µm, ZnSe or Ge for LWIR | 4–10 Hz is enough (Kusano 2024: MWIR at 4 Hz; Riensche 2022: LWIR at 10 Hz) | one snapshot after the recoat; Kavas: a 0.8–2 s decision | $4,000–5,500: camera $3,500–5,000 (US retail listings), window, slide and boss about $500 (estimate) | none | a lid port and an IR boss (§5). Aluminum's low emissivity makes absolute readings unreliable: use per-layer trends, checked against the plate's thermocouples |
| **Acoustic emission** | supervised only: crack events per layer, for a person to act on | on the waveguide in the build module | sensor 100 kHz–1 MHz; events | none: events come minutes late (monitoring.md §0) | $2,000–4,500 (step 4) | step 4 | nothing |
| **Power at the laser** (the actuator's check) | every mode: shows the correction reached the laser and catches a stuck controller | the controller's own output log; the laser's analog power-monitor output (the 2012 and 2015 YLR guides list one, 0–4 V, 20 µs typical; the U3's is not public); or a pick-off photodiode on the forward beam (not designed) | ≥ 100 kHz | n/a | under $500 | none | a digitizer channel: the PicoScope 4444's four are taken (photodiodes A, B, AE, LASERON), so use the controller's log or the 8-channel NI USB-6366 (option M1-09) |
| **Height map** (fringe projection or a line laser) | layer-to-layer: spread defects and swelling to a second spread or a re-melt | a projector through a second lid port, the layer camera through its own | one map per layer (Ikeshoji: 2.9 s a layer) | the ~8 s recoat | $5,000 or more (monitoring.md §4, "Later") | none | the second lid port (§5) |
| **Side high-speed camera** | flags only for now (spatter, plume) | LW port | 1,000–24,000 fps | n/a | $11,500 (step 7) | not in 0–6 (step 7, T5) | nothing |

**Others the literature uses, not planned:**
- inline coherent imaging (ICI) or OCT, coaxial, for keyhole depth and layer height (Fleming 2020, 2023): its 864 ± 37 nm
  source overlaps the 900/40 channel;
- a plume spectrometer split off the beam path (Lough 2020);
- back-reflection and absorptance (Simonds 2021; Lane 2020);
- eddy current.

None of these has closed a loop in LPBF.

### 2.1 What steps 0–6 already give, and what to add

- **Step 0 (ports before machining)** keeps every option open. Add §5's checks.
- **Step 1 (clock and recorder)** is what every mode needs to tie a signal to (x, y, layer). It is a recorder on USB, not a
  controller, so the in-layer controller sits beside it (§3). Record the power command that reaches the laser.
- **Step 2 (spectral check of the scan head)** must come before any pyrometry, as before.
- **Step 3 (layer camera)** serves modes 1 and 2 as it is. OT needs a filter.
- **Step 4 (AE)** serves mode 1.
- **Step 5 (two-color coaxial)** is mode 3's input and mode 2's maps. Split its outputs.
- **Step 6 (coaxial camera)** serves mode 2, as at Politecnico di Milano. Mode 3 with a camera needs NIST's 10 kHz
  camera-and-FPGA set.
- **New:**
  - the in-layer controller and the enable hardware (BOM line T6, qty 0);
  - a thermal camera with its IR window (not in the BOM);
  - a second lid port, or a decision not to cut one (§5).

## 3. Control hardware: the scan card and the laser interface

### 3.1 What the RTC cards can do

From SCANLAB's datasheets and comparison sheet (11/2026), the RTC4 and RTC5 manuals, and the RTC6 software package 2.1.1. The
RTC6 manual is not public, so RTC6 command details are unverified.

| | RTC4 (FT-1) | RTC5 | RTC6 (full machine) |
|---|---|---|---|
| Head link | XY2-100, 16-bit | SL2-100, 20-bit; XY2-100 needs a converter (+10 µs) | SL2-100, 20-bit; XY2-100 needs a converter. Order the basiCube 20 in SL2-100 (electrical.md) |
| Clock | 10 µs | 10 µs | 10 µs; lockable to an external laser clock |
| List memory | ~8,000 commands | ~1 million | ~8 million |
| Analog power outputs | 2 × 10-bit | 2 × 12-bit, 0–10 V | 2 × 12-bit, 0–10 V |
| Power changes during a list | list commands at vector boundaries; `write_da_x` control command at any time (latency not stated) | the same | the same, plus "short" list commands that change outputs "without interrupting polygonal traversal or laser switch-off" |
| Automatic laser control (power scaled by speed or position) | no | "limited" (commanded or encoder speed; actual speed only with iDRIVE heads) | yes, "improved speed and position-dependent laser control" |
| Analog input | none (`read_pixel_ad` for bitmaps only) | optional add-on: 2 × 12-bit, ~0.3 ms, polled by the PC: too slow for in-layer | none listed (the DLL still declares `read_analog_in`; what it reads is unverified) |
| Branching in the list | conditional jumps on digital inputs | not checked in the pages read (presumably as the RTC4) | "conditional execution of all list commands" |
| Online path offsets | processing on the fly (encoders) | serial (McBSP) offsets and rotation on the 10 µs clock | McBSP with "OIE support" |

**So, on its own, the RTC6 can:**
- run feedforward power (speed- and position-dependent, the recipe's own shaping);
- take a new list each layer;
- branch on a digital input from an outside controller.

It cannot read a sensor and act on it within a vector.

### 3.2 The laser's power input

| | YLR-500-U3-SM (full machine) | Older YLR single-mode (FT-1's 2015 YLR-400-SM) |
|---|---|---|
| Power inputs | "analog / RS-232 / Ethernet" (IPG spec G22-29856, [`quotes/`](../quotes/ipg-ylr-500-u3-sm-ac.md)); the U3 user guide with the details is not online | analog 1–10 V = 10–100 % of set point, isolated (2012 and 2015 YLR guides); RS-232 and Ethernet `SDC` commands, latency not stated |
| Gate | ≤ 12 µs on/off, modulation to 100 kHz (spec G22-29856) | 5–24 V, isolated |
| Analog step response | not public | the 24-pin guide as FT-1's control README reads it: 100 µs; the 2015 guide: 20 µs typical (its table is garbled in the online copy). NIST measured a YLR-1000-SM: about 40 µs delay plus 20 µs to 80 %, "predominantly ... 50 µs to 60 µs" |
| Modulation | 100 kHz | the 2007 YLR-SM sheet lists the YLR-500-SM at 0–5 kHz (the 400 W unit isn't listed) |
| Floor | 10 % (power tunability 10–100 %) | 10 % on the analog input; below that only the gate |
| Power-monitor output | not public | an analog output, 0–4 V for 0 to full power, 20 µs typical (2015 guide) |
| Mode switch | not public | analog or serial control must be chosen before emission |

**What this means.**
- The fastest loop is set by the laser's analog response: about 50–60 µs if the U3 behaves like NIST's laser. The full chain:
  photodiode ~1 µs, ADC 1–5 µs, controller ≤ 10 µs, DAC 3–20 µs, laser 50–60 µs. That sums to 65–100 µs, or 65–100 µm of
  travel at 1 m/s, within NIST's ~150 µs goal.
- The spot (~96 µm) crosses its own width in ~87 µs at 1.1 m/s, so a correction lands about one spot width behind the sample
  that caused it. Spatter noise limits the useful loop bandwidth further (§1).
- **The gate could be a second, faster actuator.** Politecnico di Milano modulated the duty cycle per vector. The U3's gate
  switches in ≤ 12 µs, but modulating it leaves a ripple in the melt pool.
- **Measure the YLR-500-U3's analog step response** on delivery: 10–90 % steps from the controller into the beam dump, timed
  with a fast photodiode. The used laser for FT-1 gets the same test inside its return window
  ([`drafts/pr294-changes.md`](../drafts/pr294-changes.md) §3).

### 3.3 Three ways to close the in-layer loop on the full machine

| Route | What it is | For | Against | Cost |
|---|---|---|---|---|
| **A. An FPGA box on the analog line** (recommended) | Between the RTC6's ANALOG OUT1 and the laser's analog input. It reads the recipe's power from ANALOG OUT1, the two photodiodes, LASERON, and 4 "vector class" bits the RTC6 sets with short list commands. It outputs recipe × (1 + correction), the correction bounded by the envelope. Set points per vector class come from the scan PC before each layer | the pattern NIST (2025), Aconity (2024, 2026) and Bremen (Renken 2019) used. The RTC6 keeps the path, the gate and its feedforward. A Red Pitaya STEMlab 125-14 (Zynq; 2 × 14-bit in and out at 125 MS/s; ~200 ns input to output with PyRPL) takes the two photodiodes on its fast inputs. The recipe's power, which the RTC6 updates only every 10 µs, can go on one of its slower auxiliary inputs, and LASERON and the class bits on its digital I/O through level shifters (to check against its documentation) | no LPBF use of a Red Pitaya found. Its ±1 V output needs a 0–10 V stage and its inputs a buffer. The controller code is ours to write | **$1,000** with the 0–10 V stage, buffers and a case (board $470 at DigiKey, the rest estimated), plus $500 of enable hardware (§4.3) |
| **B. NI CompactRIO**, NIST's stack | cRIO-9049 controller, NI-9269 output, an analog input module; NI-1483 frame grabber if a 10 kHz camera is added | validated: 118 µs from frame to power on an IPG laser (Yeung 2025) | cost; LabVIEW FPGA | **$18,000**: cRIO-9049 $14,697 and NI-9269 $1,156 (NI list prices), an input module and the enable hardware estimated; the NI-1483 ($2,719) and a camera extra |
| **C. SCANLAB's OIE** on the RTC6 | a DIN-rail box on the RTC6: "100 kHz PID control of laser power", 8 inputs at 16 bits, controlled by list commands, "vector switching between different controller settings" | made for this; driven from the same lists | lists only heads with read-back (excelliSCAN, intelliSCAN, SCANcube IV, fiberSYS), and the basiCube 20 has none; no published price; its documentation beyond the brochure is likely non-public (§6) | not published: ask SCANLAB with the RTC6 quote (not asked) |

A fourth way, power changes from the scan PC through the RTC library during a list, gave RPI 2 kHz and under 400 µs (Shkoruta
2022). Politecnico di Milano got 1.4 ms over USB and gave up on in-layer control. On a Windows PC the timing isn't
guaranteed, so this is a fallback for slow, region-level corrections only.

**Recommendation.**
- Plan route A for the in-layer mode, and keep the analog line accessible so route B or C can replace it.
- Ask SCANLAB about the OIE with a basiCube 20 when the RTC6 is quoted (not asked; nobody contacted).
- Buy nothing until the lab decides to use mode 3.

### 3.4 What each machine needs

**Full machine (RTC6 + basiCube 20 + YLR-500-U3):**
- the RTC6 Ethernet card and the basiCube 20 in SL2-100, as planned;
- the analog line, gate and LASERON run through a terminal block in the control drawer (§5), so the controller and the
  enable relay go in later without re-cabling;
- 4 RTC6 digital outputs reserved for vector-class bits and 1 digital input for a list branch;
- the in-layer controller (route A) beside the digitizer, fed by buffered copies of the photodiode signals;
- the enable hardware (§4.3).

**FT-1 (RTC4 + hurrySCAN 25 + used YLR-400-SM):** see §7.

## 4. Software: modes, write paths and the interlocks a person controls

### 4.1 Who does what

| Part | Does | Runs on |
|---|---|---|
| Analysis | turns each layer's data into maps and events (photodiode maps registered to (x, y) through the RTC6 log, coaxial-camera pool sizes, layer images, OT, thermal snapshots, AE hits) | scan PC (and the Pi for the cameras), as for monitoring |
| Planner | turns maps into proposals: the next layer's power or speed per region, a re-melt list, a dwell, a second spread, a skipped coupon | scan PC |
| Envelope check | checks every proposal against the signed envelope; passes it (mode 2), holds the build and shows it to a person (modes 1 and 2), or refuses it | the Pi supervisor: a different computer from the one that proposes |
| Layer release | releases the next layer's list only after the check, as the thermal dwell does today | the Pi supervisor |
| In-layer controller | the power correction within a layer (mode 3) | the FPGA box (§3.3) |
| Safety chain | unchanged | safety controller, PLC, the laser's own interlocks |

### 4.2 The envelope

Before each build, a person sets per region (part, coupon, support; contour or hatch):
- the power band (absolute watts) for modes 2 and 3, and the speed band for mode 2;
- the most re-melts per layer and per part, and the longest extra dwell;
- the actions allowed (skip a coupon or not, a second spread or not, the plate heater's band);
- the sensors each action depends on. If one drops out, the action stops and the build falls back to open-loop and holds.

The envelope is saved in the build file with its hash and the name of the person who set it. During the build it can be
narrowed, or the build dropped to open-loop, at any time. It cannot be widened.

### 4.3 The interlocks a person controls

| Interlock | What it does | Hardware or software |
|---|---|---|
| **The laser safety chain** | unchanged: the laser's interlock loops, the guard switches, the E-stop, the key switch and the shutter, owned by the safety controller (electrical.md §4). No closed-loop part can close, bypass or reset any of them | hardware |
| **Closed-loop enable key switch** (new) | on the control drawer, with its own key. The laser's analog input is wired straight to the RTC6's ANALOG OUT1 through a relay's normally closed contacts. The controller's output is connected only while the key is in, the watchdog is healthy and the supervisor has enabled mode 3. With the relay unpowered, the recipe goes to the laser (fail-safe open-loop) | hardware |
| **Power ceiling** (new) | an analog clamp on the controller's output, set with a locked trimmer, so no correction can exceed a set power. The laser's own maximum stays as it is | hardware |
| **Watchdog** (new) | the controller's heartbeat. If it stops, or the correction sits at its limit longer than a set time, the relay drops to the recipe path and the supervisor holds at the next layer. A process function, not a safety function | hardware relay, software trigger |
| **Mode switch** | each mode is turned on by a person at the HMI, one at a time. Mode 3 also needs the key. Turning a mode off never stops the build | software |
| **The envelope** | §4.2 | software, checked on a second computer |
| **Holds, stops and hazards** | sync-and-data.md §4.3 is unchanged. Closed-loop control never sets a permissive, resets the safety controller, or releases a hold a person set | as before |
| **The log** | every proposal, answer, applied change, mode change, envelope, watchdog trip and the controller's output go in the build file's `/control` group (sync-and-data.md §3.4) | software |

### 4.4 Order of work

1. **Replay.** Run the analysis and planner on recorded builds, offline. Compare their proposals with what a person would have
   done. No hardware.
2. **Mode 1** on development builds.
3. **Mode 2** with a narrow envelope, on coupons.
4. **Mode 3 on FT-1 first:** into the beam dump on a power meter, then single tracks, then coupons. Then on the full machine.
5. A person (Sterling, or whoever he names) turns on each step after reading the logs of the one before.

## 5. Ports and parts to cut before machining

The chamber frame's walls are cut in one setup on the 4th axis, and the lid and optics bridge are machined parts
([`machining.md`](../machining.md)). Anything a later sensor needs from them has to be decided now.

| Item | Where | Decide or cut now | Why | Cost now |
|---|---|---|---|---|
| **A fourth cube on the coaxial cage** | above the optics bridge, in the camera arm | check in the model that the cage has room for a fourth 30 mm cube and its detector arm, and that the bridge cut-out leaves it. Step 8 route A already counts the cube (M8-04) | an InGaAs channel or a fiber-coupled pyrometer for mode 3, without moving cubes 1–3 | a check |
| **Room for a larger coaxial camera** | cube 2's arm | check room for a ~60 × 60 × 80 mm camera body (Camera Link or CoaXPress class) or plan a fold mirror | a 10 kHz camera for in-layer control (NIST) | a check |
| **A second lid port, blanked** | lid. First candidate from [`views.md`](../analysis/out/monitoring/views.md): (0, 80, 136), 59.5° elevation, 158 mm from the plate center, sees all of L75 and M50, 45 mm from LP. (−40, 80) and (−20, 80) are too close to LP's Ø40.8 boss | if wanted, cut a Ø24 bore with LP's face O-ring groove and boss pattern, closed by a blank boss. Check it against the optics bridge, PB2 and LP as mechanics.md §3 did for LP (not done) | a thermal camera or a fringe projector later, without re-machining the lid | machining time and a blank boss |
| **IR windows** | LP and the second port | nothing to cut. The LP boss (Ø40.8, 4 × M4) is a separate part carrying a Ø25.4 × 3 window and a Ø25 × 1 slide, so an IR boss with a sapphire, CaF₂, ZnSe or Ge window (stock at Ø25.4) swaps in. Scaled from M0-01's Robinson figure (2.4 mm for fused silica over Ø31 at F/S 10), a 3 mm window of any of these clears the Ø24 opening. LW stays fused silica: its 14° view suits the side camera and route C's SWIR camera, not a thermal camera | IR views later | none |
| **Guard bulkhead** | MN-28 | nothing to cut. It is a laser-cut plate over a 152 × 98 mm cut-out in the guard's back panel, so more feedthroughs later mean a new $33 plate. Its three isolated BNCs carry the photodiodes out to the rack, where the controller sits | more sensor cables | none |
| **The analog line in the drawer** | control drawer | run ANALOG OUT1, LASERON and the laser's analog input through a terminal block; leave DIN space for the enable relay and the clamp, and a Ø22 mm hole for the enable key switch | the controller goes in without re-cabling | about $50 (estimate) |
| **Spare cables** | bulkhead to rack | pull two spare coax and one Cat6 with the rest | a pyrometer or camera later without opening the ducts | about $50 (estimate) |
| **RTC6 I/O** | electrical-io.csv | reserve 4 digital outputs (vector class) and 1 digital input (list branch) | the controller's set points per vector class; list branches | none |

## 6. Export control, stated plainly

**This is a reading of the regulations, not legal advice: BYU's export-control office decides.** The texts below were read on
2026-12-09 through the eCFR API (Title 15 as of 2026-12-03) and the Federal Register.

**The machine meets ECCN 2B910.** 2B910 covers "additive manufacturing equipment, designed to produce metal or metal alloy
components, having all of the following" (interim final rule 2024-19633, 89 FR 72926, 2024-09-06; item d corrected by
2024-30723, 89 FR 105448, 2024-12-27):

| 2B910 | The full machine |
|---|---|
| a. a "laser" consolidation source | the 500 W fiber laser |
| b. a controlled process atmosphere of inert gas, or vacuum ≤ 100 Pa | the chamber is pumped down and back-filled with argon |
| c. 'in-process monitoring' in a 'co-axial configuration' or 'paraxial configuration': an imaging camera peaking at 380–14,000 nm, a pyrometer for > 1,000 °C, or a radiometer or spectrometer peaking at 380–3,000 nm | the coaxial camera (955–990 nm) and the two-color photodiodes, which share the laser's optical path (Technical Note 2) |
| d. "a closed loop control system designed to modify the consolidation source parameters, build path, or equipment settings during the build cycle in response to feedback from 'in-process monitoring' equipment specified in 2B910.c" | modes 1–3 of §4. Mode 1 leaves the decision to a person, but the system is designed for modes 2 and 3 as well |

Reasons for control: NS, RS and AT, worldwide. License Exception IEC (§ 740.24) may apply. STA can't be used for Country
Groups A:5 or A:6. Software and technology for the "development" or "production" of 2B910 equipment are 2D910 and 2E910.

**What it doesn't mean:**
- **No license to build it or run it at BYU.** The NS and RS license requirements are requirements "to export or reexport"
  (§ 742.4(a)(5)(i), § 742.6(a)(10)(i)), and AT is destination-based too. Using the machine in the US is not an export.
- **Our design, software and data stay outside the EAR.** Information posted "on the Internet on sites available to the
  public" is "published" (§ 734.7(a)(4)). Research results "intended to be published" are fundamental research (§ 734.8).
  Neither is subject to the EAR (§ 734.3(b)(3)). That includes the closed-loop software and its source code.
  - Keep it that way. Note 2 to § 734.8(a): once results are kept "restricted or proprietary", they become subject to the EAR.
- **Anyone can work on the public design**, whatever their nationality, because releasing published information is not a
  deemed export.

**What still matters:**
1. **Shipping the machine or any part of it out of the US** needs a license, for any destination, unless an exception such as
   IEC applies. That includes carrying it to a conference or sending it to a collaborator. Parts are caught by the heading's
   "“specially designed” “components” therefor" (§ 772.1). Our own coaxial cage or controller may be; a general-purpose
   instrument (a PicoScope, a photodiode, a Red Pitaya) is usually released by § 772.1(b). A scan head going back to SCANLAB
   for repair is a question for the office.
2. **Non-public vendor information.** Vendor documents under NDA or license terms are not ours to publish, so publishing
   doesn't take them out of the EAR. Examples: the RTC6 manual, the OIE's documentation, the U3 user guide, a pyrometer
   maker's firmware notes. Keep them out of the repository (this repo is public anyway) and keep a list of who has them.
   - If such material is 2D910 source code or 2E910 technology, releasing it in the US to a person whose most recent
     citizenship or permanent residency is in Country Group D:1 or D:5 needs a license (§ 742.4(a)(5)(ii)(B),
     § 742.6(a)(10)(ii)(B)). D:1 and D:5 include China and Russia. There is a grandfather clause for people employed on
     2024-09-06.
3. **Vendors' end-use questions.** A sensor, scan-card or laser vendor may ask what the machine is and where it goes. Answer
   accurately: a research LPBF machine at BYU, closed-loop capable, not for export. Have the office review the statement, and
   keep copies.
4. **Not reviewed here:** part 744 end-use and end-user controls (for example the Entity List), and IEC's conditions.

**One wrinkle.** The 2024 preamble describes 2D910 as software for "development", "production", "operation, or maintenance"
(89 FR 72931). The regulation's heading says only "development" or "production". The office can say which applies to control
software, but ours is public either way.

**What to do:** Sterling sends [`drafts/export-control-closed-loop.md`](../drafts/export-control-closed-loop.md) to the
office before the coaxial sensors (T2 and T4) or the closed-loop controller (T6) are ordered, and keeps its answer as the
lab's classification record.

## 7. FT-1 (PR 294)

FT-1 is the smaller purge-box machine on [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294)'s branch
(`desktop-lpbf/fast-track/`). Its files are not on this branch, so the changes are listed in
[`drafts/pr294-changes.md`](../drafts/pr294-changes.md) §6 for a later run on PR 294.

| This note | Applies to FT-1? |
|---|---|
| Modes and interlocks (§1, §4) | yes, unchanged. FT-1 is where modes 1–3 are tried first (§4.4) |
| Sensors (§2) | partly. FT-1 has a layer camera, one coaxial photodiode, an AE sensor, a laser power monitor and a PicoScope 4824A (MON1–MON9 on PR 294). Its photodiode can drive mode 3 and its layer camera mode 2. A second photodiode band (two-color) is a cheap addition |
| Control hardware (§3) | the RTC4 has 10-bit outputs, no automatic laser control and ~8,000-command lists, but it branches on digital inputs and FT-1's `ftctl` writes each layer's list, so modes 1 and 2 need nothing new. Mode 3 needs the same FPGA box on the laser's power input. The used unit is a 2015 EOS OEM laser whose panel shows INTERLOCK, MODULATION INPUT and RESET, so it may have no analog input (FT-1's control README already asks). If it has none, the box acts on the gate instead, by duty-cycle modulation at up to 50 kHz (the YLR guide's figure), as Politecnico di Milano did per vector. Either way, measure the response in the return window. The 2007 sheet's 0–5 kHz for the YLR-500-SM suggests the older units are slower |
| Ports (§5) | the terminal block on the analog line and room for the enable relay apply. FT-1's layer camera looks through its own Ø1 in. window port in the box door (MK-19), so a thermal camera would need an IR window of that size there, or a port of its own (to check on PR 294). Its coaxial photodiode sits in an SM1 tube behind the hurrySCAN's mirror block (MON4), so a second band needs a dichroic in that tube |
| Export control (§6) | FT-1 has a laser (a), an argon purge (b: inert gas) and a coaxial photodiode. Whether a bare photodiode is a "radiometer" under c.3 is for the office. With closed-loop software (d) it would meet 2B910 too. The draft's question 8 asks |

## 8. Not done, or open

- **No prices** for the OIE, a calibrated fast pyrometer or a 10 kHz coaxial camera. The thermal camera's price is from
  retail listings, and the Red Pitaya route's front end is an estimate.
- **The YLR-500-U3's analog interface** (range, impedance, step response, any power-monitor output) is not public. Measure it
  on delivery.
- **The RTC6 manual is not public.** Which commands are "short", how fast a control command acts during a list, and how
  conditional execution works on the RTC6 are unverified.
- **Not checked in the model:** the fourth cube, a larger coaxial camera, and the second lid port.
- **Not designed:** the controller's front end, the enable relay circuit, the clamp, or the controller's code. The
  supervisor, the HDF5 `/control` group and FT-1's `ftctl` are unchanged.
- **Aluminum:** no closed-loop LPBF paper on an aluminum alloy was found. Aluminum's low emissivity and high reflectivity make
  pyrometry and thermal imaging harder than on the steels and nickel alloys the papers used.
- **Export control:** not legal advice. Part 744 and IEC's conditions are not reviewed. Nobody has been contacted.

## Sources

Read on 2026-12-09.

**Closed-loop LPBF**
- Craeghs, Bechmann, Berumen, Kruth, Physics Procedia 5 (2010) 505–514, [10.1016/j.phpro.2010.08.078](https://doi.org/10.1016/j.phpro.2010.08.078).
- Kruth, Mercelis, Van Vaerenbergh, Craeghs, "Feedback control of selective laser melting" (2007), [KU Leuven](https://lirias.kuleuven.be/retrieve/110134).
- Clijsters, Craeghs, Buls, Kempen, Kruth, Int. J. Adv. Manuf. Technol. 75 (2014) 1089–1101, [10.1007/s00170-014-6214-8](https://doi.org/10.1007/s00170-014-6214-8).
- Renken, von Freyberg, Schünemann, Pastors, Fischer, Prog. Addit. Manuf. 4 (2019) 411–421, [10.1007/s40964-019-00083-9](https://doi.org/10.1007/s40964-019-00083-9).
- Kavas et al., in-situ controller autotuning by Bayesian optimization, [arXiv:2406.19096](https://arxiv.org/abs/2406.19096) (2024).
- Lin, Zuliani, Kavas, Bambach, Lygeros, Balta, multi-scale closed-loop melt pool control, [arXiv:2607.17438](https://arxiv.org/abs/2607.17438) (2026).
- Shkoruta, Mishra, Rock, ASME Lett. Dyn. Syst. Control 2(2) (2022) 021001, [10.1115/1.4051588](https://doi.org/10.1115/1.4051588); [accepted manuscript](https://par.nsf.gov/servlets/purl/10324116).
- Yeung, Additive Manufacturing 114 (2025) 105041, [10.1016/j.addma.2025.105041](https://doi.org/10.1016/j.addma.2025.105041); [NIST copy](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=959824).
- Lane, Yeung, J. Res. NIST 125 (2020) 125027, [10.6028/jres.125.027](https://doi.org/10.6028/jres.125.027).
- Vasileska, Demir, Colosimo, Previtali, J. Laser Appl. 32 (2020) 022057, [10.2351/7.0000108](https://doi.org/10.2351/7.0000108); Adv. Manuf. 10 (2022) 326–344, [10.1007/s40436-021-00379-6](https://doi.org/10.1007/s40436-021-00379-6).
- Kavas, Balta, Tucker, Rupenyan, Lygeros, Bambach, Additive Manufacturing 78 (2023) 103847, [10.1016/j.addma.2023.103847](https://doi.org/10.1016/j.addma.2023.103847); Kavas et al., layer-to-layer heating and cooling control, [arXiv:2512.17518](https://arxiv.org/abs/2512.17518) (2025).
- Nahr et al. (EOS Smart Fusion), J. Mater. Res. Technol. 34 (2025) 604–618, [10.1016/j.jmrt.2024.12.014](https://doi.org/10.1016/j.jmrt.2024.12.014).
- Mohr et al. (optical tomography), Metals 10 (2020) 103, [10.3390/met10010103](https://doi.org/10.3390/met10010103).
- Ikeshoji et al., SFF 2023, [layer-wise monitoring and feedback](https://utw10945.utweb.utexas.edu/sites/default/files/2023/093%20LayerWiseInProcessMonitoringAndFeedbackSystemBasedonSurfaceCharacteristicsEvaluatedbyM.pdf).
- Kusano, Watanabe, J. Manuf. Process. 131 (2024) 187–198, [10.1016/j.jmapro.2024.09.001](https://doi.org/10.1016/j.jmapro.2024.09.001); Riensche et al., Mater. Des. 224 (2022) 111351, [10.1016/j.matdes.2022.111351](https://doi.org/10.1016/j.matdes.2022.111351).
- Fleming et al., Additive Manufacturing 32 (2020) 100978, [10.1016/j.addma.2019.100978](https://doi.org/10.1016/j.addma.2019.100978); 77 (2023) 103798, [10.1016/j.addma.2023.103798](https://doi.org/10.1016/j.addma.2023.103798).
- Lough et al., J. Manuf. Process. 53 (2020) 336–341, [10.1016/j.jmapro.2020.02.016](https://doi.org/10.1016/j.jmapro.2020.02.016); Simonds et al., Appl. Mater. Today 23 (2021) 101049, [10.1016/j.apmt.2021.101049](https://doi.org/10.1016/j.apmt.2021.101049); Lane et al., Additive Manufacturing 36 (2020) 101504, [10.1016/j.addma.2020.101504](https://doi.org/10.1016/j.addma.2020.101504).
- Papatheodorou et al. (review), Machines 13 (2025) 820, [10.3390/machines13090820](https://doi.org/10.3390/machines13090820).

**Scan cards, lasers and controllers**
- SCANLAB: [RTC comparison](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC-Comparison-EN.pdf), [RTC6](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC6-EN.pdf), [RTC5](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC5-EN.pdf) and [RTC4](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-RTC4-PCIe-Ethernet-EN.pdf) datasheets; [Open Interface Extension](https://www.scanlab.de/sites/default/files/2026-11/SCANLAB-OpenInterfaceExtension-EN.pdf); [basiCube 20](https://www.scanlab.de/en/basicube-20); [RTC software download](https://www.scanlab.de/en/products/software/rtc-software/download) (RTC6 package 2.1.1).
- RTC4 manual Rev. 1.3 e ([ManualsLib](https://www.manualslib.com/manual/1581336/Scanlab-Rtc-4.html)); RTC5 manual Rev. 1.10 d ([ManualsLib.de](https://www.manualslib.de/manual/351204/Scanlab-Rtc-5.html)).
- IPG: [YLR Series](https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf) and [YLR-U](https://cdn.ipgphotonics.com/8431aa71-0452-4d2a-8243-b0b201534f47/IPG_YLR-U_DS_EN_LTR.pdf) datasheets; [YLR-SM datasheet (2007)](https://www.laser-concierge.com/productsearch/welding/IPG/img/YLR_SM/IPG_YLR_SM.pdf); YLR user guides of [2012](https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html) and [2015](https://www.manualslib.com/manual/1808216/Ipg-Photonics-Ylr-Series.html); spec G22-29856 as transcribed in [`quotes/`](../quotes/ipg-ylr-500-u3-sm-ac.md).
- [PyRPL on the Red Pitaya](https://pyrpl.readthedocs.io/en/latest/basics.html); [DigiKey, STEMlab 125-14](https://www.digikey.com/en/products/detail/red-pitaya-d-d/IZD0007/6579245); NI list prices on ni.com (cRIO-9049, NI-9269, NI-1483), read by the search; [Optris Xi 410 LT](https://optris.com/us/products/thermal-cameras/compact-line/xi-410-lt/) and [US retail listings](https://www.globaltestsupply.com/online/optris-xi-series/sort:ProductProperties.inventory/direction:desc); [AE IGA 740 pyrometer](https://www.advancedenergy.com/globalassets/resources-root/data-sheets/en-op-highspeed-740series-data-sheet.pdf).

**Export control** (eCFR API, Title 15 as of 2026-12-03)
- [89 FR 72926](https://www.federalregister.gov/documents/2024/09/06/2024-19633/commerce-control-list-additions-and-revisions-implementation-of-controls-on-advanced-technologies) (2024-09-06) and its correction [89 FR 105448](https://www.federalregister.gov/documents/2024/12/27/2024-30723/commerce-control-list-additions-and-revisions-implementation-of-controls-on-advanced-technologies) (2024-12-27).
- [Supplement No. 1 to Part 774](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=774&appendix=Supplement%20No.%201%20to%20Part%20774) (2B910, 2D910, 2E910); [§ 734.7](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=734&section=734.7), [§ 734.8](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=734&section=734.8), [§ 734.13](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=734&section=734.13), [§ 742.4](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=742&section=742.4), [§ 742.6](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=742&section=742.6), [§ 772.1](https://www.ecfr.gov/api/versioner/v1/full/2026-12-03/title-15.xml?part=772&section=772.1).
