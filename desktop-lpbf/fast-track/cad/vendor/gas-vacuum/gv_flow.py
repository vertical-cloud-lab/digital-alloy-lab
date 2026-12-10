"""Pressure drops along FT-1's gas lines as drawn, at 86 L/min (#351, extension 6).

fast_track.py's gas_line() estimated FT-1T3's feed and exhaust from assumed lengths and bores (a 3/4 in. main, 1.5 m
to the HEPA). This applies the same terms (Crane's and Idelchik's K, Haaland's friction factor, argon at fast_track's
RHO_AR and MU_AR, the CB75's 0.1 psi and assumed Cv 5, the HEPA element's estimate, the collector's opening and baffle)
to what gv_model.py draws: each tube's length, its bends' angles and its bore (OD less two walls), each fitting's bore
from the makers' tables (gv_parts.py), and the topology: the collector's two 3/8 in. stubs, SS-810-6-6 unions, two
1/2 in. lines of different lengths out the right and back walls, a 3/4 in. union tee outside, the CB75 straight into
the HEPA. The split between the two lines is solved so both drop the same to the tee. On the feed side, it follows the
panel as drawn: the RMC-104, tee 1, G-01, tee 2, tee 3, the feed line, the bulkhead and the nozzle's socket. Then
FT-0's and FT-1V's single exhaust line (MK-11b's port to the tee) and the same train, at the 78595A5's top flow.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_flow.py      # -> FLOW.md
"""
from __future__ import annotations

import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[1]
sys.path[:0] = [str(HERE), str(CAD), str(CAD.parent)]
import fast_track as FT  # noqa: E402

RHO, MU = FT.RHO_AR, FT.MU_AR
K90 = 0.4                     # a 90 deg tube bend (fast_track: Crane TP-410, r/d 2; ours are r/d 3-4, a little less)
ID = {s: s * 25.4 - 2 * 0.889 for s in (0.25, 0.375, 0.5)}       # 0.035 in. wall
ID[0.75] = 0.75 * 25.4 - 2 * 1.651                                 # the tee's 3/4 in. x 0.065 stub
EXH_DRAWN = "as drawn, CB75 check valve"                            # fast_track's variant with the same CB75 and HEPA
NIPPLE_BORE = 11.0            # 3/4 x 1/2 MNPT hex reducing nipple, brass: bore not published (estimate)
CB75_BORE = 19.0              # gv_parts.cb75(): the body's Ø19 flow bore (estimate)


def _q(Q, d):
    v = Q / (math.pi / 4 * (d / 1000) ** 2)
    return 0.5 * RHO * v * v, v


def bend_k(theta):
    """K of a bend of theta degrees: Crane's 90 deg K times Idelchik's angle factor A1 (diagram 6-1)."""
    a = 0.9 * math.sin(math.radians(theta)) if theta <= 70 else (1.0 if theta <= 100 else 0.7 + 0.35 * theta / 90)
    return K90 * a


class Path:
    def __init__(self, Q):
        self.Q, self.rows = Q, []

    def add(self, name, dp, basis):
        self.rows.append((name, dp, basis))

    def total(self):
        return sum(r[1] for r in self.rows)

    def tube(self, label, r):
        d = r.od - 2 * r.wall
        qd, v = _q(self.Q, d)
        re = RHO * v * d / 1000 / MU
        f = FT._fd(re)
        self.add(f"{label}, friction", f * r.length / d * qd,
                 f"{r.length:.0f} mm of Ø{d:.2f}, {v:.1f} m/s, Re {re:,.0f}, f {f:.3f}")
        if r.angles:
            k = sum(bend_k(a) for a in r.angles)
            self.add(f"{label}, {len(r.angles)} bend{'s' if len(r.angles) > 1 else ''}", k * qd,
                     ", ".join(f"{a:.0f}" for a in r.angles) + f" deg: K {k:.2f}")

    def fitting(self, label, d_in, bore, length, d_out):
        """A fitting of flow bore 'bore' between bores d_in and d_out: contraction (Idelchik 3-7), friction, Borda."""
        qd, v = _q(self.Q, bore)
        k = 0.5 * (1 - (bore / d_in) ** 2) ** 0.75 if bore < d_in else 0.0
        k += (1 - (bore / d_out) ** 2) ** 2 if bore < d_out else 0.0
        re = RHO * v * bore / 1000 / MU
        f = FT._fd(re)
        self.add(label, (k + f * length / bore) * qd, f"Ø{bore:.1f} bore, {length:.0f} mm, {v:.1f} m/s: K {k:.2f} in "
                 f"and out, f {f:.3f}")

    def k(self, label, K, d, basis):
        qd, v = _q(self.Q, d)
        self.add(label, K * qd, f"K {K:g} on Ø{d:.1f}, {v:.1f} m/s: {basis}")


