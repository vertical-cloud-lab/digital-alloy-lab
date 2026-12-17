# A rising powder-feed piston (dose chamber) instead of FT-1's vibrated hopper (issue 422)

**Recommendation: keep FT-1's vibrated hopper.** Don't add a dose chamber to FT-1, and don't draft one as a variant
yet, because it doesn't clearly win. Ronnie Guymon pointed out that the Concept Laser M2 in the Crabtree building
feeds this way: a pocket beside the bed rises by one dose, and the recoater sweeps that powder across the plate. It is
the usual feed on commercial machines (section 2), but on FT-1:

1. **It doesn't change the layer.** In the DEM, on the same strip at dose factor 2, the two feeds lay the same first
   layer within the spread between runs (section 3.3). Mean, and range, over the runs of each:

   | | Runs | Packing | Coverage | Holes > D50 | Solid laid (µm) | Dose delivered (mg/mm) |
   |---|---:|---:|---:|---:|---:|---:|
   | Chamber, loose fill | 3 | 0.178 (0.159–0.189) | 36 % (33–38) | 23 % (21–25) | 10.2 (9.2–11.1) | 0.485 (0.482–0.491) |
   | Chamber, tapped fill | 3 | 0.165 (0.135–0.188) | 33 % (26–37) | 26 % (20–36) | 9.1 (7.0–10.3) | 0.478 (0.402–0.527) |
   | Chamber, vibrated fill | 1 | 0.211 | 44 % | 13 % | 12.8 | 0.475 |
   | Hopper | 3 | 0.153 (0.125–0.175) | 31 % (26–35) | 28 % (23–33) | 8.4 (6.7–9.6) | 0.403 |
   | Hopper, pile 1.2 times as big | 2 | 0.193 (0.185–0.201) | 38 % (36–39) | 19 % (18–21) | 10.2 (9.7–10.7) | 0.484 (0.483–0.484) |

   Repeat runs of one case differ by 0.02–0.05 in packing, about as much as the feeds or the fills differ, so tapping
   the chamber doesn't help either. (One vibrated-chamber run laid the densest layer of any, 0.211;
   it needs repeating before it counts.) The loose chamber's mean is a little higher because a fresh chamber delivers about
   20 % more powder than its step raises: the cord digs into its top. Per mg delivered, the chamber and the hopper lay
   the same solid (21.0 and 20.8 µm per mg/mm), and a hopper pile 1.2 times as big lays
   0.193. So the edge is the bigger dose, not the feed, and a longer pulse gives the hopper the same. The cord
   shears either dose into a heap that loosens to the same packing, about 0.42: the chamber's slab starts at 0.53 and
   the hopper's pile at 0.44, and the slab is down to 0.43–0.45 within about 2 mm of travel, before the plate. Every
   study in section 2.3 also finds the layer looser than its supply. On the test strip the chamber's layer started
   thin over the plate's first mm, but with FT-1's 4 mm land it starts like the hopper's.
2. **It doesn't fit the T3 bed.** FT-1's recoater stage travels 152 mm, so a chamber can be at most 31 mm long along
   the stroke. The tensile-bar build then needs it 85 mm deep, which takes a sleeve through the box floor and a drive
   that has no room under the box (sections 4 and 6). The Ø40 bed's chamber, 30 × 42 mm and 25 mm deep, fits.
3. **It adds an axis, a seal and a pocket.** The axis is a third Zaber stage (about $3,000). The seal runs at
   200 °C, and patents report piston seals that leak and shed fibers (section 2.2). An argon bleed has to keep up
   with every step, and a 36 mm deep pocket has to be cleaned at every alloy change. The Ø40 concept costs about
   $4,500–5,500 and the T3 about $6,000–8,500 (section 6).
