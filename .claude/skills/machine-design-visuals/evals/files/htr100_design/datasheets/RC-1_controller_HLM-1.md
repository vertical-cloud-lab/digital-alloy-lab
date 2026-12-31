# Kestrel Pressure Systems: RC-1 reactor controller and HLM-1 high-limit module (excerpt)

## RC-1 temperature controller

- PID control, ramp/soak (8 segments), one thermocouple input (type J or K)
- Output: 10 A solid-state relay, 120 V, for heaters up to 1,000 W
- Alarm relay: process alarm on the **control thermocouple** reading (high or deviation),
  contact rated 1 A, intended for an audible alarm or a logger
- Optional: pressure display input (4-20 mA transducer, not included), RS-485 logging
- Price: $1,350

Note: the RC-1 alarm uses the same thermocouple as the control loop. It does not protect against
a failed, open, shorted or displaced control thermocouple, or against a failed-on solid-state
relay (the most common failure mode of an SSR is failing closed).

## HLM-1 high-limit module

- Independent thermocouple input (type J or K, second thermocouple supplied, clamps to the
  vessel wall under the mantle)
- Separate mechanical contactor in the heater supply, opened on over-temperature; **latching**,
  manual reset on the front panel
- Interlock input (dry contact) that also opens the contactor, for example from the FS-02
  cooling-water flow switch
- Set point independent of the RC-1
- Price: $690

**Required for unattended operation.** Kestrel's operating instructions call for the HLM-1 on
any MR-series reactor that is heated while no one is present, and most institutional pressure
equipment policies require an independent over-temperature cutoff for unattended heating of
pressure vessels.

## HM-100 heater mantle

- 400 W, 120 V, fits MR-100; built-in mantle thermocouple not provided (use HLM-1 clamp TC)
- Max mantle surface temperature 450 °C
- Price: $520
