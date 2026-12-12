#!/usr/bin/env python
"""Thermal FE cases for the configuration comparison (PR 294, 2026-12-11).

A wrapper round analysis/fea/ft_thermal.py, which is imported and not edited: its Model, steady(), transient(),
summarize() and laser helpers do the work, and its own outputs are pointed at scratch (FT_THERMAL_OUT, FT_THERMAL_RUN
under /tmp/cfg-thermal), so nothing under analysis/out/fea/ is touched. Each finished case is written at once to
analysis/out/configurations/thermal/fe_cases.json (temp file, then rename); a case that is already there is skipped
unless --force is given.

    python thermal_fe.py list                      # the case names
    python thermal_fe.py run steady_d40 laser_t3   # named cases, in order
    python thermal_fe.py run stage1                # a group (stage1, stage2, conv, all)
    CFG_THERMAL_MODEL=959dc7f6 python thermal_fe.py run xcheck   # the cross-check on the pre-merge CAD model

Which CAD model (CFG_THERMAL_MODEL):
  current   cad/ft_model.py as checked out (after PR 364's integration). Its build() now passes every part list
            through the vendor passes (motion-powder's real stages and bed, the electrical parts); those need shapely
            and replace the stand-in bodies the thermal mesh is made of, so the wrapper turns those two passes into
            pass-throughs (MP.upgrade, ft_electrical.apply) and caches build() by (state, pz, bed). The parametric
            bodies (deck, rod, gland, clamp, stage envelopes, nozzle, collector) are the current model's.
  959dc7f6  the model as it was when thermal.json and thermal_t3.json were made: a snapshot of that commit's cad/
            sources in scratch (CFG_THERMAL_OLDTREE, default /tmp/cfg-thermal/old959), made with `git archive`.

One core: OMP/OPENBLAS/MKL threads are set to 1 here. Units as in ft_thermal: W, K, s; temperatures in °C.
"""
from __future__ import annotations

import json
import os
import pathlib
import resource
import sys
import time

os.environ.setdefault("FT_THERMAL_OUT", "/tmp/cfg-thermal/out")     # never analysis/out/fea
os.environ.setdefault("FT_THERMAL_RUN", "/tmp/cfg-thermal/run")
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
OUT = FT / "analysis" / "out" / "configurations" / "thermal"
MODEL = os.environ.get("CFG_THERMAL_MODEL", "current")
CASES_JSON = OUT / ("fe_cases.json" if MODEL == "current" else f"fe_cases_{MODEL}.json")
PYDEPS = pathlib.Path(os.environ.get("CFG_THERMAL_PYDEPS", "/tmp/cfg-thermal/pydeps"))
OLDTREE = pathlib.Path(os.environ.get("CFG_THERMAL_OLDTREE", "/tmp/cfg-thermal/old959"))


def load_ft():
    """Import ft_thermal against the chosen CAD model; returns the module."""
    if MODEL == "current":
        sys.path.insert(0, str(FT / "analysis" / "fea"))
        if PYDEPS.exists():
            sys.path.append(str(PYDEPS))
        import ft_thermal as ft
        M = ft.M
        if hasattr(M, "MP"):                     # the vendor passes: not thermal bodies (see the docstring)
            M.MP.upgrade = lambda parts, *a, **k: parts
            try:
                import ft_electrical as FE
                FE.apply = lambda parts, *a, **k: parts
            except Exception as e:  # noqa: BLE001
                print("  ft_electrical not stubbed:", e)
    else:
        sys.path.insert(0, str(OLDTREE / "desktop-lpbf" / "fast-track" / "analysis" / "fea"))
        import ft_thermal as ft
        M = ft.M
    assert "configurations" not in str(ft.OUT) and not str(ft.OUT).endswith("out/fea"), ft.OUT
    _build, cache = M.build, {}

    def build(state, *a, **kw):
        key = (state, a, tuple(sorted(kw.items())))
        if key not in cache:
            t0 = time.time()
            cache[key] = _build(state, *a, **kw)
            print(f"  CAD build {key}: {len(cache[key])} parts ({time.time() - t0:.0f} s)", flush=True)
        return cache[key]

    M.build = build
    return ft


ft = load_ft()
M = ft.M
P = ft.P


