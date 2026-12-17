# Copper DED: subsystem Pareto studies (issue 522)

Work in progress. Six studies, one per subsystem of CuDED-1, each with its own `options.csv` in the columns of
[`../../fast-track/options.csv`](../../fast-track/options.csv) and a short README that says which option wins and why:

| Folder | Subsystem |
|---|---|
| `heat-source/` | the heat source at the CB 154 power limit: IR at 0.75, 1 and 1.5 kW, blue, and TIG or PTA as fallbacks |
| `feeders/` | feeders for 0.5 kg lots: heel, response time, and the five feedstocks the Cu-Ni-Al-Fe-Mn box needs |
| `atmosphere/` | flow purge against a glovebox with purifier, and local shielding for NAB and CuNi |
| `motion/` | the XY table, Z and their drives |
| `monitoring/` | melt-pool monitoring and height control |
| `controls/` | controls and interlocks |

The roll-up (what changes in CuDED-1's pick and its expected cost) will replace this note when the six are done.
