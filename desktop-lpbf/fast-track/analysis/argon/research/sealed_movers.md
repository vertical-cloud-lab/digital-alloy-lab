# Sealed gas movers for FT-1 argon recirculation (side-channel blowers excluded)

> Curated from the step 1 search for issue 426. Rows cited here (S01, D01, B01, E01, ...) are in [`../blowers.csv`](../blowers.csv) with the prefix `SM-` (S13 is `SM-S13`). The raw notes files it names were working files and are not in the repo; the per-scope write-ups are [`diaphragm_bellows.md`](diaphragm_bellows.md) and [`ejectors.md`](ejectors.md). The quote requests were drafted, not sent: see [`../quote-requests.md`](../quote-requests.md).

Read 2026-12-12, 22:59-23:15 UTC. Every number below is in `sealed_movers.csv` with its URL, read time and a verbatim snippet. The CSV has 38 rows:

- S01-S17: sealed, fuel-cell, canned and ordinary BLDC blowers;
- D01-D09: diaphragm pumps;
- B01-B04: metal-bellows pumps;
- E01-E08: ejectors and air amplifiers.

Raw notes are in `sealed_movers_notes.txt`, `parts/db_notes.txt` and `parts/ejectors_notes.txt`. The per-scope write-ups, which are longer and include extra quote texts (KNF, Fox, Anver), are in `parts/diaphragm_bellows.md` and `parts/ejectors.md`.

Anything marked "estimate" is my arithmetic, not a vendor figure.

**Limits on what was read:**
- The session's shared WebSearch budget ran out at about 23:07 UTC. After that, only URLs already in hand were opened.
- These sites returned errors, so their numbers appear only as "not verified":
  - 403 Forbidden: DirectIndustry/MedicalExpo, EagleBurgmann, RS Online, manuals.plus, idealvac, gasworld, eBay.
  - 429 Too Many Requests: optimaldist.
  - Bot walls: manualshive, h2-international.
  - Expired certificate: vaccon.com.
- No used prices were found.

## Bottom line

| # | Mover | Flow / lift (vendor data) | Published leak rate | Gas temp | Supply / power | Price / lead |
|---|---|---|---|---|---|---|
| 1 | **Senior Aerospace Metal Bellows MB-602** (B01) | 170 L/min free flow at 60 Hz; max 275 kPaG. Positive displacement, so close to free flow at +3-8 kPa (estimate) | He 1e-8 Pa·m³/s = **1e-7 mbar·L/s** (IBS, the Japanese distributor) | 0-80 °C suction | Stock: 115/230 V, 1/2 HP, 6.6 A max. 12/24/28 V brushless and variable-speed motors are offered | quote only |
| 2 | **24 V BLDC blower in a sealed stainless can**: Micronel U65HN-024KS-6 (S13) plus a VACOM KF Sub-D feedthrough (S16) | Air: 9.5 kPa at shut-off, 435 L/min free flow. In argon, about 1.38x the pressure at the same speed | The blower has none; the can and its feedthrough set the leak rate (catalog <1e-9 for the feedthrough). Testable to ≤1e-6 (estimate) | 50 °C ambient limit | 24 V, 40-90 W | Blower $325 (broker SMBOM) or $617.50 (broker Greelly, 1 in stock, 5-7 business days). Can not priced |
| 3 | **Air Squared P13H032A-BLDC-SH** semi-hermetic scroll, canned motor (S03) | 95 lpmv max; 0.35 bar max | **1.0e-7 Torr·L/s (1.3e-7 mbar·L/s)** | 135 °C | 24 V BLDC, liquid-cooled; power not stated | quote only; no distributors |
| 4 | **Busch MINK MH 0018 A** dry claw, TÜV-certified H2 recirculation blower (S01) | 18 m³/h max at 6000 min⁻¹ (480-6000 min⁻¹), so 6-7.2 m³/h near 2000-2400 min⁻¹ (estimate); ≤0.4 bar | **<10 Ncm³/h** (EU 79/2009) ≈ 2.8e-3 mbar·L/s, H2 | -30 to +85 °C (H2) | Supply voltage not verified; 0.5 kW max | quote only |
| 5 | 2 × KNF N 838.1.2 KN.29DC-B (D01); or 1 × KNF N 0150.3 SP.13 E (D03) | 2 × 60 L/min; or 150 L/min | Not published (He test optional, detects ≥1e-6); or 6e-6 mbar·L/s | 40 °C | 24 V BLDC, 2 × 101 W; or 115 V, 1.5 kW, 41-64 kg | quote only |

