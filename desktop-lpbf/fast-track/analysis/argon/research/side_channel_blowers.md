# Side-channel (regenerative) blowers for the FT-1 argon loop

> Curated from the step 1 search for issue 426. Rows cited here (C1, B1, A1, ...) are in [`../blowers.csv`](../blowers.csv) with the prefix `SC-` (C1 is `SC-C1`). Every row has its URL, read time and a verbatim snippet. The quote requests at the end were drafted, not sent: see [`../quote-requests.md`](../quote-requests.md).

Read 2026-12-12, 22:59 to 23:17 UTC. Every number below is in `side_channel.csv` (38 rows: C = lead agent, B and A = two sub-agents), with its URL, read time and a verbatim snippet. The web-search budget for this session (shared by all agents) ran out at about 23:07 UTC. After that, only pages whose addresses were already known were fetched. These were blocked or rate-limited:

- Gardner Denver / Elmo Rietschle web pages (429)
- RS Components (403)
- Zoro (403)
- DirectIndustry (403)
- gasworld (403)
- Pedro Gil (429)
- Bison's data-sheet pages, which sit behind a lead form (not submitted)

Argon figures assume a side-channel blower makes 1.38x its air pressure at the same speed and flow. The loop's pressure drop scales the same way, so the operating flow at a given speed is the same as on air. I placed the design points on the air charts as follows:

- 100-120 L/min at 30-80 mbar argon = 6-7.2 m3/h at about 22-58 mbar air-equivalent
- 43-47 L/min at 15-30 mbar argon = 2.7 m3/h at about 11-22 mbar air-equivalent

## What exists

**Standard catalog blowers are not gas-tight.** The smallest standard units are often the right size: Fuji VFC084P, Gast R1102, Hitachi VB-001SG, Rotron DR068, FPZ SCL 06 and ESAM UNI JET 40, at about 75-250 W on 115/230 V. All of them seal the shaft with a lip or oil seal that has no leak rating. Some makers say outright that their units are not gas-tight:

- Elmo Rietschle's G-BH1N manual: "not air-tight"
- Airtech's 3BA manual: the seal "is not gas tight in most models"
- Hitachi: its "reduced air leakage" option "does not provide for complete air-tightness"

**"Sealed" and explosion-proof versions publish leak rates in cc/min, all too high:**

- Rotron EN: 5 cc/min (lip seal), about 8e-2 mbar·L/s
- Gast R3-R7 explosion-proof: <5 cc/min
- FPZ XP: <15 cm3/min, about 0.25 mbar·L/s

**Gas-tight or hermetic side-channel blowers exist in two forms:**

1. **Becker's gas-tight VARIAIR line.** It has a helium-tested leak rate of <1e-5 mbar·L/s "integral for the complete unit". Becker markets it for "recirculation in 3-D printers, CO2 laser systems" and glove boxes. Its smallest sizes, VASF 2.50/1 and 2.50/2, have an integrated 50-300 Hz inverter and come in a 100-115 V single-phase version. **This is the only product found that has both a published helium leak rate and the right size.**
2. **Magnetic-drive (seal-less) regenerative blowers:**
   - AMETEK Rotron MD 101, which says "Contact factory for leakage specifications"
   - EagleBurgmann MagBlower 128, which gives no figure. Its big sister, the model 120, states "<1x10-7 cc/s helium".
   - AMETEK Rotron SL Spiral "hermetically sealed models designed for glovebox use", with part numbers and curves behind a form
   - Airtech 3BA with a magnetic drive, quote only

Fuel-cell hydrogen recirculation side-channel blowers (Rheinmetall HRB 1800, Purem/Vairex HRB) are sealed but sold as automotive parts (850 V or unpublished specs).

## Best candidates

