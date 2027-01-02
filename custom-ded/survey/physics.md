# The physics of copper for a custom DED machine (issue 469)

Prepared 2026-12-16 for the custom copper DED study ([issue 469](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/469)).
It builds on section 2 of the PR 245 survey (`equipment/printer-survey/ded-options.md`) and does not repeat its
deposition-evidence tables. The melt-pool model behind every "model" number is in
[`../sim/meltpool/`](../sim/meltpool/README.md) (Python, runs in minutes on a laptop).

**Evidence labels:** **[P]** peer-reviewed, **[PP]** preprint or abstract, **[V]** vendor or trade-association
datasheet, **[G]** government report, **[S]** secondary (aggregator or encyclopedia citing a handbook),
**[M]** this study's model, **[E]** estimate or inference. "(abstract)" means only the abstract was read.

---

## Answer first

1. **Copper's problem is heat conduction at least as much as reflectance.** To hold a 1 mm wide melt pool that
   reaches 0.25 mm into the layer below on a thick plate at 10 mm/s, the model needs about **1.1 kW absorbed for
   pure Cu** (0.9 kW for CuCrZr), 0.26-0.29 kW for CuNi 90/10, CuNi 70/30 and NAB, and 0.26-0.33 kW for the Al
   alloys [M]. A 1 mm thin wall, where heat can only flow down the wall, needs **3.5 times less for pure Cu**
   (0.31 kW absorbed) and 2-2.4 times less for CuNi and NAB [M]. A small part or a wall standing on steel behaves
   like the wall, not the plate.
2. **Absorptance decides how much of the delivered power that costs.** Polished Cu absorbs 2.7% at 1070 nm but
   41% at 515 nm and 46% at 450 nm (optical constants), about 15% when molten at 1070 nm, and 27-32% (IR) or
   72-77% (green) as a powder bed (table in section 1). Aluminum absorbs only 5-8% at all three wavelengths, so
   **green and blue help copper (about 3-4 times less delivered power) but not aluminum**.
3. **The alloys' conductivity rises with temperature while copper's falls.** Pure Cu drops from 401 to about
   330 W/m·K at the melting point; CuNi 70/30 rises from 29 to about 90, CuNi 90/10 from 48 to about 100 and NAB
   from 50 to about 118 W/m·K [V for the measured part, E above it]. The 8-14x gap at room temperature shrinks to
   about 3-4x where it matters, so datasheet k at 20 C makes CuNi and NAB look easier than they are.
4. **Absorptance jumps when copper melts, which makes start-up the hard step at IR.** Starting a pool on a cold,
   polished Cu plate with a 1 mm IR spot takes 5-16 kW delivered (solid absorptance 0.10-0.03); keeping one going
   takes about 7 kW on a plate or 2 kW on a wall [M]. In the transient model a 2.5 kW IR beam on a 1 mm Cu wall
   (standing on a 25 C heat sink) starts a pool at once if the coupling is 0.15 from the start; if the cold surface
   absorbs 0.10 the pool appears only after 14 mm of travel, once the wall has warmed, and at 0.05 never [M]. Blue
   and green have almost no such gap.
5. **Back reflection is worse for copper than for aluminum** because molten Cu still reflects about 85% at
   1070 nm, because copper needs several times more delivered power (so the reflected watts scale with it), and
   because a DED head looks straight down at a flat pool. A polished, flat target square to the beam can send
   most of the delivered power back into the head (the repo's LPBF ray trace gives 309-357 W of 400 W for
   polished aluminum [M, other repo study]). Documented damage includes a machine mirror coating ruined by 12 h of
   back reflection in 1 kW IR copper LPBF [P]. Mitigations: tilt the beam a few degrees off normal, monitor the
   return, start on powder or a rough or steel start pad, or use blue/green.
6. **Arc efficiency does not depend on wavelength or much on alloy:** about 0.67 for GTAW, 0.84 for GMAW,
   0.85 for controlled-dip GMAW such as CMT and 0.47 for plasma arc (calorimetry) [P]. Copper's problem with
   arcs is again conduction: the model needs 6-8 kW of GTAW or PTA power for a 4 mm bead on a thick Cu plate at
   25 C, against 1.6-2.1 kW for CuNi and NAB [M].
