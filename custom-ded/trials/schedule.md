# Schedule for the process trials (estimate)

Every date here is an estimate: nothing has been sent, and the hosts set the machine dates. The machine times come
from [`out/block_times.csv`](out/block_times.csv), which `plan.py` writes. They are estimates built from:

- the beam time of each specimen;
- a plate change per block (25 min on the X2, 15 min on the MX);
- 2 min of purge per feed setting;
- 15 s of dwell per layer;
- 10 s of positioning per track.

## Order of work

**Utah goes before Mines.**

- The MX-Lab's small spot brackets the plate threshold within its 500 W, so its tracks give the absorptance first.
- Sectioning them before the Mines trip lets the X2's power ladder be re-centered on a measured absorptance instead
  of the model's band.
- Utah is a day trip (45 miles, ONR YIP Facilities). Mines is a multi-day trip of about 500 miles by road (estimate).

| When (estimate) | What | Depends on |
|---|---|---|
| Week of Jan 4, 2027 | Sterling sends the Mines and Utah requests, the EHS, research administration and shipping questions, and the CuNi 90/10 request to makers ([`outreach/`](outreach/)) | Sterling's edits |
| Week of Jan 4 | Order the stocked items: C71500 powder, Cu powder, one ERCuNiAl spool, 2 kg of C10100 wire, and C63000 and C70600 plate for substrates. Machine the 3° and 6° wedge fixtures | the request answers on what Mines already holds (M3, M8) |
| Jan 4–15 | Characterize the lab's NAB: re-sieve to 45–150 µm, size distribution, Hall flow, apparent density, O and N | the glovebox (for any Ni powder, EHS's answer to E1) |
| By Jan 15 | **Decision point.** If no maker can deliver CuNi 90/10 by early February, the trial's "CuNi" is C71500 | maker replies |
| Jan 11–29 | If Mines needs a full 2 kg fill: three more NAB atomizer runs and sieving (682 g of 45–150 µm per run, model) | the atomizer schedule; Mines' answer to M3 |
| By Jan 22 | EHS approval for Ni-bearing powders (decision 11), SDS for the lab's NAB (E4), packing | EHS |
| Late Jan to early Feb | **Utah session**, 2 days (below) | Utah's dates, the EHS approval |
| The week after Utah | Section the Utah tracks and walls; fit `η_eff`; re-center the X2 ladder | BYU metallography |
| Mid-February | **Mines session**, about 3 days (below) | Mines' dates, the powders |
| Late Feb to mid-March | Sectioning, Archimedes, hardness, conductivity, outside O analysis of the TIG walls | outside lab turnaround, 2–3 weeks (estimate) |
| By late March | Results in [`results/`](results/), the model refit, and a decision memo against [`decision-map.md`](decision-map.md) | all of the above |

## Utah MX-Lab, two days (11.0 machine hours base)

Both powders can be loaded at once (six feeders, ONR YIP Facilities). Each day starts with the tracks, because the
wall's power is set at 1.3 × that day's measured plate threshold.

| Day | Blocks | Machine time (estimate) |
|---|---|---|
| 1 | NAB: 48 tracks (38 min); read them under a stereo microscope; 5 fine-ladder tracks (11), 6 tilted tracks (18), 4 one-bead walls (65), the 30 × 5 × 10 mm wall (84), 3 cubes (114) | 5.5 h |
| 2 | CuNi: the same blocks | 5.5 h |
| Options | 400 °C plate tracks (26 min per alloy) if there is a heater (U5). The full 60 × 10 × 30 mm wall (about 12 h per alloy at 1.5 cm³/h), overnight if Utah allows unattended runs (U6) | 0.9 h; 12.3 h per wall |

## Mines, about three days

The X2 has four feeders (ADAPT), so NAB, CuNi, Cu and C71500 can all be loaded on the first morning. If Mines can
staff the X2 and the cobot at once, the cobot work runs alongside the X2 days. Otherwise add 1.5 days.

| Day | X2 (12.8 h base) | Cobot (2.9 h CMT, 5.8 h TIG) |
|---|---|---|
| 1 | NAB: 36 tracks (46 min); read them; 5 fine-ladder tracks (11), 6 tilted (28), 4 one-bead walls (53), the 60 × 10 × 30 mm wall (93), 4 cubes (70). Then the CuNi tracks (46) and tilted tracks (28), read overnight. About 6.3 h | CMT: 9 ERCuNiAl beads (49 min), 2 torch-angle beads (27), walls at 150 and 300 °C interpass (95). About 2.9 h |
| 2 | CuNi: 5 fine-ladder tracks (11), 4 one-bead walls (53), the wall (104), 4 cubes (75); the nine-step gradient (94); the feeder run-down (57). About 6.6 h | TIG in the argon tent, if the TPS/i has TIG and cold wire (M8): 3 beads (61), walls W1 and W3 (180). About 4 h |
| 3 | Options: 400 °C tracks (35 min per alloy) if there is a heater (M4); the CuNi wall under local shielding (104) if allowed (M6). About 2.9 h | TIG wall W2 under local shielding (110). Spare time for repeats |

If the cobot has no TIG, the TIG blocks run at BYU on a TIG welder with a cold-wire feeder inside the argon tent
(about 6 h, estimate). The setup follows Williams et al. 2019 (125–150 A DCEN, 2 mm/s, wire/travel 10–12;
[RAPDASA 2019](https://site.rapdasa.org/wp-content/uploads/2020/04/237-Williams.pdf)).

## Lab time after the sessions (estimate)

Tracks are laid side by side, so one transverse cut through a plate sections a whole row of tracks.

| Item | Count | Hours (estimate) |
|---|---|---|
| Polished sections: track rows, walls (transverse and longitudinal), cubes, the gradient (longitudinal), CMT and TIG walls | about 65 | about 100 (1.5 h each to cut, mount, polish, etch and image) |
| Archimedes density: walls, cubes, CMT and TIG blocks, as built and machined | about 40 readings | about 10 |
| HV1 profiles | about 20 | about 15 |
| Eddy-current %IACS: walls, cubes, gradient, TIG walls at four heights | about 30 readings | about 5, with a meter (open question: BYU's or a host's) |
| Outside O and N analysis: powders before and after, TIG walls | about 12 samples | sent out |

That is about three student-weeks of lab work (estimate).
