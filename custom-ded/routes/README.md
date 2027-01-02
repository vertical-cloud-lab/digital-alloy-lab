# Process routes for a lab-built copper DED machine (issue 469)

Prepared 2026-12-16 from web research only (no vendors contacted). This compares the ways of depositing pure Cu, CuNi 90/10 and 70/30, NAB and CuCrZr/GRCop for a machine built in CB 154. It builds on the PR 245 survey (`equipment/printer-survey/ded-options.md`) and does not repeat its physics table, its CuNi/NAB evidence table or its commercial-machine prices.

The data for every route is in [`routes.csv`](routes.csv), one row per route, with source columns. [`wall_power.py`](wall_power.py) is the model behind the wall-power figures; its inputs are at the top of the file.

**Evidence labels:**

- [P] peer-reviewed paper; [PP] preprint or conference abstract
- [V] vendor; [D] distributor or listing; [N] trade press; [G] government
- [M] the model in this folder
- "estimate" is my own inference

The shared web-search budget ran out partway through. Gaps that a fresh search could close are listed in section 6.

---

## 1. Answer first

### (a) Dense pure Cu (conductivity grade)

1. **GTAW (TIG) with cold wire, using 99.99% electrical Cu wire inside an argon tent.**
   - Cranfield built Cu walls at 125-150 A that reached **102% IACS** with no visible pores. Two conditions mattered: the O₂ level was below 800 ppm, and the measurement was 45 mm above the steel base (Williams et al., RAPDASA 2019, https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf) [P].
   - The same wire under a local torch shield was porous, and ERCu-type welding wire gave only about 20% IACS.
   - At 150 A it needs about 2.4 kVA with a 13 V arc [M], or 2.9 kVA at the standard 15.6 V load line (Fronius rates the TransTig 170 at 2.7 kVA for 140 A at 100% duty [V]). So it fits **one 231 V phase** at 125-140 A and is marginal at 150 A, with the cooler and feeder on a 120 V outlet.
   - The kit costs about $6,000-15,000 (estimate).
   - Weak points: it is wire-fed, and the evidence is one conference paper.
