"""Recommended parts.csv changes for the lean FT-1 (issue 558): listed, not applied.

    python3 recommend.py      # reads results/lean.json, writes results/recommended_changes.csv

One row per BOM row the lean set touches: the parts.csv id (bom-full.csv's parts_csv_id), the bom-full row, its
description, today's FT-1 quantity, the proposed quantity, the `now`/`later` dollars it frees, and which ablation
and finding it comes from. Additions (the head-tilt shim, the parts an ablation adds) are rows too.
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]
RES = HERE.parent / 'results'
sys.path.insert(0, str(HERE))
from ablations import A  # noqa: E402
from cost_parts import load, special  # noqa: E402

WHY = {
    'S1': 'structure: without the 8 base supports the 3-sigma office-floor spot error falls 47 -> 34 um (model); the 2 front knee braces stay (without them 79 um)',
    'S2': 'structure: 47 -> 52 um, inside the 55 um limit (model)',
    'S6': 'structure: a 1 in. particleboard bench gave 32 um (model); verify with a tap test before relying on it',
    'G3': 'gas: O2 floor at the bed 2.7 -> 34 ppm at -2 mbar exhaust suction, against the 1000 ppm start (model); availability -0.27 pts',
    'G4': 'control: ftctl reads neither flowmeter; availability -0.37 pts (model)',
    'G5': 'gas: manual vent valves in place of two of the three solenoids (model: availability -0.08 pts)',
    'F1': 'cost: half the screws, washers and nuts on low-load joints (cabinet, monitoring, safety chain, beam dump); not the frame',
    'M5': 'control: no supervisor decision reads the stage thermocouple; a stage overheat trips BOX_AIR_HOT at the same peak (model)',
    'M2': 'deferred item: no supervisor decision uses the photodiode; keep it off the later plan',
    'M3': 'deferred item: no supervisor decision uses acoustic emission; keep it off the later plan',
    'M6': 'deferred item: only if the box cannot push the sample (the row says so already)',
    'H3': 'deferred item: the chilled-water loop stays deferred',
    'O3': 'optics: a smaller window',
}


def main():
    lean = json.load(open(RES / 'lean.json'))
    rows, plan = load()
    by = {a['id']: a for a in A}
    out = []
    for i in lean['lean']:
        a = by[i]
        rem = a['remove'] if isinstance(a['remove'], dict) else special(a['remove'], rows)
        for bid, share in sorted(rem.items()):
            r = rows.get(bid)
            if r is None:
                continue
            q = float(r['qty_FT-1'] or 0)
            p = plan.get(bid, {'now': 0.0, 'later': 0.0})
            out.append(dict(ablation=i, parts_csv_id=r.get('parts_csv_id', ''), bom_id=bid, subassembly=r['subassembly'],
                            description=r['description'][:120], qty_now=q, qty_proposed=round(q * (1 - share), 2),
                            frees_now_usd=round(p['now'] * share, 2), frees_later_usd=round(p['later'] * share, 2),
                            change='remove' if share >= 0.999 else 'reduce', why=WHY.get(i, a['title'])))
        for x in a['add']:
            out.append(dict(ablation=i, parts_csv_id='(new)', bom_id='', subassembly='', description=x['desc'],
                            qty_now=0, qty_proposed=x['qty'],
                            frees_now_usd=-x['qty'] * x['unit_usd'] if x['phase'] == 'now' else 0.0,
                            frees_later_usd=-x['qty'] * x['unit_usd'] if x['phase'] != 'now' else 0.0,
                            change='add', why=WHY.get(i, a['title'])))
    cols = ['ablation', 'parts_csv_id', 'bom_id', 'subassembly', 'description', 'qty_now', 'qty_proposed', 'frees_now_usd',
            'frees_later_usd', 'change', 'why']
    with open(RES / 'recommended_changes.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    print(f'{len(out)} rows -> results/recommended_changes.csv')


if __name__ == '__main__':
    main()
