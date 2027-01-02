# Copper DED survey, part 2: research builds, the published record and component prices

Prepared 2026-12-16 for issue 469 (the custom copper DED study). Web research only. No vendor was contacted and no quote
was requested, and no login, proxy or tunnel was used. Every price is a public list price, a marketplace or reseller
listing, a dealer's used listing, or is labeled as an estimate.

This extends the PR 245 survey (`equipment/printer-survey/ded-options.md`). That survey compared compact commercial DED
machines, set out the absorptivity physics, and collected the CuNi and NAB evidence. None of that is repeated here.

**Files in this folder**

- `systems.md` (this file): the findings, the research and lab-built systems, summaries of the three tables, and the
  pages that blocked automated fetching.
- `cu-ded-record.csv`: published copper DED results by route, with power, spot, speed, feed, shielding, density,
  conductivity, deposition rate and failure modes. Column `in_pr245` marks rows the PR 245 survey already cited.
- `component-prices.csv`: public price points for the parts of a lab-built machine.
- `used-market.csv`: used and surplus listings.

**Evidence labels** (as in PR 245, plus [T] and [B]): **[V]** vendor or vendor datasheet; **[D]** distributor, reseller
or marketplace listing; **[P]** peer-reviewed paper; **[PP]** preprint, proceedings or conference abstract; **[T]**
thesis; **[G]** government report or record; **[U]** university page; **[N]** trade press; **[B]** blog, forum or maker
project; **[I]** inference or estimate. In the CSVs the same letters appear without brackets in the `evidence` column.

---

## Answer first

### What this adds to the PR 245 survey

- **Research and lab-built systems** that deposited copper, with their components, stated costs and the failures they
  reported (Section 1, 13 systems plus 11 cross-cutting lessons).
- **A literature table of 67 copper DED results** across laser powder, laser wire, arc wire and plasma, 46 of them new
  (Section 2 and `cu-ded-record.csv`). New since PR 245: IR laser DED of CuCrZr and GRCop-42 with power and density,
  blue DED of pure Cu from 100 W to 3.5 kW, in-situ Cu-Al from two powders, and arc and laser-wire rows for pure Cu,
  CuCrZr, NAB, Al-bronze and Si-bronze.
- **Component prices for a lab build** (Section 3 and `component-prices.csv`): fiber, blue and green lasers, chillers,
  coaxial nozzles and heads, powder feeders, arc and plasma sources, cold-wire feeders, cobot cells, gloveboxes, O2
  monitors and laser safety, with an estimated bill of materials.
- **A used-market snapshot** (Section 4 and `used-market.csv`) and the pages that blocked automated fetching
  (Section 5), for a retry through the lab's tunnel.

### The five most important findings

1. **About 2 kW of IR covers every target alloy; the process window, not the power rating, is the constraint.**
   CuCrZr reached 99.99% relative density by IR laser DED at 1.1-2 kW in open air with only coaxial shielding (Univ. of
   Waterloo, a TruDisk 2000 on an ABB robot), which PR 245 listed as unproven. GRCop-42 reached 99.71% at 2.0 kW on a
   self-built rig, and pure Cu about 99.9% at 2 kW (RRCAT). Both new studies found an upper edge: balling below 1.1 kW
   and vaporization near 2 kW with little powder (CuCrZr); 98.5% at 1.5 kW and 96.2% at 2.5 kW (GRCop-42). Cu-rich
   Cu-Ni needed a 250 °C substrate preheat even at 1.2-1.8 kW. So a build should aim for about 2 kW with fine power
   control, bed preheat and a tilted head, not for more power or for blue [P → I].
2. **The laser is now the cheap part; heads, feeders, atmosphere and safety set the cost.** 1-2 kW Chinese fiber
   sources list at about $1,500-9,000 (MAX, Raycus, Reci) and complete 1.5 kW handheld welders, source and chiller
   included, at $3,500-4,500, against $27,000-28,000 for an IPG LightWELD 1500 XC. Blue costs about $60-160 per watt
   at 100-200 W, nothing at 250 W or more has a public price, and green is quote-only. Western DED heads and feeders
   publish no prices; Chinese ones run about $3,000-20,000 each. A new purified glovebox is about $23,500 (a used 2023
   one about $14,000) against $5,500-7,500 unpurified, and a ppm O2 monitor about $5,000. **Estimated core cost of a 2
   kW IR powder machine on the lab's own robot: about $35,000-111,000 before motion and integration**, against
   $44,000-70,000 for a Chinese laser-head-feeder kit and $300,000-1,200,000 all-in for the turnkey systems in PR 245
   [D/V → I].
3. **Arc wire is still the cheapest proven route for the naval alloys, and twin-wire feeding can vary composition.**
   CMT and pulsed GMAW have made near-dense CuNi 70/30 and 90/10 and dense NAB at an estimated 2.9-4.8 kg/h, and up to
   5 kg/h reported. A Fronius TPS 320i CMT package lists at $24,000-25,000 (rental about $1,500/month), refurbished
   CMT sources sell for $5,000-6,000, and cold-wire feeders cost about $200-6,000. Twin-wire Cu + Al, CuSi3 + AlSi5
   and Cu + Ni builds made alloys in situ, but chemistry drifted between builds and spatter troubled Cu-Al. Wire still
   cannot use the atomizer's powder, and laser wire NAB now has a 99.98% vendor benchmark (Meltio, 1 kW blue, local
   shielding) [P/V].
4. **The failures that sink copper builds are known and cheap to design out.** Back reflection and hot nozzle tips
   (tilt the head 10-15° and water-cool the tip with a thermocouple alarm); a powder stream wider than the spot (36%
   capture at best with small blue spots, doubled by a top-hat beam); heat accumulation (99.6% at 1,000 mm³ fell to
   94.1% at 8,000 mm³ at fixed parameters); oxidation (resistivity rose with power in open-air blue DED, and NiO on
   elemental Ni powder caused porosity); liquid copper cracking steel substrates; and, in low-cost rigs, z-height drift
   and HF arc-start interference [P].
