# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted, and nothing was sent or signed. Facts checked 2026-12-17 and 18.*

Who could write a part-specific letter of intent (LOI) for each of the six anchor parts, and what each letter would
ask for: organizations that buy, make, sustain or test the part or its family, in Utah first, then the rest of the
Intermountain West (AZ, CO, ID, MT, NV, NM, WY), then nationally.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value: sector (company, government, university or consortium), role to approach, gain, what the letter would state (part, volume, qualification route, what they'd provide), scores with reasons, sources and a confidence flag |
| [`loi_letters.md`](loi_letters.md) | the letter text for each part, in the signer's voice, with brackets for what only they can fill |
| [`loi_template.md`](loi_template.md) | the one-page template the part letters follow |
| [`loi_outreach.md`](loi_outreach.md) | a short first e-mail per target type, each under 170 words, and the questions for the first call, per part |
| [`loi_targets.yaml`](loi_targets.yaml) | the source of the CSV; edit it, then run `python market/build_loi_targets.py` |
| [`build_loi_targets.py`](build_loi_targets.py) | ranks, fills volumes, picks each row's e-mail, updates the table below and the letters, and fails on e-mail addresses, phone numbers, names at government labs, or an e-mail over 170 words |

## Ten to ask first

The best-scoring regional targets, covering all six parts; three of them cover two parts each. Scores in brackets
are likelihood x value.

| # | Target | Parts | Why first |
|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB (574th AMXS, the F-22 depot; RAPID, its reverse-engineering and AM lab) | P5 (20), P4 (16) | installed the anchor bracket in Dec 2018; BYU's five-year Educational Partnership Agreement with the Air Force (Sep 2022) covers work with Hill personnel |
| 2 | Space Dynamics Laboratory, North Logan | P2 (20), P6 (8) | designed and qualified the anchor tank (2024); also ran ground operations for microwave-sounder CubeSats, and has vibration and thermal-vacuum chambers for its own missions |
| 3 | Weather Stream (Orbital Micro Systems), Boulder | P6 (20) | builds 118 and 183 GHz small-satellite sounders, the anchor horn's band, with a NOAA award from Aug 2026 |
| 4 | Agile Space Industries, Durango | P1 (16), P2 (16) | prints thruster and preburner hardware, makes propellant tanks, and runs hot-fire stands for outside customers |
| 5 | Optisys, Salt Lake City | P6 (16) | prints aluminum antennas and waveguides; pitch the lab as an alloy and process partner, not a rival supplier |
| 6 | University of Colorado Boulder, PolarCube team | P6 (16) | designed the anchor horn and co-authored its 2017 NIST measurement |
| 7 | Ursa Major, Berthoud | P1 (16) | prints and hot-fires its own engines; keeps injector designs in-house, so ask for requirements and test data |
| 8 | AFLCMC F-22 Division (program director and product support manager at Hill since 2020) | P5 (15) | the office that would sign an AFWERX Phase II Government Engagement Memorandum for the bracket |
| 9 | Williams International, Ogden | P3 (12) | Utah's engine maker, adding 316 jobs in Ogden (2025); its FJ44 feeds fuel through a rotating (slinger) nozzle, not LEAP-style tips, so ask about printed combustor and fuel-system parts in general |
| 10 | Barnes Aerospace, Ogden | P4 (12) | lists pylon fairing assemblies, superplastic forming, diffusion bonding and titanium among its products and capabilities, and no printing |

The 47G UAMMI Institute (Utah's aerospace and defense association, merged with UAMMI in May 2024) scores lower (10)
because its letter would be general, but it is an easy ask and can introduce the lab to its members.

## Top targets per part

<!-- BEGIN:top -->
58 targets (41 companies); 36 in Utah or the Intermountain West; 15 with a named public speaker; volumes from thread 1's `part_volumes.csv` at commit d9b69bc6 (estimates). Score in brackets is likelihood x value; the CSV has every row, with roles and reasons.

| Part | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| `P1-injector` (10) | Agile Space Industries (16) | Ursa Major (16) | NASA Marshall (15) | Sierra Space (12) | Phantom Space (12) |
| `P2-tank` (11) | Space Dynamics Laboratory (20) | Agile Space Industries (16) | Orbit Fab (12) | True Anomaly (12) | Velo3D (12) |
| `P3-fuelnozzle` (9) | Williams International (12) | Woodward (12) | Beehive Industries (12) | Honeywell Aerospace (12) | Parker Aerospace (12) |
| `P4-pylonbracket` (10) | Ogden ALC (574th AMXS and RAPID) (16) | Wichita State's NIAR (16) | Barnes Aerospace (12) | Norsk Titanium (12) | Airbus (10) |
| `P5-kickbracket` (9) | Ogden ALC, 574th AMXS (F-22 depot) (20) | Ogden ALC, RAPID lab (16) | AFLCMC F-22 Division (15) | KIHOMAC (12) | Lockheed Martin F-22 Sustainment (10) |
| `P6-horn` (9) | Weather Stream (Orbital Micro Systems) (20) | Optisys (16) | University of Colorado Boulder (16) | Custom Microwave (12) | NIST Boulder (12) |

Companies only (the `sector` column), best three per part, with where they are:

| Part | 1 | 2 | 3 |
|---|---|---|---|
| `P1-injector` | Agile Space Industries, CO (16) | Ursa Major, CO (16) | Sierra Space, CO (12) |
| `P2-tank` | Agile Space Industries, CO (16) | Orbit Fab, CO (12) | True Anomaly, CO (12) |
| `P3-fuelnozzle` | Williams International, UT (12) | Woodward, CO (12) | Beehive Industries, CO (12) |
| `P4-pylonbracket` | Barnes Aerospace, UT (12) | Norsk Titanium, NY (12) | Airbus, NC (10) |
| `P5-kickbracket` | KIHOMAC, UT (12) | Lockheed Martin F-22 Sustainment, UT (10) |  |
| `P6-horn` | Weather Stream (Orbital Micro Systems), CO (20) | Optisys, UT (16) | Custom Microwave, CO (12) |
<!-- END:top -->

## What the research found

- **P1:** no Utah target (Northrop Grumman's Utah sites build solid motors only). The nearest injector makers are
  in Colorado: Agile, Ursa Major and Sierra Space. Rocket Lab and Rocketdyne (the RL10 maker, sold by L3Harris in
  Aug 2026) print injectors in volume, but in-house.
- **P2:** the tank's designer, SDL, and its printers, Velo3D and ATI, plus Colorado's propulsion cluster. Agile also
  makes tanks; Orbit Fab, True Anomaly and Momentus use or make them. Northrop Grumman builds ESPAStar buses but
  also makes its own tanks.
- **P3:** the Utah link is weak. Williams (Ogden) feeds its FJ44 combustor through a rotating (slinger) nozzle
  rather than tips, Woodward builds its nozzles in Michigan, and Parker's Ogden site makes flight-control actuation
  (its GE joint venture, AA TECH, builds LEAP nozzles in New York). Beehive (Centennial, CO) prints small jet engines
  but names no printed injector, and Solar Turbines' printed injector tips are DOE-funded development, not
  production. Honeywell (Phoenix) co-designed a single-piece printed combustor with Georgia Tech in the FAA's ASCENT
  Project 070 (2024-2025).
- **P4:** Arconic printed the bracket in Austin in 2017 and is now Howmet, but no public source shows Howmet still
  printing it. Utah's titanium makers (Barnes, and PCC Aerostructures, formerly Klune) form and machine, and Wencor
  develops PMA replacement parts at an Innovation Center in Provo. Wichita State's NIAR leads the JMADD allowables
  for L-PBF Ti-6Al-4V (spec ND-ME 004, Aug 2025).
- **P5:** the customer is in Utah. The F-22 program director and product support manager moved to Hill in 2020, RAPID
  prints metal parts on base, and KIHOMAC reverse-engineers and builds parts for aging aircraft in Layton.
- **P6:** Weather Stream builds sounders with 118 and 183 GHz channels, the horn's band, and won a NOAA award in Aug
  2026; the horn's designers (CU Boulder) and testers (NIST) are nearby. Muon Space, the other sounder maker in that
  NOAA round, has not published its bands.
- **AFWERX:** Phase I needs no memo; Phase II needs a Government Engagement Memorandum with one CAC-enabled
  signature from the Air Force customer (see `loi_template.md`).
- **Beyond aerospace:** DAL #569 and its seven threads (#574 to #580) catalog printed parts for the Navy, land
  defense, fission, fusion, power generation and medical devices, and name three candidate anchors per field for a
  later wave of market and letter-of-intent work. This list stops at the six aerospace anchors (Solar Turbines,
  under P3, is its one energy target); the later wave can reuse its YAML, rubric and e-mails.

## Alternates: keep the six anchors

- **Bradford Comet bracket (P2):** flown, but it fits FT-1 only at 0.55x and its supply chain is in Europe (printed
  by Materialise in Bremen; Comet production moved to Luxembourg), so its targets score 1 on likelihood.
- **GE90-94B T25 housing (P3):** a one-time retrofit of about 400 engines, with no regional makers. Still a good
  example for depot letters about older engines.
- **Trident II D5 backshell (P6):** a better print (aluminum, fits FT-1 whole), but its only buyers (Lockheed Martin
  Space and the Navy's strategic missile program) are national and security-restricted. The horn has a regional
  market.

## How the scores work

Both run 1 to 5, each with a one-line reason in the CSV. The rank is their product; ties go to the regional target,
then the higher value.

- **Likelihood** of a signed, non-binding letter within about three months of a good ask. 5: regional with a BYU or
  Utah AM link, or publicly invites partners on this part; 4: regional, or keen on outside AM partners; 3: needs a
  warm introduction; 2: a large OEM that makes the part in-house, or an office limited in what it can sign; 1: a
  competitor, or no link.
- **Value** of the letter. 5: owns or buys the anchor part; 4: buys or makes the family in volume, or owns the
  qualifying test; 3: a credible user or integrator; 2: indirect (a consortium); 1: minimal.

## Rules this list follows

- **Names** only where a linked public source (talk, paper, company page, official article) shows the person
  speaking on the part or its family; otherwise a role. Staff at government labs, agency research centers and the
  lab's partners are never named (CLAUDE.md). Titles from 2016-2019 sources may be out of date.
- **No contact details**: no e-mail addresses, phone numbers or street addresses; the build fails on one.
- **Sources** are public pages read on 2026-12-17 and 18. `verified`: every fact stated in the row was read on a
  source page, and open questions are listed in its notes as such. `partly verified`: the notes name the claim
  that could not be confirmed (four rows: ATI, whose tank paper now sits behind a bot check; Woodward's in-house rig
  tests; Collins' production nozzle printing; Phantom Space's current engine supplier). A second pass re-read 12
  rows already labeled `verified` and corrected 14 claims in them (dates, sites, wording; no score changed), so
  expect a few errors of detail in rows not re-read. Pages that refuse the runner (af.mil, dla.mil,
  lockheedmartin.com and others) were read through the lab's browser route via a lab Pi.
- **Volumes** are thread 1's estimates ([issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570),
  PR #591): each part's total and exact-part rows of its `market/part_volumes.csv` at `d9b69bc6`, plus any figure
  specific to the target. The file stays on thread 1's branch; to rebuild, pass it with `--volumes <file>
  --volumes-ref <commit>`. In the letters the volume is a note for the drafter; the signer states their own need.
- **Qualification routes** name the main standards only, the same ones as thread 3's
  `qualification/test_matrix.csv` ([issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572)),
  which has the tests, specimen counts, cost and time.

## Using it

1. Pick a target from the CSV; its `outreach_email` column names the draft in `loi_outreach.md`.
2. Ask for 20 minutes first (the questions are at the end of `loi_outreach.md`), then send the part's letter from
   `loi_letters.md` as a draft for them to edit.
3. Check the solicitation's rules on letters before drafting (see `loi_template.md`).
4. A signed letter, and any contact details, go in the proposal's private folder, never in this repo.
