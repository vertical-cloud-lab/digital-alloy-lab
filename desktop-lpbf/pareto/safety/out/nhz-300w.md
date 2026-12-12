# Laser and argon numbers at 300 W (`nhz.py`)

Inputs: IPG YLR-300-AC, 300 W CW at 1070 nm, M² 1.1, 5 mm affixed collimator, LINOS f = 254 mm. Method: PR 266's `safety_calcs.py` §1–3 and FT-1's `day0/lso_numbers.py`. Screening estimates; the LSO's evaluation and a burn test decide.


## A. Hazard numbers at 300 W (for the LSO)

| Quantity | Value | Basis |
|---|---|---|
| MPE, eye, t >= 10 s | 5.0 mW/cm² | Z136.1 via the NIU manual (PR 266) |
| MPE, skin, t >= 10 s | 1.0 W/cm² | same |
| Class 1 accessible emission limit (MPE x 7 mm pupil) | 1.92 mW | derived; IEC 60825-1:2014 gives 1.95 mW at 1070 nm |
| Focused spot (1/e² diameter), Rayleigh range | 76 µm, 3.9 mm | Gaussian, M² 1.1 |
| Peak irradiance at focus | 1.3e+07 W/cm² | same |
| NHZ, collimated 5 mm beam (head off) | 13.0 km | divergence 0.30 mrad full at 1/e²; 1/e² angle ÷ √2 = the 1/e angle Z136.1's formula takes (gate 1.6; 1.0-1.5 and day0/lso_numbers.py used 1/e², √2 short) |
| NHZ, direct beam through the f-theta, from the focus | 199 m | 19.7 mrad full angle at 1/e²; 1/e² angle ÷ √2 = the 1/e angle Z136.1's formula takes (gate 1.6; 1.0-1.5 and day0/lso_numbers.py used 1/e², √2 short) |
| NHZ, specular off a bare Al plate (R 0.9) | 188 m | from the focus, as above |
| NHZ, fiber end if the collimator came off | 28 m | 140 mrad full angle (taken as 1/e²); the YLR-300-AC's collimator is affixed, so this needs a broken fiber |
| NHZ, diffuse off powder (rho 0.5 / rho 1) | 0.98 / 1.38 m | Lambertian, normal viewing |
| Eyewear OD, direct 300 W / specular 270 W | >= 5.2 / >= 5.1 | OD = log10(H0/MPE), 7 mm pupil |
| Eyewear OD, alignment at 30 W (10 %) | >= 4.2 | same; IPG states no minimum stable power on the sheet read |
| Eyewear OD, alignment at 3 W (1 %) | >= 3.2 | same; IPG states no minimum stable power on the sheet read |
| Energy on a stationary spot before the beam stops: RTC /STOP via K3 and the laser gate | 0.3 J | P x t |
| Energy on a stationary spot before the beam stops: G9SE outputs open (15 ms) | 4.5 J | P x t |
| Energy on a stationary spot before the beam stops: laser removes diode power (IPG guide, 500 ms) | 150.0 J | P x t |

## B. What a stalled beam can reach in the box