| Rank | Model | Flow/pressure vs. spec | Gas-tightness | Supply / power | Price, lead time |
|---|---|---|---|---|---|
| 1 | **Becker VASF 2.50/2-1.AC115** (gas-tight, two-stage) | 24 m3/h max, pressure ratio 1.51; data sheet +510 mbar max (standard twin). Both design points sit inside the 50-300 Hz envelope (chart read), so speed alone sets them, with no bypass. | <1e-5 mbar·L/s, helium, whole unit | 1~ 100-115 V ±10%, 50/60 Hz; 0.6 kW inverter rating; shaft power at the design point about 30-170 W (chart) | Quote only. Reference: the standard, non-gas-tight VASF 2.50/2-0.AC230 is listed new at EUR 1,428 net (Machineseeker). Lead time unknown. |
| 2 | **Becker VASF 2.50/1-1.AC115** (gas-tight, single-stage) | 47 m3/h max, 1.27; +270 mbar max. 100-120 L/min at 30-80 mbar argon is mid-envelope. The small bed is borderline: about 41-55 L/min at minimum speed (my estimate), so a throttle is needed. | <1e-5 mbar·L/s, helium | same; 0.6 kW inverter rating | Quote only; lead time unknown |
| 3 | **AMETEK Rotron MD 101 mag-drive**: MD101CB4 (115 V, 0.25 HP) or MD101AE23M (24 VDC, 0.5 HP) | Air at 60 Hz: about 25 IWG shutoff, about 24.5 IWG at 4 SCFM. That is about 33 inH2O on argon, so 12-32 inH2O needs a throttle or bypass (fixed speed). | "Hermetically designed seal-less blower"; leak rate on request | 115 V 1~, 2.2 A max; or 24 VDC (no curve published) | $10,435.90 (CB4) and $4,860.92 (AE23M) at Optimal Distribution. Not in stock; out-of-stock items "typically ship within 4-6 weeks". |
| 4 | **EagleBurgmann MagBlower 128** (single-stage, magnetic coupling) | Family up to 325 m3/h and 34.5 kPa on air; 750-5,000 rpm, so a VFD can turn it down | "Hermetically sealed", no figure for the 128 | 200 V 3~ 50 Hz, 0.55 kW; 100 kg; 80 °C design temperature | Quote only |

Becker is first because it is the only one whose leak rate (<1e-5, about 100x better than the 1e-3 goal) is published. It also runs on 120 V single phase, and its speed range covers both bed sizes without a bypass. Its limit is 45 °C for the gas ("Air/Inert gas temperature: 0-45°C" in the VASF 2.80 manual; the data sheet gives ≤45 °C ambient), so the gas cooler must stay upstream of it, as planned.

The MD 101 and MagBlower 128 are hermetic by design, but each needs a leak number and an argon curve from the maker. The MagBlower is heavy industrial hardware.

**What the leak rates mean for O2 (my arithmetic, not a vendor claim).** 1 mbar·L/s is about 59 sccm. With 3 L/min of make-up argon, each 1e-3 mbar·L/s of air inleak adds about 4 ppm O2. On that basis:

| Leak rate | Added O2 |
|---|---|
| Becker <1e-5 | <0.05 ppm |
| 1e-2 | about 40 ppm |
| Rotron EN / Gast XP <5 cc/min | about 350 ppm |
| FPZ XP 15 cm3/min | about 1,000 ppm |

These ratings are at test pressure. A seal that sees only tens of mbar leaks less, but O2 that permeates through elastomers does not scale with pressure. Keeping the whole blower casing above room pressure turns any leak outward.

## Still unknown

