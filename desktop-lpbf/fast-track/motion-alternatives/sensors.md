# Closing the loop on a precise-but-not-accurate piston (issue 483, question 3)

Every number below is labeled:

- **published:** a maker's spec or a paper, from this run's reads in
  [`reads/sensors-2026-12-17.csv`](reads/sensors-2026-12-17.csv);
- **model:** arithmetic from published numbers;
- **estimate:** no source.

The loop simulation's results are in [`out/loop_sim.md`](out/loop_sim.md).

## What a sensor has to do here

- **It needs precision, not accuracy.** A layer is the difference of two readings 15-30 µm apart.
  - What matters is noise, plus the error within one period of the sensor's scale (interpolation or sub-division
    error). The accuracy grade over the whole length doesn't matter.
  - A 30 µm step lands at a new phase of a 20 µm glass grating every layer, so that within-period error goes straight
    into the layer's thickness (model).
  - A useful target is about 0.3 µm (1σ) a reading, so that ±3σ is about ±1 µm (model).
- **Slow drift matters little.**
  - 1 µm/K of mount drift with 1 K/h of room drift is about 0.01-0.02 µm a layer (model). It shows up in the total
    height, not in the layer-to-layer thickness.
- **Every candidate but an eddy-current head has to sit outside the box.**
  - The published operating ranges stop at 40-80 °C: Sino scales 0-45 °C, Mitutoyo indicators 0-40 °C, Heidenhain
    gauges 10-40 °C, LVDTs 65-80 °C.
  - Under the box floor, beside the rod-end block, the air is at about 27 °C (`thermal.md`: the X-VSR platform's
    26.7 °C).
  - A cover keeps off any powder that passes the gland.
- **From there a sensor reads the carriage, not the bed.**
  - The rod and plate between the gland and the powder grow about 1.2 µm/K per 100 mm of steel (model). That error
    is the same for every outside sensor.
  - So step only once the bed is at its steady temperature.
- **Abbe offset.** A plunger under the rod end reads on the rod's axis. A scale or camera beside it adds offset ×
  tilt, about 25 mm × 20 µrad = 0.5 µm (estimate). That error repeats from layer to layer, so it mostly cancels.

## The candidates

