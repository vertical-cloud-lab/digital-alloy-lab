# Three candidate anchor parts: medical instruments, dental and other devices

Issue 580. Three parts from [`catalog.md`](catalog.md) for the later market, letter-of-intent (LOI) and
digital-twin campaign work. Each section gives the part and its role, its customers with rough annual volume and
price, the qualification route today, what a new alloy or faster qualification would change, how it fits the lab
(FT-1, the atomizer, and the aluminum, steel, nickel and titanium work), a first twin-campaign sketch, whom to ask
for a letter of intent, and the risks. Part names link to their reconstructions.

Conventions:

- **[S]** marks a sourced fact (DOI or URL given). **[E]** marks our estimate, with its arithmetic.
- **[V]** marks a threshold from a paywalled standard that we have not read in full (quoted from memory and
  secondary descriptions); confirm it against the standard before it is quoted outside the lab.
- Public sources only. Company names appear; no staff names, partner terms, quotes or license prices.

Plate fit uses FT-1's build plates: T3 108 x 47 mm usable, 11 mm tall; D40 35.8 mm circle, 15 mm tall; D25 20.8 mm
circle, 15 mm tall. Walls under 0.40 mm are near FT-1's resolution, under 0.20 mm below it.

---

## Summary table (detail follows)

| | 1. CoCr and Ti dental frameworks | 2. Steel surgical-instrument parts | 3. Porous Ti veterinary TTA cages |
|---|---|---|---|
| Part | Copings, bridge frameworks, RPD frameworks | Jaws, tips, pliers, drills, trial and broach parts | Porous wedge cage that holds the advanced tibial tuberosity |
| Alloy today | Co-Cr-Mo-W (Co about 60 wt%), some Ti-6Al-4V | 17-4PH, 316L, (420, 440C wanted) | CP titanium (TTA RAPID), "titanium" (Fusion) |
| US regulatory route | Alloy: class II, 510(k)-exempt with limits; EU: MDR Annex I 10.4 cobalt justification | Mostly class I, 510(k)-exempt; ISO 10993 + reprocessing validation | No FDA premarket review of animal devices |
| Volume (US, per year) | Millions of units [E] | Millions of instruments [E], few printed | Tens of thousands of TTA [E] |
| Why a new alloy matters | Replace cobalt (EU CMR 1B), Ni- and Be-free, lower cost | Printable hard stainless (420, 440C class) | Faster route to market, stiffness-matched or stronger Ti |
| Fit on FT-1 | Whole parts fit T3; copings and 3-unit bridges fit D40 | Tips, jaws fit D25; pliers, drills need T3; stems and shells are sections | Whole cages fit D40 (small sizes D25) |
| Atomizer difficulty | Medium (high melting point, W and Mo) | Low (steel) to medium (high-C martensitic) | High (reactive Ti, oxygen) |
| Biggest risk | Incumbent alloys already exempt and cheap | Instruments are cheap and machined; AM must beat milling | Small market; Ti oxygen control; dogs are not people |

---

## Anchor 1. Laser-melted CoCr (and Ti) dental frameworks

### The part and its role

A dental framework is the metal substructure of a restoration. Three families are in the catalog:

- **Single-crown copings**, about 0.5 mm wall, carry veneering porcelain:
  [eos-cocr-sp2-dmls-molar-coping](eos-cocr-sp2-dmls-molar-coping/) (CoCr SP2 on an EOSINT M270) and
  [bego-wirobond-cplus-slm-coping](bego-wirobond-cplus-slm-coping/) (Wirobond C+, Co 63.9, Cr 24.7, W 5.4, Mo 5, Si
  at most 1 wt%).
- **Bridge (fixed partial denture) frameworks**:
  [dentaurum-remanium-mlab-3-unit-fdp-framework](dentaurum-remanium-mlab-3-unit-fdp-framework/) (Co-Cr-W, 0.5 mm coping,
  7 mm^2 connector) and
  [bego-usa-wirobond-cplus-eosint-m270-dmls-three-unit-bridge](bego-usa-wirobond-cplus-eosint-m270-dmls-three-unit-bridge/)
  (production restorations, 48 h turnaround, up to 450 units a day claimed on one system).
- **Removable partial denture (RPD) frameworks and attachment parts**:
  [eos-ti64-mandibular-lingual-bar-rpd-framework](eos-ti64-mandibular-lingual-bar-rpd-framework/) (Ti-6Al-4V ELI,
  lingual bar, clasps, rests, retention grids), and the hybrid
  [trumpf-hybrid-cocr-telescopic-crowns](trumpf-hybrid-cocr-telescopic-crowns/) (printed, then fitted surfaces
  re-milled). Related rows: [3dsystems-cocr-rpd-clasp-fatigue-specimen](3dsystems-cocr-rpd-clasp-fatigue-specimen/)
  (clasp fatigue data, 1.25 mm half-round section) and
  [dentaurum-remanium-slm-endodontic-post](dentaurum-remanium-slm-endodontic-post/).

