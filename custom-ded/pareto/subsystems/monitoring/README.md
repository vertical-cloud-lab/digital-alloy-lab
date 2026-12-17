# CuDED-1 melt-pool monitoring and height control (issue 522)

One of the six subsystem studies of [issue 522](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/522),
2026-12-17. It asks whether CuDED-1's open loop is enough for the first dense walls and the alloy-library pads, and
what the cheapest monitoring that pays for itself is. Prices are live reads of 2026-12-17 (logged in
[`reads.csv`](reads.csv)), sums of them, or labeled "estimate"; prose rounds prices over $1,000 to the nearest $500.
Nothing has been bought or quoted by a person, and the LSO has not seen any of this.

| File | What it is |
|---|---|
| [`options.csv`](options.csv) | 19 options in the fast track's 18 columns, `area=monitoring`, ids `Q-...`; written by [`build_options.py`](build_options.py) |
| [`drift.py`](drift.py) | standoff drift over a wall, and what each control law holds (`out/drift.csv`, `out/drift.json`) |
| [`pick.json`](pick.json) | the pick, the runner-up and the BOM change, for the roll-up |
| [`reads.csv`](reads.csv) | every live read: time, URL, method, result |

## Answer first

- **Pick: `Q-CAMAUTO`. Move the BOM's process camera (C09) onto the Z carriage, filter it, and let it set the
  height.** An Arducam OV9281 global-shutter USB camera ($59.99), a Thorlabs FESH0900 shortpass ($169.26; it passes
  550-880 nm and rejects 920-1,500 nm at OD > 5, so the 1,080 nm scatter never reaches the sensor), an ND 2 filter
  ($96.26) and an 850 nm LED. It reads the nozzle-to-wall standoff from the image after every layer, and LinuxCNC
  trims Z and the layer step before the next one. About $385 expected ($259-761), 2 weeks, 8 build hours and 40-60
  hours of integration (estimate). It sits inside the Class 1 box, so nothing opens the enclosure.
- **Why.** In the drift model ([`drift.py`](drift.py)), the fast track's plain open loop (a fixed step taken from a
  calibration wall, standoff set at the powder focus) loses the standoff (more than 2 mm, where the 4-jet head's
  capture is down to 34-40 %) in **46 % of 40-layer and 59 % of 80-layer walls**. The camera loop holds it within
  **0.95 mm** (95th percentile, 80 layers) with **no failures** in 4,000 draws, at 97 % of the at-focus capture.
- **Start in manual mode (`Q-CAMMAN`, same hardware).** An M0 pause every 10 layers, the operator reads the standoff
  off a reticle and enters a correction: 1.1 mm held, 0.1 % failures, about 12 minutes of pauses per 80-layer wall
  (estimate). In a purged chamber a manual check needs a camera anyway: opening the door costs 25-40 minutes of purge
  to NAB's 100 ppm ([`sim/stream-gas/`](../../../sim/stream-gas/README.md)).
- **Free, and do it regardless (`Q-NONE-SS`):** set the step 10 % below the calibration wall's layer height and the
  wall top 0.5 mm above the powder focus. A wall that grows too tall then moves out of the powder focus and catches
  less, and one that grows too short catches more, so the standoff settles by itself. Failures fall to 3 % at 40
  layers and 11 % at 80, for about 10 % less capture.
- **Pads need nothing.** At 5 layers no model wall loses the standoff under any law (95th percentile 0.65 mm in plain
  open loop), so the alloy library can start open loop.
- **Temperature sensing is not the first buy.** The cheapest pyrometer that rejects 1,080 nm (Optris CTlaser 2MH at
  1.6 µm) is about $1,500 installed and holds the pool, not the height. Add it, or a dwell rule, if the first walls
  lose density or change microstructure with height: the wall study's NAB/CuNi tops reach 480-690 °C by layer 80
  with no steady state ([`sim/wall/`](../../../sim/wall/README.md)).
- **Runner-up: `Q-TOUCH`**, a touch probe at the wall end every 5 layers ($679 with the Tormach passive probe, in
  stock; $60 generic, estimate). It holds 0.69 mm, ignores copper's optics, adds about 4 minutes per 80-layer wall
  (estimate) and has to live with powder and a 480-690 °C wall top.

## The fast track's assumption: partly confirmed

