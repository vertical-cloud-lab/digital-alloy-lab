# R05 result: bed heater power, warm-up, and the 120 V circuit

Independent first-principles check. All numbers come from `recompute.py` (run it to reproduce). Low / expected / high are
parameter sets: for losses "low" is the low-loss set, for loads "low" is the light-load set.

## Short answer

| Quantity | Low | Expected | High |
|---|---|---|---|
| 1a. Hold power at 200 C, argon flowing (W) | 42 | 79 | 183 |
| 1b. Hold power at 200 C, argon off (W) | 37 | 68 | 112 |
| 2. Warm-up, 400 W, block / platen at 195 C (min) | 8.8 / 7.7 | 9.3 / 7.9 | 10.0 / 8.2 |
| 2. Plate at 195 C (min) | 7.8 | 8.8 | never (settles ~193 C) |
| 2. Same with 350 W supply in current limit (306 W), block at 195 C (min) | 11.6 | 12.4 | 13.7 |
| 3. Heater DC current at 24 V (A) | 15.8 (380 W) | 16.7 (400 W) | 18.3 (440 W) |
| 3. Supply size | | 500 W with 20 % margin, so 600 W | 550 W, so 600 W |
| 4. AC load at max, apparent (VA, A at 120 V) | 1335, 11.1 A | 1680, 14.0 A | 2273, 18.9 A |
| 4. AC real power (W) | 1278 | 1419 | 1559 |
| 5. Laser heat into bed, average (W) | 61 | 119 | 192 |
| 5. Excess over flowing-argon loss (W) | -121 | +40 | +150 |

Conclusions:

- **Supply:** the eight heaters need 400 W (16.7 A) only for warm-up; hold needs 40-180 W. A 350 W supply holds 200 C easily
  but cannot run all eight heaters at full power (it covers 88 %, and in current limit delivers only about 306 W, since
  P = I^2 R). Warm-up grows from about 9 to about 12 min. If the heaters ship at +10 % (440 W) a 350 W supply is overloaded
  at 126 %. **Choose 600 W** if all eight must run together; 350 W is defensible only if warm-up of 12-14 min is accepted
  and the SSRs are staggered or the supply is verified to hold up at 14.6 A.
- **Circuit:** the expected apparent load is 14.0 A, under the 16 A continuous limit, but the margin is thin (2 A). With the
  high set (all small supplies without power-factor correction, 600 W heater supply near 500 W AC) the load is 18.9 A, so
  it fails. At 108 V line the expected case is 15.6 A. The answer depends on power factor, which no one has measured.
  **One circuit is enough only if the supplies are PFC-class and the load is measured; plan a second circuit for the heater
  supply or the PC.** Inrush up to roughly 180 A (ms) if all start together: sequence the turn-on.
- **Warm-up in the schedule:** 10-15 min including soak, not much more (the model has an ideal heater-to-body fit).
- **Dwell:** yes, probably. Expected laser heat (119 W) exceeds expected loss with flowing argon (79 W) by 40 W. With
  heaters off the bed rises about 2 K/min (20 K in about 10 min) and would settle near 270 C. Only about 53 % of the expected
  duty can be absorbed at 200 C. At the high end, 150 W excess and 8 K/min. At the low end the heaters still carry the bed.

## Assumptions and sources

Caveat on sources: I could not browse for this task, so the property values below are from standard references as I
remember them and are not fetched or page-checked. Treat the numbers as textbook-level, flagged "unverified page" below.

**Geometry and mass** (brief): block 716 g, platen 370 g, plate 93 g, total 1179 g (density 2700 kg/m3). Sensible energy
20 to 200 C is 198 kJ (cp 6061 about 896 J/kg/K at 25 C, rising about 0.46 J/kg/K per K, giving 976 at 200 C; ASM Handbook
vol. 2 and Touloukian, TPRC vol. 4; unverified page). Ideal no-loss time at 200 W per group: 10.0 min block, 6.5 min
platen+plate. This is the floor on warm-up; the block group sets it, because its heaters (200 W) carry 716 g.

**Argon properties:** ideal gas, k = 0.0177 W/m/K at 300 K, exponent 0.79 (0.0222 at 400 K); mu = 2.27e-5 Pa s at 300 K,
exponent 0.83; cp 520 J/kg/K (NIST WebBook, Kadoya et al. J. Phys. Chem. Ref. Data 14 (1985); unverified page).