5. **Conductivity and build atmosphere are the record's blind spots, which a lab machine could fill.** Only 2 of the
   67 rows report %IACS (CuCrZr WAAM, 79.0% after aging; CuCr30 laser DED, 43.9% as built), only one reports an O2 level
   (a vendor chamber at 50 ppm), and no laser DED of CuNi 90/10 was found. A machine that logs O2 in ppm and measures
   eddy-current %IACS on every coupon would make even routine builds publishable [P → I].

---

## 1. Research and lab-built systems that deposited copper

PR 245 covered turnkey machines. These are the rigs that universities and research groups built or assembled
themselves. Three of them printed no copper; they are kept as cost and failure baselines for a home build. No public
source gives a full bill of materials for a copper DED build; the only stated build costs are for the two open-source
arc printers (about $1,000-1,500) [P].

| System (group, year) | Route and source | Cost | Copper printed | Best result | Failures and lessons | Sources |
|---|---|---|---|---|---|---|
| Robot-mounted IR DED cell (Univ. of Waterloo, 2023) | Laser powder: TRUMPF TruDisk 2000 disk laser on an ABB IRB 140 robot, coaxial nozzle, 1.4 mm spot, **open air with local shielding** | Not stated | CuCrZr blocks on a Cu plate | **99.99% relative density** (XCT) at 1.1-2 kW, 4-8 mm/s, 4-8 g/min | Balling below 1.1 kW; vaporization at 1.8-2 kW when powder per length was low; lack of fusion at low power and speed; toolpath (zigzag, 90° rotation, rotating start point, radiused corners) controlled the defects | [P] https://doi.org/10.3390/jmmp7040151 |
| Self-built laser DED rig (Liu, Han, Sun, Zhao, 2025) | Laser powder, coaxial, 3.2 mm spot, 15 mm/s, 8.4 g/min, Ar 15 L/min | Not stated | GRCop-42 | **99.71%** at 2.0 kW; 98.53% at 1.5 kW; 96.15% at 2.5 kW | The window has two edges: fusion defects and interlayer cracks at 1.5 kW, round pores at 2.5 kW. **The head was tilted 10-15° from vertical to protect the laser from back reflection** | [P] https://doi.org/10.3390/cryst15060547 |
| Multi-beam blue LMD heads (Osaka Univ. JWRI with Shimadzu, 2018-2026) | Laser powder: powder fed down the center, several fiber-coupled 450 nm diodes converge from the sides. 2018: 3 × 100 W giving 300 W at the spot; 2026: 2 × 200 W BLUE IMPACT modules, 0.26 mm round or 0.56 × 0.26 mm top-hat spot | Not stated | Pure Cu coatings on stainless and aluminum; Cu circuits on AlN ceramic (put into practical use with DOWA POWER DEVICE in 2026, per Shimadzu) | 0.1% porosity at 180 W (a related multi-beam 445 nm head, Yamaguchi 2024); the top-hat spot roughly **doubled powder capture** | No layer at 60 W, whole-layer dilution at 180 W; the powder stream is wider than the small blue spots, so capture is low (36% at best in Yamaguchi 2024); single blue diodes lacked brightness, so beams were superposed; resistivity rose with power through surface oxidation (Ono 2021) | [U] https://resou.osaka-u.ac.jp/en/research/2018/20181030_1 ; [P] https://doi.org/10.20965/ijat.2026.p0411 ; [V] https://www.shimadzu.com/news/2026/tkxkjciu7hd9dqr1.html ; [P] https://doi.org/10.2351/7.0000322 |
| Blue wire LMD (Osaka Univ. JWRI, 2020 and 2024) | Laser wire (and earlier powder): 80 W blue through a 400 µm fiber (2020); 500 W blue with off-axis wire (2024) | Not stated | Pure Cu rod (2020); Cu layer on steel (2024) | 388 µm Cu layer with 22 µm dilution at 500 W | Wire sidesteps powder-capture loss; only conference abstracts are public, so the window and its failures are undocumented | [PP] https://doi.org/10.1117/12.3001994 ; [PP] https://doi.org/10.1117/12.2543119 |
| Blue blown-powder DED (UCSD, 2023) | Laser powder, 450 nm, 650 W (FormAlloy L-series with a Nuburu source, per PR 245) | Not stated | Pure Cu blocks | 99.6% at 1,000 mm³ | **The same parameters gave only 94.1% at 8,000 mm³**: heat builds up as the part grows | [P] https://doi.org/10.1016/j.jmapro.2022.11.064 |
| CMT+P WAAM of Cu wire (TU Bergakademie Freiberg, 2024) | Arc wire: Fronius TPS 5000 CMT+Pulse, 1.0 mm Cu1897 wire, pure Ar 14 L/min, 9 m/min wire, 5 mm/s travel | Not stated | Pure Cu beads on mild steel | 0.28% pore area | **Shortening the arc cut porosity from 3.98% to 0.28%** and reduced spatter (better gas cover of the pool); Cu's conductivity makes penetration hard and drives distortion and delamination | [P] https://doi.org/10.3390/app14209188 |
| Robotic GMAW WAAM of NAB (Univ. of Wollongong, 2016) | Arc wire, pulsed spray, 1.2 mm CuAl8Ni6 wire, 176-256 A | Not stated | NAB walls | "Fully dense" at **up to 5 kg/h** | Martensite in a narrow HAZ; hardness scatter in the first layer; power source, robot and gas flow not reported, so it is hard to reproduce | [P] https://doi.org/10.3390/ma9080652 |
| Twin-wire in-situ alloying (Wollongong GTAW, 2017; Wenzhou Univ. CMT, 2021) | Arc wire with a second, separately fed wire into the same pool (pure Cu + pure Al, or CuSi3 + AlSi5) | Not stated | Cu-9 at.% Al on Cu plate; Cu-6.5Al and Cu-6.5Al-1.2Si-0.5Mg walls | Cu-6.5Al: UTS 244 MPa, 33% elongation | Hardest step was opening a pool on a Cu plate; Al near the substrate is set by dilution; Si and Mg drifted between nominally identical builds; spatter is "a serious problem" for Cu-Al, hence CMT | [P] https://ro.uow.edu.au/eispapers1/656 ; [P] https://doi.org/10.1089/3dp.2020.0321 |
| Dual-wire, dual-arc Cu-Ni (IIT Bhilai, 2025) | Arc wire, separate Cu and Ni wires and arcs | Not stated | Dilute Cu-Ni and graded Cu/Cu-Ni | Best strength-conductivity balance below about 2% Ni | Cracks ran across layers in tension; doubles as an alloy-development tool | [PP] https://asm.confex.com/asm/imat2025/webprogram/Paper63549.html |
| CMT WAAM of NAB on brass (Shandong Univ. of Technology, 2021) | Arc wire, ArcMan600 system, CMT, 210 A, 19.4 V, Ar-30% He | Not stated | NAB walls | UTS 560-583 MPa, 43-60% elongation | Interlayer zones are the weak link; UTS falls as interlayer temperature rises from 100 to 300 °C | [P] https://doi.org/10.3389/fmats.2021.739542 |
| Open-source GMAW RepRap printer (Michigan Tech, 2013-2018) | Arc wire: Millermatic 190 MIG on a delta RepRap, later a CNC router kit; open firmware and slicer | **About $1,000 including the welder** (stated as under $1,200) | None (steel; aluminum in related work) | About 1 mm resolution | About 30 min wait per layer on solid parts (heat accumulation); a stock polymer slicer is unsuitable for metal | [P] https://doi.org/10.3390/jmmp2010018 ; [G] https://3d.nih.gov/entries/3DPX-002088/2 |
| Low-cost GTAW gantry (Cal State LA, 2021) | Arc wire: Everlast 150 TIG on an open-source Cartesian gantry, Arduino/Marlin, front wire feed | **About $1,000** without computer and gas | None (steel, Inconel 718) | 25-30 layer walls | HF arc start made steppers drop commands and once left the arc on; ABS mounts softened; humping grew with z-height drift, so the authors call for closed-loop height control | [P] https://doi.org/10.3390/jmmp6010003 |
| Lab-built dual powder feeder (Kahramanmaras Sutcu Imam Univ., 2025) | Feeder for laser powder DED, two channels | Not stated | None (Ti-6Al-4V, Zr, IN625) | n/a | After calibration the delivered rate was still 2.9-28.8% off the set point, worst at low flow | [P] https://doi.org/10.55546/jmm.1675925 |