7. **Oxygen and hydrogen matter more for copper than for aluminum alloys' DED, and differently for each
   alloy.** Cu₂O reacts with hydrogen to make steam porosity in non-deoxidized copper; oxide skins slow powder
   incorporation into the pool; NAB carries an Al₂O₃ skin; CuNi fillers carry Ti as a deoxidizer. An inert
   enclosure, deoxidized (oxygen-free) feedstock and dry gas are the defenses (section 4).

---

## 1. Absorptance vs wavelength, state and temperature

Normal-incidence absorptance A = 1 - R. Rows marked "n,k" are Fresnel values computed from published optical
constants for a smooth, clean surface at room temperature (they are lower bounds for real surfaces).

| Material | State | IR 1064-1070 nm | Green 515-532 nm | Blue 445-457 nm | Source |
|---|---|---|---|---|---|
| Pure Cu | polished solid, room temperature (n,k) | **2.7%** | **41% / 40%** | **47% / 46%** | Johnson & Christy 1972 [P], https://doi.org/10.1103/PhysRevB.6.4370 |
| Pure Cu | bulk solid, 300-500 K | 4.0% (1085 nm) | 54.5% (525 nm) | 65.2% (457 nm) | Spisz et al. 1969, NASA TN D-5353 [G], tabulated in Siva Prasad et al. 2020, https://doi.org/10.1007/s00170-020-05117-z |
| Pure Cu | solid, "conduction welding" process values | about 4-5% | about 60% | up to about 80% | Nordet et al. 2022 [P] (via PR 245 survey) |
| Pure Cu | liquid | about 15% (solid about 5%) | not found | not found | Helm et al. 2020 [P] (abstract), https://doi.org/10.1007/s40194-020-00849-8 |
| Cu powder (OFHC / ETP) | powder bed, room temperature | 27.3% / 32.0% | 72.2% / 76.9% | not measured | Gruber et al. 2021 [P], https://doi.org/10.3390/ma14133642 |
| Cu powder | powder bed | 29% (67% with 0.1 wt% C nanoparticles) | | | Jadhav et al. 2019 [P], https://doi.org/10.3390/ma12152469 |
| 39 powders incl. Cu, brass | powder bed | baseline | | 2.4-3.3x the IR value on average | Brandau et al. 2022 [P], https://doi.org/10.1016/j.matdes.2022.110591 |
| Cu alloys in a keyhole | powder bed, keyhole | up to 0.91 | | | NIST [P], https://www.nist.gov/publications/absorptivity-scaling-behaviour-during-laser-powder-bed-fusion-copper-alloys |
| Pure Ni (CuNi end member) | polished solid (n,k) | 22.1% | 37.8% / 36.6% | 42.9% | Johnson & Christy 1974 [P], https://doi.org/10.1103/PhysRevB.9.5056 |
| CuNi 90/10, 70/30 | solid | 6-15% / 8.5-20% | 38-50% | 42-55% | [E]: between the Cu and Ni rows (8.5% is the 70/30 rule-of-mixtures value), raised for oxide and temperature |
| NAB (C95800) | solid | 5-15% | 38-50% | 42-55% | [E]: Drude estimate from its resistivity (about 4.7% polished) plus oxide; no measurement found |
| CuCrZr | solid | 3.5-10% | about as Cu | about as Cu | [E]; pre-alloyed Cu-Cr(-Zr) powders reflect "slightly" less than Cu (Jadhav 2019, no numbers) |
| Pure Al | polished solid (n,k) | 5.0% | 8.2% / 8.4% | 7.8% | Rakić 1995 [P], https://doi.org/10.1364/AO.34.004755 |
| Pure Al | bulk solid | 5.2% | 13.5% | 13.6% | Spisz et al. 1969 [G], via Siva Prasad 2020 |
| Pure Al | interband peak, 795-816 nm | 13.1-13.4% | | | Rakić 1995 [P] |

What the table means:

