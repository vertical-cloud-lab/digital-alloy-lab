# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted, and nothing was sent or signed. Facts checked 2026-12-17.*

Who could write a part-specific letter of intent (LOI) for each of the six anchor parts, and what each letter would
ask for. For every part we looked for the organizations that buy, make, sustain or test it or its market family:
Utah first, then the rest of the Intermountain West (Arizona, Colorado, Idaho, Montana, Nevada, New Mexico,
Wyoming), then national.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value: role to approach, what they'd gain, what the letter would state (part, volume, qualification route, what they'd provide), scores with one-line reasons, sources |
| [`loi_letters.md`](loi_letters.md) | the letter text for each part, in the signer's voice, with brackets for what only they can fill |
| [`loi_template.md`](loi_template.md) | the one-page template the part letters follow |
| [`loi_outreach.md`](loi_outreach.md) | a short first e-mail per target type, each under 170 words |
| [`loi_targets.yaml`](loi_targets.yaml) | the source of the CSV; edit it, then run `python market/build_loi_targets.py` |
| [`build_loi_targets.py`](build_loi_targets.py) | ranks the targets, fills volumes from `part_volumes.csv`, picks each row's e-mail, rewrites the tables below, and fails on e-mail addresses, phone numbers, names at government labs, or an e-mail over 170 words |

## Ten to ask first

Regional, likely to sign, and between them covering all six parts. Three cover two parts each, so one
conversation does double duty.

| # | Target | Parts | Why first |
|---|---|---|---|
| 1 | Ogden Air Logistics Complex, Hill AFB (574th AMXS F-22 depot, and the RAPID reverse-engineering and AM lab) | P5, P4 | installed the anchor bracket in 2018; BYU has had an Educational Partnership Agreement with Hill since 2022 |
| 2 | AFLCMC F-22 Division (program director and product support manager at Hill since 2020) | P5 | the office that would sign an AFWERX Phase II Government Engagement Memorandum for the bracket |
| 3 | Space Dynamics Laboratory, North Logan | P2, P6 | designed and qualified the anchor tank (2024); also built radios for microwave-sounder CubeSats and can run vibration and thermal-vacuum tests |
| 4 | Weather Stream (Orbital Micro Systems), Boulder | P6 | builds 118 and 183 GHz small-satellite sounders, the anchor horn's band, with a NOAA award from Aug 2026 |
| 5 | Agile Space Industries, Durango | P1, P2 | prints thruster and preburner hardware, makes propellant tanks, and runs hot-fire stands for outside customers |
| 6 | Optisys, West Valley City | P6 | prints aluminum antennas and waveguides; pitch the lab as an alloy and process partner, not a rival supplier |
| 7 | University of Colorado Boulder, PolarCube team | P6 | designed the anchor horn and co-authored its 2017 NIST measurement |
| 8 | Williams International, Ogden | P3 | Utah's engine maker; check first whether its combustors use nozzle tips of this kind or rotary injection |
| 9 | Barnes Aerospace, Ogden | P4 | makes titanium pylon fairing assemblies by superplastic forming, diffusion bonding and machining; printing would be new to it |
| 10 | 47G UAMMI Institute, Salt Lake City and near Hill | P5 | Utah's aerospace-defense association (merged with UAMMI in May 2024); an easy letter that opens doors to members |

## Top targets per part

<!-- BEGIN:top -->
55 targets across six parts; 35 in Utah or the Intermountain West; 15 with a named public speaker; volumes are from thread 1's `part_volumes.csv` at commit 80c27943 (estimates).