**Recommendation.** The MB-602 is the only off-the-shelf unit with a published helium leak rate that makes 100-120 L/min in one box.

The canned Micronel (or the Aspina 10 kPa blower, S14) is the cheapest and fastest route at 24 V and under 100 W. Its tightness is ours to build and test, not a vendor rating. A $63 WS7040 turbo kit (S15) can prove the can before buying anything better.

Air Squared and Busch are the hermetic-by-design options, both quote-only. Air Squared is the tighter of the two (1.3e-7); Busch has the right flow class.

**Ejectors (E01-E08) cannot get make-up down to a few L/min.**
- The best published multi-stage curves (Piab Si32-3, Anver MSP025) give an argon entrainment ratio of about 2.2-2.9 at 3-8 kPa.
- Make-up argon would therefore be **26-38 std L/min** for 100-120 L/min, or 11-13 for the small bed.
- That cuts use by roughly 55-75 % (about 4-7 std m³ per build against ~15 today), not by ~95 %.

## Points that apply to every mover

1. **Leak budget (estimate).** O₂ (ppm) ≈ 0.209 × air in-leak ÷ make-up flow × 10⁶.
   - With 3 std L/min of make-up, 100 ppm allows about 1.4 std mL/min of air in total (≈2.4e-2 mbar·L/s). 500 ppm allows about 0.12 mbar·L/s.
   - Vendor ratings are helium at about 1 bar differential. The mover's suction sits only a few kPa below the room, so a part rated ≤1e-3 uses a few percent of the budget at most.
   - Permeation through elastomer O-rings, diaphragms and plastic tube, and outgassing from powder and walls, are separate O₂/H₂O sources.
2. **The return leg runs below room pressure.**
   - The chamber is only +0.5-1.5 kPa, and 3-8 kPa of loss sits upstream of the mover (collector, cyclone, HEPA, cooler). That leg can therefore run up to about 2-7 kPa below room, whatever the mover.
   - Air gets in there, so it needs metal or KF/VCR joints and a leak test.
   - Alternatively, place the mover so less of the pressure drop is on its suction side.
3. **Argon versus vendor air data.**
   - Centrifugal blowers, at fixed speed: pressure rise and shaft power scale with density, so ×1.38 (fan laws). The same pressure rise needs about 0.85× the speed.
   - Positive-displacement machines (bellows, diaphragm, scroll, claw): volume flow is about unchanged, with less slip than in air or H2.
   - Ejectors: ER(Ar) ≈ 0.95 × ER(air) (`parts/ejectors.md`).
4. **Heat (estimate).** 110 L/min of argon is 3.0 g/s, and cp = 5/2·R/M = 0.52 J/g·K, so the gas takes 1.6 W/K.
   - Every 10 W put into the gas raises it about 6 K.
   - The gas work at 8 kPa is about 15 W.
   - A 40-60 W blower whose losses end up in the gas (a canned motor does this) adds 25-38 K. In the loop as drawn the cooler sits before the blower, so the nozzle gas will be warmer than the cooler outlet. Add an after-cooler or use a finned or water-jacketed can.

## 1. Sealed BLDC blowers, fuel-cell recirculation blowers, canned and magnetically coupled blowers (S01-S17)

**Fuel-cell anode (H2) recirculation blowers** are the one commercial class built hermetic with a published leak spec. Most are automotive parts for 30-150 kW stacks. Two come close to our size:

- **Busch MINK MH 0018 A**
  - TÜV-certified leak rate below 10 Ncm³/h, about 2.8e-3 mbar·L/s for H2.
  - 18 m³/h at 6000 min⁻¹, down to 480 min⁻¹, 0.5 kW max, 6.5 kg.
  - Dry compression chamber, but there is 0.1 L of gearbox oil. Ask how the oil is isolated from the gas.
- **Air Squared's semi-hermetic scrolls**
  - P13H032A-BLDC-SH: figures as in row 3 of the table above.
  - P16H034C-BLDC-SH: 100 lpm of H2 at a 0.25 bar rise, with the motor inside the pressure envelope; 2.2 kg. It is a 2011 project, so ask whether it is still offered.

Both are positive displacement, so a 3-8 kPa lift barely changes their flow.