- **Why copper is so reflective at IR and not at blue.** Copper's d-band absorption edge sits near 2.1 eV
  (about 590 nm): above it (green, blue) interband transitions absorb 40-65%, below it only the free electrons
  absorb, a few percent [E, textbook optics]. Aluminum has no edge in the visible; its only feature is a weak
  interband peak near 800 nm, so its absorptance is 5-13% everywhere from 450 to 1070 nm.
- **Temperature.** Free-electron (IR) absorptance scales roughly with electrical resistivity [E, Drude model].
  Copper's resistivity rises about sixfold from room temperature to the solid at the melting point, and about
  twofold more on melting [E], which is consistent with IR absorptance going from about 3% (cold) to about 5%
  (hot solid) to about 15% (liquid) (Helm 2020). Green and blue absorption is interband and changes little with
  temperature [E]. Oxide films (Cu₂O, CuO) and roughness raise IR absorptance; surface-oxidized Cu powder has
  been used for exactly that in LPBF (Jadhav et al., https://doi.org/10.1002/mdp2.94, abstract) [P], but no
  calibrated film value was found.
- **Alloys.** Alloying raises resistivity, which raises IR absorptance: CuNi 70/30 (about 37.5 µΩ·cm) and NAB
  (about 21-25 µΩ·cm) are 12-22 times more resistive than Cu, and Ni brings d-states near the Fermi level that
  absorb in the near IR [E]. This is why CuNi and NAB are routinely laser-clad at IR and why the PR 245 survey
  finds IR adequate for them.
- **Powder.** A powder bed absorbs 2-10 times more than a flat surface because light bounces between particles
  (rows above). In blown-powder DED, particles in flight intercept part of the beam and some land in the pool
  hot, and the pool surface is wavy, so the effective coupling sits between the liquid value and the powder-bed
  value [E]. The model uses the liquid (pool) value as its base and the powder value as an optimistic bound;
  its validation (section 7 and [`../sim/meltpool/README.md`](../sim/meltpool/README.md)) points to the upper
  part of that band at IR.

## 2. Thermal conductivity, diffusivity and melting range

| Alloy | k at 20 C (W/m·K) | k at 400 C | k near solidus | α at 20 C (mm²/s) [M] | Solidus-liquidus (C) | Sources |
|---|---|---|---|---|---|---|
| Pure Cu (C10100/C10200) | 401 | 374 | about 330 | 116 | 1084.6 (melting point) | k: Ho, Powell & Liley 1972 recommended values [P], https://doi.org/10.1063/1.3253100, as tabulated by eFunda [S], https://www.efunda.com/materials/elements/TC_Table.cfm?Element_ID=Cu; DKI Cu-OFE [V], https://kupfer.de/wp-content/uploads/2019/11/Cu-OFE.pdf; c: NIST WebBook [P], https://webbook.nist.gov/cgi/cbook.cgi?ID=C7440508&Mask=2 |
| CuCrZr (C18150, aged) | 310-330 | 336 | about 255 [E] | 94 | 1070-1080 | DKI CuCr1Zr [V], https://kupfer.de/wp-content/uploads/2019/11/CuCr1Zr.pdf (to 400 C; precipitates redissolve above, solution-annealed k is 170) |
| CuNi 90/10 (C70600) | 40-50 | about 75 [E] | about 100 [E] | 14 | 1100-1145/1150 | CDA [V], https://alloys.copper.org/alloy/C70600; DKI CuNi10Fe1Mn [V] (k 50.2, resistivity 19 to 22 µΩ·cm from 20 to 200 C), https://kupfer.de/wp-content/uploads/2019/11/CuNi10Fe1Mn.pdf |
| CuNi 70/30 (C71500) | 29 | about 51 [E] | about 90 [E] | 8.6 | 1170-1240 | CDA [V], https://alloys.copper.org/alloy/C71500 |
| NAB (C95800; CuAl10Fe5Ni5-C) | 36 (CDA) / 51 (DKI) | 80 (DKI, measured) | about 118 [E] | 15 | 1043-1060 | Concast (CDA values) [V], https://www.concast.com/c95800.php; DKI [V] (51/59/66/73/80 at 20/100/200/300/400 C), https://kupfer.de/wp-content/uploads/2019/11/CuAl10Fe5Ni5-C.pdf |
| AlSi10Mg | 100-110 as built, 155-165 heat treated | about 160 [E] | about 157 [E] | 62 | about 557-596 [E] | EOS datasheet [V], https://www.eos.info/03_system-related-assets/material-related-contents/metal-materials-and-examples/metal-material-datasheet/aluminium/material_datasheet_eos_aluminium-alsi10mg_en_web.pdf |
| Al 6061 | 155-167 | about 190 [E] | about 193 [E] | 69 | about 582-652 [E] | NIST 6061-T6 fit [S], https://trc.nist.gov/cryogenics/materials/6061%20Aluminum/6061_T6Aluminum_rev.htm |

Liquid conductivity near melting: Cu about 160-166 W/m·K (Wiedemann-Franz with liquid resistivity about
21 µΩ·cm) [E]; Al about 89 W/m·K (Leitner et al. 2017 [P], https://doi.org/10.1007/s11661-017-4053-6).

How k changes with temperature, and why:

- **Pure Cu and CuCrZr:** phonons scatter the electrons more as temperature rises, so k falls about 18% to the
  melting point and roughly halves on melting (rows above).
- **CuNi and NAB:** solute atoms already scatter most electrons, so resistivity is high and nearly constant, and
  the Wiedemann-Franz law (k ≈ L₀T/ρ) makes k rise almost in proportion to absolute temperature. DKI's measured
  NAB curve (51 to 80 W/m·K from 20 to 400 C) and its CuNi 90/10 resistivity data follow this; extending them to
  the solidus gives roughly twice to three times the room-temperature k ([`materials.py`](../sim/meltpool/materials.py),
  Wiedemann-Franz fit) [E]. A direct high-temperature measurement for these alloys (Ho et al. 1978 covers Cu-Ni,
  https://doi.org/10.1063/1.555583) should replace these fits.
- **Room-temperature datasheet values disagree by 25-40%** for CuNi 90/10 (CDA 40-45 vs DKI 50) and NAB (CDA 36
  vs DKI 51). The model uses DKI's NAB curve because it is the only one measured against temperature; that makes
  its NAB powers about 20% higher than the CDA value would [M].
- The temperature-averaged conductivity over 25 C to the liquidus, which is what sets the melt-pool size, is
  364 (Cu), 308 (CuCrZr), 81 (CuNi 90/10), 63 (CuNi 70/30), 89 (NAB), 157 (AlSi10Mg) and 186 W/m·K (6061) [M].

## 3. Conduction vs keyhole

- **Criterion.** King et al. 2014 [P], https://doi.org/10.1016/j.jmatprotec.2014.06.005, put the conduction to
  keyhole transition at a normalized enthalpy ΔH/h_s = A·P / (π h_s √(α v r³)) of about π T_b/T_m, which is about
  6.6 for Cu (T_b 2835 K, T_m 1358 K) and about 9.2 for Al [E, from the criterion].
- **What it gives for a DED spot.** With a 1 mm (1/e²) spot at 10 mm/s on a 25 C plate, the keyhole threshold is
  about 1.2 kW absorbed for Cu, 0.5-0.6 kW for CuNi and NAB, and 0.6-0.7 kW for the Al alloys [M]. Delivered,
  that is about 8 kW IR or 2.2 kW blue for Cu, 2.4-3.3 kW IR for CuNi/NAB [M].
- **The consequence for pure Cu on a plate:** the 1.1 kW absorbed needed for a 1 mm fused bead is within 10% of
  the keyhole threshold [M]. A copper plate cannot be given a wide conduction pool from a small spot without its
  surface approaching boiling; the process window is a sliver, and a jump into keyhole mode (absorptance up to
  0.91, NIST) is what makes IR copper processing unstable. Larger spots, preheat or thin sections widen it; a
  short wavelength lowers the delivered power at which it sits but not its relative width, since both limits
  scale with absorbed power [M]. CuNi and NAB at 1 mm sit comfortably in conduction mode up to 2.4-3.3 kW IR [M].
- Hess et al. 2011 [P] (abstract), https://doi.org/10.1016/j.phpro.2011.03.012: a 515 nm beam preheating copper
  raises absorptance and lowers the deep-penetration threshold of a 1030 nm beam (a hybrid green + IR head).
- Gruber et al. 2021 [P] (citing others): stable IR LPBF of copper is "not possible" below about 500 W, even with
  LPBF's small spots.

## 4. Oxidation and gas porosity

- **Oxygen in copper.** Oxygen dissolves in solid Cu only to a few ppm; the rest sits as Cu₂O (Jadhav et al. 2019
  [P]). In IR LPBF of Cu, oxygen fell from 925 ppm in the powder to 146 ppm in the part; that part's conductivity
  (39% IACS) was dominated by 0.17 wt% phosphorus, not oxygen (same paper). Green-laser LPBF parts at >99.95%
  density reached 100.0 ± 0.44% IACS from OFHC powder and 98.6% from ETP powder (Gruber 2021 [P]). So
  **feedstock chemistry (deoxidizer residue, P) sets conductivity more than a few hundred ppm of oxygen** does.
- **Oxide skins and wetting.** Oxide skins on the pool slow powder incorporation, most strongly on aluminum
  substrates (Siva Prasad et al. 2020 [P], abstract); copper oxides mainly reduce wetting between layers (same
  paper). No study tying the chamber O₂ level in ppm to Cu DED porosity was found; DED heads with only local argon
  shielding give the pool more oxygen exposure than a glovebox [E].
- **Hydrogen ("hydrogen sickness").** In copper that contains Cu₂O (tough-pitch grades such as C11000), hydrogen
  diffusing in reacts as Cu₂O + 2H → 2Cu + H₂O; the steam cannot diffuse out and opens grain-boundary porosity.
  This is why oxygen-free (C10100/C10200) or phosphorus-deoxidized copper is used for welding [E, standard
  metallurgy]. Hydrogen is also several times more soluble in liquid than in solid copper (commonly quoted about
  5-6 vs 1.5-2 cm³ per 100 g near the melting point, a drop of about 3x on freezing; for aluminum the drop is
  about 19x) [E, handbook values not re-checked here]. Moist gas, wet powder and hydrocarbon contamination are
  the sources.
- **CuNi.** Cu-Ni weld metal is prone to porosity from O, N and H; ERCuNi filler (AWS A5.7) carries a few tenths
  of a percent Ti as a deoxidizer and nitrogen getter [E, not re-checked]. For atomized CuNi powder the same
  argues for low-oxygen, deoxidized lots and an inert enclosure. The PR 245 survey adds that elemental-Ni blends
  gave gas and shrinkage porosity in DED (Karnati 2019).
- **NAB.** Its 9-10% Al forms a tenacious Al₂O₃ skin: arc welders need cathodic cleaning (AC GTAW or DCEP GMAW),
  and trapped oxide films and hydrogen are the usual porosity sources [E]. Fraunhofer IPK nevertheless reached
  >99.8% density by IR laser powder DED from ultrasonically atomized NAB (PR 245 survey).
- **Mn, Al, Mg loss.** Mn (boils at 2061 C), Al (2470-2519 C) and Mg (1090 C) boil below copper (2562 C) [S],
  https://en.wikipedia.org/wiki/Boiling_points_of_the_elements_(data_page). The conduction model's peak surface
  temperature passes copper's boiling point at about 1.1-1.7 kW IR for CuNi and NAB at 10 mm/s [M]; a real pool,
  stirred by Marangoni flow, runs cooler, but **expect Mn (and Al in NAB) loss near the upper edge of the window**,
  which matters for composition screening.

## 5. Back reflection

**Why it is worse for copper than for aluminum.**

| | Cu at 1070 nm | Al at 1070 nm | Source |
|---|---|---|---|
| Reflectance, polished solid | 0.973 | 0.950 | Johnson & Christy 1972; Rakić 1995 (n,k) [P] |
| Reflectance, bulk solid 300-500 K | 0.960 | 0.948 | Spisz et al. 1969 [G] |
| Reflectance, liquid | about 0.85 | not found (likely about 0.9) | Helm 2020 [P] (abstract); [E] |
| Delivered IR power for a fused bead, thin wall, 10 mm/s | about 2.1 kW | about 0.7-0.9 kW | [M] |
| Same, thick plate | about 7.2 kW | about 2.2-2.8 kW | [M] |

- The reflectances look similar, but **copper needs 2.5-3 times more delivered IR power than aluminum for the same
  bead, and stays shiny after it melts**, so the reflected watts are about 2.5-3 times larger: about 1.8 kW
  reflected from a 2.1 kW copper wall deposit against about 0.6-0.8 kW for an aluminum one [M+E]. During
  start-up (no pool yet, solid absorptance 0.03-0.10) 90-97% of the beam is reflected [E].
- **How much goes back into the optics.** A flat, smooth target square to a coaxial beam at focus acts as a cat's
  eye and sends nearly all of the reflected light back through the lens to the fiber. This repo's ray trace of
  the aluminum LPBF (`desktop-lpbf/analysis/optics/back-reflection/README.md` on branch
  `claude/desktop-lpbf-fast-track`, issue 451) found 309-357 W of 400 W returning into the lens from a polished
  plate square to the beam; a real melt pool returned 4.65 W into the fiber core and 18 W into the cladding at the
  worst point (1.2% and 4.5%), and powder or a blasted plate about four orders of magnitude less than polished
  metal [M, other repo study]. Scaling those fractions to a 2 kW copper DED head gives roughly 25 W into the core
  and 90 W into the cladding from a flat pool, and well over 1 kW into the head from a polished start surface
  [E, different optics, to be re-done for the real head].
- **Documented damage.** In 1 kW IR copper LPBF, the machine mirror's coating was damaged "after 12 h exposure to
  laser back reflection" (Jadhav et al. 2019, https://doi.org/10.1016/j.jmatprotec.2019.02.022, as reported in
  Tran et al. 2019, https://doi.org/10.3390/met9070756, Fig. 5d) [P]. Returned light burns polymer parts inside
  fiber lasers (Rivera 2018, https://doi.org/10.1117/12.2292271, cited by the repo's LPBF study) [P].
- **Mitigations.**
  - *Tilt.* Tilting the beam by more than the focusing half-angle moves the specular return off the lens,
    because the reflected axis turns by twice the tilt; for a 20 mm beam focused at 200 mm the half-angle is
    about 3 degrees [E]. The LPBF study shows the sign and pivot of a tilt matter (a 1 degree tilt the wrong way
    increased the return) [M, other repo study]. A DED head tilted 5-10 degrees, or a part tilted by a 5-axis
    stage, avoids the flat-pool cat's eye; a curved pool still returns some light.
  - *Start surface.* Start the bead on powder, a blasted or oxidized pad, or a steel start plate; never on
    polished copper. The model's start-up power falls 3x from polished to oxidized copper (section 1 values) [M].
  - *Monitor and interlock.* A return photodiode at the head and the laser's own back-reflection monitoring
    (industrial fiber lasers offer it; thresholds and options are vendor-specific and were not verified here),
    with the controller shutting the beam off on a return alarm. Ask vendors for core and cladding return limits,
    as the LPBF study did.
  - *Isolators.* Free-space Faraday isolators rated for multi-kW multimode beams are not a standard DED option
    [E, not verified]; the practical protection is geometry plus monitoring.
  - *Short wavelength.* At 450 or 515 nm copper reflects 35-60% instead of 85-97%, cutting the returned power
    about 2-3 times at the same delivered power, and the power needed is 3-4 times lower again [M+E].
  - *Off-axis and multi-beam heads.* Heads whose beams arrive at an angle (several converging beams around a
    central wire or powder jet, e.g. the 3 x 100 W blue head in Yamaguchi et al. 2024,
    https://doi.org/10.1007/s00170-024-14789-w) send each beam's specular return away from its own fiber [E].
    Annular (ring) powder nozzles change powder flow, not the beam path, so they do not help by themselves [E].
  - Green lasers are sold for copper for this reason ("absorbed particularly well by copper", Trumpf,
    https://www.trumpf.com/en_US/products/lasers/disk-lasers/) [V]. Whether blue diode modules tolerate returned
    light better than fiber lasers was not verified.

## 6. Arc heat-transfer efficiency (wavelength-free)

| Process | Arc (thermal) efficiency | Source |
|---|---|---|
| GTAW | about 0.67 | DuPont & Marder 1995, Weld. J. 74(12) 406s [P] (values as commonly cited; archive copy not reached) |
| GMAW | about 0.84 | same |
| Controlled-dip GMAW (CMT, STT) | about 0.85 (liquid-nitrogen calorimetry), slightly lower in an insulated box | Pépe et al. 2011 [P] (abstract), https://doi.org/10.1179/1362171810Y.0000000029 |
| Plasma arc (PAW) | about 0.47 | DuPont & Marder 1995 [P] |
| Standard factors (relative to SAW = 1) | TIG 0.6, MIG/MAG 0.8, plasma 0.6 | TWI FAQ [V], https://www.twi-global.com/technical-knowledge/faqs/faq-what-is-the-difference-between-heat-input-and-arc-energy |
| PTA (powder plasma transferred arc) | no calorimetry found; model uses 0.47-0.65 (base 0.55) | [E] |

- Within one process, efficiency can vary by more than 15% between the lowest and highest settings (Haelsig,
  Kusch & Mayr 2012 [P] (abstract), https://doi.org/10.1007/BF03321400).
- **Alloy dependence.** No Cu-specific arc calorimetry was found. Arc efficiency comes from anode heating
  (electron work function plus the anode fall), plasma convection and radiation, so it should be similar on Cu,
  steel and Al under the same arc [E]. What differs is the **melting efficiency**: the model needs about 6.8 kW of
  GTAW power for a 4 mm bead on a thick Cu plate at 3 mm/s and 25 C, against 1.6-1.8 kW for CuNi and NAB and
  1.6-2.1 kW for the Al alloys [M]. Helium-rich shielding (higher arc voltage) and preheat are the usual answers
  for thick copper [E].
- Arc processes cannot use 0.5 kg atomizer lots in wire form, but PTA can use powder (PR 245 survey, section 1).

## 7. What this says about choosing a heat source

- **For CuNi 90/10, CuNi 70/30 and NAB, a 1 kW IR fiber laser is enough** for thin walls and small parts at room
  temperature, and 1.5-2 kW IR for bulk deposits on thick plates (CuNi also at 1 kW with 200-400 C preheat)
  [M]. Even 500 W IR makes CuNi and NAB walls in the model. Blue or green would cut the power about in half but
  is not needed.
- **For pure Cu and CuCrZr, with the liquid-pool absorptance, 500 W IR is not enough in any geometry the model
  covers; 1-1.5 kW IR makes Cu thin walls only with 200-400 C preheat (CuCrZr walls from 1.5 kW without); 2 kW
  IR is the floor for Cu walls at room temperature; thick plates need 5-7 kW IR** [M]. With powder-assisted coupling (0.30) those numbers halve.
  Blue at 0.5 kW makes Cu walls; blue at 1 kW makes walls with margin, and plates only with 400 C preheat and
  powder-assisted coupling. This matches the published blue result at 650 W (UCSD) and the RRCAT IR walls at
  1.2 kW once their higher effective coupling and heat accumulation are allowed for (validation in
  [`../sim/meltpool/README.md`](../sim/meltpool/README.md)).
- **Back reflection and start-up** argue for a short wavelength for pure Cu even where IR power suffices; for the
  naval alloys IR with a tilted head and a return monitor is adequate [E].

Full tables (every alloy, wavelength, speed and preheat) are in
[`../sim/meltpool/process_windows.csv`](../sim/meltpool/process_windows.csv) and
[`../sim/meltpool/summary_tables.md`](../sim/meltpool/summary_tables.md).

## Gaps (what this file could not source)

- Measured absorptance of CuNi, NAB and CuCrZr at any of the three wavelengths, solid or liquid.
- Liquid Cu and Al absorptance at 450 and 515 nm.
- Conductivity of CuNi 70/30 above room temperature (the model uses a Wiedemann-Franz fit).
- Vendor back-reflection limits (core and cladding) and monitor thresholds for kW fiber lasers and blue diode
  lasers, and the real return fraction for a coaxial DED head (needs a ray trace of the chosen head, as the LPBF
  study did).
- Arc calorimetry for PTA and for copper base metal.
- Hydrogen solubility values and AWS A5.7 compositions were quoted from memory and are labeled estimates.