Printed CoCr is already routine: BEGO USA runs it in production, and the fit studies in the catalog report
marginal gaps of about 59 to 110 um for printed copings, comparable to cast (about 105 to 133 um) in the same
studies (see each row's `qual_data`).

### Customers, volume, price

- **Makers**: dental laboratories (commercial, in-house at dental groups), and powder and machine vendors (EOS,
  3D Systems, TRUMPF, Concept Laser, BEGO, Dentaurum). Buyers of the restoration: dentists, then patients.
- **US labs**: IBISWorld counts about 4,400 dental laboratories in the US (4,375 in 2026) with industry revenue near
  $7.6 billion in 2026 [S] https://www.ibisworld.com/industry-statistics/number-of-businesses/dental-laboratories-united-states/
  and https://www.ibisworld.com/united-states/industry/dental-laboratories-in-the-us/4087/. That revenue covers
  all custom products (dentures, ceramic and zirconia crowns, aligners), not only metal.
- **Global market headlines (aggregator reports, wide scatter, treat as rough)**: dental metal and metal alloys
  materials about $2.5 billion in 2024 (Emergen Research,
  https://www.emergenresearch.com/index.php/industry-report/dental-metal-metal-alloys-materials-market); CoCr dental
  material about $207 million in 2024 (Bosson Research,
  https://www.marketresearch.com/Bosson-Research-v4252/Global-Cobalt-Chromium-CoCr-Dental-41616200). The
  order-of-magnitude gap shows that scope differs between reports.
- **Unit volume [E]**: We found no sourced US count of metal-based units. Two sourced anchors for scale: Sikka
  Software data from more than 12,500 US practices put single crowns at 13.0 per practice per month in 2016 (12.8 in
  2010) [S] https://www.dentistryiq.com/practice-management/industry/article/16366837/heres-the-average-number-of-single-crowns-dentists-are-placing-and-where-the-trend-is-headed,
  and the ADA Health Policy Institute counts 202,485 US dentists in 2024 [S]
  https://www.ada.org/resources/research/health-policy-institute/dentist-workforce (search summary). If a practice
  averages 1 to 1.5 dentists, that is about 21 to 32 million single crowns a year in all materials [E]; the metal
  (cast or printed, mostly porcelain-fused-to-metal) share is not sourced. Rough arithmetic from the lab side: if the
  US has about 4,400 labs and a typical lab running laser-melted CoCr produces 20 to 100 metal frameworks a day on 250
  days, then a few hundred printing labs make about 1 to 5 million frameworks a year. Verify with NADL or a vendor
  before use.
- **Material price [E]**: a single crown coping uses roughly 1 to 3 g of CoCr (0.5 mm shell, about 1 cm^2 area x 0.5
  mm x 8.3 g/cm^3 is 0.4 g before supports; a 3-unit bridge about 2 to 4 g). Powder is a few tens of dollars a
  kilogram, so metal cost per unit is cents to a dollar; value is in labor, machine time and qualification. A new
  alloy sells on process benefits and regulatory comfort, not on raw cost.

### Regulatory and qualification route today

- **US**: base-metal dental alloys are class II under 21 CFR 872.3710, with the FDA special-controls guidance "Dental
  Base Metal Alloys" (2004), and the section states they are **exempt from premarket notification (510(k)),
  subject to the 872.9 limitations** [S] https://www.law.cornell.edu/cfr/text/21/872.3710 and
  https://www.law.cornell.edu/cfr/text/21/872.9. Note the exemption is lost for a device with a different intended
  use or "different fundamental scientific technology". Whether a new composition counts as typical of the generic
  type is a judgment call for FDA; talk to FDA (a pre-submission or 513(g)) before assuming. The guidance is at
  https://fda.gov/media/71294/download. Some makers still file: BEGO cleared its palladium-containing CoCr laser-melting powder BegoPal+ through an
  abbreviated 510(k) (K123929, 2013; row
  [bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929](bego-begopal-plus-slm-pfm-crown-bridge-alloy-k123929/)).
- **EU**: MDR (EU) 2017/745 applies. Annex I section 10.4 says devices must be designed to reduce risk from
  substances that are carcinogenic, mutagenic or toxic to reproduction (CMR) category 1A or 1B; above 0.1 % by mass
  a specific justification is required (10.4.2: exposure analysis, analysis of alternatives, why alternatives
  are unsuitable for function, performance and benefit-risk) [S]
  https://www.vddi.de/en/newsroom/news/details/cobalt-in-dental-alloys. Cobalt metal is classified Carc. 1B,
  Muta. 2, Repr. 1B under the CLP delegated regulation (EU) 2020/217 (applying from 1 October 2021), per the French
  regulator's notice https://ansm.sante.fr/actualites/impression/3089. A review of CoCr dental alloys, release and
  the CMR framework: DOI 10.3390/cryst10121151.
- **Industry answer so far**: BEGO, Dentaurum, Dentsply Sirona, Kulzer and Institut Straumann issued a joint
  justification dated 8 June 2021 concluding cobalt can stay in dental alloys, citing ion release of 0.5 to 20
  ug/cm^2 over 7 days against the ISO 22674 limit of 200 ug/cm^2 and a worst-case exposure of 0.59 to 4.97
  ug/kg/day for a full-arch custom restoration (EFSA and BfR acceptable values quoted 10 and 1.6 ug/kg/day)
  [S] https://www.vddi.de/en/newsroom/news/details/cobalt-in-dental-alloys. This is an industry position, not a
  regulatory decision. The point for us: the MDR text requires an alternative-substance analysis, so a credible
  cobalt-free, Ni-free, Be-free alloy with equal strength and porcelain bond is exactly what that analysis asks
  about. Dental technicians' dust exposure is the stronger worry in the same documents.
- **Standards that decide pass or fail** [V; confirm numbers]:
  - ISO 22674 (current edition 2022), Type 5 (partial dentures with thin parts: clasps, thin copings): 0.2 %
    proof stress at least about 500 MPa, elongation at least about 2 %; also corrosion and ion release,
    and composition labeling. https://webstore.ansi.org/preview-pages/ISO/preview_ISO+22674-2022.pdf
  - ISO 9693 metal-ceramic bond (three-point-bend Schwickerath test, at least about 25 MPa) and thermal expansion
    match to porcelain.
  - ISO 10993-1 biological evaluation, ISO 10993-5 cytotoxicity, ISO 10993-10 sensitization, ISO 10271 or
    ISO 10993-15 corrosion and ion release.
- **Time and cost to qualify a new dental alloy [E]**: 12 to 24 months for the mechanical, bond and
  biocompatibility testing plus a regulator conversation; third-party ISO 10993 panels cost tens of thousands of
  dollars, ISO 22674 and 9693 testing a few thousand per alloy and condition. These are our order-of-magnitude
  numbers, not quoted prices.

### What a new alloy or faster qualification would change

1. **Cobalt-free (or low-cobalt) Type 5 alloy** removes the MDR 10.4 CMR justification from every EU dental lab
   and manufacturer. That is a direct sales argument, unlike a performance gain.
2. **Ni- and Be-free by design**: no sensitization warnings (nickel allergy is the usual reason to avoid NiCr).
3. **Ti-based or Fe-based frameworks**: Ti-6Al-4V ELI printed RPD frameworks show lower deviation (42 um) than
   CoCr (80 um) and casting (137 um) in the catalog's RPD row; lighter and no cobalt, but porcelain bonding to Ti
   is harder.
4. **A powder-plus-parameters bundle that is qualified to ISO 22674 Type 5 and 9693 once** and then reused by
   labs, instead of each lab re-validating.

### Fit with the lab

- **Plates**: a coping (about 10 mm) or 3-unit bridge (about 25 to 30 mm span) fits D25 or D40; a full-arch
  mandibular RPD (about 45 to 55 mm across [E], check the mesh) fits T3 on a diagonal or oriented along its 108
  mm length. A maxillary palatal plate probably exceeds T3's 47 mm width, so print a section. The 11 mm T3 height
  limits upright builds; frameworks print flat on supports.
- **Resolution**: 0.5 mm copings and 0.5 to 1.25 mm clasp sections are above the 0.40 mm line, so FT-1 can
  produce them. Clasps tapering below 0.4 mm and the 0.2 to 0.3 mm margin edge are at or below it; check the real
  margin thickness.
- **Atomizer**: Co-Cr-Mo-W melts near 1,400 C; refractory W and Mo raise the superheat needed and make
  composition control (W, Mo loss to oxide) the question. Cobalt dust handling needs care (same CMR class). A
  cobalt-free candidate removes that. Titanium is harder (oxygen pickup).
- **Builds on**: the steel and nickel alloy work (Co and Ni superalloy-like melt behavior, crack susceptibility
  of high-W alloys) and the titanium work for the RPD route.

### First twin-campaign sketch

- **Print on FT-1** (D40 plate, 15 mm): tensile bars sized for ISO 22674 (check the standard's bar dimensions fit),
  ISO 9693 bond strips with fired porcelain, 0.5 mm coping shells on a standard die (as in the catalog's fit
  studies), a clasp-arm dumbbell like the 3D Systems row, a lattice of walls at 0.2, 0.3, 0.4, 0.5 mm.
- **Measure**: Rp0.2, UTS, elongation; porcelain bond strength; coefficient of thermal expansion; hardness;
  ion release by ICP-MS (cobalt, nickel, chromium) after 7 days; marginal gap by micro-CT or silicone replica;
  clasp fatigue to 30,000 cycles (the catalog row treats 30,000 cycles as about 21 years of insertion).
- **Twin**: melt-pool and distortion model of a thin coping; predict marginal gap versus orientation and compare
  with micro-CT; predict clasp fatigue life from porosity and surface roughness.
- **Pass or fail**: ISO 22674 Type 5 numbers, ISO 9693 bond, ion release under the 200 ug/cm^2 limit, ISO 10993-5
  cytotoxicity; marginal gap under about 100 um (clinical rule of thumb [V]; the catalog papers quote 120 um as
  clinically acceptable).

### Who to approach for an LOI

- **Alloy and powder makers with cobalt-justification exposure**: BEGO, Dentaurum, Dentsply Sirona, Kulzer,
  Institut Straumann (the signatories above); EOS, 3D Systems, TRUMPF (machine makers with their own dental
  powders).
- **Dental laboratories**: large commercial labs such as Glidewell (US), and a trade body, the National
  Association of Dental Laboratories (NADL). Dental schools with prosthodontics and materials groups (the
  catalog's fit-study authors, e.g. Ciocca et al., J Adv Prosthodont 2023, are academic).
- **Test houses**: an ISO 17025 lab for ISO 22674, 9693 and 10993 work.

### Risks

- The incumbent alloy is cheap, exempt in the US and defended by the industry in the EU, so the cobalt pull is
  strongest only if EU regulators tighten 10.4 or labs face audit pressure.
- Porcelain bond (thermal expansion, oxide layer) is a classic failure for new compositions and must be
  proven early.
- FT-1 is a small-plate machine; a lab's economics rely on large-plate throughput. A new alloy must be portable to
  industrial machines.
- The 872.9 exemption limit means a truly new composition might lose its 510(k) exemption.

---

## Anchor 2. Steel surgical-instrument parts (17-4PH, 316L, martensitic grades)

### The part and its role

Surgical instruments are the hand-held tools of a surgical set: tips and jaws on forceps and graspers, pliers
handles, drills and trial or broach parts for joint replacement. Rows:

- [tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws](tudelft-bite-steerable-bipolar-grasper-ti6al4v-tip-jaws/):
  5 mm square instrument, Ti-6Al-4V jaws, electrodes of a bipolar grasper (note: titanium, not steel; an LPBF
  stainless version is the obvious variant).
- [max-power-hartmann-pliers-honeycomb-handle](max-power-hartmann-pliers-honeycomb-handle/): binder-jet 17-4PH
  handle, about 40 % lighter, tensile strength above 1,200 N/mm^2.
- [toolcraft-ifw-bone-drill-internal-cooling](toolcraft-ifw-bone-drill-internal-cooling/): 6 mm 316L (1.4404)
  drill, about 136 mm long, with a closed 1.2 mm coolant loop running along the helix to just behind the point and
  back to a non-rotating attachment on the spindle; LPBF, then machined to size. IFW measured around 70 % lower bone
  temperature (grade C: length scaled from the maker's photo).
- [bak-kohler-equine-molar-extraction-forceps-bj-tool-heads](bak-kohler-equine-molar-extraction-forceps-bj-tool-heads/):
  binder-jet 17-4PH jaw inserts for 38 cm equine extraction forceps, made in series for four extraction forceps and
  two cutting pliers, with the connection milled after sintering; machining them from bar removed up to 70 % of the
  block. Head #1 is about 31 x 17 x 12 mm with 13 rows of 1.1 mm pyramid teeth (grade C, scaled from a ruler photo).
  A veterinary product, but the clearest case here of printed steel instrument parts in serial production.
- [ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism](ethz-micro-lpbf-17-4ph-compliant-continuum-mechanism/):
  ETH Zurich's steerable tip for minimally invasive instruments, 17-4PH (H900) on a TruPrint 1000 with a 30 um spot:
  a 3.4 mm stack of square rings with 80 um beams and 100 um wire holes, printed in one piece with no assembly
  (grade C). It shows what instrument makers gain from finer optics than FT-1's 76 um spot.
- [tudelft-bite-printed-2dof-laparoscopic-gripper](tudelft-bite-printed-2dof-laparoscopic-gripper/): TU Delft's
  5 mm, two-DOF laparoscopic grasper redesigned so that every part can be printed in 316L by SLM and then polished by
  centrifugal disc mass finishing: sinusoidal helical gear arches instead of involute teeth, and open cable guides on
  the outside of each part. The jaw is grade B, from the thesis' dimensioned drawing. It is the clearest case here of
  designing the part around the finishing step, which is where qualifying a printed instrument usually gets stuck.
- [polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem](polimi-binder-jet-17-4ph-lightweight-trial-femoral-stem/)
  (43 % lighter hollow stem, 18 mm across and 52.5 mm long, grade C) and
  [polimi-aidro-binder-jet-broach-and-trial-shell](polimi-aidro-binder-jet-broach-and-trial-shell/) (36 mm printed
  broach section, 47.6 mm trial shell). Binder-jet 17-4PH: Rp0.2 669 to 701 MPa, UTS 886 to 966 MPa, elongation 9.9
  to 11.5 % (catalog row).

### Customers, volume, price

- **Makers**: instrument manufacturers and their contract machinists (Aesculap/B. Braun, Integra LifeSciences,
  Stryker, Zimmer Biomet and orthopedic set makers); AM service providers (toolcraft, Aidro) and binder-jet
  suppliers. **Buyers**: hospitals, ambulatory surgery centers, and orthopedic-implant companies that loan
  instrument sets with their implants.
- **Market headline [S]**: hand-held surgical instruments about $6.2 billion in 2024 (Grand View Research,
  https://www.grandviewresearch.com/industry-analysis/hand-held-surgical-instruments-market); about 64.5 % of the
  surgical scissors market is reusable (https://www.grandviewresearch.com/industry-analysis/surgical-scissors-market-report).
  Aggregator figure, rough.
- **Procedure count [S]**: CDC's National Center for Health Statistics estimated 693,400 total knee replacements
  (https://www.cdc.gov/nchs/products/databriefs/db210.htm) and 310,800 total hip replacements
  (https://www.cdc.gov/nchs/products/databriefs/db186.htm) among US inpatients aged 45 and over in 2010, so about
  a million hip and knee replacements a year, each drawing a set of trials, broaches and reamers.
- **Volume [E]**: no sourced count of instruments. Arithmetic: a hip or knee instrument set holds 20 to 60 trays of
  items, and each of the million procedures above draws a set. The relevant annual demand for printed parts
  is set by new-design launches and lighter-weight variants: perhaps hundreds to thousands of items per design,
  i.e. low volume, high mix, which suits AM. Price of a finished reusable instrument: tens to hundreds of
  dollars [E]; printed parts are a minority share today.

### Regulatory and qualification route today

- **FDA**: manual general surgical instruments are class I, exempt from 510(k) subject to the limitations in
  878.9, 21 CFR 878.4800 [S] https://codes.findlaw.com/cfr/title-21-food-and-drugs/cfr-sect-21-878-4800/.
  Orthopedic manual instruments (broach, burr, reamer, tap, impactor, rongeur, drill brace and many more) are
  class I exempt under 21 CFR 888.4540 [S] https://www.law.cornell.edu/cfr/text/21/888.4540. Surgical instrument motors
  and their accessories and attachments (bur, chisel, drill bit, pin driver, saw blade) are class I, exempt from
  510(k) subject to 878.9, under 21 CFR 878.4820 [S] https://www.ecfr.gov/current/title-21/section-878.4820 (text
  fetched 2026-12-18). Bone cutting instruments for reconstructive oral surgery (manual or powered bone drills,
  rotary handpieces) are class II under 21 CFR 872.4120 [S] https://www.ecfr.gov/current/title-21/section-872.4120. Exempt does not mean unregulated: establishment registration, device listing, quality system regulation
  (now aligned with ISO 13485 through the QMSR rule) and complaint handling still apply.
- **What qualification really is**: (1) material and process: composition and mechanical properties against ASTM
  F899 (stainless for surgical instruments) and ISO 7153-1 [V]; (2) biocompatibility for patient contact:
  ISO 10993-1 (and -5, -10 as needed); (3) reprocessing: validated cleaning, steam sterilization and corrosion
  resistance (ISO 17664, ISO 17665, ISO 13402 for hand instruments, AAMI TIR12 and ST79 guidance, FDA reprocessing
  guidance) [V]; (4) corrosion (ASTM F1089 boil test, passivation ASTM A967) [V]. The additive twist is
  porosity and surface roughness trapping soil in a hospital autoclave cycle, so cleaning validation is the
  gating test, not tensile strength.
- **Time and cost [E]**: months, not years, and tens of thousands of dollars per family; no 510(k) review.

### What a new alloy or faster qualification would change

- Hard, corrosion-resistant martensitic grades (420, 440C, also 17-4PH H900 for hardness) are what cutting
  tips, rongeur jaws and bone drills are made from. LPBF 420 builds with 16 % retained austenite as built,
  1555 MPa tensile and only 7 % elongation (Belfi et al., a quenching-and-partitioning study of LPBF 420; DOI not retrieved; the PH-steel review
  DOI 10.3390/MET10020255 covers the 17-4PH side); 440C is not weldable because of high carbon, and its
  LPBF work is recent (DOI 10.1007/s40964-025-01294-z). Cracking, retained austenite and carbide control are the
  barriers. A new alloy that stays martensitic, resists pitting in saline and autoclave cycles, and prints
  without cracks would be the first AM tip and cutting-edge material.
- **Internal channels and lattices are the AM argument**: a cooled bone drill (the toolcraft row), hollow trial
  stems (43 % lighter), a honeycomb pliers handle (40 % lighter) reduce surgeon fatigue. These designs exist
  but are held back by the cutting-edge hardness gap and by post-processing (grinding).
- **Faster qualification**: a pre-validated powder, parameter set and reprocessing dossier that a contract
  manufacturer can reuse, since the regulatory burden is mostly validation.

### Fit with the lab

- **Plates**: jaw and tip pieces (5 mm) fit D25 in batches; Hartmann pliers handle and a drill (1.2 mm channels
  on a drill about 100 mm long [E]) need T3 lying down (108 mm limit). The 11 mm T3 height prevents upright
  builds. The trial stem (18 mm diameter, long) fits T3 only as a section; the 47.6 mm trial shell is wider than
  T3's 47 mm usable width and taller than 15 mm on D40, so print a half-scale shell or a quarter section.
- **Channels**: a 1.2 mm channel is above the 0.4 mm line; thin cutting flutes and 0.2 to 0.3 mm edges are
  not, and are ground afterward in the real process anyway.
- **Atomizer**: stainless steels and 420 are the easy end of the atomizer's range (low melting point, low reactivity);
  440C's high carbon and Cr give a wide freezing range, so check carbide segregation in the powder.
- **Builds on**: the lab's steel alloy work (printable martensitic and precipitation-hardening designs,
  crack-susceptibility prediction) directly; this is the closest anchor to existing work. 316L is FT-1's second
  powder after AlSi10Mg, so the reference prints need no new powder.

### First twin-campaign sketch

- **Print on FT-1**: (a) tensile and Charpy bars in 17-4PH and 316L reference; (b) the same bars in a candidate
  crack-resistant martensitic alloy at 3 energy densities; (c) a 5 mm jaw-tip coupon with 0.3 and 0.5 mm teeth;
  (d) a 1.2 mm channel drill-blank section; (e) a surface-roughness plate for cleaning tests.
- **Measure**: crack density by micro-CT or metallography, retained austenite by XRD, hardness after tempering
  (target above 50 HRC for edge tools [E]), pitting potential in saline, boil and autoclave corrosion cycles,
  soil removal (protein or hemoglobin residue) from as-built vs finished surfaces, cytotoxicity (ISO 10993-5).
- **Twin**: thermal-stress and phase-transformation model that predicts cracking against scan strategy and
  preheat, calibrated to crack maps.
- **Pass or fail**: ASTM F899 grade requirements and hardness, ASTM F1089 corrosion boil test, a cleaning validation
  with residual protein limit from ISO 17664 / AAMI guidance, ISO 10993-5 cytotoxicity [V on thresholds].

### Who to approach for an LOI

- **Instrument makers**: Aesculap (B. Braun), Integra LifeSciences (Miltex), Stryker, Zimmer Biomet.
- **AM and binder-jet instrument developers named in the catalog**: Max Power Life Sciences, toolcraft AG, Aidro
  srl. **Academic**: Politecnico di Milano (the broach and trial-stem authors), TU Delft BITE group, IFW Hannover.
- **Reprocessing labs**: a sterile-processing validation test house; hospital sterile-processing departments
  via a professional body (AAMI).

### Risks

- Cheap, well-made milled instruments set the cost bar; AM wins only on geometry (channels, hollow, lattice).
- Reprocessing validation might fail on rough surfaces and trap soil; finishing adds cost.
- Little regulatory pull: with class I exempt status there is no forcing event, only a performance and
  cost case.
- Hard grades may need heat treatment and distortion control that a small-plate machine cannot demonstrate at full
  scale.

---

## Anchor 3. Porous titanium veterinary TTA cages

### The part and its role

Cranial cruciate ligament (CCL) rupture is the most common cause of hind-limb lameness in dogs. In tibial
tuberosity advancement (TTA) the surgeon cuts the front of the tibia (the tuberosity), moves it forward so the
patellar tendon is perpendicular to the tibial plateau, which neutralizes the forward tibial thrust, and holds
the gap open with a cage (wedge spacer) and a plate or screws. The cage is porous so that bone grows in. Rows:

- [rita-leibinger-tta-rapid-cpti-porous-cage](rita-leibinger-tta-rapid-cpti-porous-cage/): laser-melted porous
  **commercially pure titanium** cage (the distributors' wording: "commercially pure titanium powder" in a search
  snippet of a Covetrus listing; the 9/16 listing no longer loads and the 4.5/9 one that does lacks the phrase; and
  "the purest medical grade titanium" in KRUUSE's,
  https://kruuse.com/sv-se/products/tta-rapid-cage-9-19-titanium-ttar919); 59 sizes from 2/06 to 15/28 (width and
  depth in mm, the maker's size table),
  of which Covetrus lists several, among them 4.5/9. The reconstruction of the 9/16 is grade C, scaled from the
  maker's own width-and-depth diagram: 23.9 mm tall, three pairs of slotted ears.
  Distributed in North America through Veterinary Instrumentation / Covetrus. A trade article credits the series
  with over 10,000 dogs treated (https://www.digitalengineering247.com/article/3d-printed-titanium-implants-for-mans-best-friend/engineering-resources).
- [fusion-implants-fusion-tta-printed-titanium-cage](fusion-implants-fusion-tta-printed-titanium-cage/): a UK
  University of Liverpool spin-out's printed titanium TTA implant (alloy grade not stated in the sources we found;
  confirm with the maker).
- Related row: [ets-csu-canine-distal-radius-ti64-endoprosthesis](ets-csu-canine-distal-radius-ti64-endoprosthesis/).

### Customers, volume, price

- **Makers**: small and mid-size veterinary implant companies (above), plus contract LPBF houses. **Buyers**:
  veterinary orthopedic surgeons (board-certified and general practitioners), then owners.
- **Disease burden [S]**: Wilke et al. estimated that US owners spent **$1.32 billion** on treatment of CCL
  rupture in 2003, from a survey of veterinarians combining ACVS and AVMA populations. J Am Vet Med Assoc
  2005;227:1604-1607, DOI 10.2460/javma.2005.227.1604 (PMID 16313037; confirmed on Crossref). Note a secondary
  source quotes $1.2 billion for the same study; use $1.32 billion, which is in the abstract. It is a 2003 number
  and not inflation adjusted.
- **Technique share [S]**: in a survey of 187 Veterinary Orthopedic Society members, TPLO was preferred by 78.6 %,
  TTA by 13.9 %, lateral suture 5.9 %, and TR 1.6 % (abbreviation as in the summary); surgeons averaged 159 +- 113 CCL
  surgeries a year. J Am Vet Med Assoc 253(5):586, DOI 10.2460/javma.253.5.586 (summary:
  https://www.dvm360.com/view/veterinary-surgeon-preferences-for-ccl-repair-methods). Selection bias: orthopedic
  specialists, not general practice.
- **Annual US volume [E]**: $1.32 billion divided by a mean total treatment cost of $2,500 to $4,000 (our range
  from consumer price guides, for example https://www.goodrx.com/pet-health/dog/dog-acl-surgery-cost, which says
  surgery averages $2,000 to $4,000 and can reach $8,000) gives about 330,000 to 530,000 treated dogs a
  year, some of them managed medically. If 14 % of surgeries are TTA (the specialist share; the general share may
  differ), that gives about 45,000 to 75,000 TTAs a year. Treat as a factor-of-two estimate. The market
  grew since 2003 (dog population and owner spending rose), so today may be higher. No sourced national count
  of TTA procedures exists (we searched).
- **Cage price [E]**: no maker's list price found. Public retail points (2026-12-18, search results, pages not
  opened): a Jorgensen Laboratories 12 x 22 mm titanium TTA cage listed at $128.99 on Zoro, and a porous titanium
  TTA cage from a third-party seller at about $718 on eBay. Covetrus lists the TTA RAPID cages by size without a public
  price. We assume a few hundred dollars per printed porous cage, i.e. a US cage market of order $10 to 50 million a
  year. Compare the headline: global veterinary orthopedic implants
  about $0.6 billion in 2024 (Global Market Insights, USD 617 million, Credence Research USD 582 million;
  https://gminsights.com/industry-analysis/veterinary-orthopedic-implants-market), canine-only implants USD
  275.8 million in 2024 (same publisher, TPLO the largest segment at 29.4 %).

### Regulatory and qualification route today

- **US**: FDA "does not require submission of a 510(k), PMA, or any pre-market approval" for devices intended for
  animal use; animal-only device makers need not register or list, and are exempt from postmarket reporting; the
  maker remains responsible for safety, effectiveness and labeling, and FDA keeps enforcement authority over
  misbranded or adulterated devices [S]
  https://www.fda.gov/animal-veterinary/animal-health-literacy/how-fda-regulates-animal-devices and
  https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/compliance-policy-guides/cpg-sec-655100-devices-use-animals.
- **In practice**: makers follow human implant standards voluntarily: ASTM F67 (CP Ti), ASTM F136 or F3001
  (Ti-6Al-4V ELI, the latter for powder bed fusion), ISO 13485 quality, mechanical tests (static and fatigue
  compression of the cage, ISO 13314 for porous metal compression, ASTM F2077 is the spinal-cage analogy) [V],
  plus a clinical series with radiographic union. Surgeon acceptance, driven by published case series, is the real
  gate; for example outcomes papers on porous TTA (DOI 10.3390/vetsci7010001, DOI 10.18849/ve.v4i1.179).
- **Time [E]**: a new alloy could reach clinical use in about 12 to 24 months (bench testing, GLP-style safety in
  a handful of dogs, a multicenter case series) against 3 to 7 years for a human orthopedic implant under 510(k)
  or PMA.

### What a new alloy or faster qualification would change

- The cage sits in a bone gap and carries load until the tuberosity heals. Complications reported include
  tuberosity fracture and tibial fracture (DOI 10.18849/ve.v4i1.179), so strength with a 70 to 80 % open lattice
  and elastic modulus close to bone matter.
- **Specific benefits**: (1) a Ti alloy with higher fatigue strength than CP Ti permits thinner struts and more
  porosity at equal strength; (2) a lower-modulus beta-type Ti reduces stress shielding (alloy chemistry rather
  than only geometry); (3) bioactive or antibacterial surface chemistry, which is cheap to test in dogs since
  there is no premarket review; (4) the same alloy and cage geometry can be piloted in dogs, with data that
  support a later human application (a stepping stone, not a guarantee).
- **Faster qualification** is the main lever here: because FDA review is absent, the market test is
  surgeon and manufacturer confidence. The lab can supply the bench data package.

### Fit with the lab

- **Plates**: the [TTA RAPID 9/16](rita-leibinger-tta-rapid-cpti-porous-cage/), scaled from the maker's diagram
  (grade C), is 20 x 16 x 24 mm with its ears, too tall for FT-1's 15 mm builds whole: its proximal 14 mm prints at
  full size on D40, or the whole cage at 0.9 scale. The [Fusion TTA](fusion-implants-fusion-tta-printed-titanium-cage/)
  (grade D, a mid-range size) is 15 x 21 x 11 mm and fits D40 whole. Scaled the same way, a 6/13 cage would be about
  19 mm tall and 13 mm deep (est.), so it would fit D40 whole lying on its medial face, and the Tiny TTA RAPID cages
  for cats and toy breeds (2/06 to 6/13, 1.5 and 2.0 mm screws) smaller still. The small builds suit the atomizer's
  small powder batches.
- **Resolution**: lattice struts in vet cages are typically 0.3 to 0.6 mm [E]; FT-1 needs struts at or above 0.4 mm,
  so a first lattice series is a test of FT-1's resolution limit.
- **Atomizer**: titanium is the hard case: oxygen and nitrogen pickup in atomization, and in handling, raise
  oxygen content above ASTM F67/F136 limits and embrittle the part. Needs inert gas, a ceramic-free melting path
  and a powder oxygen assay. A first step is CP Ti or Ti-6Al-4V ELI powder from a commercial source to calibrate
  the printing campaign while atomization is developed.
- **Builds on**: the lab's titanium alloy work.

### First twin-campaign sketch

- **Print on FT-1 (D40, small coupons on D25)**: lattice coupons (cubes 10 mm, strut 0.4, 0.5, 0.6 mm, porosity 60 to 80 %), compression
  cylinders, the 9/16 cage geometry, the same in CP Ti reference and a candidate Ti alloy.
- **Measure**: strut-size accuracy and porosity by micro-CT, compressive modulus and yield (ISO 13314), compression
  fatigue to a run-out count at a load derived from canine gait forces [E], oxygen and nitrogen content (inert
  gas fusion), cytotoxicity (ISO 10993-5), and pull-out of screw lugs.
- **Twin**: finite-element model of a TTA with a cage inside a canine tibia segment, comparing cage
  stiffness and peak strut stress between alloys; lattice-level melt model for strut dimensional error.
- **Pass or fail**: modulus and fatigue run-out at or above the commercial CP Ti cage tested identically (the
  comparator is the benchmark, since vet implants have no regulatory minimums); oxygen within ASTM F67/F136
  limits [V]; ISO 10993-5 not cytotoxic.

### Who to approach for an LOI

- **Implant makers**: Fusion Implants (Liverpool, the University of Liverpool spin-out; first Fusion TTA 2013) and
  Rita Leibinger Medical (Germany); distributors Veterinary Instrumentation and Covetrus; other veterinary
  orthopedic firms such as Kyon (Switzerland) and Securos (US) as candidates for new designs.
- **Academic veterinary surgeons**: the groups behind the cost estimate and the surgeon survey cited above; the
  University of Missouri and Colorado State veterinary teaching hospitals publish TPLO and TTA work; the
  Veterinary Orthopedic Society and ACVS as venues.
- **A veterinary university teaching hospital** is the practical partner for a pilot case series.

### Risks

- Small market (order tens of millions of dollars for cages [E]) and a low-priced, TPLO-dominated field: TTA is the
  minority technique at 14 %, and TPLO uses plates, not cages.
- Ti oxygen control is hardest for the atomizer; a failed oxygen assay blocks the whole story.
- No regulator means no external validation; a bad outcome series would hurt reputation fast.
- The bridge to human devices is long and not guaranteed.

---

## Comparison

| Criterion | 1. Dental frameworks | 2. Steel instruments | 3. TTA cages |
|---|---|---|---|
| Pull from regulation | Strong in EU (cobalt CMR 1B, MDR 10.4); US none | None (class I exempt) | None (no review); speed is the benefit |
| Market size | Largest (millions of units [E]) | Large market, small printed share | Smallest (tens of thousands of cases [E]) |
| Qualification burden | Medium (ISO 22674, 9693, 10993) | Medium (reprocessing, corrosion) | Low (voluntary) |
| FT-1 plate fit | Full parts fit T3, D40 | Tips fit D25, others in T3 or sections | Whole cages fit D40 (small sizes D25) |
| Atomizer risk | Medium (Co, W, Mo, dust) | Low to medium | High (Ti oxygen) |
| Builds on lab work | Ni and Ti, steel | Steel | Titanium |
| Time to a first LOI | Medium (alloy makers are cautious) | Medium (instrument OEMs slow) | Short (small firms, academic surgeons) |
| Main reason to pick | Regulatory pull and volume | Closest to existing steel work | Fastest path to a real use |

Suggested order: run the steel and dental twin work in parallel because they share crack and thin-wall modeling;
use the TTA cage as the fastest real-world pilot.

## Runners-up

Additive tungsten anti-scatter grids and collimators for CT and nuclear imaging are the most developed runner-up:
the catalog has eight rows (for example
[dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct](dunlee-philips-3d-printed-tungsten-2d-antiscatter-grid-ct/),
[ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype](ge-healthcare-lpbf-tungsten-ct-detector-collimator-prototype/),
[wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator](wolfmet-icr-slm-tungsten-hexagonal-parallel-hole-collimator/)).
They are real devices with a clear value (complex focused geometry that sheet tungsten cannot make) and sit
inside the imaging system rather than touching patients, so qualification is mostly dimensional and
attenuation tests. They are set aside because tungsten printing needs crack-free refractory powder that is out of
reach for the atomizer and for FT-1's laser class, and the part count is small (an imaging OEM buys a few
thousand grids). Other candidates: patient-specific orthopedic implants (Ti-6Al-4V, FDA 510(k) route, crowded),
the hybrid printed-and-milled telescopic crowns (a variant of anchor 1), and the canine endoprosthesis row.

Printed proton-therapy beam modulators are the newest runner-up (added 2026-12-18 from the seventh Edison search):
the Dresden aluminum ridge filter
([uptd-dresden-laser-sintered-aluminum-proton-ridge-filter](uptd-dresden-laser-sintered-aluminum-proton-ridge-filter/)),
in use on University Proton Therapy Dresden's experimental beamline since 2016, and the Marburg 316L 2D and aluminum
patient-specific 3D modulators
([marburg-thm-truprint1000-316l-2d-proton-range-modulator](marburg-thm-truprint1000-316l-2d-proton-range-modulator/),
[marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator](marburg-thm-portec-truprint3000-aluminum-3d-proton-range-modulator/)).
They are the only parts in this field made in FT-1's own powders, and they work by shape and density alone, so an
FT-1 copy is a working copy, and the twin is the beam-transport code the papers already run (FLUKA, SHIELD-HIT12A) [S].
A 3D modulator is made for one patient and one field, which is where printing beats machining; the Marburg group's
aluminum one was printed by a small German firm, PORTEC GmbH, under the federal ZIM program for small and
medium-sized firms [S]. They are set aside because the market is small and early: over 120 proton centers operated
worldwide at the end of 2024, 45 or more of them in the US
([Zhang et al. 2026, doi:10.3389/fonc.2026.1718677](https://doi.org/10.3389/fonc.2026.1718677)) [S], and
patient-specific modulators are still research devices. A clinical one would be a component of a class II
charged-particle therapy system (21 CFR 892.5050) [S]. If single-energy (FLASH-rate) proton treatment with such
modulators reaches the clinic, each treated field would need its own modulator [E], which would make this the most
direct production use of FT-1 in the field.

Cyclotron target hardware for medical radionuclides is a third runner-up (added 2026-12-18 from manual search), and
the closest link to the nuclear side of the lab's interests: Sir Charles Gairdner Hospital's SLM A357 solid target
holder for an IBA Cyclone 18/18
([scgh-perth-a357-slm-cyclotron-solid-target-holder](scgh-perth-a357-slm-cyclotron-solid-target-holder/)), the
proof-of-concept holder of a new 64Cu target station in Perth that a cast sterling silver copy replaced in 2019, and
INFN Legnaro's LPBF pure copper heat-sink mockups for the LARAMED target
([infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup](infn-lnl-laramed-lpbf-pure-copper-helix-heat-sink-mockup/)).
Printing earns its place behind the target, where water channels, fins and swirl inserts that cannot be machined carry
up to kilowatts of beam heat away [S]. The customers are the facilities themselves: 42 cyclotrons made radionuclides in
Germany, Austria and Switzerland at the end of 2021, and GE Healthcare announced its 400th medical cyclotron in 2018
([Zippel et al. 2022, doi:10.3389/fnume.2022.850414](https://doi.org/10.3389/fnume.2022.850414)) [S]; the IAEA's
database lists about 1,300 of the more than 1,500 cyclotron facilities worldwide (IAEA news text, read only as a search
snippet because the page sits behind a bot check) [V]. A target holder is production equipment, not a medical device,
so no device clearance applies; the radiopharmaceuticals it helps make are regulated as drugs (in the US,
[21 CFR Part 212](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-212), good manufacturing practice
for PET drugs) [S]. The Perth group paid USD 650 for its silver copy, printed and lost-wax cast [S], so prices per
part are modest, and a facility needs a few holders a year [E]. It is set aside because the parts that matter most are
copper or silver for heat transfer, which FT-1 does not print yet, and the A357 holder was replaced for exactly that
reason; an aluminum FT-1 holder would copy the 2016 design [S] and serve as a demonstration rather than a product.

## Not sourced yet

- A US count of metal dental restorations per year and the CoCr share (single crowns in all materials are now
  bracketed from practice-level data, above); a US count of TTA procedures; the alloy grade of the Fusion TTA cage; a
  maker's price for TTA cages (two retail points are above) and for printed instrument parts.
- The exact numeric thresholds in ISO 22674 Type 5, ISO 9693 and the instrument-reprocessing standards (paywalled);
  marked [V]. (The text of 21 CFR 878.4820 is now fetched and quoted above.)
- A count of instruments (not procedures) in use; the joint-replacement procedure count is now sourced (CDC, 2010).
- Market-report headline figures are from aggregator pages; their scope differs widely and they are not
  defensible beyond order of magnitude.