def routes(state="FT-1", gps=False):
    import ft_model as M
    import gv_model as GV
    M.build(state)
    R = {nm: r for lay in GV.LAST for nm, r in lay.routes}
    return (R, {nm: g for lay in GV.LAST for nm, g in lay.gps}) if gps else R


def exhaust_line(R, side, Q):
    """The collector's rear manifold to the 3/4 in. tee, one line (side 'right': bulkhead 1, 'left': bulkhead 2)."""
    P = Path(Q)
    e = FT.EXH
    a_m = e["man"][0] * e["man"][1]
    d_m = math.sqrt(4 * a_m / math.pi)
    P.k("rear manifold", 1.0, d_m, f"{e['man'][0]:g} x {e['man'][1]:g} mm, one outlet velocity head (fast_track)")
    d3 = ID[0.375]
    P.fitting("into the 3/8 in. stub", d_m, d3, 0.0, d3)
    P.tube("3/8 in. stub", R[f"Exhaust collector's {side} port stub, 3/8 in. x 0.035 304, bonded in MK-27c"])
    P.fitting("SS-810-6-6 reducing union", d3, 7.1, 48.5, ID[0.5])
    n, b = ("1", "Exhaust line, right: 1/2 in. x 0.035 304 to bulkhead 1") if side == "right" else \
        ("2", "Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2")
    P.tube("1/2 in. line inside", R[b])
    P.fitting(f"bulkhead {n}, Brennan N2700-LN-08-08", ID[0.5], 10.4, 70.9, ID[0.5])
    out = [k for k in R if k.startswith(f"Exhaust line {n} outside")][0]
    P.tube("1/2 in. line outside", R[out])
    P.fitting("tee reducer N2406-08-12, into the tee", ID[0.5], 10.4, 53.8, 15.8)
    return P


def downstream(R, q_lpm, ft_rows, check=None, big_hepa=False, merge=True):
    """From the tee to the room: the tee, its stub, N2404-12-12, the check valve (cv, crack_mbar; default the CB75),
    the hex nipple and the HEPA (big_hepa: a housing with 3/4 NPT ports on the valve, no nipple). Returns (path, the
    index from which the check valve's tap sees the rest)."""
    Q = q_lpm / 60000.0
    P = Path(Q)
    if merge:
        P.k("tee: the lines meet head-on and turn down", 1.0, 15.8, "fast_track's estimate (Idelchik 7-4)")
    else:
        P.k("tee: one line, run into the branch", 1.5, 15.8, "Crane: 60 fT through a branch")
    P.tube("3/4 in. stub", R["Exhaust tee's 3/4 in. x 0.065 304 stub to the male connector"])
    P.fitting("male connector N2404-12-12", ID[0.75], 15.8, 51.7, CB75_BORE)
    tap = len(P.rows)
    cv, crack = check or FT.CB75
    nm = "CB75" if check is None else "check valve"
    P.add(f"{nm}, cracking", crack * 100, f"{crack:g} mbar" + (" (0.1 psi, GoVets)" if check is None else ""))
    slpm = q_lpm * FT.t3_std_factor()
    P.add(f"{nm}, flow", FT._cv_drop(cv, (FT.P_PROVO_KPA + 1.0) / 100, slpm) * 1e5,
          f"Cv {cv:g} assumed, {slpm:.0f} std L/min (fast_track)")
    if big_hepa:
        P.k("into the HEPA housing", 1.0, CB75_BORE, "expansion (Idelchik 4-1)")
    else:
        P.fitting("hex nipple, 3/4 x 1/2 MNPT", CB75_BORE, NIPPLE_BORE, 42.0, 1e9)
    hepa = next(r for r in ft_rows if r["element"].startswith("HEPA element"))
    P.add("HEPA element, clean", hepa["dp_Pa"], "fast_track's estimate (H13 media, not published: measure it)")
    P.k("HEPA outlet into the room", 1.5, FT.EXH_BIG["hepa_port_d"] if big_hepa else FT.EXH["hepa_port_d"],
        "contraction 0.5 + exit 1.0 (Idelchik 4-1)")
    return P, tap


