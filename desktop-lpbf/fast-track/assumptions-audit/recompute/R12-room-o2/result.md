# R12 result: room O2 after an argon release, and alarm set points

All numbers come from `recompute.py` (run it; it prints everything below). I worked from physics and from standards
and datasheets recalled from memory. I had no web access in this session, so every citation below is **unverified
against the source text** and flagged where it matters.

## Short answer (low / expected / high)

Basis: enclosure 37 m3 (30-45 for sensitivity), Provo 85.7 kPa (ISA at 1,387 m), 21 C. A size-300 cylinder holds
7.9 / 8.5 / 9.5 m3 at 1 atm, 70 F (280 / 300 / 336 ft3 ranges across suppliers), which expands to 9.3 / 10.0 / 11.2 m3
at Provo (factor 1.18). Fresh air is 20.95 % O2 (pO2 18.0 kPa here).

| Quantity | Low (best case) | Expected | High (worst case) |
|---|---|---|---|
| O2 after 1 cylinder, instant, well mixed, no exchange | 16.3 % | 16.0 % | 15.5 % (16.1-16.7 if sealed, no overflow) |
| O2 after 2 cylinders, same | 12.7 % | 12.2 % | 11.4 % (13.0-13.9 sealed) |
| Recovery to 19.5 % after 1 cylinder at 4 / 2 / 1 ACH | 19 min | 37 min at 2 ACH | 74 min at 1 ACH |
| Recovery to 19.5 % after 2 cylinders at 4 / 2 / 1 ACH | 27 min | 54 min at 2 ACH | 108 min at 1 ACH |
| Time to 19.5 %, 86 L/min leak | 67 min (2 ACH) | 26 min (no exchange); 35 min (1 ACH) | 21 min (30 m3 enclosure) |
| Time to 19.5 %, 200 L/min leak | 21.5 min (4 ACH) | 11 min (no exchange); 12.5 (1 ACH) | 9 min (30 m3) |
| Time to 19.5 %, broken 1/4 in. line at 2,200 psig | 39 s (10 m of 0.152 in. line, Fanno-limited) | 10-23 s | 7 s (0.180 in. ID, short) |
| Minimum O2 for a full cylinder emptied at 86 L/min | 20.1 % (4 ACH) | 18.4 % (1 ACH); 19.4 % (2 ACH) | 16.0 % (no exchange) |
| Minimum O2 for a full cylinder at 200 L/min | 19.2 % (4 ACH) | 17.3 % (1 ACH) | 16.0 % |

Headline findings:
- One cylinder dropped into the enclosure puts it at about 16 % O2 (below 19.5 %) in every case with no exchange; two
  cylinders put it near 12 % (acute-hypoxia range; impairment within minutes, loss of consciousness quickly below ~10 %).
  Modest exchange (1-4 ACH) does not prevent this for a fast release. It only shortens the recovery.
- A slow leak is held above 19.5 % only if fresh air exceeds **2.2 ACH for 86 L/min** and **5.2 ACH for 200 L/min**
  (steady state). At 1 ACH both leaks end below 19.5 %.
- The 1/4 in. line break takes the enclosure below 19.5 % in 10-40 s and empties the cylinder in 1-5 min. No alarm
  response time matters at that speed; only a source that cannot reach the room helps.

## Assumptions, sources, bounds

1. **Cylinder contents.** "Size 300" high-pressure cylinder, about 300 ft3 (8.5 m3) at 70 F, 1 atm, 2,200-2,640 psig.
   Vendors differ (Airgas/Linde/Matheson range about 280-336 ft3); I bounded with 7.9-9.5 m3. Not verified in a
   catalog. Mass 13.9 kg (density 1.634 kg/m3 at 70 F). CGA volume convention: 70 F, 1 atm (CGA P-6 / vendor
   catalogs).
2. **Pressure correction.** Altitude factor 1.18 is exact physics (ISA, P = 101.3(1-2.2558e-5 h)^5.2559 kPa). It means
   the same "300 ft3" displaces 18 % more room air here than at sea level.
3. **Mixing model.** Release into an enclosure with strip doors: gas leaves as a mixture at the rate argon enters
   (X = 0.2095 exp(-Vg/Ve)). The sealed case (X = 0.2095 Ve/(Ve+Vg)) is the bound if nothing escapes (pressure
   would rise, so it is not physical for a strip-door enclosure, but it bounds dilution). Real mixing is incomplete,
   see 5.
