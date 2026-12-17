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
| [`build_loi_targets.py`](build_loi_targets.py) | ranks the targets, fills volumes from `part_volumes.csv`, rewrites the table below, and fails on e-mail addresses, phone numbers, names at government labs, or an e-mail over 170 words |

## Top targets per part

<!-- BEGIN:top -->
53 targets across six parts; 35 in Utah or the Intermountain West; 14 with a named public speaker; volumes are placeholders until thread 1's `part_volumes.csv` lands.

**`P1-injector`: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)** (8 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Agile Space Industries (Thrusters and engines; Agile Additive (metal AM subsidiary, Mt. Pleasant, PA); Sunshine and Animas hot-fire stands in Durango) | Durango, CO | chief engineer or head of Agile Additive | 4 | 4 | 16 |
| 2 | Ursa Major (Liquid engines (Hadley, H13, Draper), Berthoud headquarters; Longmont site for avionics and in-space propulsion) | Berthoud, CO | head of additive manufacturing or liquid-engine combustion devices lead | 4 | 4 | 16 |
| 3 | NASA Marshall Space Flight Center (RAMPT project (Rapid Analysis and Manufacturing Propulsion Technology, Game Changing Development Program); MSFC combustion devices and test stands) | Huntsville, AL | RAMPT project manager or MSFC additive manufacturing and combustion devices branch lead | 3 | 5 | 15 |
| 4 | Sierra Space (Propulsion: VORTEX engines, VR35K-A LOX/LH2 upper-stage engine (Madison, WI office; Badger Propulsion Test Facility, North Freedom, WI); headquarters Louisville, CO) | Louisville, CO | VORTEX engine program manager or propulsion manufacturing lead | 3 | 4 | 12 |
| 5 | Phantom Space (Daytona launch vehicle) | Tucson, AZ | head of propulsion | 4 | 3 | 12 |

**`P2-tank`: SDL / Velo3D / ATI half-ESPA Ti-6Al-4V propellant tank with printed vane PMD** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Space Dynamics Laboratory (Utah State University) (Propulsion and mechanical engineering; designer and qualifier of the printed half-ESPA tank (SmallSat 2024, SSC24-XI-06)) | North Logan, UT | propulsion tank principal investigator or SDL mechanical engineering lead | 4 | 5 | 20 |
| 2 | Agile Space Industries (Propellant tanks, engines and thrusters (True Anomaly Jackal, VICTUS HAZE); Agile Additive subsidiary) | Durango, CO | tank product lead or head of Agile Additive | 4 | 4 | 16 |
| 3 | Orbit Fab (RAVEN refueling shuttle and NEST depot; RAFTI refueling interface) | Lafayette, CO | chief engineer or fluids and propulsion lead | 4 | 3 | 12 |
| 4 | True Anomaly (Jackal autonomous orbital vehicle; GravityWorks factory) | Centennial, CO | Jackal propulsion lead or supply-chain lead | 4 | 3 | 12 |
| 5 | Velo3D (Rapid Production Solutions (print services for space and defense); Sapphire printers) | Fremont, CA | space and defense applications lead | 3 | 4 | 12 |

**`P3-fuelnozzle`: GE LEAP fuel nozzle tip (CoCr), printed via the Delavan nozzle tip exit end** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Williams International (Ogden gas turbine design and production plant (small turbofans, FJ33/FJ44 family)) | Ogden, Utah | combustion and fuel-systems engineering manager, or head of advanced manufacturing, Ogden plant | 4 | 3 | 12 |
| 2 | Woodward, Inc. (Aerospace segment, fuel nozzles and combustion systems (nozzles built in Zeeland, Michigan); corporate HQ Fort Collins) | Fort Collins, Colorado (HQ); Zeeland, Michigan (nozzles) | fuel nozzle engineering manager or additive manufacturing lead, Zeeland; aerospace technology office at the Fort Collins HQ | 3 | 4 | 12 |
| 3 | Beehive Industries (Small printed jet engines (Frenzy family); Production AM Center of Excellence in Knoxville) | Englewood or Centennial, Colorado (HQ); Knoxville, Tennessee (production) | head of additive manufacturing or combustor and fuel-system design lead | 4 | 3 | 12 |
| 4 | Parker Aerospace (Gas Turbine Fuel Systems Division, incl. AA TECH (50-50 fuel-nozzle JV with GE Aerospace)) | Mentor, Ohio (division); Clyde, New York (AA TECH); Glendale, Arizona (AA TECH aftermarket) | AA TECH engineering or aftermarket (Glendale) manager; Parker GTFSD additive manufacturing lead | 3 | 4 | 12 |
| 5 | Solar Turbines (Caterpillar) (Industrial gas turbines (Taurus, Titan); combustion and fuel injector engineering) | San Diego, California | combustion engineering manager or materials and processes manager for fuel injectors | 3 | 4 | 12 |

**`P4-pylonbracket`: Arconic A350 XWB pylon bracket (Ti-6Al-4V)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex (USAF) (309th Maintenance Wing: 574th Aircraft Maintenance Squadron (F-22 depot) and RAPID lab (809th Maintenance Support Squadron)) | Hill AFB, Utah | RAPID lab supervisor; 574th AMXS F-22 depot engineering lead | 4 | 4 | 16 |
| 2 | Wichita State University, National Institute for Aviation Research (NIAR) (JMADD L-PBF Ti-6Al-4V allowables program and NCAMP AM specs) | Wichita, Kansas | NIAR additive manufacturing or NCAMP program lead | 4 | 4 | 16 |
| 3 | Barnes Aerospace (Ogden site (complex fabrication and new product introduction)) | Ogden, Utah | new product introduction engineering manager, Ogden | 4 | 3 | 12 |
| 4 | Norsk Titanium (Plattsburgh production plant (Rapid Plasma Deposition titanium)) | Plattsburgh, New York | VP engineering or materials and process qualification lead | 3 | 4 | 12 |
| 5 | Airbus (A350 XWB program (pylon); US A350 site in Kinston, NC (from Spirit, Dec 2025)) | Kinston, North Carolina (US A350 site) | A350 additive manufacturing or materials and processes lead, through Airbus's US organization | 2 | 5 | 10 |

**`P5-kickbracket`: F-22 cockpit kick-panel bracket (titanium, replaced aluminum)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex (USAF) (574th Aircraft Maintenance Squadron (F-22 depot maintenance), with the Ogden engineering directorate) | Hill AFB, Utah | Director, 574th AMXS (end user), through the Ogden ALC engineering directorate | 4 | 5 | 20 |
| 2 | Ogden Air Logistics Complex (USAF) (RAPID lab (Reverse Engineering, Advanced Manufacturing, Prototyping, Innovation, and Design), 809th Maintenance Support Squadron)) | Hill AFB, Utah | RAPID Labs flight chief or supervisor | 4 | 4 | 16 |
| 3 | Air Force Life Cycle Management Center, F-22 Division (F-22 Division (AFLCMC/WAU), Fighters and Advanced Aircraft Directorate; System Program Director and Product Support Manager at Hill AFB since 2020) | Hill AFB, Utah (program director); Wright-Patterson AFB, Ohio (PEO) | F-22 Product Support Manager | 3 | 5 | 15 |
| 4 | KIHOMAC (Center for Advanced Manufacturing (reverse engineering and re-engineering of parts for aging weapon systems)) | Layton, Utah | Vice president of engineering or reverse-engineering program manager | 4 | 3 | 12 |
| 5 | Lockheed Martin Aeronautics, F-22 Sustainment (F-22 Product Support Integrator and depot partner (on-site team at Hill AFB)) | Hill AFB, Utah | F-22 sustainment modifications manager | 2 | 5 | 10 |