**`P1-injector`: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)** (10 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Agile Space Industries | Durango, CO | chief engineer or head of Agile Additive | 4 | 4 | 16 | 1 |
| 2 | Ursa Major | Berthoud, CO | head of additive manufacturing or liquid-engine combustion devices lead | 4 | 4 | 16 | 1 |
| 3 | NASA Marshall Space Flight Center | Huntsville, AL | RAMPT project manager or MSFC additive manufacturing and combustion devices branch lead | 3 | 5 | 15 | 7 |
| 4 | Sierra Space | Louisville, CO | VORTEX engine program manager or propulsion manufacturing lead | 3 | 4 | 12 | 1 |
| 5 | Phantom Space | Tucson, AZ | head of propulsion | 4 | 3 | 12 | 1 |

**`P2-tank`: SDL / Velo3D / ATI half-ESPA Ti-6Al-4V propellant tank with printed vane PMD** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Space Dynamics Laboratory (Utah State University) | North Logan, UT | propulsion tank principal investigator or SDL mechanical engineering lead | 4 | 5 | 20 | 7 |
| 2 | Agile Space Industries | Durango, CO | tank product lead or head of Agile Additive | 4 | 4 | 16 | 2 |
| 3 | Orbit Fab | Lafayette, CO | chief engineer or fluids and propulsion lead | 4 | 3 | 12 | 2 |
| 4 | True Anomaly | Centennial, CO | Jackal propulsion lead or supply-chain lead | 4 | 3 | 12 | 2 |
| 5 | Velo3D | Fremont, CA | space and defense applications lead | 3 | 4 | 12 | 7 |

**`P3-fuelnozzle`: GE LEAP fuel nozzle tip (CoCr), printed via the Delavan nozzle tip exit end** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Williams International | Ogden, Utah | combustion and fuel-systems engineering manager, or head of advanced manufacturing, Ogden plant | 4 | 3 | 12 | 3 |
| 2 | Woodward, Inc. | Fort Collins, Colorado (HQ); Zeeland, Michigan (nozzles) | fuel nozzle engineering manager or additive manufacturing lead, Zeeland; aerospace technology office at the Fort Collins HQ | 3 | 4 | 12 | 3 |
| 3 | Beehive Industries | Englewood or Centennial, Colorado (HQ); Knoxville, Tennessee (production) | head of additive manufacturing or combustor and fuel-system design lead | 4 | 3 | 12 | 3 |
| 4 | Parker Aerospace | Mentor, Ohio (division); Clyde, New York (AA TECH); Glendale, Arizona (AA TECH aftermarket) | AA TECH engineering or aftermarket (Glendale) manager; Parker GTFSD additive manufacturing lead | 3 | 4 | 12 | 3 |
| 5 | Solar Turbines (Caterpillar) | San Diego, California | combustion engineering manager or materials and processes manager for fuel injectors | 3 | 4 | 12 | 3 |

**`P4-pylonbracket`: Arconic A350 XWB pylon bracket (Ti-6Al-4V)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | RAPID lab supervisor; 574th AMXS F-22 depot engineering lead | 4 | 4 | 16 | 5 |
| 2 | Wichita State University, National Institute for Aviation Research (NIAR) | Wichita, Kansas | NIAR additive manufacturing or NCAMP program lead | 4 | 4 | 16 | 4 |
| 3 | Barnes Aerospace | Ogden, Utah | new product introduction engineering manager, Ogden | 4 | 3 | 12 | 4 |
| 4 | Norsk Titanium | Plattsburgh, New York | VP engineering or materials and process qualification lead | 3 | 4 | 12 | 4 |
| 5 | Airbus | Kinston, North Carolina (US A350 site) | A350 additive manufacturing or materials and processes lead, through Airbus's US organization | 2 | 5 | 10 | 4 |

**`P5-kickbracket`: F-22 cockpit kick-panel bracket (titanium, replaced aluminum)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | Director, 574th AMXS (end user), through the Ogden ALC engineering directorate | 4 | 5 | 20 | 5 |
| 2 | Ogden Air Logistics Complex (USAF) | Hill AFB, Utah | RAPID Labs flight chief or supervisor | 4 | 4 | 16 | 5 |
| 3 | Air Force Life Cycle Management Center, F-22 Division | Hill AFB, Utah (program director); Wright-Patterson AFB, Ohio (PEO) | F-22 Product Support Manager | 3 | 5 | 15 | 5 |
| 4 | KIHOMAC | Layton, Utah | Vice president of engineering or reverse-engineering program manager | 4 | 3 | 12 | 4 |
| 5 | Lockheed Martin Aeronautics, F-22 Sustainment | Hill AFB, Utah | F-22 sustainment modifications manager | 2 | 5 | 10 | 4 |

**`P6-horn`: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V | E-mail |
|---|---|---|---|---|---|---|---|
| 1 | Orbital Micro Systems (doing business as Weather Stream) | Boulder, Colorado | Chief scientist or payload and antenna lead | 4 | 5 | 20 | 6 |
| 2 | Optisys | West Valley City, Utah | CEO or chief engineer | 4 | 4 | 16 | 6 |
| 3 | University of Colorado Boulder | Boulder, Colorado | PolarCube principal investigator | 4 | 4 | 16 | 7 |
| 4 | Custom Microwave Inc. (a Vitesse Systems company) | Longmont, Colorado | Director of engineering or additive RF lead | 3 | 4 | 12 | 6 |
| 5 | National Institute of Standards and Technology (NIST), Boulder | Boulder, Colorado | Antenna metrology project leader (role only) | 3 | 4 | 12 | 7 |
<!-- END:top -->

## What the research found

- **P1 has no Utah target.** Northrop Grumman's Utah sites build solid motors only, and no Utah maker of liquid-engine
  injectors turned up. The nearest injector makers are in Colorado (Agile, Ursa Major, Sierra Space); Phantom Space in
  Tucson buys printed engines rather than making injectors.
  Rocket Lab (Rutherford, 1,000 built by May 2026) and L3Harris (the RL10 has flown a printed injector since 2021)
  are the volume makers of printed injectors, but both print in-house.
- **P2's best targets are the tank's own designer and Colorado's propulsion cluster.** Agile Space Industries makes
  propellant tanks as well as thrusters, and Orbit Fab, True Anomaly and Momentus are tank users or makers. York and
  Blue Canyon were dropped: no tank link was found.
- **P3's Utah link is weaker than it looks.** Williams International builds small turbofans in Ogden, but its patents
  favor rotary fuel injection over nozzle tips. Woodward (Fort Collins headquarters) makes fuel nozzles, but in
  Michigan. Parker's Utah sites make flight controls, not nozzles; its fuel-nozzle work is in Ohio, New York and
  Arizona (AA TECH, its joint venture with GE, which builds LEAP nozzles).
- **P4's original maker is gone.** No evidence was found that Arconic's Austin site, which printed the bracket, still
  runs under Howmet. Utah has titanium aerostructure makers (Barnes Aerospace and PCC Aerostructures, formerly Klune)
  that form and machine rather than print. Wichita State's NIAR leads the AFRL-funded JMADD allowables program for
  L-PBF Ti-6Al-4V and issued its spec, ND-ME 004, in Aug 2025, so its letter would carry weight on qualification.
- **P5's customer is already in Utah.** The F-22 program director and product support manager moved to Hill in 2020,
  RAPID (now in the 809th Maintenance Support Squadron) prints metal parts on base, and KIHOMAC reverse-engineers
  depot spares in Layton.
- **P6 has a live buyer in its own band.** Weather Stream won a NOAA award in Aug 2026 for 118 and 183 GHz sounders,
  and the horn's designers (CU Boulder) and testers (NIST Boulder) are nearby.
- **AFWERX** Phase I needs no customer memo; Phase II has needed a Government Engagement Memorandum with one
  CAC-enabled signature from the Air Force customer (details and links in `loi_template.md`).

## Alternates: keep the six anchors

The ping offered three swaps. Each would give weaker letters:

- **Bradford Comet bracket for P2:** it flew (over 100 brackets in orbit) but fits FT-1 only at 0.55x, and its printing (Materialise, Bremen) and Comet
  production (moved to Luxembourg) are in Europe, so its direct targets score 1 on likelihood. The SDL tank has a
  Utah designer who can name the exact part, plus tank users in Colorado, Arizona and New Mexico.
- **GE90-94B T25 sensor housing for P3:** a one-time retrofit of about 400 engines of one model, with no regional
  makers of similar housings. The LEAP tip anchors a broad family (Woodward, Collins, Parker and AA TECH, Solar,
  Beehive, Williams). The T25 is still a good second example for depot or repair-shop letters about older engines.
- **Trident II D5 connector backshell for P6:** a better print demonstration (aluminum, fits FT-1 whole), but its only
  buyers, Lockheed Martin Space and the Navy's strategic missile program, are national and security-restricted, and
  unlikely to endorse university work on that part. The horn has a regional market.

## How the scores work

Both scores run 1 to 5 and are judgment calls, each with a one-line reason in the CSV. The rank is likelihood x
value (1 to 25); ties go to the regional target, then the higher value.

- **Likelihood** that the organization signs a part-specific, non-binding letter within about three months of a
  good ask. 5: regional with an existing link to BYU or Utah's AM programs, or it publicly invites outside
  partners on this part. 4: regional, or publicly keen on outside AM partners for the part family. 3: plausible
  with a warm introduction. 2: a large OEM that makes the part in-house, or an office with limits on what it can
  sign. 1: a competitor, or no real link.
- **Value** of the letter to a proposal and to later work. 5: owns or buys the anchor part itself and could
  provide drawings, requirements, test support or matching funds. 4: buys or makes the part family in volume, or
  owns the test that qualifies it. 3: a credible user or integrator. 2: indirect (a consortium or institute).
  1: minimal.

## Rules this list follows

- **Names** appear only where a public source (a talk, a paper, a company page or an official article) shows that
  person speaking on that part or its family, with the link in `public_speaker_source`. Everyone else is a role.
  Staff at government labs and agency research centers (NASA centers, NIST, AFRL, national labs, FFRDCs) and at
  the lab's existing partners are never named, per CLAUDE.md. Names from 2016 to 2019 sources may be out of date.
- **No contact details.** The CSV holds no e-mail addresses, phone numbers or street addresses, and the build
  fails if one appears.
- **Research** was done on 2026-12-17 from public web pages: company and agency pages, official articles, papers
  and trade press. Rows say `verified` when the facts were read on the source page, and `partly verified` when
  some rest on search summaries (several af.mil and trade-press pages refused direct reads). Every named person was
  checked against the linked source; two names that failed were dropped.
- **Volumes** come from thread 1's `market/part_volumes.csv` ([issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570)):
  each part's total and its exact-part rows, as estimates, plus any public figure specific to the target. That file
  lives on thread 1's branch, so this branch does not copy it (the two PRs would conflict). Until it merges, rebuild
  with `python market/build_loi_targets.py --volumes <their file> --volumes-ref <commit>`; the current numbers are
  from its commit `80c27943`. Once it merges, a plain rebuild reads it from `market/`. In the letters the volume is
  a drafter's note: the signer states their own need.
- **Qualification routes** name the main standards and test campaign only, and use the same standards as thread 3's
  `qualification/test_matrix.csv` ([issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572),
  PR #585 at `32523ee8`), which has the full test lists, specimen counts, cost and time.

## Using it

1. Pick a target from the CSV; its `outreach_email` column names the draft in `loi_outreach.md`.
2. Ask for 20 minutes first, then send the part's letter from `loi_letters.md` as a draft for them to edit.
3. Check the solicitation's rules on letters before drafting (see `loi_template.md`).
4. A signed letter, and any contact details, go in the proposal's private folder, never in this repo.