**Too big, or the wrong supply:**
- Busch MH 0040 A: 40 m³/h, 1.0 kW, 24 VDC, magnetic coupling. Its 1200 min⁻¹ floor already gives about 8 m³/h.
- Rheinmetall HRB 1800/2500: 850 V, 1.8-2.5 kW.
- Ogura TX Roots: dual shaft seals, no leak rating.
- Celeroton gas-bearing turbo compressors: no rotating seals, and Celeroton markets argon recirculation for additive manufacturing. But its smallest argon unit, the CT-1052-Ar, moves 35 g/s at a pressure ratio of 1.48 and 1.2 kW. We need about 3 g/s at 1.03-1.08.
- EagleBurgmann MagBlower and AERZEN HM canned Roots blowers: industrial scale.

**Not sealed:**
- Premix "gas" blowers. ebm-papst's own instructions say they are "not tightly sealed, e.g. at the shaft opening"; AMETEK Nautilair combustion blowers are the same class.
- AMETEK Windjammer and Domel.
- The Micronel and Aspina medical blowers. Micronel lists "Maximum leak flow rate N/A".

**Not found:**
- An off-the-shelf canned-motor gas-laser blower.
- Sealed blowers from Gardner Denver Thomas, Sensata or Pierburg (now Rheinmetall).
- AMETEK Rotron's "hermetically sealed / Lo-Leak" fuel-cell options: the catalog page was blocked, and these are probably regenerative.

**Can an ordinary 24 V BLDC blower run inside a sealed can? Yes. This is design reasoning, not a vendor claim.**
- **Make the can the blower's inlet plenum.** Loop gas enters the can, the blower draws from it, and the outlet leaves through a sealed bulkhead fitting. Any leakage through the blower's plastic housing then just recirculates argon inside the can.
- **Pass only the motor wires through the wall,** using a VACOM KF40 Sub-D 9-pin (5 A, 500 V) or a KF50 15-pin feedthrough if Hall and NTC lines go through too. The catalog states <1e-9 mbar·L/s. Keep the driver outside.
- **The can's own KF/ISO-K or O-ring lid seals set the leak rate.** Helium-test or pressure-decay-test them to ≤1e-6 mbar·L/s (estimate).
- **Things to watch:**
  - The motor heat above.
  - Argon cools the motor worse than air. Derate, watch the motor's NTC, and note the Micronel housing limit of 70 °C.
  - Outgassing from PC, PEEK, varnish and grease: purge, or bake gently.
  - Electrical breakdown is not a concern: 24 V is far below any breakdown voltage in argon, so a brushless motor is fine.

**Blowers with published data near 110 L/min at 3-8 kPa:**
- **Micronel U65HN-024KS-6**
  - Shut-off 95 hPa at 60,000 rpm and 40 W; free air 435 L/min at 54,000 rpm and 90 W.
  - 12-26.4 V; ambient -20 to 50 °C; L10 20,000 h at 25 °C; 240 g.
  - The curve is a chart only. My reading is about 80-90 hPa at 110 L/min in air, so about 110-125 hPa in argon at full speed. 3-8 kPa therefore needs only part speed (estimate).
- **ASPINA 10 kPa blower**
  - Rated 200 L/min at 10 kPa (air) at 60,000 r/min; 24 V or 36 V; ambient 0-50 °C.
  - Quote only.
- **Wonsmart WS7040-24-V200**, in the BIQU/BIGTREETECH Universal Turbo Kit with driver, $63.11 at 3DJake, 3 in stock.
  - 6.5-6.6 kPa maximum static pressure and 23-25 m³/h maximum flow, in air.
  - About 9 kPa static in argon (estimate), so it is marginal at 8 kPa.
  - No temperature or life rating. Use it as a test article.

## 2. Diaphragm pumps (D01-D09)

Only KNF publishes gas-tightness:
- N 0150/N 0150.3 at **6e-6 mbar·L/s** for the .12/.13 EPDM builds and 1e-5 for PTFE; 6e-3 for the standard .9.
- N 630 at 5e-5.

The N 0150.3 gives 150 L/min (AP/SP; 120 for ST) at 0.5 bar g max. But it draws 1.5 kW at 115 V, weighs 41-64 kg and has a 40 °C media limit: a vacuum pump, oversized for a 3-8 kPa lift.

The power and voltage match is **two KNF N 838.1.2 KN.29DC-B**:
- 12-60 L/min each, speed set by 0.1-5 V or PWM, 0.5 bar max.
- 24 V brushless, 101 W and 4.2 A max each.
- 40 °C media limit.
- No published leak rate. KNF offers He testing that detects ≥1e-6.
- Price is behind a registration wall.