def solve_split(R, Q):
    """Q1 (right) such that both lines drop the same to the tee (bisection)."""
    lo, hi = 0.05, 0.95
    for _ in range(60):
        x = (lo + hi) / 2
        g = exhaust_line(R, "right", x * Q).total() - exhaust_line(R, "left", (1 - x) * Q).total()
        lo, hi = (lo, x) if g > 0 else (x, hi)
    x = (lo + hi) / 2
    return x, exhaust_line(R, "right", x * Q), exhaust_line(R, "left", (1 - x) * Q)


def feed(R, q_lpm, p_box_mbar):
    """The panel as drawn, the RMC-104's outlet to the nozzle's plenum, at q_lpm: G-01 sits after the meter."""
    Q = q_lpm / 60000.0
    P = Path(Q)
    d3 = ID[0.375]
    P.fitting("SS-600-1-8 at the RMC-104's outlet", 12.0, 7.1, 46.2, d3)
    P.tube("tube, flowmeter to tee 1", R["Gas panel: 3/8 in. 304 tube, flowmeter to tee 1"])
    P.k("tee 1, through the run", 0.5, 7.1, "Crane 20 fT")
    P.tube("tube, tee 1 to G-01", R["Gas panel: 3/8 in. 304 tube, tee 1 to G-01"])
    i_g01 = len(P.rows)
    P.tube("tube, G-01 to tee 2", R["Gas panel: 3/8 in. 304 tube, G-01 to tee 2"])
    P.k("tee 2, through the run", 0.5, 7.1, "Crane 20 fT")
    P.tube("tube, tee 2 to tee 3", R["Gas panel: 3/8 in. 304 tube, tee 2 to tee 3"])
    P.k("tee 3, through the run", 0.5, 7.1, "Crane 20 fT")
    P.tube("feed line, panel to the box", R["Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall"])
    P.fitting("bulkhead, Brennan N2700-LN-06-06", d3, 7.1, 64.0, d3)
    P.tube("feed tube in the box", R["Argon feed tube to the nozzle, 3/8 in. x 0.035 304, bonded in MK-27a's socket"])
    P.k("into the nozzle's plenum", 1.0, d3, "exit into a large volume (Idelchik 4-1)")
    # G-01 last: it sees the pressure of everything after it (Cv drop at the local absolute pressure)
    after = sum(r[1] for r in P.rows[i_g01:])
    p1 = (FT.P_PROVO_KPA * 10 + p_box_mbar + after / 100) / 1000
    dp = FT._cv_drop(FT.SOLENOID_CV, p1, q_lpm * FT.t3_std_factor()) * 1e5
    P.rows.insert(i_g01, ("G-01 (8077K237), drawn after the meter", dp,
                          f"Cv {FT.SOLENOID_CV:g} at {p1:.3f} bar a (fast_track's _cv_drop)"))
    return P