| Quantity | Value | Basis |
|---|---|---|
| Reach from the lens axis toward the front (-y), powder plane, k 0.86 | 89 mm | chief ray through the Ø90 window's edge (offset 11 mm to -y), capped by the card's ±88.9 mm |
| Reach toward the front (-y) at the deck/floor, 52.7 mm lower, k 0.86 | 105 mm | same ray, continued |
| Reach from the lens axis toward the front (-y), powder plane, k 0.58 | 86 mm | chief ray through the Ø90 window's edge (offset 11 mm to -y), capped by the card's ±88.9 mm |
| Reach toward the front (-y) at the deck/floor, 52.7 mm lower, k 0.58 | 96 mm | same ray, continued |
| Deck's front edge / argon feed tube / box wall (y) | -77.5 / -88 / -150 mm | cad/README.md; P['box_in'] |
| Reading | the beam can reach past the deck's front edge, onto the feed tube and the 1.9 mm floor, unless the well block, nozzle or hopper shadow it | check with the CAD's beam-hit test over the card's full field |
| 304 stainless 1.9 mm (Saginaw box wall and floor), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.034 s; melts at cold absorptance | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 304 tube wall 0.9 mm (3/8 in. argon feed tube), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.016 s; melts at cold absorptance | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 6061 9.5 mm (FT-1's deck, MK-01), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.084 s; does not melt (steady state) | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| 6061 6.35 mm (beam-catch plate), 52.7 mm past focus (w 0.52 mm, 70605 W/cm²) | t_1D >= 0.056 s; does not melt (steady state) | PR 266 §2 screening: t_1D a lower bound, steady state at cold/hot absorptance |
| Lid underside, specular 0.9 x 300 W from a flat plate, 164 mm up (w 1.61 mm, 6609 W/cm²) | t_1D >= 0.37 s; melts at cold absorptance | the specular return goes back up through the window into the watched beam tube; the lid sees it only at the window's edge |
| Box walls, diffuse (rho 0.5) at 150 mm | 212 mW/cm² | harmless to steel; this is what a viewing window sees |

## B2. Beam-catch screening at the laser's power (gate 1.15, guard_screen; Edison task d071c346 in sources.md)

| Quantity | Value | Basis |
|---|---|---|
| 1/4 in. aluminum beam catch, 300 W, 52.7 mm past focus (71 kW/cm², P/d 0.29 kW/mm) | holds (to 1,278 W): plate +107 K, melt pool 0.36 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 1/4 in. aluminum beam catch, 400 W, 52.7 mm past focus (94 kW/cm², P/d 0.38 kW/mm) | holds (to 1,278 W): plate +143 K, melt pool 0.48 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 1/4 in. aluminum beam catch, 500 W, 52.7 mm past focus (118 kW/cm², P/d 0.48 kW/mm) | holds (to 1,278 W): plate +179 K, melt pool 0.60 mm | the gate's aluminum envelope (k 117 W/mK as 5083, solidus 477 °C as 7075; FT-1's 6061 bar holds to ~2.2 kW), hot absorptance 0.40; conduction mode (aluminum keyhole needs P/d of about 3-4 kW/mm, Guo et al. 2020) |
| 3 mm 304 stainless, 300 W | fails (to 141 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 4.8 mm 304 stainless, 300 W | fails (to 249 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 6 mm 304 stainless, 300 W | holds (to 328 W) | hot absorptance 0.60 (PR 266); cold-rolled 304 measures 0.37 and hot-rolled 0.56 (Bergström et al. 2007) |
| 3 mm mild steel, 300 W | holds (to 329 W) | hot absorptance 0.86: mild steel with mill scale or oxide (Bergström et al. 2007; cold-rolled 0.52) |
| 3 mm mild steel, 500 W | fails (to 329 W) | hot absorptance 0.86: mild steel with mill scale or oxide (Bergström et al. 2007; cold-rolled 0.52) |
| Steel keyhole threshold vs the stalled beam at 52.7 mm | 71 kW/cm² at 300 W, 118 kW/cm² at 500 W | about 100 kW/cm² for steels at 1 µm (Kleine 2010): a steel catch above ~425 W at this distance is outside the screening's conduction model |

## C. Window OD: the box and a bought enclosure

| Quantity | Value | Basis |
|---|---|---|
| Box camera port, sees the direct or specular beam, 0.17 m | OD >= 5.2 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Box camera port behind a baffle, diffuse only, 0.17 m | OD >= 1.8 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, direct beam, 0.3 m | OD >= 5.2 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, direct beam, 0.6 m | OD >= 4.9 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Bought enclosure window, diffuse only, 0.5 m | OD >= 0.9 | 7 mm aperture behind the window; Lambertian rho 1 for diffuse |
| Irradiance on a window in the direct beam at 0.17 m (box) | 6818 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |
| ... at 0.3 m (bought enclosure) | 2190 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |
| ... at 0.6 m (bought enclosure) | 548 W/cm² | peak, Gaussian; a polymer laser window rated for diffuse light burns through at this level, so it must not see the beam |

## D. A bought enclosure whose walls can see the beam (no window aperture in the way)

| Quantity | Value | Basis |
|---|---|---|
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 0.5 s; melts at cold absorptance | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.3 m (w 3.0 mm, 2190 W/cm²) | t_1D >= 1.1 s; melts at cold absorptance | PR 266 §2 screening |
| cold-rolled steel 1.2 mm (typical cabinet panel) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 2 s; melts at cold absorptance | PR 266 §2 screening |
| 304 stainless 1.9 mm (Saginaw box wall and floor) at 0.6 m (w 5.9 mm, 548 W/cm²) | t_1D >= 4.4 s; melts at cold absorptance | PR 266 §2 screening |
| Reading | a cabinet's sheet-steel walls hold a stationary 300 W beam for seconds at most by this screen, so a bought enclosure counts as a passive guard only with the maker's IEC 60825-4 rating at >= 300 W, or with the beam held inside an inner opaque chamber (as in the box) | estimate |

## D2. Rated panels and windows with the EN 12254 beam-size factor (gate 1.15, rating_irradiance_w_cm2; PR 419's method)

| Quantity | Value | Basis |
|---|---|---|
| Stalled 300 W beam at 0.17 m past the focus (1/e diameter 2.4 mm) | 19,562 W/cm² as a 1 mm equivalent (peak 6,818 W/cm², factor 2.9) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.3 m past the focus (1/e diameter 4.2 mm) | 12,586 W/cm² as a 1 mm equivalent (peak 2,190 W/cm², factor 5.7) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.5 m past the focus (1/e diameter 7.0 mm) | 8,464 W/cm² as a 1 mm equivalent (peak 789 W/cm², factor 10.7) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 0.86 m past the focus (1/e diameter 12.0 mm) | 5,555 W/cm² as a 1 mm equivalent (peak 267 W/cm², factor 20.8) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 1.16 m past the focus (1/e diameter 16.1 mm) | 4,023 W/cm² as a 1 mm equivalent (peak 147 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 1.63 m past the focus (1/e diameter 22.7 mm) | 2,038 W/cm² as a 1 mm equivalent (peak 74 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| Stalled 300 W beam at 2.14 m past the focus (1/e diameter 29.8 mm) | 1,182 W/cm² as a 1 mm equivalent (peak 43 W/cm², factor 27.5) | power over the 1/e area (the Gaussian's peak) x F(d) = d^1.2233, d held to 1-15 mm (Gappenach et al. 2015, via PR 419); an estimate for panels and windows |
| LSI hardwall sheet, 4,000 W/cm² for 100 s (1 mm test beam): holds a stalled 300 W beam from | 1.16 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| Lasermet Laser Castle panel, 17,000 W/cm² (170 MW/m²) for 100 s (tested on 4 mm², taken as 1 mm): holds a stalled 300 W beam from | 0.20 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| NoIR YAGW125 or Kentek ACR-A5151G window, 300 W/cm² for 100 s: holds a stalled 300 W beam from | 4.25 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| EN 12254 D AB6 curtain or panel, 2,500 W/cm² as PR 419 reads it: holds a stalled 300 W beam from | 1.47 m past the focus | the gate's LAS-13 and LAS-03 check (1.13); a rating tested with a wider beam would hold closer |
| LSI hardwall at 0.3 m: the test beam its rating would need | >= 2.55 mm (1/e) | solved with rating_irradiance_w_cm2(300, 0.3, d) = 4,000 W/cm²; day0/requests.md asks LSI |
| Sensitivity: if F(d) kept growing past 15 mm, the same barriers would hold a stalled 300 W beam from | LSI hardwall 4,000 W/cm² 1.31 m; D AB6 2,500 W/cm² (PR 419's reading) 2.40 m; window 300 W/cm² 36.85 m | not the gate's rule: the gate holds F at its 15 mm value, as PR 419 does. In 100 s heat spreads only a few mm in a plastic, so a wider beam plausibly adds little (our reading); nothing at 0.17-0.86 m changes, because the beam there is under 15 mm |

## E. Argon in CB 154 (well mixed, no fresh-air credit)

| Quantity | Value | Basis |
|---|---|---|
| CB 154, 9 ft ceiling (assumed) (206 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): size-80 cylinder, 2.3 m³ | 20.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): size-300 cylinder, 9.5 m³ | 20.0 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): two size-300 on one manifold, 19 m³ | 19.1 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): one build's purge vented in, 86 L/min x 4.1 h | 18.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed) (206 m³): 180 L liquid cylinder, ~143 m³ | 10.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): size-80 cylinder, 2.3 m³ | 20.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): size-300 cylinder, 9.5 m³ | 20.2 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): two size-300 on one manifold, 19 m³ | 19.5 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): one build's purge vented in, 86 L/min x 4.1 h | 19.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 12 ft ceiling (275 m³): 180 L liquid cylinder, ~143 m³ | 12.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): machine inventory, 24 L | 20.9 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): size-80 cylinder, 2.3 m³ | 19.7 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): size-300 cylinder, 9.5 m³ | 16.1 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): two size-300 on one manifold, 19 m³ | 12.5 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): one build's purge vented in, 86 L/min x 4.1 h | 11.8 % O₂ | 20.9 exp(-V_gas/V_space) |
| containment enclosure (~1,300 ft³) (37 m³): 180 L liquid cylinder, ~143 m³ | 0.4 % O₂ | 20.9 exp(-V_gas/V_space) |
| CB 154, 9 ft ceiling (assumed): time to 19.5 % with 86 L/min going into it | 2.8 h | no ventilation |
| CB 154, 12 ft ceiling: time to 19.5 % with 86 L/min going into it | 3.7 h | no ventilation |
| containment enclosure (~1,300 ft³): time to 19.5 % with 86 L/min going into it | 0.5 h | no ventilation |