**Rejected:**
- Thomas 2750/2688 are WOB-L piston pumps with a crankcase open to room air.
- Thomas 927CA18 (35 L/min), Dia-Vac R-series (27-38 SLPM), Boxer, Parker, Schwarzer and Gast are all far below 100 L/min and have no leak rating. The Boxer, Parker and Gast figures come from search text only.

Diaphragm (and bellows) flow pulses. A ~5 L buffer before the nozzle gives about 50× ripple reduction (estimate, `parts/diaphragm_bellows.md`).

## 3. Metal-bellows pumps (B01-B04)

Senior Aerospace Metal Bellows pumps have welded AM-350 bellows and no shaft seal in the gas path, with static Teflon or Viton gaskets. IBS lists a helium leak rate of 1e-8 Pa·m³/s, which is 1e-7 mbar·L/s. Senior says every pump is pressure tested, with mass-spectrometer certification available.

- **MB-602**: 170 L/min at 60 Hz, 1/2 HP, 6.6 A at 115 V, 0-80 °C suction, 30 lb.
- **MB-601**: 140 L/min, 3/4 HP, 48 lb. Available with double containment.
- **MB-302**: 85 L/min. Suits the 43-47 L/min bed.
- MB-21 to MB-158: 40 L/min or less.

The flow at +3-8 kPa is only in image curves. Actual power should be well under nameplate, since the gas work is about 16 W (estimate). A 24 V brushless, variable-speed build is listed on Senior's design data sheet.

No prices or lead times are public.

## 4. Ejectors and air amplifiers (E01-E08), with the cylinder argon as motive gas

The ejector replaces the blower. Its suction draws from the cooler outlet, and its discharge (motive plus entrained) feeds the nozzle. With the chamber near atmospheric, the 3-8 kPa loop lift equals the "vacuum level" in vendor tables.

**Data used (air):**
- **Piab COAX Si32-3, at 0.6 MPa**, P6040 metric datasheet: 1.75 Nl/s motive. Draws 6.0 Nl/s at 0 kPa, 3.5 at 10 kPa and 2.6 at 20 kPa. ER is 3.43, 2.00 and 1.49.
  - The US datasheet mislabels the 10 kPa column as 2 inHg.
  - Rated -10 to 80 °C.
- **Anver MSP025, at 87 psi**: 95 L/min motive. Draws 300 L/min at 0, 210 at 3 inHg (10.2 kPa) and 141 at 6 inHg. ER is 3.16, 2.21 and 1.48.
- **SMC ZH (single-stage)**: ER ≤1.0, rejected.

**Entrainment estimate.** Interpolating linearly gives air ER of 3.0/2.7/2.3 at 3/5/8 kPa for the Si32-3, and 2.9/2.7/2.4 for the MSP025. The argon correction is about 0.95×: choked nozzle mass ∝ Γ(γ)·√M, and entrained volume ∝ 1/√ρ. Make-up is 1/(1+ER) of the nozzle flow:

| Case | Make-up argon (best two units) |
|---|---|
| 100-120 L/min at 3 kPa | 26-32 std L/min |
| 100-120 L/min at 5 kPa | 28-34 std L/min |
| 100-120 L/min at 8 kPa | 30-38 std L/min |
| 43-47 L/min at 1.5-3 kPa | 11-13 std L/min |

A 1-D ejector model (argon motive at 6-15 bar g) bounds the make-up near 19-34 L/min at 3-8 kPa. So a purpose-built low-lift ejector (Fox Venturi, quote only, stock units ship in 2-3 business days) will not change the picture much.

**Air amplifiers** (Nex Flow, EXAIR $132 for the 120020) publish ratios only at free discharge. Nex Flow says the ratio "will go down dramatically if an Air Amplifier is ducted", and EXAIR says outlet pressure is "well below 1 PSIG". Both are unsuitable for 12-32 inH₂O. EXAIR Line Vac 6058 ($366): its motive flow alone exceeds the loop flow.

No ejector publishes a leak rate. They have no shaft seal, only static seals, and the exhaust must be ported rather than silenced.

## Unknowns

- Every price and lead time except:
  - the Micronel broker listings ($325 / $617.50);
  - the WS7040 kit ($63.11, ships in about 6 days);
  - EXAIR list prices;
  - Fox's stock-unit shipping time.