def single_lines(q_lpm):
    """FT-0 (Ø40 bed) and FT-1V at q_lpm: one line from MK-11b's port to the tee (its other port capped or plugged),
    then the same train. MK-11b's own drop isn't in fast_track (its EXH is MK-27c's), so these start at its port."""
    out = {}
    Q = q_lpm / 60000.0
    d3, d5 = ID[0.375], ID[0.5]
    ft_rows = FT.exhaust_budget(FT.EXH_VARIANTS[EXH_DRAWN], q_lpm)
    for st in ("FT-0", "FT-1V"):
        R, gps = routes(st, gps=True)
        P = Path(Q)
        if st == "FT-0":
            P.tube("3/8 in. tube from MK-11b's back", R["Exhaust hose to the HEPA: 3/8 in. x 0.035 304 tube from MK-11b's "
                                                     "back to the union"])
            P.fitting("SS-810-6-6 reducing union", d3, 7.1, 48.5, d5)
            P.tube("1/2 in. line inside", R["Exhaust line: 1/2 in. x 0.035 304 to bulkhead 1"])
            P.fitting("bulkhead 1, Brennan N2700-LN-08-08", d5, 10.4, 70.9, d5)
            P.tube("1/2 in. line outside", R["Exhaust line 1 outside: 1/2 in. x 0.035 304, bulkhead 1 to the tee"])
        else:
            P.tube("3/8 in. tube from MK-11b's end boss", R["Exhaust hose to the HEPA: 3/8 in. x 0.035 304 from MK-11b's "
                                                          "end boss to the union, FT-1V"])
            P.fitting("union inside the cube, SS-600-6", d3, 7.1, 45.0, d3)
            fb = gps["FT-1V exhaust feedthrough, KF25 blank with a 3/8 in. tube welded through (class)"]
            L = float(sum((a - b) ** 2 for a, b in zip(fb.ports["air"].p, fb.ports["vac"].p)) ** 0.5)
            qd, v = _q(Q, d3)
            f = FT._fd(RHO * v * d3 / 1000 / MU)
            P.add("the feedthrough's 3/8 in. tube, friction", f * L / d3 * qd, f"{L:.0f} mm of Ø{d3:.2f}, {v:.1f} m/s")
            P.fitting("SS-810-6-6 on the feedthrough", d3, 7.1, 48.5, d5)
            P.tube("1/2 in. line outside", R["Exhaust line outside: 1/2 in. x 0.035 304, the cube's exhaust feedthrough to "
                                            "the tee (FT-1V)"])
        P.fitting("tee reducer N2406-08-12, into the tee", d5, 10.4, 53.8, 15.8)
        down, tap = downstream(R, q_lpm, ft_rows, merge=False)
        box = (P.total() + down.total()) / 100
        out[st] = dict(rows=P.rows + down.rows, box=box, tap=sum(r[1] for r in down.rows[tap:]) / 100,
                       loaded=box + next(r[1] for r in down.rows if r[0].startswith("HEPA element")) / 100
                       * (FT.HEPA_LOADED - 1))
    return out


def table(rows):
    L = ["| Element | Pa | Basis |", "|---|---:|---|"]
    L += [f"| {n} | {dp:.0f} | {b} |" for n, dp, b in rows]
    return L


