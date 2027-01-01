"""Figures for the v0.3 design check, drawn only from results/*.json (which the check script wrote from the
parameter files). Each figure is stamped with the parameter-file hashes it came from.
Run after rerun_all.sh:  .venv/bin/python -I check_v0.3/plots.py"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, 'results')
FIG = os.path.join(HERE, 'figures')
os.makedirs(FIG, exist_ok=True)

# fixed categorical order, checked with palette_check.py (all pairs, normal + 3 CVD types, 3:1 on white)
COL = {'v0.3': '#D55E00', 'v0.4-candidate': '#0072B2', 'v0.4-candidate-water': '#009E73', 'v0.2': '#AA3377'}
NAME = {'v0.3': 'v0.3 as drawn', 'v0.4-candidate': 'Proposed (plugs, 700 mm tube, no water)',
        'v0.4-candidate-water': 'Proposed, with water collars', 'v0.2': 'v0.2'}
TEXT, MUTED, GRID = '#222222', '#666666', '#E3E3E3'
GRAYS = ['#4D4D4D', '#7A7A7A', '#A8A8A8', '#D0D0D0']

plt.rcParams.update({'font.size': 10, 'axes.edgecolor': '#9A9A9A', 'axes.labelcolor': TEXT, 'xtick.color': MUTED,
                     'ytick.color': MUTED, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': 0.6,
                     'axes.spines.top': False, 'axes.spines.right': False, 'lines.linewidth': 2,
                     'figure.facecolor': 'white', 'axes.facecolor': 'white', 'savefig.dpi': 150})


def load(v):
    return json.load(open(os.path.join(RES, v, 'results.json')))


R = {v: load(v) for v in ('v0.2', 'v0.3', 'v0.4-candidate', 'v0.4-candidate-water')}


def stamp(fig, versions, extra=''):
    s = '; '.join(f"{R[v]['meta']['params']} ({R[v]['meta']['params_sha256_12']})" for v in versions)
    fig.text(0.01, 0.005, f'Model estimates, not measurements. {extra}From {s}.', fontsize=7, color=MUTED, ha='left', va='bottom', wrap=True)


def check(v, cid):
    return next(c for c in R[v]['checks'] if c['id'] == cid)


# ---------------------------------------------------------------- 1. power budget
def fig_power():
    vs = ['v0.3', 'v0.4-candidate', 'v0.4-candidate-water']
    paths = [('shell', 'Body outer surface'), ('end', 'Body end plates'), ('tube', 'Exposed tube'),
             ('flange', 'Flanges (to water or air)')]
    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    ax.grid(axis='x', visible=False)
    x = np.arange(len(vs))
    totals = []
    for k, v in enumerate(vs):
        L = R[v]['details']['routeB_setpoint']['losses_W']
        vals = [L['shell'], L['end'], L['tube'], L.get('flange_water', L.get('flange_ext', 0))]
        bottom = 0
        for n, (val, (key, lab)) in enumerate(zip(vals, paths)):
            ax.bar(x[k], val - 2, bottom=bottom + 1, width=0.5, color=GRAYS[n], edgecolor='white', linewidth=2,
                   label=lab if k == 0 else None)
            if val > 60:
                ax.text(x[k], bottom + val / 2, f'{val:.0f}', ha='center', va='center', fontsize=8,
                        color='white' if n < 2 else TEXT)
            bottom += val
        A = R[v]['details']['routeA_setpoint']['total_W']
        ax.plot([x[k] + 0.27], [A], marker='<', ms=8, color=TEXT, linestyle='none')
        ax.text(x[k] + 0.31, A, f'hand\n{A:.0f} W', va='center', fontsize=7.5, color=TEXT)
        totals.append(bottom)
    P3 = R['v0.3']['details']['heater']['P_W']
    Pc = R['v0.4-candidate']['details']['heater']['P_W']
    for y, lab, col, ls in ((P3['nominal'], f"v0.3 wire on 120 V: {P3['nominal']:.0f} W", COL['v0.3'], '--'),
                            (Pc['low'], f"proposed wire on 114 V\n(low line): {Pc['low']:.0f} W", COL['v0.4-candidate'], '--'),
                            (Pc['low'] / 1.25, f"most loss it covers with\na 1.25 margin: {Pc['low'] / 1.25:.0f} W", COL['v0.4-candidate'], ':'),
                            (1440, '15 A circuit limit\n(12 A x 120 V): 1440 W', MUTED, '-.')):
        ax.axhline(y, color=col, linewidth=1.5, linestyle=ls, zorder=0)
        ax.text(2.62, y + 10, lab, fontsize=8, color=TEXT, ha='left', va='bottom')
    ax.set_xticks(x, [NAME[v].replace(' (', '\n(') + f'\n2D total: {t:.0f} W' for v, t in zip(vs, totals)])
    ax.set_ylabel('power to hold 1100 C, W')
    ax.set_ylim(0, 1600)
    ax.set_xlim(-0.5, 3.35)
    ax.spines['bottom'].set_bounds(-0.5, 2.5)
    ax.legend(loc='upper left', frameon=False, fontsize=8, title='Where the heat goes (2D model)', title_fontsize=8)
    ax.set_title('Heat loss at 1100 C against the power each heater can deliver', loc='left', fontsize=11, color=TEXT)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.93, bottom=0.24)
    stamp(fig, vs)
    fig.savefig(os.path.join(FIG, 'power_budget.png'))
    plt.close(fig)


# ---------------------------------------------------------------- 2. r-z sections
def fig_sections():
    vs = ['v0.3', 'v0.4-candidate']
    fig, axs = plt.subplots(2, 1, figsize=(9.0, 6.6), sharex=True)
    levels = np.arange(0, 1201, 50)
    for ax, v in zip(axs, vs):
        f = R[v]['details']['field_setpoint']
        rf, zf = np.array(f['rf']) * 1e3, np.array(f['zf']) * 1e3
        T = np.array([[np.nan if t is None else t for t in row] for row in f['T']])
        rc, zc = 0.5 * (rf[1:] + rf[:-1]), 0.5 * (zf[1:] + zf[:-1])
        Z, Rr = np.meshgrid(zc, rc)
        pc = ax.pcolormesh(zf, rf, np.ma.masked_invalid(T), cmap='Oranges', vmin=0, vmax=1200, shading='flat')
        cs = ax.contour(Z, Rr, np.ma.masked_invalid(T), levels=[60, 200, 600, 1000], colors=[TEXT], linewidths=0.9)
        ax.clabel(cs, fmt='%d C', fontsize=7, inline=True)
        b = R[v]['details']['routeB_setpoint']
        p = f"{R[v]['meta']['params']}"
        # markers: thermocouple and O-ring
        ax.plot([zc[0]], [rc[np.nanargmin(np.abs(rc - 0.0))]], alpha=0)
        det = R[v]['details']
        ax.set_ylabel('radius, mm')
        ax.set_aspect('equal')
        skin_note = ' (outer wall, not drawn)' if 'double' in str(R[v]['details'].get('routeB_setpoint', {})) or v == 'v0.4-candidate' else ''
        short = 'v0.3 as drawn' if v == 'v0.3' else 'Proposed'
        ax.set_title(f"{short}: {b['heater_power_W']:.0f} W to hold 1100 C; skin {b['skin_touch_max_C']:.0f} C{skin_note}; "
                     f"O-ring {b['T_oring_C']:.0f} C", loc='left', fontsize=10, color=TEXT)
    axs[-1].set_xlabel('distance from the furnace center along the tube, mm (half section; the other half is a mirror image)')
    cb = fig.colorbar(pc, ax=axs, shrink=0.8, pad=0.02)
    cb.set_label('temperature, C')
    for ax, v in zip(axs, vs):
        zf = np.array(R[v]['details']['field_setpoint']['zf']) * 1e3
        z_end = zf[-1]
        ax.annotate('O-ring', xy=(z_end - 15, 40), xytext=(z_end - 60, 14), fontsize=8, color=TEXT,
                    arrowprops=dict(arrowstyle='->', color=TEXT, lw=0.8))
        ax.annotate('control thermocouple', xy=(2, 40), xytext=(12, 14), fontsize=8, color=TEXT,
                    arrowprops=dict(arrowstyle='->', color=TEXT, lw=0.8))
        ax.axvline(150, color=MUTED, lw=0.8, ls=':')
        ax.text(147, 3, 'heated zone ends', fontsize=7, color=MUTED, rotation=90, va='bottom', ha='right')
        ax.text(60, 27, 'tube bore', fontsize=8, color=MUTED)
        if R[v]['details'].get('plugs_forgotten') is not None:
            ax.text(175, 17, 'plug', fontsize=8, color='white', ha='center', va='center', rotation=90)
    stamp(fig, vs, 'Contours at 60, 200, 600 and 1000 C. ')
    fig.savefig(os.path.join(FIG, 'sections.png'), bbox_inches='tight')
    plt.close(fig)


# ---------------------------------------------------------------- 3. tube profile
def fig_profile():
    import yaml
    vs = ['v0.3', 'v0.4-candidate', 'v0.4-candidate-water']
    A = yaml.safe_load(open(os.path.join(HERE, 'assumptions.yaml')))
    fl = A['flange']
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    geo, labs = {}, []
    for v in vs:
        p = yaml.safe_load(open(os.path.join(os.path.dirname(HERE), R[v]['meta']['params'])))
        half = p['tube']['length_mm'] / 2
        geo[v] = dict(body=p['heated_zone']['length_mm'] / 2 + p['insulation']['end_plug_thickness_mm'],
                      flange=half - fl['contact_length_mm'], oring=half - fl['oring_from_tube_end_mm'], end=half)
        pr = R[v]['details']['routeB_profile']
        z, T = np.array(pr['z_mm']), np.array(pr['T_C'])
        ax.plot(z, T, color=COL[v], lw=2)
        orr = R[v]['details']['routeB_setpoint']['T_oring_C']
        ax.plot([geo[v]['oring']], [orr], marker='o', ms=8, color=COL[v], mec='white', mew=2, zorder=5)
        labs.append([orr, f"{NAME[v]}\nO-ring {orr:.0f} C (hand route {R[v]['details']['routeA_setpoint']['T_oring_C']:.0f} C)"])
    labs.sort(key=lambda t: -t[0])
    for k in range(1, len(labs)):                       # keep two-line labels at least 110 C apart
        labs[k][0] = min(labs[k][0], labs[k - 1][0] - 110)
    for y, txt in labs:
        ax.text(368, y, txt, fontsize=8, color=TEXT, va='center')
    ax.axhline(200, color=MUTED, lw=1.3, ls='--')
    ax.text(5, 207, 'Viton limit 200 C', fontsize=8, color=TEXT)
    marks = [(150, 'heated zone ends')]
    for v, short in (('v0.3', 'v0.3'), ('v0.4-candidate', 'proposed')):
        marks += [(geo[v]['body'], f'{short} body ends'), (geo[v]['flange'], f'{short} flange starts')]
    for zz, lab in marks:                                # labels where the curves are not
        ax.axvline(zz, color=MUTED, lw=0.8, ls=':')
        ax.text(zz + 2, 1120 if zz > 215 else 15, lab, fontsize=7, color=MUTED, rotation=90, va='top' if zz > 215 else 'bottom')
    ax.set_xlim(0, 360)
    ax.set_ylim(0, 1150)
    ax.set_xlabel('distance from the furnace center, mm (dot: O-ring position and temperature)')
    ax.set_ylabel('tube wall temperature, C (2D model)')
    ax.set_title('Tube temperature from the hot zone to the end seal, furnace held at 1100 C', loc='left', fontsize=11, color=TEXT)
    fig.subplots_adjust(right=0.62, bottom=0.2)
    stamp(fig, vs)
    fig.savefig(os.path.join(FIG, 'tube_profile.png'), bbox_inches='tight')
    plt.close(fig)


# ---------------------------------------------------------------- 4. skin options
def fig_skin():
    d = json.load(open(os.path.join(RES, 'body_options.json')))
    rows = d['rows'][::-1]
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    y = np.arange(len(rows))
    c = COL['v0.4-candidate']
    for k, r in enumerate(rows):
        t25 = r['touch_B'] if r['touch_B'] is not None else r['touch_A']
        t35 = r['touch_B_worst'] if r['touch_B_worst'] is not None else r.get('touch_A_worst')
        ax.plot([t25, t35], [k, k], color=c, lw=1.5, alpha=0.6)
        ax.plot([t25], [k], 'o', ms=8, color=c, mec='white', mew=2)
        ax.plot([t35], [k], 'o', ms=8, mfc='white', mec=c, mew=1.8)
        ax.text(max(t35 + 3, 63), k, f"{t25:.0f}-{t35:.0f} C, OD {r['od_mm']:.0f} mm", va='center', fontsize=8, color=TEXT)
    ax.axvline(60, color=MUTED, ls='--', lw=1.3)
    ax.text(61.5, len(rows) - 0.55, 'touch limit 60 C', fontsize=8, color=TEXT)
    labels = [r['option'].replace(' (hand route only; typical microporous k)', '\n(hand route only)').replace('(candidate)', '(proposed)') for r in rows]
    ax.set_yticks(y, labels, fontsize=8)
    for tl, r in zip(ax.get_yticklabels(), rows):
        if 'candidate' in r['option']:
            tl.set_fontweight('bold'); tl.set_color(TEXT)
    ax.set_xlim(20, 210)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_xlabel('hottest body skin temperature at 1100 C, C\n(filled dot: 25 C room; open dot: 35 C room)')
    fig.suptitle('Body skin temperature by insulation and shell option', x=0.02, ha='left', fontsize=11, color=TEXT)
    fig.text(0.02, 0.905, 'Everything else as proposed (in-tube plugs, 700 mm tube, uncooled flanges). 60 C is the v0.2 touch criterion.',
             fontsize=8, color=MUTED, ha='left')
    fig.subplots_adjust(left=0.45, right=0.97, top=0.86, bottom=0.2)
    stamp(fig, ['v0.4-candidate'], 'Options are overrides of the proposed design. ')
    fig.savefig(os.path.join(FIG, 'skin_options.png'))
    plt.close(fig)


# ---------------------------------------------------------------- 5. O-ring sensitivity
def fig_oring():
    vs = ['v0.4-candidate-water', 'v0.4-candidate', 'v0.3']
    fig, ax = plt.subplots(figsize=(9.6, 3.9))
    for k, v in enumerate(vs):
        d = R[v]['details']
        s = list(d['oring_sensitivity_C'].values())
        b, a = d['routeB_setpoint']['T_oring_C'], d['routeA_setpoint']['T_oring_C']
        lo, hi = min(s + [b]), max(s + [b])
        ax.plot([lo, hi], [k, k], color=COL[v], lw=6, alpha=0.35, solid_capstyle='round')
        ax.plot([a], [k], 'D', ms=12, mfc='white', mec=COL[v], mew=1.8, zorder=3)
        ax.plot([b], [k], 'o', ms=7, color=COL[v], mec='white', mew=1.2, zorder=4)
        ax.text(hi + 6, k, f'{lo:.0f}-{hi:.0f} C', va='center', fontsize=8, color=TEXT)
    ax.axvline(200, color=MUTED, ls='--', lw=1.3)
    ax.text(202, 2.45, 'Viton limit 200 C', fontsize=8, color=TEXT)
    ax.set_yticks(range(len(vs)), [NAME[v] for v in vs], fontsize=8)
    ax.set_ylim(-0.6, 2.7)
    ax.set_xlim(0, 380)
    ax.set_xlabel('O-ring temperature with the furnace at 1100 C, C')
    fig.suptitle('End-seal O-ring temperature and how far the uncertain inputs move it', x=0.02, ha='left', fontsize=11, color=TEXT)
    ax.set_title('dot: 2D model; hollow diamond: hand route; bar: range over 9 sensitivity cases', loc='left', fontsize=8, color=MUTED)
    stamp(fig, vs, 'Cases: bore, end-cap, flange and tube emissivities, tube-flange contact 50-500 W/m2K, 35 C room. ')
    fig.subplots_adjust(left=0.3, right=0.97, top=0.82, bottom=0.3)
    fig.savefig(os.path.join(FIG, 'oring_sensitivity.png'))
    plt.close(fig)


# ---------------------------------------------------------------- 6. transients
def fig_transients():
    fig = plt.figure(figsize=(8.6, 7.6))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.3, 0.8, 1.1], hspace=0.45)
    ax1 = fig.add_subplot(gs[0])
    ax2 = fig.add_subplot(gs[1], sharex=ax1)
    ax3 = fig.add_subplot(gs[2])
    v = 'v0.4-candidate'
    rp = R[v]['details']['ramp']
    s = rp['series']
    t = np.array([x['t_s'] for x in s]) / 60
    Ta = 25
    sp = np.minimum(Ta + rp['ramp_C_per_min'] * t, 1100)
    ax1.plot(t, sp, color=MUTED, lw=1.5, ls='--')
    ax1.plot(t, [x['T_tc'] for x in s], color=COL[v], lw=2)
    ax1.text(150, 1000, 'dashed: program (8 C/min)', ha='left', fontsize=8, color=TEXT, va='top')
    ax1.text(60, 300, 'tube wall at the control TC', fontsize=8, color=TEXT)
    ax1.set_ylabel('temperature, C')
    ax1.set_title(f"{NAME[v]}: ramp at 8 C/min on a 114 V line; reaches 1100 C at {rp['t_reach_s'] / 60:.0f} min",
                  loc='left', fontsize=10, color=TEXT)
    P = [x['P_W'] for x in s]
    Pmax = R[v]['details']['heater']['P_W']['low']
    ax2.plot(t, P, color=COL[v], lw=2)
    ax2.axhline(Pmax, color=MUTED, ls='--', lw=1.3)
    ax2.text(2, Pmax + 20, f'heater maximum at 114 V: {Pmax:.0f} W', fontsize=8, color=TEXT)
    spans = rp.get('saturated_spans_min') or []
    top = spans[-1] if spans else None
    ax2.text(22, 180, "short on/off early on: the model's ideal controller catching a tube wall that lags the heater\n(a tuned PID will be smoother)" + (f"; flat at the top from {top[0]:.0f} to {top[1]:.0f} min: heater at its limit" if top else ''), fontsize=7.5, color=MUTED)
    ax2.set_ylabel('heater power, W')
    ax2.set_xlabel('time from start, min')
    ax2.set_ylim(0, 1300)
    mx = {}
    for vv in ('v0.3', 'v0.4-candidate-water', 'v0.4-candidate'):
        fc = R[vv]['details']['free_cooling']['series']
        tt = np.array([x['t_s'] for x in fc]) / 60
        T = np.array([x['T_tc'] for x in fc])
        rate = -np.diff(T) / np.diff(tt)
        ax3.plot(tt[1:], rate, color=COL[vv], lw=2, label=NAME[vv])
        mx[vv] = rate.max()
    ax3.text(6, 12.6, f"v0.3 as drawn: up to {mx['v0.3']:.1f} C/min", fontsize=8, color=TEXT)
    lu = [R[vv]['details']['free_cooling']['lumped_rate_C_per_min'] for vv in ('v0.4-candidate', 'v0.4-candidate-water')]
    ax3.text(2.6, 2.0, f"both proposed designs: up to {min(mx['v0.4-candidate'], mx['v0.4-candidate-water']):.1f}-{max(mx['v0.4-candidate'], mx['v0.4-candidate-water']):.1f} C/min"
             f" (2D model)\nlumped estimate: {min(lu):.1f}-{max(lu):.1f} C/min", fontsize=8, color=TEXT)
    ax3.legend(loc='lower right', frameon=False, fontsize=7.5)
    ax3.axhline(8, color=MUTED, ls='--', lw=1.3)
    ax3.text(29.5, 8.2, 'tube limit 8 C/min (80 mm OD)', fontsize=8, color=TEXT, ha='right', va='bottom')
    ax3.set_xlim(0, 30)
    ax3.set_ylim(0, 14)
    ax3.set_xlabel('time after the power is cut at 1100 C, min')
    ax3.set_ylabel('cooling rate, C/min')
    ax3.set_title('Free cooling from 1100 C (power cut or controller off)', loc='left', fontsize=10, color=TEXT)
    stamp(fig, ['v0.3', 'v0.4-candidate', 'v0.4-candidate-water'], 'v0.3 as drawn cannot reach 1100 C; its curve starts from a held 1100 C for comparison. ')
    fig.savefig(os.path.join(FIG, 'transients.png'), bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    fig_power()
    fig_sections()
    fig_profile()
    fig_skin()
    fig_oring()
    fig_transients()
    print('figures written to', FIG)