| Sensor (example) | Count or pixel | Repeatability, noise and within-period error | Drift | Update | Price as read | Where it mounts |
|---|---|---|---|---|---|---|
| **Glass DRO scale, 5 µm** (Sino KA300, VEVOR 100 mm) | 5 µm (published) | Within-period error not published; 1 µm in the sim (estimate) | glass about 8 ppm/K (published, Heidenhain and Mitutoyo glass) | quadrature, 60 m/min (published) | VEVOR 100 mm $46.99 (page read; the page was gone in round 2) | scale on the tower or bracket plate, reading head on the L-arm or rod-end block, about 25 mm off the rod's axis |
| **Glass DRO scale, 1 µm** (Sino KA300/KA500) | 1 µm count from a 20 µm grating (published) | **Not published by any cheap maker**; 0.5 µm in the sim, 1.5 µm for a poor head (estimate). Easson's listing gives 2 µm repeatability (snippet) | as above | quadrature; a Pi Pico's PIO or an STM32 timer counts it | eBay KA300 $110-111, thin KA500 $83.99, new, from China, delivery Jan 5-29 (page reads, round 2) | as above; check the head against a reference once before trusting it to 1-2 µm |
| **Digital indicator, iGaging 0-1 in.** | 0.00005 in. = 1.27 µm (published) | 4-5 µm accuracy (published); 0.8 µm noise (estimate) | not published | data cable $119.95, undocumented protocol | the 35-A67-25 $119.95 at Penn Tool (page read, round 2; $99.95 on Dec 14) | coaxial under the rod end, 25.4 mm range covers the build |
| **Digital indicator, Mitutoyo ID-S 543-790B / ID-C** | 1 µm (ID-C 0.5 µm) (published) | repeatability (MPE_r) 2 µm (published); noise 0.5 µm in the sim (model, MPE_r/4) | not published (0-40 °C) | 0.2-0.3 s a reading with USB-ITN-F (published) | ID-S $332 + USB-ITN-F $235-269 (the 543-792B is discontinued; its replacement 543-792B-12 is $345.86 at TEquipment with no restock date, round 2); ID-C $523.45 promo (to Dec 18) + cable and USB tool | coaxial under the rod end; 12.7 mm range, so re-zero once in a 20 mm build |
| **Digital indicator, Sylvac S_Dial WORK Nano** | 0.1 µm (published) | 0.3 µm repeatability, 1.2 µm max error (published) | not published | Bluetooth or cable | £752 ex VAT (UK) | coaxial under the rod end |
| **TTL length gauge, Heidenhain SPECTO ST 3078** | 2 µm signal period, 0.5 µm counts with ×4 (model) | ±0.2 µm a period, ±1 µm system, 0.7 µm repeatability (published) | not published (10-40 °C) | quadrature | not published (quote) | coaxial under the rod end; 30 mm covers the build; same counter as a DRO |
| **LVDT probe, Mahr Millimar P2004 + amplifier** | set by the amplifier | 0.1 µm repeatability (published) | 0.15 µm/K (published) | fast | $799.95 + an amplifier not priced | coaxial; its ±2 mm range covers a few layers, so it's a checker, not the loop (Marposs' ±10 mm probe would cover the build, quote only) |
| **Magnetic encoder, ams AS5311** | 0.488 µm (published), 2 mm pole pair | Error within a pole not read; 2 µm in the sim (estimate) | strip and mount | SSI or quadrature | $16.66 board (snippet), plus a strip | head on the carriage, strip on the tower, 0.2-0.4 mm gap |
| **Pi HQ camera (IMX477) at 1X, side-on on a ruled glass scale or Ronchi ruling, a fixed reference in the same field** | 1.55 µm a pixel (published pixel, model at 1X) | 1/10 pixel a frame = 0.15 µm, 8 frames, 0.05 µm periodic error (estimate); papers reach 60 nm-few nm at microscope magnification (published) | a fixed reference in the frame cancels the camera's own drift; 0.3 µm/K left (estimate) | 10 fps at full resolution, so 8 frames take 0.8 s (published) | HQ $50 (Digi-Key, 0 in stock, 90 due Dec 28); in stock: Camera Module 3 $29.25 (IMX708, 1.4 µm), Arducam IMX519 $35.67 (1.22 µm), each needing added optics; Waveshare 0.12-1.8X zoom lens $18.95; Edmund's 1X telecentric #63-731 $645, 20+ in stock (page read, round 2); Ronchi 100 lp/mm EUR 276 | camera on the tower, looking sideways at a ruling on the L-arm; reference ruling on the tower beside it; LED backlight; a shroud |
| **Pi HQ camera at 0.25X (all 20 mm in view)** | 6.2 µm a pixel (model) | 0.6 µm a frame, 8 frames (estimate) | as above | as above | as above | as above, farther back |
| **Eddy-current, Micro-Epsilon eddyNCDT 3060 + ES-S1** | 0.02 µm RMS static (published) | 1 mm range; powder on the target reads as a gap change | <0.15 µm/K (published) | 5-20 kHz | quote only | **the one head that can sit inside the box** (to 200 °C), under the plate: it sees the plate itself, but only over a few layers |
| **Capacitive** (Lion, Micro-Epsilon) | nm (published) | powder or film in the gap shifts it | small | fast | quote only | outside only, in a clean enclosure |

## How the camera reaches a fraction of a micron (model and estimate)

