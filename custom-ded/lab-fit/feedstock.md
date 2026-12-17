# Feedstock for the copper DED: what the atomizer can make, and how much each build uses

Part of the custom copper DED study (issue 469). It builds on the PR 245 survey
(`equipment/printer-survey/ded-options.md`) and on the lab's own atomizer records. Every number has a source, comes
from [`feedstock_use.py`](feedstock_use.py) (all of its outputs, each with its basis, are in
[`feedstock_use.csv`](feedstock_use.csv)), or is labeled "estimate".

## Answer first

1. **The rePOWDER can make DED powder for NAB, and probably for CuNi 90/10, but not for CuNi 70/30 or GRCop.** Its
   induction module stops at 1,300 °C on the crucible-wall thermocouple. That is 240-246 °C over the NAB liquidus,
   the same margin at which the published runs and the lab's one good run worked; 150 °C over C70600 (untested); only
   60 °C over C71500; and below the GRCop liquidus. Over the Cu-Ni-Al-Fe-Mn design box, about 55 % of compositions keep
   at least 150 °C of margin. In a plain Cu-Ni alloy the margin drops below 150 °C above about 12 wt% Ni, and below
   100 °C above about 21 wt% Ni (model).
2. **The atomizer's size distribution suits DED far better than LPBF. This is its main advantage.** In the lab's
   own C63000 powder, 69 % of the sieved mass falls in the DED window (45-150 µm) and 23 % in the LPBF window
   (15-63 µm), so DED gets 3.0 times as much. In Fraunhofer IPK's ultrasonic-atomized NAB the figures are 79 % and
   23 % (3.5 times). Per kg charged, at the yield of the lab's best run, that is about **630 g of DED powder against 210 g of
   LPBF powder** (model; the measured sieve check is below).
3. **A 60 × 10 × 30 mm test wall deposits 161 g of CuNi (138 g of NAB).** It takes **536, 322 or 230 g of powder
   fed at 30, 50 or 70 % catchment**, plus about 34 g for a purge and the hopper heel. One 1 kg atomizer charge covers
   it at 50 % catchment. A 0.5 kg charge does not.
4. **Overspray can be reused only from a single-composition build.** For a test wall, an estimated 40-70 % of the
   overspray can be sieved and reused after an oxygen and shape check. Overspray from a graded wall or a pad library
   is mixed, and none of it can go back in a hopper. At 50 % catchment, half of everything fed into a library is
   waste.
5. **Wire wastes almost nothing,** at 1.03-1.05 times the deposited mass (estimate), but each wire is one fixed
   composition. Public list prices are **$39-82/kg for ERCuSi-A and $79-87/kg for ERCu** (0.035 in., 2 and 10 lb
   spools), or $6-14 of wire per test wall. Neither store checked lists ERCuNi or ERCuNiAl, so those are an estimate
   of $80-200/kg (Section 7).
6. **LPBF's waste is low per build but high per composition.** On the desktop LPBF, a 10 mm cube is about 9 % of a
   100 g Cu-alloy bed, and the rest can be reused for that same alloy. But each composition needs its own atomizer
   lot in a window that takes only about 21 % of the charge. A 20-composition library would take about 5-10 kg of
   charge for LPBF, against about 1.3 kg in four master lots for DED (model).

---

## 1. Can the rePOWDER melt and atomize these alloys?