2. **Blue laser powder DED (0.2-1 kW).**
   - 99.6% dense at 650 W on 1,000 mm³ parts, but only 94.1% at 8,000 mm³ (https://doi.org/10.1016/j.jmapro.2022.11.064) [P]. 0.1% porosity at 180 W with a multi-beam head (https://doi.org/10.1007/s00170-024-14789-w) [P].
   - It uses powder, but the sources are quote-only and costly, and as-deposited %IACS is unconfirmed.
3. **IR fiber powder DED at 2 kW or more.**
   - About 99.9% dense at 2 kW (RRCAT) [P], and the source is cheap: $5,500 for 2 kW [D].
   - But it needs about 5.7 kVA [M], so it needs the three-phase connection. Its %IACS is unreported.
4. **CMT or pulsed GMAW with pure wire in a tent.** Plausible, but there are no conductivity numbers, and both need a three-phase supply.

Out of reach for CB 154:

- **EB wire:** pore-free, 100% IACS, but multi-million-dollar and rated for about 208 kVA [V].
- **High-pressure cold spray:** 88-98% IACS, but its heaters are 17-47 kW and it needs helium or nitrogen in bulk.
- **MELD friction deposition:** fully dense [P], but it needs tens of kW (estimate) and bar feedstock.

**PTA powder is unproven for pure Cu.** No paper was found, Cu partly boiled off in W-Cu PTA work, and it needs 250 A or more, which is about 8.7 kVA [M].

### (b) Cu-Ni-Al-Fe-Mn naval alloys (CuNi 90/10, 70/30, NAB)

These alloys conduct heat 8-14 times worse than Cu (PR 245 survey), so every melt route works. What separates the routes is evidence and feedstock.

1. **CMT or pulsed GMAW wire.** This is the strongest evidence of any route:
   - CuNi 90/10 at 133 A x 18.4 V, about 2.9 kg/h (https://doi.org/10.3390/ma17010050) [P].
   - CuNi 70/30 with no pores seen (https://doi.org/10.3390/ma17040876) [P].
   - NAB by CMT at 210 A x 19.4 V, density not reported (https://doi.org/10.3389/fmats.2021.739542) [P]. NAB by pulsed GMAW was "fully dense" at up to 5 kg/h (https://doi.org/10.3390/ma9080652) [P], and NSWC arc-DED NAB beats cast [G].
   - It needs 3.0-5.0 kVA [M], three-phase (Fronius TPS/i machines are three-phase only). **Mines already has a CMT cobot** (PR 245 survey).
   - Commercial wire chemistries only.
2. **IR laser powder DED at about 1 kW.**
   - NAB over 99.8% dense by laser powder DED from ultrasonic-atomized (rePOWDER) powder (Fraunhofer IPK; its laser type and power were not retrieved, IR is likely, estimate) [PP]. Al-bronze reached 98.9% on InssTek IR machines [V].
   - About 2.9 kVA. It can make **non-commercial compositions** from the lab's own powder.
3. **GTAW cold or hot wire.**
   - CuNi welds "like low-carbon steel", with no preheat; NAB needs preheat only for thick sections (TWI) [guide].
   - It fits one 231 V phase at about 130 A, but WAAM density data for these alloys by GTAW is thin.
4. **Blue laser wire (Meltio).** NAB 99.98% dense at 0.34-0.88 kg/h [V], but the machine costs $240,000-296,000 and is wire-only.
5. **PTA powder.**
   - Al-bronze PTA overlays exist [P]. It takes coarse atomizer powder and needs about 3.9 kVA at 120 A.
   - **No bulk NAB or CuNi walls have been published**, so it is the cheapest open question, not a proven route.

### (c) Composition-graded alloy libraries from atomizer powder

Only powder-fed melt routes qualify. Wire fixes the chemistry. Cold spray does not melt, so blends stay mechanical mixtures, and it wants 5-50 µm powder.

1. **IR laser powder DED, 0.5-1 kW, with two or more feeders.**
   - Graded CuNi to Ni has been shown (https://doi.org/10.3390/met9030287) [P], as has NAB from rePOWDER powder [PP].
   - 2 mm beads, so many compositions per 0.5 kg lot.
   - The costs: 50-66% coaxial catchment, and a laser enclosure.
2. **PTA powder with two feeders.**
   - It takes the **coarse 50-150 µm cut** (https://doi.org/10.3390/app11125610) [P]. Powder efficiency is claimed at over 90% [D] and was measured at 99% in a hardfacing patent.
   - Two-feeder control is available off the shelf (Castolin GAP 3511 with a second feeder card) [V]. Graded deposits from two feeds have been made in 316L to Ni [P] and in W-Cu [P].
   - The costs: 5-12 mm beads, about 23 g/min, and no Cu-alloy walls yet.
3. **Micro-plasma powder (0.5-50 A).**
   - The finest arc beads (about 2.1-2.5 mm walls) and the lowest power (about 1.4 kVA). The cheapest of all.
   - **No Cu-alloy work at all.**
4. **Blue laser powder.** Only if pure-Cu end members are needed. Multi-beam catchment can be as low as 9.65% (https://doi.org/10.1007/s00339-020-03559-6) [P], which wastes small lots.

### (d) Cheapest dense copper test wall

1. **No capital: print it on Mines' UR10e + Fronius TPS 400i CMT.**
   - Use ERCuNi or ERCuNiAl wire for a dense alloy wall (evidence in (b)).
   - ERCu-type wire gives a dense wall, but only about 20% IACS (the GTAW result in (a)1).
2. **In house: TIG cold wire in an argon tent on the UR12e.**
   - Parts: a 230 V TIG inverter (ESAB Rebel EMP 215ic at about $2,500-3,000 or Lincoln Aspect 230 at about $5,500-6,000 [D]), a cold-wire feeder ($2,000-6,000, estimate), a flexible Ar enclosure ($1,000-3,000, estimate) and 99.99% Cu wire.
   - That makes **$6,000-15,000 (estimate)** for the 102% IACS route in (a)1, inside 2.5 kVA.
3. **A used or Chinese PTA powder unit.** Listings run from a $2,500 used Hobart with two feeders to $5,000-50,000 for Chinese CNC hardfacing units [D]. Choose this if the wall must come from atomizer powder.

### The three numbers that most change the choice

1. **Free power, and which phases it is on.**
   - One phase at 231 V x 11 A is **2.5 kVA**, which allows only TIG at about 130-150 A, micro-plasma or a 500 W laser.
   - Three phases at 400 V x 11 A is **7.6 kVA**, which adds the 2 kW IR laser (5.7 kVA), CMT on NAB (5.0 kVA) and PTA at 120 A (3.9 kVA).
2. **The conductivity required, and the wire and atmosphere it implies.**
   - 99.99% wire in under 800 ppm O₂ gave 102% IACS; ERCu welding wire gave about 20%.
   - Wire chemistry and an argon enclosure decide pure-Cu conductivity more than the heat source does. If 95% IACS or more is a hard requirement, any route without a tent or chamber is out.
3. **Powder used per composition, against a 0.5 kg lot.** This is catchment times bead size:
   - PTA: over 90% claimed, 5-12 mm beads, 23 g/min.
   - Coaxial laser: 50-66% catchment, 2 mm beads.
   - Blue multi-beam: 9.65% catchment, 0.5-1.3 mm beads.

   It decides how many compositions a lot covers, so it decides between laser powder DED and PTA for the libraries.

**What this suggests for the custom machine (estimate):** one motion platform (the UR12e or a gantry) with an argon tent and two interchangeable heads.

- **A TIG cold-wire torch,** for pure-Cu and CuNi/NAB walls today.
- **A powder head for composition libraries.** Choose between two:
  - a 1 kW IR laser powder head, the proven option, which needs a Class 1 enclosure;
  - a PTA or micro-plasma powder torch, the cheap and unproven option, which needs only arc safety.

A one-week PTA-powder trial on Al-bronze or CuNi powder would settle the choice between them for a few thousand dollars (estimate).

---

## 2. Power at the wall decides more than wavelength does

The study context gives about **11 A per phase at 231 V** free after the atomizer, and perhaps no free 208/240 V circuit. 231 V is the line-to-neutral voltage of a 400Y/231 V supply (400/√3 = 231), so what is left depends on how a machine connects ([M] `wall_power.py`):

| Connection | Free capacity | What runs on it |
|---|---|---|
| One phase, line to neutral, 231 V x 11 A | **2.5 kVA** | TIG at about 130-150 A (pure Cu per (a)1, CuNi/NAB), micro-plasma, a laser of 500 W or less, blue at 500 W |
| One phase, line to line, 400 V x 11 A | 4.4 kVA | a TIG at about 160-170 A (estimate; the Miller Dynasty 210 draws 12 A at 400 V single-phase for 175 A at 100% duty [V]), 1 kW IR or 0.65 kW blue lasers |
| Three phases, 3 x 400 V x 11 A | **7.6 kVA** | the 2 kW IR laser for pure Cu, CMT up to NAB, PTA at about 120-150 A |
| A US 120 V / 20 A outlet at 80% continuous | 1.9 kVA | feeders, coolers, controls, the UR12e, fume extraction. The Fronius TransTig MV gives 100 A of TIG on 120 V [V]. |

Many European welding and PTA supplies (Castolin GAP, Fronius TPS/i) are 3 x 400 V machines. If the atomizer transformer's secondary has a free three-phase breaker, they connect directly. US 208/230 V single-phase machines can use only one 231 V phase. **Ask Facilities which of these connections exists before choosing a route.**

Main-supply draw for a useful deposit, heat source only. Feeders, coolers or a water pump (0.55-0.7 kW) go on a 120 V outlet. Building chilled water is assumed, so lasers have no chiller. Motion and fume extraction are excluded.

| Route | Setting (Cu / CuNi-NAB) | kVA, pure Cu | kVA, CuNi/NAB | kW into a Cu pool | Wall-to-pool, Cu |
|---|---|---|---|---|---|
| IR fiber powder DED | 2 kW / 1 kW | 5.7 (7.0 with own chiller) | 2.9 | 0.3 | 5% |
| Blue powder DED | 0.65 kW / 0.5 kW | 3.2 | 2.5 | 0.4 | 10% |
| Green powder DED | 1 kW / 0.5 kW | 6.7 | 3.3 | 0.6 | 8% |
| IR multi-beam wire (Meltio M450) | 1.2 kW | 3.0 | 3.0 | 0.2 | 5% |
| Blue multi-beam wire (Meltio M600) | 1.0 kW | 5.0 | 5.0 | 0.6 | 11% |
| GTAW cold wire | 150 A x 13 V / 130 A x 12 V | **2.4** | **1.9** | 1.4 | 44% |
| GTAW hot wire | same + 0.5 kW hot wire | 2.9 | 2.4 | 1.4 | 38% |
| CMT | 180 A x 17 V / 133 A x 18.4 V | 3.8 | 3.0 (NAB 5.0) | 2.5 | 55% |
| Pulsed GMAW | 240 A x 25 V / 175 A x 24.8 V | 7.4 | 5.4 | 4.8 | 59% |
| PTA powder | 250 A x 28 V / 120 A x 26 V | 8.7 | 3.9 | 4.2 | 45% |
| Micro-plasma powder | 50 A x 22 V / 40 A x 22 V | 1.4 | 1.1 | 0.7 | 32% |
| Laser hot-wire (Penn State) | 9 kW + hot wire | 26.2 | 26.2 | 1.4 | 5% |
| EB wire (Sciaky EBAM-53) | 42 kW gun | about 208 (supply rating) [V] | same | n/a | n/a |
| High-pressure cold spray | 17-47 kW heater [P]; LightSPEE3D 18 kVA [V] | 17-47 | same | n/a | n/a |
| Low-pressure cold spray (Dymet 423) | 3.3 kW, 1 x 220 V [V] + compressor | 3.3 (about 15 A) + 3-4 kW air (estimate) | same | n/a | n/a |

Where a paper gives a setting, its source is in `routes.csv`; the other settings are estimates. So are the efficiencies:

- Wall-plug efficiency: fiber 35% (IPG claims over 40%, and Raycus draws 4 kW or less per kW, so 25% or more); blue 20% (BWT's 1 kW unit draws under 5 kW); IR diode 40%; green 15%.
- Inverters: 0.81 kW per kVA.
- Pool coupling: IR on Cu 15%, blue and green 60%, arcs 60-80%.

**Read the last column first.** An arc puts 40-60% of its wall power into the pool whatever the alloy; an IR laser on pure Cu puts about 5%. Lasers make up for it with intensity, which is why dense laser Cu is possible at all. But under a 2.5-7.6 kVA ceiling, an arc has several times more heat to spend on copper's heat sinking. That is why a 150 A TIG on one phase makes 102% IACS Cu while an IR laser needs three phases.

---

## 3. Comparison table

Short form; the full values and sources are in `routes.csv`. "Powder?" means it can use the atomizer's powder. kVA is the main-supply draw from section 2.

| Route | Rel. density, pure Cu | Rel. density, CuNi / NAB | Pure Cu %IACS | Bead width (mm) | Rate (kg/h) | Atmosphere | Powder? | Source + feed + head (USD) | kVA Cu / CuNi |
|---|---|---|---|---|---|---|---|---|---|
| Laser powder, IR fiber | ~99.9% at 2 kW [P] | NAB >99.8% (laser type not retrieved) [PP]; Al-bronze 98.9% [V]; CuNi only blends [P] | not found | 2.0 [P] | 0.01-0.9 fed | local Ar OK for alloys; chamber for Cu (est.) | **yes** (proven, rePOWDER) | $15k-35k (est.; 2 kW source $5.3k [D]) | 5.7 / 2.9 |
| Laser powder, blue | 99.6% small, 94.1% large [P] | none (blue wire CuNi 70/30 weak fusion [PP]) | unconfirmed (88% unverified) | 0.5-1.3 [P] | ~0.013 at 180 W [P] | coaxial Ar; oxidation hurts IACS [P] | yes (fine cut, est.) | $60k-150k (est.) | 3.2 / 2.5 |
| Laser powder, green | porous, no density [P] | none | 100% only in LPBF [P] | ~1.7 [P] | 0.04-0.23 fed [P] | coaxial Ar [P] | yes (est.) | >$200k (est.) | 6.7 / 3.3 |
| Laser wire, IR multi-beam | Cu in development [D] | NAB parameterized [V] | none | 2-3 [V] | 0.20 (NAB) [V] | local ~15 L/min [V] | no | Engine from EUR 90k [N]; M450 $203,210 [D] | 3.0 / 3.0 |
| Laser wire, blue multi-beam | CuCrZr thin walls, TRL 3-4 [V] | NAB 99.98% [V] | none | 2-3 [V] | 0.34-0.88 (NAB) [V] | local for NAB; 50 ppm chamber for CuCrZr [V] | no | M600 $240,125-296,230 [D] | 5.0 / 5.0 |
| Laser hot-wire, IR 9 kW | none | NAB minimal porosity [P] | none | hatch 5.6 [P] | ~1.7 (calc.) | not stated | no | >$200k (est.) | 26 / 26 |
| **GTAW cold wire** | **no pores in Ar tent; porous with local shield [P]** | CuNi/NAB weld well (TWI) | **102% (99.99% wire, Ar tent); ~20% ERCu [P]** | ~5-8 (est.) | 0.4-0.6 (calc.) | **Ar tent <800 ppm for Cu [P]** | no | $6k-15k (est.) | **2.4 / 1.9** |
| GTAW hot wire | no AM data | CuNi bead on Cu [P] | none | 5.4 [P] | ~1.5-2x cold (est.) | as cold wire | no | +$8k-20k (est.) | 2.9 / 2.4 |
| Pulsed GMAW | no data; ERCu wire alloyed [V] | NAB "fully dense" [P]; NSWC [G] | ~20% with ERCu (est.) | 10-14 wall [P] | up to 5 [P] | local Ar [P] | no | $5k-12k (est.) | 7.4 / 5.4 |
| **CMT** | Cu1897 0.28% porosity [P] | **CuNi 90/10 slight edge microporosity, 70/30 no pores [P]**; NAB density not reported [P] | "comparable", no number [P] | 5.5-7.5 [P] | 2.9-4.8 (calc.) | local Ar-He [P] | no | $25k-45k (est.); **Mines has one** | 3.8 / 3.0-5.0 |
| **PTA powder** | **no data (gap)** | Al-bronze overlays [P]; W-Cu few pores [P]; walls: gap | none | 5-12 (est.) | 1.4 fed at 120 A [P] | local Ar via torch [P] | **yes, 50-150 µm** | $15k-35k DIY (est.); $5k-50k CN [D] | 8.7 / 3.9 |
| Micro-plasma powder | no data | no data | none | 2.1-2.5 wall [P] | 0.04 (wire) [P] | local Ar | yes (est.) | $5k-15k (est.) | 1.4 / 1.1 |
| PTA wire | no data | 316L/NAB demo [N] | none | 5-10 (est.) | up to 1.8 (Ti) [P] | local | no | $15k-30k (est.) | 8.7 / 4.8 |
| Hybrid laser-arc | no data | CuCrZr no pores [P] | not measured | as arc | as arc | local + laser enclosure | no | $25k-60k (est.) | arc + 0.5-1 |
| EB wire | pore-free at ~2 kg/h [P] | CuAl8Ni6 no pores [P] | **100%** [P] | ~6 [P] | 1.5-3.3 (Cu) [P] | vacuum | no | multi-million [N] | ~208 |
| Cold spray, high pressure | <0.5% porosity (N2) [V]; dense [P] | CuNi porous until annealed [P] | 88-98% [V]; ~95% annealed | ~6 [V] | 4.5-13.5 fed [P] | open air, N2/He | fine cut only | $0.3M-1M+ (est.) | 17-47 |
| Cold spray, low pressure | 1.1-4.5% porosity [P] | none | lower than HP [P] | ~5 [P] | 0.3-3 [P] | open air | finest cut only | $20k-60k (est.) | 3.3 + compressor |
| Friction stir (MELD) | fully dense [P] | none | 104% for FSAM sheet (proxy) [P] | tens of mm (est.) | up to ~9 [P] | open air [P] | no (bar) | L3 "from $150k" [D] | tens of kW (est.) |
| Others (SLD, UAM, ECAM) | SLD nearly pore-free [P] | none | none | — | — | air | SLD only | — | — |

Resolution, throughput, cooling and the main hazard (short form; the sources are in `routes.csv`):

| Route | Layer (mm) | Min wall (mm) | Rate (cm³/h) | Sealed chamber needed? | Cooling | Main hazard |
|---|---|---|---|---|---|---|
| Laser powder, IR | 0.15 [P] | 1-2 (est.) | 1.5 at 300 W [V]; ~50 at 1 kW (est.) | for conductivity-grade Cu (est.); not for CuNi/NAB [P] | water, about 3.7 kW of heat at 2 kW [M] | Class 4 laser |
| Laser powder, blue | 0.11-0.12 [P] | 0.5-1 (est.) | ~1.5 at 180 W [P]; 5-10 at 650 W (est.) | advised: oxidation cut IACS [P] | at least 4 kW, 30 L/min or more at 1 kW [V] | Class 4, retinal |
| Laser powder, green | n/a | ~2 (est.) | up to ~26 fed [P] | not used [P] | water, several kW (est.) | Class 4, retinal |
| Laser wire, IR / blue multi-beam | ~1 (est.) | 2 [V] | 25 (IR), 42-110 (blue) for NAB [V] | no for NAB, yes for CuCrZr (50 ppm) [V] | chiller included [V] | Class 4 |
| Laser hot-wire | 1.9 [P] | ~6 (est.) | ~220 (calc.) | not stated | multi-kW water (est.) | Class 4 |
| GTAW cold wire | 1.37-1.92 [P] | ~5 (est.) | 40-70 (calc.) | **Ar tent for pure Cu** [P]; local for CuNi/NAB | TIG torch cooler [P] | arc |
| GTAW hot wire | 1.2 [P] | ~6 (est.) | 60-140 (est.) | as cold wire | as cold wire | arc |
| Pulsed GMAW | ~2 [P] | ~10 [P] | up to ~650 | no [P] | torch cooler above ~250 A (est.) | arc, spatter |
| CMT | 1.2-3 [P] | ~5.5 [P] | 330-610 (calc.) | no [P] | torch cooler (est.) | arc |
| PTA powder | 1.5-3 (est.) | ~5 (est.) | ~140 at 120 A (est.) | no: Ar through the torch [P] | air/water cooler, no chiller [V] | arc, powder |
| Micro-plasma powder | 0.3-0.6 (est.) | ~2 [P] | ~5 [P] | no | small cooler [V] | arc, powder |
| PTA wire | 1-2 (est.) | ~5 (est.) | up to ~200 | no | cooler (est.) | arc |
| EB wire | 1 [P] | 1.5-4.3 [P] | 170-370 [P] | vacuum | chiller [V] | X-rays |
| Cold spray, high / low pressure | sub-mm per pass (est.) | ~5-6 (est.) | 500-1,500 / 35-320 | no | none | gas pressure, dust |
| Friction stir (MELD) | ~1 [P] | tens of mm (est.) | up to 1,000 [P] | no [P] | tool cooling (est.) | machinery |

---

## 4. Notes per route

### 4.1 Laser powder DED

**IR fiber (1070 nm).**

- **Pure Cu.** About 99.9% dense at 2 kW (RRCAT, https://doi.org/10.1016/j.jmapro.2020.09.008) [P]. The PR 245 survey found no dense IR DED of Cu at 500 W or less.
- **CuNi and NAB.**
  - NAB over 99.8% dense from rePOWDER ultrasonic-atomized powder (Fraunhofer IPK: [euspen 2025](https://www.euspen.eu/knowledge-base/AM2525108.pdf), https://doi.org/10.1088/1757-899X/1296/1/012036) [PP]. The laser type and power were not retrieved (PR 245 survey).
  - Al-bronze C95300 reached 98.9% from 48-115 µm powder on InssTek IR machines ([database](https://www.phillipscorp.com/wp-content/uploads/2026/04/InssTek-Materials-Database.pdf)) [V].
  - CuNi 70/30 has been made only from blends, where elemental Ni caused porosity (https://doi.org/10.1007/s00170-019-03553-0) [P]. One CuNi blend run used 1 kW pulsed at 43% duty, 15 g/min and local Ar, giving 2.0 mm beads and 0.15 mm layers (https://doi.org/10.3390/met9030287) [P].
- **Conductivity.** No as-deposited %IACS was found.
- **Source.** Cheap:
  - 1.5 kW Raycus at about $3,500 and 2 kW Max at about $5,500 on Alibaba listings; a used IPG YLR-1000 at EUR 8,500 [D] (listing URLs in `routes.csv`).
  - A Chinese coaxial cladding head at about $4,000 [D, search snippet].
  - IPG quotes over 40% wall-plug efficiency ([datasheet](https://www.ipgphotonics.com/de/161/FileAttachment/YLR-1030+Series+Datasheet.pdf)) [V].
- **Hazards.** Cu back-reflection can damage the source. Cu powder absorbs 27% at 1064 nm against 72% at 515 nm ([TUHH](https://tore.tuhh.de/bitstreams/67e20aaf-0387-42f1-a589-f0504c556c5a/download)) [P, search snippet].

**Blue diode (445-450 nm).**

- **Pure Cu.** Dense at the lowest power, but it did not scale cleanly:
  - Liu et al. reached 99.6% at 650 W on 1,000 mm³ parts, and 94.1% at 8,000 mm³ (https://doi.org/10.1016/j.jmapro.2022.11.064) [P].
  - Yamaguchi 2024 reached 0.1% porosity at 180 W with 3 x 100 W beams. Tracks were 0.50, 0.86 and 1.32 mm wide at 90, 180 and 270 W, 0.11-0.12 mm high, under coaxial Ar only. That is about 13 g/h (https://doi.org/10.1007/s00170-024-14789-w) [P].
- **Conductivity.**
  - Ono 2021: a 30 W rod had resistivity close to commercial Cu; the 60 W rod was worse, put down to oxidation (https://doi.org/10.2351/7.0000322) [P, qualitative].
  - A "max 88% IACS as built" figure for Osaka multi-beam Cu could not be verified.
- **Catchment.** As low as 9.65% on a multi-beam head (https://doi.org/10.1007/s00339-020-03559-6) [P].
- **Source.**
  - 1 kW sources (BWT, Laserline) are sold by quote only. BWT's draws under 5 kW and needs at least 4 kW of cooling at 30 L/min or more ([datasheet](https://www.rpmclasers.com/wp-content/uploads/2025/05/R1Z0-Datasheet-RPKBDL-CW1000-E200.pdf)) [V].
  - Meltio says blue costs "several hundred per cent" more than IR ([blog](https://meltio3d.com/blue-lasers-for-laser-wire-deposition/)) [V].
  - Nuburu is distressed (PR 245 survey).
- **Hybrid head.** A coaxial 1 kW blue + 2.7 kW NIR head made 99.99%-dense CuCrZr in air with an Ar carrier (https://doi.org/10.3390/ma19214488) [P].

**Green (515 nm).**

- **Evidence.** One Cu DED paper: 200 W-1 kW, 1.7 mm spot, 0.65-3.9 g/min, local Ar. It found porosity and gave no density (https://doi.org/10.1007/s00170-020-05117-z) [P].
- **Conductivity.** 100% IACS has been reached only in green powder bed fusion (https://doi.org/10.3390/ma14133642) [P].
- **Fit.** No public price, about 15% wall-plug efficiency (estimate) and no compact product. It is last of the three wavelengths.

### 4.2 Laser wire DED (including Meltio-style multi-beam and hot-wire)

- **Blue multi-beam.**
  - NAB: 99.98% dense with a largest pore of 70 µm and as-printed UTS of 725-778 MPa. It ran at 0.341 kg/h at 1.0 kW and 0.882 kg/h at 1.4 kW, under about 15 L/min of local shielding ([Meltio NAB v9](https://meltio3d.com/wp-content/uploads/2026/09/Meltio_Marine_Bronze_ErCuNiAl_datasheet_v9_25-09-2026.pdf)) [V].
  - CuCrZr: thin single-pass walls only (TRL 3-4), and it needs a 50 ppm O₂ chamber ([Meltio CuCrZr v9](https://meltio3d.com/wp-content/uploads/2026/09/Meltio_Copper_CuCrZr_datasheet_v9_25-09-2026.pdf)) [V].
  - CuNi 70/30 at 0.7-1 kW showed weak fusion between layers (PR 245 survey) [PP].
- **IR multi-beam (976 nm, 1.1 kW).** NAB at only 0.196 kg/h [V].
- **Not offered.** Meltio has no pure Cu or CuNi wire and publishes no conductivity.
- **Laser hot-wire (Penn State ARL).**
  - Setup: NAB with a 9 kW IPG YLR-12000 in a 3.9 mm oscillated spot. The hot wire ran at 100 A x 2.26 V on 1.14 mm wire, with 1.9 mm layers.
  - Result: no lack of fusion and minimal porosity (https://doi.org/10.3390/met14101143) [P]. That is about 1.7 kg/h, by my calculation from the wire feed.
  - Fit: about 26 kVA [M], so out of reach.
- **Fit for this lab.** Wire-only: good for fixed-chemistry demonstrators, useless for atomizer powder.

### 4.3 Arc wire DED: GTAW, GMAW, CMT

**GTAW cold wire: the surprise of this study.**

- **Setup.** Williams, Rashid, Pardal and Quintino (Cranfield, IST) built Cu walls by TIG on a 3-axis CNC:
  - 125-150 A DCEN (trials 125-240 A), 2 mm/s travel, wire feed 10-12 times the travel speed, 1 mm wire, on 6.5-12.5 mm mild steel.
  - An airtight flexible enclosure flooded with Ar to below 800 ppm O₂ [P].
- **Result.**
  - The 99.99% electrical wire in the enclosure gave a shiny, pore-free wall and **102% IACS** at 45 mm above the substrate.
  - The same wire under local shielding was porous and oxidized.
  - CW1860 welding wire (Sn 0.91, Si 0.41, Mn 0.38 wt%) was pore-free either way, but only **about 20% IACS**.
  - Fe from the steel plate lowered conductivity near the base; the 102% was measured 45 mm up. Either plan about 45 mm of sacrificial height, or build on a Cu plate, which sinks more heat and needs more current or preheat for the first layers (estimate).
  - Layers were 1.92 mm with the electrical wire and 1.37 mm with the welding wire.
  - Rate: about 0.4-0.6 kg/h (my calculation).
- **Thicker work.** TWI's guide for Cu sheet: 2-5 mm needs 120-300 A with 50 °C preheat and Ar with 75% He; 6-10 mm needs 250-375 A and 100-200 °C ([TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/welding-of-copper-and-its-alloys-part-1-111)). Thick or wide Cu walls need more current or preheat than the 150 A thin wall did.
- **Supplies that fit one 231 V phase.**
  - Fronius TransTig 170: 1 x 230 V on a 16 A fuse, with 2.7 kVA maximum primary power for 140 A at 100% duty and 170 A at 40%. The MV version gives 100 A on 120 V at 1.75 kVA ([brochure](https://cdn.shopify.com/s/files/1/2778/4524/files/PW_BRO_TransTig_170_210_EN.pdf)) [V].
    - 2.7 kVA is 11.7 A at 231 V. Within 11 A it gives about 130 A at the standard load line (estimate), the low end of the Cranfield window; a shorter real arc gives more.
  - Miller Dynasty 210: 175 A at 100% duty draws 19 A at 240 V or 12 A at 400 V single-phase ([manual](https://hawthornecat.com/wp-content/uploads/2022/12/Miller-Dynasty-210-Maxstar-210-Welder.pdf)) [V].
  - ESAB Rebel EMP 215ic at about $2,500-3,000, and Lincoln Aspect 230 at about $5,500-6,000 [D].
- **CuNi and NAB.** CuNi needs no preheat, and NAB needs preheat only for thick sections ([TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/weldability-of-materials-copper-and-copper-alloys-023)).

**GTAW hot wire.**

- No AM of Cu was found. A CuNi hot-wire bead on 12 mm ETP Cu was 5.42 mm wide and 1.2 mm high at 90 A hot-wire current (a weld, https://doi.org/10.1080/10426914.2021.1981931) [P].
- Pure Cu wire is hard to heat resistively because its resistivity is so low (estimate). Hot wire is more useful for CuNi or NAB.

**Pulsed GMAW.**

- **NAB.** CuAl8Ni6 at 175-256 A x 24.8-29.0 V (4.4-7.4 kW), 10-14 mm walls and about 2 mm layers, under Ar with no preheat. "Fully dense" by macrograph, at up to 5 kg/h (https://doi.org/10.3390/ma9080652) [P]. NSWC Carderock arc-DED NAB beats cast ([TR](https://apps.dtic.mil/sti/trecms/pdf/AD1147115.pdf)) [G].
- **Pure Cu.**
  - ERCu-type wire carries Sn 0.8, Si 0.3 and Mn 0.2 wt% ([Lincoln](https://ch-delivery.lincolnelectric.com/api/public/content/bceb4ce8db314e2d97ac7cbb8177ac15)) [V], so expect low conductivity.
  - TWI gives 175-240 A for Cu under 5 mm and 300-400 A with 200-300 °C preheat at 10-12.5 mm ([TWI](https://www.twi-global.com/technical-knowledge/job-knowledge/welding-of-copper-and-its-alloys-part-1-111)).
- **Fit.** The fastest arc route, but the beads are too big and too hot for small libraries.

**CMT.**

- **CuNi 90/10.** 133 A x 18.4 V, 7 m/min of 1.0 mm wire, 800 mm/min, 1.2 mm torch stroke per layer, 7 mm walls, Ar/He 50/50 and 150 °C interpass, on a Gefertec machine with a Fronius CMT source. "A small amount of microporosity" was found, mainly near the edges. UTS was 495-520 MPa (https://doi.org/10.3390/ma17010050) [P].
- **CuNi 70/30.** 8 m/min of 1.2 mm wire, 5.5-7.5 mm beads, 75Ar/25He, no pores seen (https://doi.org/10.3390/ma17040876) [P].
- **NAB.** 210 A x 19.4 V, 9 m/min of 1.2 mm SG-CuAl8Ni6 wire, 6 mm/s, Ar-30He at 18 L/min and 100-300 °C interlayer. The paper reports **no porosity or density measurement** (https://doi.org/10.3389/fmats.2021.739542) [P]. Dense NAB is shown for pulsed GMAW (Ding 2016) and by NSWC.
- **Cu1897 wire.** Porosity fell from 6.69% to 0.28% with arc-length correction (https://doi.org/10.3390/app14209188) [P].
- **Pure Cu walls.** UTS 310 MPa, with conductivity "comparable" to other AM Cu but no number given (https://doi.org/10.1177/09544089241245116) [P].
- **CuCrZr.** WAAM CuCrZr aged to 45.8 MS/m, which is 79% IACS (https://doi.org/10.1016/j.jallcom.2023.171786) [P].
- **Supply.** Fronius TPS/i are three-phase only, and no single-phase CMT supply was found.

### 4.4 Plasma routes: PTA powder, micro-plasma, PTA wire

**PTA with powder feed (special attention).**

- **How it works.** A DC arc burns from a recessed tungsten cathode through a water-cooled Cu nozzle to the work, and powder rides an Ar carrier into the arc. Heat input does not depend on optical absorptivity, so Cu's reflectivity is irrelevant. Its heat sinking is not: that is a matter of current and preheat.
- **Cu-alloy evidence found.**
  - **Al-bronze overlays.** Cu-14Al-4.5Fe on steel at 165-220 A. The current set the Fe dilution and the phase (β1' at low dilution, ordered β1 at high), and the low-current coatings wore least. No density was reported (https://doi.org/10.1016/j.wear.2019.203102; thesis https://eprints.soton.ac.uk/403720/) [P].
  - **W-Cu graded claddings.** A KSK PPC 250 R6 fed two powders at a preset ratio through one coaxial torch, with Cu powder of 130-210 µm at pulsed 110-190 A. The claddings had only a few isolated pores, but Cu was partly lost from the hot pool, apparently by boiling (https://doi.org/10.3390/ma14040789) [P].
  - **Cu-base blends on Al-bronze molds.** At 80 A the Cu-rich blends were porous ([US 5,441,554](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5441554)) [patent].
  - **Commercial powders.** Castolin sells "microatomized … Cu based powders" for PTA ([GAP 3511 brochure](https://www.castolin.com/sites/default/files/products/docs/EuTronic-GAP-3511-USA.pdf)) [V].
- **Not found (gaps).** Pure Cu by PTA; PTA-powder walls of NAB, CuNi 90/10 or CuNi 70/30; %IACS of any PTA Cu.
- **Two feeders and grading.**
  - 316L to Ni80-20 by 3D plasma metal deposition with two feeds (https://doi.org/10.1007/s40194-020-00870-x) [P].
  - Tandem PTA, two torches in one pool (https://doi.org/10.3390/met12081336) [P].
  - The GAP 3511 DC takes a second powder-feeder motor card [V].
- **Bulk PTA-AM numbers (316L).**
  - 120 A (105-135 A) at 48 cm/min, 23 g/min of **50-150 µm** powder (1.4 kg/h fed).
  - Ar flows of 1.5 L/min plasma, 12 L/min shield and 3 L/min carrier.
  - A Plasmastar 500 supply on a robot (https://doi.org/10.3390/app11125610) [P].
- **Powder efficiency.**
  - Over 90% claimed in a Chinese listing (via https://originalpricing.com/pta-welding-machine-price/) [D].
  - 99% measured on 53-180 µm hardfacing powder ([US 10,465,269](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10465269)) [patent].
  - Coaxial laser catches 50-66% (https://nottingham-repository.worktribe.com/output/17386361) [P].
  - My estimate for PTA on Cu alloys is 80-95%. At 23 g/min, though, a 0.5 kg lot lasts about 22 minutes.
- **Equipment.** Castolin data sheets [V] unless marked:
  - **GAP 3511 DC:**
    - 10-350 A; 3 x 400 V or 3 x 460 V, 20 kVA max.
    - EP2 feeder: 2 L hopper, 3-120 g/min.
    - GAP E 52 machine torch: 200 A at 100% duty, 3-80 g/min, 4.8 kg with its hose pack.
    - Cooler: air/water, no chiller.
  - **Micro GAP 50 DC:** 0.5-50 A, 3 x 400 V, **3.5 kVA max and 9.6 A RMS**, which fits 11 A per phase.
  - **MicroGAP 100 DC:** 0.5-100 A, on 1 x 230 V or 3 x 400 V.
  - **Prices.** No Western prices are published. Listings (https://originalpricing.com/pta-welding-machine-price/) [D]:
    - Chinese CNC hardfacing: $5,000-50,000.
    - Chinese valve PTA systems: $55,000-150,000.
    - Used Kennametal Stellite Starweld 400 (2019): about EUR 61,000.
    - Used 1990s Hobart with two feeders: $2,500.
  - **DIY build** (torch, 300-350 A inverter with pilot supply, cooler and feeders): $15,000-35,000 (estimate).
- **Verdict.**
  - It is the cheapest route that uses atomizer powder (and its coarse cut), and it can grade with two feeders. For CuNi and NAB it needs about 3.9 kVA at 120 A.
  - It is unproven for dense Cu-alloy walls, coarse (5-12 mm beads, estimate), and dilutes Fe in from a steel base. It may lose Cu, and pure Cu would need 250 A or more (8.7 kVA).
  - Avoid Ar-H₂ plasma gas on Cu (steam porosity in oxygen-bearing Cu, estimate).
  - It deserves a one-week trial before a laser powder head is bought.

**Micro-plasma powder deposition.**

- **Evidence.** The IIT Indore group deposited Stellite 6 by micro-plasma powder (https://doi.org/10.1007/s11665-017-2828-y) [P]. Its micro-plasma wire walls were 2.45 mm wide (2.11 mm effective), at up to 42 g/h with 87% deposition efficiency ([DAAAM 2014](https://daaam.info/Downloads/Pdfs/science_books_pdfs/2014/Sc_Book_2014-020.pdf)) [P]. No Cu-alloy work was found.
- **Fit.** It fits one 231 V phase (about 1.4 kVA [M]).
- **CuNi and NAB.** These conduct 8-14 times less heat than Cu, so 40-50 A (0.5-0.7 kW into the pool, estimate) may be enough for thin walls. Pure Cu needs strong preheat (estimate).
- **Use.** A cheap bench trial for fine-bead libraries.

**PTA wire (e.g., WAAM3D MiniWAAM).**

- **Evidence.** Up to 1.8 kg/h of Ti-6Al-4V at 93% deposition efficiency (https://dspace.lib.cranfield.ac.uk/handle/1826/7331) [P]. For Cu alloys, only a vendor 316L/NAB demo ([datasheet](https://www.multistation.com/voy_content/uploads/2026/03/miniwaam-data-sheet-november-2025-v1.1.pdf)) [N].
- **Fit.** It is wire-only with less Cu-alloy evidence than CMT, so it adds little here.

### 4.5 Electron beam, cold spray, friction stir and others

- **EB wire.**
  - **Pure Cu:** pore-free at about 2 kg/h with 100% IACS (https://doi.org/10.1007/s40964-023-00488-7) [P].
  - **CuAl8Ni6:** no pores, UTS 693 MPa, 0.6-2.5 kg/h; pure Cu at 1.5-3.3 kg/h (https://doi.org/10.3390/met13081416) [P].
  - **Resolution:** 1 mm layers from a 6 mm pool at 1.8-2.7 kW (https://doi.org/10.3390/ma15030814) [P], and walls down to 1.5 mm (https://doi.org/10.3390/ma14226948) [P].
  - **Machine:** the Sciaky EBAM-53 is rated at 480 V, 3-phase, 250 A (EBAM-53 sheet, sciaky.com) [V], and large systems are multi-million-dollar orders [N]. Vacuum and X-rays come with it. Out of reach.
- **High-pressure cold spray.**
  - **Pure Cu:** under 0.5% porosity with 99% deposition efficiency on N2, and 88-98% IACS ([Impact Innovations](https://impact-innovations.com/werkstoffe/cu)) [V]. Fully dense at 28 bar N2 (https://doi.org/10.1007/s11666-007-9060-5) [P]. SPEE3D gives 95% IACS after annealing (https://spee3d.com/material/cup) [V]. As-sprayed Cu is brittle and needs an anneal (https://doi.org/10.1016/j.matdes.2021.109826) [P].
  - **Feed:** 5-50 µm powder (Koivuluoto 2010 thesis, Table 2, via coldsprayclub.minesparis.psl.eu) [P], which only a fine sieve cut of atomizer powder can meet.
  - **Power:** heaters of 17-47 kW (same thesis) [P]. LightSPEE3D draws 18 kVA on 400 V three-phase and needs 35 bar air ([SPEE3D](https://spee3d.com/product/lightspee3d)) [V].
  - **Gas:** helium costs about 23 times as much as N2 per ft³, which makes $800-8,000 per hour without recovery (estimate).
- **Low-pressure cold spray (Dymet 423).**
  - **Power and feed:** 3.3 kW on 1 x 220 V (about 15 A, over the 11 A available), shop air at 5-8 bar, 6-48 g/min ([Dymet](https://dymet.ee/?p=19)) [V].
  - **Density:** Cu porosity of 1.1-4.5% (https://doi.org/10.24425/amm.2021.135894) [P].
  - **Fit:** a coating and repair tool, not a dense-Cu route. Because nothing melts, blended powders do not alloy.
- **Additive friction stir deposition (MELD).**
  - **Pure Cu:** fully dense in open air, with 1-2 µm of surface oxide (https://doi.org/10.3390/met10111538) [P]. Friction-stir AM of Cu sheet reached 104% IACS (proxy, https://doi.org/10.1007/s40964-025-01008-5) [P].
  - **Fit:** it feeds bar, its resolution is tens of mm, and it needs tens of kW (estimate). Out of reach and off-mission.
- **Hybrid laser-arc.** A 150 W pulsed laser with 120-140 A TIG made pore-free CuCrZr with 200 °C preheat (https://doi.org/10.3390/coatings13071228) [P]. No pure Cu or CuNi/NAB results were found. It brings both laser and arc hazards for a stability gain, so it is not recommended.
- **Others.**
  - Supersonic laser deposition, a laser-assisted cold spray, gave nearly pore-free Cu against 3.37% porosity cold-sprayed (https://doi.org/10.15407/tpwj2016.02.03) [P].
  - Ultrasonic AM (foil) and electrochemical AM of Cu exist, with no figures relevant to Cu-Ni-Al-Fe-Mn alloys from powder.

---

## 5. Safety by route family

| Family | Main hazards | What it takes in CB 154 |
|---|---|---|
| Laser (IR, blue, green; powder or wire) | Class 4 beam, including diffuse reflections. 400-550 nm light is a photochemical retinal hazard ([OSHA](https://www.osha.gov/otm/section-3-health-hazards/chapter-6)) [G]. Cu back-reflection can damage the source. | An interlocked Class 1 enclosure (as the desktop LPBF chose, PR 294) and a Laser Safety Officer review. An open beam in a shared room is not an option. |
| Arc (GTAW, GMAW, CMT, PTA, micro-plasma) | UV/IR radiation; Cu fume (NIOSH REL and OSHA PEL 0.1 mg/m³, [NPG 0151](https://www.cdc.gov/niosh/npg/npgd0151.html)) and Ni fume; spatter (GMAW); Ar cylinders | Weld curtains, a fume arm at the torch and a hot-work permit. No laser paperwork. An argon tent also needs an O₂ monitor (estimate). |
| Ni-bearing powders and fume (CuNi, NAB) | Ni compounds are IARC Group 1 ([ATSDR](https://www.atsdr.cdc.gov/ToxProfiles/tp15-c7.pdf)). OSHA PEL 1 mg/m³ ([OSHA](https://www.osha.gov/chemicaldata/509)); NIOSH REL 0.015 mg/m³ ([NIOSH](https://www.cdc.gov/niosh/npg/npgd0445.html)) [G]. | Enclosed powder transfer, HEPA, P100 respirators and combustible-dust rules for fines (PR 245 survey, section 8). Never BeCu. |
| Cold spray | 20-50 bar gas, asphyxiation, noise, fine-powder overspray | A booth, a dust collector and a pressure-system review |
| Electron beam | X-rays, high voltage, vacuum | A shielded chamber and a radiation program |

---

## 6. Gaps, and the first experiments they suggest

- **PTA-powder Cu alloys.**
  - No published dense walls of NAB, CuNi or pure Cu. Searches left undone because the budget ran out: Chinese "plasma cladding" of bronzes, Polish PTA propeller repair, and the full text of the 316L/Ni graded 3DPMD paper.
  - **Experiment:** CuNi 90/10 and Al-bronze powder at 80-150 A on a Cu-alloy plate. Measure density by sectioning, composition by EDS/XRF, and powder efficiency by weighing.
- **Pure Cu %IACS for every powder route.** Not found for IR, blue or green powder DED; the 88% blue figure is unverified.
  - **Experiment:** eddy-current conductivity (as Cranfield did, with a Sigmacheck) on every Cu coupon, from both the TIG tent route and any powder route.
- **The Cranfield result is one conference paper.** Repeat it: TIG at 125-150 A with 99.99% Cu wire in a flexible Ar tent at under 800 ppm O₂. Build first on a steel plate as Cranfield did, then on a Cu plate, and measure %IACS against height.
- **Single-phase CMT and PTA supplies at 3-5 kVA** were not found. Confirm the CB 154 connection (section 2) before shopping.
- **Prices not found:** cold-wire feeders, TPS 400i CMT, TransTig and Dynasty 210 street prices, any Western PTA or micro-plasma unit, blue and green sources, and the MELD L3 (the "from $150k" figure is unverified).

## 7. Files

- `README.md`: this file.
- `routes.csv`: one row per route, 19 rows. Columns:
  - What it does: density, %IACS, bead, layer, min wall, rate in kg/h and cm³/h.
  - What it needs: atmosphere, feedstock and atomizer fit, cost, the motion and enclosure note.
  - Power: wall kVA, and whether it fits each budget.
  - Cooling, safety, evidence and source columns.
  - The kVA columns are the heat source's main-supply draw, with 0.55-0.7 kW of auxiliaries on a separate 120 V outlet. "Fits 7.6 kVA 3-phase" assumes a machine with a three-phase 400 V input; a single-phase machine can use only 2.5 kVA (line to neutral) or 4.4 kVA (line to line).
- `routes_data.py`: the route records, with sources, that build `routes.csv`.
- `build_tables.py`: builds `routes.csv` from them.
- `wall_power.py` and `wall_power.csv`: the wall-power model. Run `/tmp/venv312/bin/python custom-ded/routes/wall_power.py && /tmp/venv312/bin/python custom-ded/routes/build_tables.py`.
