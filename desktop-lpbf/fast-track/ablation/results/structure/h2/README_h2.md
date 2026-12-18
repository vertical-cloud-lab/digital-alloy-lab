# H2 no_bed_insulation: Macor standoffs and fiberglass rope replaced by metal (FT-1 T3 bed, 200 C set point)
What ran: `analysis/fea/ft_thermal.py` (T3 bed, MK-27 as drawn, steady case of `case_bed_steady`) from a copy under
ORC `structure/h2/`, driven by `sims/structure/h2/h2_run.py` (no source edit). 4 cases per variant: fan (box air 39 C) and
still air (71 C), argon on/off. ~13 min per case, 130k nodes, mesh scale 1.0, 2 threads, partition m12.
Jobs `abl558-structure-h2-*`: baseline 16498582, steel_standoffs 16498773, al_standoffs 16498774,
al_standoffs_al_rope 16498775, al_standoffs_al_rope_h200 16498776, steel_standoffs_steel_rope 16498777. All exit 0.
Patch (monkeypatch in h2_run.py): MAT["macor"] -> ss304 (k 16.2) or al6061 (k 167); MAT["rope"] -> same metal; emissivity
0.30 (steel) / 0.10 (bare Al); standoff contacts (block/deck, 1000 W/m2K) kept; metal-rope contacts 1000 (firm
metal-on-metal; variant `_h200` keeps the table's 200 as a soft-contact check). Second patch: gmsh 4.15 aborts in HXT on the
X-VSR20A platform body, so that one body is meshed with Delaunay (baseline total 108.65 W vs 108.5 W in thermal_t3.md).
Numbers, fan, argon on (total heater W = plate + block; stage temps are body means, C):
| variant | heater W | d W | piston stage (platform) | recoater stage |
|---|---|---|---|---|
| baseline | 108.7 | 0 | 29.6 | 37.5 |
| steel standoffs, rope kept | 114.4 | +5.7 | 30.1 | 40.3 |
| Al standoffs, rope kept | 116.9 | +8.3 | 30.4 | 41.3 |
| Al standoffs + Al rope (h 1000) | 116.9 | +8.3 | 30.0 | 41.3 |  Still air (box air 71 C), argon on: baseline 95.2 W (stages 31.0 / 64.0), steel 100.3 (32.0 / 65.8), Al 102.6 (31.8 / 66.7),
Al+Al rope 102.5 (31.7 / 66.7). Argon off adds -22 W in fan air; see h2_rows.csv for all 192 rows (plate and block powers too). Reading: metal standoffs cost +5 to +8 W (+5 to +8 %), the rope metal adds nothing (<0.1 W): the rope is not an
insulation lever here. Stage temps barely move: the piston stage (platform) stays 28-32 C, the recoater stage tracks the
box air (set to 39 or 71 C in the model, pinned), +2 to +4 K from the bed. The recoater stage in still air (64-67 C, max
71 C) already exceeds the 50 C Zaber rating in the baseline; metal standoffs do not change that verdict. Caveats: stage and deck boundary conditions are the script's (box air fixed per case, stage body pinned at 25 C), so
the stage temperature response to the standoffs is understated if the real box air warms with the extra load; ~1 K
run-to-run noise in the piston stage (e.g. steel+steel rope is 1 K below baseline: coupling-point mesh noise, not physics).
Standoff contact conductance 1000 W/m2K is the script's estimate and sets how much metal standoffs leak. Raw JSON, logs,
PROVENANCE per job in `raw/`.
