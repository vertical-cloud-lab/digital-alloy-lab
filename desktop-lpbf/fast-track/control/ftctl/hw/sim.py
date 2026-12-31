"""Simulated FT-1: one world model shared by simulated devices that implement ftctl.hw.interfaces.

Physics (lumped, parameters in ftctl.config with their sources):
- gas: well-mixed box of mixing_factor x box_volume_L; argon, vent air and leak air flow in, the mixture flows out;
  the start-up purge (#493) runs once-through at purge_flow_Lpm through G9's low diffuser, a box of
  purge_mixing_factor x box_volume_L (fitted to the purge CFD), until the box first gets under o2_start_ppm;
  the leak is sized so the O2 floor at the build flow is Gas.floor_ppm; the analyzer is a first-order lag (T90);
- heat: plate and well block, each with its heaters (on only while K1 and K2 are closed), losses to the box air,
  and the argon gap between them; laser heat = absorptivity x the layer's energy, spread over the list time; box air
  rises 0.08 K per watt released into it (the study's fan case: 9-14 K for ~100-150 W);
- stages: trapezoidal moves at the commanded speed and acceleration;
- safety: the G9SE-201 (all inputs closed, then a reset), the laser's interlock, its power supply (START after the
  interlock closes) and EMON; the bimetal temperature switches open the chain at stray_switch_C;
- scan card: a list runs for its planned time (scanprog.layer_time) and emits a layer marker;
- issue 490: the chilled-water loop's trip string (K6: the flow switches, the tank's level switch, the loop SOLO's
  alarms, the leak detector) in both chain channels, the pump's contactor K7 (sealed in: it stays off after a leak or
  a power cut until START), the monitor input of every safety contact, the room's SHT45, the mains and the UPS's
  on-battery contact, the stages' following error (the load angle: ftctl/stroke.py), the layer camera's frame of
  each spread (ftctl/spread.py's synthetic frames) and the PicoScope (SimRecorder).
Fault injection: world.at(t, fn) or world.on_layer(k, fn), fn(world) sets the fault (see tests/test_faults.py).
"""
from __future__ import annotations

import math
import random
from dataclasses import replace
from typing import Callable, Dict, List, Optional, Set

from ..config import Config, frost_point_C
from ..modules import MODULES
from ..scanprog import layer_time, locate
from ..stroke import error_for_load
from .interfaces import ANALOG, INPUTS, OUTPUTS, Axis, Camera, HeaterZone, IoNode, Laser, Machine, Recorder, ScanCard
from .ipg import ylr_mode_faults

NAN = float("nan")