**Cobot-mounted DED.** No published UR- or CRX-mounted CMT or Meltio Engine build on a copper alloy turned up before
the search budget ran out (Section 6). The nearest data points are Mines' UR10e with a Fronius TPS 400i CMT (PR 245) and
the Waterloo ABB IRB 140 laser cell above. Packaged cobot welding cells list at $95,000-140,000 all-in (Vectis) [V], and
a Meltio robot cell was quoted in trade press at "below 300,000 dollars ex-works" in 2023 [N] (rows in
`component-prices.csv`).

**Cross-cutting failure lessons**

- **Nozzle clogging starts with reflected energy and a hot tip.** A DMD nozzle patent says powder melted by reflections
  "may back up into the nozzle" and that clogging is "due to the nozzle tip experiencing too high of an operating
  temperature"; its fix is thermocouples on the tips with an alarm or shutdown [G]
  https://patents.google.com/patent/US6423926B1/en. Copper reflects most 1 µm light, so plan water-cooled tips and tip
  thermocouples from the start [I].
- **Back reflection: tilt the head.** The self-built GRCop-42 rig tilted its head 10-15° from vertical to protect the
  laser [P] https://doi.org/10.3390/cryst15060547. A blue single-track study traced track meandering and distortion to
  obstructions in the optical path [P] https://doi.org/10.1007/s00170-022-09388-6.
- **Match the powder focus to the spot before buying power.** A top-hat spot doubled capture at 90-150 W [P]
  https://doi.org/10.20965/ijat.2026.p0411; the best blue multi-beam result caught only 36% of the powder [P]
  https://doi.org/10.1007/s00170-024-14789-w.
- **The copper window is narrow at both ends, in IR as in blue.** CuCrZr: balling below 1.1 kW, vaporization at
  1.8-2 kW with little powder [P] https://doi.org/10.3390/jmmp7040151. GRCop-42: density peaked at 2.0 kW and fell at
  1.5 and 2.5 kW [P] https://doi.org/10.3390/cryst15060547. Graded Cu-Ni at 1.2-1.8 kW still needed a 250 °C substrate
  preheat [P] https://doi.org/10.3390/jmmp8020054. So the laser needs fine power control and the bed needs preheat, not
  just a high power rating [I].
- **Heat builds up as parts grow.** 99.6% at 1,000 mm³ became 94.1% at 8,000 mm³ with the same parameters [P]
  https://doi.org/10.1016/j.jmapro.2022.11.064; NAB walls lost strength as interlayer temperature rose [P]
  https://doi.org/10.3389/fmats.2021.739542. Budget for interlayer dwell, temperature logging or closed-loop power [I].
- **Oxidation costs conductivity, not only density.** Blue-DED Cu rods grew more resistive at higher power because the
  surface oxidized [P] https://doi.org/10.2351/7.0000322. Oxygen from NiO on elemental Ni powder became trapped gas
  porosity; blends using a Ni-Si-B pre-alloyed powder worked [P] https://doi.org/10.1007/s00170-019-03553-0. CuCr30 by
  laser DED reached only 43.9% IACS as built [P] https://doi.org/10.3390/jmmp8020054.
- **Shielding geometry matters as much as gas choice.** A shorter arc cut porosity by more than ten times [P]
  https://doi.org/10.3390/app14209188, and the low-cost open-air GTAW build recommends an inert enclosure for sensitive
  alloys [P] https://doi.org/10.3390/jmmp6010003.
- **Copper on steel can crack the steel.** At high heat input, liquid Cu from NAB entered the grain boundaries of 316L;
  lower heat input, or an Inconel 625 buffer, avoided it. Pure Cu on 316L used a Ni-alloy interlayer [P]
  https://doi.org/10.3390/jmmp8020054 ; [P] https://doi.org/10.1016/j.jmst.2020.11.048.