**`P6-horn`: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg)** (9 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Orbital Micro Systems (doing business as Weather Stream) (GEMS small-satellite microwave sounders (118 and 183 GHz bands); NOAA TMATE award) | Boulder, Colorado | Chief scientist or payload and antenna lead | 4 | 5 | 20 |
| 2 | Optisys (Metal 3D-printed antennas, horn arrays and waveguide assemblies) | West Valley City, Utah | CEO or chief engineer | 4 | 4 | 16 |
| 3 | University of Colorado Boulder (Center for Environmental Technology, Department of Electrical, Computer and Energy Engineering (PolarCube and MiniRad radiometer team)) | Boulder, Colorado | PolarCube principal investigator | 4 | 4 | 16 |
| 4 | Custom Microwave Inc. (a Vitesse Systems company) (Space and ground antenna feeds: electroformed and additively made horns and feed networks) | Longmont, Colorado | Director of engineering or additive RF lead | 3 | 4 | 12 |
| 5 | National Institute of Standards and Technology (NIST), Boulder (Antenna metrology: CROMMA robotic millimeter-wave antenna range) | Boulder, Colorado | Antenna metrology project leader (role only) | 3 | 4 | 12 |
<!-- END:top -->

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
- **Volumes** come from thread 1's `market/part_volumes.csv` ([issue 570](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/570)).
  Until that file is on this branch, each row carries a labeled placeholder plus any public figure specific to
  that target.
- **Qualification routes** name the main standard and test campaign only; thread 3's
  `qualification/test_matrix.csv` ([issue 572](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/572))
  has the full test lists, specimen counts, cost and time.

## Using it

1. Pick a target from the CSV, and the e-mail in `loi_outreach.md` that matches its `target_type`.
2. Ask for 20 minutes first, then send the part's letter from `loi_letters.md` as a draft for them to edit.
3. Check the solicitation's rules on letters before drafting (see `loi_template.md`).
4. A signed letter, and any contact details, go in the proposal's private folder, never in this repo.