class SimWorld:
    def __init__(self, cfg: Config, clock, timing: Optional[dict] = None, room_C: float = 22.0, seed: int = 1):
        self.cfg = cfg
        self.clock = clock
        clock.on_advance(self.advance)
        self.timing = timing
        self.rng = random.Random(seed)
        g = cfg.gas
        # gas
        self.o2 = g.air_o2_ppm
        self.o2_reading = g.analyzer_range_ppm     # trace cell, isolated in argon until its sample valve opens
        self.o2_pct_reading = g.air_o2_ppm / 1e4   # percent-range transmitter on the exhaust
        self.leak_Lpm = g.floor_ppm * g.build_flow_Lpm / (g.air_o2_ppm - g.floor_ppm)
        self.extra_leak_Lpm = 0.0
        self.room_o2_pct = 20.9
        # issue 544: the build module in the machine, by its plug's ID resistor (the recipe's bed's unless a test
        # swaps it; NaN: the ID not wired)
        _mod = MODULES.get(cfg.scan_field.bed or "")
        self.module_ohm = _mod.id_ohm if _mod is not None else float("nan")
        self.argon_used_L = 0.0
        self.trace_cell_air_s = 0.0
        # #493: a box full of air is purged through G9's low diffuser (nozzle off, the top vent open) until it first
        # gets under o2_start_ppm; then the vent is closed and the nozzle's cross-flow takes over. A vent of air
        # after a build sets it again for the next purge
        self.diffuser_purge = True
        # #426, the recirculating loop (Gas.loop): the blower runs only while its relay is on AND K4 and the box
        # pressure switch (BOX_P_OK, closed above +2 mbar) are closed: both sit in the relay's coil (io-list G-10, G-12)
        self.blower_running = False
        self.blower_failed = False         # fault injection: the blower stops (its supply, its own thermal cut-out)
        self.loop_blocked = False          # fault injection: no flow across the nozzle with the blower on (a shut
        #                                    valve, a blinded HEPA)
        self.hose_off = False              # fault injection: a loop hose off: the box open to the room through it
        self.dryer_spent = False           # fault injection: the dryer's sieve is saturated: it passes water through
        self.trace_valve_stuck = False     # fault injection: the trace cell's sample valve stays shut (its coil, its
        #                                    relay): the cell keeps what it last saw
        self.suction_open = False          # fault injection: a hose off between the HEPA's tee and the blower: the
        #                                    blower draws room air and pumps it into the box, which stays above +2 mbar
        self.h2o = g.air_h2o_ppm           # the box's water, ppm(v)
        # heat
        self.room_C = room_C
        self.box_C = room_C
        self.Tp = self.Tb = room_C
        self.tc = {"plate": room_C, "block": room_C, "limit": room_C}
        self.window_C = self.tube_C = room_C
        self.tc_open: Set[str] = set()
        self.cn708_tripped = False
        self.cover_slide_fouling = 0.0     # fraction of the beam absorbed at the window (fault injection)
        self.stray_W = 0.0                 # stray beam power into the beam tube (fault injection)
        self.heater_stuck_on = set()       # SSR failed short (fault injection): 'plate' / 'block'
        self.box_fan_failed = False        # fault injection: the fan on the box stops
        self.loops_broken = set()          # fault injection: 4-20 mA loops reading below 3.6 mA
        self.box_extra_K = 0.0             # fault injection: extra box-air rise (e.g. a stage motor overheating)
        # safety chain
        self.estop_ok = True
        self.water_ok = True               # scan head cooling water flow switch
        self.sign_ok = True                # the lit door sign works (fault injection: a dead lamp, fuse or K5)
        self.lid_closed = True
        self.tube_closed = True
        self.key_on = True
        # issue 490: the chilled-water loop (cooling/README.md §2.4-2.5), the room, the mains and the UPS
        self.pump_on = True                # K7 pulled in (its START pressed before the build)
        self.tank_low = False              # fault injection: the tank's low-level switch open
        self.leak = False                  # fault injection: water in the drip tray: the leak detector opens K6's
        #                                    string (contact 1) and drops the pump and the solenoid (contact 2)
        self.loop_supply_C = 22.0          # the loop's supply after the heat exchanger (the loop SOLO's PV)
        self.k6_welded = False             # fault injection: a K6 contact welded (its NC held open)
        self.room_rh_pct = 45.0            # the room's humidity (the SHT45); its temperature is room_C
        self.sht45_ok = True               # fault injection: the room sensor not answering
        self.loop_solo_ok = True           # fault injection: the loop SOLO not answering on Modbus
        self.mains = True                  # fault injection: a power cut (the UPS carries the controls)
        self.monitor_stuck: Dict[str, bool] = {}   # fault injection: a monitor input stuck (a broken wire reads False)
        self.di_ok = True                  # fault injection: the RS-485 input module not answering
        self.ups_ok = True                 # fault injection: NUT can't read the UPS (its USB lead, the driver)
        self.ups_low = False               # fault injection: the UPS's battery low (NUT's LB flag)
        self.spread_defect = None          # fault injection: the next spread's frame shows ('bump' | 'bare', n_layers)
        self.auto_resume_s = None          # the simulated operator asks for the resume this long after a hold starts
        self.resume_hooks: List[Callable] = []   # what "resume" calls (tests append Supervisor.request_resume)
        self.g9se = False
        self.g9se_needs_reset = True
        self.laser_ps = False
        # the stages' contactor K8 (PR 675's wire list, wiring/README.md §3.10): its coil is fed from the E-stop's NC3
        # through F7 and latched by its own pole 3 after STAGES ON (a button in the stages box's lid), so it drops with
        # the E-stop or the coil's 24 V and comes back only when STAGES ON is pressed with both there again. Its poles
        # feed the recoater's 48 V and the screw piston's 24 V; its aux NO is STAGES_ON, read by the piston's Teensy
        self.k8 = True
        self.stage_supply_ok = True        # fault injection: K8's coil supply lost (F7 open, the 24 V gone)
        self.piston_sink_mm = 0.0          # fault injection: how far the unpowered piston sinks (PR 675: most likely
        #                                    none, at most to the screw's bottom stop)
        self.emission = False
        self.guide = False                 # the guide beam (Laser.guide: ABN, ABF)
        self.galvo_xy = None               # where a GOTO left the beam (machine.lists), and every GOTO in turn
        self.gotos = []
        self.laser_bits = 0                # injected STA bits (3 = back reflection, 1 = overheat, ...)
        self.laser_cfg = set()
        # scan card
        self.list_busy = False
        self.list_t0 = 0.0
        self.list_dur = 0.0
        self.list_E = 0.0
        self.list_layer = -1
        self.list_measured = None
        # what each list melted: when it started, how long the beam was lit (until a stop, the end of the list, or
        # emission off, whichever came first), and the layer object it was made from (a remainder after a cut carries
        # where it came from: scanprog.remainder). For the fault campaign's check of the pickups (tests/fault_campaign).
        self.list_obj = None
        self.list_dark_at = None
        self.list_cut_at = None
        self.exposures: List[dict] = []
        self.head = {"power": True, "temp": True, "pos_x": True, "pos_y": True}
        self.rtc_error = 0
        self.markers: List[tuple] = []     # (t, layer, edge) of DIGITAL OUT1
        self.laser_on_s = 0.0
        self.energy_in_plate_J = 0.0
        # devices registered later
        self.io: Optional[SimIo] = None
        self.zones: Dict[str, "SimHeater"] = {}
        self.axes: Dict[str, "SimAxis"] = {}
        self._timers: List[tuple] = []
        self._layer_hooks: Dict[int, List[Callable]] = {}
        self.operator_delay_s = 3.0
        self.answers_key_off = True        # False: nobody at the machine turns the key for a resume (a remote resume)

    # --------------------------------------------------------------- fault injection and the simulated operator
    def at(self, t: float, fn: Callable) -> None:
        self._timers.append((t, fn))
        self._timers.sort(key=lambda x: x[0])

    def on_layer(self, k: int, fn: Callable) -> None:
        self._layer_hooks.setdefault(k, []).append(fn)

    def operator(self, kind: str) -> None:
        """The simulated operator answers a prompt after operator_delay_s."""
        t = self.clock.now() + self.operator_delay_s
        if kind == "safety_reset":
            self.at(t, lambda w: w.press_reset())
        elif kind == "laser_start":
            self.at(t, lambda w: w.press_laser_start())
        elif kind == "pump_start":                   # issue 490: the loop's pump, K7's START
            self.at(t, lambda w: w.press_pump_start())
        elif kind == "stages_on":                    # PR 675's K8: the stages' power back after the E-stop
            self.at(t, lambda w: w.press_stages_on())
        elif kind == "hold" and self.auto_resume_s is not None:
            self.at(self.clock.now() + self.auto_resume_s, lambda w: w.press_resume())
        elif kind == "resume_key_off" and self.answers_key_off:     # issue 490 review: the resume's key turn
            self.at(t, lambda w: setattr(w, "key_on", False))
            self.at(t + 1.0, lambda w: setattr(w, "key_on", True))

    def press_reset(self):
        if self.chain_closed():
            self.g9se = True
            self.g9se_needs_reset = False

    def press_laser_start(self):
        if self.g9se:
            self.laser_ps = True

    def press_stages_on(self):
        """STAGES ON: K8 picks up and seals in, if its feed is there (the E-stop out, the coil's 24 V on)."""
        if not self.k8 and self.estop_ok and self.stage_supply_ok:
            self.k8 = True
            for ax in self.axes.values():
                ax.power_back()

    def chain_closed(self) -> bool:
        th = self.cfg.thermal
        switches_ok = self.tube_C < th.stray_switch_C and self.window_C < th.stray_switch_C
        k6 = self.k6_energized() if self.cfg.cooling.water_loop else True     # K6's NOs, one in each channel
        return self.estop_ok and self.lid_closed and self.tube_closed and self.key_on and switches_ok and k6

    def k6_energized(self) -> bool:
        """K6's coil string (cooling/README.md §2.5): both flow switches (no flow without the pump), the tank's level
        switch, the loop SOLO's low and high alarms and the leak detector's first contact."""
        co = self.cfg.cooling
        flow = self.water_ok and self.pump_on and self.mains
        return (flow and not self.tank_low and not self.leak
                and co.low_trip_C < self.loop_supply_C < co.high_trip_C)

    def press_resume(self):
        for fn in self.resume_hooks:
            fn()

    def press_pump_start(self):
        if self.mains and not self.leak:
            self.pump_on = True

    # --------------------------------------------------------------- physics
    def advance(self, t0: float, t1: float) -> None:
        while self._timers and self._timers[0][0] <= t1:
            _, fn = self._timers.pop(0)
            fn(self)
        dt = t1 - t0
        if dt <= 0:
            return
        self._node_watchdog(t1)
        self._safety()
        if self.list_busy and not self.emission and self.list_dark_at is None:
            self.list_dark_at = t0           # the beam went dark in this step: taken as at its start
        self._scan(t0, t1)
        self._gas(dt)
        self._heat(t0, t1, dt)
        for ax in self.axes.values():
            ax._update(t1)

    # the Pi node's own watchdog (hw/pinode.py PiIoNode.watch, WATCHDOG_OFF): with no request from the PC for
    # watchdog_s it drops the heater supply's enable, the vibrator, the LEDs and the blower, and leaves the gas valves
    # as they were, unless the lid has been open lid_gas_s without a break (WATCHDOG_GAS). Modeled here for a link
    # that is down (SimIo.link_ok False) and for a program that has exited (SimIo.pc_gone)
    NODE_WATCHDOG_S = 5.0
    NODE_WATCHDOG_OFF = ("HEAT_EN", "VIBRATOR", "LEDS", "BLOWER")
    NODE_WATCHDOG_GAS = ("ARGON", "ARGON_LOW", "TRACE_SAMPLE")
    NODE_LID_GAS_S = 120.0

    def _node_watchdog(self, t: float) -> None:
        io = self.io
        if io is None:
            return
        if self.lid_closed:             # the node reads the lid itself (GPIO 3), link or no link
            io.lid_open_since = None
        elif io.lid_open_since is None:
            io.lid_open_since = t
        if io.link_ok and not io.pc_gone:   # the PC's requests reach it again: the next one clears the trip
            io.quiet_since = None
            io.tripped = io.gas_shut = False
            return
        if io.quiet_since is None:
            io.quiet_since = t
        elif t - io.quiet_since >= self.NODE_WATCHDOG_S and not io.tripped:
            for n in self.NODE_WATCHDOG_OFF:
                io.out[n] = False
            io.tripped = True
        if (io.tripped and not io.gas_shut and io.lid_open_since is not None
                and t - io.lid_open_since >= self.NODE_LID_GAS_S):
            for n in self.NODE_WATCHDOG_GAS:
                io.out[n] = False
            io.gas_shut = True

    def _safety(self):
        if not self.mains or self.leak:      # K7 drops (the leak detector's second contact, or no mains): sealed in,
            self.pump_on = False             # it stays off until START
        if not self.mains:
            self.laser_ps = False            # the laser's supply isn't on the UPS
        if self.k8 and not (self.estop_ok and self.stage_supply_ok):
            self.k8 = False                  # the stages' power off: each stops where its power runs out
            t = self.clock.now()
            for ax in self.axes.values():
                ax.power_lost(t)
        if not self.chain_closed():
            self.g9se = False
            self.g9se_needs_reset = True
        if not self.g9se:
            self.laser_ps = False
        if not self.laser_ps:
            self.emission = False

    def _scan(self, t0, t1):
        if self.list_busy and t1 >= self.list_t0 + self.list_dur:
            self.list_busy = False
            self.markers.append((self.list_t0 + self.list_dur, self.list_layer, 0))
            self.list_measured = self.list_dur
            self._exposed(self.list_t0 + self.list_dur)

    def _exposed(self, t_end: float) -> None:
        """The list has ended (at its end, or stopped at t_end): what it melted, for the campaign's check."""
        dark = self.list_dark_at if self.list_dark_at is not None else t_end
        self.exposures.append(dict(layer=self.list_layer, obj=self.list_obj, t0=self.list_t0,
                                   lit_s=max(0.0, min(t_end, dark) - self.list_t0), dur=self.list_dur,
                                   ended=t_end >= self.list_t0 + self.list_dur and self.list_dark_at is None))

    def melted_s(self) -> Optional[float]:
        """How long the last list's beam was lit, in seconds from its start; None if it is still running."""
        if self.list_busy:
            return None
        e = self.exposures[-1] if self.exposures else None
        return None if e is None else e["lit_s"]

    def laser_power_now(self, t0, t1) -> float:
        """Mean laser power delivered between t0 and t1 (W)."""
        if not (self.list_busy and self.emission and self.list_dur > 0):
            return 0.0
        a, b = max(t0, self.list_t0), min(t1, self.list_t0 + self.list_dur)
        if b <= a:
            return 0.0
        return self.list_E / self.list_dur * (b - a) / (t1 - t0)

    def _gas(self, dt):
        g = self.cfg.gas
        io = self.io.out if self.io else {}
        room_ok = self.room_o2_pct >= g.room_alarm_pct        # the OX-6 relay is in series with both argon coils
        box_p_ok = g.loop and not self.hose_off           # a box open to the room can't hold +2 mbar
        self.blower_running = (g.loop and bool(io.get("BLOWER")) and room_ok and box_p_ok   # K4 and BOX_P_OK in its
                               and not self.blower_failed)                                  # relay's coil
        purge = False
        if g.loop:     # loop: ARGON is the purge and the boost (the flowmeter at the purge flow), ARGON_LOW the bleed
            q_ar = (g.purge_flow_Lpm if io.get("ARGON") else 0.0) + (g.bleed_Lpm if io.get("ARGON_LOW") else 0.0)
        else:          # #493: the start-up purge goes through G9's low diffuser at the purge flow, then the nozzle
            purge = bool(io.get("ARGON")) and self.diffuser_purge
            q_main = g.purge_flow_Lpm if purge else g.build_flow_Lpm
            q_ar = (q_main if io.get("ARGON") else 0.0) + (g.idle_flow_Lpm if io.get("ARGON_LOW") else 0.0)
        q_ar = q_ar if room_ok else 0.0
        q_air = (self.leak_Lpm + self.extra_leak_Lpm + (g.vent_flow_Lpm if io.get("VENT") else 0.0)
                 + (g.loop_flow_Lpm if self.blower_running and self.suction_open else 0.0))
        q = q_ar + q_air
        self.argon_used_L += q_ar * dt / 60.0
        if q > 0:
            css = (q_ar * g.argon_o2_ppm + q_air * g.air_o2_ppm) / q
            k = q / 60.0 / ((g.purge_mixing_factor if purge else g.mixing_factor) * g.box_volume_L)
            self.o2 = css + (self.o2 - css) * math.exp(-k * dt)
        if purge and self.o2 < g.o2_start_ppm:
            self.diffuser_purge = False        # #493: purged: the vent is closed and the nozzle takes the argon
        if io.get("VENT"):
            self.diffuser_purge = True         # air back in: the next purge starts at the diffuser again
        # #426: in the loop the sample is taken from the blower's outlet and returned to its inlet, so it flows only
        # while the blower runs; stopped, the cell holds the last gas it saw
        if io.get("TRACE_SAMPLE") and not self.trace_valve_stuck and (self.blower_running or not g.loop):
            tau = g.analyzer_t90_s / math.log(10.0)
            target = min(self.o2, g.analyzer_range_ppm)
            self.o2_reading += (target - self.o2_reading) * (1.0 - math.exp(-dt / tau))
            if self.o2 > 2 * g.analyzer_range_ppm:
                self.trace_cell_air_s += dt            # time the trace cell spent in near-air (shortens its life)
        tau = g.pct_t90_s / math.log(10.0)
        self.o2_pct_reading += (self.o2 / 1e4 - self.o2_pct_reading) * (1.0 - math.exp(-dt / tau))
        # water (#426), mixed as the O2 is: the argon's and the in-leak's, the powder's and the box's own (a constant
        # source), and, while the blower moves the loop's flow, the dryer returning it at its outlet
        q_dry = g.loop_flow_Lpm if (self.blower_running and not self.loop_blocked and not self.dryer_spent) else 0.0
        q_h = q + q_dry
        if q_h > 0:
            css = (q_ar * g.argon_h2o_ppm + q_air * g.air_h2o_ppm + g.h2o_src_mL_min * 1e3 + q_dry * g.dryer_out_ppm) / q_h
            k = q_h / 60.0 / ((g.purge_mixing_factor if purge else g.mixing_factor) * g.box_volume_L)
            self.h2o = css + (self.h2o - css) * math.exp(-k * dt)

    def _heat(self, t0, t1, dt):
        th = self.cfg.thermal
        k1 = bool(self.io and self.io.out.get("HEAT_EN")) and self.estop_ok
        k2 = not self.cn708_tripped and self.mains          # the heater supply isn't on the UPS
        P_las = self.laser_power_now(t0, t1)
        self.laser_on_s += dt if P_las > 0 else 0.0
        q_l = th.absorptivity * P_las * (1.0 - self.cover_slide_fouling)
        n = max(1, int(math.ceil(dt / 0.25)))
        h = dt / n
        for _ in range(n):
            Pp = Pb = 0.0
            for name, z in self.zones.items():
                u = 1.0 if name in self.heater_stuck_on else z._output()
                P = (th.plate_heater_W if name == "plate" else th.block_heater_W) * u if (k1 and k2) else 0.0
                if name == "plate":
                    Pp = P
                else:
                    Pb = P
            loss_p = th.plate_loss_WK * (self.Tp - self.box_C)
            loss_b = th.block_loss_WK * (self.Tb - self.box_C)
            gap = th.plate_block_WK * (self.Tp - self.Tb)
            self.Tp += h * (Pp + q_l - loss_p - gap) / th.plate_JK
            self.Tb += h * (Pb - loss_b + gap) / th.block_JK
            self.energy_in_plate_J += q_l * h
            # box air: 0.08 K/W released into it (study 3.5, fan case), 300 s time constant (estimate)
            into_air = loss_p + loss_b + (1.0 - th.absorptivity) * P_las
            # still air (fan failed): 32-46 K for the study's 102-147 W, ~0.31 K/W
            box_ss = self.room_C + (0.31 if self.box_fan_failed else 0.08) * into_air + self.box_extra_K
            self.box_C += (box_ss - self.box_C) * (1.0 - math.exp(-h / 300.0))
            # window ring: box air + 5 K + absorbed share of the beam (50 J/K, 0.5 W/K; estimate)
            win_ss = self.box_C + 5.0 + 2.0 * self.cover_slide_fouling * P_las
            self.window_C += (win_ss - self.window_C) * (1.0 - math.exp(-h / 100.0))
            tube_ss = self.room_C + 2.0 * self.stray_W
            self.tube_C += (tube_ss - self.tube_C) * (1.0 - math.exp(-h / 60.0))
            a = 1.0 - math.exp(-h / th.tc_tau_s)
            self.tc["plate"] += (self.Tp - self.tc["plate"]) * a
            self.tc["block"] += (self.Tb - self.tc["block"]) * a
            self.tc["limit"] += (self.Tp - self.tc["limit"]) * a
            if self.tc["limit"] > th.limit_C or "limit" in self.tc_open:
                self.cn708_tripped = True
            for z in self.zones.values():
                z._control(h)

    # --------------------------------------------------------------- scan card
    def start_list(self, layer_index: int, duration: float, energy: float, obj=None):
        self.list_busy = True
        self.list_t0 = self.clock.now()
        self.list_obj = obj
        self.list_cut_at = None
        self.list_dark_at = None if self.emission else self.list_t0
        self.list_dur = duration
        self.list_E = energy
        self.list_layer = layer_index
        self.markers.append((self.list_t0, layer_index, 1))
        for fn in self._layer_hooks.pop(layer_index, []):
            fn(self)

    def stop_list(self):
        if self.list_busy:
            self.list_busy = False
            self.markers.append((self.clock.now(), self.list_layer, 0))
            self.list_measured = self.clock.now() - self.list_t0
            self.list_cut_at = self.clock.now()
            self._exposed(self.list_cut_at)


