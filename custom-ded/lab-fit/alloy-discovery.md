# Alloy discovery: what a multi-feeder copper DED buys the lab

Part of the custom copper DED study (issue 469). It builds on the PR 245 survey
(`equipment/printer-survey/ded-options.md`) and on the two sibling notes in this folder: `feedstock.md` (what the
rePOWDER atomizer can make, and the powder each build uses) and `robots.md` (motion). The numbers in the answer and
in Section 7 come from [`library_throughput.py`](library_throughput.py). Its output is in
[`library_throughput_out.md`](library_throughput_out.md).

**Labels.** **[P]** peer-reviewed paper. **[PP]** preprint. **[V]** vendor claim. **model** means a script in this
folder. **estimate** means an engineering estimate with no source. The session's shared web-search budget ran out
partway through. Papers cited here were checked against Crossref or the publisher's page (DOI, title, authors),
but some abstracts could not be read. Where a claim rests on my memory of a paper rather than a page I read, it
says so. Section 9 lists the lookups still to do.

---

## Answer first

1. **In-situ mixing makes composition a software setting. Pre-alloyed powder makes it a melt.** With master
   powders in four or five feeders, the model gives:

   | Route | Compositions per kg of powder | Compositions per machine-day |
   |---|---|---|
   | DED discrete pads, 15 × 15 × 8 mm | **24** (16-31) | **32** (21-40) |
   | DED graded walls, 60 × 10 × 40 mm, 10 steps of 4 mm | **22** | **26** |
   | Thin graded walls, one bead wide | 94 | 60 |
   | LPBF, one pre-alloyed lot per composition | **2 per kg of atomizer charge** | **1-2** |

   - DED figures are at 50 % catchment; the ranges in brackets are 30-70 %.
   - Thin walls are big enough only for hardness, EDS and microstructure.
   - LPBF is stuck at 2 per kg because each composition takes its own atomizer lot of about 0.5 kg. Only about 21 %
     of that lot lands in the 15-63 µm window.
   - A 40-composition screen takes about 1.6 kg of powder and 1.3 machine-days as DED pads. As LPBF coupons it takes
     about 20 kg of atomizer charge and 20-40 days (model).
2. **No set of four or fewer feeders spans the whole Cu-Ni-Al-Fe-Mn box.** The box has four independent solutes, so
   it needs five feedstocks: a base plus one carrier per solute. Fewer feeders reach less of it:
   - 2 feeders reach a line, 3 a triangle, and 4 a 3-D slice.
   - The carriers must also be concentrated, because every master dilutes the others. The example set (Cu,
     Cu-30Ni, Cu-10Al and a dilute Cu-Fe-Mn master) reaches only **13 %** of the box within ±0.5 wt%. It cannot make
     NAB next to any Ni, because Cu-10Al is too dilute.
   - The best 4-feeder set is Cu, Monel 400, Al-50Cu and an Fe-Mn premix. It reaches **40 %** of the box, with Fe and
     Mn locked together.
   - Five feeders (Cu, Monel 400, Al-50Cu, Fe and Cu-30Mn) reach **100 %** (model, Section 4).
   - An MX-Lab fitted with its maximum of six hoppers, or FormAlloy's 16-hopper Alloy Development Feeder, has
     enough. A 4-feeder machine such as Mines' X2 does not (hopper counts from the PR 245 survey).
3. **Don't feed elemental Ni.** Blended elemental Cu and Ni gave porosity (Karnati et al. 2019) and about 50 µm
   unmelted Ni particles at 800 W (Williams et al. 2025) [P]. Feed Ni as a Cu-Ni master such as Monel 400 or C71500.
   The rePOWDER cannot melt either one with margin (`feedstock.md`), so **the Ni carrier is bought.** The atomizer
   can make the other masters:
   - Cu;
   - NAB;
   - Al-50Cu;
   - Cu-30Mn.
4. **Composition control is set by the catchment calibration more than by the feeders.** With each master's
   catchment calibrated and 2 % feed scatter, a Cu-15Ni-5Al-2Fe-2Mn target lands within ±0.6 wt% Ni, ±0.2 Al and
   ±0.1 Fe and Mn (95 %). A 10 % catchment error that nobody calibrated out triples that (model).
   - So each campaign starts with single-master calibration walls.
   - Every pad then gets XRF, and a subset gets EDS and ICP (Section 6).