- Busch MH 0018 A: supply voltage, low-speed performance, gearbox isolation. The leaflet and manual downloads were not reachable.
- Air Squared: power, and whether a 100-120 lpmv argon build or the P16H034C still exists.
- MB-602 flow and current at +3-8 kPa, and the price of a DC brushless build.
- KNF N 838.1.2 leak rate.
- Numeric Micronel and Aspina curves.
- A real leak test of a canned blower.
- Whether any mover tolerates the 40-60 °C inlet. KNF and Micronel/Aspina are limited to 40-50 °C, so keep the cooler upstream. Senior allows 80 °C, Busch 85 °C and Air Squared 135 °C.

## Quote requests (ready to send; fill in the bracketed fields)

**1. Senior Aerospace Metal Bellows.** Route: https://www.metalbellows.com/contact/. Their Pump/Compressor Design Data Sheet is Form 03.09.

> Subject: Quote request: MB-602 (or MB-601) for closed-loop argon recirculation
>
> Hello. We are a university lab building a small laser powder-bed fusion machine and want to recirculate its argon in a sealed loop. Please quote:
> (a) a standard MB-602, 115 V 60 Hz;
> (b) an MB-602 with a 24 V DC brushless, variable-speed motor (your design data sheet lists 12/24/28 V brushed or brushless DC).
>
> Duty:
> - argon, 100-120 SLPM (and 43-47 SLPM for a smaller bed) at a 3-8 kPa (30-80 mbar) pressure rise;
> - suction about -7 to +1 kPa gauge; gas up to 60 °C; continuous runs of 8-24 h.
>
> Please include:
> - flow and motor current at those points;
> - your helium leak-rate certification (we need 1e-6 mbar·L/s or better) and its price;
> - port options (VCR or tube);
> - price and lead time for quantity 1, and whether refurbished units exist;
> - whether you would recommend the double-containment MB-601 instead.
>
> Thank you, [name], [institution], [email]

**2. Air Squared.** Route: the Application Assistant or Contact Us page on https://airsquared.com. Air Squared sells only through its sales representatives.

> Subject: Quote request: semi-hermetic scroll recirculator for argon, 100-120 L/min at 3-8 kPa
>
> Hello. We are a university lab building a small laser powder-bed fusion machine and want to recirculate its argon in a sealed loop. Your P13H032A-BLDC-SH (95 lpmv, 0.35 bar, 1.0e-7 Torr·L/s, 24 V BLDC) and P16H034C-BLDC-SH (100 lpm H2 at 0.25 bar) look close.
>
> Duty:
> - dry argon, 100-120 L/min (and 43-47 L/min for a smaller bed) at a 3-8 kPa pressure rise;
> - suction about -7 to +1 kPa gauge; gas 20-60 °C after a HEPA filter;
> - continuous runs of 8-24 h; 24 V DC preferred, under about 300 W.
>
> Please quote:
> (a) the unit, or two in parallel, that meets 100-120 L/min of argon at 8 kPa, with flow and power at 3 and 8 kPa;
> (b) the helium leak rate you certify, and the sealing configuration;
> (c) the motor-cooling requirement (air or liquid);
> (d) price and lead time for quantity 1 and 2, and whether a sample unit can be bought.
>
> Thank you, [name], [institution], [email]

**3. Busch Vacuum Solutions.** Route: "Get free quote" on https://www.buschvacuum.com/us/en/products/mink-mh-0018-a.html, or the vendor form on hyfindr.

> Subject: Quote request: MINK MH 0018 A for dry argon recirculation at 6-7 m³/h
>
> Hello. We would like to use a MINK MH 0018 A to recirculate dry argon (not hydrogen) in a sealed loop on a small laser powder-bed fusion machine.
>
> Duty:
> - 6-7.2 m³/h of argon (100-120 L/min), and 2.6-2.8 m³/h for a smaller bed, at a 3-8 kPa pressure rise;
> - suction about -7 to +1 kPa gauge; gas 20-60 °C; continuous runs of 8-24 h.
>
> Please tell us:
> (1) the supply voltage options and the speed-control interface;
> (2) the speed and power at those points with argon, and whether continuous operation at 500-2400 min⁻¹ is allowed;
> (3) the leak rate (we read <10 Ncm³/h per EU 79/2009), and how the gearbox oil is kept out of the gas;
> (4) price and lead time for quantity 1, and whether an evaluation unit is available.
>
> Thank you, [name], [institution], [email]
