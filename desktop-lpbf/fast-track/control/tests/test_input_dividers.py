"""The Teensy's three 24 V inputs (HOME, OT, STAGES_ON) through their dividers, over the 24 V supply's whole range
(Dec 31 final check; the last run's loose end 5).

The Teensy 4.1's pins are 3.3 V only (3.6 V absolute). The first dividers were sized at 24.0 V alone: 22k / 3.3k for
the two switches (3.13 V) and 4.7k / 680R for STAGES_ON (3.03 V). The cabinet's 24 V supply (G1, Mean Well
SDR-240-24) has a 24-28 V adjustment, and at 28 V those give 3.65 V and 3.54 V. The values below keep every pin at
or under 3.3 V with the supply anywhere in that range and the resistors at the wrong ends of their 1 %, and still
give the pin a guaranteed high (0.7 x VDD) at the range's low end, with the switch's own drop taken off.

A 10k resistor in series with each pin is not part of the divider: it limits the current into the pin's protection
diode to a fraction of a mA when the Teensy has no power but the cabinet's 24 V is on (its USB lead out for a
firmware load, say), and through the supply's over-voltage trip (29-33 V), where no divider that still reads high
at 24 V can stay under 3.3 V.

This is arithmetic on the parts' values, not a measurement: the commissioning check (the switch levels and
STAGES_ON at the pin, README section 15.1) still stands.
"""
from __future__ import annotations

import csv
import pathlib

import pytest

CONTROL = pathlib.Path(__file__).resolve().parents[1]

SUPPLY_ADJ_V = (24.0, 28.0)     # G1, Mean Well SDR-240-24: the output's adjustment range (its data sheet)
SUPPLY_TOL = 0.01               # and its voltage tolerance, +-1 %
SUPPLY_OVP_V = 33.0             # the top of its over-voltage trip (29-33 V): a fault, not a setting
SWITCH_DROP_V = 2.0             # a PNP output's drop at most (the usual ceiling at full load; far less at 1 mA)
VDD = 3.3                       # the Teensy 4.1's regulator
VDD_TOL = 0.015
PIN_MAX_V = 3.3                 # what a pin should see at most in service (3.6 V is the absolute maximum)
PIN_ABS_MAX_V = VDD + 0.3
VIH = 0.7                       # of VDD: the level the i.MX RT1062 guarantees to read as high
VIL = 0.3                       # of VDD: ... as low
R_TOL = 0.01                    # 1 % metal film
R_SERIES = 10e3                 # in series with each pin

# name: (top resistor, bottom resistor, the source's own drop at most)
DIVIDERS = {
    "HOME": (24e3, 3.0e3, SWITCH_DROP_V),
    "OT": (24e3, 3.0e3, SWITCH_DROP_V),
    "STAGES_ON": (5.1e3, 620.0, 0.0),
}
OLD = {"HOME": (22e3, 3.3e3, SWITCH_DROP_V), "OT": (22e3, 3.3e3, SWITCH_DROP_V), "STAGES_ON": (4.7e3, 680.0, 0.0)}


def pin_v(v_in: float, r_top: float, r_bot: float) -> float:
    return v_in * r_bot / (r_top + r_bot)


def worst(r_top: float, r_bot: float, drop: float, tol: float = R_TOL) -> dict:
    """The pin's voltage at the corners: the supply at each end of its adjustment with its tolerance, the resistors
    at the ends of theirs, the source's drop between none and its most."""
    hi = pin_v(SUPPLY_ADJ_V[1] * (1 + SUPPLY_TOL), r_top * (1 - tol), r_bot * (1 + tol))
    lo = pin_v(SUPPLY_ADJ_V[0] * (1 - SUPPLY_TOL) - drop, r_top * (1 + tol), r_bot * (1 - tol))
    k_lo = r_bot * (1 - tol) / (r_top * (1 + tol) + r_bot * (1 - tol))
    return dict(nominal=pin_v(24.0, r_top, r_bot), highest=hi, lowest=lo,
                reads_high_down_to=VIH * VDD * (1 + VDD_TOL) / k_lo + drop,
                mA_at_24=24.0 / (r_top + r_bot) * 1e3, W_top_at_28=(28.0 * (1 + SUPPLY_TOL)) ** 2 * r_top
                / (r_top + r_bot) ** 2, r_thevenin=r_top * r_bot / (r_top + r_bot))