class SimScan(ScanCard):
    def __init__(self, world: SimWorld, timing: dict):
        self.w = world
        self.timing = timing
        self.planned = None
        self.opened = False

    def open(self):
        self.opened = True

    def load_layer(self, layer, laser_cfg=None) -> dict:
        lt = layer_time(layer, self.timing)
        self.planned = (layer.index, lt, layer)
        return lt

    def start(self):
        k, lt, layer = self.planned
        self.started = layer
        self.w.start_list(k, lt["t_list"], lt["energy_J"], obj=layer)

    def cut_point(self):
        """Where the beam was when the last list's melting stopped (a stop, emission off, or its end), by the list's
        own timing (scanprog.locate): (m, f); (n, 0.0) once it ran to its end. None while it runs."""
        layer = getattr(self, "started", None)
        if layer is None:
            return None
        lit = self.w.melted_s()
        if lit is None:
            return None
        e = self.w.exposures[-1]
        if e["ended"]:
            return len(layer), 0.0
        return locate(layer, self.timing, lit)

    def busy(self) -> bool:
        return self.w.list_busy

    def stop(self):
        self.w.stop_list()

    def head_status(self):
        return dict(self.w.head)

    def last_error(self) -> int:
        return self.w.rtc_error

    def list_time(self):
        return self.w.list_measured

    def goto(self, xy_mm) -> None:
        """The beam parked at a point with the gate off (machine.lists): the simulation only records it."""
        if self.w.list_busy:
            raise RuntimeError("GOTO refused: a list is running")
        self.w.galvo_xy = tuple(float(v) for v in xy_mm)
        self.w.gotos.append(self.w.galvo_xy)

    def park_beam(self) -> None:
        self.w.galvo_xy = None