5. **Graded walls find regions; pads rank candidates; atomizer lots confirm finalists.**
   - Each 4 mm step of a graded wall keeps about 2.9 mm of steady chemistry after a 1.1 mm remelt transition
     (model). That is enough for hardness, EDS, microstructure and masked corrosion, but not for eddy-current
     conductivity or laser flash.
   - A 15 × 15 × 8 mm pad carries all four screening tests: density, hardness, corrosion and conductivity.
   - Pre-alloyed lots (DED test walls, tensile bars, LPBF) are for the few finalists. They also show whether
     in-situ mixing changed the result.

---

## 1. Why composition is cheap in DED and expensive in LPBF

- **LPBF.** The powder bed is the alloy. Every composition needs its own pre-alloyed powder, its own bed fill,
  and a clean-out before the next one.
  - On the desktop LPBF fast track (PR 294), a Cu-alloy bed fill is about 100 g, or 50 g in the 25 mm sleeve
    (`feedstock.md` Section 8, scaled from PR 294).
  - The rePOWDER puts about 208 g per kg charged into 15-63 µm (`feedstock.md` Section 3, model on the lab's
    measured C63000 size distribution).
  - So one composition takes one atomizer lot, and lots are about 0.5 kg (PR 245 survey).
- **DED.** Powder meets the beam at the nozzle, so the feed ratio of two to six feeders sets the composition. A
  feeder's rate changes in seconds (Section 5). The heel, the powder a hopper strands, is paid once per master per
  campaign, not once per composition.
- **The atomizer favors DED as well.** The same lot puts about 632 g per kg charged into 45-150 µm, three times its
  LPBF yield (`feedstock.md`).

## 2. Published graded and library DED work in copper systems

**Short answer.**

- Graded Cu-Ni by laser DED exists, made from blends rather than independent feeders, and it shows the elemental-Ni
  problem.
- Cu-Al, Cu-Sn and Cu-Cr appear mainly as bronze-to-steel or Cu-to-superalloy gradients, not as libraries inside the
  Cu corner.
- **No Cu-Ni-Al-Fe-Mn composition library made by DED was found,** in the PR 245 survey or in this session.
- The library method itself is well proven outside copper: graded steels, Ni alloys and high-entropy alloys.

