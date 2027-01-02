"""Figures for the FT-1 ablation README (issue 558).

    python3 fig_ablation.py            # reads results/lean.json, results/cost/cost_parts.csv, results/screening/
writes figures/savings-vs-margin.png and figures/sobol-total-effects.png.

Savings vs margin: each ablation's `now` + `later` saving against the share of the as-drawn headroom it uses on its
worst judged metric (1 = at the limit), from the system model's median. Sobol: total-effect index of each ablation's
switch on each metric, mean over the screening seeds.
"""
import csv, json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE.parent / 'results'
FIG = HERE.parent / 'figures'
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
CAT = ['#257de0', '#f47230', '#00b894', '#f2a600']  # fixed order
RAMP = ['#cce3fd', '#9ec8f7', '#6aa8ee', '#3b86de', '#1f63b8', '#0e3d7e']
SHORT = {
    'G1': 'door vent', 'G2': 'diffuser', 'G3': 'check valve', 'G4': 'rotameter', 'G5': 'vent solenoids',
    'Gq': 'half purge flow', 'G6': 'recirc. loop', 'H1': 'bed heater', 'H2': 'bed insulation', 'H3': 'chilled loop',
    'R1': 'hopper vibrator', 'R2': 'steel blade', 'O1': 'cover slides', 'O3': 'Ø50.8 window', 'S1': '8 base supports',
    'S2': 'foot plates', 'S4': '60 Hz rule', 'S6': 'maple bench', 'F1': 'low-load screws', 'F2': 'welded frame',
    'M1': 'camera', 'M2': 'photodiode', 'M3': 'acoustic', 'M4': 'exhaust O₂', 'M5': 'stage TC', 'M6': 'sample pump',
    'C1': 'unused I/O', 'B1': 'Ø40 bed',
}
METRIC_SHORT = {
    'purge_box_100ppm_s': 'purge time', 'argon_per_purge_L': 'argon / purge', 'o2_floor_bed_ppm': 'O₂ floor',
    'coverage_pct': 'coverage', 'holes_pct': 'holes', 'hopper_discharge_mg_mm_s': 'hopper flow',
    'spot_err_office_um': 'spot error', 'curl_inbuild_um': 'curl', 'plate_bow_um': 'plate bow',
    'build_h_t3': 'build hours', 'availability_pct': 'availability', 'lost_builds_per_year': 'lost builds',
    'recoater_stage_max_C': 'stage temp.', 'tang_ft_point': 'lack of fusion', 'window_margin_t3_mm': 'window',
    'fiber_core_W': 'fiber core W', 'fiber_cladding_W': 'cladding W',
}


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.grid(True, color=GRID, lw=0.8, zorder=0)
    ax.set_axisbelow(True)


def headroom_used(oat, limits, metrics):
    worst, which = -np.inf, ''
    for m, v in oat.items():
        L = limits.get(m)
        if L is None or v['p_violate'] is None:
            continue
        b = metrics[m]['baseline']
        if abs(L - b) < 1e-12:  # 'no worse than as drawn' limits: any worsening breaks them
            worse = (v['p50'] - b) * (1 if metrics[m]['sense'] == 'max' else -1)
            u = 99.0 if worse > 1e-9 else 0.0
        else:
            u = (v['p50'] - b) / (L - b)
        if u > worst:
            worst, which = u, m
    return worst, which


def verdicts(lean, cost):
    metrics = {r['metric']: dict(baseline=float(r['baseline']), sense=r['sense']) for r in csv.DictReader(open(RES / 'metrics.csv'))}
    rows = []
    for a, st in lean['status'].items():
        if st not in ('candidate', 'deferred') or a not in cost:
            continue
        sav = float(cost[a]['d_now_usd']) + float(cost[a]['d_later_usd'])
        used, m = headroom_used(lean['oat'].get(a, {}), lean['limits'], metrics)
        if not np.isfinite(used) or used <= 0:
            used, m = max(0.0, used if np.isfinite(used) else 0.0), ''
        why = lean['rejected'].get(a, '')
        if a in lean['lean']:
            v = 0
        elif used > 1 or ('fails' in why and 'alone' not in why and 'passes only' not in why and used > 1):
            v = 1
        elif 'trade' in why or 'saves nothing' in why or 'capability' in why:
            v = 3
        else:
            v = 2
        rows.append(dict(id=a, save=sav, now=float(cost[a]['d_now_usd']), later=float(cost[a]['d_later_usd']),
                         used=used, metric=m, v=v, status=st))
    return rows


NAMES = ['Remove (lean FT-1)', 'Keep: breaks a limit alone',
         'Keep: passes alone, but a function, the shared budget or argon says keep', 'Trade, rule or capability (not a removal)']


