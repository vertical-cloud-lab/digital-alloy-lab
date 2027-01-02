# Defense, land and munitions: metal AM reference parts

Issue [575](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/575). It is one of seven fields opened
from issue [569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569); the siblings are:
- maritime and Navy (574);
- nuclear fission (576);
- fusion (577);
- power generation and other energy (578);
- medical implants (579);
- medical instruments (580).

This folder is a catalog of real metal additively manufactured parts used by land forces: in service, approved,
field-trialed, or in qualification testing, by any process. For each part it records:
- its role in its system and what it has to withstand;
- how it was qualified, and who approves it (the `regulator` column);
- its material and its sources.

Each part that may be reconstructed has a graded CadQuery model, so the lab can print its own test versions on FT-1
([`desktop-lpbf/fast-track/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/claude/desktop-lpbf-fast-track/desktop-lpbf/fast-track)).

The method, tools and grading follow
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
at commit [`561a5fa`](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts/tree/561a5fa). Parts
already in that catalog are left out here.

**Sources.** Every source is public, and copyrighted photos are linked, not copied. Many news and agency pages refuse
the runner. Those were read from their Internet Archive copies where one exists, from DVIDS, which carries many
Army and Air Force stories in full, or through a browser on a university network (the lab's Pi tunnel: marines.mil,
dla.mil, aftc.af.mil, metal-am.com and SIG's pages), and the source's note says so. SAGE's journal site answered
with a bot check, so the 2026 MT-LB follow-up paper is read only through Edison's excerpts. The few still marked
as read through a search summary have no archived copy, or their copy holds only the page frame.
Edison searches (`edison/`) found leads; each part's facts come from the primary or press sources the row cites.
No cell rests on an Edison summary alone. The last one, the standards of WIWeB's paper, now cites the paper itself,
through its open copy in the University of the Bundeswehr Munich's repository (its publisher refuses the runner).
On 2026-12-18 every stored quote was checked against its source, after eight reworded or paraphrased ones were
replaced with the page's own words. `check_quotes.py --archive` finds 466 of the 543 word for word: 346 on the
live page and 120 in the copy that [`quote_archive.csv`](quote_archive.csv) lists for a page that refuses the
runner or holds no full text (an Internet Archive snapshot of the same page, or the open full text behind a DOI
or repository landing page). The same matching finds all 45 quotes from the 2022 MT-LB paper in its open-access
PDF, which its new host serves only to browser-like clients, and 10 of the 20 from SAGE's 2026 MT-LB paper in the
excerpts of its full text that Edison returned (`edison/gap-check-missing-parts/`). The other 10 are in those
excerpts too, split by the paper's second column, and were checked by eye, as was one that spans a page break in
its PDF. Three more were read on the live page through a fetch tool (BAE Systems' spare-parts story and an army.mil
cold spray story). The five from ARL's Stryker armor paper that SAE keeps behind its login match the paper's
public 2019 copy (Distribution A), which the GVSETS symposium's [record page](https://web.archive.org/web/20250120061403/http://gvsets.ndia-mich.org/publication.php?documentID=709)
links (an Internet Archive copy; the site no longer resolves). That PDF isn't listed in `quote_archive.csv`,
because its file name carries an author's name, so they were run through the script's matching by hand. That
leaves three on two pages this check couldn't read: SIG's suppressor brochure, which a script draws in the browser, and
an SME exhibitor page behind a login. Of the 243 web sources cited, four store no quote: a screenshot, Meltio's
defense page (which doesn't name its part), an Elsevier paper the runner can't open, and UPI's story, which refuses the runner and has no usable
archive copy. `check_numbers.py` then compares the numbers each cell attributes to a
source with that source's text. Apart from unit conversions, dates, paywalled full texts and numbers read off a
figure (the AGT1500 repair costs, from a table drawn as an image in the 2023 review's Fig. 4), it found two that
the cited source doesn't state, both fixed: the Jointless Hull machine's print volume now cites the May 2024
article that gives it, and the mortar blast cone's part reduction is given as counts, eight parts to four. The
same reading of `ANCHORS.md` (`--anchors`, plus a fetch tool for the army.mil pages the script can't read) found
one more, also fixed: AMC's May 2026 article has planning attendees estimating that its changes "would accelerate
parts qualification by 60%", which the old text gave as a 60 % cut to the 1,000-day backlog.

<!-- status:begin -->
**Status (2026-12-18):** catalog rows, reconstructions by grade, and catalog-only rows with their reasons are
counted at the top of [`catalog.md`](catalog.md) and [`gallery.md`](gallery.md). No cell is blank: each comes
from the row's own sources, is labeled `(est.)`, or says "not stated in the cited sources", the aerospace
catalog's wording. `qual_data` gives the test evidence the sources report. Where no size or mass is published, a
modeled row gives its reconstruction's, labeled with its grade as an estimate.
- [`PRINT_FIRST.md`](PRINT_FIRST.md) lists the ten parts to print first, with FT-1 pieces cut and ready.
- [`ANCHORS.md`](ANCHORS.md) gives three candidate anchor parts.
- [`context-view/context.png`](context-view/context.png) puts printed spares in place on a tracked vehicle's running
  gear, and [`context-turntable.mp4`](context-view/context-turntable.mp4) circles the same scene (8 s; a half-size
  GIF is below).
<!-- status:end -->

![Turntable of the context view: five printed spares on a schematic tracked vehicle's front running-gear corner, with the hull, track, wheels and transmission ghosted](context-view/context-turntable.gif)

## Scope

**Included:**
- ground vehicles and their spares;
- the Army's arsenals and depots (Rock Island, Watervliet, Anniston, Red River, Letterkenny and others);
- expeditionary and field-repair parts, including cold spray, wire-arc and wire-laser DED made in the field;
- munitions;
- hypersonic hardware that is not an aircraft or a launch vehicle (test facility hardware, ground test articles).

**Excluded:** aircraft, helicopter and spacecraft parts, which are in the aerospace catalog, and naval ship parts,
which belong to the maritime field (574). Marine Corps ground vehicles are included.

**Public sources only.** Nothing marked CUI, distribution-limited, ITAR or export-controlled. The catalog names
organizations and companies, but not individual people.

## The weapons rule, and which rows have no model

Munitions and weapons are cataloged from public sources, but only support and sustainment parts are reconstructed:
brackets, housings, tooling, vehicle spares and repairs. Nothing that performs a weapon's function is reconstructed.
Rows without a reconstruction say why in the FT-1 column of [`catalog.md`](catalog.md).

**The weapons rule.** These are cataloged only:
- barrels, receivers, firing and gas-system parts;
- muzzle devices (suppressors, muzzle brakes, the mortar blast cone);
- projectiles and warheads;
- missile skins, antennas and propulsion;
- weapons-laboratory flight test vehicles;
- industry missile ramjets and scramjets.

The Bradley 25 mm gun mount is also cataloged only, under a conservative reading: the gun sits in it, and its bore is
what was repaired.

**No part to draw.** Some rows name no specific part ("about 200 parts", "the components"). Others give no size,
photo or material for the part they name: the Bradley shroud plate and the Patriot mast tube. Fort Irwin's
driver's night-vision hatch plug has a vendor photo and a material (17-4PH), but the photo shows the assembled plug
without saying which of its four components are printed, and nothing in it gives a scale.

**Envelope only.** The Purdue scramjet, a university ground test article, is drawn as an envelope only: its outside
size and a plain duct, with no cooling channels, injectors or combustor shaping.

## Grades

The grades follow FT-1's `FIDELITY.md`, as in the aerospace catalog:

| Grade | Geometry comes from |
|---|---|
| A | the maker's CAD |
| B | a dimensioned drawing, a table of dimensions, or dimensions stated in the text |
| C | photos or figures, scaled from a known dimension |
| D | the stated envelope (or a typical part of its class) and a plausible shape |

Every dimension in a `part.yaml` names its source and its uncertainty. The source is a tag such as `S2 photo`, or
`est.` with the reasoning. Most of this field is grade C or D, because the Army and its suppliers rarely publish
drawings. Photos and the occasional stated mass or size are what set the scale.

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part. The columns are the aerospace catalog's, unchanged, plus `field` (always `defense-land`) and `regulator` (the program, depot or command that approves the part, and the route) |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml`, and warns if a model's source ids point at different pages than its catalog row's |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit and linked sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the ten parts to print first on FT-1, with the reasons and links to the cut pieces |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts: customers, rough volume and price, what a new alloy or faster qualification would change, and the lab's fit |
| [`context-view/`](context-view/) | `context.png`: printed spares from several vehicles placed on a schematic M113-class front running-gear corner, with the hull, track, wheels and transmission ghosted; `context-turntable.mp4` (and a half-size `.gif`) circles the same scene at a fixed zoom, with a 500 mm scale bar. Also `build_context.py`, `placements.json` and `scene.json` |
| `<slug>/` | one folder per reconstructed part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, the model's extents and FT-1 fit), `RECONSTRUCTION.md` (what is known, what was assumed, the grade) and `render.png` (an isometric view and a half section, with a scale bar). `<slug>.step` and `<slug>.stl` are built locally and published in the release zip, not in git |
| `<slug>/print/` | where present, FT-1-sized pieces cut from the model: a preview `.png` and a `.json` with the cut, size, bed and fine features. Their `.step` and `.stl` are in the release zip |
| `make_print_sections.py` | cuts the `print/` pieces; its `SECTIONS` table says which box or whole part each piece keeps, and at what scale |
| `rank_print_candidates.py` | scores every reconstruction for printing first (grade, status, FT-1 fit, material) |
| `make_release_zip.py` | collects every STEP and STL into the release zip and writes `RELEASE_MANIFEST.csv` (file, bytes, sha256) |
| `check_quotes.py`, `quote_archive.csv` | fetches each cited page and checks that every quote in `catalog_source.jsonl` appears in it word for word; with `--archive` it also checks quotes it can't confirm there against the copy `quote_archive.csv` lists for that page (an Internet Archive snapshot, or the open full text behind a landing page) |
| `check_numbers.py` | lists numbers that a catalog cell (or, with `--anchors`, a line of `ANCHORS.md`) attributes to a source but that the source's text doesn't contain (a heuristic: most flags are unit conversions or dates; read each against the source) |
| `_lib/refpart.py`, `_lib/runbuild.py` | shared code copied from the aerospace repository at `561a5fa`: `Dim` records, FT-1 beds and thresholds, the fit search, export, render and the `part.yaml` writer; `runbuild.py` runs builds at most three at a time, each capped at 3 GB. They live in this folder, not in a shared `reference-parts/_lib/`, so the seven field PRs don't collide. Changes: densities for this field's alloys; `export_stl_watertight`, which makes sure every STL is closed (2026-12-18: three models' STLs were open while their STEP solids were valid); and each `RECONSTRUCTION.md` names its STEP and STL instead of linking them, since they are in the release zip, not in git |
| `edison/` | the ten Edison Scientific literature searches behind the catalog (five topic searches, two gap checks, the allied land forces search, the hypersonic ground-test search and a search of university, laboratory and consortium reports): queries, answers, references, artifacts and full trajectories, with e-mail addresses and phone numbers redacted by `scripts/edison_redact.py` |

## STEP and STL files

Every model's STEP and STL, and every print piece's STEP and STL, are in one zip on this repository's draft release
**`reference-parts-defense-land`**: [Releases](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases).
The release is a draft, so only repository members can see it until it is published. Inside the zip, everything
sits under `reference-parts-defense-land/`, with paths matching this folder (`<slug>/<slug>.step`,
`<slug>/print/<piece>.stl`). [`RELEASE_MANIFEST.csv`](RELEASE_MANIFEST.csv) lists every file with its size and
sha256. Every STL is closed (each edge is shared by exactly two triangles), as slicers expect; `_lib/refpart.py`
checks this when it exports. To rebuild locally instead, use CadQuery 2.8:

```bash
python _lib/runbuild.py <slug>            # one part (or several slugs); writes STEP, STL, render, part.yaml
python make_print_sections.py <slug>      # that part's FT-1 pieces, if it has any in SECTIONS
python build_catalog.py && python build_gallery.py
python context-view/build_context.py      # needs the five placed parts built first; also writes the turntable
                                          # (pip install imageio-ffmpeg; --no-animation skips it)
```

## What is in the catalog, briefly

Most public land-defense AM parts are field and depot spares:
- **Cold spray** (SPEE3D's trailer and container printers): Project Convergence 2022, the Australian Army's 2020
  and 2021 field trials (M113 parts, a bulk fuel module hinge and an ASLAV gunner's ratchet), the Tennessee Army
  National Guard and the British Army's REME.
- **Laser DED and cold spray repairs** at Anniston and Letterkenny Army Depots, among them the Army's laser DED
  repairs of AGT1500 turbine rotors and a nozzle in Inconel 713, at under 40 % of a new part's cost.
- **Wire-arc and wire-laser DED:** BAE Systems Hägglunds' Microfactory, the GDELS ASCOD door axis, NP Aerospace's
  Mastiff differential carrier, Nurol Makina's field-trialed connection component, and ORNL's printed Willys Jeep
  bumper.
- **Binder jetting** for the Marine Corps.
- **Bound-metal filament extrusion** (Markforged Metal X) at unit level: a Fort Irwin regiment's 17-4PH driver's
  hatch plug, and the 3rd Maintenance Battalion's weapon parts (cataloged only).
- **Metal Paste Deposition** (Rapidia) at Rheinmetall BAE Systems Land in Telford: a Trojan deck hatch handle, two
  Challenger 3 prototype production parts, and a prototype Land Rover brake pedal printed in four sections and TIG
  welded, all in 17-4PH.
- **Cold spray structural repair of armor:** ARL's repair of Stryker high-hard steel panels, the one grade B
  repair, with ballistic V50 results.
- **A few LPBF and other powder bed parts:**
  - Rock Island Arsenal JMTC's M249 sight adjustment tool, which in July 2020 was the Army's first AM part
    qualified and provisioned for ordering, and its BDR&F eye link rod and bearing cover. Rock Island does not
    name their process; the BDR&F parts look powder-bed made;
  - Rock Island's M113A3 fuel shut-off arm, printed by LPBF;
  - five Finnish Defence Forces MT-LB spares;
  - Eaton's AlSi10Mg vane-pump port plate, LCF-tested under a GVSC-sponsored project;
  - the Bundeswehr WIWeB's AlSi10Mg legacy spares.
- **Hypersonic ground-test hardware:** AEDC Tunnel 9's refractory petal orifice liner, Purdue's full-scale
  scramjet (drawn as an envelope only), and the fuel injector of Purdue Zucrow Laboratories' Mach 5-6 test
  combustor, printed in Hastelloy X by LPBF with Velo3D. Zucrow tested five flow-passage variants of the injector
  in 2022. The University of Virginia's strut-mounted cavity flameholder insert for its direct-connect scramjet
  combustor was printed in Inconel 718 by LPBF on an EOS M290, with hollow cooling volumes behind 1.27 mm skins. It
  held an ethylene flame at Mach 5 flight enthalpy for repeated cycles of up to an hour (2018). It is the field's
  third grade B model: a 2018 dissertation dimensions its flow surface. Industry ramjets and scramjets, missile
  engines, warheads and weapons-laboratory flight test vehicles are cataloged only.

Many qualification details, part numbers and approval documents are not public. The Edison searches in `edison/`
say so explicitly, and the catalog records what is published and labels the rest.

**Allied land forces.** The `edison/allied-land-forces/` search covered 26 countries and NATO programs. Beyond
the parts already cataloged (from Finland, Sweden, the UK, Australia, Germany, the Netherlands, Turkey and Ukraine,
and GDELS's ASCOD), it found only WIWeB's legacy spares and two BAE Systems Hägglunds theses. It found no
public metal AM land-vehicle part for Canada, New Zealand, France, Italy, Spain, Belgium, Poland, the Czech
Republic, the Baltic states, Denmark, Norway, Israel, Japan, Singapore or India. South Korea comes closest: the
Republic of Korea Marine Corps Logistics Group runs a containerized Meltio wire-laser cell to make "discontinued and
hard-to-source components" for its amphibious assault vehicles (KAAV), but no part is named
([3D Printing Industry, April 2025](https://3dprintingindustry.com/news/korean-army-validates-meltio-metal-3d-printing-in-first-asian-deployment-237967/)).
Three things the search found are left out:
- a Hägglunds hydraulic manifold redesigned for LPBF, whose printing was still pending in June 2025;
- a topology-optimized Hägglunds vehicle component from a 2022 thesis, which was never built. The thesis's own
  conclusion says "The goal of this master thesis is to manufacture a specific vehicle component. This has not been
  achieved"; only overhang and bridging test pieces were welded. It was a catalog row until 2026-12-18;
- the Royal Netherlands Army's screening of Fennek, Boxer and jeep parts for its Mali base, whose 14 suitable parts
  were assessed for a polymer printer.

**Other countries, searched by hand (2026-12-18).** Web searches in Spanish, French, Italian and English found no
named metal part for Spain, Japan, France, Italy, Poland or the Canadian Army:
- **Spain:** General Dynamics' Santa Bárbara Sistemas opened a center for printing armored-vehicle spares at Alcalá
  de Guadaíra (Seville) on November 5, 2026. A press column relays Infodefensa's figure of "más de 50 piezas
  validadas" for the Leopardo 2E, Pizarro and Piranha, and a trade association note's metal and polymer components
  from four printing techniques. It names no part and says it found no list of them
  ([Autonocion, November 2026](https://www.autonocion.com/santa-barbara-impresion-3d-sevilla-repuestos-leopard-pizarro-piranha/)).
  The Army's artillery maintenance depot in Valladolid (PCMAYMA) runs a Triditive AMCELL 1400 hybrid cell, which
  has printed "varias piezas de repuesto, tanto en metal como en polímeros" for weapons, none of them named
  ([3Dnatives, February 2022](https://www.3dnatives.com/es/ejercito-espanol-maquina-fabricacion-aditiva-010220222/));
- **Japan:** the Ground Self-Defense Force bought SPEE3D's WarpSPEE3D and XSPEE3D cold spray printers in September
  2023, for parts at the point of need; no part has been named
  ([3DPrint.com, September 2023](https://3dprint.com/303335/japan-ground-self-defense-force-buys-spee3d-metal-3d-printers/));
- **France:** the Army's printed VAB part is a washer-fluid reservoir from a farm of 60 FDM printers, all polymer
  ([3Dnatives, December 2020](https://www.3dnatives.com/armee-terre-ferme-imprimantes-3d-141220203/));
- **Italy, Poland and the Canadian Army:** only reviews and policy papers, with no part.

**Vehicle programs and depots with no public part.** A last gap search on 2026-12-18 (`edison/vehicle-programs-gap/`,
plus searches by hand) found no named metal AM part for any of these:
- **US vehicles:** JLTV, AMPV, M109A7 Paladin, Stryker (beyond ARL's armor repair), FMTV, PLS, ACV, XM30, M10 Booker,
  LAV-25;
- **Allied vehicles:** Leopard 2, PzH 2000, Boxer, Puma, Lynx, Fuchs, Leclerc, VBCI, CAESAR, Griffon, Ajax, Patria
  AMV, K9, K2, Bushmaster, Hawkei, Piranha, Merkava;
- **Depots, arsenals and plants:** Red River, Tobyhanna, Sierra, Pine Bluff, Watervliet, Blue Grass, McAlester,
  Crane, and the Marine Corps' Albany and Barstow plants.
- **An earlier field program:** the Army's Mobile Parts Hospital, container workshops that began making parts in
  Kuwait in 2003 ([StrategyPage, 2003](https://www.strategypage.com/htmw/htlog/articles/20030905.aspx)). Its next
  version added a laser powder deposition cell (LENS) beside the CNC machines
  ([SAE 2005-01-0592](https://saemobilus.sae.org/papers/upgrading-readiness-successes-improvements-mobile-parts-hopital-2005-01-0592);
  [StrategyPage, 2013](https://www.strategypage.com/htmw/htlog/articles/20131109.aspx)). The program's 150,000-plus
  parts are not broken down by process, and no public source names a part it printed rather than machined.
- **Army and Marine Corps announcements, 2020-2026:** a search by hand on 2026-12-18 read TACOM's, AMC's and
  RIA-JMTC's newer articles. They describe programs, not new parts:
  - BDR&F parts in general, four of which beat their OEM counterparts in strength tests
    ([army.mil, April 2025](https://www.army.mil/article/284096));
  - 48,000 secondary items under review ([army.mil, October 2020](https://www.army.mil/article/240134));
  - the Jointless Hull machine, whose 20 x 30 x 12 ft volume could one day print tank hulls
    ([army.mil, May 2024](https://www.army.mil/article/273022));
  - Velo3D's and Divergent's 2026 qualifications as GVSC vendors; Divergent's came through a Complex AM Assembly
    Printing Pilot CRADA for its PBF-LB process, and neither names a part
    ([Metal AM, February 2026](https://www.metal-am.com/divergent-technologies-qualified-for-us-army-ground-vehicle-parts-production/));
  - the II MEF Innovation Campus's 2025 output, which included "Amphibious Combat Vehicle washers, Joint Light
    Tactical Vehicle parts, radio dust covers and communication system brackets", with no material or process
    stated ([Metal AM, April 2026](https://www.metal-am.com/2nd-marine-logistics-group-earns-am-education-award/));
  - container vent replacements printed by the 10th Mountain Division's 10th Brigade Support Battalion, with no
    material stated
    ([3DPrint.com, October 2024](https://3dprint.com/313711/us-army-sends-digital-spares-to-soldiers-in-combat-sets-sights-on-expanding-tactical-edge-3d-printing-capabilities/));
  - DEVCOM Armaments Center's printing with 3rd Maintenance Battalion at Valiant Shield 2026: conductive-ink
    circuits, flexible antennas, and a scanned "functional structural replacement" whose material is not stated
    ([army.mil, July 2026](https://www.army.mil/article/294289));
  - an AUSA panel of AMC, TACOM, GVSC, the 1st Armored Division's Iron Foundry and RIA-JMTC (October 2026). Its one
    part, RIA-JMTC's 242 rear-axle bushing sleeves that returned 52 trucks to service, is not said to be printed
    ([army.mil, October 2026](https://www.army.mil/article/296329)).

Its only part-level finds were the two BAE Systems Hägglunds theses. The thesis text it retrieved showed that the 2022
component was never built, so that row was dropped (see above). The 2026 spare was built, and its row now carries the
thesis's details: its features, build, checks and the LPBF and casting comparison. Three finds are left out:
- the Hawkei's prototype steering pump bracket, which CSIRO cast in a 3D-printed sand mold
  ([archived page](http://web.archive.org/web/20260607140236/https://www.csiro.au/en/research/technology-space/it/Lab22/Rapid-Prototyping-for-the-Hawkei));
- the LVSR step ladders printed through the Marine Corps' Digital Manufacturing Exchange in Japan during Valiant
  Shield 2026, whose material and process are not public. In the same exercise 3rd Maintenance Battalion
  cold-sprayed worn metal parts with aluminum and nickel powder, and Oak Ridge's Manufacturing Demonstration
  Facility scanned and recreated damaged components on a wire-fed hybrid machine, but no part is named
  ([DVIDS, July 2026](https://www.dvidshub.net/news/570138/us-marines-bring-advanced-manufacturing-front-lines-during-valiant-shield-26));
- unnamed tools and vehicle parts that a SPEE3D container printer made below freezing at CRREL, in the DoD's Point of
  Need challenge.

Edison's answer also doubts that the Finnish MT-LB spares were printed at all, because it read only a review of the
paper. The paper itself (doi:10.2478/jms-2022-0003) says they were printed on an SLM280 Twin and an EOS M290,
examined, and installed.

**Demonstration pieces left out.** The `edison/materials-processes-land/` search found SPEE3D demonstration
parts in a 2020 conference report: battery terminals printed in about 10 minutes at a US Army workshop with the
University of Delaware, for frontline battery maintenance, plus an air compressor drive wheel, door handles, a
cable clamp and a copper rocket nozzle cover. None is tied to a vehicle or program, and none has a published
material or size beyond a few masses. Edison's summary calls them demonstration articles, not fielded or
qualified parts, and a search by hand found no other source for the battery terminals. The same search's Xerox
ElemX parts, printed aboard USS Essex, belong to the maritime field (574).

**Other finds left out.** The topic searches in `edison/` also turned up these, each left out for the reason given:
- **Polymer prints:** a light tactical vehicle's brake-fluid reservoir (a 2026 University of Defence case study),
  the 101st Airborne Division's swing-arm machine-gun mount for the Infantry Squad Vehicle (an ABS fit check), and
  ground-vehicle replacement parts that GVSC tested and approved in ARL's dual-polymer filament, none of them named
  ([army.mil, November 2026](https://www.army.mil/article/297046));
- **Not printed:** the 101st Airborne's M252 baseplate locking mechanism, reverse engineered and machined from
  billet aluminum;
- **No individual part named:**
  - the Marine Corps' Expeditionary Manufacturing hybrid wire-arc cell, in use since 2018;
  - a Marine Corps sensor housing listed in the DoD's 2021 AM strategy (process and material not stated);
  - an "antiquated" replacement part that an interviewee said was demonstrated at Rock Island;
  - solid rocket motor cases that a 2026 Naval Postgraduate School report lists as made by AM in Xenia, Ohio,
    under Defense Production Act purchases, with no maker, process or alloy;
- **A research coupon:** a DED maraging 300/316L graded armor plate, tested for depth of penetration and not tied
  to a vehicle;
- **An aircraft part:** the UH-60's magnesium sump repaired by aluminum cold spray, outside this field.

**Hypersonic ground-test leads left out.** The `edison/hypersonic-ground-test/` search (2026-12-18) covered wind
tunnels, arc heaters, test-cell combustors and ground test articles. Beyond the University of Virginia insert, it
found:
- **Not yet built:** NASA Langley's GRCop-42 strut and ramp fuel injector blocks and actuated choke for the
  modular direct-connect test articles of its High-Speed Flight Project. A 2026 paper takes them through critical
  design review only;
- **Outside the field:** a Pusan National University LPBF Inconel 718 nozzle, hot fired to measure emissivity. It
  is a bipropellant thruster test, not test-facility hardware;
- **Not confirmed:** NASA Langley's additively manufactured titanium wind-tunnel balances, with no stated
  hypersonic use, and Texas A&M's variable Mach 5-8 nozzle, not stated to be printed;
- **Not reported as used:** Tunnel 9's printed particle separator, the next part after the petal orifice liner.
  In August 2022 AEDC hoped to use it in a test program from about September; no later report says it was
  finished or run ([DVIDS story](https://www.dvidshub.net/news/427263/building-upon-success-tunnel-9-team-looks-take-3d-printing-program-next-dimension)).

It found no printed part for any arc heater or arc jet facility.

**Two hypersonic rows found by web search instead** (2026-12-18), both catalog-only under the weapons rule:
- Orbital ATK's scramjet combustor, made by powder bed fusion and run for 20 days at NASA Langley (announced
  January 2016). Northrop Grumman, which bought Orbital ATK, lists it as its first printed scramjet combustor;
- the payload test vehicle that KCNSC's New Mexico Operations printed for Los Alamos's ReDX suborbital flight test
  (flown June 13, 2025). The story says only that the bodies it stands in for are usually forged, so its metal is
  inferred.

**University, laboratory and consortium reports.** The `edison/research-built-parts/` search (2026-12-18) read
theses, dissertations and DTIC, ORNL, ARL, GVSC, NCMS and America Makes reports for land-system parts that were
built and then tested or installed, with this catalog's 94 parts as a skip list. It found no new part: every part
these sources name as built and tested is already a row. Its new near misses are left out:
- **Not built:** the Bv206 steering link, topology-optimized for wire-arc AM in a 2026 Swedish thesis that leaves
  printing and testing as future work;
- **Built but never tested:** Wright State University's printed surrogate inlet for the HIFiRE-6 configuration
  (2022 thesis, AFRL public release SAF-PA-2022-0629). The sponsor judged its post-processing too long, and a
  machined model was ordered for the wind tunnel instead;
- **No part named:**
  - ORNL's 2016 report on large-scale wire-arc AM for military vehicles
    ([doi:10.2172/1569396](https://doi.org/10.2172/1569396)), which beyond the Willys Jeep bumper (already a row)
    reports only test blocks and specimens;
  - a 2026 review's metal parts made on site for an M113 ([doi:10.3390/jmmp10100428](https://doi.org/10.3390/jmmp10100428));
  - a 2023 Naval Postgraduate School report on Marine Corps metal AM (NPS-LM-23-263), which describes equipment;
- **Material only:** a 2022 dissertation on additive friction stir deposited aluminum for prospective jointless
  hulls.

Its other near misses (the Hägglunds manifold and 2022 thesis, and the polymer brake-fluid reservoir) are listed
above. The search's own conclusion: most land-system work in the open literature stops at process development or
design studies, and many tested parts are documented only in distribution-limited reports.

