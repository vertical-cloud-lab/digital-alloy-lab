# Maritime and naval AM reference parts

Issue [574](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/574) (parent
[569](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/569)). A catalog of real metal parts made by additive
manufacturing for surface ships, the non-nuclear systems of submarines, offshore platforms and commercial shipping,
each with a graded CadQuery reconstruction and its fit on the lab's desktop LPBF machine, FT-1. It follows the
method, tools and columns of
[vertical-cloud-lab/aerospace-am-reference-parts](https://github.com/vertical-cloud-lab/aerospace-am-reference-parts)
(read only, commit `561a5fa`), so the two catalogs merge.

<!-- status:begin -->
**Status (18 December 2026):** 133 cataloged parts, each with a reconstruction (grade B 6, C 35, D 92; the aerospace catalog is 59 % grade D, this one 69 %), 33 FT-1 print pieces, [`PRINT_FIRST.md`](PRINT_FIRST.md), three candidate anchors in [`ANCHORS.md`](ANCHORS.md) (with what has been published on printed copper-nickel and who could sign a letter of intent for each lead part), two context views (a pump room and a propeller shaft line), twelve Edison literature waves (23 tasks), and the STEP and STL files on the draft release (below). Every part and print piece STL is watertight. Work continues in [PR 628](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/628).
<!-- status:end -->

## Layout

| Path | What |
|---|---|
| [`catalog.md`](catalog.md), `catalog.csv` | one row per part, with the aerospace catalog's columns plus `field` and `regulator` (NAVSEA or the class society) |
| `catalog_source.jsonl` | the catalog's source data, one JSON object per part; `build_catalog.py` writes both catalog files from it and from each part's `part.yaml` |
| [`gallery.md`](gallery.md) | every render, grouped by system, with its grade, FT-1 fit and sources (`build_gallery.py`) |
| [`PRINT_FIRST.md`](PRINT_FIRST.md) | the parts to print first on FT-1 |
| [`ANCHORS.md`](ANCHORS.md) | three candidate anchor parts for the market, letter-of-intent and twin campaigns |
| `context/` | the field's two context views: key parts in their shipboard systems (a pump room, a propeller shaft line), with occluders ghosted |
| `<slug>/` | one folder per part: `build.py` (parametric CadQuery), `part.yaml` (every dimension with its source and uncertainty, model extents, FT-1 fit), `RECONSTRUCTION.md` and `render.png` (isometric view and half section, with a scale bar) |
| `_lib/` | `refpart.py` and `runbuild.py` from the aerospace repo, plus `marine_shapes.py` (propellers, impellers, flanged valve bodies, handwheels, drains); see [`_lib/SOURCE.md`](_lib/SOURCE.md) |
| `edison/` | the Edison literature searches behind the catalog (queries, answers, references, full trajectories) |
| `qa_noop_ops.py` | a check that runs every `build.py` and lists cuts that removed nothing and unions that added nothing (features that silently dropped out) |

## CAD files (STEP and STL)

The STEP and STL files are not kept in git, to keep this folder small. They are in one zip on the **draft** release
[`reference-parts-maritime`](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases/tag/untagged-015919f368d64e35f493)
of this repository (a draft's link changes whenever the release is edited; if it has, the draft is at the top of the
repository's [Releases](https://github.com/vertical-cloud-lab/digital-alloy-lab/releases) page): every reconstruction's `<slug>/<slug>.step` and `.stl` and every FT-1 print piece's
`<slug>/print/<piece>.step` and `.stl`, at the same paths as here, with `MANIFEST.sha256` (one line per file) and a
`README.txt` naming the commit the zip was built from. The zip's own sha256 is in `reference-parts-maritime.zip.sha256`
beside it. The current upload is as of commit `a5f50fd` (18 December 2026): all 133 reconstructions and 33 print pieces,
45.9 MB, zip sha256 `a55700790779ded8…`, built from a scratch rebuild whose records matched the committed ones. Every STL in it is watertight, and
each file with more than one closed shell has it by design (internal voids, separate solids, or a slab cut through a
bore; the release notes list them). A draft release is visible only to members of the repository; once it is published, the link becomes
`releases/tag/reference-parts-maritime`. Every `build.py` regenerates its own files (see *Rebuilding*).

## Grades and FT-1 fit

The same rules as the aerospace catalog. Grades: **A** the maker's CAD; **B** a dimensioned drawing, a table of
dimensions, or dimensions stated in the text; **C** photos or figures scaled from a known dimension; **D** the
stated envelope (or a typical part of its class) and a plausible shape. FT-1's beds: the T3 plate (112 × 51 mm,
11 mm builds), the Ø40 plate (15 mm builds) and the Ø25 sleeve, each with a 2 mm margin (our estimate).

## Scope and screening

- In scope: surface ships, the non-nuclear systems of submarines, offshore platforms and FPSOs (topside and subsea
  production equipment), commercial shipping and its spare-part programs, and unmanned underwater vehicles (the
  UUV propeller, Riptide's titanium tail section and ISE's titanium ballast tank). Downhole oil and gas tools belong to the
  energy thread (issue 578); aircraft parts flown from ships belong to the aerospace catalog.
- Public sources only. Nothing marked CUI, distribution-limited, ITAR or export-controlled was used.
- Naval nuclear propulsion is off-limits: parts in a reactor plant or its propulsion steam plant are not cataloged
  or reconstructed (see *Screened out* below).
- Weapons: parts are cataloged, but only support and sustainment parts are reconstructed.
- Two parts on nuclear-powered ships are kept because their sources place them outside the propulsion plant or say
  nothing that ties them to it: the CVN 80 valve manifold (HII: a pump-room manifold that distributes one fluid to
  several points on the ship) and the PL114 copper-nickel angle valve for USS *Pennsylvania* (SSBN 735) (Seapower:
  the system is not named). If either turns out to be in the reactor or propulsion plant, it should be dropped. The
  cold spray repairs of hydraulic actuators on USS *Wyoming* (SSBN 742) and USS *Seawolf* (SSN 21) are kept on the
  same basis: their sources say hydraulic actuators and nothing that places them in the propulsion plant. So is the
  cold spray repair of a Navy valve actuator's aluminum bore, co-authored by Puget Sound Naval Shipyard, whose
  sources name neither the ship nor the system. The USS
  *George H.W. Bush* pump shaft is screened out instead (below), because a carrier "water pump" could be a
  propulsion-plant pump.

## Context: who approves a printed part at sea

**US Navy.** NAVSEA (its engineering directorate) approves metal AM parts for ships through a
risk-tiered route: low-criticality parts can be approved at the waterfront or aboard, higher-risk parts need NAVSEA
headquarters review, and some parts are judged unsuitable for AM
([NSWC Philadelphia, 2020](https://www.navsea.navy.mil/Media/News/Article-View/Article/2366654/nswc-philadelphia-division-supports-additive-manufacturing-in-the-fleet/);
[NAVSEA 05T guidance letter, 2018](https://ammo.ncms.org/wp-content/uploads/024-4870-Ser-05T-2018-024-20180817.pdf)).
Technical publications set the process requirements (for laser powder bed fusion, S9074-A2-GIB-010/AM-PBF; a DED
publication was drafted by NSWC Carderock in 2021,
[NSRP briefing](https://www.nsrp.org/wp-content/uploads/2021/06/Carderock_DED-Tech-Pub-Development_Hovanec.pdf)), and
material selection follows T9074-AX-GIB-010/100. NAVSEA approved its first metal AM shipboard component in 2017
([NAVSEA](https://www.navsea.navy.mil/Media/News/Article/1659370/navsea-approves-first-metal-additively-manufactured-component-for-shipboard-use/));
that part is in a carrier's steam system and is left out here (see *Screened out*). For submarines, the Submarine
Industrial Base program office issued Project Peculiar Document (PPD) 802-8436658 on 11 August 2026, a repeatable
pathway to substitute printed metal for cast and wrought parts across submarine design, construction, overhaul and
repair; Level I and SUBSAFE parts stay under the Navy's quality rules with added tracking and NDE. The same release
says printed metal parts already operate aboard USS Washington (SSN 787) and USS Nevada (SSBN 733), and ties the push
to the "1+2" goal (one Columbia-class and two Virginia-class submarines a year)
([navy.mil, 21 Aug 2026](https://www.navy.mil/Press-Office/Press-Releases/display-pressreleases/Article/4580193/navy-removes-bureaucratic-barriers-to-accelerate-3d-printing-and-accelerate-sub/)).
Production for the submarine base is concentrated at the Navy's Additive Manufacturing Center of Excellence in
Danville, Virginia (wire-arc DED and powder bed fusion), with shipyards (Newport News, Electric Boat, the four public
yards) and suppliers.

**Class societies** certify printed parts for commercial ships and offshore units: ABS (Guidance Notes on Additive
Manufacturing, 2018, now *Requirements for Additive Manufacturing*,
[ABS](https://ww2.eagle.org/content/eagle/en/innovation-and-technology/technology-advancements/additive-manufacturing.html)),
DNV ([DNV-ST-B203](https://www.dnv.com/energy/standards-guidelines/dnv-st-b203-additive-manufacturing-of-metallic-parts/),
first issued 2019, latest edition 2025-11), Lloyd's Register
([Guidance Notes for the manufacture, testing and certification of AM metallic parts](https://www.lr.org/en/knowledge/lloyds-register-rules/guidance-notes/guidance-notes-for-the-manufacture-testing-and-certification-of-additive-manufactured-metallic-parts/)),
and Bureau Veritas, which certified the first printed propellers (the WAAMpeller in 2017 and the *Andromède* propeller in 2021). Since March 2025
the class societies also share a common baseline, IACS
[Rec. 186](https://www.iacs.org.uk/resolutions/recommendations/181-200/rec-186), *Additively manufactured metallic
parts for marine and offshore applications*. It covers powder bed fusion, DED and binder jetting, sorts parts into
three testing levels (AM Levels 1 to 3) by criticality, and builds on ISO/ASTM 52900, AWS D20.1 and IACS's welding
and materials requirements (UR W) ([VoxelMatters, 2025-03-31](https://www.voxelmatters.com/iacs-publishes-new-recommendation-for-marine-3d-printing/)).
It is a recommendation, which each society adopts into its own rules. In the catalog, `regulator` names
NAVSEA, the class society, or "none stated".

## Service conditions by system

Most sources about these parts give no design pressure, temperature or fatigue life, so the catalog's `req_*`
columns are mostly "not stated". The table below gives the conditions and standards each shipboard system is held to,
as a guide for test plans and twin campaigns. It is **system-level, not part-level**: a part's own specification
governs. Facts tagged [R1] to [R9] are cited below; numbers marked *screening* come from Edison wave 4
([`edison/shipboard-service-requirements/`](edison/shipboard-service-requirements/answer.md)) with no primary source,
and are typical values only.

| System (catalog `system_category`, parts) | Service conditions | Requirements, standards and tests | Seen in this catalog |
|---|---|---|---|
| Seawater piping and valves (`seawater-piping-valves`, 18) | Aerated, often chlorinated seawater at about -2 to 35 °C. Erosion-corrosion limits flow: typical maximum 3.5 m/s for 90/10 CuNi and 4.0 m/s for 70/30 in pipework, about 1 to 1.5 m/s less with sand; 70/30 is preferred for submarine service for its strength and higher allowed flow [R1]. Super duplex up to about 40 °C at no more than 0.7 mg/L residual chlorine [R2]. Design pressure from the ship specification; *screening* 1.0 to 1.4 MPa | US Navy: shock to MIL-DTL-901E (Grade A, essential to the ship's safety and combat capability; Grade B, must not become a hazard) [R3] and vibration to MIL-STD-167-1A (Type I environmental, Type II internally excited) [R4]; LPBF parts to NAVSEA S9074-A2-GIB-010/AM-PBF; NDT to T9074-AS-GIB-010/271 with MIL-STD-2035 acceptance [R5]; on submarines, parts inside the SUBSAFE boundary (the hull and the sea-connected systems that keep the boat watertight) also need SUBSAFE certification, at Level I for the tightest tier | hydrostatic tests (AML3D parts), a full weld qualification (PNSY flange), underwater-explosion shock tests (the SUBSAFE Level I tailpiece), MIL-S-901E shock and MIL-STD-167-1 vibration (Marotta valve) |
| Chilled and fresh water (within the same category) | Treated fresh water; chilled water about 5 to 15 °C (*screening*), so chloride attack is milder than seawater; *screening* pressure 0.5 to 1.0 MPa | the same shock and vibration standards where the ship specification invokes them; ASTM F3056 (PBF alloy 625) and F3184 (PBF 316L) for printed material [R5] | the IN625 MV286A body passed shock and vibration |
| Hydraulics (`machinery`, 22 machinery parts in all) | Navy hydraulic fluid (MIL-PRF-17672); *screening* 21 to 35 MPa (3,000 to 5,000 psi); pressure cycles drive fatigue, and porosity can leak [R5] | proof, burst and pressure-fatigue tests, leak tests, CT of pressure walls; DNV-ST-B203 sorts printed parts into rising criticality classes [R6] | hydraulic blocks and valves (tkMS, AIDRO, the America's Cup manifold), cold spray actuator repairs; the other machinery parts include laser-clad engine parts (piston ring grooves, exhaust valve seats and faces, an engine frame's liner seats) |
| Pumps (`pumps`, 8) | Seawater with high local velocity: cavitation and erosion-corrosion at the vane inlets and tips; nickel-aluminum bronze (NAB) is chosen for its cavitation resistance [R7] | cavitation-erosion tests (ASTM G32), balance (MIL-STD-167-1A Type II), performance and NPSH tests [R5] | the Okha inducer (printed in one piece, so it has no vane-to-hub weld, where fabricated inducers can crack in fatigue); Wärtsilä's IN718 engine-pump impeller with an internal lattice, run more than 500 h in a laboratory engine at 120 °C |
| Propulsion (`propulsion`, 39) | Blades bend cyclically in the wake in seawater (corrosion fatigue) and cavitate; propulsion shafting vibration is covered by MIL-STD-167-2 [R4] | class rules for propellers (DNV-RU-SHIP Pt.4 Ch.5 and the DNV-CG-0039 fatigue method; ABS, LR, BV equivalents) [R5]; blades are inspected by severity zone, A (high stress) to C [R6]; WAAM NAB has reached 332 MPa yield, 723 MPa tensile strength and 21 % elongation, above cast-NAB minima [R8] | BV-certified printed propellers (WAAMpeller 2017, *Andromède* 2021, whose blades had to meet fatigue and shock requirements); propeller shafts and controllable-pitch hub parts rebuilt by laser cladding, most under a class surveyor (MarineShaft, Stork) |
| Lifting gear, mooring, hull and rigging fittings (`hull-deck`, 22; `offshore-topside` hooks) | Static and dynamic lifting loads, salt air, fatigue at the hook throat; fittings in decks and tanks must stay tight at the tank's test pressure | Navy lifting attachments are proof-tested to twice the safe working load with no permanent set, and rigging is certified under NAVFAC P-307 [R9]; hooks follow ASME B30.10 and class lifting-appliance rules | Huisman's 36 t hook tested at more than twice its SWL; the 80 t prototype load-tested; the Keppel chock tested to 20 % above design load; Lloyd's Register-certified 350 t hooks; the MariLight 2 tapping ring for a deck or tank opening, hydrostatic and leak tested with Lloyd's Register witnessing; titanium and Scalmalloy rigging, sail-control and foil fittings for America's Cup and Olympic racing yachts, built to class rules with no class society |
| Offshore topside and subsea (`offshore-topside`, 11; `subsea`, 5) | Hydrocarbon process fluids, some sour (H2S); for the uncrewed vehicles' parts, external pressure at depth (about 15 MPa at the Riptide micro-UUV's 1,500 m) | DNV-ST-B203 qualification of printed parts; NACE MR0175 / ISO 15156 for sour service | the IMI anti-surge trim (H2S partial pressure up to 3.3 kPa), the Valland DBB valve (DNV-ST-B203 AMC Level 2), the Goodwyn monoflange (three years of tests, then approval for pressure-containing critical service); ISE's printed titanium ballast tank, which passed the same qualification as the forged tank it replaced; Saipem's WAAM 11 in API 6A 10,000 psi flange (made and tested to DNVGL-ST-B203 AMC 3) and WAAM tee branch (qualified to the contractor's requirements under DNV-ST-B203) |
| Ventilation and habitability (`habitability`, 3) | Air at low pressure (*screening* under 3.4 kPa); humidity and salt air | Grade B shock where a loose part would be a hazard [R3]; fire performance (MIL-STD-1623) where it applies [R5] | the *Nevada* and *Kentucky* diffusers |
| Heat exchange (`heat-exchange`, 1) | Seawater on the cooling side of coolers, condensers and fresh water generators. The erosion-corrosion limits of the piping apply, and tube guidance for 90/10 CuNi is more conservative, about 2.5 m/s in continuous service [R5]. A fresh water generator evaporates seawater under a vacuum that its brine/air ejector pulls (the nozzle's catalog row) | pressure and leak tightness under the ship specification or class rules; no standard specific to printed heat exchangers was found (Edison wave 10) | the *Polar Endeavour* ejector nozzle, approved by ABS after about six months in service, a crew inspection and a remote survey |
| Electrical fittings (`electrical-sensors`, 4) | Shipboard air indoors; salt air and spray on the weather deck. Brackets, caps and covers that hold or protect equipment | shock to MIL-DTL-901E, Grade B for items that must not become a hazard when shocked [R3] | the antenna seal band and light brackets printed aboard USS *Essex*, the sound-powered phone cap printed aboard USS *San Diego*, and the *Asterix* junction box cover |

Sources: [R1] Copper Development Association,
[Seawater system design](https://www.copper.org/applications/marine/cuni/applications/seawater_system_design/); [R2]
R. Francis and G. Byrne, *Duplex stainless steels: alloys for the 21st century*, Metals 11 (2021) 836,
[doi:10.3390/met11050836](https://doi.org/10.3390/met11050836); [R3] [MIL-S-901](https://en.wikipedia.org/wiki/MIL-S-901)
(MIL-DTL-901E, 2017); [R4] [MIL-STD-167-1A](https://everyspec.com/MIL-STD/MIL-STD-0100-0299/MIL-STD-167-1A_22418/)
(2005); [R5] Edison wave 4, [`answer.md`](edison/shipboard-service-requirements/answer.md) (standards named there; the
standards themselves were not read); [R6] E. Junghans et al., *Certification of additively manufactured materials for
maritime application*, [doi:10.1002/mdp2.144](https://doi.org/10.1002/mdp2.144) (2020); [R7] A. H. Tuthill,
*Guidelines for the use of copper alloys in seawater* (Nickel Development Institute, 1987); [R8] R. B. Govindaraj,
*Characterisation of marine components produced by wire arc additive manufacturing* (Linnaeus University, 2025),
[doi:10.15626/lnulic.52.2025](https://doi.org/10.15626/lnulic.52.2025); [R9] NAVSEA TS500-AU-SPN-010, *US Navy general
specification for the design, construction and repair of diving and hyperbaric equipment* (2006), as quoted by Edison.

## Context views

![Printed parts in a generic shipboard pump room](context/pump-room-context.png)

![The same pump room turned once around the vertical axis](context/pump-room-turntable.gif)

[`context/build.py`](context/build.py) places five reconstructions at full scale in a generic pump room: the CVN 80
valve manifold, the Woodside Okha seawater lift pump inducer (in a ghosted inline pump), the Marotta MV286A
chilled-water valve body, the Seawolf flushing-water PRV body and the SSN 802 deck drain (set in the deck plating).
The pump, motor, valve bonnets and handwheels, piping, deck and supports are ghosted generic shapes drawn for the
picture, not taken from any source, and the layout is illustrative: the parts come from a carrier, a destroyer, two
submarines and an FPSO. The turntable (`python build.py --turntable` in `context/`, 36 frames, about 1 MB) turns the same scene once
around the vertical axis so the parts behind the manifold and pump show; every frame keeps the same scale bar.

![Printed parts on a generic propeller shaft line, with a close-up of the plummer block](context/shaft-line-context.png)

The brief's other context-view idea was a propeller hub. [`context/shaft_line.py`](context/shaft_line.py) places three
reconstructions at full scale on a generic shaft line: the five WAAM blades of the minehunter *Andromède*'s propeller
(grade C), on their hub, which was not printed and is ghosted from the same reconstruction; the lower bearing shell of
the frigate *Canarias* (F-86), whose Babbitt lining was redeposited by wire-laser DED (grade B), in a plummer block; and
a French Navy frigate's printed aluminum oil scraper for shaft-line bearings (grade C). The scraper's source says it
bears on the bearing's splash plate and housing but not where it sits, so it is drawn just outside the housing, not
placed in it. The shaft (drawn at the F-86 shell's 280 mm bore), coupling, plummer block, splash disc, foundation,
bulkhead, stern tube and rudder are ghosted generic shapes drawn for the picture, and the three parts come from three
different ships. The close-up on the right has its own scale bar.

## Screened out

| Part | Why it is not in the catalog | Source |
|---|---|---|
| Steam-system drain strainer orifice, USS *Harry S. Truman* (CVN 75), NAVSEA's first approved metal AM shipboard part (2017) | in a nuclear carrier's propulsion steam plant (naval nuclear propulsion) | [NAVSEA](https://www.navsea.navy.mil/Media/News/Article/1659370/navsea-approves-first-metal-additively-manufactured-component-for-shipboard-use/), [HII](https://hii.com/news/first-transformational-3d-printed-part-delivered) |
| Qualified submarine pump impeller component (Bechtel Plant Machinery, Curtiss-Wright, Sintavia) | naval nuclear propulsion | [3DPrint.com](https://3dprint.com/315024/bechtel-and-sintavia-3d-print-impeller-for-nuclear-sub-with-curtiss-wright/) |
| Large printed propulsion parts made by Lincoln Electric for Bechtel Plant Machinery | naval nuclear propulsion | [Maritime Executive](https://maritime-executive.com/article/u-s-navy-scales-up-additive-manufacturing-for-critical-sub-parts) |
| Printed pressure-boundary strainer for submarine propulsion plants | naval nuclear propulsion (an NRC briefing; not read) | [NRC ML20344A012](https://www.nrc.gov/docs/ML2034/ML20344A012.pdf) |
| Parts printed for HMS *Anson* and pump-jet blades reported in China | system or part not identified well enough to rule out propulsion or to reconstruct | — |
| "Scaled propulsor blade test build" (NAVSEA 05 briefing, January 2023) | a test build, not a part; a submarine propulsor is too close to propulsion to reconstruct | [NAVSEA, SNA 2023 slides](https://www.navsea.navy.mil/Portals/103/Images/Exhibits/SNA%202023/SNA2023_Wed%201500_Additive%20Manufacturing_AUDIO.pdf) |
| AM deck drain on USS *Laboon* (DDG 58), cease-fire alarm horn on a DDG, fuse cover on LHDs (same slide as the SSN bilge strainer) | the photos look polymer and no source says metal | same slides |
| 313 printed deck drain coamings (MARMC, 2022) | material not stated; made to work with composite drain inserts | [DVIDS](https://www.dvidshub.net/news/431713) |
| Overboard discharge scuppers for five destroyers (NSWC Carderock with MARMC) | polymer | [NAVSEA](https://www.navsea.navy.mil/Media/News/Article/3460793/carderock-designs-3d-printed-overboard-discharge-scupper-technology/) |
| Impeller photographed at the Navy's AM Center of Excellence (April 2026) | no ship, system or status given | [USNI News](https://news.usni.org/?p=123296) |
| Water pump motor shaft of USS *George H.W. Bush* (CVN 77), cold spray repair at Norfolk Naval Shipyard (2020) | the source does not name the pump's system, and on a nuclear carrier it could be in the propulsion plant | [US Navy](https://www.navy.mil/Press-Office/News-Stories/Article/2283841/first-organically-executed-cold-spray-repair-developed-and-completed-at-nnsy/) |
| Pressure-regulating valve body for VACCO (Penn United, July 2026) | same maker, copper-nickel and program as the cataloged Seawolf PL-30 PRV body; no hull or part number to tell them apart | trade press |
| Parts not named: Babcock's Project Tampa parts, Wärtsilä's "critical engine component", the POSH *Teal* trial (planned), Navantia's ventilation grilles on *Monte Udala* (material not stated), the Spanish Navy's Rota center, ABB Turbocharging's printed spares, the cold spray repairs on USS *Hyman G. Rickover*, USS *North Dakota*, USS *Virginia* (a "deck plate") and USS *San Francisco* (a "seawater component"), the "30+ parts installed" by the Navy's AM Center of Excellence, APL's wire-laser DED part for an amphibious ship, and a sanitation-system valve at Bangor that was only scheduled for installation, and the parts ADNOC Gas has printed for its Das Island operations (none named; the island plant is not an offshore unit), and from RIMPAC 2026 the other 30 SPEE3D parts, the room thermostat covers and oxygen storage parts made aboard USS *Essex* (material not stated), Snowbird Technologies' 316L parts aboard *Essex*, the ADDiTEC HYBRiD-X parts on USS *Theodore Roosevelt* and Fieldmade's metal parts (none named), and a strainer printed for a Coast Guard RHIB during CJLOTS 26 in South Korea (July 2026; material not stated) | no part, ship or status named well enough to catalog or reconstruct | the retry's search notes (issue 574); for RIMPAC 2026, [USNI News, 2026-07-14](https://news.usni.org/2026/07/14/uss-essex-at-the-center-of-additive-manufacturing-trials-during-rimpac-26), [DVIDS 569327](https://www.dvidshub.net/news/569327/layer-layer-uss-essex-incorporates-3d-printing) and [3D Printing Industry, 2026-08-11](https://3dprintingindustry.com/news/snowbird-technologies-manufactures-316l-parts-aboard-uss-essex-during-rimpac-2026-253695/) |
| Shore-side or onshore parts: 3D Metalforge heat-exchanger tubes at Shell's Jurong Island site, an Equinor/Fieldmade fan, a Shell clamp | not on a ship or offshore installation (or the site is not stated). A 2022 trade article says the Shell heat-exchanger parts went to "one of its offshore facilities" without naming it, so they stay out until a source names an offshore unit | the retry's search notes; [3D Printing Industry, 2022](https://3dprintingindustry.com/news/shell-reaps-cost-and-lead-time-benefits-of-3d-printing-obsolete-parts-207955/) |
| Printed heat exchangers still in development: Rosswag's LPBF AISI 309 tube-bundle and plate recuperators for the MultiSchIBZ shipboard solid oxide fuel cell (2021), the NSRP project on bound-pellet-extruded 70/30 CuNi heat exchangers for submarines (2019-479-002, with Electric Boat and Austal USA), and ElectraWatch's ONR contract on process routes for printed CuNi heat exchangers | a laboratory test stand, or feedstock and process work; no part is reported on a ship or offshore unit. thyssenkrupp Marine Systems' final report on MultiSchIBZ (June 2021) says the test stand was not finished when it left the project, and that it had worked with DNV on approving AM for shipping | [Metal AM](https://www.metal-am.com/metal-3d-printed-heat-exchangers-enable-sofc-operation-in-ships/), [tkMS report (TIB)](https://edocs.tib.eu/files/e01fb23/1831125587.pdf), [NSRP](https://www.nsrp.org/project/development-of-an-additive-manufacturing-capability-for-cuni-seawater-heat-exchangers-2019-479-002/), [Sea Power](https://seapowermagazine.org/austals-electrowatch-awarded-onr-contract-for-additive-manufacturing-process/) |
| BAE Systems' low-pressure cold spray repair of a bronze seawater valve disc (CuZn deposit; dye penetrant and a 1.5x operating-pressure test passed) | only "planned" for a trial on a harbor ship; no installation reported | [INEC 2018, doi:10.24868/issn.2515-818x.2018.043](https://doi.org/10.24868/issn.2515-818x.2018.043) (via Edison wave 10) |
| Five hydraulic valve blocks for Equinor's Oseberg Field Centre (2023: about 40 weeks conventionally, 10 printed) | maker, process, material and installation not stated; the page shows only a polymer replica used to check the model | [Equinor, May 2023](https://equinor.com/magazine/3d-printing) |
| Guide bar, Wilhelmsen Ships Service with Ivaldi (2018) | cast from a 3D printed pattern, not printed in metal (Wilhelmsen's flyer compares a printed pattern with a wooden one); a 2020 review describes it as printed low-alloy steel | [Wilhelmsen/Ivaldi flyer, 2018](https://wilhelmsen.com/contentassets/e377d35e1a7b41f8a7648b2833c644bd/wss_ivaldi_3d-printing-flyer_apr-2018.pdf); [Ziółkowski and Dyl, 2020](https://doi.org/10.3390/machines8040084) |
| Hatch grates printed by Navantia | no ship, material or status stated; DNV says only that Navantia prints them because iron casting costs too much | [DNV](https://www.dnv.com/expert-story/maritime-impact/Additive-manufacturing-makes-spare-parts-easily-available-for-yachts/) |
| Lab, trial or process only: Tru-Marine's turbocharger nozzle ring (lab), the Royal Netherlands Navy's Zetamix trial, Kongsberg Ferrotech's subsea repair process (in qualification, no part named), a SPEE3D bronze propeller demonstrator | no part in service, qualified or in qualification testing | the retry's search notes; [Edison wave 3](edison/) |
| Printers and programs, not parts: HMM's and HD Hyundai's onboard printers, KR's AM process certificate, Sembcorp Marine's AM certification, the hybrid printer on USS *Theodore Roosevelt*, NUWC Keyport's EOS M290 qualification, Norsk Titanium's Navy contract, SPEE3D's shipboard demonstrations, Austal's and AML3D's printers, NPS CAMRE, BlueForge | capability, not a part | the retry's search notes |
| Titomic and Fincantieri Australia's evaluation of titanium cold spray (Kinetic Fusion) for ship components (2018 MoU and materials testing) | an evaluation; no part named or fitted | [Metal AM](https://www.metal-am.com/titomic-and-fincantieri-to-develop-titanium-additive-manufacturing-for-shipbuilding/) |
| Domin's printed servo valves, reported in a trade summary as supplied to INEOS Britannia | not confirmed in a primary source (Domin's own pages describe printed valves for aerospace and industry, not the team) | search summaries only |
| 3D printed titanium hardware on Hinckley's Dasher electric yacht (2017) | no part named | [3DPrint.com, 2017-09-15](https://3dprint.com/187865/hinckley-dasher-3d-print-parts/) |
| Metal pieces Hodgdon Tenders prints for its yacht tenders (light fixtures, door latches, actuator mounting brackets; 2024) | no single part, alloy, tender or installation named | [Heesen Yachts, 2024-04-04](https://heesenyachts.com/articles/how-3d-printing-is-revolutionizing-yachting) |
| MarineShaft's nine thruster seal flanges (laser cladding, re-machined to size) and a rudder blade's micro-welded scratches | no ship, material or size given for the flanges; micro welding is a weld repair, not additive | [Ship Technology](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/repair-cases-laser-cladding-micro-welding) |
| Metalock Engineering's mobile laser cladding of a cargo ship's two rudder bearing seats, on site in dry dock (February 2025), and of a marine engine's bearing-cap contact surfaces (May 2024) | no ship, engine, material, size or class approval given | [Metalock, bearing seats](https://www.metalockengineering.com/en/metalock-engineering-germany/metalock-in-action/repair-of-bearing-seats-mobile-laser-cladding), [bearing caps](https://www.metalockengineering.com/en/metalock-engineering-germany/metalock-in-action/contact-surfaces-of-bearing-caps-mobile-laser-cladding) |
| The intermediate shaft (Ø390 x 7,450 mm) of the ferry M/F *Paglia Orba*, cold straightened with its propeller shaft (2021) | the article says the propeller shaft's journals were clad but not that the intermediate shaft was; the propeller shaft is cataloged | [FineEngineering, 2026-04-24](https://fineeng.eu/?p=41903) |
| HMS *Protector*'s propeller shaft coupling end and its blades' sealing surfaces (MarineShaft, about 2020) | the coupling end was rebuilt by micro welding, a weld repair, not additive; the blades were only machined | [Ship Technology](https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/hdms-peter-willemoes-f362-2-uk-naval-hms-protector) |
| Titomic's agreement with DNV (May 2025) to qualify its cold spray process for maritime and oil and gas parts, under NORSOK M-501 | a qualification program; no part named | [3DPrint.com](https://3dprint.com/318004/titomic-partners-with-dnv-to-advance-cold-spray-am-in-oil-gas/), [Marine Link, 2025-05-25](https://www.marinelink.com/news/cold-spray-technology-parts-production-526137) |
| A ship propeller repaired by laser and arc DED in a life cycle assessment by SINTEF, VTT and Fraunhofer authors (2025) | the abstract compares repair and replacement scenarios over a usage period and names no ship, propeller or approval; the full text refused the runner and the lab network (bot checks), so it was not read | [doi:10.1007/s40964-025-01316-w](https://doi.org/10.1007/s40964-025-01316-w) |
| KIMI S.A.'s "class-approved crankshaft repair with laser cladding" (Perama, Greece) | the supplier profile names no engine, ship, size or class society | [ShipServ profile](https://www.shipserv.com/supplier/profile/s/kimi-sa-75376) |
| Germanischer Lloyd's approval (1999) of BIAS Bremen's and SLV Rostock's powder-fed laser cladding for "certain engine components" | a process approval; the abstract names no component or engine | [doi:10.31399/asm.cp.itsc1999p0418](https://doi.org/10.31399/asm.cp.itsc1999p0418) |
| Laser-clad exhaust valve faces run about 210 hours each in an L22 two-stroke and a 3AL.25 four-stroke engine (Gdańsk group) | no ship or operator named; the same paper's *Dar Młodzieży* trial is cataloged | [doi:10.12913/22998624/124074](https://doi.org/10.12913/22998624/124074) |
| Moog's cold spray repair of a corroded 6061 aluminum actuator for a naval vessel | no vessel, actuator or date named (Edison wave 11, from a 2022 review); may be a cataloged Navy actuator | [doi:10.1007/s11666-022-01382-4](https://doi.org/10.1007/s11666-022-01382-4) |
| Stork's fast pinion shaft repair for a Renk reduction gearbox | the gearbox sits between a power plant's turbine and generator, not on a ship, and the pinion was remade, not clad | [Stork, archived 2025-03-22](https://web.archive.org/web/20250322221342/https://www.stork.com/en/industries/references/fast-pinion-shaft-repair-for-renk-reduction-gearbox) |
| A gearbox housing's two bearing surfaces rebuilt by MarineShaft with Inconel 625, two laser cladding systems in tandem, then machined and 3D scanned (vessel returned to service) | no vessel, size, date or class society named | [Ship Technology](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/two-recent-repair-cases-one-solved-in-house-and-another-solved-in-situ/) |
| MarineShaft's other case notes: the superyacht S/Y *Piropo*'s two stainless propeller shafts (Ø146 x 7,025 mm, RINA), a 294 m container ship's 63 t tail shaft (DNV), a bronze propeller hub ("almost 1800mm", 7,450 kg, DNV), a Scana Volda coupling (a new sleeve), a chemical tanker's intermediate shaft bearing (ABS), a container ship's new propeller shaft and stern tube bearing, and a passenger ship's propellers | cold straightening, machining, white-metal relining or welding, not additive (the hub's note says only that new laser cladding equipment had arrived) | [*Piropo*](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/superyacht-s-y-piropo/), [tail shaft](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/63-ton-tail-shaft-dubai-denmark/), [hub](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-repairs-propeller-hub-crank-disc/), [coupling](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/repair-of-scana-volda-coupling/), [bearing](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/marineshaft-chemical-tanker-bearing-failure/), [stern tube](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/container-vessel-bearing-failure/), [propellers](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/3d-scanning-on-site-thruster-repair/) |
| DEME's laser-clad cutter teeth ("incisors") for cutter suction dredgers, by Laser Cladding Venture, a VITO spin-off (2015 pilot, then a three-year agreement) | a wear-resistant coating on new teeth, not a rebuilt part, and no dredger named | [Marine Link, 2016-03-03](https://www.marinelink.com/news/dredging-invests-flemish406073) |
| DCS Group's (Singapore) in-situ repair of a MAN B&W 70MC-C engine's camshaft bearing housing at a Singapore shipyard, rebuilt by laser cladding and line bored to standard size (LinkedIn, about August 2026). A web search also returned a DCS post on in-situ laser cladding of a Sulzer 12ZV40/48 main engine's crankpins with a "class-approved process"; that post was not opened | LinkedIn posts that name no vessel, date or class society | [LinkedIn post](https://www.linkedin.com/posts/dcs-group-international_congratulations-to-a-success-in-situ-restore-activity-7485651025434005504-4kBz) |
| Chinese papers on laser cladding repairs of ship and naval parts: a steering gear's tiller fork (转舵叉) repaired by laser cladding (*Metallurgical Engineering*, 2020), and the in-situ repair of a flange on "a certain type" (某型) of shipborne equipment (2024, title only) | the 2020 abstract says only that the method was "successfully applied to the repair key parts of ships and naval vessels", naming no ship, size or approval; the full texts sit behind bot checks or were not opened | [doi:10.12677/meng.2020.72017](https://doi.org/10.12677/meng.2020.72017), [NAPSTIC record](https://search.napstic.cn/literature/periodical/010hljkjxx202407004) |
| Hyliion's additively manufactured KARNO generator cores (heat-driven linear generators; four 200 kW cores in a keel-cooled 800 kW system) for the uncrewed USX-1 *Defiant* | development under ONR funding: land-based tests on simulated Navy load profiles (first phase done, January 2026); sea trials scheduled for 2027; the articles do not say which components are printed | [Metal AM, 2026-05-26](https://www.metal-am.com/hyliions-additively-manufactured-karno-selected-for-us-navy-usx-1-trials/), [Metal AM, 2026-01-08](https://www.metal-am.com/hyliion-tests-karno-power-module-on-us-navy-load-profile/) |
| ABS and Radian Forge's joint development project (November 2026) on qualifying WAAM components from process, sensor, inspection and test data | a qualification program; no part named | [3D Printing Industry, 2026-11-19](https://3dprintingindustry.com/news/abs-and-radian-forge-test-whether-sensor-data-can-qualify-3d-printed-ship-parts-256788/) |
| Petrobras P-58 printed part | not verified in a primary source | — |
| Printed hull of Anduril's Dive-LD UUV (delivered to the Navy's UUV Squadron One, April 2025) | no source shows that the printed hull is metal | Edison wave 5 ([`edison/conference-reports-patents/`](edison/conference-reports-patents/answer.md)) |
| Pelagus 3D's steering gear hydraulic valve block with an integrated heat exchanger: an assembly of about 45 kg redesigned as one 6.3 kg part in 316L by laser powder bed fusion, made in three weeks (described at ONS 2026) | no vessel, operator, date or approval named, and the article does not say it was installed | [Offshore magazine, 2026-08-19](https://www.offshore-mag.com/production/article/55399071/ons-2026-aging-offshore-assets-heighten-concerns-over-spare-parts-availability) |
| Aker Solutions' parts printed for Equinor's *Johan Castberg* FPSO: more than 7,000, 60 % plastic and 40 % steel | no part, size or function named | [Aker Solutions, 2025](https://www.akersolutions.com/news/news-archive/2025/aker-solutions-opens-new-3d-printing-center/) |
| Aidro's stackable hydraulic valve (5 kg to 1.3 kg) | no marine installation or test named; Aidro's HD3-AMES valve is cataloged | Edison wave 5 |
| Ramén Valves' titanium Grade 5 ball sector control valves, made by additive manufacturing (EBM among other processes, the review says) with a four-week lead time | industrial valves sold to many industries; no vessel, installation or marine test named | Edison wave 12; [Ramén Valves](https://www.ramenvalves.com/about-us/innovation/3d-additive-manufacturing/), [doi:10.3390/met16060596](https://doi.org/10.3390/met16060596) |
| Phalanx CIWS spares and a shipboard fan impeller studied in Naval Postgraduate School theses (2019, 2023) | candidates for printing at sea, not printed parts | Edison wave 5 |
| First contract for printed Level I/SUBSAFE components for USS *North Carolina* (SSN 777), and a SUBSAFE repair part made afloat for USS *Topeka* (SSN 754) | no part named | [MIB program, 2025 Year in Review](https://www.secnav.navy.mil/rda/sib/Documents/2025%20Year%20in%20Review%20Report.pdf) |
| Polymer and composite parts (scupper plugs, the Indian Navy's pump impeller printed by Think3D ([3D Printing Industry](https://3dprintingindustry.com/news/indian-navy-parnters-with-think3d-to-3d-print-spare-parts-on-demand-for-vessels-170632/)), a nylon handwheel, a carbon-fiber lifting tool, a polymer rudder, Markforged parts, a pump rotor at SERMC, fuse box covers for USS *Lake Erie*, a Coast Guard bow thruster repair, a Wärtsilä lifting tool, a handwheel on Petrobras P-74) | not metal | the research notes in the catalog rows |
| Duplex 2205 "bolt" built by coaxial wire-laser DED (Hassel et al., 2026), cataloged until 18 December 2026 as an offshore fastener | the paper's part is the bolt of a Kongsberg 393 bolt-action rifle (its section 2.3; Edison wave 6 caught this), a demonstrator that was not adopted because it cost 6.6 times as much as turning the bolt from bar. It is a weapon part, outside this field, and the brief rules out reconstructing parts that perform a weapon's function, so its reconstruction (a generic M16 bolt) was deleted | [doi:10.1007/s11665-025-11152-2](https://doi.org/10.1007/s11665-025-11152-2) (open access, CC BY 4.0) |
| Allied navies' programs with no part named (checked 18 December 2026): AML3D's test part for BAE Systems Maritime Australia's Hunter-class frigates (feasibility and validation testing, December 2023), EOS, AMEXCI and Saab's printed parts for the Finnish Navy's Squadron 2020 corvettes (January 2025), the Zetamix printer on trial aboard the carrier *Charles de Gaulle* (September 2026, prints still in sea trials), metal printing at the Royal Canadian Navy's FMF Cape Scott (May 2026: deck caps, connectors and brackets made with "polymer and metal" printers, none named as metal) and Dalhousie University's laser DED work with DRDC for the Victoria-class submarines (alloy development and test bars) | no part, ship or status named well enough to catalog or reconstruct | [3DPrint.com, Dec 2023](https://3dprint.com/305565/bae-systems-taps-aml3d-to-3d-print-metal-frigate-prototype/); [3DPrint.com, Jan 2025](https://3dprint.com/315717/eos-amexci-and-saab-join-forces-to-3d-print-parts-for-finnish-navy/); [3Dnatives, Sep 2026](https://www.3dnatives.com/zetamix-porte-avions-impression-3d-28092026/); [Trident, May 2026](https://tridentnewspaper.com/small-parts-big-potential-for-3d-printing-at-fmf-cape-scott/); [Dalhousie, May 2025](https://www.dal.ca/news/2025/05/15/dal-solutions-navy-repair.html) |
| A 3,300 lb (about 1.5 t) metal part printed for the Navy's strategic submarine program office (November 2024, "beginning tests") | no part, alloy, system or status beyond testing named | [Breaking Defense, 2024-11](https://breakingdefense.com/2024/11/navy-needs-industry-all-in-on-3d-printing-parts-for-subs-or-else/) |
| Downhole oil and gas tools | belong to the energy thread (issue 578) | — |

## Search coverage

The first attempt's web search budget ran out about 30 minutes in. It then added parts from pages it had already
found, from the Edison literature searches in [`edison/`](edison/), and by fetching known pages directly. The retry
(the same job, after the first attempt ran out of usage credits) searched again:

- **US Navy, Coast Guard and US yards.** About 60 searches covered:
  - the four public shipyards, the regional maintenance centers, the warfare centers (Carderock, Philadelphia,
    Keyport, Crane, Port Hueneme), the Navy's AM Center of Excellence in Danville, and the submarine industrial base;
  - Military Sealift Command, the Coast Guard Yard, Army and Marine Corps watercraft;
  - Bath, Ingalls, Newport News, Electric Boat, NASSCO and Fincantieri Marinette.

  This added the Fairbanks Morse/Hunt Valve SUBSAFE Level I tailpiece and the three cold spray repairs. Nearly
  everything else was already cataloged or is screened out above.
- **Allied navies, class societies and commercial shipping.** This covered:
  - Royal Navy, Royal Australian Navy, Royal Canadian Navy, Royal Netherlands Navy, Spanish and Indian navies,
    Japan Maritime Self-Defense Force;
  - ABS, DNV, Lloyd's Register, BV, ClassNK, KR;
  - Wilhelmsen, Maersk, Wärtsilä, MAN, Kongsberg, the Singapore and Rotterdam programs, and Petrobras.

  This added the Port of Rotterdam's WAAM bollards.
- **Direct reads.**
  - NAVSEA's January 2023 Surface Navy Association slides, read through the lab's browser rig: the SSN metal bilge
    strainer.
  - Seapower: the PL114 copper-nickel angle valve, the Danville center's 100th part.
  - USNI News: the hangar-door bracket's alloy and route.
- **Edison wave 3** (allied navies and coast guards; class-approved spares 2023-2026; US warfare centers and yards)
  named no part that was not already cataloged.

The resume run (18 December 2026) went after sources not in English and the parts' service requirements:

- **Edison wave 4**: sources not in English from Asia ([`edison/asia-sources-not-in-english/`](edison/asia-sources-not-in-english/answer.md))
  and from Europe ([`edison/europe-sources-not-in-english/`](edison/europe-sources-not-in-english/answer.md)) named
  no part that was not already cataloged. The shipboard service requirements search
  ([`edison/shipboard-service-requirements/`](edison/shipboard-service-requirements/answer.md)) feeds the *Service
  conditions by system* table above.
- **Web searches in Japanese, Korean, Chinese, Norwegian, Italian, Spanish, German and French**, plus subsea and
  marine engine makers and the US Navy's news to December 2026 (13 searches and the pages they led to), found no
  new catalogable part. Their leads are screened out above: the Think3D impeller (polymer), Navantia's hatch grates,
  Wilhelmsen's guide bar (cast from a printed pattern) and Sembcorp Marine's certification (no part named).
- **Better geometry**: the French Navy oil scraper (AddUp's French case study states 127 x 110 mm and 224 g) and the
  RAMLAB bollards (the installed photo, scaled) went from grade D to C, and the Kawasaki MMA connector was redrawn to
  the form its photo shows. Most other grade D parts were checked again for a photo with a known scale; the reasons
  they stay at D are in each `RECONSTRUCTION.md`.

The second attempt of the resume run (18 December 2026) searched for demand figures for the anchors and for parts
announced from October to December 2026 (24 web searches by one research subagent, listed in the PR thread). It found
no new catalogable part: the Portsmouth flange, the FMD tailpiece, the AML3D and Austal CuNi parts, QinetiQ's work
for HMS *Anson*, the hatch knob made aboard *Asterix* and the Pelagus standpipe for *Tysla* were already cataloged
or screened out, Portsmouth's bulb remover is polymer, and AML3D's printers for Northrop Grumman and Newport News are
machines, not parts. Equinor's Oseberg valve blocks are screened out above. Pages on navy.mil, navsea.navy.mil,
secnav.navy.mil, news.usni.org, metal-am.com and marinelink.com refused the runner, so a few figures in
[`ANCHORS.md`](ANCHORS.md) come from search excerpts and say so. Edison wave 5 asked for published data on printed
copper-nickel and for parts described in NSRP, ASNE, SNAME and fleet maintenance symposium papers, Naval
Postgraduate School theses and patents ([`edison/`](edison/)).

The third attempt of the resume run (18 December 2026) fetched Edison wave 5 and followed its leads:

- **Edison wave 5.** The copper-nickel property search
  ([`edison/am-cuni-property-data/`](edison/am-cuni-property-data/answer.md)) feeds the section of
  [`ANCHORS.md`](ANCHORS.md) on what has been published about printed copper-nickel; its DOIs were checked on Crossref
  and the abstracts read on OpenAlex. The search of conference papers, theses and patents
  ([`edison/conference-reports-patents/`](edison/conference-reports-patents/answer.md)) led to three new parts, each
  confirmed in a primary source: Riptide's printed titanium tail section for a DARPA micro-UUV (grade C, scaled from
  its stated 7.5 in diameter), ISE's EBAM titanium variable ballast tank (D) and Puget Sound's cold spray repair of a
  Navy valve actuator's aluminum bore (D). Its other leads are screened out above.
- **Pages read through the lab's network.** The CubXL Pi's tunnel reached pages that refuse the runner: the Navy's
  MIB 2025 Year in Review (all 36 pages), the SIB program's AM page, Metal AM's article on Austal USA, and Marine Depot
  Maintenance Command's slide on the *Kentucky* covers. They confirm figures that earlier runs took from search
  excerpts (101 approved parts installed, DLA's stock buy of 30 diffusers, the first Level I/SUBSAFE contract for
  printed components), date the SSN 774 dive plane rod repair and the USS *Pennsylvania* valve body, and name the
  *Kentucky* part a bunkroom ventilation louver/diffuser.
- **Two new parts from searches of class-society and maker news.** One is SLM Solutions' IN718 pump impeller with an
  internal lattice for a Wärtsilä marine engine, run more than 500 h in a laboratory engine (grade D). The other is the
  MariLight 2 tapping ring, a topology-optimized ring for a deck or tank opening made by DED-Arc at NMIS; Lloyd's
  Register witnessed its hydrostatic and leak tests and then certified it (grade D; NMIS's case study and Metal AM's
  article were read through the lab's network). The same searches turned up Mencast's dual-class WAAM propeller, which
  is already cataloged (the 1.35 m and 400 kg figures in one summary belong to the WAAMpeller), and nothing else new.
- **Searches for new parts that found none:** the Singapore and German navies and Hapag-Lloyd and Maersk (polymer
  parts only), bp, Aker BP and ConocoPhillips, the Coast Guard's "critical submarine part" (a polymer bracket),
  USS *Topeka*'s SUBSAFE part made afloat (no part named) and SINTEF's DAVAMS study (no part named). TKMS's pages now
  redirect, so its hydraulic block row could not be checked again.
- **Grade-ups of the anchor parts.** The sources for the Portsmouth flange, the AML3D tailpieces, the PL114 valve, the
  *Kentucky* covers and the *Nevada* diffusers were searched again for a photo with something of known size. None has
  one (the *Kentucky* slide repeats the desk-mat photo), so all stay at grade D.

- **Edison wave 6** ([`edison/d-grade-part-dimensions/`](edison/d-grade-part-dimensions/answer.md)) asked for published dimensions of 18 groups of grade D parts. Two had them. The Spanish Navy's Babbitt bearing went from grade D to B: the paper's Figure 1 (its CC BY preprint, [doi:10.21203/rs.3.rs-8801170/v1](https://doi.org/10.21203/rs.3.rs-8801170/v1)) is a dimensioned drawing of the half shell. The duplex 2205 "offshore bolt" turned out to be the bolt of a Kongsberg 393 bolt-action rifle, so it moved to *Screened out*. The other 16 groups have no published geometry, and the RAMSSES blades stay at D because the two sources give 7.5 m and 7.9 m for the parent propeller.
- **Racing yachts.** Renishaw's case studies, read through the lab's network, name five Ti-6Al-4V ELI parts printed on RenAM 500 machines for INEOS Britannia's 2024 America's Cup campaign. These are the runner beam end-fitting, the outhaul sheave box, the foil flap fairings, the prototype RB1's bowsprit end and the T6 test boat's mainsheet sheave end. The sheave end's case study gives its mass (1.9 kg, from 2.5 kg of powder against a 21.5 kg billet). They also name the mast ball of the team's T5 test boat (2021 campaign). All six are cataloged at grade D: none has a published dimension or an identified photo. Domin's printed servo valves for the team are screened out (not confirmed). The same searches added APWorks' Scalmalloy forward organizer for ORACLE TEAM USA's wing sail controls (2017, 57 % lighter; whether it raced is not stated) and the grade 23 titanium mainsail pulley Trentino Sviluppo printed for Italy's Nacra 17 crew, who won gold at Paris 2024 (both grade D). Hinckley's Dasher yacht (2017) is screened out: its "3D printed titanium hardware" names no part.
- **Edison wave 7** ([`edison/yachts-workboats-ports/`](edison/yachts-workboats-ports/answer.md)) searched racing and leisure boats, workboats and other civil ships, offshore wind vessels and port equipment. It found no new part. Its three propeller results are already cataloged: the *Epic Salina* NAB blade (Pelagus 3D and Kawasaki Heavy Industries, 2024), and the *Andromède* blades (Naval Group and Centrale Nantes, 2021). Its third result, a 2021 propeller of 2.5 m with five 200 kg blades on a Tripartite-class minehunter, is the *Andromède* propeller again: one review (Tang et al. 2026, [doi:10.3390/met16060596](https://doi.org/10.3390/met16060596)) credits it to the RAMLAB and Damen consortium, but Naval Group's own press release gives the same span, blade count and blade mass for *Andromède*. For racing yachts it found only the INEOS and Land Rover BAR parts already here, and for dredgers, tugs, ferries, fishing vessels, research ships, cruise ships, offshore wind vessels and port equipment (fenders, lock gates, cranes) it found no installed metal AM part.
- **Searches for new parts that found none:** cruise lines (Carnival Maritime was an early customer of Wilhelmsen's printed-parts program, but no metal part is named), the Italian and Norwegian navies (US results only), superyachts (the MX3D keel and the JOME propeller are already cataloged), and ADNOC and Aramco offshore (ADNOC Gas names no part).

The fourth attempt of the resume run (18 December 2026) went after subsea production equipment, underwater vehicles
and deck gear, and fixed two mesh problems:

- **Edison wave 8.** The subsea and topside production search
  ([`edison/subsea-topside-production/`](edison/subsea-topside-production/answer.md)) led to two Saipem parts made with
  Vallourec, both confirmed in their OTC abstracts (read on OpenAlex, because OnePetro refused even the lab's network
  with a bot check): a WAAM 11 in API 6A 10,000 psi weld-neck flange, printed and destructively tested to DNVGL-ST-B203
  AMC 3 (OTC-32364-MS, 2023; grade B, because API 6A's table fixes its dimensions), and a WAAM tee branch built up on the
  run pipe itself, qualified to the contractor's requirements (OTC-35610-MS, 2025; grade D). Its other leads were
  Siemens Energy's SGT-700 vanes and burners (a land and offshore gas turbine, left to the power-generation thread),
  a printed titanium manifold for a well plug with no installation reported, and an Aker BP and Baker Hughes paper that
  names no part. The underwater vehicle, shipboard equipment and deck gear search
  ([`edison/uuv-rov-deck-shipboard-equipment/`](edison/uuv-rov-deck-shipboard-equipment/answer.md)) named only parts
  already cataloged or screened out (the Riptide tail, the LPD 25 pump, the SSN 792 handwheel, the RAMLAB hook, the
  MX3D keel and the Wilhelmsen guide bar) and a university's research hemispheres.
- **About 20 web searches** of navies (Royal Navy, Royal Canadian Navy, Naval Group, Fincantieri, Saab Kockums, BAE
  and Babcock), subsea makers (TechnipFMC, OneSubsea), engine makers (Everllence, formerly MAN Energy Solutions,
  WinGD, mtu), Korean yards (HD Hyundai, Hanwha Ocean), cruise lines and the Coast Guard's 2026 news added one part:
  MAN Energy Solutions' and DTU's printed fuel injection nozzle for a two-stroke marine engine, whose five curved
  spray holes a drill cannot make (Mar-M-247, engine-tested in 2021; grade D). Allied programs that name no part
  (Australia, Finland, France, Canada) are screened out above.
- **Meshes and volumes.** STL files are now written with an absolute chord tolerance, so large curved faces are no
  longer faceted, and the zero-area triangles OpenCascade leaves where faces meet at a point are removed, which makes
  ten more part meshes watertight. Volumes and masses now come from a fine triangulation: `Shape.Volume()` was 30 %
  low on the DEEP blade section and 2 % low on the 350 t hook. Every other part moved by less than 0.4 %. See
  [`_lib/SOURCE.md`](_lib/SOURCE.md).
- **The last six open meshes** (fifth attempt, 18 December 2026). Each came from two surfaces that were tangent or two
  solids that only touched: a flange resting on a strip along a line, lifting eyes as wide as their lugs, a bore as wide
  as the column under it, a swept prong whose bend was tighter than the prong, a passage that stopped on a bore wall,
  and two equal bores meeting at right angles. Each `build.py` now overlaps or offsets them, so every part and print
  piece STL is watertight; see [`_lib/SOURCE.md`](_lib/SOURCE.md).
- **Two parts from RIMPAC 2026** (fifth attempt). SPEE3D's cold spray units made 32 parts during the exercise, 24 by
  reachback at the Knoxville Armory and 8 at sea aboard the Canadian support vessel MV *Asterix*. Two are named, and both
  are now cataloged from SPEE3D's photos: an aluminum bronze junction box cover, printed and machined ashore and
  installed on the ship (grade C, scaled from its bolts and the hand holding it), and a hatch knob printed at sea and
  shown fitted on a deck hatch beside the original (grade D). Earlier runs had screened the knob out because its
  installation was not stated. The cover was not in their notes; Marine Link, which carries both photos, refused the
  runner then.
- **Edison wave 9** (fifth attempt): published dimensions for 14 groups of grade D parts added since wave 6
  ([`edison/dimensions-propulsion-engines-hooks/`](edison/dimensions-propulsion-engines-hooks/answer.md),
  [`edison/dimensions-valves-piping-repairs/`](edison/dimensions-valves-piping-repairs/answer.md)). Almost none are
  published. The one number for a part is the four-prong Huisman hook's span: 1 m, with a weight of 1 t and a hollow
  interior, from an open-access 2020 review ([doi:10.3390/machines8040084](https://doi.org/10.3390/machines8040084)).
  The 80 t prototype's model was redrawn to span 1 m, but that span belongs to the consortium's hollow hook (see the
  hook bullet below). The valves search led to the Naval Postgraduate School's article that
  names the LPD 25 part a stainless steel sprocket bushing, made on Snowbird Technologies' hybrid wire-laser machine.
  That row is updated, and the model is now a split taper bushing, from NPS's public-domain photo. Class-typical values
  for large two-stroke fuel nozzles (five holes of 0.75 to 1 mm on a tip about 15 mm across, from studies of other
  makers' nozzles) were not applied to the MAN nozzle, whose own sizes are still unpublished.
- **Edison wave 10** ([`edison/heat-exchangers-thermal/`](edison/heat-exchangers-thermal/answer.md), fifth attempt)
  asked for printed heat exchangers, coolers, condensers, cold plates and their repairs on ships and offshore units,
  because the brief names heat exchangers and the catalog has one heat-exchange part (the *Polar Endeavour* ejector
  nozzle). It found none installed, in service or in qualification, in any of the four areas it searched. Its nearest
  results are the cataloged Marotta chilled-water valve, BAE Systems' cold spray repair of a seawater valve disc (now
  under *Screened out*), and a 2026 review of AM in defense
  ([doi:10.3390/jmmp10100428](https://doi.org/10.3390/jmmp10100428)) whose naval metal parts are all cataloged
  already. Web searches found only development work, now listed under *Screened out*: Rosswag's printed recuperators
  for the MultiSchIBZ shipboard fuel cell, and two Navy-funded copper-nickel heat-exchanger process programs.
- **Edison wave 11** ([`edison/cladding-ded-cold-spray-repairs/`](edison/cladding-ded-cold-spray-repairs/answer.md),
  retry of the fifth attempt) asked for laser cladding, DED and cold spray repairs of named ship, offshore and
  marine-engine parts that went back into service or were approved, in any language, beyond the 20 already cataloged.
  It found no new one that met every test. Its leads:
  - Stork Gears & Services, which the answer says a 2015 review
    ([doi:10.1016/j.proeng.2015.01.405](https://doi.org/10.1016/j.proeng.2015.01.405)) lists as offering on-site shaft
    laser cladding. Stork's own reference pages, read after the wave, gave the *Husky* tug's 9 m shaft, now cataloged;
  - the same review's KIMI (Greece) and Gall & Seitz (Germany), and Riga Technical University's in-situ crankshaft
    cladding rig, tested only in the lab. KIMI's supplier profile claims a class-approved crankshaft repair by laser
    cladding but names no engine or ship; these are under *Screened out*;
  - a 1999 paper whose abstract says Germanischer Lloyd approved BIAS Bremen's and SLV Rostock's powder-fed laser
    cladding for "certain engine components", which it does not name
    ([doi:10.31399/asm.cp.itsc1999p0418](https://doi.org/10.31399/asm.cp.itsc1999p0418)). It is the earliest class
    approval of laser cladding for marine engine parts found here;
  - the Gdańsk group's laser-clad valve faces on two engines with no ship named (an L22 two-stroke and a 3AL.25
    four-stroke, about 210 hours each), from the paper behind the cataloged *Dar Młodzieży* trial;
  - Moog's cold spray repair of a corroded aluminum actuator for an unnamed naval vessel, from a 2022 review
    ([doi:10.1007/s11666-022-01382-4](https://doi.org/10.1007/s11666-022-01382-4)), which may be one of the Navy actuator
    repairs already cataloged.

  Offshore drilling and riser parts, turbochargers, deck machinery, steering gear, rudders and propeller blades gave
  nothing new, and a 2017 Korean review describes that country's marine-engine repairs as arc and plasma welding. The
  query's list of cataloged parts names USS *Albany* for the cold-sprayed dive plane operating rod; the cataloged rod
  is USS *Virginia*'s (SSN 774). The L22 and 3AL.25 runs, the 1999 abstract and KIMI's profile were checked at the
  source; the 2015 and 2017 reviews and the Moog case are as the answer reports them.
- **Edison wave 12** ([`edison/cruise-ferry-lng-icebreaker-dredger/`](edison/cruise-ferry-lng-icebreaker-dredger/answer.md),
  retry of the fifth attempt) asked about the civil ship types the catalog barely covers: cruise ships, ferries, LNG
  carriers and LNG-fueled ships, icebreakers and research vessels, fishing and fish-farm vessels, dredgers and inland
  vessels, and the yards and equipment makers that build them. It found no new part. Its one result, *Epic Salina*'s
  WAAM NAB blade (Kawasaki Heavy Industries and Pelagus 3D, 2024), is already cataloged; the answer found no class
  society in the review it read, while the cataloged part cites an article in *To Vima* for its DNV-witnessed
  certificate (DNV-ST-B203 AMC 2, EN 10204 3.2).
  It lists what it searched for each type (6 cruise lines, 9 ferry operators, 6 LNG shipping and energy companies, 3
  polar ships plus the NOAA and US Coast Guard fleets, 5 dredging companies, 9 shipyards and 7 equipment makers) and
  found nothing installed, in service or in qualification. Its other leads are not parts on a ship:
  Ramén Valves' titanium control valves (now under *Screened out*), Aidro's valves (the HD3-AMES valve is cataloged),
  and two polymer items (the Green Ship of the Future pilot's printed knobs and caps, and Wärtsilä's carbon-fiber
  cylinder-liner assembly tool). The Ramén passage was checked in the review it came from (Tang et al. 2026,
  [doi:10.3390/met16060596](https://doi.org/10.3390/met16060596)) and on Ramén's own page, and the two polymer items in
  the 2020 review behind them ([doi:10.3390/machines8040084](https://doi.org/10.3390/machines8040084)): nine FDM printers
  on six ships and two rigs (2016 to 2018), and a Markforged tool reinforced with continuous carbon fiber (2019).
- **Web searches** (retry of the fifth attempt). Repair shops were searched by name: LaserBond, Hardchrome, Goltens,
  Damen, Wilhelmsen, KIMI, Gall & Seitz, WWG Engineering, Laser Cladding Singapore, Laser Cladding Venture, Stork and
  DCS Group. Other searches covered MarineShaft's remaining Ship Technology notes, searches in Dutch, German, Chinese
  and Japanese, LinkedIn, printed heat exchangers, and Navy and class-society news from late 2026. They added the
  *Husky* shaft. Everything else they found is already cataloged or is now under *Screened out*: the DEME, DCS,
  KARNO and Radian Forge rows, MarineShaft's remaining notes, and two Chinese papers. A last round (18 December 2026)
  searched for parts installed or approved in December 2026, NAVSEA's regional maintenance center stories (SWRMC,
  SERMC) and offshore operators' news. It found no new part; two more rows went under *Screened out* (Pelagus 3D's
  steering gear valve block and Aker Solutions' *Johan Castberg* count). NAVSEA's SWRMC story could not be read,
  since its server refuses the runner and the lab's network alike, but
  [AM Chronicle's repost](https://amchronicle.com/news/swrmc-s-additive-printing-provides-innovative-solutions-to-meet-fleet-needs)
  gives only capability (metal parts over a ton, a pump fan that costs about $20 to print) and training, with no part
  named on a ship. One search summary gave Mencast's propeller as 1.35 m and 400 kg; the article gives those figures
  for RAMLAB's WAAMpeller, so the Mencast row is unchanged.
- **The 80 t hook prototype redrawn** (retry of the fifth attempt). Offshore magazine's January 2018 photo of Huisman's
  first WAAM crane hook, the one that passed the 80 t load test, shows it upside down in the test rig: two horns on a
  T-shaped body, printed as a flat profile, with a round shank. 3D Printing Industry calls it "a smaller 10 ton
  prototype". The catalog had merged it with the "large four-prong hook" of about 1,000 kg named in the same article
  (four arms spanning 1 m in a 2020 review) and drawn that hook. The model is now the two-horn hook, traced from the
  photo and scaled from the nut on its shank (still grade D). The four-prong hook matches the consortium's hollow hook
  (SWL 325 t, four prongs, over 1 x 1 m, almost 1,000 kg), which was already cataloged.
- **Features that had dropped out** (fifth attempt). A check ran every `build.py` with CadQuery's `cut` and `union`
  wrapped to log any step that left the volume unchanged, and a contact sheet of the 73 grade D renders was read by eye.
  Three models had lost a feature without an error:
  - the DDG hangar door switch bracket's M18 sensor hole, cut 6 to 13 mm behind its upright (an `XZ` workplane's normal
    is -Y);
  - the boiler wallbox's lens and light tube bores, blocked by the plenum's back wall;
  - the DDG hangar door valve subplate's bolt holes (a point listed twice in one cut). It now has four M6 holes, the
    bolt size of ISO 4401-05 (D05) valves.

  All three are rebuilt and watertight. The other no-op steps are redundant channels or links buried inside larger
  features, plus the 36 t hook's shank, kept as a second overlapping solid because OCC's fuse of the two fails.
  The 31 print pieces were checked the same way, by eye and for loose fragments. Two slabs through hollow valve
  bodies (the Seawolf PRV and Hunt Valve bodies) carried a sliver too thin to print (0.8 and 2.4 mm), now dropped with a
  new optional `min_island` setting in `make_print_sections.py`. A second contact sheet, of the 40 grade B and C
  renders, found one more flaw: the Servogear differential-pressure tool's round-to-square transition ended in sharp
  corners under the flange's 5 mm corner radii, so four thin fins stood out under it. The transition is now trimmed to
  the flange's outline.
- **Two print pieces from grade B parts** (fifth attempt): a slab through the Saipem flange's BX-158 ring groove and
  one through the Spanish Navy F86 bearing's shell and rib, both full size on T3; see [`PRINT_FIRST.md`](PRINT_FIRST.md).
- **Every cited link checked** (fifth attempt). Of the 181 URLs cited in the catalog and the `part.yaml` files, 150
  loaded from the runner. Two were dead and are replaced (MARIN's page on the Wageningen series, SLM's SLM 280 page).
  The other 29 were retried through the CubXL Pi's tunnel, and 25 loaded: the Metal AM, navy.mil, navsea.navy.mil,
  USNI, Coast Guard, Marine Corps, ABB and 3dprinting.com pages, plus NAVSEA's SNA 2023 slides and the Marine Depot
  Maintenance Command's slide on the *Kentucky* covers. Their text agrees with the rows that cite them (for example the
  CVN 80 manifold's 1.5 m and 450 kg, the 32 kg Hunt Valve assembly, the 2 in angled SUBSAFE tailpiece and the 15 in
  seal housing). Four still refuse: OnePetro's two OTC papers and ISO's page for ISO 4401 show a bot check (the OTC
  abstracts were read on OpenAlex instead), and ResearchGate refuses the MAN nozzle's DOI. The retry of the fifth
  attempt checked the 26 links it added: all load but ASM's page for the 1999 Germanischer Lloyd paper (its abstract
  was read on Crossref and OpenAlex) and Ship Technology's MarineShaft notes, which were read with a fetch tool. A last
  check of the 16 links added after that found all of them loading, directly or through the lab's network, except
  Ship Technology's. All 1,489 relative links in the Markdown files outside `edison/` resolve. No grade changes: the boiler
  wallbox article's only photo is a portrait, and the full SNA 2023 slides hold the bilge strainer's photo at only
  177 × 135 px, with no readable scale, so both stay at grade D. Every one of the 1,293 dimensions in the 113
  `part.yaml` files has a value, a source and an uncertainty, and all 1,284 relative links in the folder's Markdown
  files resolve.
- **Class-approved laser-cladding repairs** (fifth attempt). MarineShaft, a Danish shaft-line repair shop, publishes
  case notes on repairs by powder laser cladding (DED), most done under a class society's approval or survey. Sixteen
  are cataloged. The first seven: the duplex seal liners of a tunnel thruster's shaft (all three sizes stated, grade B); propeller shafts
  rebuilt with two layers of Inconel 625 under Lloyd's Register, Bureau Veritas and RINA approval; a crankshaft's
  coupling end rebuilt with 16 layers of Inconel 625 and approved by DNV; a chemical tanker's ZF controllable-pitch
  propeller hub and blade carriers, clad with bronze and Inconel 625 (ABS surveyor); and a ferry's 25 t stabilizer fin,
  whose sealing surfaces got four layers (RINA). Six more followed: MT *Keilir*'s two stainless propeller shafts
  (Ø120 × 3,190 mm stated), M/F *Hardingen*'s intermediate shaft (two 0.8 mm layers), the Danish frigate HDMS *Peter
  Willemoes*'s two propeller shafts (over 20 m; worn aft journals clad and one shaft straightened, 2020), M/V *Rolldock
  Sea*'s rudder stock cone (three layers of Inconel 625 under a DNV-approved procedure, 2026), M/S *Finlandia*'s new
  stabilizer gland ring clad with Inconel 625 (returned with Bureau Veritas approval, 2026), and the anchor-handling
  vessel *Skandi Vega*'s 55 t anchor-handling frame, its arms and bearing boss clad before DNV class-approved it (2025).
  The retry of the fifth attempt found three more in MarineShaft's older notes: the rudder stock of the polar research ship
  RRS *Sir David Attenborough* (Ø639 × 5,720 mm; lower cone and upper journal clad, NDT to Lloyd's Register's rules, 2022),
  Corsica Linea's ferry M/F *Paglia Orba*'s controllable-pitch propeller shaft (Ø1058/421 × 18,875 mm; bent in 2021, cold
  straightened and its journals clad, NDT under a Bureau Veritas surveyor), and the welded frame of one of the ferry
  *Stena Saga*'s four Wärtsilä-Pielstick 12PC2.5V main engines, whose 12 liner sealing surfaces, about 6 mm under size,
  were rebuilt in situ with Inconel 625 (2020; no class named). All but the seal liners are grade D: their notes give at
  most a diameter, a length or a mass. Metalock Engineering's two marine laser-cladding cases (a cargo ship's rudder
  bearing seats and an engine's bearing caps) name no ship, size or approval, so they are under *Screened out*, as is
  HMS *Protector*'s propeller shaft coupling end (micro welding). One other shop has a documented case: Stork Gears &
  Services laser clad a 9 m shaft of Heerema's anchor-handling tug *Husky* in its Dutch workshop, within a 43-day
  overhaul at Damen Shipyard Rotterdam (undated, before Heerema replaced the tug in 2013; no class society named). It is
  grade D: the page gives only the length, so it is drawn as one of the tug's two controllable-pitch propeller shafts,
  with the diameter from the class-rule shaft formula for one engine's power.
- **Engine parts rebuilt by laser cladding** (retry of the fifth attempt). Engine makers' service shops and the marine
  engineering literature added three, all grade D:
  - Wärtsilä QuantiServ's QS 50K: the ring grooves of large-bore two-stroke piston heads, rebuilt by robotized laser
    cladding in place of chromium plating (2018; field-tested for 15,000 running hours on a container ship). Drawn from
    the stated 1 m and 1,400 kg;
  - DES Marine Engineering's exhaust valve cages for Deutz TBD645 engines: 20 of 96 overhauls rebuilt the seat with
    Inconel 625 on GGG40 cast iron and machined it to the nominal 109 mm, under a procedure qualified to DIN EN ISO
    15614-7 (a 2026 open-access case study, [doi:10.17402/677](https://doi.org/10.17402/677));
  - two exhaust valves with laser-clad cobalt-base faces in the AL 20/24 engine of the sail training ship *Dar
    Młodzieży*, a university field trial from October 2007: the Stellite 12 type face was sound after 3,000 hours and the
    other failed after 2,000 ([doi:10.12913/22998624/124074](https://doi.org/10.12913/22998624/124074),
    [doi:10.2478/v10077-010-0006-0](https://doi.org/10.2478/v10077-010-0006-0)).

  MAN PrimeServ's (now Everllence's) workshops list piston crown, cylinder cover and exhaust valve reconditioning but say
  nothing about how, so nothing of theirs is cataloged. Two trade articles by MAN Diesel & Turbo authors on laser
  cladding valve seats at PrimeServ Hamburg (*Schiff & Hafen*, 2013) and ship and machinery components (*Euro-Laser*,
  2012) exist only as library records without text ([HAW Hamburg](http://hdl.handle.net/20.500.12738/1180),
  [record](http://hdl.handle.net/20.500.12738/1581)), so they are leads for the paywalled trade press. The notes on Ship Technology refuse the runner and were read with a fetch tool; the Cyprus Shipping News
  copies load. The nine thruster seal flanges and a rudder's micro-welded scratches are under *Screened out*.

Still thin:

- sources not in English: the resume run's queries in eight languages and Edison wave 4 found nothing new, but
  regional trade press and LinkedIn-only announcements in those languages were not read page by page;
- LinkedIn posts: only search results and DCS Group's public company page were read (its cladding post is under
  *Screened out*); posts behind LinkedIn's sign-in were not;
- paywalled trade press;
- the unnamed parts above, which may become catalogable when their makers publish more;
- repair shops other than MarineShaft, Roussakis, Metalock and Stork that clad shafts under class approval: Edison
  wave 11 and web searches by name (LaserBond, Hardchrome, Goltens, Damen, Wilhelmsen, KIMI, Gall & Seitz, WWG Engineering and
  Laser Cladding Singapore, a joint venture with Yanmar) found no other case naming a ship, but shops that publish no case
  notes cannot be found this way;
- heat exchangers and coolers, which the brief names: one part (the *Polar Endeavour* ejector nozzle), because
  Edison wave 10 and the web searches found no printed heat-transfer part in service or in qualification on a ship
  or offshore unit, only laboratory and process work. The nearest to watch are Hyliion's printed KARNO generator
  cores (keel cooled), due for sea trials on the uncrewed USX-1 *Defiant* in 2027, and Pelagus 3D's printed steering
  gear valve block with an integrated heat exchanger, which names no vessel (both under *Screened out*).

## Rebuilding

Python 3.12 with CadQuery 2.8, VTK 9, numpy, scipy, trimesh, PyYAML, matplotlib and Pillow, and a virtual display
for the renders (`Xvfb :97 -screen 0 1280x1024x24 &`).

```bash
python _lib/runbuild.py <slug>     # one part (or several), at most 3 at once, each capped at 3 GB
python build_catalog.py            # catalog.csv and catalog.md
python build_gallery.py            # gallery.md
python make_print_sections.py <slug>
python rank_print_candidates.py
python qa_noop_ops.py             # modeling steps that silently did nothing (a few are expected; see its docstring)
python _lib/runbuild.py context    # the pump-room context view (build the parts it shows first)
(cd context && python shaft_line.py)  # the shaft-line context view (build its three parts first)
python make_release_zip.py [out]   # the release zip, from the built parts and cut pieces (STEP and STL are not in git)
```