# ------------------------------------------------------------------------------------------------
# Store
# ------------------------------------------------------------------------------------------------
def load():
    return json.loads(CASES_JSON.read_text()) if CASES_JSON.exists() else {}


def store(key, val):
    R = load()
    R[key] = val
    R["_meta"] = dict(model=MODEL, ft_model=str(pathlib.Path(M.__file__).resolve()).replace(str(FT), "fast-track"),
                      updated_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = CASES_JSON.with_suffix(".tmp")
    tmp.write_text(json.dumps(R, indent=1, default=float))
    os.replace(tmp, CASES_JSON)


def rss_mb():
    return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 0)


def r2(x, n=2):
    return None if x is None else round(float(x), n)


# ------------------------------------------------------------------------------------------------
# Models
# ------------------------------------------------------------------------------------------------
def make(bed="d40", state="FT-1", pz=0.0, air="fan", scale=1.0, gas=True, **kw):
    """A Model of a bed: 'd40' (also FT-0 and FT-1V), 't3' (MK-27 as drawn: 6061 nozzle and collector on 2 mm PEEK
    base plates) or 'd25' (the Ø25 sleeve in the Ø40 well)."""
    ft.BED = bed if state == "FT-1" else "d40"
    if ft.BED == "t3":
        return ft.model_mount(None, state, pz, air, scale=scale, gas=gas, as_drawn=True, **kw)
    return ft.Model(state, pz, air, scale=scale, gas=gas, **kw)


def set_air(m, T_in):
    """Change the enclosure's air temperature on a built model (what Model.__init__ does with `air`)."""
    m.T_in = float(T_in)
    m.ex["Tinf"] = np.where(m.ex["env"], m.T_in, m.T_out)


def air_temp(m, air):
    return (ft.CUBE_AIR if m.geo["cube"] else ft.CASES_AIR)[air] if isinstance(air, str) else float(air)


def pick(m, T, Q, label):
    """The numbers of one steady field that the comparison uses (from ft_thermal.summarize)."""
    s = ft.summarize(m, T, Q, label)
    b = s["bodies"]
    o = dict(label=label, nodes=int(m.N), T_in=m.T_in, gas_on=bool(m.gas_on),
             Q_plate=r2(Q["plate"], 3), Q_block=r2(Q["block"], 3), Q_total=r2(Q["plate"] + Q["block"], 3),
             sensors=s["sensors"], block=b.get("block"), deck=b.get("deck"), recoater=b.get("recoater stage"),
             platform=b.get("platform"), stage_body=b.get("stage body"), nozzle=b.get("nozzle"), collector=b.get("collector"),
             floor=b.get("floor"), substrate=b.get("substrate"), heater_plate=b.get("heater plate"), sleeve=b.get("sleeve"),
             deck_under_recoater=s.get("deck_under_recoater"), substrate_top_r15=s.get("substrate_top_r15"),
             oring_upper=s.get("oring_upper"), flows={k: v for k, v in s["flows_W"].items() if k != "exposed_by_body"},
             heat_cap_JK=s["heat_cap_JK"])
    o["plate_mean"] = r2(m.avg_vec(["substrate", "heater plate"]) @ T)
    o["block_mean"] = r2(m.avg_vec(["block"]) @ T)
    if "blanks_area" in s:
        o["blanks"] = {k: s["blanks_area"][k] for k in ("min", "mean", "max", "ends_minus_middle_K")}
    if "gas" in s:
        o["gas"] = {k: v for k, v in s["gas"].items() if k != "regions"}
    if m.bed == "d40":
        try:
            m._pr = ft.probes(m)
            o.update(ft.gap_G(m, T, s))
        except Exception as e:  # noqa: BLE001
            o["gap_G_error"] = str(e)
    return o


