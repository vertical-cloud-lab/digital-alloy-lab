# Copper DED: subsystem Pareto studies (issue 522)

Work in progress (the six studies are running). Six studies, one per subsystem of CuDED-1, each with its own
`options.csv` in the columns of [`../../fast-track/options.csv`](../../fast-track/options.csv) and a short README that
says which option wins and why:

| Folder | Subsystem |
|---|---|
| [`heat-source/`](heat-source/README.md) | the heat source at the CB 154 power limit: IR at 0.75, 1 and 1.5 kW, blue, and TIG or PTA as fallbacks |
| [`feeders/`](feeders/README.md) | feeders for 0.5 kg lots: heel, response time, and the five feedstocks the Cu-Ni-Al-Fe-Mn box needs |
| [`atmosphere/`](atmosphere/README.md) | flow purge against a glovebox with purifier, and local shielding for NAB and CuNi |
| [`motion/`](motion/README.md) | the XY table, Z and their drives |
| [`monitoring/`](monitoring/README.md) | melt-pool monitoring and height control |
| [`controls/`](controls/README.md) | controls and interlocks |

## The six verdicts

<!-- BEGIN verdicts -->
| Subsystem | Fast track assumed | Verdict | Pick for CuDED-1 | Pick, expected (low-high) | Change against the fast track, expected | Options (read live today) |
|---|---|---|---|---|---|---|
| [Heat source](heat-source/README.md) | - | not done | - | - | - | 0 (0) |
| [Feeders](feeders/README.md) | - | not done | - | - | - | 0 (0) |
| [Atmosphere](atmosphere/README.md) | - | not done | - | - | - | 0 (0) |
| [Motion](motion/README.md) | - | not done | - | - | - | 0 (0) |
| [Melt-pool monitoring and height control](monitoring/README.md) | - | not done | - | - | - | 0 (0) |
| [Controls and interlocks](controls/README.md) | - | not done | - | - | - | 0 (0) |
<!-- END verdicts -->

<!-- BEGIN why -->

<!-- END why -->

## The fast track re-run with the studies' rows

<!-- BEGIN rerun -->
| Scenario | CuDED-1 as configured | Expected (low-high) | Machine / facility + approvals | Weeks, expected (low-high) | Density, % | Risk | Goal 3 pick | Goal 3 pick, expected |
|---|---|---|---|---|---|---|---|---|
| baseline | `IR1000/POW2CN/CNCOAX/LINKIT/DIYBOX/PHX/LASER/HEAT400` | $73,500 ($41,500-$153,500) | $57,500 / $16,000 | 22.3 (14.7-39.5) | 99.5 | 0.36 | `IR800AC/POW2CN/CNCOAX/LINKIT/DIYBOX/RAD/LASER/HEAT400` | $68,000 |
<!-- END rerun -->

## Proposed BOM changes, for the integration step

<!-- BEGIN bom -->
No study proposed a BOM change yet.
<!-- END bom -->

## Open questions

<!-- BEGIN questions -->
None yet.
<!-- END questions -->