| System | What was made | Feedstock and process | Composition check | Lesson for this lab | Source |
|---|---|---|---|---|---|
| Cu-Ni | 2 mm thin walls, 40 layers of one blend and then the other, with the duty cycle ramped over the first four layers at the interface | Gas-atomized Cu blended with Delero-22 (Ni-2.5Si-1.4B); 100/0 and 30/70 blends; 1 kW fiber, 2 mm spot, 500 mm/min, about 15 g/min | Standardless EDS line scans: deposits "within 4 wt.% … from as-blended compositions" | The Ni-Si-B carrier deoxidizes but leaves silica inclusions. Capture efficiency was lower for the Cu-rich blend. | Karnati et al., *Metals* 9 (2019) 287, [10.3390/met9030287](https://doi.org/10.3390/met9030287) [P] |
| Cu-Ni | Cu-Ni alloys from blended powders | Elemental Cu with elemental Ni, or with Ni-Si-B | n/a | Elemental Ni gave gas and shrinkage porosity (as summarized by the PR 245 survey; abstract not retrievable today) | Karnati, Liou, Newkirk, *Int. J. Adv. Manuf. Technol.* 103 (2019) 239, [10.1007/s00170-019-03553-0](https://doi.org/10.1007/s00170-019-03553-0) [P] |
| Cu-Ni | Cu65Ni35 single tracks on 316L | Elemental Cu (Metco 55) and Ni (Metco 56C-NS), tumbled 8 h; 800 W, Precitec YC50 head on a Comau robot | EDS, EBSD | About 50 µm unmelted Ni particles at under 100 J/mm, large pores, Fe pickup from the substrate; window near 4,000 ± 500 kJ/g energy-to-mass | Williams et al., *J. Manuf. Mater. Process.* 9 (2025) 170, [10.3390/jmmp9060170](https://doi.org/10.3390/jmmp9060170) [P] |
| Cu-Al, Cu-Sn, Cu-Cr bronzes with steel | Graded and alternating-layer Cu-Fe structures | Tin, aluminum and chromium bronzes (89-99 wt% Cu) blended 1:1 and 3:1 with 316L. The survey gives 308-500 W average on an InssTek MX-1000. | n/a | Al-bronze:316L 1:1 reached about 876 MPa UTS, and Cr-bronze:steel 294-463 MPa. Pure Sn-bronze layers printed poorly (survey). | Makarenko et al., [arXiv 2110.00103](https://arxiv.org/abs/2110.00103) (2021) [PP] |
| Cu-Al | Cu-rich Cu-Al alloy by wire-arc AM | In my recollection, alloyed in the pool from separate wires (abstract not readable today; check) | n/a | A wire route to Cu-Al chemistry, but one line of compositions at a time | Dong et al., *Metall. Mater. Trans. B* 48 (2017) 3143, [10.1007/s11663-017-1071-0](https://doi.org/10.1007/s11663-017-1071-0) [P] |
| Cu-Cr-Nb (GRCop-84) with Inconel 718 | Bimetallic structures, direct and graded interfaces | LENS | n/a | Cu-Cr gradients against a Ni alloy are printable | Onuike, Heer, Bandyopadhyay, *Addit. Manuf.* 21 (2018) 133, [10.1016/j.addma.2018.02.007](https://doi.org/10.1016/j.addma.2018.02.007) [P] |
| NAB | Dense single-composition deposits | Pre-alloyed, ultrasonic-atomized NAB (rePOWDER) | n/a | The single-composition baseline; no graded NAB found | PR 245 survey; `feedstock.md` Section 4 [P] |

**Method papers outside copper** (titles and authors checked on Crossref; content is from memory of the papers and
the titles):

- Gradient alloys by radial deposition: Hofmann et al., *Sci. Rep.* 4 (2014) 5357,
  [10.1038/srep05357](https://doi.org/10.1038/srep05357).
- 304L to IN625 graded wall, with thermodynamic modeling of the intermediate compositions: Carroll et al.,
  *Acta Mater.* 108 (2016) 46, [10.1016/j.actamat.2016.02.019](https://doi.org/10.1016/j.actamat.2016.02.019).
- Combinatorial alloy design by laser metal deposition: Knoll et al., *steel research int.* 88 (2017) 1600416,
  [10.1002/srin.201600416](https://doi.org/10.1002/srin.201600416).
- Elemental powder blends of high-entropy alloys for rapid screening: Haase et al., *Mater. Sci. Eng. A* 688
  (2017) 180, [10.1016/j.msea.2017.01.099](https://doi.org/10.1016/j.msea.2017.01.099).
- In-situ Mo-Nb-Ta-W library from elemental powders: Moorehead et al., *Mater. Des.* 187 (2020) 108358,
  [10.1016/j.matdes.2019.108358](https://doi.org/10.1016/j.matdes.2019.108358).
- High-entropy-alloy screening on a LENS: Pegues et al., *Addit. Manuf.* 37 (2021) 101598,
  [10.1016/j.addma.2020.101598](https://doi.org/10.1016/j.addma.2020.101598).

**What this means.**

- A DED-made Cu-Ni-Al-Fe-Mn library would be new.
- The known failure modes are porosity and unmelted particles from high-melting elemental powders, plus
  catchment-driven composition drift. All three are addressed by master alloys and calibration (Sections 3 and 5).

## 3. The elemental-Ni problem and the master-alloy fixes

**Evidence [P].**

- Elemental Ni blended with Cu gave gas and shrinkage porosity on a 1 kW fiber DED (Karnati, Liou, Newkirk 2019,
  as summarized in the PR 245 survey).
- Williams et al. (2025) saw Ni particles about the size of the feedstock median (about 50 µm) survive at 800 W.
  They tied the large pores to the 370 °C gap between the melting points of Cu (1,085 °C) and Ni (1,455 °C).

**Why it happens (estimate).**

- A Ni particle must dissolve into a Cu-rich pool whose mean temperature can sit below 1,455 °C, and the pool lives
  only tenths of a second.
- Powder-surface oxide, on Ni and on Cu, adds oxygen, which can come out as steam or CO porosity in copper melts.

**Fixes, in order of preference (estimate unless cited).**

1. **A pre-alloyed Cu-Ni carrier.** Two options:
   - Monel 400: Ni 63-70, Cu 28-34, Fe ≤ 2.5, Mn ≤ 2.0
     ([High Temp Metals](https://www.hightempmetals.com/techdata/hitempMonel400data.php)); liquidus about
     1,350 °C (estimate).
   - C71500 powder: liquidus 1,240 °C (`feedstock.md`).

   Either one melts lower than Ni and is already part Cu, so mixing becomes a liquid-liquid blend of two Cu-Ni
   alloys rather than the dissolution of solid Ni. Monel gives twice the Ni per gram, which matters for the dilution
   budget (Section 4). The rePOWDER cannot make either: Monel's liquidus is above its 1,300 °C ceiling, and C71500
   leaves only 60 °C of margin (`feedstock.md`). Buy them gas-atomized; commercial availability in 45-150 µm still
   has to be checked.
2. **Deoxidizing carriers.** Al and Mn are deoxidizers in copper alloys, so the Al-50Cu and Cu-30Mn masters bring
   their own deoxidation.
   - Karnati's Ni-Si-B route works the same way, but its Si and B (2.5 and 1.4 wt% of the carrier) are off-spec for
     C71500 and leave silica inclusions [P].
3. **More energy per gram of powder, and preheat.** Williams' window sits near 4,000 kJ/g [P]. Iatan et al.
   preheated to 165-175 °C for dense Cu-38Ni cladding (PR 245 survey) [P].
4. **Fine elemental Fe, if Fe is fed alone.** Fe (1,538 °C) has the same problem as Ni, but only up to 4.5 wt%, so
   it is at most about 5 % of the feed. A ≤ 45 µm Fe cut shortens dissolution (estimate). In NAB, Fe ends up in κ
   precipitates anyway.

## 4. Feedstock sets: what 2, 3, 4 or 5 feeders reach

**Geometry.**

- A mix of k masters, with non-negative fractions summing to 1, fills a (k-1)-dimensional simplex. So 2 feeders
  give a line, 3 a triangle, 4 a tetrahedron and 5 a 4-simplex.
- The design box (Ni 0-30, Al 0-9.5, Fe 0-4.5, Mn 0-4 wt%) is 4-dimensional, so only 5 or more feeders can fill it.
  With 4, two solutes move together.

**Dilution budget.** To reach a corner, the sum over solutes of target ÷ master content must stay at or below 1:

- C71500 with Cu-9.5Al: 30/31 + 9.5/9.5 = **1.97**, so the Ni-30 and Al-9.5 corner is unreachable.
- Monel 400, Al-50Cu, Fe and Cu-30Mn: **0.82**, so the whole box is reachable.

**Coverage** is the share of 6,000 random box points that a non-negative mix hits within the tolerance on every
element (model, `library_throughput.py`):

| Feeders: masters | Box covered (±0.5 wt%) | (±1.0 wt%) | Max Al at 30 Ni | Hits C70600 / C71500 / C95800 / C63000 | Bought, not atomized |
|---|---|---|---|---|---|
| 2: C71500 + C95800 | 0.5 % | 3.8 % | 0.8 | no / yes / yes / no | C71500 |
| 2: Cu + C71500 | 0.2 % | 1.2 % | 0.5 | no / yes / no / no | C71500 |
| 3: Cu + C71500 + C95800 | 3.3 % | 12 % | 0.8 | no / yes / yes / no | C71500 |
| 3: Cu + Monel 400 + C95800 | 4.7 % | 18 % | 1.5 | no / yes / yes / no | Monel 400 |
| 4: Cu + C71500 + CuAl9.5Fe1 + Cu-5Fe-5Mn (task example) | 13 % | 26 % | 0.8 | yes / yes / no / no | C71500, Cu-Fe-Mn |
| 4: Cu + Monel 400 + Al-50Cu + C95800 | 15 % | 31 % | 9.5 | no / yes / yes / yes | Monel 400 |
| **4: Cu + Monel 400 + Al-50Cu + Fe-Mn premix** | **40 %** | **70 %** | 9.5 | yes / yes / no / no | Monel 400, Fe-Mn |
| **5: Cu + Monel 400 + Al-50Cu + Fe + Cu-30Mn** | **100 %** | **100 %** | 9.5 | yes / yes / yes / yes | Monel 400, Fe |
| 5: Cu + C71500 + Al-50Cu + Fe + Cu-30Mn | 89 % | 89 % | 2.7 | yes / yes / yes / yes | C71500, Fe |
| 5: Cu + Ni + Al + Fe + Cu-30Mn (elemental) | 100 % | 100 % | 9.5 | yes / yes / yes / yes | Ni, Fe |

The master compositions are mid-spec values, listed in the script. The C70600 miss in some rows comes from its
1.4 wt% Fe, which those sets cannot add without Al.

**Recommended sets (estimate, built on the model):**

- **2 feeders (fast track, or the Mines X2 today): C71500 + C95800.**
  - It walks the line between the two naval reference alloys, a meaningful 1-D question: trading Ni for Al, Fe and
    Mn.
  - Both ends are commercial alloys, so both can be checked against handbook properties.
  - Cu + C71500 instead gives the Cu-Ni binary from 0 to 31 Ni.
- **3 feeders: Cu + Monel 400 + C95800.** A Cu-Ni-NAB triangle covering about 18 % of the box at ±1 wt%.
- **4 feeders: Cu + Monel 400 + Al-50Cu + an Fe-Mn premix.**
  - Ni and Al are independent, and Fe and Mn move together at the box's 4.5:4 ratio.
  - If hitting NAB exactly matters more than Fe-Mn freedom, swap the premix for C95800.
- **5 feeders (the full machine): Cu + Monel 400 + Al-50Cu + Fe + Cu-30Mn.**
  - This covers the whole box.
  - The all-elemental set also covers it, but brings Ni porosity and fine, combustible Al powder (Section 3,
    estimate).

**What the atomizer can make.**

- Masters it can make (margin over 150 °C at 1,300 °C):
  - Cu: 215 °C (`feedstock.md`);
  - C95800: 240 °C (`feedstock.md`);
  - Al-50Cu: liquidus about 600 °C (estimate);
  - Cu-30Mn: about 880 °C (estimate);
  - an Al-bronze: about 1,045 °C (estimate).
- Masters it can't, which must be bought:
  - Monel 400;
  - C71500;
  - Fe;
  - any Cu-Fe master with more than a few percent Fe, whose liquidus climbs past 1,300 °C (estimate).
- **Density mismatch.** Al-50Cu is a brittle intermetallic with a density of about 4.2 g/cm³ against 8.9 for the Cu
  alloys (rule of mixtures, estimate). Its catchment will differ, so it needs its own calibration (Section 5).

## 5. Composition control, response time and mixing

- **Feeder response.**
  - Powder Motion Labs advertises "near-instant" on and off with electrodynamic gating, but gives no figure
    ([powdermotionlabs.com](https://www.powdermotionlabs.com/)) [V].
  - Singh, Kapil and Das review feeder mechanisms and their transients (*Addit. Manuf.* 35 (2020) 101388,
    [10.1016/j.addma.2020.101388](https://doi.org/10.1016/j.addma.2020.101388)) [P].
  - Take a 5-20 s time constant, including transport in the line (estimate). On the 60 × 10 mm wall a layer takes
    about 40 s at 10 mm/s with a 1.5 mm hatch, and on a one-bead wall about 6 s.
  - So on thick walls, remelting rather than the feeder sets the transition (model).
- **Transition length.** If 40 % of each layer's pool is remelted previous layer, the old composition falls to 5 %
  after 3.3 layers. At 0.35 mm layers that is 1.1 mm (model). It is 0.9-2.1 mm for 30-60 % remelt.
  - Karnati et al. measured transition lengths that changed with duty cycle, but gave them only in a figure [P].
- **Gradients go layer by layer, not along the track.** At 10 mm/s, a 5-20 s feeder change smears over 50-200 mm.
  That is longer than the wall (estimate).
- **Discrete pads need a purge** to a catch cup while the ratios settle: 60 s and about 6 g per composition change
  in the model (estimate).
- **Mixing.**
  - Melt-pool convection mixes the liquid within the pool's life (estimate).
  - What stays unmixed is particles that never melt, such as Ni in Williams et al. [P]. Low-liquidus masters avoid
    this.
  - Separate feeders also avoid the segregation by density and size that a premixed hopper suffers, Al-50Cu at
    about 4.2 against Cu at 8.9 g/cm³ (estimate).
- **Catchment against composition.**
  - Each master has its own catchment efficiency (CE), set by its size, density, shape and absorptivity. Karnati
    saw lower capture for the Cu-rich blend [P].
  - The deposit follows Σ Fᵢ·CEᵢ·cᵢ / Σ Fᵢ·CEᵢ, not the feed ratio. Fᵢ is the feed rate of master i and cᵢ its
    composition.
  - Composition error for a Cu-15Ni-5Al-2Fe-2Mn target (model, 95th percentile, wt%):

| Feed scatter (1σ) | Uncalibrated CE error (±) | Ni | Al | Fe | Mn |
|---|---|---|---|---|---|
| 2 % | 0 | 0.56 | 0.21 | 0.08 | 0.08 |
| 5 % | 0 | 1.41 | 0.54 | 0.21 | 0.21 |
| 2 % | 10 % | 1.71 | 0.63 | 0.24 | 0.24 |
| 5 % | 20 % | 3.55 | 1.31 | 0.51 | 0.50 |

  - **So calibrate CE per master.** Build a short single-master wall, weigh the powder fed and the deposit, and
    repeat each campaign. Feed-rate stability then matters most for Ni, the largest solute.
  - Mn may also evaporate preferentially in the laser pool, as it does in laser melting of high-Mn steels. Measure
    it rather than assume it (estimate).

## 6. Verifying composition

| Method | Where it fits | Limits (estimate unless cited) |
|---|---|---|
| XRF on the machined top of each pad, handheld or benchtop | Every pad; fast (about 1 min a spot) | Cu, Ni, Fe and Mn are easy. Al (Kα 1.49 keV) is weak in air and needs a He purge or vacuum for good accuracy. XRF samples only the near surface, so machine off the oxidized skin first. |
| SEM-EDS line scans on polished sections | Every graded wall (it resolves the 1.1 mm transitions); a subset of pads | Standardless EDS is semi-quantitative. Karnati et al. used it and quote a 4 wt% match to the blend [P]. Use standards for better than about ±1 wt%. |
| ICP-OES on drillings | About 10 % of pads, as the reference that calibrates XRF | Destructive; days of turnaround outside the lab |
| Inert-gas fusion for O and N | A subset, plus every master lot | Oxygen pickup drives porosity and corrosion |
| Optical emission in situ | Later | Real-time Cr measurement during DED has been shown (Song and Mazumder, *IEEE Sens. J.* 12 (2012) 958, [10.1109/JSEN.2011.2162316](https://doi.org/10.1109/JSEN.2011.2162316)) [P]. Not needed for the first machine. |

**Loop.**

1. Calibrate CE per master.
2. Print.
3. XRF every pad.
4. Run an EDS line scan on every wall.
5. Run ICP on 10 % of pads.
6. Correct the feed ratios for the next campaign.

## 7. Throughput: compositions per day and powder per composition

**Assumptions (estimates unless noted; all in the script):**

- Total feed 6 g/min. The range is 2-15: the MX-Lab feeds 0.03-2 g/min (PR 245 survey), and Karnati fed about
  15 g/min at 1 kW [P].
- The beam is on 60 % of the time on pads and 70 % on walls.
- A 60 s purge per composition change on pads, and a 30 g heel per hopper per campaign of 40 compositions on
  4 feeders. `feedstock.md` uses a 2 min purge at 2 g/min (4 g) for its single builds, against 6 g here at the
  higher total feed. Both are estimates, and both give about 41-42 g of powder per pad at 50 % CE.
- 6.5 productive hours in an 8 h day, and 0.75 h to change a plate.
- 20 pads of 15 × 15 × 8 mm per plate; the graded wall is 60 × 10 × 40 mm with 10 steps.
- CuNi density 8.94 g/cm³. NAB-rich compositions need 0.86 times the powder.
- For LPBF: a 100 g bed fill, a 0.5 kg minimum lot, and 20.8 % LPBF yield (`feedstock.md`). Atomizer and LPBF
  each manage 1-2 compositions a day.

| Approach | CE | Deposit per composition (g) | Powder per composition (g) | Per kg of powder | Per kg of atomizer charge | Per day |
|---|---|---|---|---|---|---|
| (a) DED graded wall, 10 steps | 30 / 50 / 70 % | 21.5 | 74 / 45 / 33 | 14 / 22 / 31 | 9 / 14 / 19 | 18 / 26 / 33 |
| (a') DED thin graded wall, one bead | 30 / 50 / 70 % | 4.3 | 16 / 11 / 8 | 61 / 94 / 122 | 39 / 59 / 77 | 49 / 60 / 65 |
| (b) DED discrete pads | 30 / 50 / 70 % | 16.1 | 63 / 41 / 32 | 16 / 24 / 31 | 10 / 15 / 20 | 21 / 32 / 40 |
| (c) LPBF pre-alloyed coupons | n/a | 8.9 (10 mm cube) | 100 g bed from a 0.5 kg lot | 10 per kg of LPBF-cut powder | **2** | **1-2** |
| (d) DED pre-alloyed, one lot each | 50 % | 16.1 | 68 g from a 0.5 kg lot | n/a | 2 | 1-2 |

| Campaign at 50 % CE | DED pads | DED graded walls | LPBF pre-alloyed |
|---|---|---|---|
| 40-composition screen | 1.6 kg powder, 1.3 days | 1.8 kg, 1.5 days | 20 kg of charge, 20-40 days |
| 144-point grid (4 Ni × 4 Al × 3 Fe × 3 Mn levels) | 5.6 kg, 4.5 days | 6.3 kg, 5.4 days | 72 kg, 72-144 days |

**What sets the pace (estimate).**

- **On DED, characterization will be slower than printing.** Thirty pads a day is more than one person can machine,
  polish, XRF, indent, corrosion-test and measure in a day.
- **On LPBF, the atomizer sets the pace, not the printer.** The lab made five C63000 runs between Oct 27 and Nov 13
  (`feedstock.md`).
- **The per-kg-of-charge column is a ceiling for DED.** It assumes every master is atomized in-house, but Monel 400
  and Fe are bought sieved.
- **Pre-alloyed DED (row d) is limited like LPBF.** It is only better per lot because the DED window takes three
  times as much of each lot.

## 8. Recommended workflow for the Cu-Ni-Al-Fe-Mn program (estimate)

1. **Masters.**
   - Buy gas-atomized Cu, Monel 400 (or C71500 for a 2-feeder start) and Fe, in 45-150 µm.
   - Atomize C95800, Al-50Cu and Cu-30Mn in the rePOWDER, about 1 kg charge each. The DED window gives about 630 g a
     lot (`feedstock.md`).
2. **Calibrate.** Run single-master walls for CE, then an XRF and ICP check of three or four blends.
3. **Map.** Graded walls along chosen lines, for example C71500 to C95800 and Cu to Monel. Use hardness and EDS
   maps to find where properties change.
4. **Rank.** Discrete pads, about 20 per plate and 40 per campaign, tested for density, hardness, corrosion (1 cm²)
   and conductivity. This is where a Bayesian-optimization loop chooses the next batch.
5. **Confirm.** Atomize the two to four finalists as pre-alloyed lots, where the margin allows: about 12 wt% Ni or
   less keeps 150 °C (`feedstock.md`). Use them for test walls, tensile bars and an LPBF coupon. Compare against
   the in-situ pads to check the mixing route.
6. **Before the custom machine exists:**
   - Mines' 4-feeder FormAlloy X2 can run the 2-, 3- or 4-feeder sets.
   - Utah's MX-Lab could run the 5-feeder set if it has five or more of its up-to-six hoppers fitted, within its
     power limit (PR 245 survey).

## 9. Gaps and lookups still to do

- **Search budget.** The shared web-search budget ran out in this session. Still to check:
  - graded or library DED work in Cu-Sn and Cu-Cr inside the Cu corner;
  - measured feeder time constants;
  - Al loss in DED of Al-bronze;
  - commercial availability of gas-atomized Monel 400 and C71500 in 45-150 µm.
- **Unverified content.** The Dong et al. (2017) process details and the content of the method papers in Section 2
  come from memory. Their DOIs, titles and authors were checked.
- **Liquidus estimates.** The liquidus values for Al-50Cu, Cu-30Mn and Monel 400 are estimates. Check them against
  the binary diagrams and the Special Metals datasheet.
- **Unmeasured inputs.** Catchment per master and heel per hopper are unmeasured. They are the two inputs that most
  change powder per composition. Measure them on the first machine day.