@pytest.mark.parametrize("name", sorted(DIVIDERS))
def test_the_pin_stays_at_or_under_3v3_over_the_supplys_whole_range_and_reads_high_at_its_low_end(name):
    w = worst(*DIVIDERS[name])
    assert w["highest"] <= PIN_MAX_V, w
    assert w["lowest"] >= VIH * VDD * (1 + VDD_TOL), w
    assert w["reads_high_down_to"] <= SUPPLY_ADJ_V[0] * (1 - SUPPLY_TOL), w
    assert w["W_top_at_28"] <= 0.5 * 0.25, w                       # a 1/4 W part at half its rating or less


@pytest.mark.parametrize("name", sorted(OLD))
def test_the_first_dividers_passed_3v3_with_the_supply_turned_up(name):
    """What this replaces: 3.54 V (STAGES_ON) and 3.65 V (the switches) at 28 V, before any tolerance."""
    r_top, r_bot, _ = OLD[name]
    assert pin_v(28.0, r_top, r_bot) > PIN_MAX_V
    assert worst(r_top, r_bot, 0.0, tol=0.05)["highest"] > PIN_ABS_MAX_V


def test_the_series_resistor_limits_the_pin_current_with_the_teensy_unpowered_and_at_the_supplys_trip():
    for name, (r_top, r_bot, _) in DIVIDERS.items():
        w = worst(r_top, r_bot, 0.0)
        # the Teensy without power: the pin's protection diode clamps near 0.6 V above a 0 V rail
        i_unpowered = (w["highest"] - 0.6) / (w["r_thevenin"] + R_SERIES)
        assert i_unpowered < 0.3e-3, (name, i_unpowered)
        without = (w["highest"] - 0.6) / w["r_thevenin"]
        assert without > 3 * i_unpowered                             # what the series resistor is for
        # the supply at the top of its over-voltage trip, the Teensy powered: the open-circuit level passes the
        # absolute maximum by tenths of a volt at most, and the series resistor holds what flows to microamps
        v_ovp = pin_v(SUPPLY_OVP_V, r_top * (1 - R_TOL), r_bot * (1 + R_TOL))
        assert v_ovp < 3.8 and (v_ovp - PIN_ABS_MAX_V) / (w["r_thevenin"] + R_SERIES) < 20e-6, (name, v_ovp)
    # and it doesn't move the level: 1 uA of input leakage across 10k is 10 mV
    assert 1e-6 * R_SERIES <= 0.010


def test_a_released_input_reads_low():
    """An open contact, an unplugged cable or a switch off its target leaves the bottom resistor alone on the pin.
    A PNP switch's off-state leakage (0.1 mA taken as its most) across the 3.0k is 0.3 V, under 0.3 x VDD."""
    assert 0.1e-3 * DIVIDERS["HOME"][1] < VIL * VDD * (1 - VDD_TOL)


def test_the_lists_and_the_firmware_name_these_values():
    rows = {r[0]: r for r in csv.reader((CONTROL / "io-list.csv").open(newline=""))}
    for key in ("M-24", "M-25"):
        assert "24k / 3.0k" in rows[key][5] and "10k in series" in rows[key][5], rows[key][5]
    assert "5.1k / 620R" in rows["M-30"][5] and "10k in series" in rows["M-30"][5]
    ino = (CONTROL / "firmware" / "steppiston" / "steppiston.ino").read_text()
    for old in ("22k / 3.3k", "4.7k / 680R"):
        for f in ("io-list.csv", "firmware/steppiston/steppiston.ino", "ftctl/hw/stepdir.py"):
            assert old not in (CONTROL / f).read_text(), (old, f)
    assert "24k / 3.0k" in ino and "5.1k / 620R" in ino
    w = worst(*DIVIDERS["STAGES_ON"])
    assert f"{w['nominal']:.2f} V" in rows["M-30"][4] and f"{w['highest']:.2f} V" in rows["M-30"][4]
    w = worst(*DIVIDERS["HOME"])
    assert f"{w['nominal']:.2f} V" in rows["M-24"][11] and f"{w['highest']:.2f} V" in rows["M-24"][11]
    assert f"{w['reads_high_down_to']:.1f} V" in rows["M-24"][11]


def test_io_list_csv_is_what_make_tables_writes(tmp_path, monkeypatch):
    """The last run's loose end 3: io-list.csv had been edited by hand (M-29, M-30, S-19 and four more rows) and no
    longer matched its generator. Now the generator carries those rows, and this keeps the two together."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_tables", CONTROL / "make_tables.py")
    mt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mt)
    monkeypatch.setattr(mt, "HERE", tmp_path)
    mt.write()
    for f in ("io-list.csv", "power-budget.csv"):
        assert (tmp_path / f).read_bytes() == (CONTROL / f).read_bytes(), f
    ids = [r[0] for r in mt.IO]
    assert len(ids) == len(set(ids))                                 # no id used twice (M-29 was, across two PRs)