# ------------------------------------------------------------------------------------------------
# Cases
# ------------------------------------------------------------------------------------------------
def steady_case(bed="d40", state="FT-1", scale=1.0, gases=(True, False), airs=("fan", "still")):
    """The set point (substrate top center and block TC at 200 °C): heater powers and body temperatures with the
    argon on (cross-flow; on the T3 also the flow through the nozzle and collector) and off, at each box-air case."""
    out = dict(bed=bed, state=state, mesh_scale=scale, runs={})
    for gas in gases:
        t0 = time.time()
        m = make(bed, state, 0.0, "fan", scale, gas)
        T = None
        for air in airs:
            set_air(m, air_temp(m, air))
            t1 = time.time()
            T, Q = m.steady(T0=T)
            key = f"gas{'on' if gas else 'off'}_{air if isinstance(air, str) else f'{air:g}C'}"
            out["runs"][key] = dict(pick(m, T, Q, f"{state}_{bed}_{key}"), seconds=round(time.time() - t1, 1))
            o = out["runs"][key]
            print(f"  {state} {bed} x{scale:g} {key}: {o['Q_plate']:.2f} + {o['Q_block']:.2f} = {o['Q_total']:.2f} W; block "
                  f"{o['block']['mean']}, deck {o['deck']['mean']}, recoater {(o['recoater'] or {}).get('mean')}; nodes {m.N} "
                  f"({time.time() - t0:.0f} s, peak {rss_mb():.0f} MB)", flush=True)
        out["nodes"] = int(m.N)
    out["seconds"], out["peak_rss_MB"] = None, rss_mb()
    return out


WARM = {   # heater groups' full power (W) by variant; cartridges are 24 V 50 W each
    "d40": {"6x50": dict(plate=100.0, block=200.0)},
    "d25": {"5x50": dict(plate=50.0, block=200.0)},
    "t3": {"8x50": dict(plate=200.0, block=200.0), "6x50": dict(plate=100.0, block=200.0),
           "7x50": dict(plate=150.0, block=200.0)},
}


def warm_metrics(m, rec, qmax, tc0, dt):
    t = rec["t"]
    sub, blk = rec["sub_top"], rec["tc_block"]

    def first(mask):
        return float(t[np.argmax(mask)]) if mask.any() else None

    def settle(v, sp):
        bad = np.where(np.abs(v - sp) > 1.0)[0]
        if not len(bad):
            return 0.0
        return float(t[bad[-1] + 1]) if bad[-1] + 1 < len(t) else None

    def at(v, ts):
        return r2(np.interp(ts, t, v))

    qt = rec["Q_plate"] + rec["Q_block"]
    res = dict(Q_max=qmax, total_W=sum(qmax.values()), amps_24V=round(sum(qmax.values()) / 24.0, 2), nodes=int(m.N), dt_s=dt,
               t_end_s=float(t[-1]), tc_plate_setpoint=r2(tc0),
               t_sub_190_s=first(sub >= 190.0), t_sub_199_s=first(sub >= 199.0), t_block_190_s=first(blk >= 190.0),
               t_block_199_s=first(blk >= 199.0), t_both_199_s=first((sub >= 199.0) & (blk >= 199.0)),
               sub_overshoot_K=r2(sub.max() - ft.SET_SUB), block_overshoot_K=r2(blk.max() - ft.SET_TC),
               t_settle_sub_1K_s=settle(sub, ft.SET_SUB), t_settle_block_1K_s=settle(blk, ft.SET_TC),
               sub_at_s={f"{ts:g}": at(sub, ts) for ts in (120.0, 240.0, 300.0, 480.0, 600.0)},
               block_at_s={f"{ts:g}": at(blk, ts) for ts in (120.0, 240.0, 300.0, 480.0, 600.0, 900.0)},
               plate_mean_at_s={f"{ts:g}": at(rec["plate_mean"], ts) for ts in (120.0, 240.0, 300.0)},
               peak_W=r2(qt.max(), 1), energy_kJ=r2(float(np.sum(qt) * dt) / 1e3, 1),
               platform_end=r2(rec["platform"][-1]), recoater_end=r2(rec["recoater"][-1]),
               plate_ahead_max_K=r2((rec["plate_mean"] - rec["block_mean"]).max(), 1), n_factor=int(m.n_factor))
    k = max(int(round(10.0 / dt)), 1)
    res["trace"] = {q: [round(float(v), 2) for v in rec[q][::k]] for q in ("t", "sub_top", "tc_plate", "tc_block", "Q_plate", "Q_block")}
    return res


