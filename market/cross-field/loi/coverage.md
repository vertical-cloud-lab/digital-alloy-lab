# Who was checked and left out

*DAL issue 639. Organizations looked at for a letter and not given a row, or given a row for a different part, with
the reason. Public sources only.*

## The sixth anchor slot (D1, T2, T3)

ANCHORS_NEXT (PR 630) found the sixth slot a close call: one more regional buyer for D1 or T2, or a second one for
T3, would move N1 out. This run found none, so the six anchors stand and no alternate is proposed.

| Alternate | Regional buyer in the synthesis | What this run found |
|---|---|---|
| `D1-steel-tools` | none | Tooele Army Depot appears only in an archived 2008 capabilities list (3D printing in its pilot model shop); no current metal AM found there, at the Utah Guard or at Fort Carson |
| `T2-steel-instrument` | none | JawsTec (an Idaho service bureau that markets 17-4PH) and Precision Additive (Englewood, Colorado) print metal but are not tied to surgical instruments |
| `T3-vet-tta-cage` | Colorado State University's veterinary teaching hospital (publishes TTA work; purchasing not confirmed) | no second regional buyer found |

## E3 for E2

ANCHORS_NEXT names `E3-sour-valve-trim` as the alternate for `E2-cooled-vane` if leaning on the same gas-turbine
makers as E1 matters more than the score. The E2 letters here don't lean on them: of its eleven targets, only Siemens
Energy (10) and Baker Hughes (8) are turbine makers, and only Siemens Energy is also an E1 target. The top ones are a
utility, labs and an upgrader: Xcel Energy (20), already running PSM's printed vanes, then Colorado School of Mines
and EPRI (16), and Utah State and PSM (15). Xcel is also the highest-scoring target outside I1. So E2 stays. E3's
buyers (oil-and-gas valve makers and operators) were not searched this round.

## Energy (E1, E2)

- **Woodward (Fort Collins, Colorado).** No source tied it to industrial gas-turbine burners, as the synthesis
  also found. Not added.
