# Magnesium alloys for LPBF: atomization, safety, printability, applications

Literature assessment for [issue #319](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/319),
2 December 2026. Sources:

- Four Edison Scientific `LITERATURE_HIGH` reports, one per topic, with full trajectories:
  [atomization](edison-trajectories/magnesium-lpbf/atomization.md),
  [safety](edison-trajectories/magnesium-lpbf/safety.md),
  [printability](edison-trajectories/magnesium-lpbf/printability.md),
  [applications](edison-trajectories/magnesium-lpbf/applications.md).
- A manual search ([notes](edison-trajectories/magnesium-lpbf/manual-lit-notes.md)). Paywalled
  Springer papers were read in a browser routed through a lab Raspberry Pi, so the publisher saw
  BYU's network. ScienceDirect answered with a CAPTCHA, so Elsevier papers were read from abstracts
  and records only.

The manual search corrected the Edison reports in six places (see [Corrections to the Edison reports](#corrections-to-the-edison-reports)).
Claims below cite a DOI or a page. "Edison" marks a claim taken from an Edison report without a
manual check.

## Bottom line

1. **It is feasible, and others have already done both halves with our kind of equipment.**
   AMAZEMET rePOWDERs have atomized at least four Mg alloys (ZX00, ZX50 ± Ag, AZ31, Mg-Li). An
   AconityMIDI, the model at Utah, has printed AZ91D to 99.56 % density. No paper reports the
   yield in the LPBF cut or the oxygen content of ultrasonically atomized Mg powder. Those are the
   numbers we would have to measure first.
2. **The hazard is a step up from Al.** Fine Mg dust can reach class St 3 (K_St up to
   ~510 bar·m/s, P_max up to 17.5 bar), and a 6 µm Mg powder ignited at < 2 mJ, which is within
   the range of a static spark. Water releases hydrogen from Mg, and Mg reacts with N₂ and CO₂, so
   neither gas is inert toward it. Freshly atomized Mg can be pyrophoric. Both machines now run Al,
   so each needs a Mg-specific hazard review, argon-only inerting, wet or passivated dust handling,
   Class D agents, and an Al/Mg changeover plan before the first Mg melt or print (section 2).
3. **WE43 is the most printable alloy and AZ91D the most practical rare-earth-free one.** WE43
   reaches > 99 % density in several groups (up to 99.9 %) and rarely cracks. AZ91D reaches 99.4–99.7 % but smokes
   heavily, and gas flow then decides the result. ZK60 and other Zn-rich alloys hot-crack.
4. **The data-driven niche is open.** We found one Bayesian-optimization study (AZ31,
   multi-objective, about 200 builds) and one XGBoost study (pure Mg). Neither we nor Edison found a
   CALPHAD-based alloy design for Mg LPBF, an Mg printability map, or a published yield/oxygen map
   for ultrasonic atomization of Mg.
5. **The critical-minerals framing cuts both ways.** Mg is itself a U.S. critical mineral. The
   U.S. has made no primary Mg since 2022, and China made ~86 % of the world's primary Mg in 2025.
   So Mg does not *reduce* critical-mineral demand the way the lab's Al work does. Three framings
   still fit: rare-earth-free alloys that replace WE43 (≈ 7 wt.% Y + Nd), turning secondary Mg
   (scrap, the only current U.S. source) into powder, and domestic Mg supply.
6. **Applications pull is mostly biomedical, and printed Mg is pre-clinical.** Conventionally made
   Mg screws and scaffolds are approved, including an FDA De Novo for a rare-earth-free Mg-Zn-Ca
   (ZX00-type) screw. No additively manufactured Mg device is approved, and no LPBF Mg part has
   flown.

## 1. Atomization

### What has been done on rePOWDER-type machines

| Alloy | Melting and delivery | Sonotrode | Atmosphere | Result | Source |
|---|---|---|---|---|---|
| ZX00, ZX50, ZX50 + 1 Ag (cast rods) | Graphite crucible (400 cm³), 150 K/min to **750 °C**, 2 min hold; differential-pressure pour through a **1.2 mm** orifice | Plate, 40 kHz | Evacuated, then Ar with **O₂ < 40 ppm** | "Highly spherical"; most particles < 100 µm; collected under inert gas, sieved. No yield or oxygen reported. | Dobkowska, Zielińska et al. (Warsaw UT with AMAZEMET), conference abstract, [10.17222/mit.2024.1316](https://doi.org/10.17222/mit.2024.1316) |
| AZ31 (rods) | Graphite crucible, **950 °C**, bottom pour | Refractory plate, 40 kHz, 75 % amplitude | Ar overpressure, O₂ < 50 ppm | No PSD, yield or oxygen reported; powder used for pulse-plasma sintering, not LPBF | Dobkowska et al. 2024, [10.3390/ma17071602](https://doi.org/10.3390/ma17071602) (Edison) |
| Mg-7.5Li-3Al-Zn | Induction | **Ti-6Al-4V**, 40 kHz | Ar | Spherical, 29–200 µm, mean ≈ 70 µm, no Li loss detected; sieved < 100 µm and printed by LPBF (3.51 vol.% porosity) | Dobkowska et al. 2022, [10.1016/j.jma.2022.06.003](https://doi.org/10.1016/j.jma.2022.06.003) (Edison) |
| Ag-modified Mg (Zn-bearing) | Induction, Ar-overpressure pour at **≈ 950 °C** | 100 mm blade, 60 kHz | Ar | PSD called "suitable for LPBF" (no numbers). Zn evaporated and redeposited as sub-µm particles; particles bonded. Authors suggest a larger nozzle so they can pour cooler. | AMAZEMET-led paper, 2025, [10.2497/jjspm.15e-sis13-03](https://doi.org/10.2497/jjspm.15e-sis13-03) (Edison) |
| AZ61 (wire), different machine | TIG arc melting wire onto a 35 kHz platform (ATO Lab) | Platform | Ar 20–25 L/min, O₂ < 200 ppm | **0.22 g/h**; 28–92 µm; **7.5 wt.% MgO** by XRD. The arc kept re-oxidizing the wire. | Jaroš et al. 2023, [10.1007/s12206-023-2301-9](https://doi.org/10.1007/s12206-023-2301-9) (read via the Pi) |

The lab's induction module with bottom pour is the configuration that worked. The arc/TIG route did
not.

### Mg-specific physics

- **Vapor pressure.** Mg reaches 1 kPa at 698 °C, 10 kPa at 859 °C and 100 kPa at 1088 °C (CRC
  Handbook, vapor pressure of the metallic elements). That is roughly 2 kPa at the 750 °C pour above
  and 28 kPa at 950 °C. Zn boils at 907 °C, which is why the 950 °C runs lost Zn. Al's vapor pressure
  at these temperatures is negligible, so this is new for the lab.
- **Keep the pour cool and the nozzle wide enough.** The ZX runs used 750 °C with a 1.2 mm orifice.
  The 950 °C runs lost Zn, and the authors proposed a larger nozzle to pour cooler. The induction
  module reaches ~1300 °C, above Mg's boiling point.
  - *Our inference:* set a hard temperature limit in the controller (about 800 °C).
  - *Our inference:* evacuate and purge before heating, as the ZX runs did, and never pull vacuum on
    liquid Mg.
- **Particle size should carry over from Al.** Lang's capillary-wave relation is
  d ≈ 0.34 (8πσ / ρf²)^(1/3). With σ ≈ 0.56 N/m and ρ ≈ 1590 kg/m³ for liquid Mg it gives ≈ 60 µm
  at 40 kHz and ≈ 46 µm at 60 kHz. Liquid Al (σ ≈ 0.87 N/m, ρ ≈ 2375 kg/m³) gives 61 and 47 µm.
  Mg and Al have nearly the same σ/ρ, so the lab's Al size distributions are a fair prior for Mg.
- **Crucible and sonotrode.** Graphite has worked for Mg on the rePOWDER at 750–950 °C. Low-carbon
  steel is the foundry standard up to ~850 °C, but it adds Fe, and Fe sharply raises Mg corrosion.
  Avoid Ni-bearing alloys, since Mg leaches Ni. BN or MgO suit biomedical alloys
  (Czerwinski 2014, [10.5772/59181](https://doi.org/10.5772/59181), Edison). The Ti-6Al-4V sonotrode
  that comes with the induction module has run Mg-Li. No erosion or contamination data exist for
  Mg on Ti-6Al-4V.
- **Atmosphere.** Argon only, with O₂ < 40–50 ppm as in the runs above. Nitrogen forms Mg₃N₂ and is
  not inert. Foundry cover gases (SF₆, HFC-134a, fluoroketones) protect the melt surface, but SF₆ is
  an extreme greenhouse gas and the fluorinated substitutes can release HF. No atomization study has
  tested them (Hort et al. 2015, [10.4028/www.scientific.net/msf.828-829.78](https://doi.org/10.4028/www.scientific.net/msf.828-829.78), Edison).
- **After atomization.** Air grows a ~12 nm native MgO film overnight (Steinmetz 2011,
  [10.31274/etd-180810-3181](https://doi.org/10.31274/etd-180810-3181), Edison). Controlled
  passivation trades handling safety against melting: thicker oxide made porosity worse in AZ91D
  LPBF (Haas et al. 2025). Gas-atomized Mg below 44 µm (D50 ≈ 21 µm) was not free-flowing
  (Tandon & Madan 2014, [10.1007/978-3-319-48231-6_7](https://doi.org/10.1007/978-3-319-48231-6_7),
  read via the Pi). Powder reuse data are nearly absent; one WE43 series ran 18 reuse cycles with
  porosity rising from 0.43 to 0.61 % (Hrushko et al. 2026,
  [10.3390/jmmp10110510](https://doi.org/10.3390/jmmp10110510), Edison).

### Gaps the lab could fill

None of the rePOWDER Mg papers reports yield in a 20–63 µm cut, powder oxygen or nitrogen, internal
porosity, or composition loss versus pour temperature. A small designed study would be new data,
and it matches the lab's ultrasonic-atomization TMS abstract: pour temperature, nozzle diameter,
amplitude and frequency in; yield, PSD, O and N, and Zn/Mg loss out.

## 2. Safety

The Edison [safety report](edison-trajectories/magnesium-lpbf/safety.md) has a 40-item control
table (A1–J6) with go and no-go criteria for each item. This section condenses it, together with the
manual search, into what changes from the lab's Al practice and what must be in place first.

### Hazard numbers

Explosibility data are specific to the powder and the test, so they are not design constants. The
spread below is why the actual powder and its fines should be tested.

| Property | Mg | Al-based and Ti AM powders, for comparison | Sources |
|---|---|---|---|
| K_St (bar·m/s), P_max (bar) | **53** for a 20–60 µm sample (St 1); **98–510** as size falls from 125 to 1 µm, with P_max 7–14; one dataset gives **508** and **17.5** (St 3) | AlSi10Mg AM powder 151 and 6.1 (St 1); Ti-6Al-4V AM powder 30 and 1.4; fine Al (5–15 µm) 220 (St 2) | Benson 2012 (Edison); Mittal 2014, [10.1016/j.jlp.2013.11.001](https://doi.org/10.1016/j.jlp.2013.11.001) (abstract); Taveau et al. 2019, [10.3303/CET1977002](https://doi.org/10.3303/CET1977002); Sun et al. 2023, [10.3390/pr11102943](https://doi.org/10.3390/pr11102943) (Edison) |
| Minimum ignition energy (mJ) | **< 2** at 6 µm; 4 at 0–20 µm; 20 at 75 µm; 242 at 149–177 µm | AlSi10Mg and Ti-6Al-4V AM powders 80 | Nam et al. 2022, [10.3390/safety8010011](https://doi.org/10.3390/safety8010011); Benson 2012; Sun et al. 2023 (all Edison) |
| LPBF filter fines | Fines that collect in filters can have MIE < 3 mJ and K_St 2–3× that of the bulk powder | Same effect | Scotton et al. 2026 (Edison) |
| Limiting O₂ concentration (vol.%) | **4.0** in Ar, **6.8** in N₂, **5.5** in CO₂ (≈ 47 µm powder, 20 L vessel) | Al ≈ 10 in N₂ | Li et al. 2009, [10.1016/j.jhazmat.2009.04.121](https://doi.org/10.1016/j.jhazmat.2009.04.121) (full text read by Edison) |
| Dust-cloud ignition temperature (°C) | ≈ 513 (0–20 µm) to 625 (149–177 µm) | Al 420 (6 µm) to 610–650 | Nam et al. 2022; Benson 2012 (Edison) |

Argon is the right gas for Mg because it does not react with it, not because it is a better diluent.
Mg burned in Ar at a *lower* O₂ level (4.0 %) than in N₂ (6.8 %). LPBF chambers already run at
< 0.1 % O₂; the Mg LPBF study at TU Graz stayed below 700 ppm (Haas et al. 2025).

### Where Mg differs from the lab's Al practice

| Topic | Mg | What changes |
|---|---|---|
| Inert gas | N₂ forms Mg₃N₂ exothermically, and Mg₃N₂ releases ammonia with water. Hot Mg reduces CO₂, and in tests CO₂ made Mg dust explosions *stronger* at high dust loads (Li et al. 2009; Nam et al. 2022, Edison). | Argon everywhere: chamber, sieve, transfer and waste. The AconitySIEVE can be inerted with N₂, so set it to Ar. |
| Water | Mg releases H₂ from water and moisture. Water, foam and CO₂ must not be used on a Mg fire. | Class D agent verified for Mg, and signs at each machine. Wet separators must vent H₂, including when the fan is off (Scotton et al. 2026, Edison). *Our inference:* check that a leak from the induction coil's cooling water cannot reach the melt. |
| Fresh powder | Unpassivated fine Mg heated by ~400 °C within moments of meeting air (Steinmetz 2011, [10.31274/etd-180810-3181](https://doi.org/10.31274/etd-180810-3181), Edison). | Collect, sample and sieve under Ar, then passivate with a slow, controlled O₂ bleed before the powder sees air. The ZX runs collected and sieved under inert gas. |
| Vapor and condensate | Mg evaporates from the melt (≈ 2 kPa at 750 °C), and vapor that builds up above a melt can explode on contact with air (Czerwinski 2008, Edison). LPBF condensate is nanoscale, judging from Ti-6Al-4V (Waddell 2023, Edison). | *Our inference:* treat every cold surface in the rePOWDER chamber, the vacuum path and the LPBF filter as carrying reactive Mg fines. Cool under Ar before opening, and clean out with the Mg method. |
| Cover gas | Fluorinated cover gases (SF₆, HFC-134a, Novec 612) protect open foundry melts. The substitutes make more HF than SF₆, and SF₆'s GWP is ~23,900 (Tranell et al. 2004, IMA–SINTEF report, Edison). | The published rePOWDER Mg runs used argon alone in a sealed, evacuated and backfilled chamber. Stay with that. A fluorinated gas would need HF and CO monitoring and an EHS review. |
| Health | Pure MgO fume caused no lung inflammation in 6 volunteers, unlike ZnO (Kuschner et al. 1997, [10.1289/ehp.971051234](https://doi.org/10.1289/ehp.971051234), Edison). ACGIH TLV for MgO: 10 mg/m³ inhalable. OSHA PEL for MgO fume: 15 mg/m³. | *Our inference:* Zn-bearing alloys (AZ91, ZK60, ZX) give off ZnO fume, the classic cause of metal-fume fever, so they are the larger exposure concern. Burning Mg also emits intense UV, so do not look at it. |
| Transport | **UN1418**, Division 4.3 (dangerous when wet) with subsidiary 4.2 (self-heating). | Moving powder from BYU to Utah is a hazmat shipment. Commercial powder can be shipped straight to Utah. |
| Alloys | TU Graz dropped Mg-Li as too hazardous (Haas et al. 2025), although a rePOWDER has atomized it (Dobkowska et al. 2022). | Leave Li-bearing alloys out of the first campaigns. |

### Controls used in practice

TU Graz ran an FMEA of about 40 failure modes for Mg LPBF on an SLM 280 HL and found powder
ignitability the largest risk (Haas et al. 2025, read via the Pi). Their controls:

- a written checklist for every Mg job;
- ESD-safe equipment and tools;
- a second O₂ and moisture sensor, independent of the machine's, logging the build chamber;
- powder handling under inert gas with the door closed;
- a build-volume insert (Ø90 mm printable) to cut the loose-powder inventory;
- a wet vacuum with 6–8 % cooling lubricant in the water bath and the waste container to
  passivate Mg dust. This is their recipe, not a validated standard.

### Codes

- **NFPA 484** (combustible metals) covers Mg powder and has an additive-manufacturing chapter
  (2022 edition).
- **NFPA 652** (dust hazard analysis), **654**, **68** (venting) and **69** (prevention) frame the
  analysis. NFPA is folding the dust standards into **NFPA 660**, so the AHJ decides which edition
  applies (Edison).
- The **International Fire Code** and **NFPA 1** require industrial AM machines to be listed to
  **UL 2011**, which draws in NFPA 484 (UL Solutions, read directly).
- **ISO/ASTM 52931** and **52938-1** cover AM safety in general and say nothing specific to Mg.

### Go/no-go before the first Mg melt on the rePOWDER (BYU)

- [ ] BYU EHS and the fire marshal approve a Mg dust hazard analysis and a process FMEA. The Al
      review does not cover Mg.
- [ ] AMAZEMET approves the Mg configuration in writing: crucible (graphite has worked), nozzle,
      sonotrode, gas, temperature limit, and the vacuum and filter path.
- [ ] A hard temperature limit in the controller well below Mg's 1090 °C boiling point. The
      published runs used 750–950 °C; *we suggest* ~800 °C.
- [ ] Evacuate and backfill with Ar while cold, and reach O₂ < 40–50 ppm before heating, as in the
      published runs. *Our inference:* never pull vacuum on liquid Mg, because that drives
      evaporation and deposits Mg in the vacuum line and pump.
- [ ] Powder collected under Ar, with a written passivation step before it meets air.
- [ ] Class D agent verified for Mg at the machine; "no water, foam or CO₂" signs; the fire
      department told about Mg.
- [ ] Equipment, containers and people bonded and grounded; conductive tools; a vacuum rated for
      combustible metals. No brooms, shop vacuums or compressed air.
- [ ] Dedicated Mg crucibles, sieves, containers and waste stream, with disposal arranged before
      any Mg waste exists.
- [ ] Flame-resistant clothing and a face shield. Two people for the first melts.
- [ ] Staged start: cold Ar check, empty hot run, small Mg melt without atomizing, then one small
      batch. Stop at any unexplained O₂, pressure, temperature or smoke reading.
- [ ] Explosibility tests (MIE, K_St, LOC) on the lab's own powder and fines once a batch exists.
      Until then, design for the worst case in the table above.

### Go/no-go before the first Mg print on the MIDI (Utah)

- [ ] Taylor Sparks's group, Utah EHS and Aconity agree in writing. Ask Aconity for its AZ91D data
      sheet and Mg configuration.
- [ ] Argon only, for the chamber, sieve and transfer.
- [ ] An independent O₂ and moisture sensor in the chamber.
- [ ] A filter rated for Mg (a wet separator or a continuously inerted dry filter), plus a written
      procedure for filter changes. Never open a Mg-loaded cartridge in air.
- [ ] Gas flow strong enough to clear the smoke. This is also a safety item, because condensate
      builds up in the chamber.
- [ ] Reduced build volume, if one exists for the MIDI.
- [ ] Depowdering under inert gas with the door closed, and a passivating wet vacuum.
- [ ] Hazmat transport for the powder (UN1418).
- [ ] An Al/Mg changeover procedure in both directions (below).

### Cross-contamination with the Al campaigns

- **Safety.** Mixed Al and Mg fines in a shared filter, sieve or vacuum react like the worse
  component and complicate passivation. Clean the chamber, recoater, sieve, filter and vacuum fully
  at each changeover, inspect, and keep Mg-only tools.
- **Chemistry.** Many Al alloys contain Mg (AlSi10Mg has ~0.3 %), so traces of Mg in Al powder are
  minor for them, though not for Mg-free alloys. In the other direction, small amounts of Fe, Ni and
  Cu sharply raise Mg corrosion rates. That matters most for biomedical alloys. Do not reuse
  crucibles or tools that have touched steel or Ni alloys in a melt.

### Gaps in the evidence

- No Mg LPBF fire or explosion is documented in the open literature. That shows little about risk,
  because near misses are rarely published. AM powder incidents with Ti and Al are on record: an
  operator was badly burned in a Massachusetts AM lab in 2013 (Sun et al. 2023, Edison).
- No explosibility data exist for Mg LPBF condensate or ultrasonically atomized Mg fines.

## 3. Printability

### Benchmarks

| Alloy | Best density | Parameters | Machine | Tensile (YS / UTS / elongation) | Source |
|---|---|---|---|---|---|
| WE43 | > 99 % | **200 W, 1100 mm/s, 0.13 mm hatch, 30 µm**; window 100–250 W at 32–37 J/mm³, both as stated in the abstract (P/(v·h·t) for these settings gives ≈ 47 J/mm³, so check the paper's definition) | SLM 125 HL | As-built 215 / 251 MPa / 2.6 %; T6 219 / 251 MPa / 4.3 % | Hyer et al. 2020, [10.1016/j.addma.2020.101123](https://doi.org/10.1016/j.addma.2020.101123) |
| WE43 | 99.9 % | 20 µm layers, 40 °C plate; DoE over 20–100 W, 100–1500 mm/s | SLM 125HL | n/a | Julmi et al. 2021, [10.3390/ma14040887](https://doi.org/10.3390/ma14040887) |
| WE43 | > 99.5 % with **0.23 wt.% Mg loss** (vs ~2 wt.% earlier) | Chosen with a Langmuir vaporization model | n/a | n/a | Attarzadeh & Asadi 2022, [10.1016/j.jma.2022.02.011](https://doi.org/10.1016/j.jma.2022.02.011) |
| AZ91D | **99.74 %** | 78.9–142.5 J/mm³ (best at 128.2); AZ91 build plate at 150 °C, first layer exposed 3× | SLM 280 HL, smaller build volume, CFD-designed gas nozzles | n/a | Haas et al. 2025, [10.1007/s00501-025-01559-8](https://doi.org/10.1007/s00501-025-01559-8) |
| AZ91D | 99.4 % | 180 W, 612.5 mm/s, 0.133 mm hatch, 50 µm, 135 °C plate | SLM 280HL with an extra fume pump | 181 / 305 MPa / 5.2 % | Nopová et al. 2023, [10.3390/app13031377](https://doi.org/10.3390/app13031377) |
| AZ91D | 95.21–99.56 % (µCT) | 16 power/speed sets; HIP (490 °C, 3 h) helped little | **AconityMIDI** | n/a | Grüger et al. 2025, [10.21741/9781644903599-22](https://doi.org/10.21741/9781644903599-22) (abstract and search-index text; PDF blocked) |
| AZ61 | 99.4 % | 150 W, 400 mm/s (Edison) | n/a | As-built 233 / 287 MPa / 3.1 %; HIP 126 / 274 MPa / 8.2 % | Wu et al. 2025 Table 3, [10.1088/2631-7990/ad967e](https://doi.org/10.1088/2631-7990/ad967e) |
| AZ31B | ≈ 99.5 % (Edison) | 200 W, 333 mm/s, 0.09 mm, 40 µm (Edison) | ReaLizer SLM50 in the BO work | As-built 183 / 212 MPa / 7.9 % | Wu et al. 2025 Table 3; Pawlak 2025 |
| ZK60 | 94–97 % | n/a | n/a | As-built 137 / 246 MPa / 15.5 % | Wu et al. 2025; hot cracking noted by Haas et al. 2025 and Wu et al. 2025 |
| Mg-11Gd-2Zn-0.4Zr (GZ112K) | n/a | n/a | n/a | As-built 332 / 351 MPa / 8.6 %; T6 343 / 371 MPa / 4.0 % | Wu et al. 2025 Table 3 |
| Mg-15Gd-1Zn-Zr (GZ151K) | ≈ 98 % (Edison) | n/a | n/a | As-built 345 / 368 MPa / 3.0 %; T5 410 / 428 MPa / 3.4 %. Cold cracks ~4 mm up the build. | Wu et al. 2025 Table 3 |
| Pure Mg | 89.3–99.975 % | Laser power, speed and layer thickness varied | n/a | n/a | Šket et al. 2025, [10.3390/app15158592](https://doi.org/10.3390/app15158592) |

### Why the window is narrow

- **Vaporization.** Mg boils at ~1090 °C. A Langmuir estimate puts its evaporation rate 10⁴–10¹⁰×
  that of Al at melt-pool temperatures. AZ91D has lost > 3 wt.% Mg in one study (Wu et al. 2025).
  Relative density must be computed against the post-build composition, or the Archimedes result
  is biased (Attarzadeh & Asadi 2022).
- **Smoke is a machine problem.** In both SLM 280 HL studies the condensate clouded the laser
  window. One added a stronger pump. The other first paused ~70 % of each exposure to clear smoke,
  then designed inlet nozzles by CFD, which cut layer time 40 % and porosity from 2.91 to 0.93 %
  (Haas et al. 2025). On any machine, gas-flow speed and direction are first-order variables for Mg.
- **Oxide films and pores.** Oxide-lined pores formed below ~100 J/mm³ and with thick powder oxide
  (Haas et al. 2025). Lack-of-fusion and keyhole porosity sit close together in parameter space
  (Wu et al. 2025).
- **Cracking.** Zn-rich alloys (ZK60, Mg-Zn-Zr) hot-crack. WE43 rarely does, which is attributed to
  RE/Zr-assisted nucleation. High-RE alloys can cold-crack as stress builds with height
  (Wu et al. 2025; printability report).
- **Build plates.** AZ91D did not bond to Al plates, even at 100 °C. AZ91 plates at 150 °C with a
  triple-exposed first layer worked (Haas et al. 2025).

### On the Utah Aconity MIDI

The MIDI has a Ø170 × 200 mm build space, two 400 W lasers, induction platform preheat to 1200 °C,
and an AconitySIEVE that can be inerted with Ar 4.6 or N₂ down to ~500 ppm O₂
([Utah facility page](https://aerospace.research.utah.edu/?p=67)). For Mg:

- It has been done on this model: BTU Cottbus printed AZ91D on an AconityMIDI (Grüger et al. 2025).
  Aconity3D also has an AZ91D data sheet (2020), cited by Haas et al. 2025. Ask Aconity for it and
  for their Mg configuration.
- Sieve with **argon, not N₂**.
- The Mg studies cut loose-powder inventory with a reduced build volume (Haas: Ø90 mm printable).
  Ask whether a reduced build cylinder exists for the MIDI.
- Preheat and dual lasers allow the stress-management strategies the high-RE alloys needed.
- The machine is a collaborator's, and Mg means cross-contamination and filter-handling changes on
  an Al machine. Running Mg there needs agreement from Taylor Sparks's group and Utah EHS first.

### First alloy

- **WE43** (commercial Elektron MAP+43 or Carpenter Additive powder): most printable, published
  windows to copy, and its Y₂O₃-rich surface film lowers flammability (Li et al. 2021, via the
  printability report). Drawback: ~4 wt.% Y + ~3 wt.% Nd/RE, the opposite of a critical-mineral
  story.
- **AZ91D**: rare-earth-free, has an Aconity data sheet and an AconityMIDI precedent, and reaches
  > 99 % density, but smokes the most. Commercial powder exists (Almamet, Dome Metals).
- **ZX-type Mg-Zn-Ca** (the FDA-cleared RemeOs alloy family): already atomized on a rePOWDER, but
  printability is unproven. Low-Zn compositions should crack less than ZK60, but that is untested.
  This is the natural target for an in-house atomize-then-print campaign.

### Data-driven work so far

- Pawlak, Tian & Matusik (Wrocław UST and MIT CSAIL), 2025 preprint, AZ31B on a ReaLizer SLM50:
  18 Latin-hypercube builds, then 10 batches of 20 chosen by qNEHVI, objectives density, build rate
  and hardness. They had a Pareto front by the 4th batch.
- A follow-up compared initialization strategies (DGEMO and TSEMO in AutoOED, 180 samples). Per
  Edison it found that multi-objective BO mostly refined a well-designed initial set in a discrete,
  machine-limited space (Pawlak 2025, [10.3390/app152412968](https://doi.org/10.3390/app152412968)).
- Šket et al. 2025 fit XGBoost to pure-Mg density (R² = 0.835 on test data).

Open problems that suit the lab's BOFN approach:

1. Composition and process co-optimized together.
2. A vaporization-aware intermediate node (Mg/Zn loss), predicted from Langmuir or Scheil-plus-vapor
   models and measured by ICP.
3. Powder oxygen as a node linking atomization to printing.
4. Rare-earth content as an explicit objective.

## 4. Applications

### Biomedical

- **Approved Mg devices, all conventionally made:**
  - Syntellix MAGNEZIX CS compression screw (WE43-type), CE mark 2013.
  - Biotronik Magmaris coronary scaffold, CE mark 2016 (Edison).
  - U&I K-MET Mg-Ca-Zn screws in Korea (Edison).
  - Bioretec **RemeOs**: FDA De Novo **DEN220030**, 29 March 2023, Mg-0.55Zn-0.45Ca. FDA's first
    bioresorbable metal implant, and rare-earth-free.
- **Printed Mg is pre-clinical.** LPBF WE43 lattices reach cancellous-bone stiffness (0.2–0.8 GPa)
  but corrode at ~2–3 mm/yr in vitro. Plasma electrolytic oxidation brings that to ~0.1 mm/yr
  (Li et al. 2021, [10.1016/j.msec.2020.111623](https://doi.org/10.1016/j.msec.2020.111623), Edison).
- No approved additively manufactured Mg device was found. One company announced a first clinical
  case of a printed Mg implant for late 2025; we found no confirmation.

### Aerospace, defense, automotive

- **No LPBF Mg part has flown or been qualified** (applications report). Demonstrators are
  brackets, lattice cylinders and housings.
- **Specific strength** (applications report): LPBF WE43 ≈ 163 MPa·cm³/g, LPBF AlSi10Mg ≈ 86–105,
  LPBF Ti-6Al-4V ≈ 226–248. Mg's low modulus (~45 GPa), corrosion and missing fatigue data are the
  barriers.
- **Cabins.** Mg seat structures are allowed if they pass the FAA oil-burner test (Fire Test
  Handbook Ch. 25). SAE AS8049C (2015) permits Mg seat parts on that basis. This covers bulk alloys,
  not LPBF material.

### Energy and other

- **Dissolvable downhole tools** (frac plugs, balls) are the largest commercial use of degradable
  Mg: thousands of tonnes a year, and a frac-plug market of ~$1.2 B projected for 2024. A 2023
  review found no 3D-printed dissolvable metal tool (Zhao et al. 2023, Edison). This is a white
  space, but it needs dissolution-rate data across temperature and brine chemistry.
- Hydrogen storage, Mg batteries and EMI shielding by LPBF are concept-level.

### Supply chain and critical minerals

- **USGS (MCS 2026):** no U.S. primary Mg since 2022, and the operator of the only U.S. smelter
  (Rowley, Utah, Great Salt Lake brines) filed Chapter 11 in September 2025. 2025 world primary
  output ≈ 1,100 kt, China ≈ 950 kt. U.S. net import reliance > 75 %. Secondary (scrap) Mg,
  ~110 kt/yr, is the only domestic source. A California company has DPA Title III funding
  ($19.6 M, 2024) for Mg from brines and plans a plant in Arkansas.
  ([USGS MCS 2026, Magnesium Metal](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-magnesium-metal.pdf))
- Mg stays on the final 2025 USGS List of Critical Minerals, which kept all 50 minerals from 2022
  and added 10 (Federal Register 2025-19813). Y, Nd and Gd, the alloying elements of WE43 and the
  high-strength Mg-RE grades, are rare earths with Chinese export exposure (USGS OFR 2025-1047,
  [10.3133/ofr20251047](https://doi.org/10.3133/ofr20251047), Edison).
- **Powder price** (2026, China): AZ91D ≈ 800 CNY/kg, WE43 ≈ 1,500 CNY/kg, Mg-Gd ≈ 1,800 CNY/kg,
  roughly $110–250/kg. That is several times LPBF Al powder (Deng et al. 2026,
  [10.1016/j.jma.2026.102174](https://doi.org/10.1016/j.jma.2026.102174), Edison).

## 5. What this means for the lab

Mg fits the lab's tools: the induction rePOWDER, BO over atomization and print, and CALPHAD
(Thermo-Calc has a Mg database, TCMG). Three things should be decided first:

1. **Is Utah's MIDI available for Mg?** If not, the first prints would have to go to a group that
   already runs Mg, such as the SLM 125/280 users above, or to a service bureau.
2. **Does the hazard review pass on our side?** Section 2 lists what both machines need before the
   first Mg melt or print.
3. **Which framing?** A rare-earth-free degradable alloy (ZX-type, Mg-Al-Mn, Mg-Sn) fits a
   critical-minerals story far better than WE43. It is also where in-house atomization adds the most,
   because the commercial LPBF powders in the papers we read are almost all WE43, AZ91D or AZ31B.

A staged path, if pursued:

- **Stage 0.** Print commercial AZ91D or WE43 on the MIDI with a published window, after the
  machine-side controls are in place. This yields density cubes and a smoke and gas-flow baseline.
- **Stage 1.** One rePOWDER campaign on a ZX-type alloy at 700–750 °C. Measure yield in 20–63 µm,
  O and N, Zn and Mg loss, and sphericity.
- **Stage 2.** Close the loop: composition and pour conditions → powder → LPBF → density, Mg loss
  and corrosion rate, with rare-earth content as an objective.

## Corrections to the Edison reports

- **Atomization report, §1.4 and §3.5.** It writes Lang's relation with a square root. The relation
  is a cube root: d = 0.34 (8πσ/ρf²)^(1/3). Its 40–50 µm estimate at 60 kHz is right for the
  cube-root form.
- **Printability report, §5.** It says no Aconity system has been used for Mg. BTU Cottbus printed
  AZ91D on an AconityMIDI (Grüger et al. 2025), and Aconity3D has an AZ91D data sheet (cited by
  Haas et al. 2025).
- **Printability and applications reports.** They name Mg-11Gd-2Zn-0.4Zr "VZ112K". Wu et al. 2025
  list the same composition and the same 332 / 351 MPa / 8.6 % as **GZ112K**.
- **Safety report, §1.2 table.** It puts Mg in class St 1 on the strength of one 20–60 µm sample
  (K_St 53 bar·m/s). Other data reach St 3 (508 bar·m/s, Taveau et al. 2019; up to 510 bar·m/s for
  fine powder, Mittal 2014), so St 1 understates fine Mg.
- **Safety report, §4.4 and item J3.** It lists UN1418 as Division 4.3 only. UN1418 also carries a
  subsidiary 4.2 (self-heating) label (49 CFR 172.101; NOAA CAMEO Chemicals).
- **Safety report, §8 item 3.** It says a fluorinated cover gas is "typically needed". That is
  open-melt foundry practice. The published rePOWDER Mg runs used argon alone in a sealed chamber.
- **Lab context in the atomization query.** It said an AMAZEMET-led 2025 paper reported AZ31B. The
  AZ31 rePOWDER work is Dobkowska et al. 2024, and the 2025 paper is the Mg-Ag study. This came from
  an earlier note in this repo and did not change the answer.
