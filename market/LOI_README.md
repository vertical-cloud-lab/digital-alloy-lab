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
| [`loi_coverage.md`](loi_coverage.md) | who else was checked and left out, and thread 1's other buyers, each with its reason |
| [`export_loi_docs.py`](export_loi_docs.py) | writes the letters and template as .docx and the targets as .xlsx (each first e-mail, and a tracker sheet) for the draft release |
| [`loi_targets.yaml`](loi_targets.yaml), [`build_loi_targets.py`](build_loi_targets.py) | the CSV's source and its build, which refreshes the tables below and fails on contact details, an e-mail of 170 words or more, or a letter longer than a page |

## Ten to ask first

The best-scoring regional targets, covering all six parts (likelihood x value in brackets), and what to ask each
for (the CSV's `letter_they_provide` column has every row's).

| # | Target | Parts | Why first | Ask them for |
|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB: the 574th AMXS (the F-22 depot) and RAPID (its AM lab) | P5 (20), P4 (16) | installed the anchor bracket in 2018; BYU's 2022 education partnership agreement with the Air Force covers work with Hill | a statement of need, the aluminum bracket's failure history, depot fit checks, and an end-user contact for an AFWERX Phase II memorandum |
| 2 | Space Dynamics Laboratory, North Logan | P2 (20) | co-designed and qualified the anchor tank with Velo3D (2024) | coupon geometry and requirements from its own tank, and test support if it offers any |
| 3 | Weather Stream (Orbital Micro Systems), Boulder | P6 (20) | flew a printed feedhorn from the anchor's own batch (2019) and builds its sounders in-house | horn requirements and drawings, RF tests and flight data |
| 4 | Optisys, Salt Lake City | P6 (16) | prints aluminum horn arrays for constellations; pitch the lab as an alloy and process partner, not a rival | comparison prints, measurements in its anechoic chamber, and cost share |
| 5 | University of Colorado Boulder, PolarCube team | P6 (16) | designed the anchor horn; ask with Weather Stream | the horn's design and drawings, and its RF test history |
| 6 | Ursa Major, Berthoud | P1 (16) | prints its own engines, and found in 2022 that printed fluid holes flow differently from machine to machine | element requirements, an alloy choice, and CT or flow tests of coupons the lab sends |
| 7 | Beehive Industries, Centennial | P3 (16) | prints its turbojets' fuel nozzles and manifold into one part, in full-rate production, and expects 3,000 to 5,000 engines in 2027 | fuel-nozzle requirements, rig or engine test slots, and cost share on an STTR or AFWERX topic |
| 8 | AFLCMC F-22 Division (its program director and product support manager moved to Hill in 2020) | P5 (15) | the natural signer of an AFWERX Phase II Government Engagement Memorandum for the bracket | the primary-customer signature on that memorandum, requirements and technical data |
| 9 | Agile Space Industries, Durango | P1 (12), P2 (12) | prints its own injectors and, it says, titanium tanks developed with NASA; its stands are hypergolic | injector and tank requirements, CT, and comparison coupons printed at Agile Additive |
| 10 | Barnes Aerospace, Ogden | P4 (12) | makes titanium pylon fairing assemblies, with no printing yet | bracket requirements from its assemblies, and fit trials |

Just outside the ten: Williams International (Ogden, 12; its FJ44 uses a slinger nozzle, so ask about printed
combustor parts in general); KIHOMAC (Layton) and Kitco Defense (Provo), 12 each, which could sign for P5 alongside
Hill; and 47G, Utah's aerospace and defense association (10), which can introduce the lab to its more than 200
members.

## Top targets per part

<!-- BEGIN:top -->
76 targets, 56 of them at 52 companies; 44 in Utah or the Intermountain West; 22 with a named public speaker; 63 with a volume figure of their own; volumes from thread 1's `part_volumes.csv` at commit d9b69bc6 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `P1-injector` (15) | Ursa Major (16) | NASA Marshall (15) | Sierra Space (12) | Agile Space Industries (12) | Phantom Space (12) |
| `P2-tank` (14) | Space Dynamics Laboratory (20) | Agile Space Industries (12) | Astroscale U.S. (12) | Orbit Fab (12) | True Anomaly (12) |
| `P3-fuelnozzle` (11) | Beehive Industries (16) | Parker Aerospace (15) | Williams International (12) | Woodward (12) | Boom Supersonic (12) |
| `P4-pylonbracket` (10) | Ogden ALC (574th AMXS and RAPID) (16) | Wichita State's NIAR (16) | Barnes Aerospace (12) | Norsk Titanium (12) | Airbus (10) |
| `P5-kickbracket` (11) | Ogden ALC, 574th AMXS (F-22 depot) (20) | Ogden ALC, RAPID lab (16) | AFLCMC F-22 Division (15) | KIHOMAC (12) | Kitco Defense (12) |
| `P6-horn` (15) | Weather Stream (Orbital Micro Systems) (20) | Optisys (16) | University of Colorado Boulder (16) | Custom Microwave (12) | NIST Boulder (12) |

Companies only (the `sector` column; issue 568 asks for letters "more on the commercial side"), best three per part, with where they are:

| Part | 1 | 2 | 3 |
|---|---|---|---|
| `P1-injector` | Ursa Major, CO (16) | Sierra Space, CO (12) | Agile Space Industries, CO (12) |
| `P2-tank` | Agile Space Industries, CO (12) | Astroscale U.S., CO (12) | Orbit Fab, CO (12) |
| `P3-fuelnozzle` | Beehive Industries, CO (16) | Parker Aerospace, OH (15) | Williams International, UT (12) |
| `P4-pylonbracket` | Barnes Aerospace, UT (12) | Norsk Titanium, NY (12) | Airbus, NC (10) |
| `P5-kickbracket` | KIHOMAC, UT (12) | Kitco Defense, UT (12) | Lockheed Martin F-22 Sustainment, UT (10) |
| `P6-horn` | Weather Stream (Orbital Micro Systems), CO (20) | Optisys, UT (16) | Custom Microwave, CO (12) |
<!-- END:top -->

