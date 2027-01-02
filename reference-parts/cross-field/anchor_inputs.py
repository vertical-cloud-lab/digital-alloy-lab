"""Scoring inputs for the 21 candidate anchors (three per field, from each field's ANCHORS.md).

Each anchor is scored on five criteria (see score_anchors.py for the rule):

- value: the anchor's yearly market, volume x price, as the field thread sized it. Flags:
  S = sourced in the field file, E = the field thread's own estimate, X = an estimate added here, with the
  arithmetic in `value_basis`. Where only a range exists, the score uses its geometric middle.
- leverage (1-5): how much a new alloy or faster qualification would change the part's market.
  5 = the field file names a gap that a new alloy or faster qualification removes (no qualified powder,
  part-by-part qualification); 3 = a cost or lead-time gain; 1 = little change.
- lab fit: three equal parts, each 0 to 1, from the field files and the catalog (see LAB_FIT below):
  family   1 if the anchor's alloy is in the lab's aluminum, steel, nickel or titanium work, else 0;
  FT-1     1 if the representative part prints whole at full size on FT-1, 0.5 if a full-size piece does,
           0 if only a scaled copy fits (the catalog's ft1_class);
  atomizer 1 if the field file says the lab's atomizer can make the anchor's powder, 0.5 if it hedges (an
           estimate, "to be confirmed", medium difficulty), 0 if it calls it the hard case or out of reach.
- qual_difficulty (1-5): how hard qualification is. 1 = exempt or no premarket review; 2 = customer or local
  engineering approval; 3 = an established route with predicates or a printed-part standard; 4 = a
  safety-critical route with part-by-part evidence; 5 = in-core, in-vessel or hot-section life evidence that
  takes years.
- imw: organizations in the Intermountain West (UT, ID, CO, NV, AZ, NM, WY, MT) that a public source ties to the
  part family as a maker of the part, the plant, reactor or lab that installs it, or a research partner the field
  file names. Hospitals and clinics that only use a finished device are not counted: every region has them, so they
  don't separate the anchors. Plausible buyers without such a tie are listed under `imw_watch` and not counted.

The representative part is the lead part the field names for the anchor; where it names several, the best-graded
one in the anchor's own alloy; ties go to the first-named.
"""