- **Platte River Power Authority (Fort Collins, Colorado).** Its Rawhide station (four 7EAs and one 7FA) took a
  PSM combustor upgrade on one unit; no printed part is mentioned
  ([CCJ, 2024](https://www.ccj-online.com/2024-psm-asset-managers-conference-users-share-experience-with-501f-and-7ea-projects/)).
  A possible later E1 or E2 row if it plans hydrogen or a hot-gas-path upgrade.
- **LADWP.** Operates the IPP Renewed site for IPA; covered by the IPA rows.
- **Operators of the SGT-800 itself (E2's stand-in).** A web search (2026-12-23) found no SGT-800 plant in Utah or
  the Intermountain West; the US units it found are in Michigan. The regional E2 targets run 501F-class units
  instead, the frame PSM prints vanes for.
- **Alloyed (Oxford, UK).** Maker of ABD-900AM and co-author of the EPRI and PSM work; outside the US, so left for
  a later round.
- **University of Stuttgart (E1) and Siemens Energy's Finspång site (E2).** The stand-ins' own makers; Stuttgart is
  outside the US and Finspång is covered by the Siemens Energy rows.
- **Baker Hughes: now a national E2 row.** The energy catalog
  (`reference-parts/energy/baker-hughes-novalt12-am-s1n-nozzle-sector`) cites an IGTC 2023 paper by Baker Hughes
  engineers: five printed first-stage nozzle sectors in a commercial NovaLT12, past 20,000 hours. The catalog
  cites the paper through an Edison answer, and the paper was not found here. Baker Hughes' own ASME papers were:
  it redesigned the Frame 5/1 stage 1 nozzle (GT2024) and a PGT5A nozzle (GT2025) for printing, so it has a row on
  those.
- **Parker Aerospace's gas turbine fuel nozzle business (national).** 3D Printing Industry reported in June 2019
  that its PowerGen Division would print the fuel atomization nozzles for Vericor's TF50F oil-field gas turbine,
  Parker Aerospace's first contract for printed fuel nozzles
  ([3D Printing Industry](https://3dprintingindustry.com/news/vericors-gas-turbine-to-use-parker-aerospace-3d-printed-parts-157390/)).
  Parker's own pages and the release's reprints refused every automated request (runner, lab network, browser), so
  it is a lead for an E1 row in a later round rather than a row now.
- **Commercial creep laboratories outside the region.** Not added: INL, Utah State and Colorado School of Mines
  cover creep testing in the region.

## Medical (I1, I3)

- **Ortho Development (Draper, Utah).** Not confirmed to sell printed cages (as in the synthesis). Not added.
- **University of Utah Health and Intermountain Health.** No point-of-care program for printed titanium implants
  was found; Intermountain's Transformation Center prints anatomic models for surgical planning
  ([Intermountain](https://intermountainhealthcare.org/blogs/article/3d-printed-model-helps-intermountain-doctors-remove-a-complicated-brain-tumor)).
  Either could become an I3 row if it starts point-of-care manufacturing like Walter Reed's.
- **Contract printers of titanium cages.** Thread 1 lists Lincotek, Tecomet, Orchid Orthopedic Solutions, Marle,
  Croom Medical, 3D Systems, Oerlikon, PrinterPrezz and Amnovis as printers for spine makers. A web search
  (2026-12-23) for printers of titanium spinal implants in Utah and the Intermountain West turned up others outside
  the region, such as Tangible Solutions (Ohio) and Armadillo Additive (Texas), but none in it. 3D Systems
  (Littleton, Colorado) is the one regional printer, and it has rows. FDA's registration data then turned up Zigg
  Design (Nibley, Utah), listed as contract manufacturer of Vy Spine's printed FortiVy cage; no public source says
  whether it prints, so it was added as an I1 row. Spinepoint's March 2026 release says Oaktree Additive (Tampa,
  Florida) prints the Flex-Z's porous titanium, so Reno's newest maker buys its printing outside the region. Who
  prints for the other regional makers is still the first question on each call.
- **Other regional establishments in FDA's registration data.** A sweep of FDA's registration and listing data
  ([openFDA](https://open.fda.gov/apis/device/registrationlisting/), 2026-12-23) for the interbody-cage product codes
  (MAX, ODP, OVD, OVE) in Utah and the Intermountain West added Addivation Medical (Reno) and Zigg Design (Nibley) as
  rows, and confirmed that 3D Systems' Littleton site makes interbody devices for other companies. It also found
  these, which were not added:
  - Blustone Synergy (Pueblo, Colorado): its Lavaflow cages are PEEK with a titanium plasma coating (K203520), not
    printed.
  - Boulder BioMed (Boulder, Colorado): listed as contract sterilizer of Carlsmed's printed aprevo cages, not as
    their maker. It could help later with cleaning and sterilizing printed lattices.
  - Nypro Healthcare Baja's Albuquerque site (New Mexico): listed as contract manufacturer and sterilizer for
    DePuy Synthes' printed EIT Cellular Titanium and CONDUIT cages, whose listed maker is EIT in Germany.
  - Paragon Medical (Smithfield, Utah) and XCIX Design (Richmond, Utah): contract manufacturers listed for
    interbody-cage codes without device names. No source read shows either one printing titanium in Utah;
    Paragon Medical prints porous titanium implants, mostly for shoulders and extremities, at its Pierceton,
    Indiana campus ([Inside Indiana Business, 2021](https://www.insideindianabusiness.com/articles/paragon-builds-16m-3d-printing-center-for-implants)).
    Both are in Cache Valley with Zigg Design, so one trip could cover all three.
  - SINTX Technologies (Salt Lake City): contract manufacturer of silicon nitride cages, not titanium.
- **Stryker's Facial iD (patient-specific CMF plates).** In the medical catalog; Stryker's spine business moved to
  VB Spine, and one Stryker row was enough for this round.
- **Onkos Surgical and Paragon 28's other printed implants.** In the catalog. Paragon 28's patient-specific printed
  titanium lattice plates (K183011, first cleared by Additive Orthopaedics) are in its I3 row.
- **Other regional I3 makers: none found in FDA's records.** A search of FDA's 510(k) data (openFDA, 2026-12-23)
  for devices with "patient-specific", "personalized" or "custom" in the name, and for bone and cranial plates
  (product codes JEY and GWO), from applicants in Utah and the Intermountain West, found only Paragon 28's MAVEN
  patient-specific instruments (K202019, K223227) and 3D Systems' VSP PEEK cranial implant (K231834). Both
  companies already have I3 rows. The other plate clearances in the region date from 2014 or earlier (one is
  Innovasis's cranial system, K141644). FDA's registration data, which show where a device is listed now whoever
  cleared it, add Paragon 28's listing of Additive Orthopaedics' patient-specific printed lattice plates (K183011),
  now in its row. They also list regional makers of standard bone-fixation plates (product code HRS), such as The
  Orthopaedic Implant Company (Reno), OsteoCentric Technologies (Logan) and McGinley Orthopaedic Innovations
  (Casper), none of them patient-specific.

## Nuclear (N1, N2)

- **Palo Verde's co-owners (Salt River Project, PNM and others).** APS operates the plant and buys its fuel, so the
  letter belongs with APS.
- **Energy Northwest (Columbia, Washington).** Columbia is the nearest BWR, buying fuel from Global Nuclear Fuel
  (thread 1's `data/n1_buyers.csv`), but it is in the Pacific Northwest, outside the region. Global Nuclear Fuel
  itself now has a national N1 row: its GNF4 fuel uses its Defender+ debris filter, and its 2024 patent on such
  filters says they may be printed.
- **University of Utah's TRIGA reactor.** A low-power teaching and research reactor, not a route for
  irradiation-damage tests in capsules.
- **Center for Advanced Energy Studies (Idaho Falls).** Its characterization suite serves NSUF users; covered by
  the INL and NSUF rows.
- **Utah Water Research Laboratory (Utah State).** No nuclear flow work found; the N1 row is Utah State's
  Experimental Fluid Dynamics Laboratory instead.
- **TerraPower and Oklo.** No tie to printed capsules or debris filters found.
- **EPRI's fuel reliability work.** Debris caused about a third of identified PWR fuel failures in 2011-2015 (IAEA
  NF-T-2.5, cited in the APS row), but no EPRI fuel-reliability source was read in this run. EPRI has an E2 row,
  and its fuel program can be asked in the same call.
