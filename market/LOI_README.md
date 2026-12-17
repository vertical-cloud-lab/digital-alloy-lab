# Letters of intent, part by part

*DAL issue 573, thread 4 of 5 under [issue 568](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/568).
Research only: nobody was contacted. Work in progress.*

Who could write a part-specific letter of intent (LOI) for each of the six anchor parts, and what the letter
would ask for. Regional targets (Utah, then the rest of the Intermountain West) come first, then national.

| File | What it is |
|---|---|
| [`loi_targets.csv`](loi_targets.csv) | every target, ranked by likelihood x value |
| [`loi_targets.yaml`](loi_targets.yaml) | the source; edit it, then run `python market/build_loi_targets.py` |
| [`build_loi_targets.py`](build_loi_targets.py) | ranks, fills volumes from `part_volumes.csv`, checks for e-mail addresses and phone numbers |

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
