"""Faults the supervisor detects, and what it does about each.

The hard-wired chain acts on its own and first (the G9SE-201 opens the laser's interlock, the CN708 opens K2, the
room O2 monitor's relay closes the argon valve). The supervisor sees the result on its inputs, stops the scan card
and the stages, records the fault and goes to SAFE_STOP. Nothing here is needed for the hardware to be safe.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Code(str, Enum):
    INTERLOCK_OPEN = "INTERLOCK_OPEN"
    LASER_FAULT = "LASER_FAULT"
    BACK_REFLECTION = "BACK_REFLECTION"
    SCANNER_FAULT = "SCANNER_FAULT"
    COOLING_FAULT = "COOLING_FAULT"
    DOOR_SIGN_DARK = "DOOR_SIGN_DARK"
    RTC_ERROR = "RTC_ERROR"
    O2_HIGH = "O2_HIGH"
    O2_TIMEOUT = "O2_TIMEOUT"
    ROOM_O2_LOW = "ROOM_O2_LOW"
    STAGE_FAULT = "STAGE_FAULT"
    TC_OPEN = "TC_OPEN"
    PLATE_OVERTEMP = "PLATE_OVERTEMP"
    LIMIT_TRIPPED = "LIMIT_TRIPPED"
    HEAT_TIMEOUT = "HEAT_TIMEOUT"
    DWELL_TIMEOUT = "DWELL_TIMEOUT"
    WINDOW_HOT = "WINDOW_HOT"
    STRAY_BEAM = "STRAY_BEAM"
    BOX_AIR_HOT = "BOX_AIR_HOT"
    IO_LINK_LOST = "IO_LINK_LOST"
    OPERATOR_STOP = "OPERATOR_STOP"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    ENVELOPE = "ENVELOPE"
    FIELD_LIMIT = "FIELD_LIMIT"
    BR_RULE = "BR_RULE"                 # issue 451: a vector breaks a back-reflection rule (backref.py)
    GAS_FLOW_LOST = "GAS_FLOW_LOST"     # #426: the loop's flow over the bed, or the box pressure, lost
    # issue 490 (the every-step video's chapters 5, 7 and 8): the dew point at arming, the stroke check, the spread
    # check, the UPS, and hold and resume
    DEW_POINT = "DEW_POINT"             # the room's dew point too close to the loop's supply, or the SHT45 silent
    STROKE_LOAD = "STROKE_LOAD"         # a stage's following error (its load angle) over the limit in a stroke
    SPREAD_CHECK = "SPREAD_CHECK"       # bumps or bare patches in the camera frame of a spread, after a re-spread
    POWER_LOST = "POWER_LOST"           # the UPS is on battery: mains is gone
    HOLD_TIMEOUT = "HOLD_TIMEOUT"       # a held build not resumed in Hold.timeout_s
    OPERATOR_HOLD = "OPERATOR_HOLD"     # a person held the build between layers (an argon cylinder change)
    MODULE_MISMATCH = "MODULE_MISMATCH"  # issue 544: the build module in the machine doesn't suit the recipe


# code -> (how it is detected, what the supervisor does, what acts without the supervisor)
TABLE = {
    Code.INTERLOCK_OPEN: ("G9SE-201 status output low (Pi input SAFETY_OK) or the laser's PS Active output drops while "
                          "the build runs",
                          "stop_execution, analog 0, EMOFF, stop both stages where they are (a person may be at the "
                          "lid), heaters stay under their controllers",
                          "G9SE outputs open the laser's two interlock channels: diode power off within 500 ms "
                          "(IPG guide)"),
    Code.LASER_FAULT: ("laser Error/Ready output low, or STA bits: overheat (1), module disconnected (6), power supply "
                       "off/failure (11, 19, 25), low temperature (24), critical error (29), optical interlock (30), "
                       "average power too high (31)",
                       "stop_execution, EMOFF, stop stages, log the STA word and RMEC code", "the laser's own protection"),
    Code.BACK_REFLECTION: ("STA bit 3 'High Back Reflection Level' (polled at 5 Hz during a scan) or the Error/Ready "
                           "output",
                           "as LASER_FAULT; the build is not resumed until the plate and the layer are inspected "
                           "(Edison round 2 ranks back reflection the top risk for the used laser)",
                           "the laser's back-reflection protection, if this unit has it (ask IPG with the serial)"),
    Code.SCANNER_FAULT: ("RTC5 get_head_status: Power or Temperature status not OK (XY2-100 status via the converter); "
                         "or the Pico 2 controller's HEAD_STATUS fault or HEAD refusal (the head's status frame failed "
                         "its check)",
                         "stop_execution, EMOFF, stop stages",
                         "set_laser_control bits 16, 17, 19, 20 + 28: the RTC5 suppresses the laser signals and stops "
                         "the list on its own"),
    Code.COOLING_FAULT: ("scan head water flow switch open (Pi input WATER_OK) while the laser is armed",
                         "stop_execution, EMOFF, SAFE_STOP: the entrance aperture is water-cooled", "-"),
    Code.DOOR_SIGN_DARK: ("the lit door sign's interlock relay (Pi input SIGN_LIT) open while the safety relay's "
                          "status output (SAFETY_OK) is high: a dead lamp, fuse or K5 (#412)",
                          "refuse to arm; while armed: stop_execution, EMOFF, stop stages, SAFE_STOP. Fix the sign "
                          "before the next build",
                          "- (the sign warns people outside the strip doors; the chain does not depend on it)"),
    Code.RTC_ERROR: ("get_last_error != 0, or a list that runs past its planned time by > 1 s; or a refusal or latched "
                     "fault of the Pico 2 controller that has no code of its own (its board's permit not set or lost, "
                     "the board's gate-on time limit, no limits block, no host beat, a dead link), named in the "
                     "message (ftctl/scanctl.py)", "stop_execution, EMOFF",
                     "-"),
    Code.O2_HIGH: ("box O2 > o2_trip_ppm while a layer is being scanned, or, with the loop fitted (#426), at any time "
                   "after the purge while the blower is on (air drawn in on its suction side); also a box O2 signal "
                   "lost, or a trace cell that never rose toward its range in the trace_settle_s after its valve "
                   "opened on a purge from air (it isn't seeing the box)",
                   "stop_execution (the layer is aborted and logged incomplete), EMOFF, keep argon flowing (with the "
                   "loop: the blower off, the boost shut, the bleed on), SAFE_STOP", "-"),
    Code.O2_TIMEOUT: ("box O2 stays above o2_start_ppm for o2_hold_timeout_s before a layer, or the start-up purge "
                      "does not reach it within purge_timeout_s", "SAFE_STOP with argon flowing", "-"),
    Code.ROOM_O2_LOW: ("Macurco OX-6 relay (Pi input ROOM_O2_OK) or its 4-20 mA below 19.5 %",
                       "SAFE_STOP, argon valve request off, alarm; people leave the room",
                       "the OX-6 relay is in series with the argon valve coil and closes it (and, with the loop "
                       "fitted, K4 also feeds the blower relay's coil: the blower stops)"),
    Code.STAGE_FAULT: ("Zaber warning flags starting with F (FS stalled, FD driver disabled, FE limit error, FT twist, "
                       "FQ encoder, FM motor temperature, FV voltage, FF critical ...), a move that overruns its "
                       "planned time, or a position error > 0.05 mm after a move",
                       "stop both stages, stop_execution, EMOFF, SAFE_STOP", "-"),
    Code.TC_OPEN: ("a thermocouple reads open (PID controller sensor-break code, MCC 134 open-TC value) or NaN",
                   "heaters off (HEAT_EN relay drops K1), stop_execution, EMOFF, SAFE_STOP",
                   "the PID controller's sensor-break action turns its SSR off; the CN708 trips on its own open TC"),
    Code.PLATE_OVERTEMP: ("plate or block > soft_limit_C", "heaters off (K1), stop_execution, EMOFF, SAFE_STOP",
                          "CN708 trips at limit_C and opens K2 (latching, manual reset)"),
    Code.LIMIT_TRIPPED: ("CN708 status input low (its relay opened K2)", "heaters off (K1), SAFE_STOP",
                         "K2 is already open"),
    Code.HEAT_TIMEOUT: ("plate and block not within ready_band_K of the set point after heat_timeout_s",
                        "heaters off, SAFE_STOP", "-"),
    Code.DWELL_TIMEOUT: ("the plate stays above setpoint + dwell_band_K for dwell_max_s between layers",
                         "heaters off, SAFE_STOP", "-"),
    Code.WINDOW_HOT: ("window-ring thermocouple > window_fault_C (warning logged at window_warn_C): a fouled cover "
                      "slide absorbs the beam", "stop_execution, EMOFF, SAFE_STOP; replace the cover slide", "-"),
    Code.STRAY_BEAM: ("beam-tube thermocouple > beam_tube_fault_C", "stop_execution, EMOFF, SAFE_STOP",
                      "bimetal temperature switches on the beam tube and window ring open both G9SE input channels "
                      "at stray_switch_C"),
    Code.BOX_AIR_HOT: ("box air > box_air_fault_C (holds between layers above box_air_hold_C)",
                       "stop_execution, EMOFF, SAFE_STOP", "-"),
    Code.IO_LINK_LOST: ("no reply from the Pi I/O node for 2 s", "stop_execution, EMOFF, stop stages, SAFE_STOP",
                        "the Pi node's own watchdog drops HEAT_EN, the vibrator, the LEDs and the blower after 5 s "
                        "without a request"),
    Code.OPERATOR_STOP: ("stop button in the UI or Ctrl-C", "graceful: finish the layer then SAFE_STOP; abort: as "
                         "INTERLOCK_OPEN", "-"),
    Code.INTERNAL_ERROR: ("an exception from a device driver or the supervisor itself", "as INTERLOCK_OPEN", "-"),
    Code.ENVELOPE: ("the closed-loop envelope check before a layer's release (envelope.py): the recipe, or the list "
                    "with the accepted changes, has a vector outside the signed envelope",
                    "the list is not released: SAFE_STOP before the layer (a proposal outside the envelope is only "
                    "refused and logged, and in mode 2 the build holds for a person)",
                    "the enable relay's NC contacts: unpowered, the recipe reaches the laser; the power ceiling clamp"),
    Code.FIELD_LIMIT: ("a vector of the recipe (checked before the purge) or of a layer's list as released (checked just "
                       "before it is loaded) lies outside the state's scan field: the largest round field every aperture "
                       "passes (cad/ft_checks.py field_limits, #363), or outside the bed (config.ScanField, field.py); "
                       "or a layer whose list the Pico 2 controller's rules refuse (before the purge, and when the "
                       "list is loaded)",
                       "nothing is loaded: before the purge the build doesn't start; at a layer, SAFE_STOP before the list",
                       "a beam on an aperture's edge heats it: the window-ring and beam-tube thermocouples (WINDOW_HOT, "
                       "STRAY_BEAM) and the bimetal switches that open the chain at stray_switch_C"),
    Code.BR_RULE: ("a vector of the recipe (before the purge) or of a layer as released breaks a back-reflection rule "
                   "(config.BackReflection, backref.py): within r_min_mm of the lens axis, slower than min_speed_mm_s "
                   "(a parked beam), over bare_max_W on a bare-plate layer, or (direction "
                   "'enforce') hatch scanned within min_angle_deg of straight away from the axis",
                   "nothing is loaded: before the purge the build doesn't start; at a layer, SAFE_STOP before the list",
                   "the laser's own back-reflection protection (STA bit 3, BACK_REFLECTION), if this unit has it"),
    Code.GAS_FLOW_LOST: ("recirculating loop only (Gas.loop, #426), from blower_spinup_s after the blower starts: the "
                         "nozzle's differential-pressure switch (Pi LOOP_FLOW_OK) or the box pressure switch (BOX_P_OK, "
                         "+2 mbar) open for flow_lost_s while the laser is armed, or for purge_flow_wait_s in the purge (the "
                         "blower drives the trace O2 sample, so the purge can't be confirmed without it); a warning "
                         "otherwise, and the make-up then rests on the bleed (the cell's reading is frozen)",
                         "stop_execution, EMOFF, stop stages, blower off, make-up control off, bleed on, heaters off, "
                         "SAFE_STOP: the box rests under argon at the vent's check valve (+5 mbar). In the purge the "
                         "valves stay as they were",
                         "BOX_P_OK and K4 are in the blower relay's coil: a box that can't hold +2 mbar (a hose off, "
                         "the lid open) or a room O2 alarm stops the blower, so it can't pull air in through the box; "
                         "the passive relief caps the box pressure"),
    # issue 490. Every one of these is holdable when Config.hold.enabled (Hold.codes): the build is held, not ended
    Code.DEW_POINT: ("at arming (and on resume): the room's dew point from the SHT45 on the Pi (io-list W-03) within "
                     "Cooling.dew_margin_K (2 K) of the loop's supply temperature (the loop SOLO's PV, else its low "
                     "trip), or the SHT45 not answering; during a build the same margin is a warning",
                     "refuse to arm (IPG: the water 'always above dew point'); in a held build, wait",
                     "- (the loop's SOLO alarm 1, 20.5 C, opens K6 if the supply itself falls)"),
    Code.STROKE_LOAD: ("a stage's following error in a stroke (Zaber encoder.pos.error = pos - encoder.pos, the "
                       "stepper's load angle; the Zaber controllers can't read their current) over "
                       "Stroke.stop_load of the pull-out force: fines in the piston's 0.1 mm gap, or the blade "
                       "hitting a curled part. A warning at Stroke.warn_load, or on a jump over the build's own "
                       "baseline",
                       "stop the stages, stop_execution, EMOFF; hold (Config.hold.enabled), else SAFE_STOP",
                       "the stage's own stall detection (FS: STAGE_FAULT), which this check comes before"),
    Code.SPREAD_CHECK: ("the layer camera's frame of a fresh spread (spread.py) shows bumps (curl, spatter: the "
                        "next stroke can hit them) or bare patches (a short feed) over the limits, after one "
                        "automatic re-spread",
                        "nothing scanned on that layer; hold for a person to look at the frame (Config.hold.enabled), "
                        "else SAFE_STOP", "-"),
    Code.POWER_LOST: ("the UPS's on-battery contact (Pi input ON_BATTERY, io-list U-01) closed: mains is gone",
                      "stop_execution, EMOFF, stop stages, argon to the idle flow; hold (Config.hold.enabled, else "
                      "SAFE_STOP); after Ups.shutdown_after_s on battery, or at the UPS's low-battery flag, write the "
                      "state file and SAFE_STOP so the computer shuts down cleanly (resume later: python -m ftctl "
                      "resume)",
                      "the laser, the pump and the heater supply are off the UPS: emission and heating stop, and the "
                      "pump's stop opens K6, so both laser loops open"),
    Code.HOLD_TIMEOUT: ("a held build not resumed within Hold.timeout_s (10 h: AlSi10Mg paused 1-10 h kept its "
                        "tensile properties, 16 h did not; reliability/maintenance-plan.md)",
                        "SAFE_STOP: heaters off, argon on", "-"),
    Code.OPERATOR_HOLD: ("a person asks for a hold (request_hold: an argon cylinder change, a look at the bed)",
                         "between layers: the scan under way finishes, then hold (Config.hold.enabled); with holds "
                         "off, a warning and nothing else (request_stop ends a build)", "-"),
    Code.MODULE_MISMATCH: ("issue 544 (modules.py), before the purge: the build module's plug (its ID resistor on MCC 128 "
                           "channel 6) names another module than the recipe's bed, reads open (none plugged in) or no "
                           "known value, or reads nothing on the BYU screw drive, whose piston window depends on the "
                           "module; or the recipe is taller than the module builds",
                           "nothing moves or heats: the run stops before the purge",
                           "each plate's own stroke: driven past it, the plate lands on its port plate at the drive's "
                           "thrust and the closed-loop driver's position alarm stops the motor"),
}


@dataclass
class Fault(Exception):
    code: Code
    message: str
    t: float = 0.0
    data: dict = field(default_factory=dict)

    def __str__(self):
        return f"{self.code.value}: {self.message}"
