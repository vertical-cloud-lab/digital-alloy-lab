"""Which safety contact is open (issue 490; every-step video chapter 8, "Interlocks: find the open contact").

The G9SE-201's two channels each run through the E-stop, the lid switch, the beam-tube switch, the key, K6's contact
(the chilled-water string) and two 75 C temperature switches. The safety relay only says that the chain is open
(SAFETY_OK, its X1 output). Each device's own auxiliary contact goes to a monitor input on the Pi (io-list S-18 to
S-21, W-01, W-02), never a tap on the chain itself: a tap wire shorted to 24 V would bridge every contact upstream of
it (ISO/TR 24119 discusses what series wiring hides). With those inputs the supervisor names the open device at
arming, in a fault and in the proof tests:

  ESTOP_OK      E-stop, a fourth contact block (NC): low = pressed
  LID_CLOSED    the lid switch's NO (D4NS-2CF): low = lid open
  TUBE_CLOSED   the beam-tube switch's NO (a D4NS-2CF too, 2 NC + 1 NO): low = tube off
  KEY_ON        the key switch's fourth block (NO): low = key off
  WATER_OK      K6's third NO: low = the cooling string is open; K6_RELEASED, its NC, must read the opposite
  PUMP_ON       the pump contactor K7's aux NO: low = the loop's pump is off

In the joined program (PR 675's wire list) LID_CLOSED and WATER_OK are on the Pi's GPIO 3 and 2, so they are read
with or without the RS-485 input module; ESTOP_OK, TUBE_CLOSED, KEY_ON, K6_RELEASED and PUMP_ON are on the module,
which is optional (decision 22, Contacts.monitored) and can stop answering (DI_OK False: its inputs then read open).

The four bimetal switches (Sensata-Airpax 67L075, single NC, io-list S-12) have no spare contact. They sit on the
window ring and the beam tube, which carry the MCC 134's thermocouples, so a part within Contacts.ts_near_K of the
switches' 75 C names its pair. A chain that opens with every monitored contact closed and both parts cool is a
temperature switch that failed open, a channel mismatch latched in the G9SE (open the lid, close it, then SAFETY
RESET) or the wiring.
"""
from __future__ import annotations

import math
from typing import List

MONITORED = (("ESTOP_OK", "the E-stop is pressed"), ("LID_CLOSED", "the lid is open"),
             ("TUBE_CLOSED", "the beam tube is off"), ("KEY_ON", "the key is off"))


def _f(s, k):
    v = s.get(k)
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def cooling_diagnosis(s: dict, cfg) -> str:
    """Why the cooling string (K6) is open, as far as the inputs tell."""
    co = cfg.cooling
    if s.get("DI_OK") is False:     # WATER_OK is on GPIO 2; K6's NC and the pump's aux are on the module
        return ("the RS-485 input module (io-list P-10) isn't answering, so K6's NC and the pump's contact can't be "
                "read: a flow switch, the tank's low-level switch, the loop SOLO's alarm or the pump")
    if bool(s.get("WATER_OK")) == bool(s.get("K6_RELEASED")):
        return ("K6's contacts disagree (its third NO and its NC read the same): a welded contact, a broken wire or "
                "the relay out of its socket. Replace K6 before the next build")
    if not s.get("PUMP_ON"):
        return ("the loop's pump is off (K7 dropped): its STOP button, the leak detector (look in the drip tray), or "
                "a power cut. Press the pump's START")
    sup = _f(s, "loop_supply_C")
    if math.isfinite(sup) and not co.low_trip_C < sup < co.high_trip_C:
        return (f"the loop's supply is at {sup:.1f} C, outside {co.low_trip_C:g}-{co.high_trip_C:g} C (the loop "
                "SOLO's alarm): the building's chilled water, its valve or the controller")
    return ("a flow switch (the laser's or the head's branch: a closed valve, a kinked hose, the strainer) or the "
            "tank's low-level switch")


def open_contacts(s: dict, cfg) -> List[str]:
    """The open devices the inputs name, in the chain's order. Empty if none is named."""
    out = []
    module = cfg.contacts.monitored and s.get("DI_OK") is not False
    for key, text in MONITORED:     # the lid on its GPIO always; the others only from a fitted, answering module
        if key in s and not s.get(key) and (key == "LID_CLOSED" or module):
            out.append(text)
    if cfg.contacts.monitored and not module:
        out.append("the RS-485 input module (io-list P-10) isn't answering, so the E-stop, the beam tube and the key "
                   "can't be read")
    if cfg.cooling.water_loop and "WATER_OK" in s and not s.get("WATER_OK"):
        out.append("the cooling string is open (K6): " + cooling_diagnosis(s, cfg))
    near = cfg.thermal.stray_switch_C - cfg.contacts.ts_near_K
    for k, part in (("window", "the window ring"), ("beam_tube", "the beam tube")):
        v = _f(s, k)
        if math.isfinite(v) and v >= near:
            out.append(f"{part}'s temperature switches ({part} at {v:.0f} C; they open at "
                       f"{cfg.thermal.stray_switch_C:.0f} C): look for a stray beam or a fouled cover slide first")
    return out


def describe_open(s: dict, cfg) -> str:
    names = open_contacts(s, cfg)
    if names:
        return "; ".join(names)
    return ("no monitored contact is open and both the window ring and the beam tube are cool: a temperature switch "
            "that failed open, a channel mismatch latched in the G9SE (open the lid, close it, press SAFETY RESET), "
            "or the wiring")


def cooling_only(s: dict, cfg) -> bool:
    """True when the cooling string is the only named cause of an open chain (the fault is COOLING_FAULT)."""
    if not (cfg.cooling.water_loop and "WATER_OK" in s and not s.get("WATER_OK")):
        return False
    return len(open_contacts(s, cfg)) == 1