## What the research found

- **P1:** no Utah injector maker was found. The nearest are Ursa Major, Sierra Space (which sells LOX and hydrogen
  hot-fire time) and Agile in Colorado; USU's Propulsion Research Laboratory could test subscale injectors in Utah.
  The national engine makers print in-house, so they rank low, except Stoke (12), for which QuesTek developed a
  printable superalloy (2025). NASA's own tests make the case for new injector alloys: an Inconel 625 injector eroded
  heavily after 10 starts, while printed GRX-810 ones ran up to 84 (Jun 2026).
- **P2:** the tank's own team (SDL, Velo3D, and ATI, which printed the full-ESPA version), then Colorado's makers and
  buyers. The tank paper leaves vane expulsion and real propellant for later, which a letter can ask about.
  Nationally, Moog has printed and tested a titanium tank with its diaphragm built in (no flight announced).
- **P3:** Beehive prints fuel nozzles into its turbojets' center frame, and Boom (Denver) rig-tests its own prototype
  nozzle; Williams uses a slinger nozzle, and Woodward builds nozzles in Michigan. Nationally, AA TECH (Parker and
  GE) builds LEAP nozzles around GE's printed tips, and Solar Turbines engine-tested an interchangeable printed
  injector (2024). Among small expendable engines, Pratt & Whitney's TJ150 is now nearly 60% printed (2026), while
  Kratos is building a casting supply base (both in `loi_coverage.md`).
- **P4:** Arconic printed the bracket in 2017 and is now Howmet, with no public sign it still does. Utah's titanium
  shops form and machine; Wichita State's NIAR leads the L-PBF Ti-6Al-4V allowables work.
- **P5:** the customer is at Hill: the F-22 depot, the program office's leads and RAPID. KIHOMAC and Kitco Defense
  make parts for aging aircraft without printing; Kitco works the Air Force's source-approval route. The Oklahoma
  City and Warner Robins depots print parts too, but for other fleets.
- **P6:** a horn from the anchor's own batch flew in 2019 on Weather Stream's first satellite, and its designers (CU)
  and testers (NIST) are nearby. Tomorrow.io has launched 15 of 18 TROPICS-derived sounders with channels near 118.75
  GHz. For NASA's INCUS radars, JPL chose a feed cast in one piece from a printed wax model over Custom Microwave's
  printed AlSi10Mg horns (2025), for less mass and no fasteners: a one-piece print with roughness better than 5 µm
  and accuracy better than 20 µm, as the cast flight feed has, is what to show.
- **Patents** in the families (Parker, Woodward and Beehive for P3; Agile for P1; Optisys for P6): offer these makers
  process and alloy data, not designs.
- **Beyond aerospace** (DAL #569's threads, #574 to #580): Solar Turbines, GE Vernova (a printed nozzle for its 7E
  and 9E turbines) and Boom (its 42 MW Superpower turbine) for power generation (#578); ATI (naval nuclear parts for
  Bechtel Plant Machinery, 2024) for the Navy (#574) and fission (#576); Norsk Titanium (a submarine contract, 2026)
  for the Navy. Printed titanium implants cite ASTM F2924 and F3001 (#579, PR #600), so the titanium coupon data
  would serve a medical wave too. Those threads can reuse the template.
- **Who else was checked:** [`loi_coverage.md`](loi_coverage.md) lists the makers and buyers left out (SpaceX, York,
  Kratos, StandardAero, Tendeg, America Makes, those outside the US and others) and thread 1's buyers without a row,
  each with its reason.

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
- **Checked:** every row was read against its sources twice, the second time on 18 Dec (eleven scores changed),
  through the lab's browser route or an Internet Archive copy where a page refuses the runner. Open questions and the
  lab's own proposals are marked in the notes. All 371 source links were checked on 18 Dec.
- **Volumes** are thread 1's estimates (issue 570, PR #591: `market/part_volumes.csv` at `d9b69bc6`) plus figures
  specific to the target. In the letters the volume is a note for the drafter; the signer states their own need.
- **Qualification routes** use the standards in thread 3's `qualification/test_matrix.csv` (issue 572, at
  `a92010e`), which has the tests, specimen counts, cost and time. P4 adds 14 CFR Part 21 subpart K (a PMA) and SAE
  AMS7028 (HIPed L-PBF Ti-6Al-4V).

## Using it

1. Pick a target from the CSV. Its `outreach_email` names the draft in `loi_outreach.md`, and its `email_hook`
   replaces the draft's bracketed sentence about the reader.
2. Ask for 20 minutes first (questions at the end of `loi_outreach.md`), then send the part's letter from
   `loi_letters.md` as a draft to edit (a .docx of each is in the draft release). Thread 2's animations of where
   each part sits and how it is tested (PR #598) and thread 5's simulated campaigns (byu-vcl PR 580) can go with it.
3. Check the solicitation's rules on letters first. `loi_template.md` sums up AFWERX's (Phase I needs no letter;
   Phase II needs a customer memorandum with one CAC signature; its Strategic Breakthrough awards need 1:1 matching
   funds and a funding commitment from a Program Acquisition Executive), NSF's and DOE's (short collaboration letters
   only).
4. Track each ask in the .xlsx's tracker sheet. Signed letters, contact details and the filled-in tracker go in the
   proposal's private folder, never in this repo.