class SimLaser(Laser):
    def __init__(self, world: SimWorld):
        self.w = world

    def open(self):
        pass

    def configure(self):
        self.w.laser_cfg = {"EEC", "EMOD", "DLE", "ABF"}

    def emission(self, on: bool):
        self.w.emission = bool(on and self.w.laser_ps)

    def status(self) -> int:
        w = self.w
        s = w.laser_bits
        s |= (1 << 2) if w.emission else 0
        s |= (1 << 4) if "EEC" in w.laser_cfg else 0
        s |= (1 << 12) if "EMOD" in w.laser_cfg else 0
        s |= (1 << 11) if not w.laser_ps else 0
        s |= 1 << 21                                   # keyswitch in REM
        return s

    def mode_faults(self, sta: int):
        return ylr_mode_faults(sta, analog=True)

    def reset_errors(self):
        self.w.laser_bits = 0

    def guide(self, on: bool) -> None:
        self.w.guide = bool(on)


class StageNoAnswer(ConnectionError):
    """A stage whose controller doesn't answer: its power is off (K8 out). Not a RuntimeError, as zaber_motion's own
    exceptions aren't: the supervisor must catch it as any exception."""


class SimAxis(Axis):
    def __init__(self, world: SimWorld, name: str, travel: float, vmax: float, amax: float, pos: float = 0.0,
                 thrust_N: float = 100.0, load_N: float = 0.0, full_step_um: float = float("nan"),
                 count_um: float = float("nan"), home_pos: float = 0.0):
        self.w = world
        self.home_pos = home_pos          # where its home switch is: 0 (the Zabers), or the top (the BYU screw drive)
        self.thrust_N = thrust_N          # continuous thrust at full run current (Zaber specs)
        self.load_N = load_N              # drag + weight it must overcome (estimate)
        self.full_step_um = full_step_um  # issue 490: the load angle's scale (ftctl/stroke.py)
        self.count_um = count_um
        self.bump_next_N = 0.0            # fault injection: extra force on the next move only (a blade hitting a part)
        self.rest_fraction = 0.6          # at rest the lag relaxes to this share of the moving one (estimate)
        self.run_current = 1.0
        self.name = name
        self.travel = travel
        self.vmax = vmax
        self.amax = amax
        self.pos = pos
        self.homed = False
        self.move = None        # (t0, x0, x1, v, a, T)
        self._flags: Set[str] = {"WR"}
        self.stall_next = False
        self.powered = True             # K8 in (PR 675): without it a Zaber's own controller is off and doesn't answer
        self.coast_mm = 0.0             # how far a move runs on as its power goes (make_sim_machine sets the recoater's)
        self.sink_mm = 0.0              # how far it sinks unpowered (the piston: SimWorld.piston_sink_mm)
        world.axes[name] = self

    @staticmethod
    def _duration(d, v, a):
        if d <= 0:
            return 0.0
        return d / v + v / a if d >= v * v / a else 2.0 * math.sqrt(d / a)

    def _pos_at(self, t):
        t0, x0, x1, v, a, T = self.move
        d = abs(x1 - x0)
        s = 1.0 if x1 >= x0 else -1.0
        tau = min(max(t - t0, 0.0), T)
        if d >= v * v / a:
            ta = v / a
            if tau < ta:
                dd = 0.5 * a * tau * tau
            elif tau < T - ta:
                dd = 0.5 * a * ta * ta + v * (tau - ta)
            else:
                r = T - tau
                dd = d - 0.5 * a * r * r
        else:
            tp = T / 2.0
            dd = 0.5 * a * tau * tau if tau < tp else d - 0.5 * a * (T - tau) ** 2
        return x0 + s * dd

    def _update(self, t):
        if self.move:
            self.pos = self._pos_at(t)
            if t >= self.move[0] + self.move[5]:
                self.pos = self.move[2]
                self.move = None
                self.bump_next_N = 0.0

    # ------------------------------------------------------------------ K8 (PR 675's wire list, §3.10)
    def power_lost(self, t) -> None:
        """K8 dropped: a move runs on coast_mm (the driver's capacitors running down, longer with K8's coil diode) and
        stops; the piston may sink. The controller is off: it doesn't answer until the power is back, and then it has
        no reference (WR) and refuses moves until homed."""
        if self.move:
            self._update(t)
        if self.move:
            x1 = self.move[2]
            s = 1.0 if x1 >= self.pos else -1.0
            self.pos += s * min(self.coast_mm, abs(x1 - self.pos))
        self.pos = min(max(self.pos - self.sink_mm - (self.w.piston_sink_mm if self.name == "piston" else 0.0),
                           0.0), self.travel)
        self.move = None
        self.powered = False
        self.homed = False
        self._flags = {"WR"}

    def power_back(self) -> None:
        self.powered = True

    def _alive(self) -> None:
        if not self.powered:
            raise StageNoAnswer(f"{self.name}: no answer (its power is off: K8 out)")

    def following_error_um(self):
        """The encoder's following error: the load angle of a stepper under load_N (a sinusoidal torque curve), in
        whole encoder counts, with +/-0.3 count of noise (estimate)."""
        if not math.isfinite(self.full_step_um):
            return None
        pull = self.thrust_N * self.run_current
        f = self.load_N + (self.bump_next_N if self.move else 0.0)
        load = min(f / pull, 1.0) if pull > 0 else 1.0
        if not self.move:
            load *= self.rest_fraction
        e = error_for_load(load, self.full_step_um) / self.count_um + self.w.rng.uniform(-0.3, 0.3)
        return max(round(e), 0) * self.count_um

    def home(self, wait=True):
        self._alive()
        self.move_abs(self.home_pos, self.vmax / 2, self.amax, wait=wait, _homing=True)
        self.homed = True
        self._flags.discard("WR")

    def move_abs(self, pos_mm, speed=None, accel=None, wait=False, _homing=False):
        self._alive()
        if not self.homed and not _homing:
            raise RuntimeError(f"{self.name}: not homed")
        if any(f.startswith("F") for f in self._flags):
            raise RuntimeError(f"{self.name}: fault {sorted(self._flags)}")
        pos_mm = min(max(pos_mm, 0.0), self.travel)
        v = min(speed or self.vmax, self.vmax)
        a = accel or self.amax
        x1 = pos_mm
        if self.thrust_N * self.run_current < self.load_N:     # not enough thrust: stalls where it stands
            self.w.at(self.w.clock.now() + 0.05, lambda w: self._flags.add("FS"))
            self.move = (self.w.clock.now(), self.pos, self.pos, v, a, 0.05)
            return
        if self.stall_next:                     # stalls half way and sets FS (STALLED_AND_STOPPED)
            x1 = self.pos + 0.5 * (pos_mm - self.pos)
        T = self._duration(abs(x1 - self.pos), v, a)
        self.move = (self.w.clock.now(), self.pos, x1, v, a, T)
        if self.stall_next:
            stall_t = self.move[0] + T
            self.w.at(stall_t, lambda w: self._flags.add("FS"))
            self.stall_next = False
        if wait:
            while self.busy():
                self.w.clock.sleep(0.05)

    def position(self):
        return self.pos             # (a real Zaber with its power off doesn't answer this either; the tests read it)

    def busy(self):
        return self.move is not None        # (likewise: an unpowered one is still, and the tests read it)

    def stop(self):
        self._alive()
        self._update(self.w.clock.now())
        self.move = None

    def flags(self):
        self._alive()
        return set(self._flags)

    def powered_now(self) -> bool:
        """Whether it answers (the supervisor's resume gate, before SAFETY RESET: STAGES ON pressed)."""
        return self.powered

    def clear_flags(self):
        self._alive()
        f = set(self._flags)
        self._flags = {x for x in self._flags if not x.startswith("F")}
        return f

    def set_run_current(self, fraction: float) -> None:
        self.run_current = fraction

    def planned_time(self, target, speed=None, accel=None):
        return self._duration(abs(target - self.pos), min(speed or self.vmax, self.vmax), accel or self.amax)


