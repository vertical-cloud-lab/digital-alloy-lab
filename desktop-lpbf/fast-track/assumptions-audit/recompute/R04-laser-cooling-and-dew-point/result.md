# R04 result: laser cooling water, dew point, loop set point

## Short answer (low / expected / high)

| Quantity | Low | Expected | High |
|---|---|---|---|
| IPG inlet water, closest model (YLR-1000-K) | 21 C | 22 C | 25 C, "always above dew point" |
| IPG water pressure / flow (same sheet) | 1.5 bar / - | - | 3.5 bar max / 8 L/min min (1 kW multimode) |
| Heat to water at 400 W output | 0.54 kW | 0.84 kW | 1.4 kW (hard cap about 1.9 kW from the 230 V x 10 A label) |
| Heat to water at idle (emission off) | 0.1 kW | 0.2 kW | 0.35 kW (my estimate, no IPG number) |
| Flow for 3 K rise at 0.84 kW | 2.7 L/min (0.54 kW) | 4.0 L/min | 6.7 L/min (1.4 kW); at 5 K, 1.5 / 2.4 / 4.0 |
| Dew point, hot summer room, no dehumidifier (26 C, 70 % RH) | - | 20.1 C | - |
| Dew point, enclosure dried to 40 / 50 % at 22-26 C | 7.8 C | 11-15 C | 14.8 C |
| Lowest safe inlet (max dew + 3 K, floor 21 C) | 21 C | 21 C | 23 C (only if room reaches 26 C / 70 %) |
| Secondary-loop set point | 21 C | 22 C | 24 C |
| Low-temperature trip (laser off) | 19 C | 19.5 C | 21 C |
| High-temperature trip | 26 C | 27 C | - |

Main finding: IPG's own limit (21-25 C, always above dew point) is above every dew point the dehumidified enclosure should
produce. A 22 C set point works, and 5.5-10 C building water is a source, not the loop temperature. The set point must not
follow the building water down.

## 1. What IPG specifies

I did not find a YLR-400-SM-EOS manual or water spec. Closest primary document found:

- IPG "Specification, Ytterbium Fiber Laser, Model YLR-1000-K", G22-29704 rev 01, 07/20/2018, page 2 (section 4
  Cooling), fetched from a Russian distributor copy:
  https://chelyabinsk.rustan.ru/sites/default/files/instructions/ylr-1000-k-specification-g22-29704-rev01.pdf
  - Method: tap or DI water. Water temperature "*always above dew point": min 21, typical 22, max 25 C.
  - Pressure 1.5-3.5 bar. Flow 8 L/min (min). Chiller capacity 2 kW.
  - Section 3: ambient 10-50 C, humidity 10-95 %, laser "cold start" temperature 20 C (min).
  - Section 5: max power 2500 typical / 3000 W max, 200-240 VAC single phase.
  - Closeness: same family and generation, but a 1 kW multimode 4U unit. The 400 W single-mode in 6U has a lower heat load,
    so the temperature and pressure rows are likely the same, and flow is likely lower. The label's "3.5 bar" matches
    the maximum-pressure row.
- A search snippet (secondhand, Scribd; not verified by me) cites a YLR-500 sheet with the same temperature row,
  pressure 1.5-3.5 bar and minimum flow 3.5 L/min, and a YLR-2000 pre-installation sheet with humidity below 60 % and a
  warning of condensation damage when water is colder than the dew point, and 2 L/min on the optics line. Treat as
  indicative only.
- Not found: water quality (conductivity, pH, particulates, inhibitor). Standard practice for IPG is DI or distilled
  water with corrosion inhibitor, per the User Guide, which I could not open. Treat as unknown; ask IPG.
- IPG's control software appears to have a chiller and a dew-point tab (YLS-K manual contents), but I could not
  confirm that the YLR-SM has a dew-point sensor.

## 2. Heat and flow

