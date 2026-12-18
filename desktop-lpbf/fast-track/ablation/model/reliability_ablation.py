"""Availability and downtime of FT-1 with each ablation (issue 558), on reliability/availability_model.py.

Each ablation changes some of the `ours` scenario's cause rows (rates, hands-on hours, parts waits, the
chance an event kills the build). The changes are ESTIMATES (EFFECTS below, each with its reason); the
Monte Carlo is the repo's model with common random numbers, so differences between variants are not noise.

    python3 reliability_ablation.py --list                       # the variants
    python3 reliability_ablation.py --variant H1 --years 200000  # one variant -> reliability_<id>.json
"""
import argparse, json, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REL = HERE.parents[2] / 'reliability'
sys.path.insert(0, str(REL))
import availability_model as am  # noqa: E402

# ablation -> list of (cause, field, multiplier, reason). Fields: rate, fix, parts_wait, p_parts, kills.
EFFECTS = {
    'baseline': [],
    'G1': [('G4', 'rate', 0.95, 'one bulkhead and valve fewer to leak')],
    'G2': [],
    'G3': [('G4', 'rate', 1.2, 'v2: the gas stream\'s leak model keeps the bed under 34 ppm even at -2 mbar suction; '
                               'what is left is backflow when the argon stops'),
           ('G4', 'kills', 1.1, 'an excursion mid-build stops it')],
    'G4': [('G5', 'rate', 1.3, 'no flow reading: argon use and a falling supply go unseen'),
           ('G4', 'fix', 1.2, 'a failed purge is slower to diagnose without the flow')],
    'G5': [('S1', 'rate', 0.95, 'two solenoids and two outputs fewer'),
           ('G4', 'rate', 1.1, 'a vent left open or shut by hand')],
    'H1': [('P2', 'rate', 0.3, 'no cartridge heaters; the plate thermocouple stays'),
           ('R2', 'rate', 1.36, '503: in-build curl 19 um at 25 C vs 14 um at 200 C'),
           ('S1', 'rate', 0.95, 'three channels and two controllers fewer')],
    'H2': [('P1', 'rate', 1.3, 'more heat into the piston and stage'),
           ('P2', 'rate', 1.1, 'heaters run harder')],
    'H3': [('F2', 'rate', 1.3, 'the chiller puts 1.9-2.5 kW into the room where the loop puts 0.3 kW')],
    'R1': [('H2', 'rate', 10.0, '502: with the motor off the powder arches and the hopper stops'),
           ('H2', 'kills', 1.6, 'a stopped hopper ends the build')],
    'R2': [('R1', 'rate', 0.7, 'a steel blade wears slower than the cord'),
           ('R2', 'rate', 2.0, 'a rigid blade strikes curled edges the cord rides over'),
           ('R3', 'rate', 2.0, 'harder strikes reach the drive'),
           ('H2', 'rate', 1.5, '502: coverage 41 % vs 50 %, holes 20 % vs 9 %')],
    'O1': [('O1', 'fix', 3.0, 'clean the window in place instead of swapping a slide'),
           ('O1', 'p_parts', 3.0, 'no sacrificial slide: the $905 window is the consumable'),
           ('O2', 'rate', 2.5, 'spatter and soot land on the window itself')],
    'O2': [('L2', 'rate', 0.4, 'ADDING the 1 deg tilt: worst-case core return 4.65 W -> 1.3 W (issue 451)')],
    'O3': [('O2', 'rate', 1.5, 'higher fluence on a smaller window'),
           ('O1', 'rate', 1.2, 'fouling covers more of the beam footprint')],
    'S1': [], 'S2': [], 'S4': [], 'S6': [],
    'F1': [('X4', 'rate', 1.02, 'a few more loose covers and brackets in the first year')],
    'F2': [('X4', 'rate', 1.05, 'a welded frame cannot be shifted when a part does not fit')],
    'M1': [('H2', 'kills', 1.4, 'short feeds go unseen and propagate'),
           ('R2', 'kills', 1.1, 'a strike is seen later')],
    'M2': [],
    'M3': [('R3', 'rate', 1.1, 'no acoustic cue of a strike')],
    'M4': [('G3', 'fix', 1.3, 'no second O2 reading to cross-check a drifting analyzer'),
           ('G3', 'kills', 1.2, 'a drifted analyzer is trusted longer')],
    'M5': [('P1', 'fix', 1.05, 'v2, stage thermocouple only: no decision reads it (fault injection: BOX_AIR_HOT catches a '
                               'stage overheat at the same peak); its log no longer helps diagnosis')],
    'M6': [('G3', 'rate', 1.1, 'slower sample response')],
    'C1': [('S1', 'parts_wait', 1.2, 'no unused modules on the shelf as spares')],
    'B1': [('H1', 'rate', 1.3, 'the T3 bed takes 4.5x the powder a layer of the 40 mm bed')],
}
FIELD = {'rate': ('rate_lo', 'rate_hi'), 'fix': ('fix_h_lo', 'fix_h_hi'), 'parts_wait': ('parts_d_lo', 'parts_d_hi'),
         'p_parts': ('p_parts',), 'kills': ('kills_build',)}


def variant_rows(rows, vid):
    out = [dict(r) for r in rows]
    for cause, field, mult, _ in EFFECTS[vid]:
        for r in out:
            if r['cause_id'] == cause:
                for k in FIELD[field]:
                    r[k] = min(r[k] * mult, 1.0) if k in ('p_parts', 'kills_build') else r[k] * mult
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--variant', default='baseline')
    ap.add_argument('--years', type=int, default=200000)
    ap.add_argument('--seed', type=int, default=448)
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.list:
        print(' '.join(EFFECTS))
        return
    inputs = am.read_inputs()
    order = []
    for r in inputs:
        if r['cause_id'] not in order:
            order.append(r['cause_id'])
    ours = [r for r in inputs if r['scenario'] == 'ours']
    res = am.run(variant_rows(ours, a.variant), a.years, a.seed, order)
    av = res['avail']
    down = sum(g['hands_on'] + g['service'] + g['parts'] for g in res['cal'].values())
    out = dict(variant=a.variant, years=a.years, seed=a.seed, label='model (repo Monte Carlo) on estimated inputs',
               avail_mean=float(np.mean(av)), avail_p10=float(np.percentile(av, 10)), avail_p50=float(np.percentile(av, 50)),
               avail_p90=float(np.percentile(av, 90)), down_days_mean=float(np.mean(down)),
               lost_builds_per_run_year=float(np.mean(res['lost_per_run_year'])),
               effects=[dict(cause=c, field=f, mult=m, reason=why) for c, f, m, why in EFFECTS[a.variant]])
    Path(f'reliability_{a.variant}.json').write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != 'effects'}))


if __name__ == '__main__':
    main()