The fast track has no monitoring row. CuDED-1 runs open loop with a fixed step; a viewing camera (LZ-03,
$250-1,500, estimate) and a return photodiode (LZ-08, $500-1,500, estimate) sit inside S-LASER ($11,000), and the
BOM carries C09, a $200 USB side camera with an ND/bandpass filter (estimate, $100-1,500).

- **Confirmed for pads and short walls:** open loop holds the standoff over 5 layers in every model draw, and over
  40 layers in 97 % of draws once the free self-stabilizing setup is used.
- **Refuted for 40-80 layer walls in plain open loop:** half of them run away in the model. The survey already lists
  z-height drift among the failures of low-cost rigs ([`survey/systems.md`](../../../survey/systems.md)), and the
  stream-gas study asks for the standoff to stay within ±1 mm.
- **C09's price is low for a camera that can watch a 1,080 nm process:** the camera is $59.99 live, but the filter
  that blocks the laser line is $169.26 and the ND $96.26, so the filtered camera is about $365-385 against $200.
  The pick adds about $185 to C09 and $385 to the fast track's model, which carries no monitoring line.

## Options

`hold` is the 95th percentile of the largest standoff error from the powder focus over an 80-layer wall, and
`fail` the share of model walls whose error passes 2 mm at 40 / 80 layers ([`drift.py`](drift.py)); "runs away"
means the error grows without bound once it passes 2 mm. Integration is LinuxCNC hours (estimate).

| Option | Cost, expected (low-high) | Lead, weeks | Measures / acts on | Hold, mm | Fail 40 / 80 | Integration, h | Status |
|---|---|---|---|---|---|---|---|
| **Q-NONE** (fast track) | $0 | 0 | nothing | runs away | 46 % / 59 % | 0 | estimate (model) |
| Q-NONE-SS | $0 | 0 | nothing; self-stabilizing setup | runs away in 11 % | 3 % / 11 % | 0 | estimate (model) |
| Q-CAMMAN | $365.51 ($249.25-721.02) | 2 (1-4) | side image / manual every 10 layers | 1.10 | 0 / 0.1 % | 6 | listing (via lab Pi) |
| **Q-CAMAUTO** (pick) | $385.51 ($259.25-761.02) | 2 (1-4) | side image / Z and step every layer | 0.95 | 0 / 0 | 50 | listing (via lab Pi) |
| Q-MVSIDE | $945.66 ($817.40-1,301.18) | 4 (1-19) | side image at 226 fps / Z in real time | 0.68 | 0 / 0 | 80 | listing |
| Q-COAX | $786.52 ($590.26-3,202.04) | 4 (1-8) | coaxial pool width / laser power | 1.36 | 1.1 % / 3.5 % | 100 | listing; estimate |
| Q-PD | $708.27 ($668.27-908.27) | 2 (1-4) | pool emission / alarm | as Q-NONE-SS | 3 % / 11 % | 20 | listing |
| Q-PYRO1 | $1,406.41 ($1,108.84-1,828.33) | 6 (2-10) | 1-color temperature at 1.6 µm / power or dwell | 1.36 | 1.1 % / 3.5 % | 30 | catalog; estimate |
| Q-PYRO2 | $4,223.20 ($3,131.90-5,490.15) | 6 (5-10) | 2-color temperature / power | 1.36 | 1.1 % / 3.5 % | 30 | listing |
| Q-XI05M | $4,699.59 ($3,445.00-6,109.46) | 6 (2-10) | pool temperature field at 525 nm / power | 1.36 | 1.1 % / 3.5 % | 60 | catalog; estimate |
| Q-PI08M | $6,078.82 ($4,435.12-7,902.47) | 6 (2-10) | temperature field above 575 °C / power or dwell | 1.36 | 1.1 % / 3.5 % | 60 | catalog; estimate |
| Q-LWIR | $469.00 ($372.00-639.00) | 1 (1-3) | wall temperature trend / dwell | 1.36 | 1.1 % / 3.5 % | 25 | listing; estimate |
| Q-LINESCAN | $10,000 ($6,000-18,000) | 4 (2-8) | wall-top profile / Z and step | 0.65 | 0 / 0 | 60 | quote only; estimate |
| Q-DIYLINE | $913.96 ($303.81-1,213.96) | 4 (1-6) | wall-top profile / Z and step | 0.68 | 0 / 0 | 80 | listing; estimate |
| Q-TOUCH (runner-up) | $679.00 ($60.00-899.00) | 1 (1-2) | contact height every 5 layers / Z and step | 0.69 | 0 / 0 | 20 | listing; estimate |
| Q-CLAMIR | $30,000 ($20,000-45,000) | 10 (6-16) | on-axis MWIR pool width / power | 1.36 | 1.1 % / 3.5 % | 20 | quote only; estimate |
| Q-STRATONICS | $60,000 ($40,000-90,000) | 12 (8-20) | two-wavelength imaging pyrometer / power | 1.36 | 1.1 % / 3.5 % | 60 | quote only; estimate |
| Q-PROMOTEC | $25,000 ($15,000-40,000) | 10 (6-16) | temperature / power (site down) | 1.36 | 1.1 % / 3.5 % | 40 | quote only; estimate |
| Q-OEM | not sold for retrofit | | DM3D, Optomec, InssTek closed loops | | | | quote only |

