# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted, and nothing was sent or signed. Facts checked 2026-12-17 and 18.*

Who could write a part-specific letter of intent (LOI) for each of the six anchor parts, and what each letter would
ask for. Targets are organizations that buy, make, sustain or test the part or its family: Utah first, then the
rest of the Intermountain West (AZ, CO, ID, MT, NV, NM, WY), then the rest of the US.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value, with the role to approach, the opening sentence for its e-mail, what they'd gain, what the letter would state (part, volume, qualification route, what they'd provide), scores with reasons, sources and a confidence flag |
| [`loi_letters.md`](loi_letters.md) | letter text for each part, in the signer's voice |
| [`loi_template.md`](loi_template.md) | the one-page template, and the solicitation rules to check first |
| [`loi_outreach.md`](loi_outreach.md) | a first e-mail per target type, under 170 words even with the target's own opening sentence, and the questions for the first call |
| [`loi_targets.yaml`](loi_targets.yaml), [`build_loi_targets.py`](build_loi_targets.py) | the source of the CSV and its build, which also refreshes the tables below and fails on contact details or an e-mail over 170 words |

## Ten to ask first

The best-scoring regional targets, covering all six parts. Scores are likelihood x value.

| # | Target | Parts | Why first |
|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB (the 574th AMXS, which is the F-22 depot, and RAPID, its reverse-engineering and AM lab) | P5 (20), P4 (16) | installed the anchor bracket in Dec 2018; BYU's 2022 Educational Partnership Agreement with the Air Force covers work with Hill personnel |
| 2 | Space Dynamics Laboratory, North Logan | P2 (20) | co-designed the anchor tank with Velo3D and qualification-tested it (2024) |
| 3 | Weather Stream (Orbital Micro Systems), Boulder | P6 (20) | flew a printed 118 GHz feedhorn on its first satellite (2019) and builds 118 and 183 GHz sounders in-house; NOAA award in Aug 2026 |
| 4 | Optisys, Salt Lake City | P6 (16) | prints aluminum antennas and waveguides; pitch the lab as an alloy and process partner, not a rival |
| 5 | University of Colorado Boulder, PolarCube team | P6 (16) | designed the anchor horn (2015) and co-authored its 2017 measurement with NIST; ask with Weather Stream, which its professor helped found |
| 6 | Ursa Major, Berthoud | P1 (16) | prints and hot-fires its own engines; ask for requirements and test data, since it keeps injector designs in-house |
| 7 | AFLCMC F-22 Division (program director and product support manager at Hill since 2020) | P5 (15) | would sign an AFWERX Phase II Government Engagement Memorandum for the bracket |
| 8 | Agile Space Industries, Durango | P1 (12), P2 (12) | printed a hydrazine preburner (2023) and makes piston tanks; its hot-fire stands are hypergolic, so ask for coupon tests, not a hot-fire |
| 9 | Williams International, Ogden | P3 (12) | Utah's engine maker; its FJ44 uses a rotating (slinger) fuel nozzle, so ask about printed combustor and fuel-system parts in general |
| 10 | Barnes Aerospace, Ogden | P4 (12) | makes titanium pylon fairing assemblies (superplastic forming, diffusion bonding), with no printing yet |

47G, Utah's aerospace and defense association (it absorbed UAMMI in May 2024), scores 10 because its letter would be
general, but it is an easy ask and can introduce the lab to its members. It has had an interim president since 16
Dec 2026.

## Top targets per part

<!-- BEGIN:top -->
58 targets (41 companies); 36 in Utah or the Intermountain West; 16 with a named public speaker; volumes from thread 1's `part_volumes.csv` at commit d9b69bc6 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `P1-injector` (10) | Ursa Major (16) | NASA Marshall (15) | Sierra Space (12) | Agile Space Industries (12) | Phantom Space (12) |
| `P2-tank` (11) | Space Dynamics Laboratory (20) | Agile Space Industries (12) | Orbit Fab (12) | True Anomaly (12) | Velo3D (12) |
| `P3-fuelnozzle` (9) | Williams International (12) | Woodward (12) | Beehive Industries (12) | Honeywell Aerospace (12) | Parker Aerospace (12) |
| `P4-pylonbracket` (10) | Ogden ALC (574th AMXS and RAPID) (16) | Wichita State's NIAR (16) | Barnes Aerospace (12) | Norsk Titanium (12) | Airbus (10) |
| `P5-kickbracket` (9) | Ogden ALC, 574th AMXS (F-22 depot) (20) | Ogden ALC, RAPID lab (16) | AFLCMC F-22 Division (15) | KIHOMAC (12) | Lockheed Martin F-22 Sustainment (10) |
| `P6-horn` (9) | Weather Stream (Orbital Micro Systems) (20) | Optisys (16) | University of Colorado Boulder (16) | Custom Microwave (12) | NIST Boulder (12) |

Companies only (the `sector` column), best three per part, with where they are:

| Part | 1 | 2 | 3 |
|---|---|---|---|
| `P1-injector` | Ursa Major, CO (16) | Sierra Space, CO (12) | Agile Space Industries, CO (12) |
| `P2-tank` | Agile Space Industries, CO (12) | Orbit Fab, CO (12) | True Anomaly, CO (12) |
| `P3-fuelnozzle` | Williams International, UT (12) | Woodward, CO (12) | Beehive Industries, CO (12) |
| `P4-pylonbracket` | Barnes Aerospace, UT (12) | Norsk Titanium, NY (12) | Airbus, NC (10) |
| `P5-kickbracket` | KIHOMAC, UT (12) | Lockheed Martin F-22 Sustainment, UT (10) |  |
| `P6-horn` | Weather Stream (Orbital Micro Systems), CO (20) | Optisys, UT (16) | Custom Microwave, CO (12) |
<!-- END:top -->

## What the research found

- **P1:** no Utah maker of liquid-engine injectors (Northrop Grumman's Utah sites build solid motors). The nearest are
  in Colorado: Ursa Major, Sierra Space, and Agile. Rocket Lab prints all its injectors itself, and the RL10 has flown
  a printed injector since 2021 (Rocketdyne); both score low on likelihood.
- **P2:** the tank's own team (SDL, Velo3D, and ATI, which printed the full-ESPA scale-up), then Colorado's
  propulsion cluster: Agile makes piston tanks; Orbit Fab, True Anomaly and Momentus use or make them. Northrop
  Grumman makes its own. The tank paper leaves two items unqualified, the vanes' propellant expulsion and use with
  real propellant, which SDL says it wants to pursue.
- **P3:** the weakest regional link. Williams (Ogden) uses a slinger nozzle, Woodward builds nozzles in Michigan,
  Parker's Ogden site makes flight-control actuation, and Beehive (Centennial, CO) names no printed injector.
  Honeywell (Phoenix) co-designed a printed combustor in the FAA's ASCENT Project 070.
- **P4:** Arconic printed the bracket in 2017 and is now Howmet, but no public source shows Howmet still printing it.
  Utah's titanium shops form and machine; Wencor develops replacement (PMA) parts in Provo; Wichita State's NIAR
  leads the L-PBF Ti-6Al-4V allowables work.
- **P5:** the customer is in Utah: the F-22 depot, the program office's leads and RAPID are at Hill, and KIHOMAC
  (Layton) reverse-engineers parts for aging aircraft.
- **P6:** a printed feedhorn has already flown in this band: Weather Stream's first satellite carried CU's MiniRad,
  PolarCube's radiometer, with what the company called the first printed feedhorn for millimeter-wave radiometry in
  space (2019). The horn's designers (CU Boulder) and testers (NIST) are nearby too. PolarCube itself launched in
  Jan 2021 and drew three military letters of support in 2015. Custom Microwave's printed feeds stop at about Ka
  band.
- **AFWERX:** Phase I needs no memo; Phase II needs a Government Engagement Memorandum with one CAC signature from the
  Air Force customer (see `loi_template.md`).
- **Beyond aerospace:** DAL #569 and its threads catalog printed parts for the Navy, land defense, fission, fusion,
  power generation and medical devices, and plan a later wave of letter work that can reuse this YAML, rubric and
  e-mails. Solar Turbines (P3) is this list's one energy target.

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
  role. Staff at government labs and at the lab's partners are never named. Titles dated 2017-2023 may be out of
  date.
- **No contact details:** no e-mail addresses, phone numbers or street addresses; the build fails on one.
- **Every row was read twice,** when written and again on 18 Dec against its own sources (pages that refuse the
  runner through the lab's browser route via a lab Pi). The second reading corrected dates, sites and wording in
  most rows and changed five scores. All 58 rows are `verified`: every fact stated in the row was read on a source
  page; open questions and the lab's own proposals are marked as such in the notes. The SDL tank paper sits behind
  a bot check, so it was read from the Internet Archive's copy; GE's own pages name the tip's alloy (CoCrMo).
- **Volumes** are thread 1's estimates (issue 570, PR #591: `market/part_volumes.csv` at `d9b69bc6`), plus figures
  specific to the target. The file stays on thread 1's branch; rebuild with `--volumes <file> --volumes-ref
  <commit>`. In the letters the volume is a note for the drafter; the signer states their own need.
- **Qualification routes** name the main standards only, the same ones as thread 3's `qualification/test_matrix.csv`
  (issue 572), which has the tests, specimen counts, cost and time.

## Using it

1. Pick a target from the CSV; its `outreach_email` column names the draft in `loi_outreach.md`, and its
   `email_hook` replaces the draft's bracketed sentence about the reader.
2. Ask for 20 minutes first (the questions are at the end of `loi_outreach.md`), then send the part's letter from
   `loi_letters.md` as a draft for them to edit.
3. Check the solicitation's rules on letters before drafting (`loi_template.md`).
4. Signed letters and any contact details go in the proposal's private folder, never in this repo.