- **In-situ alloying drifts and has hard limits.** Twin-wire Si and Mg varied between builds [P]
  https://doi.org/10.1089/3dp.2020.0321. Cu-Al made from two pre-alloyed powders was sound from 6 to 12 wt% Al but the
  14 wt% deposit fractured [P] https://doi.org/10.1016/j.jmrt.2025.01.077.
- **Low-cost electronics fail first.** HF arc starts disrupted steppers and once left the arc on; printed mounts softened
  near the torch [P] https://doi.org/10.3390/jmmp6010003. Use lift-arc or GMAW/CMT starts, shielded wiring and metal
  mounts [I].
- **A home-built powder feeder needs per-powder calibration** and should run in the upper part of its range [P]
  https://doi.org/10.55546/jmm.1675925.

## 2. The published record, by alloy and route

`cu-ded-record.csv` has **67 rows: 46 new and 21 that PR 245 already cited** (several of those now with more numbers).
By route: 38 laser powder (including one pulsed cladding study), 6 laser wire, 22 arc wire (18 GMAW/CMT, 4 GTAW) and
1 plasma. By evidence: 55 peer-reviewed [P], 7 proceedings or abstracts [PP], 4 vendor datasheets [V] and 1 thesis [T].
Rows `L01`-`L38` are laser powder; `W01`-`W29` are wire, arc and plasma. "nr" means not reported (or not readable
without the paywalled full text).

**Best result by alloy and route** (relative density unless stated; details and links in the CSV)

| Alloy | Laser powder | Laser wire | Arc wire (GMAW/CMT/GTAW) | Plasma |
|---|---|---|---|---|
| Pure Cu | IR 2 kW: about 99.9% (L01). Blue 650 W: 99.6% at 1,000 mm³ but 94.1% at 8,000 mm³ (L02). Blue 180 W multi-beam: 0.1% porosity, 36% capture (L03). Blue 3.5 kW: 62.84 mm²/s cladding, no significant pores (L09). Green 515 nm: physics only (L10) | Blue 500 W: a 388 µm layer with 22 µm dilution; no bulk part (W04) | CMT+Pulse: about 99.7% (estimated from 0.28% pore area), about 3.8 kg/h (W01). CMT thin walls, UTS 310 MPa (W05) | None found |
| CuCrZr | **IR 1.1-2 kW, open air: 99.99% (L14)**; surface-treated powder: "near fully dense" (L15) | Meltio blue 1-1.4 kW: 384-386 g/h at 1 kW, density left blank, readiness "Develop" (W20, [V]) | **79.0% IACS** after solution anneal and aging (W06); laser-assisted TIG: no pores or cracks (W07) | None found |
| GRCop-42 | **2.0 kW: 99.71%** on a self-built rig (L18); NASA blown powder: under 0.1% porosity (L17); 1 kW fiber: 500-950 W window (L20) | None found | None found | None found |
| CuNi 70/30 | Elemental Ni blends porous (NiO), Ni-Si-B pre-alloyed blends worked (L22); pulsed Cu-38Ni cladding dense with preheat (L23) | Blue 0.7-1 kW, weak interlayer fusion at low energy (PR 245) | CMT: no pores or cracks by optical microscopy, about 4.8 kg/h (W09) | Graded CuNi by bypass-current PAW, no numbers (W15) |
| CuNi 90/10 | **None found** | **None found** | CMT: small microporosity at wall edges, about 2.9 kg/h (W10) | None found |
| NAB | Ultrasonic-atomized powder: over 99.8% (L29); five new 2022-2026 papers, mostly without density numbers in their abstracts (L30-L34) | **Meltio blue 1 kW: 99.98%, 341 g/h, UTS 678-691 MPa as printed (W18, [V])**; 9 kW IR hot wire: about 98.8%, about 1.7 kg/h (W12) | Pulsed GMAW: "fully dense" at up to 5 kg/h (W17); CMT on a robot: about 3.6 kg/h (W21); pulsed GMAW with ultrasonic vibration: no pores (W08) | MiniWAAM demo only (PR 245) |
| Al-bronze | InssTek DMT C95300: 98.9% (L36, [V]). **Cu-6 to 12 wt% Al made in situ from two powders, 14 wt% cracked (L26)**; Mn-Al bronze (L35) | None found | Twin-wire in situ Cu-Al (W03, W25, W27); CuAl8 (W24) | None found |
| Si-bronze | None found | None found | WAAM Cu-Si (W16); in situ Cu-6.6Al-3.2Si by twin wire (W28) | None found |
| Sn-bronze | CuSn10 on steel at 600-1100 W (L38); poor manufacturability at 0.3-0.5 kW average on an InssTek MX-1000 (L37) | None found | None found | None found |
| Other Be-free | CuNi2SiCr on NAB: micropores cut strength (L25); CuCr30: **43.9% IACS** as built (L28) | | | |

Row IDs refer to `cu-ded-record.csv`.

**What the record says for a lab build**

- **IR power of about 2 kW is the useful target.** The new CuCrZr and GRCop-42 results both sit between 1.1 and
  2.0 kW, and pure Cu reached 99.9% at 2 kW. Both new studies found an upper edge too (vaporization or pores at 1.8-2.5
  kW), so power control and preheat matter as much as the rating [P → I].
- **Blue is not needed for the target alloys.** Its advantages in the record are efficiency (99.6% at 650 W; 0.1%
  porosity at 180 W) and very low dilution in coatings, not access to alloys IR cannot reach [I].
- **For NAB, the vendor bar is high.** Meltio's September 2026 ERCuNiAl datasheet gives 99.98% relative density
  (largest pore 70 µm) at 341 g/h from 1.0 mm wire at 1 kW blue with local shielding, and as-printed UTS 678-691 MPa,
  YS 291-331 MPa and 26% elongation [V]. In that datasheet, 565 MPa / 255 MPa / 32% is the wrought ASTM B283 reference
  column, so the 565 MPa "as-printed" figure in PR 245 probably came from the reference column of the July version
  [I]. A lab machine's NAB should be measured against these numbers and against Fraunhofer IPK's over 99.8% from
  ultrasonic-atomized powder.
- **In-situ alloying from two pre-alloyed powders works over a useful range.** Cu-Al from CuNi2SiCr plus Al-Mg-Si
  powder was sound from 6 to 12 wt% Al (L26). With elemental Ni the oxide on the powder caused porosity (L22), so blends
  for the Cu-Ni-Al-Fe-Mn design space should use pre-alloyed or master-alloy powders [P → I].
