# CTL (control and reliability): notes for the audit (issue 560)

Rows: 34 in `CTL.csv`. Nothing here ran on hardware; the checker reports 0 errors and 1 warning (CTL-14's cited line
holds the trip test, not the number).

## Inconsistencies

- **Scan card named as RTC5, RTC4 or RTC6 across the folder.** The card now bought is the RTC4 (parts.csv L5b).
  - `control/ftctl/config.py:263` `rtc_dir = C:\RTC5`, `:262` 20-bit K (`2^20 / (2 f theta)`); the RTC4 list script uses 16-bit,
    368.6 bits/mm (`process/rtc4_list.py:67`). Current: RTC4, 16-bit.
  - `control/README.md:151` and `:375`: "K3 pulls the RTC5's /STOP low". Current: the RTC4's.
  - `control/ftctl/interlock.py:9`: "LASERON (RTC5 gate)".
  - `desktop-lpbf/monitoring.md:29, 64, 217, 237`: RTC6 as master clock, and a PicoScope 4444 (`:217`, `:368`); control README `:646`
    and PR 510 use the RTC4 and the 4824A.
- **Scan recording.** `config.py:266` (`record_trace`, `set_trigger4`, 4 signals at 10 us a layer) is RTC5-only; the RTC4 has 2
  channels x 32,768 samples = 0.33 s (`rtc4_list.py:38`). `hw/rtc4.py` does not record.
- **Interlock model docstring.** `ftctl/interlock.py:16-17`: "12 contacts", "16 internal states x 65,536 inputs"; `control/README.md:410`:
  14 contacts, 2^14 states, 4 reachable states (`DEVICES` has 7 devices, so 14 contacts). Current: 14.
- **Laser gate and analog response.** `control/README.md:495` gives 20 us, up to 50 kHz; `:496` cites the 2007 YLR-SM sheet at only
  0-5 kHz for the YLR-500-SM. An IPG YLR-6000 manual lists switching 80-100 us and 5 kHz. Unresolved until PR 508 check 6 measures it.
- **Interlock response.** `control/README.md:378, 494` and `day0/safety-equipment.md:75` give 500 ms; IPG's guide gives <= 1000 ms with one
  discharge channel failed. No pass mark for the single-fault case.
- **Trace analyzer t90.** `config.py:35` 30 s "not in the Series 3000 sheet"; PR 508 reads < 10 s typical in the same sheet. The 90 s purge
  settle (`config.py:38`) is 3 x the 30 s.
- **Dwell band.** `config.py:103` +5 K; T3 FE rule +10 K on the cycle mean (`README.md:347`); PR 266 +3 K (`config.py:103` comment);
  `README.md:571-572` tabulates +5 and +3.
- **Plate-block conductance.** `config.py:97` 0.9 W/K (Ø40); FE Ø40 0.83 across the gap and 0.67 from the substrate top (`README.md:534`);
  T3 FE 2.0 (`config.py:133`). The README's dwell table (`:571-580`) uses 0.9 and 2.0 in separate rows; the T3 is first in the order.
- **Absorptivity.** `config.py:105` 0.45 (study 0.3-0.6) against PR 508's 0.199 for AlSi10Mg at 200 C.
- **Pause tolerance.** `reliability/README.md:95` (NASA MSFC: a 24 h pause kept tensile properties) against `:184` (Moser: 16 h lowered
  strength). The PR 510 timeout of 10 h is the conservative reading.
- **Fault count.** `custom-control/README.md:47` "26 faults"; PR 510 makes it 32.
- **RTC4 price.** parts.csv L5b $400 (read 2026-12-11) against $340 (read 2026-12-17, PR 556). PR 556's body says `now` $484.55; its README
  says $526.56 (option c).
- Not mine but seen: PR 509's list (circuit B wattage, CW-5200 sizing, 21 vs 25 degrees) was not re-checked.

## Open PRs

- **PR 556** (Pico 2 XY2-100 controller): gate drop 30 us on SYNC loss, host watchdog 250 ms, RP2350 watchdog 100 ms; RTC4 $340 kept as
  insurance, PC not bought now (`now` $484.55 in the body, $526.56 in its README), fallback RTC4 $740 + PC $415. Current: RTC4 + Windows PC
  in this checkout; the PR's path is not decided (decision Jan 12).
- **PR 555** (scan controller PCB): gate and watchdog timing simulations; diff too large to read here (300+ files). Unchecked.
- **PR 554** (custom PCBs): piston and hopper board only; nothing in the safety chain on a custom board.
- **PR 510** (ftctl features): Hold timeout 36,000 s, max 2 holds a layer, link wait 300 s; dew margin 2.0 K, stop 0.0 K, loop trips
  20.5 / 25.5 C; stroke warn 0.5 / stop 0.85; UPS shutdown 600 s; PicoScope 1 MS/s; faults 26 -> 32. Current: this checkout's `config.py`
  without them.
- **PR 508** (commissioning marks): gate <= 20 us and 90 % at 50 kHz, analog <= 100 us; thermostats open 70-80 C bench, SAFETY_OK drops
  before 80 C in place; t90 < 10 s; calorimeter uncertainty 10.4 % at 40 W (timed catch, 2 L/min); A = 0.199.

## Sources re-read

- SCANLAB hurrySCAN 25 (scanlab.de print-product/609): marking 0.8 m/s and positioning 5.0 m/s at f = 160 mm, tracking error 0.50 ms,
  step 0.90 / 3.20 ms, XY2-100 standard. Matches (scaled to f = 254.4 mm: 1.27 and 7.95 m/s).