class SimNoEncoderAxis(SimAxis):
    """Issue 544: the used X-LSM150A recoater. No encoder, so no following error and no stall flag: a stroke whose
    force is over its (capped) thrust slips whole electrical cycles (4 full steps each) without a word, and slip_next_um
    injects a slip into the next move. Only the drift check on its home sensor (Supervisor._recoater_drift) finds it.
    pos stays the controller's count; the carriage is lost_um behind it."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.count_um = float("nan")
        self.lost_um = 0.0
        self.slip_next_um = 0.0

    def following_error_um(self):
        return None

    def move_abs(self, pos_mm, speed=None, accel=None, wait=False, _homing=False):
        self._alive()
        if not self.homed and not _homing:
            raise RuntimeError(f"{self.name}: not homed")
        pull = self.thrust_N * self.run_current
        f = self.load_N + self.bump_next_N
        if not _homing and f > pull:            # slips: one electrical cycle, more the harder it is held
            self.lost_um += 4 * self.full_step_um * max(1, round(3.0 * (f - pull) / pull + 1.0))
        if not _homing and self.slip_next_um:
            self.lost_um += self.slip_next_um
            self.slip_next_um = 0.0
        stall, self.stall_next = self.stall_next, False     # no stall detection without an encoder
        pos_mm = min(max(pos_mm, 0.0 if not _homing else -1.0), self.travel)
        v = min(speed or self.vmax, self.vmax)
        a = accel or self.amax
        T = self._duration(abs(pos_mm - self.pos), v, a)
        self.move = (self.w.clock.now(), self.pos, pos_mm, v, a, T)
        if stall:
            self.lost_um += 20 * self.full_step_um
        if wait:
            while self.busy():
                self.w.clock.sleep(0.05)

    def home(self, wait=True):
        super().home(wait=wait)
        self.lost_um = 0.0

    def power_lost(self, t) -> None:
        super().power_lost(t)
        self.lost_um = 0.0              # the controller's count is gone with its power: homed again from scratch

    def seek_home_sensor(self) -> bool:
        """The sensor's edge is where the carriage is at 0: the controller counts lost_um more (tools gotolimit home
        neg 1 0); the stage's repeatability is under 3 um (zaber.com)."""
        self.move_abs(self.lost_um / 1000.0 + self.w.rng.uniform(-0.0015, 0.0015), self.vmax / 4, self.amax,
                      _homing=True)
        return True

    def drift_um(self) -> float:
        return self.pos * 1000.0

    def cap(self, run_current: float, vmax: float) -> None:
        self.run_current = run_current
        self.vmax = min(self.vmax, vmax)