def warmup_case(bed="d40", scale=1.3, variants=None, t_end=2400.0, dt=2.0):
    """Warm-up from 20 °C under ft_thermal's PI loops at full power, the argon off (idle purge), box air 39 °C from
    switch-on (as case_warmup / case_bed_warmup; shorter: t_end s at dt s steps)."""
    variants = variants or list(WARM[bed])
    t0 = time.time()
    m = make(bed, "FT-1", 0.0, "fan", scale, gas=False)
    m._pr = ft.probes(m)
    T_ss, Q_ss = m.steady()
    tc0 = m.at(T_ss, "tc_plate")
    out = dict(bed=bed, mesh_scale=scale, nodes=int(m.N), Q_steady={k: r2(v, 2) for k, v in Q_ss.items()}, T_in=m.T_in, variants={})
    for v in variants:
        qmax = dict(WARM[bed][v])
        ctrl = ft.controllers(m, tc0, ft.SET_TC, qmax)
        t1 = time.time()
        times = np.arange(0.0, t_end + 1e-9, dt)
        rec, _ = m.transient(np.full(m.N, 20.0), times, ctrl, Qmax=qmax, probes=m._pr)
        res = warm_metrics(m, rec, qmax, tc0, dt)
        res["runtime_s"] = round(time.time() - t1, 1)
        out["variants"][v] = res
        print(f"  warm-up {bed} x{scale:g} {v} ({res['total_W']:.0f} W, {res['amps_24V']} A): substrate 199 °C at "
              f"{res['t_sub_199_s']} s, block {res['t_block_199_s']} s, both {res['t_both_199_s']} s; overshoot "
              f"{res['sub_overshoot_K']} K; {res['n_factor']} factorizations ({res['runtime_s']:.0f} s, peak {rss_mb():.0f} MB)", flush=True)
    out["seconds"], out["peak_rss_MB"] = round(time.time() - t0, 1), rss_mb()
    return out


# ---- laser heat -------------------------------------------------------------------------------------------------
D40_OVERHEAD = ft.T_LAYER - ft.T_ON          # s a layer that is not laser-on (list overhead and recoat): 3.45
T3_OVERHEAD = ft.T3_LAYER - ft.T3_ON         # 6.9
SWEEP_W = {"d40": (5.0, 10.0, 14.0, 20.0, 27.5, 34.6, 42.5, 50.0, 60.0, 69.3, 80.0, 90.0, 100.0),
           "t3": (10.0, 20.0, 30.0, 38.0, 46.0, 55.0, 62.6, 75.0, 90.0, 105.0, 125.2, 150.0, 180.0, 210.0, 240.0)}


def laser_model(bed, scale, pz=0.0):
    """Model with the laser's load vector(s): the Ø40's five coupons (on the bare substrate at pz 0, on the coupon
    tops in the powder below it) or the T3's three bars on the bare substrate; gas on, box air with the fan."""
    if bed == "t3":
        m = make("t3", "FT-1", 0.0, "fan", scale, gas=True)
        zt = m.geo["zt"]
        cx, cy = M.T3["c"]
        m.lvecs = [ft.rect_vector(m, zt, ["substrate"], (cx + b[0], cx + b[1], cy + b[2], cy + b[3])) for b in ft.T3_BARS]
        m.lvec = sum(m.lvecs) / 3.0
        m._z_top, m._names = zt, ["substrate"]
    else:
        if pz < -0.5:
            m = make("d40", "FT-1", pz, "fan", scale, gas=True, powder=True, coupons=True)
            m._z_top, m._names = m.geo["zbed"], ["coupons"]
        else:
            m = make("d40", "FT-1", 0.0, "fan", scale, gas=True)
            m._z_top, m._names = m.geo["zt"], ["substrate"]
        m.lvec = m.laser_vector(m._z_top, m._names)
    m._pr = ft.probes(m)
    return m


def laser_row(m, T, Q, Pm, tc0):
    pr = m._pr
    row = dict(P_abs_W=Pm, Q_plate=r2(Q["plate"], 3), Q_block=r2(Q["block"], 3), sub_top=r2(m.at(T, "sub_top")),
               tc_plate=r2(m.at(T, "tc_plate")), tc_block=r2(m.at(T, "tc_block")), plate_mean=r2(pr["plate_mean"] @ T),
               block_mean=r2(pr["block_mean"] @ T), platform=r2(pr["platform"] @ T), recoater=r2(pr["recoater"] @ T))
    if m.bed == "t3":
        row.update(blanks_mean=r2(pr["blanks_mean"] @ T), blanks_max=r2(T[pr["blanks_max"][1]].max()),
                   blanks_min=r2(T[pr["blanks_min"][1]].min()), long_walls=r2(pr["long_walls"] @ T))
    else:
        row["area_max"] = r2(ft.build_area_max(m, T, m._z_top, m._names))
        if "coupon_mean" in pr:
            row["coupon_mean"] = r2(pr["coupon_mean"] @ T)
    return row