Power and dwell control (pyrometers, thermal cameras, coaxial width control) are modeled as removing the heat
build-up drift but not a wrong step, so they are run with the self-stabilizing setup; without it they fail like
plain open loop (44 % / 55 %). The small Pareto front (`front.py`) comes at checkpoint 2.

## What the model assumes (all estimates unless sourced)

- Capture of a 2 mm pool against standoff error: 68 % at the focus, 58-60 % at ±1 mm, 35-37 % at ±2 mm (the
  stream-gas study's 4-jet head at 4.5 L/min, `out/stream_results.json`), Gaussian beyond.
- Layer height at the focus 0.5 mm (the wall study's layers); the step is set from a calibration wall with a 7 %
  (1σ) error; heat build-up drifts the at-focus height by up to ±20 % over the build; 3 % noise per layer; the
  first standoff is set to ±0.2 mm. Sensor noise: 0.2 mm for an operator reading the image, 0.1 mm for the USB camera,
  0.05 mm for machine vision and the DIY line, 0.02 mm for a commercial scanner, 0.07 mm for the touch probe.
- A wall fails when the standoff error passes 2 mm. 4,000 draws per law, seed 522.

## Proposed BOM changes (for the integration step; `bom.csv` not edited)

| BOM line | What changes | Old (audited) | New | Source |
|---|---|---|---|---|
| C09 (Controls) | camera moves to the Z carriage and becomes the standoff sensor; FESH0900 shortpass, NE20A-A ND, 850 nm LED, bracket | $200.00 ($100.00-1,500.00), estimate | $385.51 ($259.25-761.02) | Q-CAMAUTO; reads.csv |

## Open questions

- **Sterling:** will the first campaign build 40-80 layer walls, or mostly pads? Pads need no height control.
- **Head seller:** does the chosen head have a camera (CCD) port, and what glass is in its path? Only Q-COAX and
  Clamir need it.
- **LSO:** a camera inside the Class 1 box behind OD > 5 at 1,080 nm instead of watching through the window; a Class 2
  or 3R line laser inside the box (Q-DIYLINE, Q-LINESCAN).
- **Mines and Utah trial:** log layer height against layer number on the X2 and the MX-Lab for NAB walls, and whether
  their closed loops moved Z: it measures the model's two largest unknowns (the step error and the drift).
- **Controls study:** USB 3 and CPU time on the N100 PC; a userspace HAL component and Z external offsets, or a
  between-layer M66 read.
- **CAD children:** a camera bracket on the Z carriage that sees the nozzle tip and the wall top at 30-60° from
  horizontal over a 20-40 mm field, out of the spatter cone.

## Done / not done

- Done: 19 options, 12 of them priced from live reads or a maker's price list (5 are quote only, 2 cost nothing); the drift model; the pick and BOM change.
- Not done yet (checkpoint 2): `front.py` and its figure; reads of a germanium window, a 405 nm line laser, a used
  line scanner and the InssTek/FormAlloy closed loops; the drift model's sensitivity runs. Resume with
  `python3 drift.py && python3 build_options.py`.

## Reads

See [`reads.csv`](reads.csv). Plain fetches and curl for most pages; the lab Pi for Thorlabs, Basler and Newegg,
which render prices in script or refuse the runner. Alibaba's search showed a CAPTCHA through the Pi (not retried);
Edmund Optics and Newegg refused the runner (403); Promotec's site returned HTTP 500; Clamir's old NIT address is
parked. Keyence, Micro-Epsilon, LMI, Clamir, Stratonics and Promotec publish no prices.