**The ceiling.** The controller reads 1,300 °C at most on the wall thermocouple. That was the setpoint of every lab
bronze run ([runs.csv](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)).
The manual gives 1,300 °C as the maximum, which is also the rating of the Type N thermocouple. AMAZEMET's manual
lists 1,600 °C and 1,850 °C versions as options, according to the lab's reference notes
([run plan @25cc027](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/25cc027/atomizer-runs/2026-10-630-bronze-run-plan.md);
desktop-lpbf `200w-induction/README.md` on PR 294's branch). The thermocouple sits in the crucible wall. While
heating, the melt lags its reading by about 2 min, which is why each run holds 2 min before pouring (same sources).

**What margin is enough.** Every published copper-alloy run on this kind of machine melted at about 1,300 °C:

- NAB chips: Müller et al. 2023 ([10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036))
  and Uhlmann et al. 2024 ([10.3390/ma17143396](https://doi.org/10.3390/ma17143396)).
- AMAZEMET's CuSn8 study ([10.3390/ma19132803](https://doi.org/10.3390/ma19132803)).

So did the lab's one good C63000 run (Oct 27). Against a NAB liquidus that is **240-250 °C of superheat**. The
lab's run plan treats 150-200 °C as the lowest margin it would try. In ultrasonic atomization the melt has to stay
liquid while it spreads into a film on a colder plate. The lab's runs failed exactly there, when the plate didn't
wet or the melt froze. So this document uses the demonstrated margin, not the 100-200 °C usually quoted for gas
atomization (estimate: no reference checked this round).

| Alloy | Liquidus (°C) | Margin at 1,300 °C | Verdict | Liquidus source |
|---|---|---|---|---|
| NAB wrought C63000 | 1,054 | **246** | **Yes**: the lab made it on Oct 27 | [Concast C63000](https://www.concast.com/c63000.php) |
| NAB cast C95800 | 1,060 | **240** | **Yes**: published (Fraunhofer IPK, cast CuAl10Ni5Fe5 chips) | [Concast C95800 (CDA data)](https://www.concast.com/c95800.php) |
| CuCrZr C18150 | 1,080 | 220 | Yes on temperature. The risk is Zr and Cr reacting with the graphite/BN crucible and with oxygen (estimate) | [CDA C18150](https://alloys.copper.org/alloy/C18150) |
| Pure Cu C10100 | 1,084.6 | 215 | Yes on temperature, but AMAZEMET's trainer called pure Cu hard, partly because evaporation fogs the viewport (run plan) | 1,357.77 K, the ITS-90 Cu fixed point ([Wikipedia, Copper](https://en.wikipedia.org/wiki/Copper)) |
| Cu-9Ni-6Sn C72700 | 1,100 | 200 | Yes, at the low edge of the demonstrated margin. 175 °C freezing range | [CDA C72700](https://alloys.copper.org/alloy/C72700) |
| Cu-15Ni-8Sn C72900 | 1,115 | 185 | Probably. 165 °C freezing range | [CDA C72900](https://alloys.copper.org/alloy/C72900); 1,114 °C primary liquidus ([MMTA 2020](https://ui.adsabs.harvard.edu/abs/2020MMTA...51.1229G/abstract)) |
| CuNi 90/10 C70600 | 1,150 | **150** | **Probably, untested.** The lab's run plan already asks AMAZEMET this. Use a BN-coated crucible, since Ni and Fe react with graphite | [Aviva C70600](https://www.avivametals.com/products/c70600-copper-nickel-90-10) |
| CuNi 70/30 C71500 | 1,238-1,240 | **60** | **No** at 1,300 °C. Needs the 1,600 °C option or purchased powder | [Aviva C71500](https://avivametals.com/products/c71500-copper-nickel-70-30), [Wieland](https://www.wieland-diversified.com/copper-nickel/copper-nickel-c71500/) |
| GRCop-42 | 1,460 | −160 | **No**: Cr and Nb can't be dissolved. Buy gas-atomized powder | [Mater. Today Commun. 36 (2023) 106665](https://par.nsf.gov/servlets/purl/10496372) |
| GRCop-84 | 1,580 | −280 | **No** | same paper. Cr₂Nb dissolves in the liquid only above 1,849 K ([10.1007/s11661-024-07315-w](https://doi.org/10.1007/s11661-024-07315-w)) |

### 1.1 The Cu-Ni-Al-Fe-Mn design space at 1,300 °C (model)

The model's liquidus starts from an ideal-solution Cu-Ni liquidus, using handbook melting points and heats of fusion
(estimates). Its rise above pure Cu is scaled by 1.18, a factor fitted to the C70600 and C71500 sheet values. Linear
slopes are then added for Al (−5.6 °C per wt%), Fe (+5) and Mn (−5), estimates read off the binary diagrams. It
reproduces C70600 at 1,145 °C (sheet 1,150) and C71500 at 1,242 °C (sheet 1,240). It gives C95800 at 1,073 °C
against the sheet's 1,060, which is an independent check. Treat it as a screen, and confirm the corners with
Thermo-Calc.

| Composition (wt%) | Estimated liquidus (°C) | Margin (°C) |
|---|---|---|
| Cu-30Ni-4.5Fe (hottest corner) | 1,264 | 36 |
| Cu-30Ni | 1,241 | 59 |
| Cu-30Ni-9.5Al-4.5Fe-4Mn | 1,191 | 109 |
| Cu-15Ni-4.5Fe | 1,189 | 111 |
| Cu-10Ni | 1,141 | 159 |
| Cu-5Ni-9.5Al-4.5Fe-1Mn (NAB corner) | 1,077 | 223 |
| Cu-9.5Al-4Mn (coldest corner) | 1,011 | 289 |

On a uniform grid over the box, **25 % of compositions keep at least 200 °C of margin, 55 % at least 150 °C and
87 % at least 100 °C**. In Cu-Ni alone, the margin is 150 °C at 11.8 wt% Ni and 100 °C at 21.5 wt% Ni.

**What this means for feedstock.** The atomizer can make the NAB and Cu-Al end of the space, and probably
Cu-10Ni. The Ni-rich end, including the C71500 reference alloy, has to come from purchased gas-atomized powder or
from blending in the DED head: for example, atomizer-made Cu-Al or NAB in one hopper and bought Cu-30Ni or Ni-rich
powder in another. The feeder set is worked out in `alloy-discovery.md`. A 1,600 °C module would put the whole box
above 300 °C of margin, but no price or lead time is public (not quoted here).

## 2. Oxygen

- **Not measured yet for the lab's powder.** The provenance record of lot `k7m2q9` lists O, C and N under "Not
  measured yet"
  ([provenance](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/2026-10-27-nab-k7m2q9/provenance.md)).
  The chamber read 24 ppm O₂ before the Oct 27 pour and 240 ppm during it. On Nov 13 it read 500-1,000 ppm before
  the pour and 352 ppm during it, and whether that was a leak or the sensor is still unsettled (same record;
  desktop-lpbf `200w-induction/README.md` §2.2).
- **Published, same machine type.** Uhlmann et al. 2024 compared five ways of turning NAB grinding chips into powder.
  The ultrasonic-atomized powder had **the lowest oxygen of the recycled routes**. The sieved chips held 0.073 wt% O,
  ball-milled powder 0.19 wt%, and the milled powders 5-10 times the gas-atomized reference
  ([10.3390/ma17143396](https://doi.org/10.3390/ma17143396)). The paper gives no ppm value for the UA powder itself.
  AMAZEMET's CuSn8 study held the chamber at about 50 ppm O₂ and reports no powder oxygen
  ([10.3390/ma19132803](https://doi.org/10.3390/ma19132803)).
- **What to do.** Send the planned powder and rod-offcut samples for inert-gas-fusion O and combustion C, as the run
  plan already says. Set an acceptance limit before the first DED trial. For DED feed a few hundred ppm is a common
  working target (estimate). Carbon matters too, because the crucible, the plate and the sealing rod are all carbon.

## 3. Size: the DED window against the LPBF window

Each distribution below is modeled as a split lognormal through its reported D10, D50 and D90 by volume, using the
same interpolation as the desktop LPBF's `atomizer_powder.py`. The tails are the least certain part.

| Powder | D10 / D50 / D90 (µm) | In 45-150 µm (DED) | In 15-63 µm (LPBF) | DED / LPBF |
|---|---|---|---|---|
| **Lab C63000 lot `k7m2q9`**, 40 kHz, SEM, 5,937 particles, share of the < 250 µm powder ([summary](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/80f3fa5/atomizer-runs/2026-10-27-nab-k7m2q9/psd/results/summary.md)) | 45.8 / 103.7 / 208.5 | **69 %** | **23 %** | **3.0×** |
| Fraunhofer IPK ultrasonic-atomized NAB, induction at 1,300 °C, 40 kHz, share of the < 200 µm powder; area-equivalent sizes, taken as volume-weighted ([Uhlmann 2024](https://doi.org/10.3390/ma17143396)) | 48 / 98 / 174 | 79 % | 23 % | 3.5× |
| Gas-atomized CuAl9.5Fe (Oerlikon Metco 51NS), sold as a DED/spray cut (same paper) | 64 / 95 / 135 | 94 % | 9 % | 10× |

- **Grams per run.** On Oct 27 the lab charged 1,079.9 g, and about 91.2 % of it came out as powder under 250 µm
  (an estimate from a pooled sieving, at most 94 %). That gives **632 g in the DED window and 208 g in the LPBF window
  per kg charged**. At the Nov 10 run's estimated 75 %, it is 519 g and 171 g (model, from
  [runs.csv](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)).
- **Measured check.** The pooled Oct 27 and Oct 28 sieving gave 187.973 g under 63 µm and 827.063 g at 64-250 µm.
  The fines are **18.5 % of the < 250 µm powder, against 22.8 % predicted from the SEM size distribution**, so the
  model, if anything, overstates the LPBF yield. As a share of everything charged on both days, under 63 µm was
  9.7 %, because Oct 28 failed (provenance).
- **Why it lands there.** Lang's capillary-wave relation (d₅₀ = 0.34 λ, [Lang 1962](https://doi.org/10.1121/1.1909020))
  gives a number-median droplet of 46 µm for a Cu-alloy melt at 40 kHz (σ ≈ 1.2-1.3 N/m, ρ ≈ 7,500-7,900 kg/m³,
  estimates). The lab measured **46.9 µm number-weighted**. The volume median is about 2.2 times larger because the
  spread is wide. The size is hard to change: the lab's generator runs at 40 kHz only, and the carbon-fiber plates
  used for copper work only with the amplifying booster, while the finest powder comes from the reducing one
  (desktop-lpbf `200w-induction/README.md`; run plan). LPBF wants 15-63 µm, so it gets the fine tail of the
  distribution, while DED gets its bulk.
- **Shape and flow help DED as well.** The lab's particles have a median form factor of 0.987. IPK's UA powder
  flowed faster than the gas-atomized reference (Carney 8.62 against 10.55 s per 150 g; angle of repose 13.7° against
  20.1°; Hausner ratio 1.05), which matters for steady feed at 1-2 g/min.

## 4. Published rePOWDER copper-alloy results

| Work | What was done | Result |
|---|---|---|
| Müller et al. 2023, IOP Conf. Ser. ([10.1088/1757-899X/1296/1/012036](https://doi.org/10.1088/1757-899X/1296/1/012036)) | Propeller NAB chips, induction re-melting plus ultrasonic atomization on a rePOWDER, then laser powder DED | "Excellent sphericity". More fine and coarse particles than gas-atomized powder. Competitive density, and higher YS and UTS than cast |
| Uhlmann et al. 2024, *Materials* ([10.3390/ma17143396](https://doi.org/10.3390/ma17143396)) | Same chips, 1,300 °C, 1.5 bar feed, 40 kHz carbon-fiber sonotrode, Ar 5.0, compared with milling routes | Sizes and flow as in Section 3. Lowest O of the recycled routes. No DED in this paper |
| DED of NAB chip powder: Fraunhofer IPK's euspen 2025 abstract, and a related *Addit. Manuf.* 2025 paper ([10.1016/j.addma.2025.104804](https://doi.org/10.1016/j.addma.2025.104804)) | Laser powder DED | Over 99.8 % dense, about 260 HV1, YS about 650 MPa, UTS about 850 MPa, 9 % elongation; Z-direction UTS 775 MPa, YS 455 MPa, 12.6 % elongation (PR 245 survey, Section 3) |
| AMAZEMET CuSn8 study, *Materials* 2026 ([10.3390/ma19132803](https://doi.org/10.3390/ma19132803)) | About 500 g charges, about 1,300 °C, 40 kHz, five Si-based plate coatings | 80-90 wt% of the charge as powder. Uses 45-150 µm as the DED-relevant "in-spec" window. No size numbers or oxygen in the text |
| The lab, Oct 27 to Nov 13 ([runs.csv](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv)) | Five C63000 runs at 1,300 °C, 0.82-1.08 kg charges | **One run was good and weighed** (Oct 27, about 91 %), and one was good by eye (Nov 10, about 75 %). Oct 28 failed (the plate never started atomizing). Nov 5 was cut short when the generator tripped. Nov 13 made shot instead of powder and damaged the collection cup. No run since Nov 13 |

**Risk to plan around.** The machine's temperature is fine for NAB, but the process isn't yet repeatable: only two of
five bronze runs made powder through a whole pour. Until the collection cup is replaced and a run succeeds again,
the DED fast track should not depend on lab-made powder. Buy one gas-atomized CuNi or NAB lot for parameter
development.

## 5. How much powder a build uses

These are the shared as-deposited geometries, before machining, as estimates. Densities are 8.94 g/cm³ for C71500
and C70600 ([Aviva C71500](https://avivametals.com/products/c71500-copper-nickel-70-30),
[C70600](https://www.avivametals.com/products/c70600-copper-nickel-90-10)) and 7.64 g/cm³ for C95800
([Concast](https://www.concast.com/c95800.php)). Powder fed = deposited / catchment efficiency (CE). On top of that
come a 2 min purge at 2 g/min (4 g) for each start or composition change, and 30 g of heel for each hopper used.
Both are estimates, because no vendor publishes a minimum charge (PR 245 survey, Section 9). Rows are CuNi, with NAB
in brackets.

| Build | Deposited (g) | Fed at 30 % CE | at 50 % | at 70 % | Purge + heel (g) | Overspray reusable |
|---|---|---|---|---|---|---|
| Test wall 60 × 10 × 30 mm (18.0 cm³) | **161** (138) | **536** (458) | **322** (275) | **230** (196) | 4 + 30 | 40-70 % of it, after sieving: 150-263 / 64-113 / 28-48 g |
| Density cube, 12 mm as deposited (1.73 cm³) | 15 (13) | 51 (44) | 31 (26) | 22 (19) | 4 + 30 | 3-25 g |
| Graded wall 60 × 10 × 40 mm, 10 steps of 2.4 cm³ | 215 (183) | 715 (611) | 429 (367) | 307 (262) | 40 + 60 (2 hoppers) | **none**: mixed compositions |
| 20-pad library, 15 × 15 × 8 mm pads (36 cm³) | 322 (275) | 1,073 (917) | 644 (550) | 460 (393) | 80 + 120 (4 hoppers) | **none** |

- **Atomizer charge behind each build** (at 50 % CE, the Oct 27 yield and the DED window):
  - test wall: 0.56 kg of charge (356 g on hand);
  - cube: 0.10 kg;
  - graded wall: 0.84 kg split over two master lots;
  - 20-pad library: 1.34 kg split over four master lots, or 42 g of powder per composition.

  So a 0.5 kg lot does not cover a test wall at 50 % CE. Charge about 1 kg, as the lab did with C63000.
- **Heel.** It's the same alloy and goes back in the jar, but it is tied up during a build, and it is what limits how
  many compositions a small lot can serve.

## 6. Reuse and waste

- **Single-composition overspray** (test walls, cubes) is reusable after a 150 µm and 45 µm sieve, an O check, and a
  look under SEM for satellites and spatter. The recovered share is an estimate of 40-70 %: the rest stays in the
  chamber and filters, falls in the sieve cuts, or is oxidized. Reusing DED powder has been studied for other alloys
  ([Terrassa et al. 2018, "Reuse of powder feedstock for directed energy deposition", Powder Technol. 338,
  819](https://doi.org/10.1016/j.powtec.2018.07.065)), but no copper-alloy reuse data was found. Overspray is
  recovered best in an enclosed chamber and worst in an open cell with local shielding (estimate).
- **Mixed overspray** from a gradient or library can't go back in a hopper. It could become an atomizer charge again,
  once XRF shows its average composition. For the naval alloys that composition stays inside the design box, so the
  atomizer can turn library waste into one new composition. This is untested, and the oxides would form dross
  (estimate).
- **Rule.** One sieved and O-checked reuse per lot, logged with the lot code (estimate; set a limit once oxygen data
  exist).

## 7. Wire

- **Mass.** Laser-wire DED melts essentially all the wire. Arc processes lose a few percent to spatter. So a test wall
  takes **166-174 g of ERCuNi** (143-150 g of ERCuNiAl) and a cube 18-21 g, at 0.95-1.00 deposition efficiency plus
  5 g per start (estimates). Nothing else is wasted except the cut-off tip.
- **Compositions.** One wire is one composition: ERCuNi for C71500, ERCuNiAl for NAB, ERCu for copper, and ERCuSi-A
  as a cheap practice wire. Two wires blended in one pool give only the line between them. Wire is the route for
  fixed-chemistry demonstrators and process development, not for libraries (PR 245 survey, bottom line 3).
- **Price.** These are public list prices for 0.035 in. MIG wire, read 2026-12-16 from the stores' own listings. Each
  is in the CSV with its URL.

  | Wire | 2 lb (0.91 kg) spool | 10 lb (4.5 kg) spool | Listings |
  |---|---|---|---|
  | ERCuSi-A (silicon bronze) | $56-82/kg | $39-74/kg | Washington Alloy and Harris at [Cyberweld](https://store.cyberweld.com/products/washington-alloy-silicon-bronze-030-mig-welding-wire-10-tcu-sb-05); Crown Alloys at [Baker's Gas](https://bakersgas.com/products/crownalloyssil-bronze-035x8migweldingwire10lbspool-cssib-2f) |
  | ERCu (deoxidized copper) | $87/kg | $79/kg | Crown Alloys at [Baker's Gas](https://bakersgas.com/products/crownalloysdeo-copper-035x8migweldingwire10lbspool-csdeo-2f) |
  | ERCuNi, ERCuNiAl | not stocked by either store | | estimate $80-200/kg; specialty wires, so price them by hand |

  A test wall takes about 0.17 kg, so wire costs **$6-14 a wall** in ERCuSi-A or ERCu (model). The smallest spool
  holds about five walls. This round's web-search budget ran out before a CuNi or NAB wire listing turned up.

## 8. LPBF for comparison

- **Bed fill.** The desktop LPBF fast track (PR 294, `desktop-lpbf/fast-track/README.md`) uses about 30 g of
  AlSi10Mg for a 10 mm build on its 40 mm plate, at a 1.8× dose, and 15 g per load in its 25 mm sleeve. Scaled by
  density (8.94 against 2.67 g/cm³), a Cu alloy takes **about 100 g a build, or 50 g in the sleeve** (model; whether
  200-300 W can melt Cu-Ni is a separate question).
- **Utilization.** A near-net 10 mm cube is 8.9 g, about 9 % of the bed. The unfused 91 g is single-alloy, and an
  estimated 80-95 % of it is reusable after sieving.
- **Per composition.** Each composition needs its own lot in the 15-63 µm window, which takes about 21 % of the
  charge (Section 3). A 20-composition LPBF library needs 20 bed fills: about 2.0 kg of LPBF-cut powder on the 40 mm
  bed, or 1.0 kg in the 25 mm sleeve. That is **about 10 or 5 kg of atomizer charge (five to ten runs)**. DED needs
  about 1.3 kg in four master lots. LPBF can't print the 60 mm test wall
  at all, because its build area is 30 mm. An outside LPBF such as Utah's Aconity MIDI needs about 1 kg a fill, or
  0.25-1 kg a fill at a service bureau with a reduced build volume (PR 294 README, row H of its options table).

## 9. Gaps and next measurements

1. O, C and N of lot `k7m2q9` and the rod offcut, plus ICP chemistry for Al, Ni, Fe, Mn, Si, W and B: the plate's W
   coating and the BN can transfer.
2. A sieve analysis of the 64-250 µm jar at 45, 106 and 150 µm, to turn the modeled 632 g per kg into a measured
   number.
3. A C70600 trial at 1,300 °C. It is the one composition that decides whether the Cu-10Ni corner can be made in the
   lab.
4. AMAZEMET's price and lead time for the 1,600 °C module (not public), against buying C71500 and Ni-rich powders.
5. Live prices for ERCuNi and ERCuNiAl wire, and for one gas-atomized C71500 and NAB powder lot in 45-150 µm.