- **Becker:**
  - price and lead time of the gas-tight (-1) VASF units in the US
  - whether the gas-tight AC115 is stocked in the US (Becker Pumps' US page lists the VASF 2.50/1, 2.80/1 and 2.120/1 without saying gas-tight)
  - the speed-control input (analog or fieldbus)
  - the gas-inlet limit for the -1 version (the 45 °C figure is from the standard 2.80 manual)
  - elastomer materials
  - Only a 24 V DC version of the non-gas-tight VASF was found.
- **Rotron MD 101:** helium leak rate; curve for the 24 VDC MD101AE23M and its motor type.
- **Rotron SL hermetic glovebox models:** which part numbers they are (SL2P2S at $1,486.78 may be one, but the "S" suffix is not explained), their curves and their leak rate.
- **EagleBurgmann MagBlower 128:** leak rate, low-flow argon curve, price, and whether a 1~ or 24 V drive is possible.
- **Elmo Rietschle:** whether a special gas-tight G-BH1 exists (its pages returned 429).
- **Brushless 24 V regeneratives:** AMETEK's MiniSpiral SE (12 SCFM, 26 IWG for the 12 V HDC) has "O-Ring Sealed" and "PMS Sealed" variants ($3,055-3,935 at Optimal Distribution) with no leak figure. I found no other small brushless regenerative blower with a gas-tight rating, and no "Ultra" MiniSpiral page, before the search budget ran out.

## Quote requests (not sent)

**1. Becker Pumps Corp. (US).** Published routes: `insidesales@beckerpumps.com` (listed under "Pumps" on https://beckerpumps.com/contact/), or "Request a Quote" on https://beckerpumps.com/products/vasf-series-single-stage-regenerative-blowers/. Global: info@becker-international.com.

> Subject: Quote request: gas-tight VASF 2.50/2-1.AC115 and VASF 2.50/1-1.AC115 for argon recirculation
>
> We are building a closed argon recirculation loop for a small laser powder bed fusion machine and would like a quote for one (possibly two) gas-tight VARIAIR Speed Flow blowers: VASF 2.50/2-1.AC115 (preferred) and, for comparison, VASF 2.50/1-1.AC115.
>
> Duty: argon (1.38x the density of air), 100-120 L/min (6-7.2 m3/h) at a total pressure rise of 3-8 kPa, and also 43-47 L/min at 1.5-3 kPa. Continuous operation. Gas enters after a cyclone, HEPA filter and gas cooler at up to 40 °C (please state the maximum allowed gas inlet temperature for the -1 version). The loop runs about +5 to +15 mbar over the room. Supply is 120 V single phase. Our oxygen target is 100-500 ppm, so air inleak matters.
>
> Please confirm or provide:
> (1) the helium leak rate and test method for the gas-tight version (your pages state <1x10-5 mbar·l/s integral for the complete unit), and whether a test certificate ships with each unit;
> (2) performance curves on argon, or the speed (Hz) needed for the two duty points;
> (3) wetted and seal materials;
> (4) the speed-control input of the VARIAIR inverter (analog/digital);
> (5) price, US lead time and availability.
>
> Thank you, [name, role, lab and shipping address]

**2. AMETEK / Bison (Rotron).** Published route: the "start a project" form at https://www.bisonametek.com/contact-us/start-a-project, or the distributor locator.

> Subject: MD 101 magnetic-drive and SL hermetic (glovebox) regenerative blowers: leak rate and argon duty
>
> We need a hermetic regenerative blower to recirculate argon in a closed loop at 100-120 L/min (3.5-4.2 CFM) and a total pressure rise of 12-32 inH2O (3-8 kPa), and also 43-47 L/min at 6-12 inH2O. Gas is up to 40-60 °C, after a HEPA filter and cooler. Power is 115 V 1-phase or 24 VDC, under about 300 W. The O2 target is 100-500 ppm.
>
> Please send:
> (1) the helium leak rate of the MD 101 (MD101CB4 and MD101AE23M; the data sheet says "Contact factory for leakage specifications") and of your "hermetically sealed models designed for glovebox use" in the SL Spiral line, with the part numbers of those hermetic SL models;
> (2) curves for the MD101AE23M (24 VDC) and for the SL hermetic models, and whether the 24 VDC motor can be speed-controlled;
> (3) maximum inlet gas temperature;
> (4) price and lead time.

**3. EagleBurgmann (MagBlower).** Published route: info@eagleburgmann.com (on the data sheets).

> Subject: MagBlower model 128: helium leak rate and small-flow argon duty
>
> We are looking for a hermetic, magnetically coupled regenerative blower to recirculate argon at 100-120 L/min (6-7.2 m3/h) and 3-8 kPa total rise, and also 43-47 L/min at 1.5-3 kPa. Gas inlet is up to 40-60 °C, continuous duty, closed loop at about +10 mbar over the room. Please state:
> (1) the helium leak rate of the model 128 (the model 120 sheet lists <1x10-7 cc/s helium);
> (2) the smallest model 128 configuration and its curve or speed at this duty on argon;
> (3) the motor and drive options (we have 120 V 1-phase; a VFD is acceptable);
> (4) weight, price and lead time.