4. **Fresh-air exchange.** Modeled as perfect mixing, Q = ACH x Ve, with the mixture leaving. The dehumidifier loop
   (337-391 CFM = 9.5-11 m3/min = about 15-18 recirculation ACH) mixes the enclosure fast (minutes) but adds no
   fresh air. Its mixing helps the well-mixed assumption but also spreads the argon to breathing height. The
   enclosure's true fresh-air ACH is unknown; I used 0-4 as asked. Strip-door infiltration from a room with its own
   supply could be 0.5-several ACH, so the unknown is large.
5. **Stratification (argon/air = 1.38).** If argon settled as pure gas, 1 cylinder gives a layer 0.65-0.81 m deep
   (ceiling 2.4-3.0 m), 2 cylinders 1.3-1.6 m; O2 is near 0 % inside that layer. A person standing has the face above the
   1 cylinder layer but a seated or kneeling person (head 1.1-1.3 m) is in the 2 cylinder layer, and someone who
   falls is in either. A mixture at 19.5 % O2 is only 1.03 times air density, and 16 % is 1.10 times, so after a few
   minutes of mixing (the dehumidifier loop) the mixed result above holds; the pooled picture applies in the first
   minutes of a fast release and in a still, unrecirculated room. Strip doors reaching the floor would also drain a
   pool as a gravity current, which makes the pooled bound conservative for the enclosure but moves the argon into
   the rest of the room and low spaces (pits, sumps). I did not model that; it needs room geometry.
6. **Choked flow.** Mass flow = Cd A P0 sqrt(g/(R T)) (2/(g+1))^((g+1)/(2(g-1))), g = 1.667, R = 208.1 J/kg/K; Cd 0.8
   for an orifice, Fanno friction (Darcy f = 0.015, L = 0.3-10 m) for a line. Tube IDs: 0.152 in. (0.25 x 0.049 wall)
   and 0.180 in. (0.25 x 0.035 wall). Initial flow 110-590 g/s (4-22 m3/min STP). Real-gas (Z about 0.97-1.0 for Ar
   at 150 bar), valve restrictions in the cylinder valve and regulator inlet, and a partly-open break would all reduce it;
   a full-bore break near the cylinder is the worst case. Blowdown is isothermal-ideal, so times are approximate
   (adiabatic cooling would lengthen them by about 10-20 %). The conclusion (under a minute to tens of seconds) is
   insensitive to these.
7. **Alarm guidance.**
   - OSHA 29 CFR 1910.134(b) defines oxygen-deficient as below 19.5 % by volume; 1910.146 (permit spaces) uses
     19.5 % as the lower limit and 23.5 % as the upper. 1910.134 has an altitude table (Table II) for supplied-air
     requirements above 3,000 ft; I recall values but did not verify them, so check the table. Physiologic point:
     19.5 % here is pO2 16.7 kPa, equal to 16.5 % at sea level, so 19.5 % at Provo is a lower, not higher, protection
     than at sea level; and fresh air here is only 17.9 kPa. A volume-based alarm at 19.5 % leaves just 1.45 points
     (7 %) of margin from ambient.
   - Compressed Gas Association guidance (CGA P-18/G-5.x, SB-2 oxygen-deficient atmospheres) uses 19.5 % as the
     lower boundary, commonly with a pre-alarm; I could not verify clause numbers. ASHRAE 15 / IIAR refrigerant
     rules use ODL (oxygen deprivation limit, 18 % in ASHRAE 15 for machinery rooms) and ASHRAE Standard 34 gives
     argon no toxicity classification (A1 for refrigerants; argon is R-740). 18 % is the commonly cited level at
     which impairment begins; 16 % impairs judgment; 12-14 % is dangerous. Treat clause numbers as unverified.
   - Common lab practice (cryogen and inert-gas labs): warning at 20.0-20.4 %, evacuate at 19.5 %, sometimes a
     second at 18 %. Many university EHS programs use 19.5 % evacuate only.
   - Macurco OX-6 (recalled, unverified): electrochemical O2 sensor, 0-25 % range, factory low alarm 19.5 % and high
     alarm 23.5 % (with a relay); response time reported in the range of tens of seconds to 1 min to 90 %; accuracy
     about +/-0.5 % (a typical figure) and 2-3 year sensor life. Check the OX-6 datasheet for the default and
     adjustable range, and that the sensor is calibrated for Provo's pressure (an electrochemical sensor reads
     partial pressure, so a sea-level calibration would read about 17.9 % in fresh air at Provo unless the unit is
     calibrated or pressure-compensated). **This one matters:** a 85.7 kPa site is not the standard condition.

   Recommended set points: **warning 20.0 %** (about 0.9 points under fresh air; above sensor drift of +/-0.5 and
   fresh-air drift) and **evacuate 19.5 %**, with an optional **second 18.0 %** if the unit allows. If the unit is
   fixed at 19.5 %, the 86 L/min leak gives about 26 min and the 200 L/min leak 11 min; with a 20.0 % warning you gain
   about 8 min and 3 min. Put two sensors: one at 1.0-1.2 m (breathing height seated/kneeling) and one at floor level
   (0.3 m) given the argon, since argon pools; an alarm at 1.5 m only sees the mixed layer. Add a visible beacon
   and horn outside the enclosure door.