class SimHeater(HeaterZone):
    """A stand-alone PID controller (PI with anti-windup) on its own thermocouple, driving an SSR."""

    def __init__(self, world: SimWorld, name: str, kp: float, ti: float):
        self.w = world
        self.name = name
        self.kp, self.ti = kp, ti
        self.sv = 0.0
        self.running = False
        self.integ = 0.0
        self.u = 0.0
        world.zones[name] = self

    def _control(self, h):
        if not self.running or self.name in self.w.tc_open:
            self.u = 0.0                       # sensor-break action: output off
            return
        e = self.sv - self.w.tc[self.name]
        u = self.kp * e + self.integ
        if 0.0 < u < 1.0 or (u >= 1.0 and e < 0) or (u <= 0.0 and e > 0):
            self.integ += self.kp * e * h / self.ti
        self.u = min(max(u, 0.0), 1.0)

    def _output(self):
        return self.u

    def pv(self):
        return NAN if self.name in self.w.tc_open else self.w.tc[self.name]

    def set_sv(self, celsius):
        self.sv = celsius

    def run(self, on):
        self.running = bool(on)
        if not on:
            self.integ = 0.0

    def output_pct(self):
        return 100.0 * self.u


class SimIo(IoNode):
    def __init__(self, world: SimWorld):
        self.w = world
        self.out = {k: False for k in OUTPUTS}
        self.link_ok = True
        self.quiet_since = None         # since when the link has been down (SimWorld._node_watchdog)
        self.tripped = False            # the node's watchdog dropped its outputs; cleared by the next request
        self.lid_open_since = None      # the node's own look at the lid (PiIoNode.watch)
        self.pc_gone = False            # the program has exited: no more requests (the fault campaign's after-run)
        self.gas_shut = False           # it shut the gas: the PC quiet and the lid open NODE_LID_GAS_S
        world.io = self

    def _check(self):
        if not self.link_ok:
            raise ConnectionError("Pi I/O node not answering")

    def set(self, name, on):
        self._check()
        self.tripped = self.gas_shut = False
        self.out[name] = bool(on)

    def get(self, name):
        self._check()
        w = self.w
        if name in w.monitor_stuck:
            return w.monitor_stuck[name]
        loop = w.cfg.cooling.water_loop
        k6 = w.k6_energized()
        # the RS-485 input module (io-list P-10), where it is fitted (Contacts.monitored; decision 22): not answering
        # (fault injection) or not fitted, all its inputs read open and DI_OK is False, as on the real node (--no-di)
        di = w.di_ok and w.cfg.contacts.monitored
        return {
            "SAFETY_OK": w.g9se,
            # PR 675's wire list: WATER_OK and LID_CLOSED on the Pi's GPIO 2 and 3, read with or without the module
            "WATER_OK": k6 if loop else w.water_ok,     # K6's third NO (issue 490); without the loop, the head's
            #                                             flow switch alone, as before
            "LID_CLOSED": w.lid_closed,
            # issue 490: the monitor inputs (the devices' own auxiliary contacts, io-list S-18 to S-21, W-01, W-02,
            # U-01)
            "ESTOP_OK": di and w.estop_ok,
            "TUBE_CLOSED": di and w.tube_closed,
            "KEY_ON": di and w.key_on,
            "K6_RELEASED": di and loop and not k6 and not w.k6_welded,
            "PUMP_ON": di and w.pump_on and w.mains and not w.leak,   # the leak detector drops K7 with K6
            "ON_BATTERY": ((di if w.cfg.ups.signal == "relay" else w.ups_ok) and w.cfg.ups.fitted and not w.mains),
            "DI_OK": di,
            "LOW_BATTERY": w.cfg.ups.fitted and w.cfg.ups.signal == "nut" and w.ups_ok and not w.mains and w.ups_low,
            "UPS_OK": (di if w.cfg.ups.signal == "relay" else w.ups_ok) if w.cfg.ups.fitted else False,
            "LASER_PS_ACTIVE": w.laser_ps,
            "LASER_EMISSION": w.emission,
            "LASER_READY": not (w.laser_bits & ((1 << 1) | (1 << 3) | (1 << 29))),
            "LIMIT_OK": not w.cn708_tripped,
            "ROOM_O2_OK": w.room_o2_pct >= w.cfg.gas.room_alarm_pct,
            "K1_ON": self.out["HEAT_EN"] and w.estop_ok,
            "SIGN_LIT": w.g9se and w.sign_ok,   # K5 follows the G9SE's X1 (io-list S-16, S-17)
            # #426: the nozzle's differential-pressure switch, and the box pressure switch (open under +2 mbar);
            # with no loop fitted neither is wired and both read False
            "LOOP_FLOW_OK": w.blower_running and not w.loop_blocked and not w.hose_off,
            "BOX_P_OK": (w.cfg.gas.loop and not w.hose_off       # read after K4 and the switch (io-list G-12)
                         and w.room_o2_pct >= w.cfg.gas.room_alarm_pct),
        }[name]

    def temps(self):
        self._check()
        w = self.w
        t = {"window": w.window_C, "beam_tube": w.tube_C, "box_air": w.box_C, "stage": w.box_C + 3.0}
        for k in list(t):
            if k in w.tc_open:
                t[k] = NAN
        return t

    def analog(self):
        self._check()
        w = self.w
        nan = float("nan")
        return {"o2_ppm": nan if "o2_ppm" in w.loops_broken else min(w.o2_reading, w.cfg.gas.analyzer_range_ppm),
                "o2_pct": (nan if "o2_pct" in w.loops_broken or not w.cfg.gas.pct_fitted     # issue 544: G6 later
                           else w.o2_pct_reading),
                "room_o2_pct": nan if "room_o2_pct" in w.loops_broken else w.room_o2_pct,
                "h2o_fp_C": (frost_point_C(w.h2o) if w.cfg.gas.loop and "h2o_fp_C" not in w.loops_broken
                             else nan),       # the dew-point transmitter comes with the loop
                # issue 490: the SHT45 in the room and the loop SOLO's PV (NaN when not fitted or not answering)
                "room_C": w.room_C if w.cfg.cooling.room_sensor and w.sht45_ok else nan,
                "room_rh_pct": w.room_rh_pct if w.cfg.cooling.room_sensor and w.sht45_ok else nan,
                "loop_supply_C": (w.loop_supply_C if w.cfg.cooling.water_loop and w.cfg.cooling.supply_from_solo
                                  and w.loop_solo_ok else nan),
                "module_ohm": w.module_ohm}   # issue 544: the build module's ID resistor