- **Arc wire is fast.** Estimated rates of 2.9-4.8 kg/h for CuNi and NAB by CMT, against 0.2-0.9 kg/h for laser wire
  (Meltio) [P/V]. For 0.5 kg atomizer lots the laser routes' lower rates are not a limitation [I].

**Gaps in the published record** (searched until the shared search budget ran out, so "none found" is not proof of
absence)

- **Conductivity is almost never reported**: 2 of 67 rows give %IACS (CuCrZr WAAM 79.0% after aging; CuCr30 laser DED
  43.9% as built). No laser DED paper in the table reports %IACS for pure Cu.
- **Oxygen in the build atmosphere is almost never reported**: one row (Meltio's chamber, preconditioned to 50 ppm)
  gives a number. The Waterloo CuCrZr work was done in open air with coaxial shielding only.
- No laser DED of CuNi 90/10 by any route, no wire or arc GRCop, no arc Sn-bronze, and plasma results only for graded
  CuNi.

## 3. Component prices for a lab build

`component-prices.csv` holds every price point with its vendor, model, specification, listed price, date seen (all
2026-12-16), URL and evidence label. Western makers of DED heads and feeders (Precitec, Fraunhofer CMW's COAX nozzles,
FormAlloy, Powder Motion Labs, GTV, Medicoat, Commersald, WAAM3D, Meltio) publish no prices, so for those components
the cheapest public numbers come from Chinese and Indian marketplaces, which often show a teaser price for the
smallest configuration.

### 3.1 What each component costs

Prices are rounded to the nearest $500 in this table; the CSV has the exact listings.

| Component | Cheapest credible public price | Typical or Western price | Notes |
|---|---|---|---|
| **IR fiber source, 1-2 kW** (about 1070-1080 nm, multimode) | MAX MFSC-1500X, about $1,500 for 1-2 units [D] (may be a teaser price); Raycus RFL-C1000, $3,500-4,500 [D] | Raycus, MAX or Reci at 2 kW: $4,500-9,000 [D]; IPG YLR-1000 from a reseller, about $11,000 (search snippet, variant unclear) [D] | IPG lists no prices. A used 2020 IPG YLR-1000-K was offered at about $10,000 (Section 4) |
| **Complete 1.5-2 kW handheld laser welder** (source, chiller, controls) | $3,500-4,500 (STYLECNC, Raycus or MAX source) [V] | IPG LightWELD 1500 XC, $27,000-28,000 new [V]; $21,000-24,500 used [D] | A cheap donor for a source and its chiller, though the handheld gun is not a DED head [I] |
| **Chiller for 1-2 kW** | Hanli HL-1500, about $1,000 FOB China [D] | S&A CWFL-1500, about $2,000; CWFL-2000BN, $3,000-3,500 [D] | The study assumes building chilled water, which would replace this [I] |
| **Blue diode, 450 nm** | 100 W, 100 µm fiber, $6,000 (about $60/W) [D] | RPMC RPK445 (BWT-built), 100-200 W, $15,500-20,500 (about $100-160/W) [D] | **Nothing at 250 W or more has a public price** (BWT, Laserline LDMblue, HanWei, Sintec, RPMC, Agiltron). Nuburu has restarted its laser business through its Lyocon purchase [N] |
| **Green, 515-532 nm** | none | TRUMPF TruDisk 1020/2021/3022, quote only [V] | IPG's catalog green CW lasers are 200 W or less; no Chinese CW green price found |
| **Coaxial nozzle or cladding head** | Unnamed Chinese 8 kW head, about $4,000 (search snippet) [D]; generic Chinese heads $3,000-15,000 (marketplace reference range) [D] | Creed Engineering (India), about $14,500 [D]; Fraunhofer CMW COAX 8 (to 8 kW), Precitec YC52, FormAlloy, Greenstone, Huirui: quote only [V/U] | The Chinese heads with published specs are water cooled with a QBH fiber input [D] |
| **Laser + head + feeder kit, no motion** | Suzhou Saijia (3 kW Raycus), $44,000-70,000 FOB China [D] | n/a | A turnkey-ish benchmark for the laser chain |
| **Complete Chinese robotic cladding cell** | 3 kW system, $85,000 [D] | Whirling Machine LC-A016, $145,000-190,000 [D] | A 6 kW cell listed at $12,000-17,500 is implausible (a bait price) |
| **Powder feeder** | Generic Chinese laser-cladding feeders, $5,000-20,000 (marketplace reference range) [D] | Powder Motion Labs X3E/X3W/X2S, Greenstone GST-SF2, GTV, Medicoat: quote only [V]; Oerlikon Metco's Twin feeders were not checked (Section 6) | A lab-built two-channel feeder missed its set rate by 3-29% (Section 1) |
| **Pulse MIG / CMT source** | Used CMT sources, $5,000-6,000 (Section 4); new Fronius TransSteel 4000 Pulse package, about $11,000 (UK, ex VAT) [D] | **TPS 320i CMT package, MSRP $24,000-25,000** [V]; Lincoln Power Wave S500, about $16,500 [D]. A bare TPS 400i is about $5,500 and its Standard package about $9,500, but neither includes the Pulse or CMT software [D] | Fronius rents a TPS 400i for about $1,500/month, plus $26/day for CMT [V] |
| **AC/DC TIG source** | JASIC TIG 300P, about $500 (India) [D]; Fronius iWave 190i, $4,500 [D] | Miller Dynasty 300, $8,000; Dynasty 400, $12,500-22,000 [D] | |
| **Cold-wire feeder** (TIG or laser wire) | $176-618 (India and China marketplaces) [D] | Profax PX-20, $1,500-2,000; CK WF-5, $4,000-6,000 [D]; a laser wire feeder (India), $7,000 [D] | Jetline: quote only [V] |
| **Plasma** | Indian plasma welding sources, $500-9,500 (scope unverified) [D] | OTC Daihen WB-F300P, about $27,000 [D]; Commersald and WAAM3D: quote only [V] | Used plasma sources $2,500-8,500 (Section 4) |
| **Cobot welding cell** | Vectis "Super DIY", $75,000 [V] | Vectis standard, $95,000-140,000 [V]; Hirebotics UR8 Long cobot welder, $105,000 [V]; Meltio robot cell "below 300,000 dollars" (2023) [N] | The lab already owns UR12e arms |
| **Inert glovebox or enclosure** | Acrylic purge box (India), about $1,000 [D]; glove bag, about $500 [D] | Cleatech acrylic $5,500 or stainless $7,500, both without a purifier [V]; with a purifier to 10 ppm (India) about $23,500 [D]; Inert PureLab: quote only [V] | A used 2023 purified 4-port box works out at about $14,000 (a pair listed at $28,000); other used research boxes $2,000-40,000 (Section 4) |
| **O2 monitor** | Percent-level monitors, $500-3,000 [V] | ppm monitor (0-1000 ppm, ±50 ppm), about $5,000 [V] | ±50 ppm is marginal for a target under 100 ppm |
| **Laser safety** | Eyewear $26-200; interlock switch $199 [V] | Polycarbonate or glass windows up to about $2,500; portable curtain enclosure $6,500; laser welding booth $11,500-15,000 [V] | |

### 3.2 What the core of a lab-built machine would cost (estimate)

A 2 kW IR blown-powder machine on one of the lab's UR12e arms, priced from the rows above. Motion, controls, CAM, fume
extraction, integration labor and argon are not included. All figures are [I], summed from the listed prices.

| Item | Low | High | Basis |
|---|---|---|---|
| 2 kW fiber source | $4,500 | $9,000 | Raycus, MAX or Reci listings |
| Chiller | $0 (building chilled water) | $3,500 | S&A CWFL-2000BN |
| Coaxial head with collimating and focusing optics | $3,000 | $15,000 | Chinese cladding heads |
| Two powder feeders (for two-powder in-situ alloying) | $10,000 | $40,000 | 2 × the Chinese reference range |
| Inert enclosure | $5,500 | $23,500 | Unpurified Cleatech box up to a new purified box (India, 10 ppm); a used purified box was about $14,000 |
| ppm O2 monitor | $5,000 | $5,000 | Cleatech 0-1000 ppm |
| Laser safety: curtain enclosure, windows, interlocks, eyewear | $7,000 | $15,000 | Rockwell Laser Industries and IPG listings |
| **Total, before motion and integration** | **about $35,000** | **about $111,000** | |

For comparison: a Chinese laser-head-feeder kit is $44,000-70,000, complete Chinese robotic cladding cells are
$85,000-190,000, and PR 245 estimated $300,000-1,200,000 all-in for the turnkey systems it ranked. A wire-arc cell on the
lab's own robot would need a pulse or CMT source ($5,000-6,000 used, $11,000-25,000 new), one or two cold-wire feeders
(about $200-6,000 each), fume extraction and weld curtains, so roughly $10,000-35,000 before integration [I].

**Electrical load is a constraint in CB 154, not a cost.** The S&A CWFL-2000BN listing gives 4.07 kW consumption for the
chiller alone [D]. None of the laser listings gives the source's own draw; fiber lasers of this class are commonly
30-40% efficient at the wall, so a 2 kW source would draw roughly 5-7 kW at full power [I]. That is the reason to use
the building's chilled water rather than a chiller, and a number to confirm with the chosen vendor.

## 4. Used-market snapshot

`used-market.csv` lists used and surplus offers seen on 2026-12-16 on Surplus Record, LabX, Machineseeker, dealer sites
and eBay. eBay item pages and Machinio returned 403 to automated fetching, and many Machineseeker listings had already
been removed, so this is a thin, dated snapshot, not a market survey. Prices in euros and pounds were converted at the
rates in each row.

| What | Used price seen | Notes |
|---|---|---|
| IR fiber sources | IPG YLR-1000-K (2020), about $10,000 (Austria, listing since removed) [D]; a 2018 Gweike 5 × 10 ft fiber cutter with a 1 kW IPG source, $20,000 (US) [D] | A new-in-box Raycus RFL-C1000 on eBay Germany at about $14,000 is several times the new marketplace price |
| Handheld laser welders | IPG LightWELD 1500 XC, $21,000-24,500 (US dealers; most marked sold or archived) [D] | About $2,500-7,000 below new |
| Chillers | Lauda WKL 1000, $1,000; Haskris R550X, $5,500 (LabX) [D] | |
| Pulse MIG and CMT sources | Fronius TPS 4000 CMT (refurbished) and TPS CMT 2700/4000/5000 (ex-display), $5,000-6,000; older TransPuls Synergic units $2,000-4,500 (Germany and Austria) [D] | A used CMT source costs about a quarter of the new TPS 320i CMT package |
| Plasma sources | Fronius DPS 500, about $2,500; EWM Tetrix 400 Plasma (2003), about $3,000; a 2018 Fronius robotic plasma set, about $8,500 [D] | |
| Gloveboxes | A pair of 2023 VTI 4-port inert boxes with purifiers, $28,000 (about $14,000 each); GS Glovebox Mega 2 and MEGA3, $10,000-12,000; a 2016 "GB 1500", about $16,000; Coy dry box, $2,000; Terra Universal, about $2,000 [D] | Purifier status is unstated for most listings; check before counting on ppm-level O2 |
| DED heads, nozzles and powder feeders | **No used listing found** | Searches ended when the budget ran out; a retry should include used thermal-spray powder feeders (for example Sulzer Metco 9MP or Praxair 1264) [I] |

## 5. Pages that blocked automated fetching

These pages refused or defeated automated fetching on 2026-12-16 (HTTP 403, rate limiting, bot checks, JavaScript-only
pages, or redirects to a login or identity provider). None was retried through a proxy, tunnel or login, and no
captcha was attempted. A worker with the lab's tunnel may retry the first two groups; pages that redirect to a login
(Springer's identity provider, AliExpress, Weldstar) need an account and should be left alone. Where a price was taken
from a search snippet instead, the CSV row says so.

**Price, vendor and marketplace pages (49)**

- https://acceptance.reach.dog/shop/chinacnczone/products/bwt-1500w-cw15-fiber-laser-source-for-laser-welding-cleaning-cutting-machine-%E5%A4%8D%E5%88%B6 (TLS certificate mismatch)
- https://alleriastore.com/products/ipg-fiber-laser-source (429 rate limited)
- https://alleriastore.com/products/raycus-fiber-laser (429 rate limited)
- https://alleriastore.com/products/s-a-fiber-laser-water-chiller-cwfl-1500w (429 rate limited (snippet price USD 521 not recorded: single US-only unit, unverifiable))
- https://china.org.ru/product/1601230058084 (403)
- https://china.org.ru/product/1601243056909 (403 (search snippet showed $4,000 cladding head))
- https://dglanji.en.alibaba.com/product/62357203781-221844669/High_Power_Blue_Fiber_Coupled_450nm_45W_Fiber_Laser_for_CNC_Laser_Soldering_Machine.html (empty body (JS-only))
- https://langer-engineering.odoo.com/shop/ipg-laser-65 (500 Internal Server Error)
- https://m.indiamart.com/beamaticlaser/fiber-laser-source.html (429 rate limited)
- https://m.made-in-china.com/hot-china-products/Laser_Cladding_Powder_Feeder.html (redirects to www.made-in-china.com search (403), not followed)
- https://madeinchina.com/mall/show-1032675.html (403)
- https://madeinchina.com/mall/show-372126.html (403)
- https://mtixtl.com/collections/glovebox (429 rate limited)
- https://mtixtl.com/collections/glovebox/products.json (429 rate limited)
- https://mtixtl.com/collections/gloveboxes (429 rate limited (second attempt on MTI))
- https://rpmclasers.com/?p=25425 (403)
- https://store.cyberweld.com/products/miller-dynasty-400-tigrunner-907858001 (429 rate limited)
- https://www.alibaba.com/product-detail/3KW-Fiber-laser-cladding-machine-system_60123406458.html (empty page (JS-only); search snippet showed $85,000/set for a complete 3 kW machine)
- https://www.alibaba.com/product-detail/Raycus-1500W-Portable-Fiber-Laser-Equipment_1601043112137.html (empty body (JS-only))
- https://www.alibaba.com/showroom/laser-cladding-powder-feeder.html (empty page (JS-only))
- https://www.aliexpress.us/w/wholesale-laser-cladding-nozzle.html (redirects to login.aliexpress.com cookie sync (login flow, not followed))
- https://www.all-smt.com/smt-parts/moer-smt-parts/1119.html (403)
- https://www.arc-zone.com/profax-cold-wire?sort=1a (403)
- https://www.businesswire.com/news/home/20260120738380/en/NUBURU-Completes-Lyocon-Acquisition-Re-Establishing-a-Revenue-Generating-Blue-Laser-Platform-Addressing-a-%2420-Billion-Global-Industrial-Market (403)
- https://www.cloudraylaser.com/collections/fiber-cutting (429 rate limited (3 tries over ~10 min; stopped))
- https://www.cormak.pl/gb/product/1059-fibre-laser-source-raycus-1000w.html (403)
- https://www.dhgate.com/wholesale/laser+cladding+nozzle.html (fetch tool refused domain (blocked))
- https://www.directindustry.com/prod/bescutter-llc/product-4602225-2709275.html (403)
- https://www.directindustry.com/prod/jinan-lingxiu-laser-equipment-co-ltd/product-244016-2533339.html (403)
- https://www.ebay.com/itm/135129014715 (403)
- https://www.ebay.com/itm/336288111325 (403 (eBay item pages block fetch))
- https://www.ebay.com/itm/365231415252 (403)
- https://www.ebay.de/itm/127187791599 (403)
- https://www.edmundoptics.com/p/445nm-2w-fiber-coupled-laser/54186/ (403)
- https://www.equipt.com/listings/946342-new-ipg-lightweld-1500-xc-laser-welders-in-south-carolina (403)
- https://www.exapro.com/ (403)
- https://www.globalindustrial.com/p/s500-power-wave-advanced-process-welder-power-feed-84-ready-pak-550a-red (403)
- https://www.hybridmanutech.com/ (SSL handshake failure)
- https://www.kentek.com/ (403)
- https://www.machinetools.com/en/for-sale/582550-ipg-lightweld-1500-xc-10-meter-welding-machinery-other/spec_sheet (403)
- https://www.machinio.com/cat/glove-boxes (403)
- https://www.machinio.com/manufacturer/ipg-photonics (403)
- https://www.made-in-china.com/products-search/hot-china-products/Laser_Cladding_Nozzle.html (403)
- https://www.made-in-china.com/products-search/hot-china-products/Laser_Cladding_Powder_Feeder.html (403)
- https://www.msesupplies.com/products/teyu-fiber-laser-chiller (429 rate limited)
- https://www.newegg.com/p/2Z3-00M0-00024 (403)
- https://www.optoskand.com/ (redirects to coherent.com (Optoskand now part of Coherent))
- https://www.weldstar.com/power-wave-s500-advanced-process-welder--11 (price requires login)
- https://www.xtool.com/products/xtool-metalfab-laser-welder (429 rate limited)

**Literature pages (28)**

- https://aaltodoc.aalto.fi/items/7e381711-2949-49fe-9c3c-ade751a7d533 (Anubis bot-protection page (access denied))
- https://aminer.cn//pub/665fedc101d2a3fbfc05fb02/achieving-ultra-high-efficiency-in-directed-energy-deposition-of-pure-copper-on (empty page (JavaScript app))
- https://bib-pubdb1.desy.de/record/473030/files/Rodrigues_MatDes_2022.pdf (fetch returned empty content (no text))
- https://cjme.springeropen.com/articles/10.1186/s10033-022-00807-z (redirects to link.springer.com (IdP flow))
- https://doaj.org/article/1957c11835c64c6bbf8b72afce8bf06e (403)
- https://doaj.org/article/4fdd66bf9e964ee891131d1126ce414c (403 (details used only from the search-engine index snippet))
- https://doaj.org/article/535e4423f27f4daa9badf6bef7e535a2 (403)
- https://fis.tu-dresden.de/portal/en/publications/integration-of-pure-copper-to-optimize-heat-dissipation-in-injection-mould-inserts-using-laser-metal-deposition(cb60e90e-e14f-44a0-af7f-89d3a680f9e8).html (Anubis bot-protection page (access denied))
- https://link.springer.com/article/10.1007/s00170-020-05117-z (redirects to Springer IdP authorization (cookie/login flow))
- https://link.springer.com/article/10.1007/s00170-024-14789-w (redirects to Springer IdP authorization (cookie/login flow))
- https://link.springer.com/article/10.1007/s40964-025-01344-6 (Springer redirects to idp.springer.com authorization/cookie page (metadata read via Crossref instead; paper turned out to be EB-PBF, out of scope))
- https://link.springer.com/content/pdf/10.1007/s00170-020-05117-z.pdf (redirects to Springer IdP authorization (cookie/login flow))
- https://ouci.dntb.gov.ua/works/4L8YVKv4 (403)
- https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4123947 (403 (SSRN preprint of Miao et al. 2022 bypass-current PAW CuNi))
- https://par.nsf.gov/servlets/purl/10536579 (connection refused (ECONNREFUSED) on fetch)
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6480198 (browser verification (bot check) page instead of article)
- https://pub.confit.atlas.jp/en/event/lamp2025/presentation/4-02 (page renders empty to the fetch tool (JavaScript app); details used only from the search-engine index snippet)
- https://pub.confit.atlas.jp/en/event/lamp2025/presentation/8-01 (page renders empty to the fetch tool (JavaScript app))
- https://research.tees.ac.uk/en/publications/laser-directed-energy-deposition-based-additive-manufacturing-of--2/ (403)
- https://run.unl.pt/bitstreams/5a814136-0d18-4048-975d-bd1d4f4e7c06/download (Anubis proof-of-work bot check (RCAAP); not attempted further. NOVA Lisbon thesis on TIG-WAAM and hot-forging WAAM of pure Cu)
- https://run.unl.pt/entities/publication/aeac7dde-a63b-46fd-873f-dbcc8531b73e/full (Anubis bot-verification page (RCAAP))
- https://sam.ensam.eu/bitstream/10985/25641/3/PIMM_PAM_2024_NORDET.pdf (403)
- https://searchworks.jioinstitute.edu.in/articles/edo__ejs65947933 (timed out (no data for 30 s))
- https://www.ebi.ac.uk/europepmc/webservices/rest/PMC/PMC10890330/citations (500 server error)
- https://www.sciencedirect.com/science/article/pii/S2452321621004728 (403 (ScienceDirect; Govindaraj et al. 2021 NAB propeller, Procedia Struct. Integr. 34))
- https://www.sciencedirect.com/science/article/pii/S2772369023000038 (403)
- https://www.scientific.net/AST.148.47 (403 (Shah et al. 2024, CuAl8 WAAM, Adv. Sci. Technol. 148))
- https://www.theseus.fi/handle/10024/907781 (403)

**Not worth retrying:** 55 URLs returned 404 or 410 (removed listings or guessed category pages: alibaba.com,
boulder.craigslist.org, cmw.fraunhofer.org, dir.indiamart.com, greenstone-tech.com, handles.figshare.com, labx.com,
m.indiamart.com, m.made-in-china.com, machines4u.com.au, machineseeker.com, machineseeker.ie, machineseeker.nz,
oerlikon.com, osti.gov, reach.dog, shop.ipgphotonics.com, tolertek.en.made-in-china.com, virmer.com, werktuigen.com);
6 were PDFs too large or not text-readable for the fetch tool; 3 loaded but showed no price.

## 6. Method and limits

- **Who did what.** One coordinating session and four parallel helpers (research builds; wire, arc and plasma
  literature; laser prices; head, feeder, arc and glovebox prices) worked from WebSearch and WebFetch on public pages
  between 21:08 and about 21:50 UTC on 2026-12-16. Bibliographic details were checked against OpenAlex and Semantic
  Scholar records by DOI.
- **The search budget ran out early.** The web-search budget, 200 searches shared by every agent in the session (these
  helpers and the other workers on issue 469), was used up at about 21:14 UTC. After that, only pages already found,
  DOI lookups and the reference lists of fetched papers were used. Every "none found" in this file means "none found before the budget ran out", not "none exists". A
  follow-up session with a fresh budget should search: plasma/PTA copper builds; UR or CRX cobot + CMT on Cu alloys;
  open-source powder feeders run on Cu; IR laser DED of CuNi 90/10; Chinese powder-feeder and nozzle prices on pages
  that need a browser.
- **Prices.** About 15 price rows rest on a search-engine snippet because the page itself was blocked or has been
  removed; each says so in its `notes`. Marketplace prices (Made-in-China, Alibaba, IndiaMART) are often teaser prices
  for the lowest configuration; one complete 6 kW cladding cell at $12,000-17,500 is flagged as implausible. Prices in
  other currencies were converted at the rate stated in the row (1 EUR ≈ 1.08-1.17 USD, 1 GBP ≈ 1.27 USD, 1 USD ≈
  85 INR). Prices over $1,000 are rounded to the nearest $500 in prose; the CSVs keep the listed figures.
- **Asked for but not priced.** Hybrid Manufacturing Technologies (AMBIT heads): the site failed the TLS handshake.
  Kennametal heads and Oerlikon Metco Twin feeders: no product page was reached before the search budget ran out.
  IPG, Laserline, BWT (250 W and up), TRUMPF green, Precitec, Fraunhofer CMW, FormAlloy and Powder Motion Labs: pages
  reached, no public price. These are the first items for the vendor questions in PR 245, Section 9.
- **Not done.** No vendor was contacted, no quote requested, no account created, and no login, proxy or tunnel was
  used. No captcha or bot check was attempted; pages behind one are listed in Section 5.
- **Literature caveats.** Several rows rest on abstracts only, because the publisher pages blocked fetching; four rows
  (L22 parameters, L27, L28 and the review entries in Section 1) rest on the summaries in the review by Vahedi Nemani
  et al. (https://doi.org/10.3390/jmmp8020054). The NAB density in W12 and the pure Cu density in W01 are estimates
  derived in the row, not reported values.
