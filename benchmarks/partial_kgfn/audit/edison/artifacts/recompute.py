"""Independent LPBF audit. Run: python lpbf_audit/recompute.py --inputs ."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit


def powder_state(p):
    c = p[..., :3] + .001
    c = c / c.sum(axis=-1, keepdims=True)
    phase = np.exp(-8 * np.sum((c - [.7, .2, .1]) ** 2, axis=-1))
    a, b = p[..., 3], p[..., 4]
    solid = .3 + .7 * (1 - phase)
    psd = expit(.5 * phase + .3 * solid + .8 * a - .3 * b)
    rho = .5 + .2 * phase + .15 * a + .1 * np.sin(3 * b)
    return psd, rho


def downstream(w, d, h, r, c, t, u):
    q = expit(w / np.maximum(h, .01) - .5 + .4*d + .3*r + .2*c)
    s = expit(1 - .5*t - .3*u - .4*q + .3*d + .2)
    density = expit(1.5*d + q - .8*s)
    return .3 + .5 * expit(6*(density - .5))


def metrics(x):
    psd, rho = powder_state(x[..., :5])
    power, speed, spot, hatch, rotation, contour, preheat, dwell = np.moveaxis(x[..., 5:], -1, 0)
    w = expit(2*power - 1.5*speed + .8*spot - .3*psd + .2*rho)
    d = expit(2.5*power - 2*speed + .3*spot - .1*psd + .15*rho)
    y = downstream(w, d, hatch, rotation, contour, preheat, dwell)
    wc, dc = np.maximum(w, .01), np.maximum(d, .01)
    g = np.stack((d/wc - .8, 1 - 3.14159*w/(2*w + .3),
                  (hatch/wc)**2 + (.3/dc)**2 - 1), axis=-1)
    return y - np.maximum(g, 0).sum(axis=-1), y, g, w, d


def constants(p):
    psd, rho = powder_state(np.asarray(p))
    return .66 - .22*psd + .08*rho, -.1*psd + .15*rho


def root_for_k(k, relaxation=0.):
    return brentq(lambda l: expit(l)/expit(.8*l + k) - .8 - relaxation,
                  0., .6, xtol=1e-15)


def process_opt(p, relaxation=0.):
    k, beta = constants(p)
    l = root_for_k(k, relaxation)
    x = np.r_[p, (l + 1.7 - beta)/2.5, 1., 1., 0., 1., 1., 1., 1.]
    return x, metrics(x)


def cert_bounds():
    # z = exp(-L); r_D = 1 + exp(-K) z^(-.2) (.2 z - .8), increasing in z.
    psd_hi = expit(1.39)
    k_lo, k_hi = .66 - .22*psd_hi + .08*.5, .66 - .22*.5 + .08*.95
    l_hi = 2.8 - .1*.5 + .15*.95
    r0_hi = .5/expit(k_lo)
    r06_lo = expit(.6)/expit(.8*.6 + k_hi)
    z = np.exp(-l_hi)
    slope_r_lo = 1 + np.exp(-k_lo)*z**(-.2)*(.2*z - .8)
    q_lo = 1 - np.exp(-100*expit(k_lo))
    d_hi = expit(l_hi)
    wprime_hi = .8*.25/(d_hi*(1-d_hi))
    qprime_hi = np.exp(-100*expit(k_lo)) * (100*wprime_hi + .4)
    h_lo = .75 + q_lo - .8*expit(.7)
    dens_lo = expit(h_lo)
    outer = expit(6*(dens_lo-.5))
    slope_y_hi = 3*outer*(1-outer)*dens_lo*(1-dens_lo)*(1.5 + 1.08*qprime_hi)
    beta_lo = -.1*psd_hi + .15*.5
    beta_hi = -.1*.5 + .15*.95
    assert .8 + beta_lo > .6 and 1.7 > beta_hi
    assert r0_hi < .8 < r06_lo and 0 < slope_y_hi < slope_r_lo
    assert expit(k_lo) > .3/(3.14159-2)
    # Derivative bounds for the powder coefficients (phase, a, b).
    phase_K_slope_lo = .08*.2 - .22*.29/4
    atom1_K_slope_hi = .08*.15 - .22*.8*psd_hi*(1-psd_hi)
    atom2_K_curvature_hi = -.072*np.sin(3.) + .0198/4
    assert phase_K_slope_lo > 0 > atom1_K_slope_hi
    assert atom2_K_curvature_hi < 0 and .024*np.cos(3.) + .066/4 < 0
    return dict(K_interval=[k_lo, k_hi], L_upper=l_hi, ratio_L0_upper=r0_hi,
                ratio_L06_lower=r06_lo, ratio_slope_D_lower=slope_r_lo,
                yield_slope_D_upper=slope_y_hi, quality_slope_D_upper=qprime_hi,
                phase_K_slope_lower=phase_K_slope_lo, atom1_K_slope_upper=atom1_K_slope_hi,
                atom2_K_curvature_upper_on_pi_over_6_to_1=atom2_K_curvature_hi)


def powder_opt():
    def grad_b(b):
        q = expit(.59 - .3*b)
        return .024*np.cos(3*b) + .066*q*(1-q)
    b = brentq(grad_b, np.pi/6, 1., xtol=1e-15)
    # c=(.7,.2,.1) is realized by p[:3]=scale*c-.001. Pick scale=1.
    return np.array([.699, .199, .099, 0., b])


def derivatives(w, d):
    k = logit(w) - .8*logit(d)
    z = (1-d)/d
    dr_dd = 1 + np.exp(-k)*z**(-.2)*(.2*z - .8)
    dw_dd = .8*w*(1-w)/(d*(1-d))
    q = expit(100*w + .4*d)
    # Use expit(-z) for the complementary sigmoid to avoid roundoff near 1.
    dq_dd = q*expit(-100*w-.4*d)*(100*dw_dd+.4)
    s = expit(.4 - .4*q + .3*d)
    ds_dd = s*(1-s)*(.3 - .4*dq_dd)
    density = expit(1.5*d + q - .8*s)
    outer = expit(6*(density-.5))
    dy_dd = 3*outer*(1-outer)*density*(1-density)*(1.5+dq_dd-.8*ds_dd)
    return dy_dd/dr_dd, dr_dd*d*(1-d)*2.5


def check_source_nodes(inputs, x):
    # Execute only the ten selected node/constraint definitions; no benchmark imports.
    import torch
    names = """calphad_fn powder_psd_fn powder_density_fn energy_delivery_fn
    scan_strategy_fn thermal_mgmt_fn integration_fn characterization_fn
    keyhole_constraint balling_constraint lof_constraint""".split()
    path = inputs/'bofn_expanded_demo.py'
    tree = ast.parse(path.read_text())
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(tree.body) == len(names)
    env = dict(torch=torch, DTYPE=torch.double, DEVICE=torch.device('cpu'))
    exec(compile(tree, str(path), 'exec'), env)
    cal, ps, pdens, energy, scan, thermal, integ, mech, key, ball, lof = [env[n] for n in names]
    X = torch.from_numpy(x)
    comp = X[:, :3] + .001
    comp = comp / comp.sum(-1, keepdim=True)
    phase, solid, _ = cal(comp).split(1, dim=-1)
    d50 = ps(phase, solid, X[:, 3:5])
    rho = pdens(phase, X[:, 3:5])
    power, speed, spot, h, r, c, t, u = X[:, 5:].split(1, dim=-1)
    mp = energy(d50, rho, power, speed, spot)
    w, d = mp.split(1, dim=-1)
    q = scan(w, d, h, r, c)
    y = mech(integ(d, q, thermal(q, d, t, u)))[:, 0]
    g = torch.cat((key(mp), ball(mp), lof(mp, h)), dim=-1)
    obj = y - g.clamp_min(0).sum(-1)
    npobj, npy, npg, _, _ = metrics(x)
    errors = dict(objective=float(np.max(np.abs(npobj-obj.numpy()))),
                  yield_strength=float(np.max(np.abs(npy-y.numpy()))),
                  constraints=float(np.max(np.abs(npg-g.numpy()))))
    assert max(errors.values()) < 5e-14
    assert np.array_equal(np.all(npg <= 0, axis=1), (g <= 0).all(-1).numpy())
    return errors


def audit(inputs, torch_check=True):
    inputs = Path(inputs)
    names = ['lpbf_problem.py', 'bofn_expanded_demo.py', 'design_points_seeds0-9.csv', 'rec_grid_1024.csv']
    hashes = {n: hashlib.sha256((inputs/n).read_bytes()).hexdigest() for n in names}
    bounds = cert_bounds()
    p = powder_opt()
    x, (obj, y, g, w, d) = process_opt(p)
    assert abs(obj-y) < 2e-15 and abs(g[0]) < 2e-15 and np.all(g[1:] < 0)
    cols = [f'x{i}' for i in range(13)]
    design = pd.read_csv(inputs/names[2], float_precision='round_trip')
    grid = pd.read_csv(inputs/names[3], float_precision='round_trip')[cols].to_numpy()
    assert len(design) == 160 and len(grid) == 1024 and not design.duplicated(['seed','i']).any()
    assert np.all((grid >= 0) & (grid <= 1))
    des = design[cols].to_numpy()
    assert np.all((des >= 0) & (des <= 1))
    rng = np.random.default_rng(20260418)
    rng_pw = rng.random((1000, 5))
    all_pw = np.vstack((rng_pw, des[:, :5]))
    gaps = np.array([y - process_opt(row)[1][1] for row in all_pw])
    levels = [0, .25, .5, .75, .9, 1]
    seed_rows = {}
    for seed, ids in design.groupby('seed').indices.items():
        assert len(ids) == 16
        seed_rows[str(seed)] = np.quantile(gaps[1000 + ids], [0, .5, 1], method='linear').tolist()
    assert set(seed_rows) == set(map(str, range(10)))
    gp, gy, gg, _, _ = metrics(grid)
    grid_gaps = y - gp
    top = np.argsort(grid_gaps)[:5]
    examples = [p.copy(), np.r_[.35*np.array([.7,.2,.1])-.001, p[3:]],
                np.r_[[0,0,0], p[3:]], np.r_[[0,0,1], p[3:]], [0,0,1,1,0]]
    example_results = []
    for px in examples:
        xx, (_, yy, _, _, _) = process_opt(px)
        example_results.append(dict(powder=xx[:5].tolist(), value=yy, shortfall=y-yy))
    lam, g_power = derivatives(w, d)
    finite_shift = []
    for eps in [1e-3, 1e-4, 1e-5]:
        xminus, metminus = process_opt(p, -eps)
        xplus, metplus = process_opt(p, eps)
        xm, xp = x.copy(), x.copy()
        xm[5] -= eps
        xp[5] += eps
        finite_shift.append(dict(epsilon=eps, feasible_loss_at_g=y-metminus[0],
                                 infeasible_loss_at_g=y-metplus[0],
                                 relaxation_symmetric_derivative=(metplus[1]-metminus[1])/(2*eps),
                                 feasible_loss_at_power=y-metrics(xm)[0],
                                 infeasible_loss_at_power=y-metrics(xp)[0]))
    # Stress-test domination before applying the scalar bound, independently of root solves.
    mass = rng.random((65536, 13))
    mobj, _, _, _, md = metrics(mass)
    mk, _ = constants(mass[:, :5])
    wbar = expit(.8*logit(md)+mk)
    envelope = (downstream(wbar, md, 0, 1, 1, 1, 1)
                - np.maximum(md/wbar-.8, 0))
    assert np.max(mobj-envelope) < 2e-15
    result = dict(input_sha256=hashes, certificate=bounds, maximizer=x.tolist(),
                  optimum=y, objective_direct=obj, constraints=g.tolist(), width=w, depth=d,
                  powder_examples=example_results, random_seed=20260418, random_size=1000,
                  random_quantile_levels=levels, random_gap_quantiles=np.quantile(gaps[:1000], levels, method='linear').tolist(),
                  design_gap_min_median_max=seed_rows,
                  grid_feasible_count=int(np.sum(np.all(gg <= 0., axis=1))),
                  grid_closest_max_constraint_to_zero=float(np.min(np.abs(np.max(gg, axis=1)))),
                  grid_best=[dict(row_zero_based=int(i), gap=grid_gaps[i], objective=gp[i],
                                  yield_strength=gy[i], constraints=gg[i].tolist()) for i in top],
                  keyhole_multiplier=lam, power_keyhole_slope=g_power,
                  leading_loss_ratio=(1-lam)/lam, finite_shift=finite_shift,
                  domination_check_random_points=len(mass), domination_max_difference=float(np.max(mobj-envelope)),
                  random_gap_rows=gaps[:1000].tolist(),
                  design_gap_rows=[dict(seed=int(seed), i=int(i), gap=gap)
                                   for seed, i, gap in zip(design.seed, design.i, gaps[1000:])])
    if torch_check:
        result['source_node_verification'] = check_source_nodes(inputs, np.vstack((grid, des, mass[:1000])))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', type=Path, default=Path('.'))
    parser.add_argument('--out', type=Path, default=Path(__file__).resolve().with_name('results.json'))
    parser.add_argument('--skip-torch-check', action='store_true')
    args = parser.parse_args()
    outcome = audit(args.inputs, not args.skip_torch_check)
    args.out.write_text(json.dumps(outcome, indent=2, allow_nan=False) + '\n')
