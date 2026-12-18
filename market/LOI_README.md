# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted, and nothing was sent or signed. Facts checked 17 and 18 Dec 2026.*

Who could write a part-specific letter of intent for each of the six anchor parts, and what each letter would ask
for. Targets buy, make, sustain or test the part or its family: Utah first, then the rest of the Intermountain West
(AZ, CO, ID, MT, NV, NM, WY), then the rest of the US.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value: the role to approach, what they'd gain, what the letter would state (part, volume, qualification route, what they'd provide), both scores with reasons, an opening sentence for the e-mail, and sources |
| [`loi_letters.md`](loi_letters.md) | each part's letter, in the signer's voice |
| [`loi_template.md`](loi_template.md) | the one-page template, and the solicitation rules to check first |
| [`loi_outreach.md`](loi_outreach.md) | a first e-mail per target type, and the questions for the first call |
| [`export_loi_docs.py`](export_loi_docs.py) | writes the letters and the template as .docx (drafter's notes on page 2) and the targets as .xlsx, with each target's first e-mail and a tracker sheet, for the draft release |
| [`loi_targets.yaml`](loi_targets.yaml), [`build_loi_targets.py`](build_loi_targets.py) | the CSV's source and its build, which refreshes the tables below and fails on contact details, an e-mail of 170 words or more, or a letter longer than a page |

## Ten to ask first

The best-scoring regional targets, covering all six parts (likelihood x value in brackets).

| # | Target | Parts | Why first |
|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB: the 574th AMXS (the F-22 depot) and RAPID (its AM lab) | P5 (20), P4 (16) | installed the anchor bracket in 2018; BYU's 2022 education partnership agreement with the Air Force covers work with Hill |
| 2 | Space Dynamics Laboratory, North Logan | P2 (20) | co-designed and qualified the anchor tank with Velo3D (2024) |
| 3 | Weather Stream (Orbital Micro Systems), Boulder | P6 (20) | flew a printed feedhorn from the anchor's own batch (2019) and builds its sounders in-house |
| 4 | Optisys, Salt Lake City | P6 (16) | prints aluminum horn arrays for constellations; pitch the lab as an alloy and process partner, not a rival |
| 5 | University of Colorado Boulder, PolarCube team | P6 (16) | designed the anchor horn; ask with Weather Stream |
| 6 | Ursa Major, Berthoud | P1 (16) | prints and hot-fires its own engines, and found in 2022 that printed fluid holes flow differently from machine to machine; ask for requirements and test data |
| 7 | Beehive Industries, Centennial | P3 (16) | prints its turbojets' fuel nozzles and manifold into one part, in full-rate production (2026), and expects 3,000 to 5,000 engines in 2027 |
| 8 | AFLCMC F-22 Division (its program director and product support manager moved to Hill in 2020) | P5 (15) | the natural signer of an AFWERX Phase II Government Engagement Memorandum for the bracket |
| 9 | Agile Space Industries, Durango | P1 (12), P2 (12) | prints its own injectors and, it says, titanium tanks developed with NASA; its stands are hypergolic, so ask for coupon tests |
| 10 | Barnes Aerospace, Ogden | P4 (12) | makes titanium pylon fairing assemblies, with no printing yet |

Just outside the ten: Williams International (Ogden, 12), whose FJ44 uses a slinger fuel nozzle, so ask about printed
combustor parts in general; KIHOMAC (Layton) and Kitco Defense (Provo), 12 each, which make parts for aging aircraft
and could sign for P5 alongside Hill; and 47G, Utah's aerospace and defense association (10), which can introduce the
lab to its more than 200 members.

## Top targets per part

<!-- BEGIN:top -->
74 targets, 54 of them at 50 companies; 43 in Utah or the Intermountain West; 22 with a named public speaker; 60 with a volume figure of their own; volumes from thread 1's `part_volumes.csv` at commit d9b69bc6 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `P1-injector` (14) | Ursa Major (16) | NASA Marshall (15) | Sierra Space (12) | Agile Space Industries (12) | Phantom Space (12) |
| `P2-tank` (13) | Space Dynamics Laboratory (20) | Agile Space Industries (12) | Orbit Fab (12) | True Anomaly (12) | Velo3D (12) |
| `P3-fuelnozzle` (11) | Beehive Industries (16) | Parker Aerospace (15) | Williams International (12) | Woodward (12) | Boom Supersonic (12) |
| `P4-pylonbracket` (10) | Ogden ALC (574th AMXS and RAPID) (16) | Wichita State's NIAR (16) | Barnes Aerospace (12) | Norsk Titanium (12) | Airbus (10) |
| `P5-kickbracket` (11) | Ogden ALC, 574th AMXS (F-22 depot) (20) | Ogden ALC, RAPID lab (16) | AFLCMC F-22 Division (15) | KIHOMAC (12) | Kitco Defense (12) |
| `P6-horn` (15) | Weather Stream (Orbital Micro Systems) (20) | Optisys (16) | University of Colorado Boulder (16) | Custom Microwave (12) | NIST Boulder (12) |

Companies only (the `sector` column; issue 568 asks for letters "more on the commercial side"), best three per part, with where they are:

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

- **P1:** no Utah injector maker was found. The nearest are Ursa Major, Sierra Space (which sells LOX and hydrogen
  hot-fire time) and Agile in Colorado; USU's Propulsion Research Laboratory could test subscale injectors in Utah.
  The national engine makers (Rocket Lab, Rocketdyne, Firefly, Relativity, Blue Origin) print in-house, so they rank
  low; Stoke (12) does too, but QuesTek developed a printable superalloy for its Zenith engine (2025). NASA's own
  tests make the case for new injector alloys: an Inconel 625 injector eroded heavily after 10 starts, while printed
  GRX-810 ones ran up to 84 (Jun 2026).
- **P2:** the tank's own team (SDL, Velo3D, and ATI, which printed the full-ESPA version), then Colorado's makers and
  buyers, among them Agile, which said in 2024 that it had developed printed titanium tanks with NASA. The tank paper
  leaves vane expulsion and real propellant for later, which a letter can ask about. Nationally, Moog has printed and
  tested a titanium tank with its diaphragm built in (no flight announced).
- **P3:** Beehive prints fuel nozzles into its turbojets' center frame, and Boom (Denver) rig-tests its own prototype
  nozzle; Williams uses a slinger nozzle, and Woodward builds nozzles in Michigan. Nationally, AA TECH (Parker and
  GE) builds LEAP nozzles around GE's printed tips, and Solar Turbines engine-tested an interchangeable printed
  injector (2024).
- **P4:** Arconic printed the bracket in 2017 and is now Howmet, with no public sign it still does. Utah's titanium
  shops form and machine; Wichita State's NIAR leads the L-PBF Ti-6Al-4V allowables work.
- **P5:** the customer is at Hill: the F-22 depot, the program office's leads and RAPID. KIHOMAC (Layton) and Kitco
  Defense (Provo) make parts for aging aircraft without printing; Kitco works the Air Force's source-approval route.
  The other two Air Force depots, Oklahoma City and Warner Robins, print parts too, but for other fleets.
- **P6:** a horn from the anchor's own batch flew in 2019 on Weather Stream's first satellite, and its designers (CU)
  and testers (NIST) are nearby. Tomorrow.io has launched 15 of 18 TROPICS-derived sounders with channels near 118.75
  GHz. For NASA's INCUS radars, JPL chose a one-piece cast feed over Custom Microwave's printed AlSi10Mg horns
  (2025), for less mass and no fasteners: a one-piece print with fine surfaces is what to show.
- **Patents** in the families (Parker, Woodward and Beehive for P3; Agile for P1; Optisys for P6): offer these makers
  process and alloy data, not designs.
- **Left out, with reasons:** SpaceX (prints Raptor 3 parts in-house on licensed Velo3D technology,
  [2024](https://www.metal-am.com/spacex-debuts-raptor-3-engine-further-enhanced-with-metal-additive-manufacturing/));
  York (electric propulsion), Impulse Space and Benchmark (no public printed tank); Sierra Turbines (nothing recent);
  StandardAero and Delta TechOps (LEAP shops outside the region; StandardAero's is
  [in Texas](https://www.aviationpros.com/aircraft/maintenance-providers/mro/press-release/53029249/cfm-international-cfm-cfm-and-standardaero-expand-leap-open-mro-network));
  Moog for P5 (its Utah site
  [assembles a turret](https://www.moog.com/news/operating-group-news/2018/Moog-SLC-Operations.html)); Spire (no
  channel near 118 GHz); and makers and buyers outside the US (Thomas Keating; Golden Devices, whose cast feed won
  INCUS; Safran and the foreign LEAP shops; ESA; thread 1's other makers abroad).
- **Thread 1's other buyers, without a row** (they get their part's e-mail): bus and satellite makers (Apex,
  Millennium, Terran Orbital and Starfish Space for P2; Northrop Grumman, Lanteris (formerly Maxar), Boeing and radar
  and Earth-observation startups for P6), through which operators such as Viasat, Intelsat and SES buy; for P1,
  L3Harris, which kept the RS-25 (Marshall's row covers RAMPT's RS-25 work), Northrop Grumman (no printed injector
  work found), and Vaya Space, Vast and X-Bow (no link to the lab); the P5 primes and the Navy and Army depots (other
  fleets or engines); and the bureaus Directed Manufacturing, Sintavia and Carpenter Additive.
- **Beyond aerospace** (DAL #569's threads, #574 to #580): Solar Turbines, GE Vernova (which sells a printed nozzle
  for 7E and 9E turbines) and Boom (its 42 MW Superpower turbine, built on its engine's technology) for power
  generation (#578); ATI, which prints naval nuclear parts for Bechtel Plant Machinery (2024), for the Navy (#574)
  and fission (#576); Norsk Titanium, on a submarine contract (2026), for the Navy. Printed titanium implants cite
  ASTM F2924 and F3001 (#579, PR #600), so the titanium coupon data would serve a medical wave too. Those threads
  can reuse the template.

## Alternates: keep the six anchors

- **Bradford Comet bracket (P2):** fits FT-1 only at 0.55x, and its supply chain is in Europe.
- **GE90-94B T25 housing (P3):** a one-time retrofit of about 400 engines, with no regional makers.
- **Trident II D5 backshell (P6):** a better print, but its buyers are national and security-restricted; the horn
  has a regional market.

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
- **Checked:** every row was read against its sources on 18 Dec (earlier runs' rows twice, which changed eleven
  scores), through the lab's browser route or an Internet Archive copy where a page refuses the runner. Open
  questions and the lab's own proposals are marked in the notes. All 355 source links were checked on 18 Dec.
- **Volumes** are thread 1's estimates (issue 570, PR #591: `market/part_volumes.csv` at `d9b69bc6`) plus figures
  specific to the target. In the letters the volume is a note for the drafter; the signer states their own need.
  Rebuild with `--volumes <file> --volumes-ref <commit>`; `--check` confirms that every output is current.
- **Qualification routes** use the standards in thread 3's `qualification/test_matrix.csv` (issue 572, at
  `a92010e`), which has the tests, specimen counts, cost and time. P4 adds 14 CFR Part 21 subpart K for a replacement
  part (PMA) and SAE AMS7028 (HIPed L-PBF Ti-6Al-4V).

## Using it

1. Pick a target from the CSV. Its `outreach_email` names the draft in `loi_outreach.md`, and its `email_hook`
   replaces the draft's bracketed sentence about the reader.
2. Ask for 20 minutes first (the questions are at the end of `loi_outreach.md`), then send the part's letter from
   `loi_letters.md` as a draft for them to edit (a .docx of each is in the draft release). Thread 2's animations
   (issue 571, PR #598) show where each part sits and how it is tested; thread 5 (byu-vcl PR 580) simulates each
   part's campaign from alloy discovery to qualification.
3. Check the solicitation's rules on letters first (`loi_template.md`): AFWERX Phase I needs no letter, and Phase II
   needs a Government Engagement Memorandum with one CAC signature from the Air Force customer. Its new
   Strategic Breakthrough Awards will also ask for 1:1 matching funds and a written commitment of follow-on funding.
   NSF and DOE calls may take only short collaboration letters (and commitment letters from team members).
4. Track each ask in the .xlsx's tracker sheet. Signed letters, contact details and the filled-in tracker go in the
   proposal's private folder, never in this repo.