class SimCamera(Camera):
    """The layer camera. For 'powder' it hands over a synthetic frame of the fresh spread (ftctl/spread.py) when the
    spread check is on: clean, or with a bump or a bare patch injected through world.spread_defect.

    A layer spread again after its list was cut shows what the cut lists melted as bare metal (PR 689): it lies
    about 25 um under the blade, less than a grain, so the blade leaves it uncovered. Before this the simulated
    frame of such a layer was a clean one, and the program's check of it was never tried on what the camera will
    see."""

    def __init__(self, world):
        self.w = world
        self.shots = []

    def capture(self, tag, layer):
        self.shots.append((self.w.clock.now(), tag, layer))
        sc = self.w.cfg.spread
        if tag != "powder" or not sc.enabled:
            return None
        from ..spread import synthetic_frame
        d = self.w.spread_defect
        kind = None
        if d is not None:
            kind, n = d
            self.w.spread_defect = (kind, n - 1) if n > 1 else None
        img = synthetic_frame(self.w.cfg.scan_field.area, sc, defect=kind, seed=self.w.rng.randrange(1 << 30),
                              melted=self.melted(layer))
        return dict(path=None, image=img)

    def melted(self, layer):
        """The vectors (and the part of one) the lists of this layer have melted so far: (n, 4), machine mm."""
        import numpy as np
        out = []
        for e in self.w.exposures:
            obj = e.get("obj")
            if obj is None or e.get("layer") != layer:
                continue
            m, f = (len(obj), 0.0) if e["ended"] else locate(obj, self.w.timing, e["lit_s"])
            out.append(np.array(obj.segs[:m], float).reshape(-1, 4))
            if m < len(obj) and f > 0.0:
                s = np.array(obj.segs[m], float)
                s[2:] = s[:2] + f * (s[2:] - s[:2])
                out.append(s.reshape(1, 4))
        return np.concatenate(out) if out else None


