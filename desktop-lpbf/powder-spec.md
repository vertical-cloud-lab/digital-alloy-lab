# Powder specification: the 20–63 µm cut and what qualification asks of it (decisions.md item 18)

Sterling picked the 20–63 µm cut on 2026-12-09 and asked: *"Industrially, e.g., for NASA or defense applications, do
people do a lower threshold sieve? If so, i.e., if this is important for qualification, add that in."* This file answers
that question, writes the specification our powder would be made to, says how our atomizer's powder gets its lower cut,
and re-runs the spreading numbers on 20–63 µm. Nothing in it has been tested: no lot of our aluminum powder has been
measured yet. The sources were read on 2026-12-09; most SAE and ASTM bodies are paywalled, and section 6 lists what could
not be read.

## The answer

**Yes, the lower size limit is part of qualification, but as a limit written into the powder specification and checked
on every lot, not as a sieve that every maker runs.**

- **NASA.** NASA-STD-6030 (Table 9 d), and MSFC-SPEC-3717 before it, require the feedstock specification behind every
  qualified process to give *"explicit limits in weight percent on the quantity of coarse and fine particles outside the
  PSD range"*, the method of powder manufacture, and a certificate for every lot. Once the process is qualified, that
  specification is frozen: *"changes are prohibited without formal reevaluation and approval"*.
- **ESA, the FAA and the defense-funded guidance** require PSD limits ("including size limits", FAA AC 33.15-3) in the
  procurement specification and results for each lot, without giving numbers. The AFRL-funded America Makes OQ guidance
  works through SAE AMS7002 and AMS7003.
- **SAE AMS7018, the aerospace specification for AlSi10Mg powder, names our cut.** Its Class A is *"20-63 μm, maximum
  oxygen concentration of 0.10% (1,000 ppm)"*. Its classes with a 10 or 15 µm floor allow 0.15 % oxygen.
- **How makers remove fines.** NASA Glenn calls removing fines at 635 mesh (20 µm) by sieving *"borderline impossible"*
  and points to air classification; AP&C says a correct sieving process controls both cuts. Dry sieve analysis (ASTM
  B214) stops at 45 µm, so everyone checks the lower limit by laser diffraction (ASTM B822).
- **Every current LPBF grade found has a lower bound** (aluminum: 15, 20 or 25 µm), but few makers give a testable
  fines limit. Carpenter's AMS7018 grade does: *"Max 10 vol% < 20 µm"* by B822, next to *"Max 10 wt% > 63 µm"* by B214.

**For our atomizer, the 20 µm limit is a test, not a separation step.** The AMAZEMET rePOWDER atomizes ultrasonically,
which gives a narrow, coarse distribution. In the lab's one measured PSD (the NAB lot of PR 226), 0.05 % of the mass
that passes 63 µm is under 20 µm, and aluminum should come out about 1.26 × coarser
([PR 175](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/175), `docs/sieve-order.md`). Most of an aluminum
run is above 63 µm, so the top cut sets the yield and the bottom cut costs almost nothing. What "adding that in" means
here:

1. **A written specification with limits at both ends** (section 3): ≤ 5 wt% over 63 µm by sieve, ≤ 5 vol% under 20 µm
   by laser diffraction, D10, D50 and D90 reported, oxygen ≤ 0.10 %.
2. **A laser-diffraction PSD and an oxygen result on every lot**, kept in the lot record with the lot's history.
3. **The cut method named in the specification**: sieved at 63 µm in argon; a lot that fails the fines limit is cut on a
   20 µm sonic sifter in the powder station's glovebox or sent out to be classified, and the record says which.
4. **Reuse rules**: reused powder re-sieved at 63 µm after every build and retested against the whole specification,
   the fines limit included; out-of-specification powder is scrapped, never topped up with fresh powder.
5. **Bought powder** is bought as a 20–63 µm grade with an explicit fines limit (AMS7018 Class A or a maker's
   equivalent). Standard gas-atomized grades carry about 10 % of their mass under 17–27 µm, so for them the 20 µm limit
   is a real cut.

The spreading numbers change little (section 5): the cut removes 4.7 % of the mass but 22 % of the particles of the
assumed distribution, the most cohesive ones, and D10 moves from 22.7 to 24.4 µm. The DEM already ran on a 20 µm cut.

## 1. What the standards require

"(a)" sets a PSD or a lower cut; "(b)" requires the buyer or user to specify and control PSD without giving numbers.