ANCHORS = [
    # ------------------------------------------------------------------ maritime (issue 574, PR 628)
    dict(
        id="M1-cuni-fittings", field="maritime",
        title="Copper-nickel seawater fittings for submarines",
        rep_slug="fmd-hunt-valve-subsafe-level-i-cuni-tailpiece",
        heading="1. Copper-nickel seawater fittings for submarines (deck drains, flanges, tailpieces, valve bodies)",
        units=(200, 600), price=(2_000, 20_000), value_flag="E",
        value_basis="100-300 fittings a year for new boats plus a similar number of repair spares, at $2,000-20,000 "
                    "each (At a glance table, both estimates)",
        leverage=5, leverage_why="no qualified CuNi powder route today; one alloy and wall range could qualify a "
                                 "family of fittings instead of part by part; castings take about 17 months",
        lab_note="copper is outside the four families, but the atomizer can make CuNi and FT-1 prints "
                               "full-size slabs of the tailpiece, deck drain and PRV body",
        qual_difficulty=4, qual_why="SUBSAFE Level I; PPD 802-8436658 (Aug 2026) opens cast-to-printed substitution",
        imw=0, imw_names="", imw_sources="",
        imw_watch="none found; buyers are the Navy's industrial base offices and the shipyards, all outside the region",
    ),
    dict(
        id="M2-valve-bodies", field="maritime",
        title="Shipboard valve bodies that replace sand castings",
        rep_slug="marotta-ddg102-mv286a-chilled-water-valve",
        heading="2. Shipboard valve bodies that replace sand castings (nickel alloy and stainless steel)",
        units=(50, 400), price=(3_000, 15_000), value_flag="E",
        value_basis="tens to low hundreds of bodies in the surface fleet plus a similar number offshore, at "
                    "$3,000-15,000 each (At a glance table, both estimates)",
        leverage=3, leverage_why="a cheaper alloy than IN625 for seawater, or a body family qualified on one data "
                                 "package; printing already cut a 29-week lead time by 70 %",
        lab_note="IN625, IN718 and 316L are the lab's nickel and steel work; FT-1 prints full-size "
                               "slabs, not whole bodies",
        qual_difficulty=3, qual_why="NAVSEA's three printed-alloy specifications (Jan 2026); shock and vibration tests "
                                    "already passed for the MV286A body",
        imw=0, imw_names="", imw_sources="", imw_watch="none found",
    ),
    dict(
        id="M3-aluminum-spares", field="maritime",
        title="Aluminum shipboard sustainment parts",
        rep_slug="french-navy-frigate-shaft-bearing-oil-scraper",
        heading="3. Aluminum shipboard sustainment parts (ventilation diffusers, brackets, caps and handwheels)",
        units=(300, 3_000), price=(300, 3_000), value_flag="E",
        value_basis="a few hundred to a few thousand small parts a year at $300-3,000 each (At a glance table, both "
                    "estimates)",
        leverage=3, leverage_why="an Al-Mg(-Sc/Zr) alloy with 5xxx seawater resistance would let printed aluminum go "
                                 "where AlSi10Mg is not accepted; approval is already local",
        lab_note="AlSi10Mg is FT-1's first powder; whole parts at 0.75-0.93x and a full-size slab of "
                               "the oil scraper; the atomizer can make Al-Mg-Sc/Zr",
        qual_difficulty=2, qual_why="non-critical parts approved locally by the maintenance activity",
        imw=0, imw_names="", imw_sources="", imw_watch="none found",
    ),
    # ------------------------------------------------------------------ defense-land (issue 575, PR 627)
    dict(
        id="D1-steel-tools", field="defense-land",
        title="Small steel tools and vehicle spares through the Army's AM routes",
        rep_slug="ria-jmtc-m249-sight-adjustment-tool",
        heading="1. Small steel tools and vehicle spares through the Army's AM routes: the M249 sight adjustment tool",
        units=(1_000, 180_000), price=(50, 500), value_flag="X",
        value_basis="50-600 approved part lines (600 = the Army's CAD models for on-demand fabrication; 50 is our "
                    "floor) x tens to a few hundred pieces a line (field estimate, 20-300) at $50-500 each (field "
                    "estimate; $65 sourced for a binder-jetted MTVR tool)",
        leverage=3, leverage_why="the gain is in the qualification route (50-piece lots, TACOM approvals); the alloys "
                                 "(17-4PH and other stainless) are standard",
        lab_note="steel; the M249 tool prints whole at full size on FT-1",
        qual_difficulty=2, qual_why="Army engineering approval of non-critical tools and spares",
        imw=0, imw_names="", imw_sources="",
        imw_watch="no metal AM found at Tooele Army Depot, the Utah Guard or Fort Carson",
    ),
    dict(
        id="D2-powertrain-impeller", field="defense-land",
        title="High-strength steel rotating parts in the Abrams powertrain",
        rep_slug="usmc-m1a1-abv-air-cleaner-impeller",
        heading="2. High-strength steel rotating parts in the Abrams powertrain: the M1A1 air-cleaner impeller",
        units=(100, 500), price=(1_500, 1_500), value_flag="E",
        value_basis="hundreds of impellers a year fleet-wide (field estimate, 100-500) at the sourced price of more "
                    "than $1,500 each for a conventionally supplied impeller",
        leverage=4, leverage_why="a printable high-strength steel and a faster route for rotating parts; the printed "
                                 "impeller cost about a third as much, in a third of the time",
        lab_note="steel, but the impeller fits FT-1 only scaled or as a cut piece",
        qual_difficulty=4, qual_why="a rotating part, with safety-of-use review",
        imw=0, imw_names="", imw_sources="",
        imw_watch="Fort Carson's 3rd ABCT gave up its Abrams in July 2026 (army.mil 293975) and Idaho's 116th "
                  "converted in August 2026 (army.mil 294503), so the region has no Abrams unit left",
    ),
    dict(
        id="D3-repair-powders", field="defense-land",
        title="Depot repair powders for housings, actuators and armor",
        rep_slug="anad-m1-final-drive-saddle-laser-repair",
        heading="3. Depot repair powders for housings, actuators and armor: the Anniston M1 final drive saddle",
        units=(100, 1_500), price=(50, 300), value_flag="X",
        value_basis="tens to a few hundred kg of powder per depot a year (field estimate, 20-300 kg) at $50-300/kg "
                    "(field estimate), over 5 depots (our count); the field file notes the value lies almost "
                    "entirely in the repairs, which it did not size per year",
        leverage=4, leverage_why="qualified repair powders are what the repairs wait on; repairs cost under $300 to "
                                 "$2,250 against $910 to $8,297 new",
        lab_note="the atomizer's own product (aluminum and steel powders); FT-1 makes coupons, but the "
                               "repairs are cold spray and DED",
        qual_difficulty=3, qual_why="depot engineering approval under existing repair standards (MIL-STD-3021 for "
                                    "cold spray)",
        imw=0, imw_names="", imw_sources="",
        imw_watch="Fort Carson's all-Stryker 4th Infantry Division as a user of Stryker armor repairs; Hill AFB "
                  "cold spray not confirmed",
    ),
    # ------------------------------------------------------------------ nuclear-fission (issue 576, PR 589)
    dict(
        id="N1-debris-filter", field="nuclear-fission",
        title="Debris-filtering bottom nozzles and BWR lower-tie-plate filters",
        rep_slug="westinghouse-am-bottom-nozzle-ambn-farley",
        heading="A. Debris-filtering bottom nozzles and BWR lower-tie-plate filters",
        value_override=(63e6, 210e6), units=(19_000, 19_000), price=(1_600, 13_000), value_flag="E",
        value_basis="about 19,000 fuel assemblies a year worldwide, one nozzle or filter each, at 3-10 % of an "
                    "assembly's fabrication cost: $63-210 million a year if all were printed (field estimate)",
        leverage=4, leverage_why="a qualified strut-scale powder and process window would bring a new filter geometry "
                                 "or alloy into lead use assemblies a year or more sooner",
        lab_note="316L and IN718; FT-1 prints the filter strip at full size",
        qual_difficulty=5, qual_why="NRC-licensed fuel: lead use assemblies and years of in-reactor evidence",
        imw=1, imw_names="Arizona Public Service (Palo Verde, Arizona: Westinghouse makes its fuel, and APS asked the "
                         "NRC in 2018 to license Framatome fuel as well)",
        imw_sources="https://world-nuclear-news.org/articles/next-generation-fuel-for-palo-verde ; "
                    "https://www.nrc.gov/docs/ML1933/ML19331A361.pdf",
        imw_watch="neither source names the bottom nozzle; the tie is the fuel assemblies the plant loads, one "
                  "bottom nozzle (lower end fitting) each",
    ),
    dict(
        id="N2-irradiation-capsule", field="nuclear-fission",
        title="Irradiation-test capsules and small in-core hardware",
        rep_slug="ornl-lpbf-316h-hfir-rabbit-irradiation-capsule",
        heading="B. Irradiation-test capsules and small in-core hardware",
        units=(200, 600), price=(500, 3_000), value_flag="E",
        value_basis="up to about 600 HFIR rabbits a year (sourced), a few hundred steel capsules a year across US "
                    "test reactors (field estimate), at $500-3,000 per printed capsule (field estimate)",
        leverage=5, leverage_why="capsules gate every irradiation test, so printed capsules put new alloys into "
                                 "reactors sooner",
        lab_note="316H and 316L; FT-1 prints the whole capsule at full size",
        qual_difficulty=2, qual_why="experiment hardware under the reactor's quality program, not a licensed component",
        imw=1, imw_names="Idaho National Laboratory (ATR and the Nuclear Science User Facilities)",
        imw_sources="field file, section B", imw_watch="",
    ),
    dict(
        id="N3-obsolete-spares", field="nuclear-fission",
        title="Obsolete spares for operating plants",
        rep_slug="siemens-am-fire-pump-impeller-krsko",
        heading="C. Obsolete spares for operating plants",
        units=(54, 270), price=(5_000, 50_000), value_flag="X",
        value_basis="1-5 newly made obsolete items per plant a year over 54 US plants (our estimate; the field file "
                    "says thousands over a plant life) at $5,000-50,000 each (our estimate; no price is public)",
        leverage=4, leverage_why="lead time (25 weeks to under one week) and avoided design changes, which cost "
                                 "$300,000-500,000 each",
        lab_note="mixed alloys (cast stainless, bronze, cast aluminum); the impeller fits FT-1 only scaled",
        qual_difficulty=4, qual_why="commercial-grade dedication under 10 CFR 50 Appendix B and Part 21",
        imw=1, imw_names="Arizona Public Service (Palo Verde, Arizona), as an operating plant",
        imw_sources="https://www.nrc.gov/docs/ML1933/ML19331A361.pdf", imw_watch="no printed spare at Palo Verde found",
    ),
    # ------------------------------------------------------------------ fusion (issue 577, PR 616)
    dict(
        id="F1-divertor-target", field="fusion",
        title="Divertor and limiter targets: tungsten armor on copper-alloy heat sinks",
        rep_slug="jt60sa-lpbf-cucrzr-flat-tile-heat-sink",
        heading="A. Divertor and limiter targets: tungsten armor on copper-alloy heat sinks",
        value_override=(1.6e6, 30.9e6), units=(10_000, 60_000), price=(160, 515), value_flag="E",
        value_basis="low: JT-60SA's printed order, 10,000-20,000 parts a year at about $160 each; high: ITER's plan "
                    "of about 60,000 monoblocks a year at about EUR 490 ($515) each (field estimates)",
        leverage=4, leverage_why="printed CuCrZr heat sinks and W armor would cut machining and bonding steps for "
                                 "replacement divertors",
        lab_note="copper alloy and tungsten are outside the four families; FT-1 gets a full-size "
                               "piece of the heat sink",
        qual_difficulty=4, qual_why="high-heat-flux testing and the device owner's acceptance (ITER, F4E, QST)",
        imw=0, imw_names="", imw_sources="",
        imw_watch="Xcimer Energy (Denver) and Pacific Fusion (Albuquerque) are not magnetic-confinement builders",
    ),
    dict(
        id="F2-blanket-steel", field="fusion",
        title="Blanket and in-vessel steel structures",
        rep_slug="kit-slm-dcll-flow-channel-insert",
        heading="B. Blanket and in-vessel steel structures",
        units=(50, 300), price=(2_500, 10_000), value_flag="X",
        value_basis="50-300 printed beams, inserts and sub-segments a year (our estimate; the field file gives about "
                    "440 ITER beams over the program) at $2,500-10,000 each (field estimates for a printed beam and a "
                    "wire-arc shield)",
        leverage=4, leverage_why="RAFM and ODS steels are scarce as powder; irradiation data gate every design",
        lab_note="steel; the atomizer could make small RAFM and ODS batches; FT-1 prints full-size "
                               "pieces of the 0.8 mm walls",
        qual_difficulty=5, qual_why="in-vessel nuclear code (RCC-MRx) and irradiation evidence",
        imw=0, imw_names="", imw_sources="", imw_watch="none found",
    ),
    dict(
        id="F3-hts-coil-frame", field="fusion",
        title="Structures for HTS magnet coils",
        rep_slug="epos-alsi10mg-nonplanar-coil-winding-frame",
        heading="C. Structures for HTS magnet coils",
        units=(10, 20), price=(5_000, 100_000), value_flag="X",
        value_basis="a handful of test-coil frames a year (field estimate; 10-20 here) at $5,000-100,000 (between "
                    "the field's $300-1,500 small AlSi10Mg frame and its $20,000-100,000 meter-class plate)",
        leverage=3, leverage_why="lead time and accuracy (a coil iteration waits on its frame); a cryogenic aluminum "
                                 "alloy from the atomizer",
        lab_note="AlSi10Mg and 316L; FT-1's first powder; the atomizer for cryogenic aluminum",
        qual_difficulty=2, qual_why="customer acceptance; no nuclear code covers coil frames",
        imw=0, imw_names="", imw_sources="", imw_watch="none found",
    ),
    # ------------------------------------------------------------------ energy (issue 578, PR 618)
    dict(
        id="E1-h2-burner", field="energy",
        title="Hydrogen-ready premix burner tips and premixers",
        rep_slug="stuttgart-am-micro-injector-porous-pilot",
        heading="1. Hydrogen-ready premix burner tips and premixers",
        units=(5_000, 7_000), price=(10_000, 40_000), value_flag="E",
        value_basis="about 3,000 new SGT-800 burners a year plus 2,000-4,000 replaced or repaired, for this one model "
                    "(field estimate), at $10,000-40,000 each (field estimate)",
        leverage=5, leverage_why="each hydrogen blend step needs new burner geometry; faster qualification of each "
                                 "step is the bottleneck",
        lab_note="IN718 is the lab's nickel work; the micro-injector prints whole at full size on FT-1",
        qual_difficulty=3, qual_why="OEM rig and engine tests; no external certifying body",
        imw=1, imw_names="Intermountain Power Agency (IPP Renewed, Delta, Utah: M501JAC units start on 30 % "
                         "hydrogen, toward 100 % by 2045)",
        imw_sources="https://power.mhi.com/regions/amer/references/IPP-Renewed ; https://www.powermag.com/"
                    "j-class-gas-turbines-arrive-at-ipp-renewed-milestone-for-giant-utah-cavern-hydrogen-hub-project/",
        imw_watch="Woodward (Fort Collins) not confirmed for industrial gas-turbine burners",
    ),
    dict(
        id="E2-cooled-vane", field="energy",
        title="Cooled first-stage vanes, nozzle sectors and heat shields",
        rep_slug="siemens-sgt-800-am-vane-1",
        heading="2. Cooled first-stage vanes, nozzle sectors and heat shields",
        units=(100, 1_750), price=(1_000_000, 3_000_000), value_flag="X",
        value_basis="engine sets a year: about 7,000 GE Vernova turbines entering life-extension windows with a "
                    "hot-gas-path inspection every 24,000-32,000 h (field, sourced) gives up to 1,750 sets a year; "
                    "100 is our floor; $1-3 million a set (field estimate)",
        leverage=5, leverage_why="crack-free printable superalloys and new cooling geometry against long-lead castings",
        lab_note="nickel, but the vanes are large: FT-1 prints sections only",
        qual_difficulty=5, qual_why="hot-gas-path life evidence from engine operation",
        imw=1, imw_names="Intermountain Power Agency (owner of the M501JAC units, whose first-stage vanes are this "
                         "part family)",
        imw_sources="https://power.mhi.com/regions/amer/references/IPP-Renewed",
        imw_watch="the tie is ownership of the turbines; no source shows it buying vanes directly",
    ),
    dict(
        id="E3-sour-valve-trim", field="energy",
        title="Sour-service valve trim and pressure parts for oil and gas",
        rep_slug="imi-critical-in718-choke-valve-cage",
        heading="3. Sour-service valve trim and pressure parts for oil and gas",
        units=(1_000, 10_000), price=(2_000, 15_000), value_flag="E",
        value_basis="thousands of trim parts a year across the industry (field estimate, 1,000-10,000) at "
                    "$2,000-15,000 per cage or trim set (field estimate)",
        leverage=4, leverage_why="NACE-compliant alloys and lead time for obsolete or long-lead trim",
        lab_note="IN718 is the lab's nickel work; FT-1 prints a full-size slab of the cage",
        qual_difficulty=3, qual_why="API 20S for printed parts and NACE MR0175 / ISO 15156",
        imw=1, imw_names="Chevron (Salt Lake refinery); the company has bought printed pressure parts",
        imw_sources="https://saltlakecity.chevron.com/about ; catalog row "
                    "chevron-lincoln-electric-hydrogen-furnace-pressure-components",
        imw_watch="the tie is at the company level, not the refinery",
    ),
    # ------------------------------------------------------------------ medical-implants (issue 579, PR 600)
    dict(
        id="I1-interbody-cage", field="medical-implants",
        title="Porous titanium interbody fusion cage",
        rep_slug="stryker-tritanium-pl-cage",
        heading="1. Porous titanium interbody fusion cage (lumbar and cervical)",
        units=(250_000, 450_000), price=(2_000, 5_000), value_flag="E",
        value_basis="roughly 250,000-450,000 metal cages a year in the US (field estimate from sourced stays and "
                    "metal share) at $2,000-5,000 each (field estimate)",
        leverage=4, leverage_why="each line extension must be argued as covered by a worst-case device; a twin over "
                                 "the design envelope speeds that",
        lab_note="Ti-6Al-4V is the lab's titanium work; the cage prints whole at full size on FT-1",
        qual_difficulty=3, qual_why="510(k) with predicates under FDA's guidance on additively manufactured devices",
        imw=1, imw_names="Xtant Medical (based in Belgrade, Montana): Fortilink-TC, a laser-melted Ti6Al4V cage",
        imw_sources="https://xtantmedical.com/?p=4203",
        imw_watch="Highridge (Colorado) and Ortho Development (Utah) not confirmed for printed cages",
    ),
    dict(
        id="I2-acetabular-shell", field="medical-implants",
        title="Porous acetabular shell (cementless hip cup)",
        rep_slug="stryker-trident-ii-tritanium-acetabular-shell",
        heading="2. Porous acetabular shell (cementless hip cup)",
        units=(100_000, 250_000), price=(1_000, 2_000), value_flag="E",
        value_basis="100,000-250,000 printed shells a year in the US at $1,000-2,000 for the shell alone (both field "
                    "estimates)",
        leverage=3, leverage_why="a mature printed product; gains are in porous-structure qualification and cost",
        lab_note="Ti-6Al-4V ELI; FT-1 prints a full-size piece of the shell",
        qual_difficulty=3, qual_why="510(k) with predicates",
        imw=0, imw_names="", imw_sources="", imw_watch="none confirmed",
    ),
    dict(
        id="I3-patient-specific", field="medical-implants",
        title="Patient-specific implant (talus replacement, CMF plates and meshes)",
        rep_slug="kls-martin-ips-implants-mandibular-reconstruction",
        heading="3. Patient-specific implant (talus replacement, CMF plates and meshes)",
        units=(500, 8_000), price=(10_000, 25_000), value_flag="X",
        value_basis="500-8,000 implants a year (8,000 is the HDE cap per indication, sourced; 500 is our floor) at "
                    "$10,000-25,000 each (field estimate)",
        leverage=5, leverage_why="every part is a new geometry, so qualification is the product",
        lab_note="CP Ti and Ti-6Al-4V; the plate prints whole at full size on FT-1",
        qual_difficulty=4, qual_why="HDE for the talus devices; patient-matched design envelopes",
        imw=1, imw_names="Paragon 28 (Englewood, Colorado; now part of Zimmer Biomet): holder of HDE H200001 for the "
                         "printed Patient Specific Talus Spacer (2021)",
        imw_sources="https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfhde/hde.cfm?id=H200001 ; "
                    "https://paragon28.com/?p=12695",
        imw_watch="",
    ),
    # ------------------------------------------------------------------ medical-instruments (issue 580, PR 619)
    dict(
        id="T1-dental-framework", field="medical-instruments",
        title="Laser-melted CoCr dental frameworks",
        rep_slug="eos-cocr-sp2-dmls-molar-coping",
        heading="Anchor 1. Laser-melted CoCr (and Ti) dental frameworks",
        units=(1_000_000, 5_000_000), price=(20, 60), value_flag="X",
        value_basis="1-5 million printed frameworks a year in the US (field estimate) at $20-60 for the printed metal "
                    "unit (our estimate; no coping-only price is public, metal is cents to a dollar a unit)",
        leverage=3, leverage_why="a new alloy sells on process benefits and regulatory comfort, not raw cost",
        lab_note="CoCr is outside the four families, but copings print whole at full size on FT-1",
        qual_difficulty=2, qual_why="class II, exempt from 510(k) subject to 872.9 (a new composition may need a "
                                    "pre-submission)",
        imw=0, imw_names="", imw_sources="",
        imw_watch="about 340 dental labs in the region (IBISWorld's 4,375 US labs x the region's 7.7 % population "
                  "share, our estimate); none found that advertises printed CoCr",
    ),
    dict(
        id="T2-steel-instrument", field="medical-instruments",
        title="Steel surgical-instrument parts",
        rep_slug="tudelft-bite-printed-2dof-laparoscopic-gripper",
        heading="Anchor 2. Steel surgical-instrument parts (17-4PH, 316L, martensitic grades)",
        units=(1_000, 30_000), price=(50, 500), value_flag="X",
        value_basis="10-30 printed designs a year (our estimate) x hundreds to a thousand items each (field estimate) "
                    "at tens to hundreds of dollars each (field estimate, $50-500 here)",
        leverage=3, leverage_why="lighter or patient-matched instruments; low volume, high mix",
        lab_note="316L and 17-4PH; the gripper prints whole at full size on FT-1",
        qual_difficulty=1, qual_why="manual surgical instruments are class I and 510(k)-exempt",
        imw=0, imw_names="", imw_sources="",
        imw_watch="JawsTec, an Idaho service bureau whose marketing lists 17-4PH and medical device clients in "
                  "Colorado, and Precision Additive (Englewood, Colorado), adding laser powder bed fusion; neither "
                  "is tied to surgical instruments",
    ),
    dict(
        id="T3-vet-tta-cage", field="medical-instruments",
        title="Porous titanium veterinary TTA cages",
        rep_slug="rita-leibinger-tta-rapid-cpti-porous-cage",
        heading="Anchor 3. Porous titanium veterinary TTA cages",
        units=(45_000, 75_000), price=(130, 700), value_flag="E",
        value_basis="45,000-75,000 TTAs a year in the US (field estimate) at $130-700 per cage (the field's two "
                    "retail points, $128.99 and about $718)",
        leverage=3, leverage_why="a small market where TPLO dominates; a porous cage that fuses faster is the gain",
        lab_note="CP Ti; FT-1 prints the cage at 0.94x or as a full-size piece",
        qual_difficulty=1, qual_why="veterinary devices need no FDA premarket review",
        imw=1, imw_names="Colorado State University veterinary teaching hospital (publishes TTA work)",
        imw_sources="field file, Anchor 3, Who to approach for an LOI",
        imw_watch="purchasing not confirmed",
    ),
]