- **Resolution:**
  - **Pixels:** at 1X the HQ's 1.55 µm pixels are 1.55 µm on the target, with a 6.3 × 4.7 mm field.
  - **Phase tracking:** reading the phase of a periodic target averages hundreds of edges. Guelpa et al. (Sensors 2014)
    report 1.7 nm noise with a two-period grating, and the OpenFlexure papers resolve 60 nm steps with a Pi camera
    at microscope magnification (published).
  - **This run's estimate:** at 1X, 1/10 pixel a frame (0.15 µm) is a fair bet. Lighting, vibration and the mount
    will set the real number, so it has to be shown on the bench.
- **The 30 µm step is three periods of a 100 lp/mm ruling,** so the phase alone can't tell 2, 3 or 4 periods apart.
  Two fixes:
  - track the phase through the move (at 0.03 mm/s and 10 fps the ruling moves 3 µm a frame, under half a period);
  - or count on the motor to land within ±5 µm, which every stage here does.
- **Drift:** the board warms, and its mount creeps. A short piece of the same ruling, fixed to the tower in the same
  field, turns the reading into a difference: moving ruling minus fixed ruling. That leaves the tower-to-stage path,
  about 0.3 µm/K (estimate).
- **Update rate:** 10 fps at full resolution, 40 fps binned 2×2 (published). That's 0.2-0.8 s a reading, fine for
  one step a layer.
- **Stock:** the HQ camera is out of stock at the stores read. The sensors agent saw Digi-Key expecting 90 on
  Dec 28; in round 2 CanaKit was sold out, Digi-Key's M12 version showed a 32-week lead, and Arducam's page sat behind
  a Cloudflare check, so the run stopped there. Camera Module 3 (IMX708, 1.4 µm pixels) and Arducam's IMX519 board
  (1.22 µm) are in stock, but their autofocus lenses must be swapped or reversed for 1X.
- **A lens that's in stock:** Edmund's 1X CompactTL telecentric (#63-731, C-mount, 110 mm working distance,
  ±1.2 mm depth of field) is $645 with 20+ in stock (page read, round 2). Telecentric means the scale doesn't change
  as the target moves toward or away from the lens. With a C-mount camera that's about $700-800 for the camera route,
  against about $100-350 for a 1 µm scale or indicator.

## What the simulation says (30 µm layers; the full write-up is the README's section 3)

From [`out/loop_sim.md`](out/loop_sim.md) (model; RMS / worst layer over a 20 mm build, µm):

| Piston setup | Motor alone | + 1 µm indicator | + 1 µm DRO | + LVDT | + Pi camera, 1X |
|---|---:|---:|---:|---:|---:|
| Thorlabs bridge, one O-ring at 15 % | 1.35 / 5.9 | 0.90 / 2.9 | 0.88 / 2.6 | 0.45 / 1.5 | 0.44 / 1.5 |
| Thorlabs bridge + 8 N counter-spring | 0.71 / 2.4 | 0.93 / 3.1 | 0.93 / 2.7 | 0.44 / 1.5 | 0.44 / 1.5 |
| Ball screw, closed-loop kit, one O-ring at 10 %, no spring | 8.50 / 15.7 | 0.83 / 2.7 | 0.87 / 2.1 | 0.20 / 0.70 | 0.20 / 0.74 |
| Ball screw, closed-loop kit + 40 N spring, two O-rings | 0.73 / 2.4 | 0.85 / 2.8 | 0.89 / 2.2 | 0.19 / 0.68 | 0.19 / 0.71 |

- **A preload (a spring, or the seal's drag when it always wins) does more than any sensor.** Once the stage stays
  on one flank, a 1 µm indicator or DRO in the loop adds its own noise and within-period error, and the layer gets
  slightly worse.
- **Only sub-micron sensors (the LVDT, the 0.1 µm indicator, the camera at 1X) beat a preloaded stage on its
  encoder.** At 30 µm layers that isn't needed.
- **So for FT-1:** a spring on whichever piston goes in, the motor's own loop, and a 1 µm indicator to check layer
  steps at commissioning. Keep the camera as a later upgrade for 15 µm layers or for in-situ checks.