- SCANLAB RTC4 manual Rev 1.3 e (manualslib 1581336, via fetch): 10 us list_nop, 10-bit write_da_x, ANALOG OUT 0-10 V; delay ranges and
  XY2-100 frame rate not in the extract.
- IPG YLR user manual (manualslib 1315720 p. 44): modulation pins 15/16 at 5-24 VDC; analog 1-10 V = 10-100 %; interlock single-fault
  <= 1000 ms. Rise-time column could not be read.
- Omron G9SE datasheet: 15 ms max ON-to-OFF; 100 ms OFF-to-ON.
- Sensata 67L075 (distributors): 75 C open, 50 C reset, NC, 0.5 A 48 VDC, 130 C max; the +/-5 C tolerance from one listing.
- Linde/EOS white paper and Chalmers M290 papers: 1,000 ppm O2 for AlSi10Mg; start at <= 1,000 ppm.
- Thorlabs PDA36A2 manual: bandwidth 260 kHz at 30 dB, 90 kHz at 40 dB.
- Moser et al. 2024 (10.1007/s40964-024-00641-w): interruptions 1, 4, 10, 16 h on AlSi10Mg; full results not read.
- Zaber X-LSM-E specs: 104 mm/s, 25 N, 200 CPR; no operating temperature given.

## Blocked

- IPG YLR-SM user guide (manualedistruzioni.it, 403 from the runner): modulation rise/fall and analog response, interlock Cat/PL line. The
  2015 EOS unit's own manual is not public.
- Sensata's 67L075 datasheet itself (tolerance).
- Zaber X-LSM150B-E03 and X-VSR20A-E01 operating temperature (Zaber manual page).
- SCANLAB RTC4 manual pages with set_laser_delays range and the XY2-100 rate (manualslib).

## Most consequential

1. **Beam-off time after an interlock opens (CTL-02).** The design says 500 ms; IPG says 1000 ms with one channel failed. Decision: what
   must carry the stop (K3 to the card, the gate). Flip: the single-fault case if the beam must stop in under 1 s.
2. **Does the Pico 2 controller lead (CTL-10).** Decides the Windows PC, the RTC4 card and 40-80 h of bench time. Flip: a bench time over
   ~2 weeks, or a gate drop slower than a parked beam tolerates.
3. **Interlock chain's proof and PL (CTL-11, CTL-12).** Daily test and a PL d claim with no calculation, the laser's loops unrated.
   Flip: IPG refusing to state the loops' category (two contactors, $300-700).
4. **hurrySCAN 25 marking speed 1.27 m/s (CTL-06).** The recipe runs at 98 % of it. Flip: any recipe above ~1.3 m/s.
5. **Spares purchases rest on estimated rates (CTL-28 to CTL-32).** The second laser ($1,300+), second head and card ($1,500-2,000) pay if
   their yearly need is above ~25 %; at the vendor's laser rate (0.02 a year) the laser spare does not.
6. **Thermostat 75 +/- 5 C (CTL-18) and software limits 60 / 65 C.** Flip: opening at 90 C.

## Cheap measurements

- Day 0: time each device's drop (the laser's diode supply after the lid opens, with one channel disconnected). Settles CTL-02.
- Day 0: gate and analog step responses with the DET10A2 (~$500, an option) or any fast photodiode: settles CTL-03/04 and the delays.
- Day 0: read the analyzer's t90 with a step from argon to span gas (PR 508 check 9). Settles CTL-15.
- Day 1: bench-open the four 67L075 on a hot plate (a type K probe, an hour). Settles CTL-18.
- Day 1: the plate-block decay test (README section 7, hours). Settles CTL-21 and CTL-22.
- Day 1: read the card's trace capacity and the XY2-100 frame rate with a $27 logic analyzer.

## Design facts

- Scan path: SCANLAB hurrySCAN 25 (used, listing 'rated to 1500 W'), f-theta f = 254 mm (LINOS F-Theta-Ronar), 0.35 rad angle, K16 368.6
  bits/mm; RTC4 PCIe used (parts.csv L5b), XY2-100 at 2 MHz clock, 20-bit frames, 100 kHz; list 4,000 commands; 10 us tick.
- Delays: laser on/off 250/500 us; mark 550, polygon 250, jump 700 (min 300 below 5 mm) us; jump speed 7,000 mm/s; mark 1,250 mm/s;
  starting power 255 W, hatch 0.10 mm, layer 30 um.
- Laser: IPG YLR-400-SM-EOS (2015), 400 W; gate 5-24 V CMOS; analog 1-10 V; RS-232 57,600 8N1; min set point 10 %; first tests 50 W.
- Chain: G9SE-201 (24 V), D4NS-2CF lid and beam tube, E-stop, key, 4 x 67L075 (75 C), CN708 limit 240 C opening K2, K1, K3, K4; 14 contacts.
- ftctl set points: O2 start 1,000 ppm, trip 1,500, hold timeout 600 s, purge timeout 3,600 s, trace settle 90 s, open lid at 19.5 % O2, heat
  below 10,000 ppm; plate set point 200 C, ready band 3 K for 60 s, heat timeout 2,700 s, dwell +5 K and 600 s, soft limit 225 C, box air
  hold 45 / resume 42 / fault 50 C, window warn 55 / fault 65, beam tube 60, vent below 60 C; loop options (not fitted): boost 100 / 70 ppm.
- Reliability: 250 working days, 20,000 simulated years, seed 448; FT-1 as designed 59 % (49-68), 103 days down; with changes 84 % (77-91),
  39 days; changes $9,500-24,000, spares $6,000-12,000 ($3,000-5,500 without second laser, head, card).