def scatter(lean, cost):
    rows = verdicts(lean, cost)
    rows.sort(key=lambda r: (r['v'], -r['save']))
    n = len(rows)
    ys, y, prev = [], 0.0, None
    for r in rows:  # a gap between verdict groups
        if prev is not None and r['v'] != prev:
            y += 0.8
        ys.append(y)
        y += 1.0
        prev = r['v']
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 0.3 * (y + 2) + 1.2), dpi=160, sharey=True,
                                 gridspec_kw=dict(width_ratios=[1.25, 1.0], wspace=0.08))
    for ax in (a1, a2):
        style(ax)
        ax.grid(True, axis='x', color=GRID)
        ax.grid(False, axis='y')
    for r, yy in zip(rows, ys):
        c = CAT[r['v']]
        x0 = max(r['save'], 0)
        a1.barh(yy, r['save'], height=0.62, color=c, zorder=3)
        money = ('−' if r['save'] < 0 else '') + f"${abs(r['save']):,.0f}"
        a1.text(x0 + 60, yy, money + (' later' if r['status'] == 'deferred' else ''),
                va='center', fontsize=7.5, color=INK)
        u = min(r['used'], 3.0)
        a2.plot([0, u], [yy, yy], color=GRID, lw=1.2, zorder=2)
        a2.scatter([u], [yy], s=40, color=c, edgecolor='white', linewidth=1.5, zorder=3,
                   marker='>' if r['used'] > 3 else 'o')
        if r['used'] > 0.05:
            ms = METRIC_SHORT.get(r['metric'], r['metric'])
            txt = f'{ms}: worse than as drawn' if r['used'] == 99.0 else f"{r['used']:.2f}, {ms}"
            a2.text(u + 0.08, yy, txt, va='center', fontsize=7.5, color=INK)
    a1.set_yticks(ys)
    a1.set_yticklabels([f"{r['id']} {SHORT.get(r['id'], '')}" for r in rows], fontsize=8, color=INK)
    a1.invert_yaxis()
    a1.axvline(0, color=AXIS, lw=1)
    a1.set_xlim(-800, 5400)
    a1.set_xlabel('Saved, $ (`now`; `later` where marked; estimate)', color=INK2, fontsize=9)
    a2.axvline(1.0, color=INK2, lw=1, ls='--', zorder=1)
    a2.text(1.02, ys[0] - 0.9, 'limit', color=INK2, fontsize=8, va='bottom')
    a2.set_xlim(0, 5.4)
    a2.set_xticks([0, 0.5, 1, 2, 3])
    a2.set_xlabel('Headroom used on the worst metric (1 = at the limit)', color=INK2, fontsize=9)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=CAT[i], label=NAMES[i]) for i in range(4)], loc='upper left', ncol=2,
               frameon=False, fontsize=8.5, labelcolor=INK, bbox_to_anchor=(0.01, 0.965))
    fig.suptitle('What each ablation saves, and how much of its limit it uses (model median of the system model)',
                 x=0.01, ha='left', color=INK, fontsize=11.5, y=0.995)
    top = 1 - 1.0 / fig.get_figheight()
    fig.subplots_adjust(left=0.15, right=0.97, top=top, bottom=0.55 / fig.get_figheight() + 0.02)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / 'savings-vs-margin.png')
    return rows


def heatmap():
    p = RES / 'screening' / 'screen_summary.csv'
    if not p.exists():
        return
    rows = list(csv.DictReader(open(p)))
    mets = [m for m in METRIC_SHORT if any(r['metric'] == m for r in rows)]
    abl = sorted({r['ablation_id'] for r in rows if float(r['ST']) >= 0.02})
    Z = np.zeros((len(abl), len(mets)))
    for r in rows:
        if r['ablation_id'] in abl and r['metric'] in mets:
            Z[abl.index(r['ablation_id']), mets.index(r['metric'])] = max(0.0, float(r['ST']))
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list('blue', ['#ffffff'] + RAMP)
    fig, ax = plt.subplots(figsize=(1.0 + 0.62 * len(mets), 1.2 + 0.36 * len(abl)), dpi=160)
    im = ax.imshow(Z, cmap=cmap, vmin=0, vmax=1, aspect='auto')
    for i in range(len(abl)):
        for j in range(len(mets)):
            if Z[i, j] >= 0.05:
                ax.text(j, i, f'{Z[i, j]:.2f}', ha='center', va='center', fontsize=7,
                        color='white' if Z[i, j] > 0.55 else INK)
    ax.set_xticks(range(len(mets)))
    ax.set_xticklabels([METRIC_SHORT[m] for m in mets], rotation=40, ha='right', fontsize=8, color=INK2)
    ax.set_yticks(range(len(abl)))
    ax.set_yticklabels([f"{a} {SHORT.get(a, '+ 1° tilt' if a == 'O2' else '')}" for a in abl], fontsize=8, color=INK2)
    ax.set_xticks(np.arange(-0.5, len(mets)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(abl)), minor=True)
    ax.grid(which='minor', color='white', lw=2)
    ax.tick_params(which='both', length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=8, colors=INK2)
    cb.set_label('Sobol total-effect index (model)', fontsize=8.5, color=INK2)
    ax.set_title('One or two ablations drive each metric; the door vent and diffuser interact',
                 loc='left', color=INK, fontsize=11, pad=10)
    fig.tight_layout()
    fig.savefig(FIG / 'sobol-total-effects.png')


def main():
    lean = json.load(open(RES / 'lean.json'))
    cost = {r['id']: r for r in csv.DictReader(open(RES / 'cost' / 'cost_parts.csv'))}
    rows = scatter(lean, cost)
    heatmap()
    for r in rows:
        print(f"{r['id']:3s} saves {r['save']:8.0f}  uses {r['used']:6.2f} on {r['metric']:24s} verdict {r['v']}")


if __name__ == '__main__':
    main()