4. **It doesn't save powder or help the robot.** At dose factor 2 the chamber holds about what the hopper holds: 174 g
   against 164 g for the tensile bars, and 35 g against about 42 g on the Ø40 (#492 later ran the Ø40 hopper's walls
   up to 60 mm, ~59 g a fill, for a 15 mm build's 50 g; a chamber would need 35 mm of depth and ~30 mm of piston
   travel for that build, more than the X-VSR20A's 20 mm, `out/layout.md`). Neither can be filled from a bottle
   with the door at 21° (section 5; not re-run at the 25° it swings free to, issue 493). A lance from a bench-mounted arm reaches the hopper with at least 4 mm to spare and misses
   over the chamber by 4 mm on the way out. A chamber cartridge can't be swapped through the door (section 5.2).
5. **Its real advantage is a dose set by volume.** A step lifts the same volume whatever the lot. The hopper's dose
   depends on how the powder flows: each lot's pulse is set on the bench before its first build, and 316L runs free
   through the 1.5 mm slit, so a 316L build on the Ø40 needs the drawn shutter (#413, FT-1 README §3.3). EOS sells
   bottom-up dosing "to become independent of materials particle size distribution" (section 2.1). In the DEM, after the first stroke, the chamber delivered 0.92–1.00 times its step's volume from either fill (section 3.2).
   If per-lot calibration or free-running alloys become a burden, start from the Ø40 concept in
   [`out/cad/`](out/cad/README.md), on the Ø40 bed only.

The layer time doesn't separate them: a chamber adds 0.36 s a layer on the T3 and 0.09 s on the Ø40 (section 4).

![DEM: the same stroke from a dose chamber (top) and from FT-1's hopper pile (bottom)](out/dem/dose_spread_pair.gif)

*The same stroke at 40 mm/s with the same nominal dose: a dose chamber raised 120 µm (dose factor 2, top) and FT-1's
hopper pile (bottom). LAMMPS DEM, AlSi10Mg 20–75 µm, 3 mm silicone cord, 40 µm gap over the plate, 0.40 mm strip
periodic across. [mp4](out/dem/dose_spread_pair.mp4).*

| Folder or file | What it holds |
|---|---|
| [`precedents/`](precedents/) | Notes on machines and literature behind section 2 ([`machines.md`](precedents/machines.md), [`literature.md`](precedents/literature.md)) |
| [`dem/`](dem/) | Chamber fill ([`chamber_fill.py`](dem/chamber_fill.py)), dose and spread ([`dose_spread.py`](dem/dose_spread.py)), the video ([`video_pair.py`](dem/video_pair.py)) and the 20-layer cluster driver ([`multilayer.py`](dem/multilayer.py)); results in [`out/dem/`](out/dem/) |
| [`layout_time.py`](layout_time.py) | Where a chamber fits, its depth and dose for each build, and the layer time: [`out/layout.md`](out/layout.md) |
| [`mujoco/`](mujoco/) | The recoat sequence ([`sequence.py`](mujoco/sequence.py)) and robot access ([`robot_access.py`](mujoco/robot_access.py)); results in [`out/mujoco/`](out/mujoco/) |
| [`cad/`](cad/) | CadQuery concept ([`dose_chamber.py`](cad/dose_chamber.py)) and BOM ([`dose_bom.py`](cad/dose_bom.py)); results and design note in [`out/cad/`](out/cad/README.md) |
| [`cluster/`](cluster/README.md) | A ready-to-run ORC job: 20 layers with a melting part, chamber against hopper. Not started |
| [`edison/`](edison/) | The three literature queries. Not run: Edison returned 402, "Insufficient ACU Balance", on 2026-12-16 |

Every number below comes with a source link, the model that produced it, or the label "estimate". Repo issues and
PRs are cited by number.

## 1. The two feeds on FT-1

- **Today (PR 418, #413):** a hopper rides the recoater carriage just ahead of the 3 mm silicone cord. On the T3 bed
  it is 30 × 57 × 95 mm (~125 cm³, enough for the smallest load of 164 g, PR 339 §10.2); on the Ø40 it holds
  ~30 cm³. It feeds through a 1.5 mm slit, pulsed by a small vibration motor with the hopper parked, and the cord
  spreads the heap across the plate into the overflow (DEM in PR 355, doser in PR 354, bed and recoater in PR 400,
  two-sided recoat in PR 425).
- **The alternative:** a pocket in the well block on the cord's starting side, 4 mm from the plate, with a piston that
  rises by one dose each layer. The cord, parked behind the pocket, sweeps the raised powder over the pocket's front
  lip, across the land and the plate, and into the overflow. The dose factor (DF) is the raised volume over the
  layer's volume: DF = δ·A_chamber / (t·A_plate). Commercial machines run 1.5–2.5 (section 2.2).

## 2. Precedents

Manual searches by three research passes (Edison was out of credit, 402), on 2026-12-16. "Search summary" marks a
fact seen only in a search engine's summary because the page blocked the runner; treat those as unconfirmed. Full notes: [`precedents/machines.md`](precedents/machines.md) and [`precedents/literature.md`](precedents/literature.md).

### 2.1 Which machines feed from a rising dose chamber

| Feed | Machines (with a source) |
|---|---|
| **Rising dose chamber beside the bed** | EOS M 270 "dispenser": "the build platform drops down by the thickness of one layer, the powder dispenser bin rises by a set amount, and the recoating blade moves" ([NIST TN 1801](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1801.pdf)); EOS M 280 ([OSTI 3387954](https://www.osti.gov/servlets/purl/3387954)); Concept Laser Mlab, "the build chamber with dose chamber" ([TCT](https://www.tctmagazine.com/xs-lasercusing-for-new-users/)); AconityONE, "a dosing factor of 1.8 which means the supply platform moves upward by 54 µm each layer" ([doi 10.1016/j.addma.2021.102116](https://doi.org/10.1016/j.addma.2021.102116)); Aconity's patent ([US 11,331,849 B2](https://patents.google.com/patent/US11331849B2/en)); Renishaw's reduced build volume insert, with a dosing piston larger in section than the build ([US 11,541,459 B2](https://patents.google.com/patent/US11541459B2/en)); Xact Metal's patent, "pushed by the recoater bulb 239 from the feed cylinder 107" ([US 10,758,979 B2](https://patents.google.com/patent/US10758979B2/en)), probably its smallest machine, the XM200C/G with a 127 mm cube build (taken here as the XMini; no machine document confirms the feed); NIST's AMMT, a 150 × 150 × 180 mm feed bed ([SFF 2015](https://utw10945.utweb.utexas.edu/sites/default/files/2015/2015-42-Vlasea.pdf)); RPI's research machine ([SFF 2019](https://utw10945.utweb.utexas.edu/sites/default/files/2019/002%20An%20Open-Architecture%20Multi-Laser%20Research%20Platform.pdf)); OpenSLS, polymer ([PLOS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC4739701)). Search summaries only: TRUMPF TruPrint 1000–5000 supply cylinders, 3D Systems ProX DMP 100–300 "feeding piston", Farsoon FS121M, Sharebot MetalONE, AconityMICRO, and the AconityMIDI, where "the powder for each layer comes from a supply cylinder that moves vertically" and a powder feeder allows builds "from minimal powder quantities (e.g., 20 cm3)" ([Metal AM](https://www.metal-am.com/articles/using-the-six-sigma-method-to-optimise-metal-powder-spreading-in-pbf-lb/), [AMAZEMET](https://www.amazemet.com/aconity-midi-lpbf-system-in-amazemets-rd-facility)). EOS's M 300-4 offers both: "Bottom-up dosing to become independent of materials particle size distribution" or "automated, top dosing" ([3dprinting.com](https://3dprinting.com/news/eos-unveils-m-300-4-dmls-printer-with-specs/)). |
| **From above (top hopper, silo or doser)** | Renishaw AM250/AM400, "External powder hopper allows additional material to be added mid-process" ([TWI](https://www.twi-global.com/pdfs/equipment-factsheets/1502-Renishaw-SLM.pdf)), and the RenAM 500 dosing silo ([manual](https://manualslib.com/manual/2522367/Renishaw-Renam-500q.html?page=100)); AddUp FormUp 350 ([AddUp](https://addupsolutions.com/3d-printed-parts-inside-addup-machines/)); Eplus3D EP-M400S, which moved to a top hopper ([3D ADEPT](https://3dadept.com/eplus3d-launches-a-customizable-metal-3d-printing-machine-with-enhanced-options/)); Xact Metal XM300G, "hopper dosing mechanism" ([3DPI](https://3dprintingindustry.com/news/xact-metal-launches-xm200g-%C2%B5hd-printer-introduces-new-powders-and-confirms-xm300g-progress-246484/)); Matsuura LUMEX, a 12 L to 29 L hopper ([Matsuura](https://www.matsuura.co.jp/english/main/wp-content/uploads/2022/10/20221025_LUMEX-Avance-25_Upgrade_PressRelease.pdf)); the open-source DTU OpenAM-PBF (a rotary "Dispenser drum", [GitHub](https://github.com/DTU-OpenAM/OpenAM-PBF)) and TUM reAM250, whose top doser refills a reservoir on the recoater carrier ([GitHub](https://github.com/DavidWenzler/reAM250)). |
| **Hopper riding on the recoater, as FT-1** | SLM Solutions' patent, a storage on the applicator for each direction ([US 10,046,520 B2](https://patents.google.com/patent/US10046520B2/en)); Sodick's, "the recoater head 3 includes a material storage box 32" ([US 2017/0014905 A1](https://patents.google.com/patent/US20170014905A1/en)); TUM reAM250's carrier reservoir; PSI's miniSLM, "the powder reservoir is translated across the build plate" ([PSI](https://www.psi.ch/de/smam/operando-xray-diffraction-and-imaging)); the LLNL/SSRL auger reservoir ([OSTI 1880936](https://www.osti.gov/servlets/purl/1880936)); UCL's ISOPR, "a vibration assisted gravity-fed powder hopper" ([UCL](https://discovery.ucl.ac.uk/id/eprint/10099081/1/J0008_2020.%20Chen_Applied_Mat_Today_as_accepted%20200330.pdf)); Velo3D's dispenser ahead of its blade ([Velo3D](https://www.velo3d.com/sapphire)). |
| **Cartridge or exchangeable module** | One Click Metal MPRINT (five supply cartridges) and its LAB module ([brochure](https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf)); DMG MORI's rePLUG ([DMG MORI](https://us.dmgmori.com/products/machines/additive-manufacturing/powder-bed/lasertec-12-slm)); Concept Laser's M LINE dose module ([Colibrium](https://www.colibriumadditive.com/printers/l-pbf-printers/m-line)). |

**The Concept Laser M2 itself.** No page we could read describes its dose chamber. Its "dose factor" setting and Concept
Laser's patents ("a (vertically) moveable supported dosing table", [US 11,167,352 B2](https://patents.google.com/patent/US11167352B2/en))
fit Ronnie's description. One search summary of a Concept Laser deck says operators "typically use a high feed
factor (200%)" and that "Feed factor 100% causes lack of powder behind the part".

**Closest in size to FT-1:** One Click Metal's LAB module: "Build Plate (LxB): 78mm x 53mm", "Build Height: 90mm at
1,5 times dosing" ([brochure](https://www.cadmicro.com/wp-content/uploads/OneClickMetal_Brochure_2024.pdf)). Its
powder supply isn't described.

### 2.2 Design details

- **Dose factor.** EOS M 270 settings in NIST's round robin: "Minimum charge amount: 150 %", "Maximum charge amount:
  200 %", "Dosing boost amount: 300 %" ([NISTIR 8100](https://doi.org/10.6028/NIST.IR.8100)). NIST's guidance:
  rise "by twice the amount of the layer thickness", and "2.25x or 2.5x" for large exposed areas
  ([TN 1801](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1801.pdf)). AconityONE: 1.8. MIT's piston
  testbeds: "4 times the nominal amount" ([arXiv:2209.04303](https://arxiv.org/abs/2209.04303)). GE: "overdosing is
  the preferred method to prevent short feeds" ([US 11,638,959 B2](https://patents.google.com/patent/US11638959B2/en)).
- **Chamber against build.** The M 270's "dispenser platform has a slightly smaller area than the build platform";
  Renishaw's insert makes the dosing section larger. Aconity's patent says equal supply and build reservoirs give a
  part only "approximately to half" the height, so it adds a gravity chute that refills during the build. NIST's
  AMMT feed bed is 150 × 150 × 180 mm against a 150 × 250 × 90 mm build bed.
- **Seals and leakage.** No maker publishes its piston seal. Freemelt: "an elastomer, a textile felt or a braided
  rope", and "often problems with powder leakage due to a defective seal" ([US 11,214,004 B2](https://patents.google.com/patent/US11214004B2/en)).
  Boeing: "loose powder will tend to drop past the ring", which "can cause the ring to shed fibers onto the powder bed"
  ([US 11,897,032 B2](https://patents.google.com/patent/US11897032B2/en)). TRUMPF: oversize metal rings make "the
  activation of the piston ... very sluggish", and ceramic fiber is "non-resilient" ([US 11,428,319 B2](https://patents.google.com/patent/US11428319B2/en)).
  DTU's OpenAM uses a "Ceramic seal", NIST's AMMT a "spring/felt seal assembly". FT-1's plate already uses a fiberglass
  rope wiper.
- **Filling and refilling.** EOS M 270: lower the platform, pour slowly, then "the metal powder must be compacted by
  pressing down on the powder with the non-sparking tool" (NIST used a brass plate), and scrape the sooty top before
  sieving; the round robin loads enough "to achieve a complete build without the need to refill". TruPrint 1000: "The
  supply cylinder can be filled outside the machine during production." Aconity: a gravity chute "during ongoing
  operation".

### 2.3 Literature: packing, uniformity and part quality by feed

- **Supply packing of this powder.** AlSi10Mg (D50 35–42 µm): apparent 1.41–1.45, tapped 1.53–1.65 g/cm³, Hausner
  1.09–1.14, and "No flow" through Hall and Carney funnels ([Marinucci et al. 2022](https://doi.org/10.3390/ma15217565)).
  This repo uses Kraner et al. 2020's 1.40 and 1.50 g/cm³ (φ 0.52 and 0.56).
- **The layer is looser than the supply, whatever the supply.** "it is inevitable to deposit a powder layer with a lower
  packing fraction than the initial powder heap" ([Fouda and Bayly 2020](https://doi.org/10.1007/s10035-019-0971-x),
  DEM). In a piston-fed DEM, a 62% reservoir gave a 61% layer for non-cohesive powder, and 54% gave 46% for cohesive
  powder ([Meier et al. 2019](https://doi.org/10.1016/j.jmatprotec.2018.10.037)). A column pushed up by a piston
  reached the same packing, about 62.5%, "starting from a dense or a loose packing" ([Ovarlez et al. 2001](https://doi.org/10.1103/PhysRevE.64.060302),
  steel beads). **No study varies the supply's compaction and measures the layer**, and none measures density against
  depth in an LPBF supply chamber or hopper.
- **Piston-fed beds are not uniform either.** EOS M290, Hastelloy X: front, middle and back relative density 66.4,
  55.8 and 52.4% along the blade's travel, put down to "the variation in the powder volume accumulated ahead of the
  recoater"; parts went from 99.86% dense and 7.2 µm rough at the front to 99.79% and 8.6 µm at the back
  ([Ali et al. 2018](https://doi.org/10.1016/j.matdes.2018.06.030)). The Aconity MIDI+'s "displacement-fed recoaters"
  leave a size gradient along the stroke, D50 29.7 to 33.3 µm ([UTEP, SFF 2025](https://utw10945.utweb.utexas.edu/sites/default/files/2025/29%20Effects%20of%20Induced%20Powder%20Bed%20Feedstock%20Particl.pdf)).
- **Dose factor and the effective layer.** On an EOS M290 with IN718, dose factors of 100, 170 and 200% had "no
  influence on the effective powder layer height"; over a part the powder layer measured 158 µm for a 30 µm step
  (5.3×), 58% of it from spatter and denudation ([EOS/KIT 2021](https://doi.org/10.1016/j.jmatprotec.2021.117305)).
  NIST computes the steady effective layer after about twelve layers ([AMS 100-17](https://doi.org/10.6028/NIST.AMS.100-17)).
- **Part quality by feed: no comparison found.** No study compares parts made from a piston and from a hopper. A
  denser layer "did not positively influence the part density" (Concept Laser M2, 316L and AlSi10Mg;
  [Haferkamp et al. 2021](https://doi.org/10.3390/met11030418)). Humid storage lowers AlSi10Mg part density
  ([Riener et al. 2021](https://doi.org/10.1016/j.addma.2021.101896)), and that applies to either feed.

## 3. DEM

PR 355's spreading DEM, run as PR 425 runs it (`analysis/powder/deposit/`): LAMMPS 10 Dec 2025 (GRANULAR), JKR
cohesion with a 1 mJ/m² work of adhesion, Mindlin friction 0.5 between grains and 0.4 on steel, SDS rolling 0.2.
The modulus is softened to 1 MPa for spreading and 5 MPa for the fills. The powder is AlSi10Mg (2680 kg/m³) at the
lab's size cut, a lognormal PSD with D50 37 µm truncated to 20–75 µm. Each case runs on one core in 7 to 60 min (the last column of section 3.3's table). The
README's numbers come from the tables in [`out/dem/`](out/dem/), which the scripts write.

### 3.1 Filling the chamber: loose, tapped or vibrated, and the packing against depth

[`dem/chamber_fill.py`](dem/chamber_fill.py) writes [`out/dem/fill.md`](out/dem/fill.md) and
[`fill_packing.png`](out/dem/fill_packing.png). It builds a column 0.4 × 0.4 mm, periodic in x and y, about 1.1 mm
tall (4,600 grains), on a steel piston, filled three ways:

- **Loose:** poured from about 12 % solids and settled.
- **Tapped:** the loose column, given 20 taps, each one the 0.24 m/s that a tap-density tester's 3 mm drop gives
  (ASTM B527, ISO 3953).
- **Vibrated:** the loose column on a piston shaken at 150 Hz and 3 g (33 µm) for 0.10 s. 150 Hz is the vibration
  motor's loaded speed.

Then a top layer two D50 thick carries 30 to 1200 Pa. This stands in for the powder above it in a deeper chamber.
The column is unloaded after each step.

| Fill | Packing, settled | Contacts a grain | after 30 Pa | after 100 Pa | after 300 Pa | after 600 Pa | after 1200 Pa | Wall (min) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| loose | 0.522 | 1.45 | 0.520 (0.520) | 0.525 (0.526) | 0.500† (0.537) | 0.448† (0.568) | 0.392† (0.604) | 20 |
| tapped | 0.539 | 1.46 | 0.558 (0.559) | 0.558 (0.562) | 0.519† (0.570) | 0.468† (0.593) | 0.385† (0.617) | 38 |
| vibrated | 0.539 | 1.57 | 0.539 (0.540) | 0.540 (0.542) | 0.515† (0.549) | 0.446† (0.572) | 0.386† (0.603) | 33 |

Cells: packing after unloading from that stress (under it, in brackets). Core of the column: 3 D50 above the piston to 3 D50 below the surface or the loaded layer. †: rebound; on unloading the loaded layer rose more than D50/2 above where it sat before any load (the softened 5 MPa contacts give back ~580x the elastic energy of real AlSi10Mg grains), so that unloaded value is an artifact; read the loaded one.

Packing in the chamber at the first piston push (Janssen, pushed: k 0.4, wall mu 0.3), from the under-load curve:

| Fill | Chamber | at the top | 1/4 down | 1/2 down | at the piston | stress at the piston (Pa) |
|---|---|---:|---:|---:|---:|---:|
| loose | t3 52x30 (85 mm deep) | 0.522 | 0.540 | 0.579 | 0.604 | 2091 |
| loose | d40 42x30 (25 mm deep) | 0.522 | 0.525 | 0.531 | 0.549 | 409 |
| tapped | t3 52x30 (85 mm deep) | 0.539 | 0.573 | 0.601 | 0.617 | 2160 |
| tapped | d40 42x30 (25 mm deep) | 0.539 | 0.561 | 0.565 | 0.579 | 423 |
| vibrated | t3 52x30 (85 mm deep) | 0.539 | 0.552 | 0.583 | 0.603 | 2159 |
| vibrated | d40 42x30 (25 mm deep) | 0.539 | 0.542 | 0.546 | 0.559 | 423 |

tapped: 1 -> 0.370, 2 -> 0.491, 3 -> 0.461, 5 -> 0.515, 10 -> 0.538, 15 -> 0.515, 20 -> 0.542 (taps -> packing)

vibrated: 0.0333333 -> 0.476, 0.0666667 -> 0.510, 0.1 -> 0.535 (s of shaking -> packing)

- **Loose: 0.522. Tapped (20 taps) or vibrated: 0.539.** The loose value matches Kraner 2020's apparent density of 1.40 g/cm³
  (φ 0.52). Twenty taps don't reach the tapped density of 1.50 g/cm³ (φ 0.56); a tester gives thousands.
  Vibrating it for 0.10 s at 150 Hz and 3 g also reaches 0.539, with more contacts a grain (1.57 against 1.45–1.46). Either way, pre-compacting adds about 3 % to the fill.
- **Deep powder packs under its own weight.** Each piston step pushes the column up against the walls' friction, so
  the stress grows with depth as σ = ρgλ(e^{z/λ} − 1). This is Janssen's passive case, with k 0.4 and wall μ 0.3
  (estimates); λ = D_h/(4kμ). At the bottom of the T3's 85 mm column that is 2.1 kPa, where the DEM packs loose
  powder to 0.60. The Ø40's 25 mm column sees at most 0.4 kPa and packs to 0.55. So the powder a deep chamber doses
  late in a build is denser than what it doses first: up to 16 % more mass a step on the T3, if it keeps that
  compaction when it reaches the lip (the DEM can't say; see the next point). That is within a dose factor of 2.
- **A model limit.** Unloaded from 300 Pa or more, the DEM's columns spring back looser than they started. The
  softened 5 MPa contacts store about 580 times the elastic energy of real AlSi10Mg grains, so these values are
  artifacts and are flagged † in the table. The depth map uses the packing under load instead.

![Chamber fill: packing against consolidation stress, and against depth in the chamber](out/dem/fill_packing.png)

### 3.2 The dose: the piston's step, the sweep over the lip, and what each step delivers

[`dem/dose_spread.py`](dem/dose_spread.py) writes [`out/dem/dose_spread.md`](out/dem/dose_spread.md). The strip is
a slice of FT-1 with a chamber:

```
x (mm)  0 ---- 0.8 ========= 3.2 -- 3.7 ~~~~~~~~~~~~~~~~ 8.5 ---- 8.9 |pit
        deck   dose chamber      land  plate (4.8 mm)        land      overflow
```

The chamber is half the plate's length, so the piston rises δ = DF × 30 µm × 2 (120 µm at DF 2). The deck and the
chamber's lips are at z 0, and the plate is one layer (30 µm) lower, with a rough floor: 30 µm bumps over 35 % of
the plate, 10 µm proud. The cord's lowest point is 10 µm above the deck, so the gap over the plate is 40 µm, PR 355's
cord_g40 and PR 425's layer 1. The cord parks 0.75 mm behind the chamber and moves at 40 mm/s. The chamber is filled
from section 3.1's columns.

| Case | Dose | delta (um) | Raised solid (mm² a mm) | Delivered (mm² a mm) | mg per mm of width | Pickup | From below the lip (mm²) | Left above the lip (mm²) | Chamber top after: mean (um), Sa (um) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| d_loose | 1 | 120 | 0.1011 | 0.1112 | 0.298 | 1.10 | 0.0254 | 0.0117 | -18.5, 35.3 |
| d_loose | 2 | 120 | 0.0943 | 0.0999 | 0.268 | 1.06 | 0.0187 | 0.0131 | -14.6, 35.2 |
| d_loose | 3 | 120 | 0.0938 | 0.0952 | 0.255 | 1.01 | 0.0187 | 0.0065 | -25.2, 31.9 |
| d_tapped | 1 | 120 | 0.1019 | 0.1179 | 0.316 | 1.16 | 0.0314 | 0.0112 | -18.7, 34.5 |
| d_tapped | 2 | 120 | 0.0928 | 0.0949 | 0.254 | 1.02 | 0.0193 | 0.0097 | -23.3, 37.0 |
| d_tapped | 3 | 120 | 0.0882 | 0.0952 | 0.255 | 1.08 | 0.0240 | 0.0051 | -29.0, 31.2 |
| pl_df1 | 1 | 60 | 0.0767 | 0.0979 | 0.262 | 1.28 | 0.0328 | 0.0152 | -22.1, 34.7 |
| pl_df2 | 1 | 120 | 0.1528 | 0.1832 | 0.491 | 1.20 | 0.0510 | 0.0145 | -29.2, 38.6 |
| pl_df2_l4 | 1 | 120 | 0.1528 | 0.1847 | 0.495 | 1.21 | 0.0503 | 0.0137 | -28.2, 37.2 |
| pl_df2_l4_r2 | 1 | 120 | 0.1495 | 0.1801 | 0.483 | 1.21 | 0.0527 | 0.0108 | -34.1, 37.1 |
| pl_df2_r2 | 1 | 120 | 0.1495 | 0.1799 | 0.482 | 1.20 | 0.0522 | 0.0105 | -31.1, 34.6 |
| pl_df2_two | 1 | 120 | 0.1528 | 0.1801 | 0.483 | 1.18 | 0.0459 | 0.0154 | -24.1, 36.7 |
| pt_df2 | 1 | 120 | 0.1540 | 0.1885 | 0.505 | 1.22 | 0.0520 | 0.0157 | -24.2, 37.4 |
| pt_df2_r2 | 1 | 120 | 0.1480 | 0.1500 | 0.402 | 1.01 | 0.0226 | 0.0156 | -21.2, 33.8 |
| pt_df2_r3 | 1 | 120 | 0.1632 | 0.1966 | 0.527 | 1.20 | 0.0575 | 0.0112 | -40.0, 42.0 |
| pv_df2 | 1 | 120 | 0.1537 | 0.1772 | 0.475 | 1.15 | 0.0422 | 0.0169 | -22.3, 36.4 |

- **On a fresh chamber the cord takes about 1.2 times what the step raised.** At DF 2 it took 1.18–1.22 times in
  five of six runs, and 1.01 times in the second tapped run. It digs into the chamber's top and leaves it 29 µm below
  the lip on average, with Sa 39 µm (pl_df2). Over a quarter of what it delivers (0.051 of 0.183 mm² a mm) comes from
  below the lip, so the next step starts from a dug surface. The dose per step is set by the step plus how deep the
  cord digs, not by the step alone.
- **Layer to layer, the dose settles to the step's volume.** Three doses in a row on one chamber (1.6 mm long, no plate; cases d_loose and d_tapped). The first dose delivered 1.11 times the nominal dose from the loose fill and 1.14 times from the tapped fill; the nominal is the step's volume at the fill's packing. The next two delivered 0.92–1.00 times. The first sweep digs into a flat top. Later sweeps start from the dug surface, 15–29 µm below the lip, so less of each step sticks up. By the third dose both fills deliver 0.095 mm² a mm. So the dose factor is about what the step sets, and tapping the chamber doesn't add powder to the dose.
- **Dose factor 1 starves the layer for either feed.** Coverage falls to 24 % (chamber) and 18 % (hopper), and holes rise to 40–49 %. The chamber again delivers more than its step raises (1.28 times), so its layer is a little fuller: packing 0.116 ± 0.014 against 0.092 ± 0.017, about one standard error apart. Machines run 1.5–2.5 (section 2.2). The layout model's steady state needs 1.65 on the T3 and 1.21 on the Ø40 (section 4), before any margin.

### 3.3 The spread layer on the plate: chamber against hopper

The hopper cases use the same strip with solid deck where the chamber is. A loose pile of the same solid sits in front
of the cord where it parks: the chamber's nominal dose, at the loose fill's packing, packed by random addition. This
is PR 425's `pile_local`, the shape PR 355 gave the hopper's heap.

| Case | Feed | Fill | DF | delta (um) | Dose delivered (mg/mm) | Pickup | Layer packing | Solid laid (um) | Coverage | Holes > D50 | Sa (um) | CV in zone | First mm / zone | Far edge / zone | Heap packing on the plate | Wall (min) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| h_df1 | hopper | loose | 1 | 60 | 0.202 | pile | 0.092 | 4.6 | 18% | 49% | 11.3 | 0.62 | 1.02 | 3.78 | 0.42 | 7 |
| h_df2 | hopper | loose | 2 | 120 | 0.403 | pile | 0.157 | 8.8 | 32% | 26% | 18.9 | 0.42 | 0.96 | 2.79 | 0.42 | 15 |
| h_df2_r2 | hopper | loose | 2 | 120 | 0.403 | pile | 0.175 | 9.6 | 35% | 23% | 19.5 | 0.41 | 0.83 | 2.18 | 0.42 | 13 |
| h_df2_r3 | hopper | loose | 2 | 120 | 0.403 | pile | 0.125 | 6.7 | 26% | 33% | 16.0 | 0.59 | 0.98 | 3.67 | 0.42 | 13 |
| h_df2_x12 | hopper | loose | 2 | 120 | 0.484 | pile | 0.185 | 9.7 | 36% | 21% | 19.0 | 0.47 | 0.65 | 2.76 | 0.43 | 16 |
| h_df2_x12_r2 | hopper | loose | 2 | 120 | 0.483 | pile | 0.201 | 10.7 | 39% | 18% | 20.0 | 0.39 | 0.87 | 2.17 | 0.43 | 16 |
| pl_df1 | piston | loose | 1 | 60 | 0.262 | 1.28 | 0.116 | 6.5 | 24% | 40% | 15.6 | 0.65 | 1.01 | 3.00 | 0.41 | 27 |
| pl_df2 | piston | loose | 2 | 120 | 0.491 | 1.20 | 0.159 | 9.2 | 33% | 25% | 19.8 | 0.37 | 0.45 | 2.77 | 0.42 | 46 |
| pl_df2_l4 | piston | loose | 2 | 120 | 0.495 | 1.21 | 0.150 | 8.3 | 30% | 30% | 18.1 | 0.53 | 0.96 | 2.69 | 0.41 | 45 |
| pl_df2_l4_r2 | piston | loose | 2 | 120 | 0.483 | 1.21 | 0.171 | 9.1 | 34% | 25% | 18.3 | 0.36 | 0.75 | 2.80 | 0.43 | 43 |
| pl_df2_r2 | piston | loose | 2 | 120 | 0.482 | 1.20 | 0.189 | 11.1 | 38% | 21% | 21.6 | 0.41 | 0.44 | 2.18 | 0.42 | 31 |
| pl_df2_two | piston | loose | 2 | 120 | 0.483 | 1.18 | 0.185 | 10.2 | 37% | 22% | 20.3 | 0.45 | 0.58 | 2.41 | 0.40 | 59 |
| pt_df2 | piston | tapped | 2 | 120 | 0.505 | 1.22 | 0.188 | 10.3 | 37% | 20% | 20.1 | 0.43 | 0.46 | 2.37 | 0.42 | 35 |
| pt_df2_r2 | piston | tapped | 2 | 120 | 0.402 | 1.01 | 0.135 | 7.0 | 26% | 36% | 15.6 | 0.59 | 0.22 | 3.42 | 0.41 | 31 |
| pt_df2_r3 | piston | tapped | 2 | 120 | 0.527 | 1.20 | 0.172 | 10.0 | 35% | 23% | 21.0 | 0.37 | 0.34 | 2.57 | 0.43 | 31 |
| pv_df2 | piston | vibrated | 2 | 120 | 0.475 | 1.15 | 0.211 | 12.8 | 44% | 13% | 23.1 | 0.27 | 0.51 | 2.02 | 0.43 | 34 |

Dose delivered: solid that left the chamber over its front lip, per mm of the strip's width (the hopper: its whole pile). Pickup: that over the solid the step raised above the lips. Layer metrics in the measured zone (PR 355's offsets from the plate's ends): packing in the 40 µm gap, solid laid as an equivalent thickness, coverage of the plate on a 10 µm grid, holes wider than D50, Sa of the top surface, CV of the solid laid along x. First mm and far edge: the solid laid in the plate's first mm and last 0.6 mm over the zone's mean. Heap packing: solid over the heap's envelope in front of the cord, over the plate.

Across runs (mean, and the range in brackets):

| Condition | Runs | Layer packing | Coverage | Holes > D50 | Solid laid (um) | Dose delivered (mg/mm) | Solid laid per dose (um per mg/mm) |
|---|---|---:|---:|---:|---:|---:|---:|
| chamber, loose fill, DF 2 | pl_df2, pl_df2_r2, pl_df2_two | 0.178 (0.159–0.189) | 36 (33–38) % | 23 (21–25) % | 10.2 (9.2–11.1) | 0.485 (0.482–0.491) | 21.0 (18.8–23.0) |
| chamber, tapped fill, DF 2 | pt_df2, pt_df2_r2, pt_df2_r3 | 0.165 (0.135–0.188) | 33 (26–37) % | 26 (20–36) % | 9.1 (7.0–10.3) | 0.478 (0.402–0.527) | 18.9 (17.5–20.3) |
| hopper, DF 2 | h_df2, h_df2_r2, h_df2_r3 | 0.153 (0.125–0.175) | 31 (26–35) % | 28 (23–33) % | 8.4 (6.7–9.6) | 0.403 | 20.8 (16.7–23.8) |
| hopper, pile 1.2 times, DF 2 | h_df2_x12, h_df2_x12_r2 | 0.193 (0.185–0.201) | 38 (36–39) % | 19 (18–21) % | 10.2 (9.7–10.7) | 0.484 (0.483–0.484) | 21.1 (20.1–22.1) |
| chamber, vibrated fill, DF 2 | pv_df2 | 0.211 | 44 % | 13 % | 12.8 | 0.475 | 26.9 |
| chamber, loose fill, FT-1's 4 mm land, DF 2 | pl_df2_l4, pl_df2_l4_r2 | 0.160 (0.150–0.171) | 32 (30–34) % | 27 (25–30) % | 8.7 (8.3–9.1) | 0.489 (0.483–0.495) | 17.8 (16.8–18.9) |

Within-run spread (mean ± standard error over six 0.5 mm pieces of the zone):

| Case | Packing | Coverage | Holes > D50 | Solid laid (um) |
|---|---:|---:|---:|---:|
| h_df1 | 0.092 ± 0.017 | 18% ± 3% | 49% ± 8% | 4.6 ± 0.8 |
| h_df2 | 0.157 ± 0.010 | 32% ± 2% | 26% ± 3% | 8.8 ± 0.7 |
| h_df2_r2 | 0.175 ± 0.008 | 35% ± 1% | 23% ± 1% | 9.6 ± 0.4 |
| h_df2_r3 | 0.125 ± 0.014 | 26% ± 2% | 34% ± 4% | 6.7 ± 0.7 |
| h_df2_x12 | 0.185 ± 0.013 | 36% ± 3% | 21% ± 1% | 9.7 ± 1.1 |
| h_df2_x12_r2 | 0.201 ± 0.014 | 39% ± 2% | 18% ± 2% | 10.7 ± 0.9 |
| pl_df1 | 0.116 ± 0.014 | 24% ± 3% | 40% ± 5% | 6.5 ± 0.9 |
| pl_df2 | 0.159 ± 0.006 | 33% ± 1% | 25% ± 2% | 9.2 ± 0.4 |
| pl_df2_l4 | 0.150 ± 0.014 | 30% ± 3% | 30% ± 4% | 8.3 ± 1.0 |
| pl_df2_l4_r2 | 0.171 ± 0.008 | 34% ± 2% | 25% ± 2% | 9.1 ± 0.5 |
| pl_df2_r2 | 0.189 ± 0.018 | 38% ± 3% | 22% ± 3% | 11.1 ± 1.1 |
| pl_df2_two | 0.185 ± 0.017 | 37% ± 4% | 22% ± 4% | 10.2 ± 1.3 |
| pt_df2 | 0.188 ± 0.016 | 37% ± 2% | 20% ± 3% | 10.3 ± 0.7 |
| pt_df2_r2 | 0.135 ± 0.024 | 26% ± 5% | 36% ± 8% | 7.0 ± 1.3 |
| pt_df2_r3 | 0.172 ± 0.011 | 35% ± 2% | 23% ± 3% | 10.0 ± 0.8 |
| pv_df2 | 0.211 ± 0.012 | 44% ± 1% | 13% ± 1% | 12.8 ± 0.5 |

![The first layer along the plate: each condition's mean over its runs, with the range across runs shaded](out/dem/dose_spread_profiles.png)

*The first layer along the plate (0.5 mm running mean): each condition's mean over its runs, with the range across runs shaded, at dose factor 2 (left) and 1 (right). The gray band is the measured zone.*

- **The same layer either way, within the spread between runs.** Over three runs each at DF 2, the loose chamber
  laid packing 0.178 (0.159–0.189), the tapped chamber 0.165 (0.135–0.188) and the hopper 0.153 (0.125–0.175). Repeat runs of one case
  differ by 0.02–0.05, about as much as the feeds or the fills differ. A fresh chamber delivers about 20 % more
  solid than the hopper's pile, 0.485 against 0.403 mg per mm of width, because the cord digs into its
  top (section 3.2). Per mg delivered, the two lay the same solid: 21.0 (18.8–23.0) µm per mg/mm from the loose chamber
  and 20.8 (16.7–23.8) from the hopper. A hopper pile 1.2 times as big (cases h_df2_x12 and h_df2_x12_r2, 0.484 mg
  per mm) laid packing 0.193 (0.185–0.201), coverage 38 % (36–39) and holes 19 % (18–21). The surplus goes to the overflow. The heap
  in front of the cord ends at the same packing, 0.42, whether it started from the chamber's 0.53 slab or the
  hopper's 0.44 pile. The cord sets the layer, not the supply.
- **On the test strip the chamber's layer starts thin at DF 2; with FT-1's 4 mm land it doesn't.** Over the plate's
  first mm, the six chamber runs on the strip laid 0.22–0.58 of the measured zone's mean, against 0.65–0.98
  from the hopper's five. At DF 1 the chamber doesn't start thin (1.01). It isn't the heap: at the plate's edge the chamber's heap is
  already as loose as the hopper's (0.43–0.45) and larger (0.16 against 0.13 mm² a mm). The strip has only a 0.5 mm
  land after the chamber, where the hopper's pile travels 3.7 mm of deck before the plate. With FT-1's 4 mm land (cases pl_df2_l4 and pl_df2_l4_r2) the first mm gets 0.86 (0.75–0.96) of the mean, like the hopper's 0.65–0.98, and the rest of the layer is within the spread between runs (packing 0.160 (0.150–0.171), coverage 32 % (30–34), holes 27 % (25–30)). So the thin start comes from the short land, and a chamber placed as in section 6 wouldn't have it.
- **Tapping the chamber doesn't change the layer.** The three tapped runs differ in the slice of the fill they raise and in the rough floor. They laid packing 0.188, 0.135 and 0.172 (mean 0.165), against the loose chamber's 0.178 and the hopper's 0.153. Their first sweeps also picked up different amounts, 1.22, 1.01 and 1.20 times the raised dose, and the run that picked up least laid the loosest layer.
- **One vibrated-chamber run laid the densest layer of any:** packing 0.211, coverage 44 % and holes 13 %, with 26.9 µm of solid per mg/mm delivered, against about 21 from the other feeds (case pv_df2, on the same rough floor as pl_df2 and pt_df2). One run can't separate that from the spread between runs, so it needs repeating before it counts for the chamber: a second run is about 35 min on one core.
- **These are single first layers** over a rough floor, so they are thin (9 µm of solid in a 40 µm gap). PR 425's
  hopper layer 1, with a larger 1 mm² pile, laid 10.9 µm at 0.202 packing, 41 % coverage and 15.8 % holes. The
  steady state over a melting part needs about 20 layers: that is the cluster job (section 8).

### 3.4 One chamber or two

Case pl_df2_two puts a second chamber, flush with the deck, between the plate's far land and the pit, as a
two-sided layout would have it (PR 425's two-sided recoat, and the two feeds this issue asks about). The first
chamber's surplus crosses it on the way to the overflow.

- **The surplus leaves powder on the second chamber.** It leaves 0.025 mm² a mm of solid on top, 10 µm thick on
  average over the chamber's 2.4 mm. That is about 16 % of the dose that chamber raises next (120 µm at 0.53
  packing). Each chamber would then dose its own step plus the other's leftovers. That is harmless at DF 2, but it
  mixes the two chambers' powders, so both have to hold the same lot.
- **The plate's layer came out at 0.185 ± 0.017** (coverage 37 %, holes 22 %). The chamber, the fill slice and the
  rough floor are the same as in pl_df2, which laid 0.159; only the strip's far end differs. That is the run-to-run
  spread again, here from identical starting grains.
- **Two chambers make the T3 worse.** On the X-LSM150B both chambers share the travel that allows one 31 mm chamber.
  Each would be about 14 mm long, and each would have to be about 95 mm deep for half the layers (estimate, from
  the layout model's stroke arithmetic). PR 425 found the same travel limit for a two-sided recoat on the T3. The
  Ø40 has room for two, at 25 mm or less each.

### 3.5 The bed piston's own powder

The plate's rough floor stands in for the last melted layer, and the bed piston below is the same for both feeds, so
the single-layer runs leave it out. Over many layers it matters. The new layer has to fill the shrinkage of the part
below, so the layer over the part thickens until it reaches a steady state, after about ten layers (NIST AMS 100-17,
section 2.3). The 20-layer cluster job carries the bed's own powder from layer to layer over a part that melts and
sinks (section 8).

## 4. Where a chamber fits, how deep it is, and the layer time

[`layout_time.py`](layout_time.py) writes [`out/layout.md`](out/layout.md). The chamber sits on the side the cord
starts from, with a 4 mm land between its front lip and the plate. It lengthens the cord's stroke by its own length
plus the lips, so the recoater stage's travel caps how long it can be along the stroke:

| Bed | Recoater stage | Travel (mm) | Longest chamber along the stroke (mm) |
|---|---|---:|---:|
| T3 | X-LSM150B (FT-1 today) | 152.4 | 31.4 |
| T3 | X-LSM200B | 203.2 | 82.2 |
| Ø40 | X-LSM150B | 152.4 | 103.4 |
| Ø40 | X-LSM100B (FT-1V) | 101.6 | 52.6 |

The dose sets the depth. A chamber of area A_c rising δ a layer gives DF = δ·A_c / (t·A_plate). It has to hold the
whole build's doses, plus 5 mm for leveling the first fill. A layer at steady state takes
t·(A_parts + φ_L·(A_plate − A_parts)) of solid, with parts at full density and loose powder at φ_L = 0.5. The
"solid ratio" in the table is what a dose supplies over that.

| Bed | Chamber (mm) | Build | DF | Step a layer (mm) | Depth (mm) | Powder (g) | Solid ratio | DF for ratio 1 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| T3 | 30 × 52 | three tensile bars, 11 mm, 366 layers | 2 | 0.219 | **85** | 174 | 1.21 | 1.65 |
| T3 | 50 × 52 | the same | 2 | 0.131 | 53 | 174 | 1.21 | 1.65 |
| T3 | 80 × 52 (needs the X-LSM200B) | the same | 2 | 0.082 | 35 | 174 | 1.21 | 1.65 |
| Ø40 | 30 × 42 | first coupons, 10 mm, 333 layers | 2 | 0.059 | **25** | 35 | 1.65 | 1.21 |
| Ø40 | 30 × 42 | 15 mm, 500 layers (the bed piston's limit) | 2 | 0.059 | 35 | 52 | 1.68 | 1.19 |

Loose fill at 0.52 (Kraner 2020's apparent density). A tapped fill (0.56) adds 8 % to the powder and the ratio.

- **The T3 bed's chamber doesn't fit under the deck.** With the X-LSM150B it can be at most 31 mm long, which makes
  it 85 mm deep. The powder plane is only 62.7 mm above the box floor (`cad/ft_model.py`), so the chamber has to go
  through the floor (section 6). A longer stage (X-LSM200B) allows an 80 mm chamber 35 mm deep. Its travel is
  51 mm longer, so the stage is about that much longer too (estimate); whether it fits the box wasn't checked.
  Refilling once mid-build halves the depth, but it means opening the box during a build (section 5.2).
- **The Ø40 bed's chamber fits easily:** 30 × 42 mm and 25 mm deep. A second X-VSR20A, the bed piston's stage, covers
  its 19.6 mm of travel (section 6).
- **Powder:** 174 g for the T3's tensile bars at DF 2, against the T3 hopper's 164 g smallest load (FT-1 README); 35 g
  for the Ø40's coupons, against the Ø40 hopper's ~30 cm³ (about 42 g loose). About what the hoppers hold. (#492:
  the Ø40 hopper now holds ~59 g, enough for a 15 mm build's 50 g; the chamber would need 52 g, 35 mm deep.)

**Layer time.** The recoat sequence as ftctl's Supervisor.build() runs it (return, plate step, 0.10 s settle, spread,
host), with ftctl's motion settings (return 104 mm/s, spread 40 mm/s, 1000 mm/s²; pistons 5 mm/s, 200 mm/s²). The
piston's step runs alongside the plate's step after the return. The hopper's dose comes from `config.py`'s dose
lead (T3) and the Ø40's parked pulse.

| Bed | Stroke today / with a chamber (mm) | Recoat today (s) | Recoat with a chamber (s) | Per build |
|---|---|---:|---:|---|
| T3, 30 mm chamber | 140.5 / 151.0 | 5.68 | 6.04 | at most +2.2 min (`out/layout.md`, PR 425's scan list) |
| T3, 50 mm chamber | 140.5 / 171.0 | 5.68 | 6.71 | |
| Ø40, 30 mm chamber | 66.6 / 79.0 | 3.42 | 3.51 | at most +0.5 min |

The layer time doesn't separate the two feeds. On most builds the laser's scan and the plate's heat limits set the
layer time, not the recoat.

## 5. MuJoCo: the sequence, and the robot refilling or swapping the feed

### 5.1 Feed piston up, blade across, bed down

[`mujoco/sequence.py`](mujoco/sequence.py) writes [`out/mujoco/sequence.md`](out/mujoco/sequence.md),
[`sequence_timeline.png`](out/mujoco/sequence_timeline.png) and
[`sequence_t3_piston.gif`](out/mujoco/sequence_t3_piston.gif). It plays FT-1's T3 and Ø40 beds with each axis as a
slide joint (carriage, bed piston, dose piston), following ftctl's trapezoid moves in Supervisor.build()'s order, and
it checks every move against ftctl's `trapezoid_time`. The recoat times are the ones in section 4: 5.68 against
6.04 s on the T3, and 3.42 against 3.51 s on the Ø40.

![The recoat sequence, today's hopper against a dose chamber](out/mujoco/sequence_timeline.png)

**The interlock.** The piston must not rise until the cord is back behind the chamber. MuJoCo's `mj_geomDistance`
between the cord and the raised dose gives these gaps (negative means the dose would push into the cord):

| Bed, dose | Cord parked 1.5 mm behind the back lip | Cord over the pocket's middle | Cord 1 mm past the front lip |
|---|---:|---:|---:|
| T3, 0.219 mm | +0.64 mm | −0.21 mm | +0.26 mm |
| Ø40, 0.059 mm | +0.73 mm | −0.05 mm | +0.38 mm |

So ftctl has to hold the piston's step until the carriage reports its park. Today it already steps the plate only
after the return.

### 5.2 The robot: refill or swap through FT-1's door

[`mujoco/robot_access.py`](mujoco/robot_access.py) writes [`out/mujoco/robot_access.md`](out/mujoco/robot_access.md)
and ten views. It places a UR10e with a Robotiq 2F-85 (mujoco_menagerie `370c439`, as in `analysis/robot/`) against
FT-1 as drawn in `cad/ft_model.py`, with each solid as a convex hull. Two placements were tried, a MiR250 at the bench
front and an arm bolted to the bench, with the door at 21° (`P["door_open_deg"]`, labeled "as built" in the tables;
it swings free to 25°, issue 493, and the study wasn't re-run there) or with the lid off. The jobs are a bottle
poured into the T3 hopper or the chamber, a 260 mm fill lance, and lifting out a chamber cartridge. The tables give
clearances in mm; negative means a collision.

| Job | Door at 21°, MiR250 | Door at 21°, arm on the bench | Lid off, best placement |
|---|---|---|---|
| Bottle over the T3 hopper (today) | −10.2 | −15.9 | +2.2 at the pose, −15.3 on the way out |
| Bottle over the dose chamber | −19.4 | −36.2 | +8.6 at the pose, −29.5 on the way out |
| 260 mm lance into the T3 hopper (today) | +4.1, no IK on the way out | **+4.0 at the pose, +9.1 on the way out** | the same |
| 260 mm lance over the dose chamber | +8.6, no IK on the way out | +6.0 at the pose, −4.0 on the way out (box's front wall) | the same |
| Lift a chamber cartridge out | −9.0 | −9.1 | +10.4 at the pose, −24 on the way out |

- **Neither feed can take a bottle through the door at 21°.** The wrist hits the door's window bore or the box's front
  wall.
- **A lance from a bench-mounted arm reaches the hopper** with 4 mm to spare at the pose and 9 mm on the way out.
  Over the chamber it comes within 4 mm of working.
- **Swapping a chamber cartridge doesn't work** through the door. With the lid off it reaches the pose but not the
  way out.
- These numbers are conservative. The way out tries six fixed routes with the tool's orientation held. A planner that
  also turns the wrist (RRT-Connect, as in `analysis/robot/`) could find more room. FT-1 has no robot features yet,
  so a larger door would change all of this.

## 6. Design: a CadQuery concept, its seal, drive, argon purge and BOM

[`cad/dose_chamber.py`](cad/dose_chamber.py) (CadQuery: `parts`, `fit`, `render`, `purge`) and
[`cad/dose_bom.py`](cad/dose_bom.py) write [`out/cad/`](out/cad/README.md): STEP and STL of the new and changed parts,
the fit checks against FT-1 as drawn in `cad/ft_model.py` ([`fit.md`](out/cad/fit.md)), sections, overviews and
[`bom.csv`](out/cad/bom.csv) in `parts.csv`'s columns. The new parts are numbered FPV-01 to FPV-25. The full design
note, with each part's dimensions, the hand refill and the open questions, is [`out/cad/README.md`](out/cad/README.md).

![Section through the Ø40 concept at the start and end of a build](out/cad/section_d40.png)

**Ø40 bed (primary): it fits.**

- **Block and pocket:** the Ø40 well block grows 17 mm to −x (97 × 80 × 40 mm), with a 30 × 42 R2 pocket 36 mm deep.
  That leaves a 4 mm land to the bore and a 4 mm floor.
- **Head:** 29.7 × 41.7 × 9 mm. Its top runs from z −25 at the start of a build to −5 at the end.
- **Rod:** a hollow 3/8 in. thin-wall 304 tube through its own gland on the box floor.
- **Fit:** no interference with FT-1 at either end of either piston's stroke. The closest moving parts are 3.0 mm
  apart. The cord still clears the box with 26 mm of carriage travel spare.

**Seal: reuse the bed piston's.**

- The head carries the plates' 3 mm fiberglass rope (H4) in a 3 × 3 groove, with 0.15 mm a side.
- The alternative is 1/8 in. PTFE braided packing, rated to 260 °C. Felt is out at the block's ~200 °C.
- The gland under the box has two FKM O-rings, like MK-07. The thin-wall rod, like MK-06, is also the thermal break.

**Drive: a second X-VSR20A on an arm.** The bed's stage takes the space under the pocket. So a second X-VSR20A, the
same stage and protocol ftctl already drives (M2), stands 45 mm out to −x and reaches the rod with an arm. Its
20 mm of travel covers the 10 mm coupon build at DF 2, which needs 19.6 mm.

- At an estimated 20 N of seal drag, the arm's moment is 0.9 N·m, against the stage's 3 N·m.
- A NEMA 11 actuator would save about $1,500–2,000, but it needs the same arm plus its own guide and controller.
- A lever off the bed piston was rejected: it gives no separate control of the dose factor.

**Argon purge: up the hollow rod.**

- **Path:** a tee off the gas panel's manifold ahead of the solenoids, then a rotameter with a needle valve, a 1/8 in.
  PFA line to a union on the rod's lower end, up the rod, and out of two Ø1.5 cross holes into the plenum under the
  head. It needs no new hole in the box and no fitting on the 200 °C block.
- **Rate:** the plenum grows by one dose every layer. Sealed, the first steps would pull it 26 mbar below the box on
  the Ø40 and 64 mbar on the T3, drawing gas and powder down through the rope. So the bleed has to keep up with each
  step: 33 mL/min at the Ø40's 0.13 s step, or 9 mL/min if the step is slowed to 0.5 s.
- **Risk to the fines:** at 33 mL/min the gas rises through the chamber's powder at 0.44 mm/s. A Wen–Yu estimate puts
  minimum fluidization at 1.1 mm/s for 40 µm grains but 0.28 mm/s for 20 µm fines, so slow the step and test it.

**T3 bed (secondary, coarse): it costs a lot more.**

- **Sleeve:** a 30 × 52 pocket through a block grown 25 mm, and a 304 sleeve hanging to z −100 through 39 × 61
  cut-outs in the deck and the box floor, with a floor flange and a silicone boot.
- **Travel:** the piston travels 80 mm.
- **Drive:** it needs about 90 mm of vertical travel in the 168 mm between MK-15's bracket plate and the box. No
  Zaber stage read fits there.
- **Recoater:** the cord stroke uses all but 1.4 mm of the X-LSM150B's travel.
- **Fit:** the grown block met the left exhaust union (25 mm³). A 4.7 mm notch clears it.

**BOM** ([`bom.csv`](out/cad/bom.csv); new and changed parts only).

- **Prices:** read live on 2026-12-16 (each row has its URL and time) or reused from `parts.csv`. Made parts are BYU
  shop hours at the rate `parts.csv` uses, plus stock.
- **Ø40:** about $4,500–5,500, of which the X-VSR20A is about $3,000.
- **T3:** about $6,000–8,500, of which the X-LRQ150AL is about $3,500 and a second wire-EDM job about $500–1,500
  (estimate).
- **Not read live:** McMaster's pages came back empty, so the rod tube, PTFE bushing and packing are estimates.
  Swagelok needs a login, so S-LOK equivalents from Digi-Key are priced instead.

## 7. Head to head: dose chamber against the vibrated hopper

| | Vibrated hopper (FT-1 today) | Dose chamber | Which is better |
|---|---|---|---|
| **Layer packing and evenness** (DEM, DF 2, same strip; mean and range over runs; section 3.3) | packing 0.153 (0.125–0.175), coverage 31 %, holes 28 %; 3 runs. A pile 1.2 times as big, what a fresh chamber delivers: 0.193 (0.185–0.201); 2 runs | loose fill: 0.178 (0.159–0.189), 36 %, 23 %; 3 runs. Tapped: 0.165 (0.135–0.188); 3 runs. Vibrated: 0.211; one run. Thin over the plate's first mm on the test strip's 0.5 mm land, not on FT-1's 4 mm land | Neither: the same layer within the spread between runs, and the same solid per mg delivered. One vibrated-chamber run was densest, to repeat |
| **Does the supply's packing reach the plate?** | the pile, 0.44, loosens to 0.42 | the slab, 0.53, is down to 0.43–0.45 within ~2 mm, before the plate, and ends at 0.42. Tapped, 3 runs: 0.165 (0.135–0.188), against the loose chamber's 0.178 (0.159–0.189) | No, for either |
| **Dose** | set by the pulse, calibrated on the bench for each lot; 316L runs free and needs the shutter (#413) | set by the step plus how deep the cord digs (1.01–1.22 times the raised volume on a fresh chamber). Three doses in a row: 1.11, 1.00 and 0.95 of the step's volume (loose); 1.14, 0.92 and 0.92 (tapped) | Chamber: by volume, whatever the lot |
| **Dose drift through a build** | none expected (fed from above) | deep powder packs under its own weight: up to +16 % mass a step by the end of a T3 build, +5 % on the Ø40 (section 3.1) | Hopper, though DF 2 covers it |
| **Powder needed** | T3: 164 g load (~125 cm³); Ø40: ~30 cm³ (~42 g) | T3: 174 g at DF 2, 85 mm deep; Ø40: 35 g at DF 2, 25 mm deep | Neither: about what the hoppers hold |
| **Powder wasted** | the dose's surplus over the layer goes to the overflow, to be sieved | the same at the same DF, plus what stays in the chamber and what leaks past the seal | Hopper, slightly |
| **Cost of the change** | none | Ø40 about $4,500–5,500; T3 about $6,000–8,500 (section 6) | Hopper |
| **Parts** | hopper (two bent walls), vibration motor, saddle, weight, cable | a new well block with the pocket, head, rope seal, rod, gland, bushing, arm, a third Zaber stage and its cable, a bleed (rotameter, PFA line, union); the hopper and vibration motor come off. `bom.csv` lists the new parts | Hopper |
| **Control** | pulse, brake, start the stroke 0.24 s later | a third axis on the daisy chain; an interlock (no step until the cord is parked; section 5.1); a bleed tied to the step rate | Hopper |
| **Fit in FT-1** | in place | Ø40 fits. T3: 85 mm deep, through the box floor; its drive doesn't fit under the box | Hopper on the T3 |
| **Layer time** | T3 5.68 s, Ø40 3.42 s | T3 6.04 s, Ø40 3.51 s; a build at most +2.2 min | Neither |
| **Robot automation** (UR10e, door at 21°) | a lance from a bench-mounted arm: +4 mm at the pose, +9 mm on the way out | a lance: +6 mm at the pose, −4 mm on the way out; a cartridge swap fails | Hopper, slightly. Neither takes a bottle |
| **Alloy changeover and cleaning** | the hopper lifts off the carriage; the slit and walls are washed | a 36 mm deep pocket with R2 corners, the rope seal replaced, powder under the head and in the gland, the plenum blown out | Hopper |
| **Risks** | dose scatter with lot and humidity; free-flowing alloys need the shutter; the slit can bridge | seal leakage and fiber shedding (Freemelt and Boeing patents); seal drag at 200 °C unknown; the bleed may fluidize the fines; force and stick-slip pushing a tall column (Ovarlez et al. 2001) | Hopper: fewer, and already handled in #413 |

**Score:** the chamber wins only on dosing by volume. The hopper wins on fit, cost, parts, control and cleaning, and
neither wins on the layer, the powder or the layer time.

**When to revisit:**

- if repeat runs confirm that a vibrated chamber lays a denser layer than the hopper (one run: 0.211 against 0.153);
- if bench dose calibration (#413) shows the hopper's dose scattering by more than the dose factor's margin;
- if FT-1 has to run many free-flowing alloys, where the shutter isn't enough;
- if the 20-layer cluster job (section 8) finds the hopper's pile falling short over a part where a chamber doesn't.

Then the Ø40 concept is the place to start.

## 8. The 20-layer cluster job (ready, not started)

[`cluster/README.md`](cluster/README.md) and [`cluster/dem_multilayer.slurm`](cluster/dem_multilayer.slurm) run
[`dem/multilayer.py`](dem/multilayer.py) on BYU's ORC as a 5-task Slurm array. Each task runs 20 layers on 8 cores
over a part that melts and sinks: the chamber at DF 2 loose, DF 2 tapped and DF 1.5 loose, and the hopper at the
same two doses. Per layer it records the solid laid over powder and over the part, the effective layer over the part,
coverage and the overflow. That answers what one layer can't: whether either feed keeps up over a part at steady
state, and whether a tapped chamber shows up once the layer is thick. It is estimated at about 320 core-hours a run,
plus about 5 for the fills. Run it twice (`FP_REP=2`, about 640 core-hours in all), because single first layers
differ by 0.02–0.05 in packing between runs (section 3.3). The README has the provenance and archiving steps the ORC rules ask for. It was smoke-tested
on the runner for two layers and not started, as asked.

## 9. Done and not done

**Done:**

- **Precedents:** three manual search passes over commercial, research and open-source machines, their design details (chamber size, dose factor, seals, refilling) and the literature on packing and uniformity (section 2, [`precedents/`](precedents/)).
- **DEM, chamber fill:** loose, tapped and vibrated, and the packing against depth under the piston's push in the T3 and Ø40 chambers (section 3.1).
- **DEM, the dose:** a fresh chamber's dose at dose factor 1 and 2, three doses in a row from a loose and a tapped chamber, and how much the cord picks up over what the step raised (section 3.2).
- **DEM, the spread layer:** chamber against hopper on the same strip and floor at dose factor 1 and 2, loose, tapped and vibrated fills (vibrated: one run), three runs each of the loose chamber, the tapped chamber and the hopper, a hopper pile 1.2 times as big (two runs) and FT-1's 4 mm land (section 3.3).
- **DEM, one chamber or two** (section 3.4), and the bed piston's own powder (section 3.5).
- **Video** of the dose and the spread, chamber over hopper ([mp4](out/dem/dose_spread_pair.mp4), the GIF at the top).
- **Fit and layer time:** where a chamber fits along the X-LSM150B's stroke, its depth and dose for each build, and the layer time against today's (section 4, [`layout_time.py`](layout_time.py)).
- **MuJoCo:** the recoat sequence on ftctl's own moves (feed up, cord across, bed down), and the UR10e refilling or swapping a chamber through the door at 21° (sections 4 and 5).
- **CadQuery:** chamber, piston, rope seal, drive and argon bleed for the Ø40 and the T3, and a BOM with prices checked on 2026-12-16 (section 6, [`out/cad/`](out/cad/README.md)).
- **Head to head and a recommendation** (section 7).
- **A ready-to-run ORC job** for 20 layers over a melting part (section 8, [`cluster/`](cluster/README.md)), smoke-tested for two layers on the runner and not started, as asked.
- **One line in FT-1's README** under "Still open", pointing here.

**Not done:**

- **Edison:** all three queries returned 402 ("Insufficient ACU Balance"), so the precedents come from manual searches. The queries are in [`edison/`](edison/), ready to run.
- **The Pi tunnel for blocked pages:** `CLAUDE.md` allows the tunneled browser only for Onshape and Xometry, so it wasn't used. Facts seen only in a search engine's summary are marked "search summary" and treated as unconfirmed.
- **The steady state:** the runner ran single first layers. Twenty layers over a melting part is the cluster job, not started.
- **More runs per condition:** three each, two for the bigger hopper pile and FT-1's land, one for the vibrated fill. Repeat first layers differ by 0.02–0.05 in packing, so a smaller difference between feeds or fills can't be resolved.
- **Repeats of the vibrated chamber:** its one run laid the densest layer of any (0.211, against 0.178 from the loose chamber and 0.153 from the hopper). Only repeats can tell vibration from the spread between runs.
- **The T3 chamber's drive:** no layout fits under the box, and the T3 CAD is coarse. FT-1V (the 12 in. cube) wasn't looked at.
- **The seal and the bleed:** the rope's drag at 200 °C, leakage past it, and whether the bleed fluidizes the fines are estimates, not tests.
- **Robot paths:** the way out tries six fixed routes in MuJoCo with the tool's orientation held; no motion planner (section 5.2).
- **Some prices:** McMaster-Carr's pages came back empty, so the rod tube, PTFE bushing and packing are estimates. Swagelok needs a login, so S-LOK equivalents are priced instead ([`out/cad/`](out/cad/README.md)).
- **A variant beside FT-1:** not drafted, because the chamber doesn't clearly win.