def laser_sweep_case(bed="d40", scale=1.3, pz=0.0, powers=None, lever=False, main=True):
    """Steady plate temperature against the mean absorbed laser power, the heaters under control: the plate loop on
    its TC (at the reading that puts the substrate top at 200 °C with no laser), the block loop on its TC at 200 °C
    (ft_thermal.case_laser / case_t3_laser, more powers). lever: the same with the block held 20 K lower and the
    plate heater off (case_t3_sens)."""
    t0 = time.time()
    m = laser_model(bed, scale, pz)
    T0, Q0 = m.steady()
    tc0 = m.at(T0, "tc_plate")
    out = dict(bed=bed, pz=pz, mesh_scale=scale, nodes=int(m.N), tc_plate0=r2(tc0), base=laser_row(m, T0, Q0, 0.0, tc0),
               heat_cap_JK={b["name"]: round(b["heat_cap_JK"], 1) for b in m.B}, rows=[], lever_rows=[])
    T = T0
    for Pm in ((powers or SWEEP_W[bed]) if main else ()):
        T, Q = m.steady(setp=(tc0, ft.SET_TC), laser_W=Pm, laser_vec=m.lvec, T0=T, sensor_plate="tc_plate")
        row = laser_row(m, T, Q, Pm, tc0)
        out["rows"].append(row)
        print(f"  {bed} pz {pz:g} x{scale:g} steady {Pm:6.1f} W: Q {row['Q_plate']:.1f} + {row['Q_block']:.1f}, top center "
              f"{row['sub_top']}, {('blanks mean ' + str(row['blanks_mean'])) if bed == 't3' else ('area max ' + str(row['area_max']))}, "
              f"TC {row['tc_plate']}, block TC {row['tc_block']} ({time.time() - t0:.0f} s)", flush=True)
    if lever:
        T = T0
        for Pm in (powers or SWEEP_W[bed]):
            T, Q = m.steady(setp=(tc0, ft.SET_TC - 20.0), fixed=dict(plate=0.0), laser_W=Pm, laser_vec=m.lvec, T0=T)
            row = laser_row(m, T, Q, Pm, tc0)
            out["lever_rows"].append(row)
        print(f"  {bed} lever (block 180 °C, plate heater off): " + ", ".join(
            f"{r_['P_abs_W']:g} W {r_['blanks_mean'] if bed == 't3' else r_['sub_top']}" for r_ in out["lever_rows"]), flush=True)
    out["seconds"], out["peak_rss_MB"] = round(time.time() - t0, 1), rss_mb()
    return out