**Convection:** natural convection with Churchill-Chu for the vertical block sides (L = 40 mm) and McAdams 0.54 Ra^0.25 for
the hot top (Incropera, Fundamentals of Heat and Mass Transfer, ch. 9, eq. 9.27 and 9.30 ff.). h about 7 W/m2K at 178 K excess
(multiplier 0.7 / 1.0 / 1.3 for box recirculation, pocket shielding and the like). Flow: 86 L/min through the 120 x 4 mm
slot is 2.99 m/s and 1.21 W/K of gas capacity. Laminar flat plate (Re about 20,000, Incropera eq. 7.30) gives h = 14 W/m2K
over the 112 mm plate. A slot wall jet is poorly characterized, so I used 10 / 18 / 40 W/m2K on the plate top and 0 / 25 % / 60 %
of that on the rest of the block top and sides, combined with natural convection as (hn^3 + hf^3)^(1/3).
The extra loss with flow (expected 11 W) heats the gas by only 9 K, so the gas does not saturate.

**Radiation:** emissivity of the 6061 surfaces 0.10 / 0.20 / 0.50 (machined bare, lightly oxidized at 200 C, dirty or
anodized; Incropera table A.11 range for aluminum). The box walls (304 SS, eps 0.35) are large, so eps_eff is about eps. Bottom: the block radiates to a floating
shield and then the deck (shield eps 0.1 / 0.3 / 0.6), with argon conduction across a 10 mm gap in parallel on each leg.

**Standoffs and mount** (not in the brief, bounded): Macor k = 1.46 W/m/K (Corning Macor datasheet; unverified page).
Four posts at 6 mm x 15 mm / 10 mm x 10 mm give G = 0.011 / 0.046 / 0.046 W/K (7 W at 178 K, expected). Platen mount 0 /
four Ø4 x 20 mm stainless posts (k = 16) / four Ø6 x 15 mm, so 0 / 0.04 / 0.12 W/K. Heater leads and thermocouples 0.01-0.04 W/K.
These are the least pinned. The mount and standoffs together are 13 W of the 68 W expected; a stainless platen mount of
larger section would add 10-20 W.

**Box:** 304 SS box, 0.537 m2, wall thickness assumed 2 / 3 / 6 mm (heat capacity about 6 kJ/K at 3 mm), loses to a 22 C room with
h_ext = 4.5 / 6.5 / 9 W/m2K (natural convection plus radiation). Walls rise to 37 / 41-45 / 45-60 C, which lowers the
bed's loss. The wall's time constant (about 20 min) means the warm-up is slightly lossier than the hold figure; the
model carries it.

**Gap and contact:** the 0.1 mm argon gap between platen and block gives 1.7 W/K, so block and platen stay coupled and
within a few K of each other. The plate sits on the platen under its own weight (160 Pa), so contact is gas-dominated:
h_c = 3000 / 800 / 300 W/m2K (flatness-limited gaps of about 7 / 25 / 70 micrometers over k_Ar). The plate's top loses heat to the flow, so it
runs below the platen: 0.4 / 1.8 / 6.8 K below the platen (low / expected / high, flow off) and more with flow. **In the high-loss set the plate never reaches
195 C**. This is a real risk to the 200 C part temperature: check the plate with a thermocouple in or on it, not only
on the platen, or clamp it for contact.

**Warm-up model:** four lumped nodes (block, platen, plate, box wall) with temperature-dependent cp. Block and platen
heaters (each 200 W) are controlled by their own thermocouple with a 3 K proportional band, so they approach 200 C without
overshoot. It ignores resistance between cartridge and bore and the cartridge's own mass (about 20 J/K), and the 150 g or so
of fixtures. Plan 10-15 min.

**24 V supply:** 8 x 50 W = 400 W, 16.7 A. Cartridge heaters are commonly specified at +10 % / -5 % on wattage (Watlow
and Chromalox catalogs; unverified page), giving 380-440 W. Supply sizing uses 80 % continuous loading (400 W to 500 W,
440 W to 550 W), so the next standard rating is 600 W. The 350 W unit cannot reach the load; in constant-current limit it
delivers 306 W, in hiccup or foldback mode it may not hold.

**AC load:** loads are applied as given (PC 400 W, +/-15 V 200 W, 24 V control 140 W, 48 V stages 70 W, Pi 27 W, monitoring 15 W);
the expected case treats each figure as a DC output, with efficiency and power factor of typical supplies:

| Load | eff (low / exp / high) | PF (low / exp / high) |
|---|---|---|
| Heater supply | 0.94 / 0.91 / 0.88 | 0.99 / 0.95 / 0.75 |
| PC | 1 (stated is AC) / 0.88 / 0.82 | 0.98 / 0.95 / 0.90 |
| +/-15 V | 1 / 0.85 / 0.75 | 0.95 / 0.70 / 0.55 |
| 24 V control | 1 / 0.89 / 0.85 | 0.97 / 0.90 / 0.55 |
| 48 V | 1 / 0.87 / 0.82 | 0.90 / 0.60 / 0.50 |
| Pi | 1 / 0.82 / 0.78 | 0.65 / 0.55 / 0.50 |
| Monitor | 1 / 0.80 / 0.75 | 0.65 / 0.55 / 0.50 |

Sources: 80 PLUS program efficiency tiers (Bronze 82-85 %, Gold 87-90 % at 50 %), EN 61000-3-2 (PFC not required below 75 W
for class D, so small supplies sit at PF 0.5-0.65), manufacturer datasheets for 600 W class PFC supplies (eff 90-93 %,
PF 0.95-0.99; unverified page). Apparent power is added arithmetically (conservative; a vector sum is a few percent lower).
NEC 2023 210.19(A)(1) and 210.20(A): a continuous load (3 h or more) is limited to 80 % of the branch rating, so 16 A (1920 VA at 120 V) on a 20 A circuit;
210.21(B)(2) and 210.23 apply similarly to receptacles. The load is continuous (PC, Pi, monitor and the hold heaters all run for hours).
During warm-up (400 W of heater) the circuit carries the expected 1680 VA; in hold (68 W) 1054 W real and about 12 A.
The non-heater loads alone are 1217 VA (10.1 A), leaving 5.9 A, so the largest 24 V supply that fits is about 600 W DC
under the expected assumptions.
Also: a power strip or cord rated 15 A (12 A continuous) would fail even the expected case, so use a 20 A receptacle and cord.

**Inrush:** cold-start peaks 30-65 A for the heater supply, 25-60 A for the PC, and lower for the rest (datasheet typical,
unverified page): about 108 / 180 / 305 A summed (ms duration, 1/2 cycle). A 20 A thermal-magnetic breaker's instantaneous trip is
typically 5-10x rating (100-200 A), so the expected sum is borderline if everything switches at once. Switch the PC and heater supply on
at different times (a sequenced relay) or use NTC or soft-start supplies.

**Laser heat:** absorbed 0.3 x 255 x 0.8 = 61 W, 0.45 x 330 x 0.8 = 119 W, 0.6 x 400 x 0.8 = 192 W. All of it is assumed to
end up in the bed (ignores vapor, spatter and reradiation, so this is a ceiling). Compared with the loss with flow (42 / 79 / 183 W) the pairing
that matters is worst case (high laser, low loss): +150 W, and best (low laser, high loss): -121 W (the heaters make up the rest).
Heat capacity 1151 J/K sets the rates above. The bed's local heating (the plate under the laser) will be above the bulk numbers.

## What would change the decisions

- **Supply 350 vs 600 W:** 350 W is enough for the hold (under 190 W even in the high case) and for the bed with the laser on.
  The only reason for 600 W is a warm-up under about 10 min with all eight heaters, or the 440 W high-tolerance case.
  The threshold: if warm-up time is allowed to be 13-14 min and the heaters are measured at 400 W or less (or staggered), 350 W works.
- **One 120 V circuit:** it fails if the real apparent load passes 1920 VA. The expected case is 1680 VA; the margin is 240 VA, about
  the change from a PF of 0.95 to 0.80 on the PC and heater supply. Measure the PC and the supplies with a power meter before deciding.
  Moving the heater supply to its own circuit solves it for good.
- **Warm-up in the schedule:** 10-15 min. It would only grow past 20 min if the cartridge fit is poor (more than 20 K across the bore)
  or the platen mount leaks over 40 W.
- **Dwell time:** needed when the average absorbed power exceeds the loss with flow, about 80 W (expected). That is
  true for the expected case; dwell (or duty reduced to about 53 % of the stated 80 %, i.e. about 40 % of the time) or active cooling (a chilled plate, extra flow)
  is needed. It is not needed if the real absorbed fraction is at the 0.3 end and the power at 255 W (61 W, below 79 W).
  The threshold is absorbed 79 W average, i.e. an absorbed fraction of 0.30 at 330 W and 80 % duty.
