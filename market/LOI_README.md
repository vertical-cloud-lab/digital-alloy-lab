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
30 targets across six parts; 21 in Utah or the Intermountain West; 0 with a named public speaker; volumes are placeholders until thread 1's `part_volumes.csv` lands.

**`P1-injector`: NASA 1.2K LOX/GH2 shear-coax injector PC020 (Inconel 625)** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Agile Space Industries (in-space thrusters and test site) | Durango, Colorado | head of additive manufacturing or VP of engineering | 4 | 4 | 16 |
| 2 | Ursa Major (engine production) | Berthoud, Colorado | head of additive manufacturing or propulsion manufacturing lead | 3 | 4 | 12 |
| 3 | L3Harris Aerojet Rocketdyne (RL10 and RS-25 programs) | national | additive manufacturing engineering lead | 2 | 5 | 10 |
| 4 | NASA Marshall Space Flight Center (additive propulsion development (originator of PC020)) | Huntsville, Alabama | additive manufacturing propulsion technology lead (role only) | 2 | 5 | 10 |
| 5 | United Launch Alliance (propulsion engineering) | Centennial, Colorado | propulsion engineering lead | 2 | 3 | 6 |

**`P2-tank`: SDL / Velo3D / ATI half-ESPA Ti-6Al-4V propellant tank with printed vane PMD** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Space Dynamics Laboratory (propulsion tank design and qualification) | North Logan, Utah | lead engineer for the printed tank program | 4 | 5 | 20 |
| 2 | Blue Canyon Technologies (smallsat buses) | Colorado | propulsion subsystem lead | 3 | 4 | 12 |
| 3 | York Space Systems (smallsat buses) | Denver, Colorado | propulsion or structures lead | 3 | 4 | 12 |
| 4 | Velo3D (aerospace applications) | California | aerospace applications lead | 3 | 3 | 9 |
| 5 | AFRL Space Vehicles Directorate (small spacecraft experiments) | Kirtland AFB, New Mexico | small spacecraft propulsion program manager (role only) | 2 | 3 | 6 |

**`P3-fuelnozzle`: GE LEAP fuel nozzle tip (CoCr), printed via the Delavan nozzle tip exit end** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Woodward (aerospace fuel nozzles) | Fort Collins, Colorado (headquarters) | fuel-nozzle manufacturing engineering lead | 3 | 5 | 15 |
| 2 | Collins Engine Nozzles (ex-Delavan fuel nozzles) | West Des Moines, Iowa | additive manufacturing engineering lead | 2 | 5 | 10 |
| 3 | Williams International (Utah manufacturing site) | Ogden, Utah | manufacturing engineering lead | 3 | 3 | 9 |
| 4 | Honeywell Aerospace (engines and APUs) | Phoenix, Arizona | additive manufacturing engineering lead | 2 | 4 | 8 |
| 5 | GE Aerospace (Auburn, Alabama additive plant) | Auburn, Alabama | additive engineering lead | 1 | 5 | 5 |

**`P4-pylonbracket`: Arconic A350 XWB pylon bracket (Ti-6Al-4V)** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Klune Industries (aerostructure components) | Spanish Fork, Utah | engineering or new-technology manager | 4 | 3 | 12 |
| 2 | Wencor (HEICO) (aftermarket and PMA parts) | Utah | PMA engineering lead | 3 | 3 | 9 |
| 3 | Howmet Aerospace (successor to Arconic's aerospace business) | national | additive manufacturing or titanium products lead | 2 | 4 | 8 |
| 4 | Boeing (Salt Lake City fabrication site) | Salt Lake City, Utah | site manufacturing technology lead | 2 | 3 | 6 |
| 5 | Airbus (Airbus Americas) | Mobile, Alabama | additive manufacturing lead | 1 | 5 | 5 |

**`P5-kickbracket`: F-22 cockpit kick-panel bracket (titanium, replaced aluminum)** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Ogden Air Logistics Complex (309th Maintenance Wing, 574th Aircraft Maintenance Squadron (F-22 depot)) | Hill AFB, Utah | F-22 depot sustainment engineering lead | 4 | 5 | 20 |
| 2 | Ogden Air Logistics Complex (engineering directorate, reverse-engineering and AM lab) | Hill AFB, Utah | additive manufacturing program lead in the engineering directorate | 4 | 4 | 16 |
| 3 | Air Force Rapid Sustainment Office (advanced manufacturing) | Wright-Patterson AFB, Ohio | advanced manufacturing program manager | 3 | 4 | 12 |
| 4 | Utah Advanced Materials and Manufacturing Initiative (UAMMI) (Utah AM and sustainment programs) | Utah | executive director or program manager | 5 | 2 | 10 |
| 5 | Lockheed Martin (F-22 sustainment) | national | F-22 sustainment engineering lead | 2 | 4 | 8 |

**`P6-horn`: PolarCube 118.75 GHz corrugated feed horn (AlSi10Mg)** (5 targets)

| # | Target | Where | Role to approach | L | V | L x V |
|---|---|---|---|---|---|---|
| 1 | Optisys (printed metal antennas) | Utah | head of engineering | 3 | 4 | 12 |
| 2 | Space Dynamics Laboratory (space instruments) | North Logan, Utah | instrument mechanical engineering lead | 4 | 3 | 12 |
| 3 | University of Colorado Boulder (PolarCube team) | Boulder, Colorado | PolarCube principal investigator or radiometer lab lead | 4 | 3 | 12 |
| 4 | BAE Systems Space & Mission Systems (microwave radiometers (ex-Ball Aerospace)) | Boulder, Colorado | RF payload manufacturing lead | 2 | 4 | 8 |
| 5 | NIST (antenna metrology (Boulder)) | Boulder, Colorado | antenna metrology group lead (role only) | 2 | 3 | 6 |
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