# lab fit, family and atomizer parts: (family, atomizer, ANCHORS.md line, what the field file says there)
LAB_FIT = {
    "M1-cuni-fittings": (0, 1, 236, "The atomizer can make CuNi 70/30 and 90/10 powder"),
    "M2-valve-bodies": (1, 1, 308, "The atomizer can make the nickel and duplex powders"),
    "M3-aluminum-spares": (1, 1, 375, "The atomizer can make the Al-Mg-Sc/Zr powders for the alloy campaign "
                                      "(aluminum needs care in atomization)"),
    "D1-steel-tools": (1, 1, 85, "a natural route to small lots of 17-4PH and low-alloy steel powders"),
    "D2-powertrain-impeller": (1, 1, 144, "a natural extension of the atomizer and Bayesian-optimization alloy work"),
    "D3-repair-powders": (1, 1, 211, "the strongest fit of the three anchors: small lots of substrate-matched "
                                     "repair powders"),
    "N1-debris-filter": (1, 1, 86, "nickel powder, which the lab's atomizer can make in small lots"),
    "N2-irradiation-capsule": (1, 1, 143, "an easy custom lot for the atomizer"),
    "N3-obsolete-spares": (1, 1, 209, "The atomizer can make matched lots for an equivalency study"),
    "F1-divertor-target": (0, 0.5, 118, "the atomizer could likely make CuCrZr or Cu-Cr-Nb powders (est.; not "
                                        "checked). Tungsten is beyond both"),
    "F2-blanket-steel": (1, 0.5, 181, "within the lab's steel work and its atomizer's reach (est.)"),
    "F3-hts-coil-frame": (1, 0.5, 231, "atomizer could make small batches of aluminum alloys designed for "
                                       "cryogenic service (est.)"),
    "E1-h2-burner": (1, 1, 73, "The atomizer can make small lots of a custom nickel alloy for a burner-rig trial"),
    "E2-cooled-vane": (1, 1, 125, "The atomizer makes the candidate alloys in kilogram lots"),
    "E3-sour-valve-trim": (1, 1, 192, "The atomizer can make 718 variants with tighter niobium and carbon control"),
    "I1-interbody-cage": (1, 0.5, 63, "if the atomizer can melt reactive titanium cleanly (to be confirmed)"),
    "I2-acetabular-shell": (1, 0.5, 111, "ELI-grade titanium powder with controlled oxygen (the same reactive-"
                                         "titanium caveat as line 63)"),
    "I3-patient-specific": (1, 0.5, 162, "Small custom lots for per-patient alloys are not needed. The atomizer's "
                                         "role is powder-lot qualification data"),
    "T1-dental-framework": (0, 0.5, 152, "refractory W and Mo raise the superheat needed and make composition "
                                         "control the question (atomizer difficulty: medium)"),
    "T2-steel-instrument": (1, 1, 293, "stainless steels and 420 are the easy end of the atomizer's range"),
    "T3-vet-tta-cage": (1, 0, 426, "titanium is the hard case: oxygen and nitrogen pickup (atomizer difficulty: "
                                   "high)"),
}
assert set(LAB_FIT) == {a["id"] for a in ANCHORS}
