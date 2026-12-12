"""Laser options for the Pareto study (issue #392): a config.Laser preset for each, and what ftctl needs to drive it.

`python -m ftctl lasers` prints the table; `python -m ftctl simulate --laser ylr-300-ac ...` runs a simulated build with
a preset. Power and interface facts come from desktop-lpbf/sourcing/2026-12-11-120v-lasers.md and the makers' public
data sheets named there; anything a data sheet doesn't give is marked "confirm on arrival". Hours are estimates.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Dict, List

from .config import Laser

# id: preset fields + what the software needs. calibration is linear from the floor to full power until measured.
OPTIONS: Dict[str, dict] = {
    "ylr-400-sm-eos": dict(
        preset=dict(),                                   # config.Laser's default (the unit bought before 2026-12-11)
        name="IPG YLR-400-SM-EOS, used (208/240 V)", supply="200-240 VAC (label: 10 A)",
        backend="ftctl.hw.ipg.IpgYlr (exists)", power_path="RTC ANALOG OUT -> analog input; LASERON -> modulation",
        interlock="2 loops (24-pin YLR guide); the EOS unit shows INTERLOCK, MODULATION INPUT and RESET connectors",
        work_h=(2, 4, 8), work="arrival checks: port, baud, command set (its connectors differ from the guide)"),
    "ylr-300-ac": dict(
        preset=dict(model="IPG YLR-300-AC (120 V)", p_max_W=300.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 30.0), (100.0, 300.0))),
        name="IPG YLR-300-AC, new or used (100-240 V)", supply="100-240 VAC single-phase (IPG data sheet 2/26)",
        backend="ftctl.hw.ylr_ac.IpgYlrAc (this run): RS-232 57,600 8N1 or TCP 10001; simulated unit YlrAcSim",
        power_path="analog (as drawn) or serial setpoint (SDC); LASERON -> modulation in both",
        interlock="hardware interlock; 2 loops assumed as the YLR guide (confirm)",
        work_h=(2, 4, 8), work="arrival checks: port or IP, key position for remote EMON, analog range, interlock "
                               "pinout, the STA bit for an open interlock"),
    "ylr-200-ac": dict(
        preset=dict(model="IPG YLR-200-AC (120 V)", p_max_W=200.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 20.0), (100.0, 200.0))),
        name="IPG YLR-200-AC, used", supply="100-240 VAC", backend="ftctl.hw.ylr_ac.IpgYlrAc (same series)",
        power_path="as the YLR-300-AC", interlock="as the YLR-300-AC", work_h=(2, 4, 8),
        work="as the YLR-300-AC; 200 W limits the scan speed (process run)"),
    "ylr-500-ac": dict(
        preset=dict(model="IPG YLR-500-AC (208/240 V)", p_max_W=500.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 50.0), (100.0, 500.0))),
        name="IPG YLR-500-AC, used", supply="200-240 VAC (IPG data sheet 2/26)",
        backend="ftctl.hw.ylr_ac.IpgYlrAc (same series)", power_path="as the YLR-300-AC",
        interlock="as the YLR-300-AC; HLC-8 output (no affixed collimator above 400 W)", work_h=(2, 4, 8),
        work="as the YLR-300-AC, plus a 208/240 V circuit and the HLC-8 collimator"),
    "ylm-ac": dict(
        preset=dict(model="IPG YLM-300-AC + 48 V supply", p_max_W=300.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 30.0), (100.0, 300.0))),
        name="IPG YLM-200/300/400-AC (48 V module)", supply="48 VDC from a bought supply",
        backend="none yet: its interface manual not read; probably the YLR command set (confirm)",
        power_path="analog or serial (confirm)", interlock="confirm on the data sheet",
        work_h=(8, 12, 20), work="a backend (or the YLR-AC one if the command set matches) and the 48 V supply's wiring"),
    "spi-qube-ac": dict(
        preset=dict(model="SPI redPOWER QUBE AC 300", p_max_W=300.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 30.0), (100.0, 300.0))),
        name="SPI redPOWER QUBE AC 300/500", supply="100-240 VAC (SPI data sheet: 5-12 A / 8-20 A)",
        backend="none yet: a new driver for SPI's serial protocol (its interface manual not read)",
        power_path="analog power input + gate (confirm)", interlock="confirm on the data sheet",
        work_h=(16, 28, 40), work="a new backend, its fake unit and tests; the STA-bit map for the supervisor"),
    "jpt-cw": dict(
        preset=dict(model="JPT CW-300 SM + 48 V supply", p_max_W=300.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 30.0), (100.0, 300.0)), analog_min_V=0.0),
        name="JPT CW-300/500 single-mode (48 V module)", supply="48 VDC from a bought supply",
        backend="analog only: 0-10 V power, TTL enable and gate, alarm output, all on the I/O node (no serial status)",
        power_path="scan card ANALOG OUT -> 0-10 V; LASERON -> gate; enable from an I/O output",
        interlock="1 loop typical: the second safety output must cut its 48 V supply (K5 + feedback, "
                  "interlock_bought.py)",
        work_h=(8, 16, 24), work="a small analog-laser backend on the I/O node (enable, alarm in), K5 contactor wiring"),
    "raycus-c": dict(
        preset=dict(model="Raycus RFL-C330-LM + 48 V supply", p_max_W=330.0, min_setpoint_pct=10.0,
                    calibration=((10.0, 33.0), (100.0, 330.0)), analog_min_V=0.0),
        name="Raycus RFL-C330 (48 V module, water-cooled)", supply="48 VDC from a bought supply, plus a chiller",
        backend="analog only, as JPT", power_path="as JPT", interlock="as JPT", work_h=(8, 16, 24),
        work="as JPT, plus the chiller's flow switch into the chain"),
}


def preset(option_id: str) -> Laser:
    """config.Laser for an option id (KeyError for unknown ids)."""
    return replace(Laser(), **OPTIONS[option_id]["preset"])


def table() -> List[dict]:
    rows = []
    for k, o in OPTIONS.items():
        L = preset(k)
        rows.append(dict(id=k, name=o["name"], p_max_W=L.p_max_W, supply=o["supply"], backend=o["backend"],
                         power_path=o["power_path"], interlock=o["interlock"], work_h=o["work_h"], work=o["work"]))
    return rows


def report() -> str:
    lines = ["Laser options and what ftctl needs for each (hours: estimate, low/expected/high)", ""]
    for r in table():
        lines.append(f"{r['id']:16s} {r['name']} ({r['p_max_W']:.0f} W; {r['supply']})")
        lines.append(f"{'':16s} backend: {r['backend']}")
        lines.append(f"{'':16s} power: {r['power_path']}; interlock: {r['interlock']}")
        lines.append(f"{'':16s} work: {r['work']} ({r['work_h'][0]}-{r['work_h'][2]} h, ~{r['work_h'][1]} h)")
    return "\n".join(lines)


HEADROOM_WARN_PCT = 95.0   # above this share of what the laser gives, warn: little room for aging or a meter's error


def power_check(meta: dict, laser: Laser) -> dict:
    """The scan program's highest power against what the laser gives: every parameter set's hatch and contour power
    must fit (config.Laser.setpoint_pct would clamp an over-range request to 100 % without saying so).

    What the laser gives is the lower of its rating and the top of its calibration table. Until the calorimetric
    check on arrival, the table is linear to the rating, so the two agree. A used laser measured at, say, 285 W at
    100 % then refuses a 297 W program instead of running it at 285 W. Above HEADROOM_WARN_PCT it passes with a
    warning (the process run's AlSi10Mg set needs 297 W, 99 % of a YLR-300-AC, with the optics as drawn)."""
    psets = (meta or {}).get("psets") or {}
    powers = {f"{k}.{f}": float(v[f]) for k, v in psets.items() for f in ("P_hatch", "P_contour") if f in v}
    cal_max = max(p for _, p in laser.calibration)
    limit = min(laser.p_max_W, cal_max)
    base = dict(p_max_W=laser.p_max_W, cal_max_W=cal_max, limit_W=limit)
    if not powers:
        return dict(known=False, ok=True, max_W=None, over=[], warn=None, **base)
    over = sorted(k for k, P in powers.items() if P > limit)
    mx = max(powers.values())
    use = round(100 * mx / limit, 1)
    warn = None
    if not over and use > HEADROOM_WARN_PCT:
        warn = (f"{mx:.0f} W is {use} % of the {limit:.0f} W the laser gives: under "
                f"{100 - HEADROOM_WARN_PCT:.0f} % headroom; measure the output at 100 % before the first build")
    return dict(known=True, ok=not over, max_W=mx, use_pct=use, over=over, warn=warn, **base)