def d40_laser(A, E, t_on, period, n_layers):
    """Mean absorbed W over [ta, tb]: each layer delivers E J in its first t_on s (the five coupons together)."""
    p_on = A * E / t_on

    def f(ta, tb):
        e = 0.0
        for k in range(max(int(ta // period) - 1, 0), min(int(tb // period), n_layers - 1) + 1):
            lo, hi = max(ta, k * period), min(tb, k * period + t_on)
            if hi > lo:
                e += p_on * (hi - lo)
        return e / (tb - ta)
    return f


def schedule(bed, laser_W=255.0, mode="set"):
    """Energy a layer (J delivered), laser-on time and period with no dwell for a laser class.
    set: the process set (255 W, 1.25 m/s, 0.10 mm hatch; a 200 W laser: 200 W, 1.25 m/s, 0.08 mm hatch, so 1.25 x the
    hatch length at 200/255 of the power). full: the class's full power at 1.25 m/s with the spot and hatch enlarged
    in proportion (the same J/mm3), so the same energy a layer in 255/P of the laser-on time."""
    E, t_on, over = (ft.E3_LAYER, ft.T3_ON, T3_OVERHEAD) if bed == "t3" else (ft.E_LAYER, ft.T_ON, D40_OVERHEAD)
    if laser_W < 255.0:
        E, t_on = E * laser_W / 255.0 * 1.25, t_on * 1.25
    elif mode == "full":
        t_on = t_on * 255.0 / laser_W
    return dict(E=E, t_on=t_on, period=t_on + over, overhead=over)


def laser_transient_case(bed="d40", scale=1.3, runs=(), layers=None, dt=None):
    """Layer transients from the 200 °C state under PI: each run is (tag, A, laser_W, mode, period or None).
    period None: no dwell. Reports the plate's cycle means, the rise at the end and the time to +10 K."""
    t0 = time.time()
    m = laser_model(bed, scale, 0.0)
    T0, Q0 = m.steady()
    tc0 = m.at(T0, "tc_plate")
    qmax = dict(ft.BED_SPEC[bed]["q_max"])
    ctrl = ft.controllers(m, tc0, ft.SET_TC, qmax)
    dt = dt or (1.0 if bed == "t3" else 0.5)
    out = dict(bed=bed, mesh_scale=scale, nodes=int(m.N), tc_plate0=r2(tc0), dt_s=dt, runs={})
    ref = "blanks_mean" if bed == "t3" else "sub_top"
    for tag, A, laser_W, mode, period in runs:
        sc = schedule(bed, laser_W, mode)
        per = period or sc["period"]
        nl = layers or (24 if bed == "t3" else 110)
        t1 = time.time()
        if bed == "t3":
            las = ft.bars_laser(A, per, nl, E=sc["E"], t_on=sc["t_on"])
        else:
            las = d40_laser(A, sc["E"], sc["t_on"], per, nl)
        t_end = nl * per
        times = np.arange(0.0, t_end + 1e-9, dt)
        rec, _ = m.transient(T0, times, ctrl, Qmax=qmax, laser=las, probes=m._pr, I0=ft.i0_for(ctrl, Q0))
        t = rec["t"]
        lay = np.minimum((t - 1e-9) // per, nl - 1)
        cyc = [float(rec[ref][lay == k].mean()) for k in range(nl)]
        cyc_tc = [float(rec["tc_plate"][lay == k].mean()) for k in range(nl)]
        last = t > t_end - 2 * per
        over10 = np.array(cyc) >= ft.SET_SUB + 10.0
        res = dict(A=A, laser_W=laser_W, mode=mode, E_abs_J=r2(A * sc["E"], 1), t_on_s=r2(sc["t_on"], 3), period_s=r2(per, 3),
                   duty=r2(sc["t_on"] / per, 3), P_abs_mean_W=r2(A * sc["E"] / per, 2), layers=nl, t_end_s=r2(t_end, 1),
                   ref=ref, cycle_mean_last=r2(cyc[-1]), rise_last_K=r2(cyc[-1] - ft.SET_SUB),
                   cycle_mean_tc_last=r2(cyc_tc[-1]), last2_min=r2(rec[ref][last].min()), last2_max=r2(rec[ref][last].max()),
                   swing_last2_K=r2(np.ptp(rec[ref][last])), sub_top_max=r2(rec["sub_top"].max()),
                   plate_mean_last=r2(rec["plate_mean"][-1]), tc_block_max=r2(rec["tc_block"].max()),
                   Q_block_min=r2(rec["Q_block"].min()), layer_at_plus10K=(int(np.argmax(over10)) + 1) if over10.any() else None,
                   t_plus10K_s=r2((int(np.argmax(over10)) + 1) * per, 1) if over10.any() else None,
                   n_factor=int(m.n_factor), runtime_s=round(time.time() - t1, 1),
                   cycle_mean=[round(c, 2) for c in cyc])
        k = max(int(round((2.0 if bed == "d40" else 4.0) / dt)), 1)
        res["trace"] = {q: [round(float(v), 2) for v in rec[q][::k]] for q in ("t", ref, "tc_plate", "tc_block")}
        out["runs"][tag] = res
        print(f"  {bed} x{scale:g} transient {tag}: {res['P_abs_mean_W']} W mean absorbed, period {res['period_s']} s, {nl} layers: "
              f"{ref} cycle mean {res['cycle_mean_last']} (+{res['rise_last_K']} K), swing {res['swing_last2_K']} K, +10 K at layer "
              f"{res['layer_at_plus10K']} ({res['runtime_s']:.0f} s, {res['n_factor']} factorizations)", flush=True)
    out["seconds"], out["peak_rss_MB"] = round(time.time() - t0, 1), rss_mb()
    return out


# ------------------------------------------------------------------------------------------------
# The case table
# ------------------------------------------------------------------------------------------------
NODWELL = (("set_A0.3", 0.3, 255.0, "set", None), ("set_A0.6", 0.6, 255.0, "set", None))
CLASSES = (("full500_A0.3", 0.3, 500.0, "full", None), ("full500_A0.6", 0.6, 500.0, "full", None),
           ("full400_A0.45", 0.45, 400.0, "full", None), ("set_A0.45", 0.45, 255.0, "set", None),
           ("w200_A0.45", 0.45, 200.0, "set", None), ("full300_A0.45", 0.45, 300.0, "full", None))

CASES = {
    # set point (steady), mesh scale 1.0 as in thermal.json / thermal_t3.json
    "steady_d40": lambda: steady_case("d40"),
    "steady_t3": lambda: steady_case("t3"),
    "steady_d25": lambda: steady_case("d25"),
    "steady_ft1v": lambda: steady_case("d40", state="FT-1V"),
    "steady_ft0": lambda: steady_case("d40", state="FT-0", airs=(25.0, "fan")),
    # warm-up, mesh scale 1.3 as in the repo's transients
    "warmup_d40": lambda: warmup_case("d40"),
    "warmup_t3": lambda: warmup_case("t3"),
    "warmup_d25": lambda: warmup_case("d25"),
    # laser: steady sweeps and layer transients, mesh scale 1.3
    "laser_d40": lambda: laser_sweep_case("d40"),
    "laser_t3": lambda: laser_sweep_case("t3"),
    "laser_d40_pz-5": lambda: laser_sweep_case("d40", pz=-5.0),
    "lever_d40": lambda: laser_sweep_case("d40", lever=True, main=False),
    "lever_t3": lambda: laser_sweep_case("t3", lever=True, main=False),
    "lasertr_d40": lambda: laser_transient_case("d40", runs=NODWELL),
    "lasertr_t3": lambda: laser_transient_case("t3", runs=NODWELL),
    "lasertr_d40_classes": lambda: laser_transient_case("d40", runs=CLASSES),
    "lasertr_t3_classes": lambda: laser_transient_case("t3", runs=CLASSES),
    # convergence: the steady set point at three mesh levels (1.0 is in steady_*), gas on, fan
    "conv_steady_d40_1.3": lambda: steady_case("d40", scale=1.3, gases=(True,), airs=("fan",)),
    "conv_steady_d40_0.7": lambda: steady_case("d40", scale=0.7, gases=(True,), airs=("fan",)),
    "conv_steady_t3_1.3": lambda: steady_case("t3", scale=1.3, gases=(True,), airs=("fan",)),
    "conv_steady_t3_0.8": lambda: steady_case("t3", scale=0.8, gases=(True,), airs=("fan",)),
    "conv_steady_d25_1.3": lambda: steady_case("d25", scale=1.3, gases=(True,), airs=("fan",)),
    "conv_steady_d25_0.7": lambda: steady_case("d25", scale=0.7, gases=(True,), airs=("fan",)),
    # convergence: the warm-up at three mesh levels (1.3 is in warmup_*)
    "conv_warmup_d40_1.0": lambda: warmup_case("d40", scale=1.0, t_end=1200.0),
    "conv_warmup_d40_0.8": lambda: warmup_case("d40", scale=0.8, t_end=1200.0),
    "conv_warmup_t3_1.0": lambda: warmup_case("t3", scale=1.0, variants=["8x50"], t_end=1500.0),
    "conv_warmup_t3_0.85": lambda: warmup_case("t3", scale=0.85, variants=["8x50"], t_end=1500.0),
    "conv_warmup_d25_1.0": lambda: warmup_case("d25", scale=1.0, t_end=1200.0),
    "conv_warmup_d25_0.8": lambda: warmup_case("d25", scale=0.8, t_end=1200.0),
    # convergence: time step of the warm-up (the PI update is explicit) and a layer transient on a finer mesh
    "conv_warmup_d40_dt1": lambda: warmup_case("d40", scale=1.3, t_end=1200.0, dt=1.0),
    "conv_warmup_t3_dt1": lambda: warmup_case("t3", scale=1.3, variants=["8x50"], t_end=1500.0, dt=1.0),
    "conv_lasertr_d40_1.0": lambda: laser_transient_case("d40", scale=1.0, runs=NODWELL[1:]),
    "conv_lasertr_t3_1.0": lambda: laser_transient_case("t3", scale=1.0, runs=NODWELL[1:]),
    "conv_laser_d40_1.0": lambda: laser_sweep_case("d40", scale=1.0, powers=(14.0, 34.6, 69.3)),
    "conv_laser_t3_1.0": lambda: laser_sweep_case("t3", scale=1.0, powers=(46.0, 62.6, 125.2)),
    # convergence of the extra cases (2026-12-11, late): the cooler-block sweeps on the powers that bracket +10 K, the Ø25
    # set point one level finer, and the Ø25 warm-up at half the time step
    "conv_lever_d40_0.8": lambda: laser_sweep_case("d40", scale=0.8, lever=True, main=False, powers=(20.0, 27.5)),
    "conv_lever_t3_0.8": lambda: laser_sweep_case("t3", scale=0.8, lever=True, main=False, powers=(75.0, 90.0)),
    "conv_steady_d25_0.8": lambda: steady_case("d25", scale=0.8, gases=(True,), airs=("fan",)),
    "conv_warmup_d25_dt1": lambda: warmup_case("d25", scale=1.3, t_end=1200.0, dt=1.0),
    # cross-check of the two CAD models (run with CFG_THERMAL_MODEL=959dc7f6): the set point at mesh scale 1.0
    "xcheck_d40": lambda: steady_case("d40", gases=(True,), airs=("fan",)),
    "xcheck_t3": lambda: steady_case("t3", gases=(True, False), airs=("fan",)),
    "xcheck_d25": lambda: steady_case("d25", gases=(True,), airs=("fan",)),
}
GROUPS = {
    "stage1": ["steady_d40", "steady_t3", "laser_d40", "laser_t3", "warmup_d40", "warmup_t3", "steady_d25", "warmup_d25"],
    "stage2": ["steady_ft1v", "steady_ft0", "lasertr_d40", "lasertr_t3", "lever_t3", "lever_d40", "laser_d40_pz-5",
               "lasertr_d40_classes", "lasertr_t3_classes"],
    "conv": ["conv_steady_d40_1.3", "conv_steady_d40_0.7", "conv_steady_t3_1.3", "conv_steady_t3_0.8", "conv_steady_d25_1.3",
             "conv_steady_d25_0.7", "conv_warmup_d40_1.0", "conv_warmup_t3_1.0", "conv_warmup_d25_1.0", "conv_warmup_d40_0.8",
             "conv_warmup_t3_0.85", "conv_warmup_d25_0.8", "conv_warmup_d40_dt1", "conv_warmup_t3_dt1", "conv_lasertr_d40_1.0",
             "conv_lasertr_t3_1.0", "conv_laser_d40_1.0", "conv_laser_t3_1.0"],
    "xcheck": ["xcheck_d40", "xcheck_t3", "xcheck_d25"],
}
GROUPS["all"] = GROUPS["stage1"] + GROUPS["stage2"] + GROUPS["conv"]


def main():
    args = sys.argv[1:]
    if not args or args[0] == "list":
        print("\n".join(CASES))
        return
    assert args[0] == "run", args
    force = "--force" in args
    until = None
    names = []
    it = iter(args[1:])
    for a in it:
        if a == "--force":
            continue
        if a == "--until":               # HH:MM UTC today: no case starts after it
            until = next(it)
            continue
        names += GROUPS.get(a, [a])
    for name in names:
        if until and time.strftime("%H:%M", time.gmtime()) >= until:
            print(f"past {until} UTC: not starting {name}", flush=True)
            continue
        if not force and name in load():
            print(f"{name}: already in {CASES_JSON.name}, skipped", flush=True)
            continue
        print(f"== {name} ({time.strftime('%H:%M:%S', time.gmtime())} UTC, model {MODEL})", flush=True)
        t0 = time.time()
        try:
            res = CASES[name]()
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            store(name + "__error", dict(error=repr(e), utc=time.strftime("%H:%M:%S", time.gmtime())))
            continue
        res["seconds"] = round(time.time() - t0, 1)
        res["utc"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime())
        res["model"] = MODEL
        store(name, res)
        print(f"== {name} done in {res['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