def main():
    R = routes()
    q = FT.T3_LPM
    Q = q / 60000.0
    ft_rows = FT.exhaust_budget(FT.EXH_VARIANTS[EXH_DRAWN], q)
    ft_total = sum(r["dp_Pa"] for r in ft_rows) / 100
    up = Path(Q)
    for r in ft_rows[:2]:                                     # the collector's opening and baffle, as fast_track
        up.add(r["element"], r["dp_Pa"], r["basis"])
    x, p1, p2 = solve_split(R, Q)
    down, tap = downstream(R, q, ft_rows)
    line = p1.total()
    box = (up.total() + line + down.total()) / 100
    crack = FT.CB75[1]
    hepa = next(r[1] for r in down.rows if r[0].startswith("HEPA element")) / 100
    flow_only = box - crack
    dwell = crack + flow_only * (FT.T3_DWELL_LPM / q) ** 2
    loaded = box + hepa * (FT.HEPA_LOADED - 1)
    tap_p = sum(r[1] for r in down.rows[tap:]) / 100
    tap_dwell = crack + (tap_p - crack) * (FT.T3_DWELL_LPM / q) ** 2
    var = []
    low = FT.EXH_VARIANTS["bigger bores, low-crack check valve"]["check"]
    for name, chk, big in (("as drawn: CB75, 1/2 NPSC HEPA on a hex nipple", None, False),
                           ("a low-crack check valve (0.03 psi, Cv 10: fast_track's, not chosen)", low, False),
                           ("and a HEPA housing with 3/4 NPT ports on the valve", low, True)):
        d2, t2 = downstream(R, q, ft_rows, chk, big)
        b2 = (up.total() + line + d2.total()) / 100
        c2 = (chk or FT.CB75)[1]
        l2 = b2 + hepa * (FT.HEPA_LOADED - 1)
        var.append((name, b2, l2, c2 + (b2 - c2) * (FT.T3_DWELL_LPM / q) ** 2, l2 + FT.RELIEF_MARGIN_MBAR,
                    sum(r[1] for r in d2.rows[t2:]) / 100))
    fd = feed(R, q, box)
    g01 = next(r[1] for r in fd.rows if r[0].startswith("G-01")) / 100
    meter_out = fd.total() / 100 + box
    corr = math.sqrt((FT.P_PROVO_KPA * 10 + meter_out) / (FT.P_PROVO_KPA * 10 + box + (fd.total() / 100 - g01)))
    q1 = round(FT.FLOWREG_SCFH * FT.SCFH_LPM / FT.t3_std_factor())
    sl = single_lines(q1)
    md = ["# FT-1's gas lines as drawn: pressure drops at 86 L/min (#351)", "",
          "Generated by `gv_flow.py`: fast_track.py's `gas_line()` terms on gv_model.py's FT-1 (T3 bed) routes and "
          "fittings. Every K and the HEPA element are estimates; the lengths, bends and bores are the model's.", "",
          "## Summary", "",
          f"- **The two exhaust lines split {100 * x:.0f}/{100 * (1 - x):.0f}** (right wall / back wall: "
          f"{x * q:.1f} and {(1 - x) * q:.1f} L/min), against the CFD's 50/50. Each drops {line / 100:.1f} mbar from "
          "the rear manifold to the tee; the SS-810-6-6's Ø7.1 bore and the 3/8 in. stub's Ø7.75 are most of it.",
          f"- **The box sits at +{box:.1f} mbar while lasing** with a clean HEPA (fast_track's estimate for the drawn "
          f"bores: +{ft_total:.1f}), +{loaded:.1f} with a loaded one, and +{dwell:.1f} in dwells. A relief set "
          f"{FT.RELIEF_MARGIN_MBAR:g} mbar over the loaded figure opens at +{loaded + FT.RELIEF_MARGIN_MBAR:.1f}, "
          + (f"under E6's +{FT.RELIEF_MAX_MBAR:.0f} mbar and the door's +{FT.DOOR_LIFT_MBAR:.0f}."
             if loaded + FT.RELIEF_MARGIN_MBAR < FT.RELIEF_MAX_MBAR else
             f"over E6's +{FT.RELIEF_MAX_MBAR:.0f} mbar and the door's +{FT.DOOR_LIFT_MBAR:.0f}: no room for the "
             f"relief. A low-crack check valve brings the box to +{var[1][1]:.1f} (relief from +{var[1][4]:.1f}), and "
             f"a HEPA housing with 3/4 NPT ports on it to +{var[2][1]:.1f}; the HEPA element's drop is still the "
             "estimate, so measure it first (fast_track)."),
          f"- **The CB75's tap (G-04 to the AO 3000) sits at +{tap_p:.1f} mbar while lasing and +{tap_dwell:.1f} in "
          f"dwells**, against the analyzer's 0.1-1.5 psig (6.9-103 mbar) at 0.5-1 L/min: the CB75's 0.1 psi crack "
          "is the floor, so the sample flow is marginal in dwells and the PMP-24 (G8) may be needed. The tap's side "
          "(inlet or outlet of the poppet) is not published: measure on arrival.",
          f"- **G-01 is drawn after the RMC-104** and drops {g01:.0f} mbar there at 86 L/min, so the meter's outlet "
          f"sits at +{meter_out:.0f} mbar, which moves its reading about {100 * (corr - 1):.0f}% (the square root of "
          "the pressure ratio). fast_track's `gas_line()` puts G-01 between the regulator and the meter, where it "
          f"drops {FT.gas_line()['solenoid']['upstream_drop_psi']:g} psi of the "
          "regulator's 30: re-plumb the panel that way (and add G1b's needle valve on the main, which the panel "
          "doesn't draw yet; the 7833K76 is the G-02 bypass's).",
          f"- **FT-0 and FT-1V, at the 78595A5's top ({q1} L/min), sit at about +{sl['FT-0']['box']:.1f} and "
          f"+{sl['FT-1V']['box']:.1f} mbar** from MK-11b's port (+{sl['FT-0']['loaded']:.1f} and "
          f"+{sl['FT-1V']['loaded']:.1f} with a loaded HEPA): FT-0's box keeps room for a relief under "
          f"+{FT.RELIEF_MAX_MBAR:.0f}. The CB75's crack is half of it.", "",
          "## What brings the box down", "",
          "The box's pressure over the room (mbar), with the lines as drawn; a relief opens "
          f"{FT.RELIEF_MARGIN_MBAR:g} over the loaded figure and has to stay under +{FT.RELIEF_MAX_MBAR:.0f}:", "",
          "| Exhaust | Lasing | Loaded HEPA | Dwell | Relief from | Tap, lasing |", "|---|---:|---:|---:|---:|---:|"] + \
        [f"| {n} | {a:.1f} | {b:.1f} | {c:.1f} | {d:.1f} | {e:.1f} |" for n, a, b, c, d, e in var] + [
          "", f"## Exhaust, line by line ({x * q:.1f} and {(1 - x) * q:.1f} L/min)", "",
          f"Right wall (line 1), {p1.total() / 100:.2f} mbar:", ""] + table(p1.rows) + [
          "", f"Back wall (line 2), {p2.total() / 100:.2f} mbar:", ""] + table(p2.rows) + [
          "", f"## The collector's opening and baffle, and the tee to the room ({q:.0f} L/min)", ""] + \
        table(up.rows + down.rows) + [
          "", "## The feed, the RMC-104's outlet to the nozzle's plenum (86 L/min)", "",
          f"{fd.total() / 100:.0f} mbar in all, at the box's +{box:.1f}:", ""] + table(fd.rows) + [""]
    md += [f"## FT-0 and FT-1V at {q1} L/min (the 78595A5's top, {FT.FLOWREG_SCFH:.0f} SCFH of argon)", "",
           "One line from MK-11b's port (its own drop not included: fast_track has MK-27c's only), the tee's other "
           "port capped or plugged, then the same CB75 and HEPA:", "",
           "| State | Box over the room, from MK-11b's port (mbar) | Loaded HEPA | CB75's tap |", "|---|---:|---:|---:|"]
    md += [f"| {st} | +{v['box']:.1f} | +{v['loaded']:.1f} | +{v['tap']:.1f} |" for st, v in sl.items()]
    for st, v in sl.items():
        md += ["", f"{st}:", ""] + table(v["rows"])
    md.append("")
    (HERE / "FLOW.md").write_text("\n".join(md))
    print({st: round(v["box"], 1) for st, v in sl.items()}, "at", q1, "L/min")
    print(f"split {x:.3f}; box {box:.1f} mbar (fast_track {ft_total:.1f}); loaded {loaded:.1f}; dwell {dwell:.1f}; "
          f"tap {tap_p:.1f}/{tap_dwell:.1f}; G-01 {g01:.0f} mbar, meter out +{meter_out:.0f}")


if __name__ == "__main__":
    main()