| Document | Read | What it says about PSD and fines | Link |
|---|---|---|---|
| NASA-STD-6030 (2021), AM requirements for spaceflight | full text | (b). Table 9: (b) *"Specifying unambiguously the method of powder manufacture"*; (d) PSD requirements, sampling and method, *"including explicit limits in weight percent on the quantity of coarse and fine particles outside the PSD range"*; (g) no post-production additions to control PSD or chemistry; (j) flow and spreading behavior with a method; (k) a CoC per heat and lot with dates and places of production. AMR-39 (reuse): reused powder meets the original specification, is sieved at the coarse limit after every cycle, and is never brought back into specification by adding virgin powder | [PDF](https://standards.nasa.gov/sites/default/files/standards/NASA/Baseline/0/2021-04-21_nasa-std-6030-approveddocx.pdf) |
| MSFC-SPEC-3717 (2017), LPBF process control | full text | (b). The same Table 9 (d) wording. Appendix A: coarse particles are controlled by sieving; fines *"also require control"*, and below 45 µm PSD needs *"light scattering, sedimentation, or image analysis"*. Suggested reuse limit for Al: 500 machine hours, 30 days or 10 builds | [PDF](https://www.nasa.gov/sites/default/files/atoms/files/msfcspec3717baseline.pdf) |
| NASA-STD-6033 (2021, revalidated 2026), equipment and facility control | full text | No PSD content. Lot traceability through the part's life; lot labels on every container; *"Only one feedstock lot is allowed in AM machines with a build volume capacity less than or equal to 0.05 m3"* (ours is far smaller) | [PDF](https://standards.nasa.gov/system/files/tmp/2026-01-071%20NASA-STD-6033%20-%20Final%20revalidated.pdf) |
| ECSS-Q-ST-70-80C (2021), ESA metallic PBF | full text | (b). PSD, densities, flow and chemistry with light elements tested; limits in the procurement specification; measured values on the CoC; no lot blending for class 1.1–2 parts | [PDF](https://ecss.nl/wp-content/uploads/2021/08/ECSS-Q-ST-70-80C(30July2021).pdf) |
| FAA AC 33.15-3 (2023), PBF for engine parts | full text | (b), advisory. *"particle size distribution (including size limits)"* in the feedstock specification with acceptance tests; the production method named; reuse limited by cycles, hours or oxygen | [PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.15-3.pdf) |
| America Makes / NIAR OQ guidance (2024, AFRL-2025-1254) | full text | (b), defense-funded. The powder specification covers PSD and lot definitions (per AMS7002); AMS7003 requires a powder-management control document with a sieving instruction and reuse counting; lists the Al powder specifications AMS7018, 7020, 7033, 7054, 7070 | [PDF](https://www.wichita.edu/industry_and_defense/NIAR/Documents/Operational_Qualification_Guidance_Document_AFRL-2025-1254.pdf) |
| SAE AMS7002 / 7002A, powder production for aerospace | abstract; NASA's comparison slides | Production of aerospace-quality powder, any method; PSD *"requested, not stated"*, sampling to ASTM B215 (NASA's reading); blending heats into lots fully addressed | [SAE](https://saemobilus.sae.org/standards/ams7002a-process-requirements-production-metal-powder-feedstock-use-additive-manufacturing-aerospace-parts) |
| SAE AMS7025 (2021), size classifications | scope and abstract | (a), but its class table is not public. Classes are named *"undersize limit - oversize limit"* and used in purchasing | [SAE](https://saemobilus.sae.org/content/AMS7025) |
| SAE AMS7018 (2020), AlSi10Mg powder | abstract | (a). Class A 20–63 µm, O ≤ 0.10 %; Class B 15–53 µm, O ≤ 0.15 %; Class C 10–90 µm, O ≤ 0.15 %; Class D 20–90 µm, O ≤ 0.10 %. How a class is toleranced, and by which method, is in the paywalled body | [Standard Norge](https://online.standard.no/nb/sae-ams7018-2) |
| ISO/ASTM 52907, 52928; ASTM F3049 | previews, contents | Methods, not limits: sieving (ISO 4497 / B214), laser diffraction (ISO 13320 / B822), image analysis (ISO 13322); used-powder life cycle | [52907 preview](https://normy.normoff.gov.sk/norma/130840/nahlad/) |
| ASTM F3318, F3001, F3055 (finished parts) | scope pages | Feedstock chemistry; no sign of a PSD requirement (not verified) | – |

The sources disagree on one point only: whether production sieving can make a 20 µm cut (AP&C says yes; NASA Glenn and
the classifier makers say air classification is the practical way). None disputes that air classification can.

## 2. What qualified aluminum powders are sold as

| Maker, grade | Size as stated | Fines stated as | Method |
|---|---|---|---|
| Carpenter PowderRange AlSi10Mg F (cites AMS7018) | "Max 10 wt% > 63 µm"; "Max 10 vol% < 20 µm"; D10/D50/D90 reported | a vol% cap (D10 ≥ 20 µm) | B214 top, B822 bottom |
| Höganäs forAM AlSi10Mg 20-63 GA | "20-63 µm (max 5% over and under size)" | a % cap each side | sieve (B214, ISO 4497) |
| ECKART aluminum, 20-63 µm cut | D10 23–30, D50 36–46, D90 57–65 µm | a D10 window | B822 |
| Valimet AM grades | standard grade D10 17 µm; coarse "C" grade "-63/+20µm", D10 26 µm | nominal D-values | Microtrac |
| Nikon SLM Solutions AlSi10Mg | "20-63 µm" | a label | not stated |
| EOS Aluminium AlSi10Mg | "25 - 70 µm" generic | a label | not stated |
| GKN aluminum alloys | "15-63" (D10 20 µm); "Coarser powder (20-63) with less fines" | nominal D-values | not stated |

Links and the titanium and nickel grades are in the research notes behind this file; the pattern holds across alloys:
every grade has a lower bound, labels are nominal, and only a few makers (Carpenter, Höganäs, Tekna) state a testable
limit. Coarser, low-fines grades are sold for better flow and faster printing.

## 3. Our specification (draft, for each alloy the lab atomizes)

Written in the form NASA-STD-6030 Table 9 asks for. It is a draft until the first lots are measured; the limits marked
"to set" wait for them.

| Property | Requirement | Method | Tested |
|---|---|---|---|
| Size, top | ≤ 5 wt% over 63 µm | dry sieve, ASTM B214, 63 µm (No. 230) | every lot |
| Size, bottom | ≤ 5 vol% under 20 µm (D10 > 20 µm) | laser diffraction, ASTM B822 / ISO 13320, dry dispersion | every lot |
| Size, report | D10, D50, D90 and span | laser diffraction, as above | every lot |
| Oxygen | ≤ 0.10 wt% (AMS7018 Class A's limit, used for every alloy) | inert gas fusion, at an outside lab; the method agreed with that lab | every lot |
| Hydrogen, nitrogen | report; a hydrogen limit to set after the first lots | inert gas fusion | every lot |
| Chemistry | the alloy's own ranges (AlSi10Mg: AMS7018 and ASTM F3318; our alloys: their design ranges) | ICP-OES on a dissolved sample (ASTM E3061 is the Al atomic-emission method) | every lot |
| Flow | Hall (ASTM B213) or Carney (B964), reported | at an outside lab | first lot of each alloy, and after any parameter change |
| Spreading | coverage and holes ≥ D50 at the recipe gap | the printer's own spreading test ([`powder-spreading.md`](powder-spreading.md) §5) | first lot of each alloy |
| Densities | apparent (B212) and tap (B527), reported | outside lab | first lot of each alloy |
| Shape | SEM: spherical, satellites noted | SEM, qualitative | first lot of each alloy |
| Moisture | report; a limit to set after the first lots | Karl Fischer or TGA | first lots; then when reused powder is dried |
| Manufacture | ultrasonic atomization (AMAZEMET rePOWDER) in argon, the run's parameters in its log; scalped at 250 µm and sieved at 63 µm in argon; fines removed on a 20 µm sonic sifter only if a lot fails, and the record says so | – | every lot |
| Heats and lots | one atomizer run is a heat. A lot is one heat, or heats of one alloy and one parameter set blended once in the station before testing. A tested lot is never blended again or added to (6030 Table 9 g) | the lot record | every lot |
| Storage | sealed in argon, labeled with the lot (alloy, lot, date); reservoirs carry it on their NFC tag | – | always |
| One lot per build | one lot in the machine at a time (6033 EFCR-6) | the dock reads the tag | every build |

**Reuse.** The overflow and the bed are re-sieved at 63 µm after every build and go back only into their own lot, which
counts its reuses (`-R1`, `-R2`, …). Start from MSFC's suggestion for aluminum: retire a lot after 10 builds or 30 days,
whichever comes first, and retest PSD (the < 20 µm cap included) and oxygen at that limit. Powder out of specification is
scrapped. It is never brought back by adding virgin powder.

**Sampling.** ASTM B215 (splitting). Our lots are small: one run of 172 g of aluminum gives about 29 g in the cut
(byu-vcl's mass sums), so the per-lot tests are the ones that use little powder. PSD and oxygen take about 3 g; flow and
densities take about 50 g each, which is why they are tested on the first lot of each alloy rather than on every lot.

**The lot record** holds, for each lot: alloy; heat ids (atomizer run ids) and their dates and place; the atomizer
parameters; masses of every sieve fraction; blend record; the PSD, oxygen, hydrogen, nitrogen and chemistry results with
the lab and method; flow, density and SEM where tested; moisture and drying; reuse count, builds and hours; each
reservoir filled from it (id, tare, net mass); and disposal. The robot station writes most of this itself
([`modules.md`](modules.md) §3.1).

**If the powder ever feeds a NASA-qualified process**, the producer (the lab) also needs a quality system to AS9100 *"or
an equivalent approved by the CEO"* (6030 Table 9 a), and the qualified process freezes this specification. Neither is
planned.

**Cost, to the nearest $500.** Buying AMS7018 and AMS7025 to read the class tolerances: under $500. A per-lot PSD at
an outside lab: about $1,000 a year at one lot a month (Utah's particle lab lists a dry PSD at $9.10 a sample plus $64.40
a job, PR 175). The per-lot oxygen analysis comes on top and was not priced. A 20 µm sonic sifter, bought only if a lot fails: about
$9,000 (GilSonic GA-8, PR 175). None of these is in [`bom.csv`](bom.csv), since they are the lab's, not the printer's.

## 4. How our atomizer's powder gets its lower cut

1. **The atomizer makes few fines.** Ultrasonic atomization papers report D10 of 36–45 µm for aluminum alloys, and the
   lab's NAB lot had 0.05 % of its under-63 µm mass below 20 µm (2.4 % by number). Commercial AlSi10Mg that prints well
   has about 10 % of its mass below 18–27 µm. So a lot of ours should pass the 5 vol% cap with a wide margin.
2. **The top cut sets the yield.** If aluminum is the NAB distribution scaled by 1.26, about 17 % of a run passes 63 µm
   (PR 175). The rest goes back into the atomizer's charge. The number of runs per build is check 4 of the station.
3. **Every lot is measured, and only a failing lot is cut.** The station sieves at 63 µm under argon; a sample of the
   lot goes out for laser diffraction and oxygen. A lot over 5 vol% under 20 µm is cut on the 20 µm sonic sifter in the
   box (10 g at a time below 38 µm, PR 175) or sent out to be classified, and the cut goes into the record as part of the
   method of manufacture. If several lots fail, the sifter becomes a standing station part.
4. **A woven 20 µm sieve shaken by hand is not the method**: it blinds, and DIN 66165 allows only about 10 g on a 20–25 µm
   sieve per pass. Water is ruled out (it oxidizes aluminum and makes hydrogen).

## 5. The spreading numbers on 20–63 µm

`analysis/powder/powder_theory.py` now reads the cut from `POWDER_CUT` (default `20,63`). The 20–63 µm results are in
[`theory.md`](analysis/out/powder/theory.md), and the old 15–63 µm ones are kept as
[`theory-15-63.md`](analysis/out/powder/theory-15-63.md). The PSD is still the assumed log-normal (D50 36 µm, σ_ln 0.36),
only cut differently.

| | 15–63 µm | 20–63 µm |
|---|---|---|
| D10 / D50 / D90 (µm) | 22.7 / 35.2 / 52.0 | 24.4 / 35.9 / 52.4 |
| Under 20 µm: mass, particles | 4.7 %, 22 % | 0, 0 |
| Mass with Bo > 100 at rms 3 nm | 0.35 | 0.32 |
| Too coarse to pass a 60 µm gap over a part (Rz 10 µm) | 12.9 % | 13.6 % |
| Same, 50 µm gap | 34.8 % | 36.6 % |
| Too coarse at 75 µm and more | 0 | 0 |
| A full water meniscus between two D50 spheres | 4.0 µN | 4.1 µN |

**The DEM stands as it is.** `dem_spread.py` already dropped everything under 20 µm ("The DEM keeps 20-63 um"), so its
eleven cases were 20–63 µm runs. Its tables quote gap/D90 against 57 µm; against the cut's 52.4 µm the ratios are 9 %
higher. The settings in [`powder-spreading.md`](powder-spreading.md) do not change. What the cut changes is the number of
particles under 20 µm, which the bulk numbers above hide: one particle in five of the 15–63 µm powder was under 20 µm,
and those carry the largest Bond numbers (Bo 345 at 20 µm against 65 at D50, rms 3 nm).

## 6. What could not be checked

- **Paywalled:** the bodies of SAE AMS7002, 7003, 7018 and 7025 (how a class is toleranced, which PSD method AMS7018
  names, which classes AMS7025 lists) and of ASTM F3049, B214, B822, F3318, F3001 and F3055. Buying AMS7018 and AMS7025
  would settle the first two; the 5 % caps above may then move to match AMS7018.
- **Our aluminum's PSD.** The 0.05 % fines figure is the NAB lot's, scaled; no aluminum lot has been measured.
- **Oxygen, flow and SEM prices** for the per-lot tests were not looked up.
- **A 20 µm production sieving figure:** no sieve maker's number for the finest working mesh was found, so whether the
  sonic sifter keeps up with a whole lot is a check on the first failing lot.
