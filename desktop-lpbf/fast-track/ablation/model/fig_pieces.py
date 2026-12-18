"""Figure: FT-1's 1,943 pieces by category, joining hardware vs functional parts (issue 558)."""
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FT = HERE.parents[1]
C = {"each", "pair", "set", "pack", "kit", "roll", "box", "bottle", "tube", "can", "spool", "bag"}
JOIN = {'screw': 'Screws', 'ferrule': 'Wire ferrules', 't-nut': 'T-nuts', 'washer': 'Washers', 'terminal': 'Terminals',
        'tie': 'Cable ties', 'bracket': 'Brackets', 'nut': 'Nuts', 'insert': 'Other joining', 'rivet': 'Other joining',
        'standoff': 'Other joining', 'pin': 'Other joining', 'anchor': 'Other joining', 'clamp': 'Other joining'}
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
BLUE, ORANGE = '#257de0', '#f47230'


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def main():
    rows = list(csv.DictReader(open(FT / 'bom-full' / 'bom-full.csv')))
    live = [r for r in rows if f(r['qty_FT-1']) > 0 and r['unit'] in C and not (
        r['category'] == 'service' or r['category'] == 'extrusion cut')]
    cnt = Counter()
    for r in live:
        cnt[JOIN.get(r['category'], 'Functional parts')] += f(r['qty_FT-1'])
    items = sorted(cnt.items(), key=lambda x: x[1])
    total = sum(cnt.values())
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
    ys = range(len(items))
    cols = [ORANGE if k == 'Functional parts' else BLUE for k, _ in items]
    ax.barh(list(ys), [v for _, v in items], color=cols, height=0.62, edgecolor='white', linewidth=2)
    for y, (k, v) in zip(ys, items):
        ax.text(v + total * 0.006, y, f'{int(v):,}', va='center', ha='left', fontsize=8.5, color=INK)
    ax.set_yticks(list(ys), [k for k, _ in items], fontsize=9, color=INK)
    ax.set_xlabel('Pieces in FT-1 (bom-full, before spares)', fontsize=9, color=INK2)
    join = total - cnt['Functional parts']
    ax.set_title(f'{int(join):,} of FT-1\'s {int(total):,} pieces ({100 * join / total:.0f} %) are joining hardware',
                 fontsize=11, color=INK, loc='left')
    ax.grid(axis='x', color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(AXIS)
    ax.tick_params(axis='x', colors=INK2, labelsize=8)
    ax.tick_params(axis='y', length=0)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label='Joining hardware'), Patch(color=ORANGE, label='Functional parts')],
              loc='lower right', frameon=False, fontsize=8.5, labelcolor=INK)
    fig.tight_layout()
    out = FT / 'ablation' / 'figures' / 'pieces-by-category.png'
    fig.savefig(out)
    print(out, int(total), int(join))


if __name__ == '__main__':
    main()