class SimRecorder(Recorder):
    """The PicoScope in the simulation: each layer's channels C (LASERON), D (the layer marker) and F (BUSY) from the
    simulated list, A (the photodiode) and E (the power monitor) following LASERON, B (AE) noise, written through the
    same file layout as hw/picoscope.py, at a coarse rate (sim_sample_us) so the tests stay fast."""

    def __init__(self, world: SimWorld, sim_sample_us: float = 1000.0):
        self.w = world
        self.dt = sim_sample_us * 1e-6
        self.file = None
        self.t_arm = None
        self.layers = []

    def open(self, path):
        from .picoscope import ScopeFile
        self.file = ScopeFile(path, self.w.cfg.recorder, sample_s=self.dt, source="simulation")

    def arm(self, layer, t):
        self.t_arm = t

    def stop(self, layer, t):
        import numpy as np
        if self.t_arm is None:
            return None
        n = max(int((t - self.t_arm) / self.dt), 1)
        tt = self.t_arm + np.arange(n) * self.dt
        on = np.zeros(n, dtype=bool)
        for t0, k, edge in self.w.markers:
            if k == layer and edge == 1:
                t1 = next((tm for tm, kk, e in self.w.markers if kk == layer and e == 0 and tm >= t0), t)
                on |= (tt >= t0) & (tt < t1)
        rng = np.random.default_rng(layer)
        chans = dict(photodiode=on * 2.0 + rng.normal(0, 0.01, n), acoustic_emission=rng.normal(0, 0.05, n),
                     laseron=on * 5.0, layer_marker=on * 5.0, power_monitor=on * 1.5, busy=on * 5.0)
        self.t_arm = None
        self.layers.append(layer)
        if self.file is None:
            return dict(samples=n, file=None)
        return self.file.write_layer(layer, tt[0], chans)

    def close(self):
        if self.file is not None:
            self.file.close()


def make_sim_machine(cfg: Config, clock, timing: dict, seed: int = 1, recorder: bool = False) -> Machine:
    """recorder: fit the simulated PicoScope (Config.recorder must say fitted too); off by default to keep tests
    fast."""
    w = SimWorld(cfg, clock, timing, seed=seed)
    m = cfg.motion
    th = cfg.thermal
    io = SimIo(w)
    if m.drive == "byu-screw":
        # issue 544 (PR 562): the BYU screw drive with swappable modules, 150 mm, homes up to a switch at its top
        # (build-modules/README.md): its home at the bottom would drive a shallow module's plate 130 mm under its well.
        # PR 510's Teensy firmware (hw/stepdir.py, firmware/steppiston) homes down, so the real backend can't run this
        # drive yet (machine.py refuses it); the simulation keeps PR 562's model. It starts where the X-VSR20A's 8.0 mm
        # would put the plate.
        piston = SimAxis(w, "piston", m.piston_travel_mm, 48.0, m.piston_accel, pos=m.piston_build_start_mm - 7.5,
                         thrust_N=100.0, load_N=23.0, home_pos=m.piston_travel_mm)
    elif cfg.stages.piston == "screw":          # issue 544: the BYU-built screw piston on its Teensy (hw/stepdir.py)
        from .stepdir import FakeController, FakeLink, StepDirAxis
        sc = replace(cfg.screw, travel_mm=m.piston_travel_mm)
        # a stream of its own: how often ftctl reads the controller (each ? draws the scale's noise) mustn't change the
        # rest of the simulated machine (issue 490 review: the latch check before a home moved the recoater's slips)
        fc = FakeController(sc, clock.now, rng=random.Random(seed * 1_000_003 + 544), pos_mm=8.0, load_N=23.0)
        fc.world = w
        w.axes["piston"] = fc
        piston = StepDirAxis(FakeLink(fc), sc, sleep=clock.sleep)
    else:
        # X-VSR20A: 100 N continuous; load = hot O-ring drag ~20 N (estimate) + plate, disc and rod ~3 N
        # issue 490: X-VSR20A-E01, 1.2192 mm a turn, 200 steps, a 500 CPR encoder (2,000 states); X-LSM150B-E03,
        # 2.4384 mm a turn, 200 steps, 200 CPR (800 states) (zaber.com)
        piston = SimAxis(w, "piston", m.piston_travel_mm, 48.0, m.piston_accel, pos=8.0, thrust_N=100.0, load_N=23.0,
                         full_step_um=6.096, count_um=0.6096)
    if cfg.stages.recoater == "X-LSM150A":      # issue 544: the used X-LSM150A, no encoder, 26 mm/s, 25 N (zaber.com)
        recoater = SimNoEncoderAxis(w, "recoater", m.recoater_travel_mm, cfg.rehome.vmax, m.recoater_accel, pos=60.0,
                                    thrust_N=25.0, load_N=5.0, full_step_um=cfg.rehome.full_step_um)
    else:
        # X-LSM150B-E03 (FT-1V: X-LSM100B-E03): 25 N continuous; load = blade and hopper drag ~5 N (estimate)
        recoater = SimAxis(w, "recoater", m.recoater_travel_mm, 104.0, m.recoater_accel, pos=60.0, thrust_N=25.0,
                           load_N=5.0, full_step_um=12.192, count_um=3.048)
    recoater.coast_mm = 3.0     # PR 675 §3.10: "a fast move runs on a few millimeters" as K8 opens (estimate)
    machine = Machine(
        scan=SimScan(w, timing),
        laser=SimLaser(w),
        piston=piston,
        recoater=recoater,
        plate=SimHeater(w, "plate", *th.pid_plate),
        block=SimHeater(w, "block", *th.pid_block),
        io=io,
        camera=SimCamera(w) if cfg.camera else None,
        world=w,
        recorder=SimRecorder(w) if recorder and cfg.recorder.fitted else None,
    )
    return machine


__all__ = ["SimWorld", "SimRecorder", "make_sim_machine", "ANALOG", "INPUTS", "OUTPUTS"]
