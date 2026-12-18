# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted, and nothing was sent or signed. Facts checked 2026-12-17 and 18.*

Who could write a part-specific letter of intent (LOI) for each of the six anchor parts, and what each letter would
ask for. Targets buy, make, sustain or test the part or its family: Utah first, then the rest of the Intermountain
West (AZ, CO, ID, MT, NV, NM, WY), then the rest of the US.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value: the role to approach, an opening sentence for its e-mail, what they'd gain, what the letter would state (part, volume, qualification route, what they'd provide), scores with reasons, sources |
| [`loi_letters.md`](loi_letters.md) | letter text for each part, in the signer's voice |
| [`loi_template.md`](loi_template.md) | the one-page template, and the solicitation rules to check first |
| [`loi_outreach.md`](loi_outreach.md) | a first e-mail per target type (under 170 words with the target's opening sentence) and the questions for the first call |
| [`loi_targets.yaml`](loi_targets.yaml), [`build_loi_targets.py`](build_loi_targets.py) | the CSV's source and its build, which refreshes the tables below and fails on contact details, a long e-mail or a letter longer than a page |

## Ten to ask first

The best-scoring regional targets, covering all six parts (likelihood x value in brackets).

| # | Target | Parts | Why first |
|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB: the 574th AMXS (the F-22 depot) and RAPID (its reverse-engineering and AM lab) | P5 (20), P4 (16) | installed the anchor bracket in Dec 2018; BYU's 2022 education partnership agreement with the Air Force covers work with Hill personnel |
| 2 | Space Dynamics Laboratory, North Logan | P2 (20) | co-designed and qualified the anchor tank with Velo3D (2024) |
| 3 | Weather Stream (Orbital Micro Systems), Boulder | P6 (20) | flew a printed feedhorn made in the same batch as the anchor on its first satellite (2019) and builds its sounders in-house; NOAA award in Aug 2026 |
| 4 | Optisys, Salt Lake City | P6 (16) | prints aluminum horn arrays in batches for constellations, says its process holds RF tolerances to 110 GHz (the anchor is at 118.75) and patented one-piece printed dual-band feeds (2025); pitch the lab as an alloy and process partner, not a rival |
| 5 | University of Colorado Boulder, PolarCube team | P6 (16) | designed the anchor horn; ask with Weather Stream, which its professor helped found |
| 6 | Ursa Major, Berthoud | P1 (16) | prints and hot-fires its own engines (more than 80% printed by mass), now mostly for defense and while going public (2026); ask for requirements and test data, since it keeps injector designs in-house |
| 7 | Beehive Industries, Centennial | P3 (16) | prints its Frenzy turbojets' fuel nozzles and fuel manifold into one center-frame part, in full-rate production (2026), and has applied for patents on metering holes finer than direct printing can make |
| 8 | AFLCMC F-22 Division (its program director and product support manager are at Hill) | P5 (15) | the natural signer of an AFWERX Phase II Government Engagement Memorandum for the bracket |
| 9 | Agile Space Industries, Durango | P1 (12), P2 (12) | printed a hydrazine preburner (2023), filed a patent application on printed thruster injectors (published 2024) and makes piston tanks (aluminum, its products page says); its stands are hypergolic, so ask for coupon tests |
| 10 | Barnes Aerospace, Ogden | P4 (12) | makes titanium pylon fairing assemblies (superplastic forming, diffusion bonding), with no printing yet |

Just outside the ten: Williams International (Ogden, 12), Utah's engine maker, whose FJ44 uses a slinger fuel
nozzle, so ask about printed combustor parts in general; and 47G, Utah's aerospace and defense association (10), whose
letter would be general but which can introduce the lab to its more than 200 members.

## Top targets per part

<!-- BEGIN:top -->
62 targets (44 companies); 39 in Utah or the Intermountain West; 18 with a named public speaker; 50 with a volume figure of their own; volumes from thread 1's `part_volumes.csv` at commit d9b69bc6 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `P1-injector` (11) | Ursa Major (16) | NASA Marshall (15) | Sierra Space (12) | Agile Space Industries (12) | Phantom Space (12) |
| `P2-tank` (11) | Space Dynamics Laboratory (20) | Agile Space Industries (12) | Orbit Fab (12) | True Anomaly (12) | Velo3D (12) |
| `P3-fuelnozzle` (9) | Beehive Industries (16) | Parker Aerospace (15) | Williams International (12) | Woodward (12) | Honeywell Aerospace (12) |
| `P4-pylonbracket` (10) | Ogden ALC (574th AMXS and RAPID) (16) | Wichita State's NIAR (16) | Barnes Aerospace (12) | Norsk Titanium (12) | Airbus (10) |
| `P5-kickbracket` (10) | Ogden ALC, 574th AMXS (F-22 depot) (20) | Ogden ALC, RAPID lab (16) | AFLCMC F-22 Division (15) | KIHOMAC (12) | Kitco Defense (12) |
| `P6-horn` (11) | Weather Stream (Orbital Micro Systems) (20) | Optisys (16) | University of Colorado Boulder (16) | Custom Microwave (12) | NIST Boulder (12) |

Companies only (the `sector` column), best three per part, with where they are:

| Part | 1 | 2 | 3 |
|---|---|---|---|
| `P1-injector` | Ursa Major, CO (16) | Sierra Space, CO (12) | Agile Space Industries, CO (12) |
| `P2-tank` | Agile Space Industries, CO (12) | Orbit Fab, CO (12) | True Anomaly, CO (12) |
| `P3-fuelnozzle` | Beehive Industries, CO (16) | Parker Aerospace, OH (15) | Williams International, UT (12) |
| `P4-pylonbracket` | Barnes Aerospace, UT (12) | Norsk Titanium, NY (12) | Airbus, NC (10) |
| `P5-kickbracket` | KIHOMAC, UT (12) | Kitco Defense, UT (12) | Lockheed Martin F-22 Sustainment, UT (10) |
| `P6-horn` | Weather Stream (Orbital Micro Systems), CO (20) | Optisys, UT (16) | Custom Microwave, CO (12) |
<!-- END:top -->

## What the research found

- **P1:** no Utah maker of liquid-engine injectors (Northrop Grumman's Utah sites build solid motors); the nearest are
  Ursa Major, Sierra Space and Agile in Colorado, and Sierra Space sells hot-fire time on test cells that burn LOX and
  hydrogen, the anchor's propellants. In Utah, USU's Propulsion Research Laboratory could cold-flow and hot-fire
  subscale injectors on campus (8). Rocket Lab and Rocketdyne print injectors themselves and score low on likelihood.
- **P2:** the tank's own team (SDL, Velo3D, and ATI, which printed the full-ESPA version), then Colorado's cluster:
  Agile's piston tanks, Lockheed Martin's printed titanium tank domes, Orbit Fab's shuttles and depots, and True
  Anomaly and MDA Space USA (formerly Blue Canyon), which buy tanks or propulsion. Momentus (California) flew its
  own printed titanium tank in 2026, and says it held pressure in its flight test. The tank paper leaves vane
  expulsion and use with real propellant unqualified, and SDL says it wants to pursue both.
- **P3:** Beehive (Centennial, CO) prints its Frenzy turbojets' fuel nozzles and manifold into one center-frame
  part, now in full-rate production, which puts it first (16). Nearby makers print less: Williams (Ogden) uses a
  slinger nozzle, Woodward builds nozzles in Michigan, and Honeywell (Phoenix) co-designed a printed combustor in the
  FAA's ASCENT Project 070. Nationally, Parker (15): AA TECH, its venture with GE in Clyde, NY, builds LEAP nozzles
  around the tips GE prints in Auburn (2014). Solar Turbines (San Diego) engine-tested a printed injector made to be
  interchangeable with its production one (2024).
- **P4:** Arconic printed the bracket in 2017 and is now Howmet, with no public sign it still prints it. Utah's
  titanium shops form and machine; Wencor develops replacement (PMA) parts in Provo; Wichita State's NIAR leads the
  L-PBF Ti-6Al-4V allowables work.
- **P5:** the customer is in Utah: the F-22 depot, the program office's leads and RAPID are at Hill. Two Utah firms
  make parts for aging aircraft without printing: KIHOMAC (Layton) reverse-engineers them, and Kitco Defense
  (Provo, a Wencor company) builds A-10 wing sub-assemblies and kits from government drawings and works the Air
  Force's source-approval (SAR) route.
- **P6:** a printed feedhorn from the anchor's own manufacturing batch flew in 2019, in CU's MiniRad radiometer on
  Weather Stream's first satellite, and the horn's designers (CU Boulder) and testers (NIST) are nearby. The band
  also flies in volume: Tomorrow.io has launched 15 of the 18 TROPICS-derived sounder CubeSats it ordered from Blue
  Canyon's Boulder factory (now MDA Space USA), each with seven channels near 118.75 GHz and, in TROPICS' layout,
  two feed horns. Custom Microwave's printed feeds stop at about Ka band.
- **Patents** in the part families: Parker (a one-piece printed airblast nozzle, 2023) and Woodward (a partly printed
  swirler tip, 2021) for P3, and Beehive's pending one-piece combustor and sub-0.33 mm metering holes; Agile (an
  injector printed with its chamber, published 2024) for P1; Optisys (one-piece printed dual-band feeds, 2025) for P6.
  USPTO lists none for Ursa Major. Offer these makers process and alloy data, not designs.
- **Checked and left out:** York Space Systems (P2: electric propulsion), Spire (P6: no channel near 118 GHz) and
  Thomas Keating (P6: it made the TROPICS feedhorns, but in the UK), each explained in a row's notes; and Moog (P5),
  whose Salt Lake County site assembles a turreted weapon system
  ([2018](https://www.moog.com/news/operating-group-news/2018/Moog-SLC-Operations.html)) and whose [sustainment
  page](https://www.moog.com/markets/defense/sustainment.html) lists additive manufacturing only as a service.
- **AFWERX:** Phase I needs no memo; Phase II needs a Government Engagement Memorandum with one CAC signature from the
  Air Force customer (see `loi_template.md`).
- **Beyond aerospace:** DAL #569's threads (#574 to #580) catalog printed parts for the Navy, land defense, fission,
  fusion, power generation and medical devices; a later wave of letters can reuse this YAML, rubric and e-mails. Leads
  from this list: Solar Turbines (P3) for power generation (#578, which lists its printed injector); ATI (P2), which
  runs a Sapphire XC for Bechtel Plant Machinery's naval nuclear parts (2024), for the Navy (#574) and fission (#576);
  and Norsk Titanium (P4), which began deliveries on a submarine development contract in 2026, for the Navy. For
  implants, #579's catalog (PR #600) found FDA clearances for printed titanium implants citing ASTM F2924, which P2,
  P4 and P5 also cite, and F3001, so the same titanium coupon data would serve a medical wave.

## Alternates: keep the six anchors

- **Bradford Comet bracket (P2):** fits FT-1 only at 0.55x, and its supply chain is in Europe.
- **GE90-94B T25 housing (P3):** a one-time retrofit of about 400 engines, with no regional makers.
- **Trident II D5 backshell (P6):** a better print, but its only buyers are national and security-restricted; the
  horn has a regional market.

## How the scores work

Both run 1 to 5, each with a one-line reason in the CSV; the rank is their product (ties go to the regional target,
then the higher value).

- **Likelihood** of a signed, non-binding letter within about three months of a good ask. 5: regional with a BYU or
  Utah AM link, or publicly invites partners on this part; 4: regional, or keen on outside AM partners; 3: needs a
  warm introduction; 2: a large OEM that makes the part in-house, or an office limited in what it can sign; 1: a
  competitor, or no link.
- **Value** of the letter. 5: owns or buys the anchor part; 4: buys or makes the family in volume, or owns the
  qualifying test; 3: a credible user or integrator; 2: indirect (a consortium); 1: minimal.

## Rules this list follows

- **Names** only where a linked public source shows the person speaking on the part or its family; otherwise a
  role. Never staff at government labs or at the lab's partners. Titles from past years may be out of date.
- **No contact details:** no e-mail addresses, phone numbers or street addresses; the build fails on one.
- **Every row was read twice** against its own sources, the second time on 18 Dec, which corrected most rows and
  changed ten scores (each is in the commit history); USU's Propulsion Research Laboratory (P1) was added that day.
  The top companies' own sites were also read that day, which corrected Agile's tank alloy and updated Ursa Major,
  Optisys, Weather Stream, Sierra Space and Custom Microwave (on its parent Lyntris's site). All 62 rows are
  `verified`: every fact was read on a source page (through the lab's browser route, an Internet Archive copy or
  USPTO's patent search where a page refuses the runner), and open questions and the lab's own proposals are marked in
  the notes. All 296 source links were checked on 18 Dec; only BAE's two WSF-M pages could not be reached.
- **Volumes** are thread 1's estimates (issue 570, PR #591: `market/part_volumes.csv` at `d9b69bc6`), plus figures
  specific to the target; rebuild with `--volumes <file> --volumes-ref <commit>`, and add `--check` to confirm the
  CSV, README table, letters and this file's link count are current. In the letters the volume is a note for the
  drafter; the signer states their own need.
- **Qualification routes** name the main standards only, the same ones as thread 3's `qualification/test_matrix.csv`
  (issue 572, at `a92010e`), which has the tests, specimen counts, cost and time. P4 adds two it doesn't list: 14
  CFR Part 21 subpart K for a replacement part (PMA), and SAE AMS7028 (HIPed L-PBF Ti-6Al-4V, Dec 2024), which
  NIAR's specification cites.

## Using it

1. Pick a target from the CSV; its `outreach_email` column names the draft in `loi_outreach.md`, and its
   `email_hook` replaces the draft's bracketed sentence about the reader.
2. Ask for 20 minutes first (the questions are at the end of `loi_outreach.md`), then send the part's letter from
   `loi_letters.md` as a draft for them to edit. For the call, thread 2's animations (issue 571, PR #598, drafts)
   show where each part sits in its system and how it is tested, and thread 5 (byu-vcl PR 580) simulates the lab's
   campaign for each part, from alloy discovery to qualification.
3. Check the solicitation's rules on letters before drafting (`loi_template.md`).
4. Signed letters and any contact details go in the proposal's private folder, never in this repo.
