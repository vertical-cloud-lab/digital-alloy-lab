# Three candidate anchor parts: defense and land

Issue 575. An anchor part is a real, cataloged part that stands for a class of demand the lab could serve. Each one
below gives:
- who buys parts of its kind;
- rough annual volume and price;
- what a new alloy or faster qualification would change;
- how it fits the lab's own tools: FT-1 (the desktop LPBF printer: AlSi10Mg first, then 316L), the ultrasonic
  atomizer (small powder lots of new compositions) and the aluminum, steel, nickel and titanium alloy work.

Numbers with a source tag come from the catalog rows' sources (listed at the end). Numbers marked **(est.)** are our
estimates, to be checked before anyone relies on them.

The field's pattern frames all three. The parts are rarely limited by alloy performance. They are limited by
technical data, by qualification, and by who may approve a part:
- **Who approves:** TACOM and Marine Corps Systems Command engineering, the depots' own engineering, or a field
  commander for temporary use.
- **What the money buys:** availability (weeks instead of months or years), not a cheaper part.

## 1. Small steel tools and vehicle spares through the Army's AM routes: the M249 sight adjustment tool

**The part.** The M249 sight adjustment tool is a stainless T-handle armorer's tool, printed at Rock Island Arsenal
JMTC ([PRINT_FIRST #1](PRINT_FIRST.md), [model](ria-jmtc-m249-sight-adjustment-tool/RECONSTRUCTION.md)).
- It was the Army's first AM part qualified and provisioned for unit ordering, through TACOM's five-step process
  (identify, certify, print, qualify, deliver).
- About 50 were printed for qualification by armorers at Fort Benning [A1].

Siblings in the catalog:
- **The Marine Corps' MTVR/LVSR steering wheel removal device:** binder-jetted 17-4PH, approved as a "green bin"
  item for any unit to make, 36 per batch [A2].
- **TACOM's Battle Damage Repair and Fabrication (BDRF) parts:** more than 50 lines approved for temporary use, in
  titanium and steel, including an M88 actuating arm that outperformed the original in key tests [A3].
- **Rock Island's M113A3 fuel shut-off arm:** printed by LPBF in a 2025 trial.
- **Two more BDR&F parts from Rock Island's AM Center of Excellence,** both modeled from DVIDS photos: an eye link
  rod marked with its TACOM part number, and a four-lug bearing cover with a machined spigot. Both are cut as
  full-size FT-1 pieces ([eye link rod](ria-jmtc-bdrf-tacom-12505999-004-am-eye-link-rod/RECONSTRUCTION.md),
  [bearing cover](ria-jmtc-bdrf-four-lug-bearing-cover/RECONSTRUCTION.md)).
- **An allied army doing the same by LPBF:** the Finnish Defence Forces printed five MT-LB spares (a fastener, a
  rear-door handle, a hatch retainer, a fuel-valve handle and a pulley) in maraging or stainless steel, examined
  them and installed them on the vehicle. A batch of 20 fasteners took 33 h to print with no supports [A15]. These
  are the closest match in the catalog to what FT-1 does: small steel spares, made by LPBF.

**Customers.**
- **Approvers:** TACOM, through its Integrated Logistics Support Center for provisioning and its engineering support
  activities (DEVCOM Armaments Center, the Ground Vehicle Systems Center).
- **Makers:** Rock Island Arsenal JMTC (the Army's organic AM center), the Marine Corps' Advanced Manufacturing
  Operations Cell, and DLA, which manages and buys most consumable spares.
- **Users:** the depots and field maintenance units, and allied armies that run the same vehicles (the British
  Army's REME and the Australian Army appear in this catalog). Divisions are starting to buy small LPBF printers:
  in March 2026 the 1st Armored Division's Iron Foundry at Fort Bliss showed an Xact Metal XM200G, a small-format LPBF
  machine of the class FT-1 belongs to, producing vehicle parts [A20].
- **Design authorities:** the vehicle makers (GDLS, BAE Systems, Oshkosh), whose drawings control most of these
  parts.

**Volume and price.**
- **Candidate pool:** the Army assessed more than 40,000 ground-vehicle parts and built more than 600 CAD models for
  on-demand fabrication [A4]. TACOM screened about 1,700 AM candidates, including more than 100 for the Abrams [A5].
- **Per part:** tens to a few hundred pieces a year for a hand tool or small spare **(est.)**, from the M249 tool's
  50-piece qualification lot and the MTVR tool's 36-piece batches.
- **Price:** about $50 to $500 per small printed steel part **(est.)**. Two prices are sourced:
  - each binder-jetted MTVR tool costs about $65 [A24];
  - a regiment at a California training base printed a driver's night-vision hatch plug, a vehicle part no longer
    made, in 17-4PH on a Markforged Metal X for $800. Reproducing the old part would have cost roughly $10,000 and
    taken 3 months (the vendor's figures) [A25].
- **The real value is lead time.** The MTVR tool replaced a slide hammer with a 25-day lead time that often broke
  the wheel [A2]. The M249 tool was sold only inside a larger kit [A1].

**What a new alloy or faster qualification changes.** Alloy performance is not the limit here. 316L and 17-4PH
already match most of these tools and brackets. What limits them is that each part goes through an engineering
review, a technical data package and its own tests.
- **Faster qualification:** a process-qualified LPBF route in 316L and 17-4PH, with a shared property database,
  would let an engineering support activity approve a similar part by comparison rather than by testing it from
  scratch. That would move BDRF temporary-use parts to provisioned items much faster.
- **The Army is already pushing on this.** In March 2026 it reported that TACOM had qualified 61 parts in 57 days,
  against a goal of 60 in 60, and set 425 parts in 12 months as the next goal. The article does not say how many
  of them were printed, or in what [A18]. In May 2026 Army Materiel Command, now the Army's lead integrator for
  advanced manufacturing, put the backlog to qualify a part at more than 1,000 days. Attendees of its planning
  session estimated that its process changes "would accelerate parts qualification by 60%" [A19].
- **A new alloy matters only for low-alloy steel originals:** parts that were 4140 or 4340-class forgings or
  castings, which common AM steels don't match after heat treatment. That leads to anchor 2.

**Lab fit.**
- **FT-1:** strong. It prints the M249 tool whole, at full size, in 316L, the tool's own alloy family. Most of this
  class fits its beds whole or as full-size pieces.
- **Atomizer:** a natural route to small lots of 17-4PH and low-alloy steel powders for parameter qualification.
- **Process-parameter work:** the lab's qualification work (Bayesian optimization of process parameters, and
  transfer across machines) is close to what an engineering support activity asks a new supplier to show.
- **The gap:** the lab is not a production shop, and the drawings belong to TACOM or the vehicle makers.

## 2. High-strength steel rotating parts in the Abrams powertrain: the M1A1 air-cleaner impeller

**The part.** The Marine Corps had the M1A1 Abrams' air-cleaner dust-scavenging impeller printed in stainless steel
([PRINT_FIRST #3](PRINT_FIRST.md), [model](usmc-m1a1-abv-air-cleaner-impeller/RECONSTRUCTION.md)).
- It logged about 100 hours on tanks in 2018 and 2019, and a qualification data package followed with JHU APL and
  DLA [A6].
- The lead time fell from "six to 10 months" to "less than a week" [A6].
- An earlier printed impeller fan for the Assault Breacher Vehicle replaced a part that cost "more than $1,500" and
  took months [A7].

Its sibling is ARL's AF-96 impeller fan for the Abrams powertrain:
- printed in AF-96, a high-strength Air Force steel that ARL called "about 50 percent stronger than anything
  commercially available";
- a printed proof of concept that ARL said is "not a qualified part" [A8];
- intended for erosive sand-and-dust service, with a harder surface as a design goal [A4];
- its model is generic (grade D), but a full-size [hub slice](arl-m1-abrams-af96-turbine-impeller-fan/print/hub-slice-108x47x11.png)
  (108 x 47 x 11 mm: the keyed bore and the inclined blade roots) is cut for FT-1, as a first geometry for an
  AF-96-like powder from the atomizer.

An aluminum sibling shows the same route working under fatigue. Under the Ground Vehicle Systems Center's AM of
Critical Components project, Eaton redesigned a vane-pump port and pressure plate (P/N 859339) for LPBF in
AlSi10Mg, with a cold-sprayed tungsten carbide face. It replaced a wrought, machined plate, and the first one ran
141,246 low-cycle fatigue cycles from 0 to at least 2,000 psid with no crack [A16]
([model](eaton-gvsc-amocc-lpbf-alsi10mg-vane-pump-port-pressure-plate-859339/RECONSTRUCTION.md), grade D). It is
FT-1's own alloy and process.

**Customers.**
- **Program and depot:** the Abrams program office and TACOM; Anniston Army Depot, which overhauls the AGT1500 and
  the powertrain.
- **Engine maker:** the AGT1500's maker, as design authority for engine parts.
- **Allied Abrams operators.**
- The same pattern holds for the other tracked fleets in this catalog (Bradley, M113, CV90).
- **Not the Marine Corps any more.** The Marine Corps, which had the impeller printed, gave up its tanks under Force
  Design 2030 and transferred more than 400 of them to the Army [A13]. The US customer for Abrams spares is now the
  Army.

**Volume and price.**
- **Volume:** one impeller per tank. The Army has 16 armored brigade combat teams (11 active, 5 National Guard),
  each with 87 Abrams [A21]: about 1,400 tanks in brigades, before training, depot and prepositioned stocks and
  allied fleets. Dusty deployments wear impellers fastest, so hundreds of pieces a year fleet-wide is plausible
  for a wear part **(est.)**.
- **Price:** the sourced figure is above $1,500 per conventionally supplied impeller [A7]. The printed part cost
  about a third as much, in a third of the time [A7], though a later account calls the printed impeller "a more
  expensive alternative" [A6].

**What a new alloy or faster qualification changes.** Here the alloy matters.
- **Erosion life:** sand-laden air erodes impellers. A printable hard steel, AF-96 or another low-alloy martensitic
  steel tuned for LPBF, would lengthen erosion life. So would a graded or hard-faced surface.
- **Qualification:** these are rotating parts, so it needs fatigue, balance and erosion data. An alloy that arrives
  with a qualified erosion and fatigue database shortens every later part's path.
- **The AGT1500's hot section:** the catalog lists the Army's DED repairs of its turbine rotors and nozzle, which
  are Inconel 713 [A26]: nickel superalloy territory.

**Lab fit.**
- **Steel alloy work:** strong. It is a natural extension of the atomizer and Bayesian-optimization alloy work:
  screening printable martensitic and AF-96-like compositions on small powder lots.
- **FT-1:** prints full-size blade slices of this impeller in 316L ([print piece](usmc-m1a1-abv-air-cleaner-impeller/print/blade-slice-108x47x11.png))
  as erosion and geometry coupons.
- **Nickel work:** fits the turbine-side repairs. The field's one nickel part that FT-1 can test at full size is
  hypersonic ground-test hardware, not powertrain: the University of Virginia's Inconel 718 scramjet flameholder
  insert ([PRINT_FIRST](PRINT_FIRST.md) #5).
- **The gap:** making whole rotating parts needs a larger printer and balance testing.

## 3. Depot repair powders for housings, actuators and armor: the Anniston M1 final drive saddle

**The part.** In 2019 the saddle, a housing in the M1 Abrams final drive, was the only part Anniston Army Depot had
approved for laser powder DED repair [A9]. The process: test the worn part against the specification, rebuild it
with powder fed through a nozzle and fused by a laser, then machine and measure it
([model](anad-m1-final-drive-saddle-laser-repair/RECONSTRUCTION.md)).

**Approval.** For each part, the depot runs tensile and wear tests to standards and sends the results to TACOM LCMC,
which must approve the change before the repair is used [A22] (stated in 2010 for the depot's new POM laser powder
machine). The depot's Turbine Engine Value Stream was already reclaiming engine parts with a LENS laser powder
machine by 2010 [A22]. Those repairs, on turbine parts that could not be repaired before, saved about $6 million in
their first year [A23]. A 2023 review shows four AGT1500 parts the Army has repaired this way, with each part's
alloy and cost [A26]:
- the 3rd- and 4th-stage turbine rotors, in Inconel 713: under $2,000 to repair, against $8,297 and $5,485 new;
- the 2nd-stage nozzle, in Inconel 713: under $2,250, against $6,032 new;
- a compressor stator, in 321 stainless steel: under $300, against $910 new.

Its siblings are cold spray repairs at Letterkenny and Red River:
- **HIMARS cab roof:** repaired in about a week for under $2,000, against $750,000 and more than a year out of
  service for a replacement [A10].
- **Bradley 25 mm gun mount:** a cold spray repair costs about $1,000, against more than $25,000 for a new mount
  [A11].
- **Letterkenny ball screw actuator:** its damaged chromium plating was replaced with a cold spray deposit.
- **Letterkenny's program totals:** 13 parts repaired, $6 million in direct savings for $82,000 invested [A12].
- **Stryker armor:** ARL repaired corrosion in high-hard steel armor panels with chromium carbide-nickel powders
  made to its military specification. Against armor-piercing rounds, the repaired 12 x 12 in panels reached 98 to
  108 % of the pristine panel's V50. The only approved repair had been to cut out and weld in a whole panel. The
  authors estimate about $2,500 in expendables per panel, under $15,000 with equipment and inspection, against
  about $4 to 5 million for a Stryker scrapped as too costly to repair [A17]
  ([model](arl-stryker-hh-armor-panel-cold-spray-repair/RECONSTRUCTION.md), grade B).

**Customers.**
- **Users:** the Army depots (Anniston, Letterkenny, Red River, Tobyhanna, Sierra) and National Guard field
  maintenance (the Tennessee Guard's field cold spray work is in this catalog).
- **Specifications:** ARL, which wrote the military specifications for the cold spray process and powders [A12].
- **Approvers:** TACOM and AMCOM.
- **Allied depots.**
- The product is powder and a qualified repair procedure, not a printed part.

**Volume and price.**
- **Value per repair:** thousands to hundreds of thousands of dollars (sourced above). On the AGT1500's turbine
  parts, a repair costs under $300 to under $2,250, against $910 to $8,297 new [A26].
- **Powder use:** tens to a few hundred kilograms per depot per year **(est.)**, at roughly $50 to $300 per kg for
  qualified repair powders **(est.)**.
- **The economics:** a small powder market whose value lies almost entirely in the repairs it enables.

**What a new alloy or faster qualification changes.** Each new repair needs a powder matched to its substrate:
- cast housings such as the saddle (its alloy is not published);
- 4340-class actuators at 40 to 44 HRC (Letterkenny);
- aluminum and high-hard armor (the HIMARS cab);
- nickel superalloy turbine parts: the AGT1500's rotors and nozzle are Inconel 713 [A26].

ARL's specified powders (its WIP bond and wear coats) cover some of these. A matched powder with qualification data
(bond strength, porosity, fatigue debit) adds repairs depot by depot. Faster qualification is the real lever: in
2019 Anniston had approved just one part for its DED process [A9]. Each new part needs its own tensile and wear
data before TACOM approves it [A22], so a powder that arrives with that data shortens every approval.

**Lab fit.**
- **Atomizer:** the strongest fit of the three anchors. It can make small lots of substrate-matched repair powders:
  aluminum alloys for cold spray, and low-alloy and stainless steels for DED.
- **Repair processes:** the lab's custom DED work bears directly on the process side.
- **FT-1:** makes repair-substrate coupons (each part's `section_suggestion` gives one).
- **Aluminum work:** applies to aluminum armor and cab repairs.
- **Nickel work:** applies to the AGT1500's Inconel 713 turbine parts, which the Army already repairs by laser DED
  [A26].
- **The gap:** repair qualification runs through each depot's materials laboratory, so it needs a depot partner.

## For the next wave: market, letters of intent and digital twins

What each anchor gives the later wave to start from. The organizations are where the catalog's sources place the
demand and the approval. They are named as organizations only, and none has been contacted.

**If only one goes first, we'd start with anchor 1.**
- The real part fits FT-1's bed whole and at full size, and FT-1's second powder (316L) is the tool's own alloy
  family.
- Its approval route is moving now: TACOM's qualification push set a goal of 425 parts in 12 months [A18].
- Anchor 3 fits the atomizer best, but it needs a depot partner and its materials laboratory.
- Anchor 2 needs an alloy campaign before there is a part to offer.

| | 1. Small steel spares (M249 tool) | 2. Powertrain parts where the alloy matters (impeller) | 3. Depot repair powders (final drive saddle) |
|---|---|---|---|
| **Market questions** | How many AM part lines TACOM and the Marine Corps have approved, and each line's yearly demand (DLA's demand history) | Yearly demand for Abrams-family impellers and fans across the Army and allied fleets, and what an hour of erosion life is worth | Repairs per year at each depot, and the powder each repair uses (Anniston's turbine-part laser repairs alone saved about $6 million in their first year [A23]; per AGT1500 part, a repair costs under $300 to under $2,250 against $910 to $8,297 new [A26]) |
| **Letter-of-intent targets** | RIA-JMTC's Advanced Manufacturing Center of Excellence; TACOM's Integrated Logistics Support Center; DEVCOM Armaments Center and GVSC as engineering support activities; the Marine Corps' Advanced Manufacturing Operations Cell | PM Abrams and TACOM; Anniston Army Depot; DEVCOM GVSC and ARL | DEVCOM ARL's cold spray work; Letterkenny, Red River and Anniston Army Depots; PM Stryker and TACOM engineering, for the armor panel repair; National Guard field maintenance shops |
| **Digital-twin campaign** | 316L and 17-4PH by LPBF: predict, then measure, distortion, flatness and hole position on the M249 tool and the MTVR strip, with tensile and hardness coupons from the same plates | Screen printable martensitic and AF-96-like steels (phases, hardness, printability) on atomizer lots, with erosion and fatigue as the targets | Substrate-matched powders from the atomizer: predict, then test, bond strength and porosity on 4340 at 40 to 44 HRC, the substrate of ARL's lug-shear test for the Letterkenny actuator repair (28 ksi) [A14], plus the tensile and wear tests TACOM asks of each depot repair [A22] |
| **First FT-1 piece** | the M249 tool, whole ([PRINT_FIRST](PRINT_FIRST.md) #1); then the BDR&F bearing cover's lug strip and the Finnish MT-LB fastener's back wall, both full size | the impeller's blade slice (#3), ARL's AF-96 fan hub slice, and the Eaton port plate's pressure-face strip in AlSi10Mg | each repair part's `section_suggestion`, as a substrate coupon |

## Sources

- [A1] US Army, "Army completes first additive manufacturing provisioned part" (2020-07-31):
  https://www.army.mil/article/237746/army_completes_first_additive_manufacturing_provisioned_part
- [A2] Marine Corps Systems Command via DVIDS, "Marines create innovative vehicle maintenance tool using additive
  manufacturing" (2021-06-15): https://www.dvidshub.net/news/398995
- [A3] US Army (2025-04-30): https://www.army.mil/article/284278 ("more than 50 different lines of approved
  temporary use parts"; "using titanium and steel")
- [A4] P. G. Stavropoulos, H. Bikas and F. Stamatopoulos, "Additive manufacturing in defense: applications and
  implementation framework for smaller nations", J. Manuf. Mater. Process. 10:428 (2026),
  https://doi.org/10.3390/jmmp10100428 (pages 7-9, as summarized in this field's Edison searches under `edison/`)
- [A5] P. Dominonni, "Additive manufacturing as an architecture of sustainment sovereignty" (SSRN, 2026),
  https://doi.org/10.2139/ssrn.7592739, as cited in [`edison/qualification-approval/answer.md`](edison/qualification-approval/answer.md)
  (the candidate count traces to SAE 2024-01-3928, which was not obtainable in full text)
- [A6] DVIDS, "3D printed impeller enhances readiness of Corps' main battle tank" (2019-04-04):
  https://www.dvidshub.net/news/316878
- [A7] DVIDS, "Shaping the future of 3-D printing" (2017-11-27): https://www.dvidshub.net/news/256573
- [A8] US Army (2019-03-12): https://www.army.mil/article/217861
- [A9] US Army, "ANAD using additive remanufacturing to bring parts back to specification" (2019-09-05):
  https://www.army.mil/article/226714
- [A10] Breaking Defense (2022-09-06): https://breakingdefense.com/?p=18038
- [A11] US Army, "Army develops cold spray technology to repair Bradley gun mounts" (2019-08-21):
  https://www.army.mil/article/225994
- [A12] US Army, "OIB Modernization in Action: The Impact of Cold Spray" (2025):
  https://www.army.mil/article/291282/oib_modernization_in_action_the_impact_of_cold_spray
- [A13] Marine Corps Systems Command, "Force Design 2030: Divesting to meet the future threat" (2021):
  https://www.marcorsyscom.marines.mil/News/Article/2856751/force-design-2030-divesting-to-meet-the-future-threat/
- [A14] Army Research Laboratory, "Cold Spray Technology and Experience in Army Applications" (briefing,
  Distribution A, hosted by the US NRC, 2020-12-07): https://www.nrc.gov/docs/ML2033/ML20339A653.pdf
- [A15] "Supporting military maintenance and repair with additive manufacturing", Journal of Military Studies
  11(1): 23-36 (2022), National Defence University (Finland) and Aalto University: https://doi.org/10.2478/jms-2022-0003
- [A16] NCMS for DEVCOM GVSC, "Additive Manufacturing of Critical Components - Phase II, Final Report" (project
  142094, CTMA program, Distribution Statement A, 2024-11):
  https://ncms.org/wp-content/uploads/2025/08/142094-AM-of-Critical-Components-II-Final-Report-OPSEC9316.pdf
- [A17] ARL with VRC Metal Systems, "Structural Repair for Stryker HH Steel Body Panels Using Cold Spray" (GVSETS
  2019; reissued as SAE Technical Paper 2024-01-3814): https://doi.org/10.4271/2024-01-3814
- [A18] US Army, "Printing the future fight: Army overhauls supply chain with advanced manufacturing" (2026-03-31):
  https://www.army.mil/article/291473
- [A19] US Army, "Army accelerating parts qualification as AMC designated advanced manufacturing lead integrator and
  lifecycle manager" (2026-05-18): https://www.army.mil/article/292565
- [A20] 1st Armored Division via DVIDS, image 9588059 (2026-03-26):
  https://www.dvidshub.net/image/9588059/1ad-dsb-hold-tour-smart-motor-pool-and-iron-foundry
- [A21] Congressional Research Service, "The Army's M-1E3 Abrams Tank Modernization Program", In Focus IF12495
  (updated 2025-12-15): https://www.congress.gov/crs-product/IF12495 ("the Active Component (AC) has 11 ABCTs, and
  the Army National Guard (ARNG) has 5 ABCTs"; "Each ABCT has 87 M-1 Abrams tanks")
- [A22] US Army, "DEQ uses new machine to reclaim parts at ANAD" (2010-12-21):
  https://www.army.mil/article/49780/DEQ_uses_new_machine_to_reclaim_parts_at_ANAD (read from the
  [Internet Archive copy](http://web.archive.org/web/20151026092027/http://www.army.mil/article/49780/DEQ_uses_new_machine_to_reclaim_parts_at_ANAD/);
  "each time DEQ is approached with a potential part alteration it must be approved by TACOM Life Cycle Management
  Command before being implemented"; "DEQ must perform tensile and wear testing and submit results to TACOM LCMC";
  the depot's Turbine Engine Value Stream uses a LENS machine "to reclaim engine parts")
- [A23] NCMS, "Laser Engineering Net Shaping Solutions (LENS) for Commercial and Defense Manufacturing Repair and
  Overhaul Applications - Phase I", CTMA Project 140209 (undated project summary, posted 2021-02-05):
  https://ncms.org/?p=29936 ("Anniston saved approximately $6M the first year repairing various turbine components
  previously unreparable")
- [A24] ASME, "3D Printing Steers Marines toward Innovation" (2021-08-24):
  https://www.asme.org/Topics-Resources/Content/3D-Printing-Steers-Marines-toward-Innovation (the MTVR/LVSR steering
  wheel removal tool's cost per printed tool)
- [A25] Markforged, "Staying Ahead with Durable, Versatile Parts on Demand", U.S. Army customer success story (vendor
  case study, 2021-05-27; its file name names Fort Irwin's National Training Center):
  https://www-objects.markforged.com/craft/common/Fort-Irwin-National-Training-Center-MF-Customer-Story.pdf ("the
  regiment printed the hatch plug in Markforged Onyx material for $230, and then another using 17-4PH Stainless Steel
  on the Metal X for $800"; "would cost roughly $10,000 to reproduce, not to mention the 3-month lead time")
- [A26] Systemy Logistyczne Wojsk 58, "Additive manufacturing in military using" (2023-09-30; CC BY-NC-SA 4.0):
  https://doi.org/10.37055/slw/175936 (open full text:
  [PDF](https://slw.wat.edu.pl/pdf-175936-97382?filename=Additive-manufacturing-in.pdf)). Its Fig. 4, "Example:
  US Army repair of components from Honeywell AGT 1500 gas turbine engine", credited to an Optomec presentation
  (Prague, April 2023), tables each part's material, new cost, repair cost and saving per part (over 75 % for
  the 3rd-stage rotor, over 60 % for the others); the figures above are read from it
