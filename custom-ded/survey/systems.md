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

PLACEHOLDER-ANSWER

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
| Multi-beam blue LMD heads (Osaka Univ. JWRI with Shimadzu, 2018-2026) | Laser powder: powder fed down the center, several fiber-coupled 450 nm diodes converge from the sides. 2018: 3 × 100 W giving 300 W at the spot; 2026: 2 × 200 W BLUE IMPACT modules, 0.26 mm round or 0.56 × 0.26 mm top-hat spot | Not stated | Pure Cu coatings on stainless and aluminum; Cu circuits on AlN ceramic (in production with DOWA POWER DEVICE in 2026) | 0.1% porosity at 180 W (a related 445 nm head, Yamaguchi 2024); the top-hat spot roughly **doubled powder capture** | No layer at 60 W, whole-layer dilution at 180 W; the powder stream is wider than the small blue spots, so capture is low (36% at best in Yamaguchi 2024); single blue diodes lacked brightness, so beams were superposed; resistivity rose with power through surface oxidation (Ono 2021) | [U] https://resou.osaka-u.ac.jp/en/research/2018/20181030_1 ; [P] https://doi.org/10.20965/ijat.2026.p0411 ; [V] https://www.shimadzu.com/news/2026/tkxkjciu7hd9dqr1.html ; [P] https://doi.org/10.2351/7.0000322 |
| Blue wire LMD (Osaka Univ. JWRI, 2020 and 2024) | Laser wire (and earlier powder): 80 W blue through a 400 µm fiber (2020); 500 W blue with off-axis wire (2024) | Not stated | Pure Cu rod (2020); Cu layer on steel (2024) | 388 µm Cu layer with 22 µm dilution at 500 W | Wire sidesteps powder-capture loss; only conference abstracts are public, so the window and its failures are undocumented | [PP] https://doi.org/10.1117/12.3001994 ; [PP] https://doi.org/10.1117/12.2543119 |
| Blue blown-powder DED (UCSD, 2023) | Laser powder, 450 nm, 650 W (FormAlloy L-series with a Nuburu source, per PR 245) | Not stated | Pure Cu blocks | 99.6% at 1,000 mm³ | **The same parameters gave only 94.1% at 8,000 mm³**: heat builds up as the part grows | [P] https://doi.org/10.1016/j.jmapro.2022.11.064 |
| CMT+P WAAM of Cu wire (TU Bergakademie Freiberg, 2024) | Arc wire: Fronius TPS 5000 CMT+Pulse, 1.0 mm Cu1897 wire, pure Ar 14 L/min, 9 m/min wire, 5 mm/s travel | Not stated | Pure Cu beads on mild steel | 0.28% pore area | **Shortening the arc cut porosity from 3.98% to 0.28%** and reduced spatter (better gas cover of the pool); Cu's conductivity makes penetration hard and drives distortion and delamination | [P] https://doi.org/10.3390/app14209188 |
| Robotic GMAW WAAM of NAB (Univ. of Wollongong, 2016) | Arc wire, pulsed spray, 1.2 mm CuAl8Ni6 wire, 176-256 A | Not stated | NAB walls | "Fully dense" at **up to 5 kg/h** | Martensite in a narrow HAZ; hardness scatter in the first layer; power source, robot and gas flow not reported, so it is hard to reproduce | [P] https://doi.org/10.3390/ma9080652 |
| Twin-wire in-situ alloying (Wollongong GTAW, 2017; Wenzhou Univ. CMT, 2021) | Arc wire with a second, separately fed wire into the same pool (pure Cu + pure Al, or CuSi3 + AlSi5) | Not stated | Cu-9 at.% Al on Cu plate; Cu-6.5Al and Cu-6.5Al-1.2Si-0.5Mg walls | Cu-6.5Al: UTS 244 MPa, 33% elongation | Hardest step was opening a pool on a Cu plate; Al near the substrate is set by dilution; Si and Mg drifted between nominally identical builds; spatter is "a serious problem" for Cu-Al, hence CMT | [P] https://ro.uow.edu.au/eispapers1/656 ; [P] https://doi.org/10.1089/3dp.2020.0321 |
| Dual-wire, dual-arc Cu-Ni (IIT Bhilai, 2025) | Arc wire, separate Cu and Ni wires and arcs | Not stated | Dilute Cu-Ni and graded Cu/Cu-Ni | Best strength-conductivity balance below about 2% Ni | Cracks ran across layers in tension; doubles as an alloy-development tool | [PP] https://asm.confex.com/asm/imat2025/webprogram/Paper63549.html |
| CMT WAAM of NAB on brass (Shandong Univ. of Technology, 2021) | Arc wire, ArcMan600 system, CMT, 210 A, 19.4 V, Ar-30% He | Not stated | NAB walls | UTS 560-583 MPa, 43-60% elongation | Interlayer zones are the weak link; UTS falls as interlayer temperature rises from 100 to 300 °C | [P] https://doi.org/10.3389/fmats.2021.739542 |
| Open-source GMAW RepRap printer (Michigan Tech, 2013-2018) | Arc wire: Millermatic 190 MIG on a delta RepRap, later a CNC router kit; open firmware and slicer | **Under $1,200 including the welder** | None (steel; aluminum in related work) | About 1 mm resolution | About 30 min wait per layer on solid parts (heat accumulation); a stock polymer slicer is unsuitable for metal | [P] https://doi.org/10.3390/jmmp2010018 ; [G] https://3d.nih.gov/entries/3DPX-002088/2 |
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
  surface oxidized [P] https://doi.org/10.2351/7.0000322. NiO on elemental Ni powder became trapped porosity that a Cr
  getter did not cure; pre-alloyed low-oxygen powder did [P] https://doi.org/10.1007/s00170-019-03553-0. CuCr30 by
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
| CuNi 70/30 | Elemental blends porous, pre-alloyed powder nearly dense (L22); pulsed Cu-38Ni cladding dense with preheat (L23) | Blue 0.7-1 kW, weak interlayer fusion at low energy (PR 245) | CMT: no pores or cracks by optical microscopy, about 4.8 kg/h (W09) | Graded CuNi by bypass-current PAW, no numbers (W15) |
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
- **For NAB, the vendor bar is high.** Meltio's September 2026 datasheet claims 99.98% and UTS 678-691 MPa from wire at
  1 kW blue [V], up from the 565 MPa PR 245 quoted from the July version. A lab machine's NAB should be measured against
  that and against Fraunhofer IPK's over 99.8% from ultrasonic-atomized powder.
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

PLACEHOLDER-S3

## 4. Used-market snapshot

PLACEHOLDER-S4

## 5. Pages that blocked automated fetching

PLACEHOLDER-S5

## 6. Method and limits

PLACEHOLDER-S6