8. **Question 4, mitigations ranked by effect on the numbers:**
   1. **Cylinder location outside the enclosure (outside the room, in a ventilated cabinet or hall, with a rigid
      line through the wall).** It removes the 8.5 m3 inventory from the occupied volume; the line holds about
      0.2 L (15 m). A failure then releases to a place with no occupants. This beats every other measure and is the
      only one that works for the 1/4 in. break. Second cylinder in the room: **not acceptable** with these numbers (12 %
      O2, no alarm helps); acceptable only outside or in a vented gas cabinet.
   2. **Flow limiting.** A **downstream** orifice sized for 86 L/min at 50 psig (d = 1.7 mm) passes about 34x more
      (about 2,900 L/min) if the regulator fails to full pressure, so it does little. An **upstream** orifice at the
      cylinder must be sized for the lowest cylinder pressure you want to use: for 86 L/min down to 200 psig,
      d = 0.93 mm, passing 890 L/min at full pressure, so a regulator or line failure fills to 19.5 % in 2.5 min (initial rate),
      versus 10-25 s for an open 1/4 in. line. It still exceeds the 2.2 ACH-limit. Sizing to 86 L/min exactly at 500 psig
      (d = 0.6 mm) gives 370 L/min and 6 min but strands 23 % of the gas. To really cap flow near 200 L/min
      you need d = 0.44 mm, which cannot supply 86 L/min below about 1,000 psig. An excess-flow valve (or a
      restricted-flow-orifice CGA fitting, standard for toxic gases) on the cylinder valve is the standard way to
      trip on a line break. Orifices help on slow leaks like an open flow meter only if sized far below it, and an open
      86 L/min flow meter is the *normal* flow, so no orifice stops it; the monitor and interlock do.
   3. **Exhaust interlock.** The machine exhaust goes to building exhaust, which only helps if its flow is sized to
      the room and runs at all times. Compare ACH: the leak at 86 L/min needs 2.2 ACH of fresh air (about 1,350 L/min,
      or 48 CFM) to stay above 19.5 %; 200 L/min needs 5.2 ACH (about 3,200 L/min, 113 CFM). An interlock tied to
      the OX-6 that shuts a solenoid valve on the cylinder (fail-closed) and starts exhaust is cheap and effective for
      the 86-200 L/min cases (it limits the release to the alarm delay: 20-60 s x 86 L/min is under 90 L, trivial).
      It does nothing for a line break upstream of the valve unless the valve is at the cylinder.
   4. **Monitor.** Necessary but not sufficient. Gives 10-25 min warning for 86-200 L/min leaks, none for a break.

## Thresholds where the answer changes a decision

- **Buy the monitor:** yes at any cost in $650-1,300; with a 1,300 ft3 enclosure and no known ACH, the 86 L/min case
  alone reaches 19.5 % in about 26 min. Decision changes only if fresh air to the enclosure is above 2.2 ACH
  measured (then 86 L/min is not a hazard, but 200 L/min still is).
- **Second cylinder in the room:** acceptable only if both cylinders are below the contents x 1.18 / 0.0718 = enclosure
  volume threshold: a cylinder is safe in the enclosure only if its released volume (at Provo) is under
  Ve ln(0.2095/0.195) = 2.65 m3 (2.25 m3 STP, 80 ft3). A size-300 is 3.8 times that. Needs an enclosure above
  about 140 m3 per cylinder (not mixed) to stay above 19.5 % with one cylinder, 280 m3 for two.
- **Orifice:** worthwhile only upstream, below roughly 0.9 mm for 200 psig minimum usable pressure; it changes the
  line-break time from seconds to minutes, which only matters if the alarm and evacuation can use those minutes.

## What I could not pin down

Cylinder contents (catalog), enclosure ACH, enclosure height and strip-door leakage, OX-6 datasheet values,
exact OSHA Table II and CGA clause numbers, and whether the regulator/flow meter would limit the failed-regulator flow
(modeled only the line break). All are bounded above; none moves a conclusion except the ACH, which matters for
the slow-leak cases only.