Power balance (recompute.py). Wall-plug efficiency of CW single-mode Yb lasers is about 25-40 %, not given by IPG here.
Check: the 1 kW sheet's 3 kW max electrical and 2 kW chiller imply 2 kW of heat, consistent. Assuming 30 % expected
(20-40 % range): 1.33 kW electrical, 0.93 kW heat, 90 % to water (the rest to air) = 0.84 kW. Upper cap: 2.3 kVA label
less 0.4 kW light is about 1.9 kW. Idle is an estimate (electronics, drivers, pump diodes in standby).
Flow = Q / (rho cp dT), rho 998, cp 4182. For 0.84 kW: 5.8 L/min at 2 K, 4.0 at 3 K, 2.4 at 5 K. Add scan head,
roughly 0.5-1 L/min and under 50 W (unverified). Size the loop for 8 L/min and 2 kW to match IPG's sheet: dT 3.6 K.
Pump adds 50-100 W to the loop.

## 3. Dew point

- Method: Magnus formula (Alduchov and Eskridge 1996, J. Appl. Meteor. 35:601, DOI 10.1175/1520-0450(1996)035<0601:IMFAPV>2.0.CO;2,
  a = 17.625, b = 243.04 C). Pressure at 1,390 m is 85.7 kPa (ISA); dew point from RH is essentially independent of
  pressure.
- Room: 26 C / 70 % (the atomizer maker's limit) gives 20.1 C, only 1 K under IPG's 21 C minimum. 24 C / 60 % gives 15.8 C.
  20 C / 70 % gives 14.4 C.
- Dehumidified enclosure: 26 C / 50 % gives 14.8 C; 22 C / 40 % gives 7.8 C.
- Provo outdoor climate (my recollection of climatology, not fetched; approximate): winter dew points below 0 C, summer
  typically 2-12 C, monsoon peaks near 15-17 C. Outdoor air at 15 C dew point in a 22 C room is 65 % RH. A semi-arid site
  helps, but the room's own sources (people, water loops, open water) matter more.
- The 21 C IPG floor is the binding limit, so lowest safe inlet is 21 C, not the dew point. It becomes dew + 3 K only if
  RH exceeds about 61 % at 26 C (dew above 18 C).

## 4. Set point and trips with 5.5-10 C building water

- Heat exchanger: 22 C secondary vs 5.5-10 C source gives a 12-16.5 K difference. 0.84 kW needs about 3.8 L/min
  building water at 3 K rise (9 L/min at 1.9 kW). Ample, but the valve must modulate, since the source is far colder
  than the set point.
- Set point 22 C (21-25 band), control accuracy 1 K. Low alarm 20.5 C; low trip (laser disabled) 19.5 C, below IPG's
  minimum and above any dew point expected with the enclosure under 60 % RH. High alarm 25.5 C, high trip 27 C (above
  IPG's 25 C max). Add low-flow (below 3 L/min, or 8 L/min if the SM sheet confirms) and pressure under 1.5 / over 3.5 bar
  trips. Also interlock on enclosure RH: trip above 60 % at 26 C.
- Too cold: below dew point gives condensation on cold fittings and optics-side surfaces, risking damage to diodes and
  optics; below 20 C the laser can be outside cold-start conditions; the IPG note warns of condensation damage.
  Wavelength/power shift follows from pump-diode temperature, but the laser regulates diodes on its water, so
  expect a power drop or alarm, not a smooth shift (general knowledge; IPG data not found).
- Too warm: above 25 C, over-temperature alarm and shutdown, and reduced power; diode lifetime falls.

## 5. Day-0 measurement

1. Get IPG's water spec for this serial number (flow, quality, dew-point handling) and read the laser's own
   inlet/outlet temperature and any dew-point readout.
2. Log temperature and RH inside the enclosure with the dehumidifier running for 1-2 weeks, near the laser; compute
   dew with recompute.py.
3. Facilities: building supply temperature (year round), differential pressure and flow at the tap.
4. Measure laser heat at idle and at 400 W with inlet/outlet probes and a flow meter.

## Thresholds that change the decision

- Chiller wins if the building supply is above about 16 C in summer (only 6 K approach, which is workable but a
  marginal HX), if Facilities will not allow a control valve on its loop, or if IPG requires a quality/inhibitor loop
  you can't keep with a plate heat exchanger.
- The loop is fine at 22 C regardless of source temperature of 5.5-10 C, as long as enclosure dew point stays under
  about 18 C (RH under 61 % at 26 C, 78 % at 22 C).
- If IPG's SM spec requires a different range, the whole set-point table moves; the dew margin only matters if the
  minimum is below about 16 C.
