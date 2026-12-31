"""Machine parameters for FT-1, each with its source. "estimate" means nobody has measured or read it yet.

Units: mm, s, W, degrees C, L/min, ppm (O2 by volume). Frame: cad/ft_model.py (origin at the centre of the substrate's
top face at the start of a build, +X recoat direction, +Y to the back).
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field, replace
from typing import Optional, Tuple

from .modules import DRIVES, MODULES, piston_window


@dataclass
class Gas:
    box_volume_L: float = 23.5          # FT-1 gas volume measured in the CAD model (cad/README.md)
    purge_flow_Lpm: float = 20.0        # study 3.4: purge at 20 L/min
    build_flow_Lpm: float = 27.0        # study 3.4: 45 x 4 mm slot nozzle at 2.5 m/s, ~27 L/min once-through
    idle_flow_Lpm: float = 5.0          # keeps the box at +5-10 mbar while cooling (estimate)
    mixing_factor: float = 3.0          # study 3.4: real purge takes 2-5x the perfect-mixing time; mid value (estimate).
                                        # Since #493 it is used outside the start-up purge only (the cross-flow, holds, the vent)
    purge_mixing_factor: float = 0.48   # #493: the start-up purge, through G9's diffuser low on one wall with the nozzle off
                                        # and the vent at the top open (README 3.4, parts.csv G9): argon fills the box from the
                                        # floor up, 1000 ppm (box average) in 3.1 min against 6.4 min well mixed at 20 L/min
                                        # (CFD R3.3 on CAD v2, analysis/out/cfd/results.md; model, isothermal, leak-free)
    argon_o2_ppm: float = 2.0           # UHP argon, O2 <= 1-2 ppm (supplier class spec; estimate)
    floor_ppm: float = 150.0            # leak + permeation floor at the purge flow (estimate; the analyzer measures it)
    air_o2_ppm: float = 209_460.0       # dry air
    o2_start_ppm: float = 1000.0        # a layer starts only below this (EOS M 290 Al threshold, study 3.4)
    o2_trip_ppm: float = 1500.0         # a running layer is aborted above this (estimate: start threshold x 1.5)
    o2_hold_timeout_s: float = 600.0    # wait this long for O2 to come back under o2_start_ppm before a fault (estimate)
    purge_timeout_s: float = 3600.0     # start-up purge must reach o2_start_ppm within this (#493: the CFD expects ~3 min
                                        # through G9's diffuser; 33-50 min through the nozzle alone, so this covers both)
    heat_below_ppm: float = 10_000.0    # heaters may start once O2 < 1 % while the purge goes on (estimate)
    analyzer_t90_s: float = 30.0        # electrochemical trace cell, 90 % response (estimate; not in the Series 3000 sheet)
    analyzer_range_ppm: float = 10_000.0  # Alpha Omega Series 3000: ranges 0-1 ppm up to 0-10,000 ppm (datasheet)
    trace_open_below_pct: float = 1.5   # open the trace cell's sample valve only below this (keeps the cell out of air)
    deadleg_below_pct: float = 1.5      # issue 544: the tall Ø40's flush strokes start once the box is below this, so
                                        # the tube under its plate ends at the box's O2 then, not the air's
    trace_settle_s: float = 90.0        # the purge counts as done only once the cell has sampled this long (3 x
                                        # analyzer_t90_s): a cell left sealed in argon after the last vent reads low
                                        # until the box's gas reaches it (#426's second review)
    pct_t90_s: float = 15.0             # percent-range O2 transmitter on the exhaust, 0-25 % (estimate)
    # Under the $35,000 cap (issue 544) that transmitter (G6, a second OX-6 on the exhaust) waits until after the first
    # coupons (budget-35k/decisions.csv: "the lid opens after a timed air purge"). With pct_fitted False the
    # supervisor opens the trace cell on time (timed_trace_open_s), strokes the tall module's tube and starts the
    # heaters on the cell's settled reading, and vents on time (timed_vent_s), with the cell isolated.
    pct_fitted: bool = True
    trace_rise_ppm: float = 2000.0      # without it, a cell opened on time must read at least this before the purge
                                        # can end: the fastest purge shows it about 5,500 ppm (test_no_pct.py), and a
                                        # cell left sealed in argon reads tens of ppm (estimate)
    vent_margin: float = 1.5            # the timed vent runs this many times the slow-mixing time (estimate)
    air_first_ppm: float = 100_000.0    # no percent sensor: a resume's purge whose trace cell is shut starts with the box
    #                                     vented to at least this (air_first_s; Supervisor._air_first, PR 683)
    vent_flow_Lpm: float = 10.0         # slow air vent through the inlet filter after a build (estimate)
    open_o2_ppm: float = 195_000.0      # lid may open at >= 19.5 % O2 (NIST AMMT practice, study 3.7)
    room_alarm_pct: float = 19.5        # Macurco OX-6 low alarm (OSHA oxygen-deficient atmosphere)
    # #426, the recirculating loop (analysis/argon/loop.py; off = once-through as drawn). The blower moves the gas over
    # the bed; ARGON_LOW's needle valve is the bleed that always runs; ARGON, with the flowmeter set to the purge
    # flow, is the purge and the boost when O2 runs high. The vent's check valve after the HEPA lets the same out.
    loop: bool = False
    loop_flow_Lpm: float = 110.0        # the blower's flow through the nozzle: PR 397's T3 run flow
    bleed_Lpm: float = 2.0              # make-up that always runs: holds the powder's water near -45 C frost (loop.py)
    boost_on_ppm: float = 100.0         # the boost (ARGON) opens above this O2 ...
    boost_off_ppm: float = 70.0         # ... and closes below this
    boost_min_s: float = 30.0           # the boost holds each state at least this long, so sensor lag and noise can't
                                        # make it chatter (Edison's review of the loop: 30-60 s)
    boost_warn_s: float = 300.0         # a warning if the boost has run this long: a leak or a sensor fault (the
                                        # review's recovery timer; a warning, since the O2 interlock is unchanged)
    # #426: the loop's dryer (a 3A molecular-sieve column on the blower's outlet, parts.csv G11k) and its dew-point
    # transmitter (G11l, io-list G-13). The box's water is a warning, not an interlock, until A/B builds set a limit.
    h2o_warn_fp_C: float = -62.0        # frost point at the box's pressure: about 10 ppm, twice the <= 5 ppm Al LPBF
                                        # has been run at (analysis/argon/loop.py §4)
    argon_h2o_ppm: float = 3.0          # argon 5.0, supplier maximum (analysis/cfd/o2_budget.py)
    air_h2o_ppm: float = 15_000.0       # room air at 50 % RH and 22 C at Provo (estimate)
    h2o_src_mL_min: float = 0.14        # water vapor from the powder and the box during a build (loop.py: 0.06-0.36)
    dryer_out_ppm: float = 1.0          # the column's outlet (glovebox purifiers: under 0.1 ppm at best, 1-2 in service)
    blower_spinup_s: float = 5.0        # LOOP_FLOW_OK is checked this long after the blower starts (estimate)
    flow_lost_s: float = 1.0            # LOOP_FLOW_OK may drop this long before GAS_FLOW_LOST (debounce; estimate)
    purge_flow_wait_s: float = 60.0     # in the purge the flow may be missing this long (after blower_spinup_s): the
                                        # blower can't start until the argon has raised a just-vented box to +2 mbar,
                                        # since BOX_P_OK is in its relay's coil (estimate)

    def for_bed(self, bed: str) -> "Gas":
        """The defaults are the Ø40 bed's (and the Ø25's, which shares its nozzle). FT-1T3's bed (2026-12-09) runs its
        120 x 4 mm slot nozzle at 86 L/min while lasing (PR 339 §10.2; fast_track.py gas_line()) in 23.6 L of gas
        (cad/out/checks.md with FT-1T3's parts)."""
        if bed == "t3":
            return replace(self, box_volume_L=23.6, build_flow_Lpm=86.0)
        return replace(self)            # 'd40', 'd25' and the tall Ø40 ('v40', issue 544): the Ø40's nozzle and flow

    def timed_trace_open_s(self) -> float:
        """No percent sensor (pct_fitted False): seconds into the purge when the trace cell opens. The fastest purge,
        argon filling the box from the floor up through G9's diffuser (purge_mixing_factor; a stirred loop is taken
        as perfectly mixed), has brought the box to the top of the cell's range by then, so a cell that is sampling
        must read high before it falls. A perfectly mixed purge would leave about 5 % then, and study 3.4's slow one
        (mixing_factor: 3x the perfect-mixing time) about 13 %: the cell saturates for a few minutes, which costs it a
        little life, never a good reading. With the loop (#426) the simulated purge leaves it above 2 % for about 6 min,
        so fit G6 with the loop."""
        fastest = 1.0 if self.loop else self.purge_mixing_factor
        return 60.0 * math.log(self.air_o2_ppm / self.analyzer_range_ppm) * fastest * self.box_volume_L / self.purge_flow_Lpm

    def timed_vent_s(self) -> float:
        """No percent sensor: the vent's length, vent_margin x the slow-mixing time (mixing_factor: study 3.4's 3x the
        perfect-mixing time) for air coming in at vent_flow_Lpm to take the box from argon to open_o2_ppm."""
        exchanges = math.log(self.air_o2_ppm / (self.air_o2_ppm - self.open_o2_ppm))
        return 60.0 * self.vent_margin * exchanges * self.mixing_factor * self.box_volume_L / self.vent_flow_Lpm

    def air_first_s(self) -> float:
        """No percent sensor: the vent before a resume's or a take-up's purge (Supervisor._air_first): vent_margin x the
        slow-mixing time for air at vent_flow_Lpm to take the box from argon to air_first_ppm. The trace cell opened on
        time in the purge that follows then reads at least air_first_ppm / air_o2_ppm of what it reads on a purge from
        air: the fastest purge shows it about 5,500 ppm from air (trace_rise_ppm), so about 2,600 ppm from 10 % and
        3,400 ppm from the 13 % the slow-mixing vent leaves, both over trace_rise_ppm."""
        exchanges = math.log(self.air_o2_ppm / (self.air_o2_ppm - self.air_first_ppm))
        return 60.0 * self.vent_margin * exchanges * self.mixing_factor * self.box_volume_L / self.vent_flow_Lpm

    def with_loop(self, loop_L: float = 6.7) -> "Gas":
        """#426: the recirculating loop fitted: its tubes, trap, HEPA housings, cooler, blower and dryer add ~6.7 L
        of gas (analysis/argon/loop.py LOOP_EXTRA_L) that the purge has to clear with the box."""
        return replace(self, loop=True, box_volume_L=self.box_volume_L + loop_L)


@dataclass
class Thermal:
    setpoint_C: float = 200.0           # plate and well block (study 3.3)
    ambient_C: float = 35.0             # box air with the fan on the box: 9-14 K rise (study 3.5)
    # Heat capacities from the CAD sizes (cad/README.md) with 6061 at 2.70 g/cm3 and 0.896 J/(g K):
    plate_JK: float = 105.0             # plate O39.8 x 28 mm (94 g) + substrate O39.8 x 6 mm (20 g) + heaters
    block_JK: float = 460.0             # 80 x 80 x 40 mm block less the O40 bore and 7 x 44 mm slot (~513 g)
    plate_heater_W: float = 100.0       # 2 x 50 W, 24 V (McMaster 3714N36)
    block_heater_W: float = 100.0       # 2 x 50 W, 24 V
    # Loss conductances: the study's ~56 W load at 200 C (study 3.5) split by surface (estimate):
    plate_loss_WK: float = 0.03         # top face radiation + convection in argon + the rod's ~2 W (cad/README.md)
    block_loss_WK: float = 0.30
    plate_block_WK: float = 0.9         # argon (k ~0.025 W/m K at 200 C) across the 0.1 mm radial gap, 3,510 mm2
    tc_tau_s: float = 2.0               # sheathed type K in a drilled hole (estimate)
    absorptivity: float = 0.45          # of the laser energy into the plate; study 3.5 uses 0.3-0.6
    ready_band_K: float = 3.0           # heat-up is done when plate and block are within this ...
    ready_hold_s: float = 60.0          # ... for this long
    heat_timeout_s: float = 2700.0      # 45 min (estimate; the model reaches 200 C in ~15-20 min)
    dwell_band_K: float = 5.0           # next layer starts only when the plate is <= setpoint + this (PR 266 used +3 K)
    dwell_max_s: float = 600.0          # a dwell longer than this is a fault (heater stuck on, or a TC drifted)
    block_offset_K: float = 0.0         # block set point = plate set point + this during the build (study option:
                                        # -20 K moves the plate-block gap by 23.6e-6/K x 20 K x 40 mm / 2 = 9 um radial)
    soft_limit_C: float = 225.0         # supervisor's plate/block over-temperature fault (estimate)
    # audit 7 C-01 (fixes.md): monitoring thermocouples marked absent (no probe on that MCC 134 channel yet), which the
    # supervisor then doesn't read: any of "window", "beam_tube", "box_air", "stage". Its first reading otherwise stops
    # the run with TC_OPEN on an empty channel. The Jan 4 list buys the four (MON6-TC, MON6-PROBE); the stage's patch
    # has a 14-week maker lead. The plate's and the block's are the controllers' and can't be marked absent
    absent_tcs: Tuple[str, ...] = ()
    limit_C: float = 240.0              # CN708 latching limit on its own thermocouple, opens K2 (estimate)
    box_air_hold_C: float = 45.0        # hold between layers above this: Zaber stages are rated 0-50 C
    box_air_resume_C: float = 42.0
    box_air_fault_C: float = 50.0
    window_warn_C: float = 55.0         # window ring: cover-slide fouling shows here first (Edison round 2; estimate)
    window_fault_C: float = 65.0         # below stray_switch_C, so software stops first and the switch is the backstop
    beam_tube_fault_C: float = 60.0     # stray-beam sensor (study 3.7; estimate)
    stray_switch_C: float = 75.0        # bimetal temperature switches in the safety chain (estimate)
    open_plate_C: float = 60.0          # vent only below this, so hot fresh condensate meets air slowly (estimate)
    pid_plate: tuple = (0.06, 150.0)    # (Kp per K, Ti s) for the simulated controllers; the real ones autotune
    pid_block: tuple = (0.10, 400.0)

    def for_bed(self, bed: str) -> "Thermal":
        """The defaults are the Ø40 bed's. FT-1T3's (2026-12-09), from its thermal FE (analysis/out/fea/thermal_t3.md),
        with MK-27 as drawn (6061 nozzle and collector on 2 mm PEEK base plates, the insulating spacers):
        - plate stack 404 J/K (heater plate and substrate), block 616 J/K (the 136 mm block as drawn; the 132 mm block
          as first drawn held 581; the PEEK base plates decouple the nozzle and collector's 231 J/K);
        - 4 + 4 x 50 W cartridges;
        - held at 200 C with the fan and the argon on: plate 31.3 W, block 77.2 W, over 165 K to the 35 C box air
          (3 mm spacers as first modeled: 30.8 and 75.2 W);
        - plate to block ~2.0 W/K (the FE's laser sweep; the Ø40's 0.83).
        The FE's dwell rule is +10 K on the cycle mean of the blanks (5.5-11.0 h for the bars' 11 mm, MK-27 as drawn);
        the plate TC band here stays the supervisor's rule."""
        if bed == "t3":
            return replace(self, plate_JK=404.0, block_JK=616.0, plate_heater_W=200.0, block_heater_W=200.0,
                           plate_loss_WK=31.3 / 165.0, block_loss_WK=77.2 / 165.0, plate_block_WK=2.0)
        if bed == "v40":
            # issue 544, the tall Ø40 (build-modules/README.md; estimates until its thermal FE or a heat-up test): the
            # Ø39.6 plate stack as the Ø40's; the "block" is the well top (2 x 50 W) and the 150 mm tube under it, which
            # loses more down its length to the port plate; the plate's radial gap is 0.2 mm, twice the Ø40's, and the
            # plate leaves the heated top as the build goes down, so the coupling is half the Ø40's at most
            return replace(self, block_JK=750.0, block_loss_WK=0.45, plate_block_WK=0.45)
        return replace(self)


@dataclass
class Motion:
    layer_mm: float = 0.030             # process/scan_program.py CUBE_SET
    # Piston: Zaber X-VSR20A-E01, 20 mm, 48 mm/s, 100 N (zaber.com, read 2026-11-27)
    piston_travel_mm: float = 20.0
    piston_build_start_mm: float = 15.5  # plate top level with the well top (estimate: set at commissioning)
    piston_min_mm: float = 0.3
    piston_step_speed: float = 5.0      # process/scan_program.py
    piston_accel: float = 200.0         # estimate (Zaber default class)
    # Recoater: Zaber X-LSM150B-E03, 152.4 mm, 104 mm/s, 25 N (zaber.com, read 2026-12-09), in FT-1's first order since
    # 2026-12-09 (PR 339 §5.3), so FT-1 can recoat the 112 mm T3 plate. FT-1V keeps the X-LSM100B-E03: x_lsm100b().
    recoater_travel_mm: float = 152.4
    recoater_offset_mm: float = 69.95   # stage position = machine X + this. The CAD (cad/ft_model.py RC150) carries the
                                        # hopper on the carriage's center and puts mid-travel (76.2 mm) at x 6.25: 76.2 - 6.25
    park_left_x: float = -64.0          # hopper parks clear of the beam, T3 plate (cad/ft_model.py T3["park"]): the stage
    park_right_x: float = 76.5          # at 5.95 and 146.45 mm, 5.95 mm inside each end. Other beds: for_bed()
    spread_speed: float = 40.0          # forward stroke that lays the layer (process/scan_program.py; estimate)
    return_speed: float = 104.0         # the X-LSM150B-E03's maximum (104 mm/s, as the X-LSM100B-E03)
    recoater_accel: float = 1000.0      # estimate
    settle_s: float = 0.10              # after the plate step (process/scan_program.py)
    # The hopper's dose (#355, desktop-lpbf/powder-deposit.md section 8): the vibrator is pulsed and braked, not left
    # on for the whole stroke. It switches on at the left park, the stage starts dose_lead_s later, and the supervisor
    # switches it off dose_s after it switched on; the relay's NC contact then shorts the motor, which stops in 0.09 s
    # instead of coasting 0.46 s (README §4). None keeps it on for the whole stroke, as before #363 (bench check 2).
    dose_s: Optional[float] = 0.15      # T3, 12 V: 0.60 g a stroke, 2.0x a layer in the DEM; set per bed and per lot
                                        # from bench check 3 (DOSE_S below for the other beds)
    dose_lead_s: float = 0.05           # the stage starts this long after the vibrator, as in the DEM
    # #413, parked dosing (issue 388's DEM, analysis/out/configurations/README.md): with choke_s set, the hopper doses
    # standing at the left park. The vibrator pulses for dose_s and is braked, the stage waits choke_s more while the
    # heap under the slit chokes it, and the stroke runs with the vibrator off (dose_lead_s is then not used). The Ø40's
    # re-cut 1.5 mm slit lets out a dose set by the pulse length and then chokes; moving off with the vibrator still on
    # drags a sheet out of the slit. None: #355's moving pulse above (the T3).
    choke_s: Optional[float] = None
    move_timeout_margin_s: float = 5.0  # a move that takes this much longer than planned is a fault
    # Issue 544: the piston drive (modules.DRIVES) and the build modules. for_bed() sets the piston's window for the
    # bed's module (modules.piston_window) and moves to the BYU screw drive if the module needs more travel than the
    # drive has (the tall Ø40's 120 mm). The defaults above are the X-VSR20A with the shallow Ø40.
    drive: str = "x-vsr20a"
    deadleg_speed: float = 20.0         # the tall Ø40's flush strokes in the purge (modules.py; bare plate, no load)

    def stage_x(self, x_machine: float) -> float:
        return x_machine + self.recoater_offset_mm

    def for_bed(self, bed: str) -> "Motion":
        """The same stage with the hopper parks and the dose of a bed FT-1 carries (PARKS, DOSE_S, CHOKE_S: 't3',
        'd40', 'd25', 'v40'), and the piston's window for the bed's module (issue 544): the build start and the lowest
        position the plate may reach, in the drive's frame. A module that needs more travel than the drive has (the
        tall Ø40's 120 mm against the X-VSR20A's 20) takes the BYU screw drive, the only one that carries it."""
        left, right = PARKS[bed]
        mod = MODULES[bed]
        drive = self.drive if DRIVES[self.drive] >= mod.stroke_mm else "byu-screw"
        start, low = piston_window(mod, DRIVES[drive])
        return replace(self, park_left_x=left, park_right_x=right, dose_s=DOSE_S[bed], choke_s=CHOKE_S[bed],
                       drive=drive, piston_travel_mm=DRIVES[drive], piston_build_start_mm=start, piston_min_mm=low)

    def x_lsm100b(self) -> "Motion":
        """FT-1V: the X-LSM100B-E03 (101.6 mm) in the 245 mm cassette, with the Ø40 bed. The CAD puts its mid-travel
        (50.8 mm) at x 5.0 (cad/ft_model.py P['rc_x0']), so the offset is 45.8 (round 2's estimate was 48.5)."""
        return replace(self.for_bed("d40"), recoater_travel_mm=101.6, recoater_offset_mm=45.8)

    def parks_in_travel(self) -> bool:
        return all(0.0 <= self.stage_x(x) <= self.recoater_travel_mm for x in (self.park_left_x, self.park_right_x))


# Hopper parks (machine x of the hopper's center) for each bed FT-1 carries (cad/ft_model.py, CAD of 2026-12-09): the T3
# plate's (T3["park"]: the outlet 8 mm left of the plate, the blade 1.5 mm into the overflow slot) and the Ø40's (CAD
# v2), which the Ø25 sleeve shares: it sits in the Ø40 well and uses the Ø40's hopper with an insert in its outlet.
# Issue 544: the tall Ø40's MK-41 hopper is MK-08's outlet on a body 40 mm long in x (275 cm3: MK-08's 30 cm3 can't
# feed a 323 g build), so each park is 10 mm further out (build-modules/README.md); stage 28.85 and 115.45 mm.
PARKS = {"t3": (-64.0, 76.5), "d40": (-31.1, 35.5), "d25": (-31.1, 35.5), "v40": (-41.1, 45.5)}

# Vibrator on-time a spread stroke (s from switching on to the brake) for each bed, desktop-lpbf/powder-deposit.md
# section 8 (#355's DEM, 12 V):
# - t3: braked at 0.15 s the slit lays 10.8 mg/mm over the first 12 mm and then arches: 0.60 g, 2.0x a layer. A plate
#   well filled with parts needs up to ~0.6 g a layer (section 6): brake at ~0.25 s (~0.85 g by the fit) for a full plate.
# - d40, d25 (the Ø25 sleeve uses the Ø40's hopper with its outlet inserts): parked dosing (choke_s, #413). Drawn
#   until #413 with a 3.0 mm slot, which kept leaking at 78 mg/mm/s after the brake (6.0 g a stroke, ~120 layers' worth
#   at 30 um), MK-08 is re-cut to the T3's 1.5 mm slit with its lips 1.0 mm up. Parked, the slit lets out 1.4 mg/mm in
#   a 0.06 s pulse, 2.0 in 0.11 s and 3.0 in 0.3 s, then the heap under it chokes it (issue 388's DEM). The DEM of the
#   whole sequence (#413: the 0.11 s pulse, the stroke at 0.35 s with the vibrator off; analysis/out/configurations/
#   powder/dem/) gives the base AlSi10Mg lot «AL_BASE_G» g a stroke on the Ø40, «AL_BASE_LAYERS» layers' worth at 30 um
#   (lots with every diameter x 0.8 and x 1.25: «AL_LAYERS» between the three). 316L runs free through the slit, so the
#   pulse can't set its dose (the shutter, parts.csv M3s). The Ø25's outlet is 30 mm (the MK-29d inserts) over a Ø24.8
#   plate (0.019 g a 30 um layer): 0.06 s gives the base lot «AL_D25_LAYERS» layers' worth (the same run, an estimate).
# Set each bed's pulse per lot from the bench calibration (commission.dose_calibration: the doses weighed at several
# pulse lengths with the lot to be used), then confirm it with bench check 3 (dose_spread_test).
# v40: MK-41 has MK-08's slit and lips, so it starts from the Ø40's pulse; calibrate it per lot like the others.
DOSE_S = {"t3": 0.15, "d40": 0.11, "d25": 0.06, "v40": 0.11}
# The heap's choke time after the brake, parked (#413): the DEM's stage started 0.24 s after the brake (0.35 s after
# the vibrator went on), by when the arm's shaking is under 1 g and the slit has stopped. None: the moving pulse.
CHOKE_S = {"t3": None, "d40": 0.24, "d25": 0.24, "v40": 0.24}


@dataclass
class Laser:
    model: str = "IPG YLR-400-SM-EOS (Feb 2015)"
    p_max_W: float = 400.0
    analog_min_V: float = 1.0           # IPG YLR-series user guide, 24-pin table: 1-10 V = 10-100 % setpoint
    analog_max_V: float = 10.0
    min_setpoint_pct: float = 10.0
    # Setpoint % -> output W, measured with the calorimetric check on arrival; linear until then (estimate)
    calibration: tuple = ((10.0, 40.0), (100.0, 400.0))
    serial_port: str = "COM3"
    baud: int = 57600                   # 24-pin generation guide; a 2015 EOS unit may differ (measure)
    first_test_W: float = 50.0          # first powered tests ~50 W on an anodised plate off the field centre (Edison r2)

    def setpoint_pct(self, P: float) -> float:
        """Laser setpoint (% of maximum current) for P watts, interpolated in the calibration table and clamped to
        [min_setpoint_pct, 100]. P <= 0 returns 0 (the gate is off anyway). A power that is not a finite number is
        an error: NaN compares False with everything, and would come out as full power."""
        if not math.isfinite(P):
            raise ValueError(f"laser power {P!r} W is not a finite number")
        if P <= 0:
            return 0.0
        pts = sorted(self.calibration, key=lambda t: t[1])
        s = pts[-1][0]
        for (sa, pa), (sb, pb) in zip(pts, pts[1:]):
            if P <= pb:
                s = sa + (sb - sa) * (P - pa) / (pb - pa)
                break
        return min(max(s, self.min_setpoint_pct), 100.0)

    def analog_V(self, P: float) -> float:
        """Voltage on the laser's analog input for P watts (1-10 V = 10-100 %, IPG YLR-series user guide)."""
        s = self.setpoint_pct(P)
        return 0.0 if s <= 0 else self.analog_max_V * s / 100.0


@dataclass
class Scan:
    # RTC5 (manual Rev. 1.9 e): 10 us list clock; coordinates 20-bit signed in the real field; K = 2^20 / a0 bits/mm
    field_angle_rad: float = 0.35       # hurrySCAN 20/25/30 typical scan angle (optical), SCANLAB brochure
    focal_mm: float = 254.0             # LINOS F-Theta-Ronar 4401-288-000-20 (EFL 254.4 mm)
    K_bits_per_mm: float = 0.0          # 0 = 2^20 / (2 f theta); the real K comes from get_table_para(1, 1)
    x_offset_mm: float = 0.0            # lens axis to machine origin (process/optics.py; set with the burned grid)
    y_offset_mm: float = -30.0          # CAD v2: the lens axis is 30 mm toward -Y of the plate centre (ft_model P['axis_off'],
                                        # the back-reflection fix, process/README.md); field y = machine y + 30 mm
    swap_xy: bool = False               # head mounting: set at commissioning from the burned grid
    flip_x: bool = False
    flip_y: bool = False
    rtc_dir: str = r"C:\RTC5"           # RTC5OUT.out, RTC5RBF.rbf, RTC5DAT.dat (SCANLAB download portal)
    correction_file: str = r"C:\RTC5\ft1_hs25_f254.ct5"  # made with correXion from a burned grid (not yet made)
    xy2_converter_latency_s: float = 10e-6  # SCANLAB XY2-100 converter, add to both laser delays (manual p. 42)
    record_trace: bool = True           # set_trigger4: LASERON, SampleX, SampleY, ANALOG OUT1 at 10 us per layer

    def K(self) -> float:
        if self.K_bits_per_mm > 0:
            return self.K_bits_per_mm
        return 2 ** 20 / (2.0 * self.focal_mm * self.field_angle_rad)


@dataclass
class BackReflection:
    """Recipe rules that keep the plate's and the melt pool's return out of the fiber (issue 451; backref.py has the
    rules and their numbers; analysis/optics/back-reflection/README.md has the study). Checked with the scan field: on
    the recipe before the purge and on each layer as released. The lens axis is where Scan's offsets put it."""
    r_min_mm: float = 15.0              # keep-out about the lens axis: the T3 blanks start at 16 mm, the Ø40's Ø30 build
                                        # area at 15 mm; inside 14 mm a smooth melt pool can return 7-166 W to the core
    min_speed_mm_s: float = 100.0       # no parked (crawling) beam: a still beam's symmetric keyhole returns up to
                                        # 40-150 W (estimate: the keyhole must lean; LPBF marks at 500-2000 mm/s)
    direction: str = "inward"           # hatch scanned away from the axis: 'inward' (turn the recipe's hatch toward
                                        # the axis, then refuse what still breaks the rule), 'enforce' (refuse),
                                        # 'warn' (log), 'off'
    min_angle_deg: float = 90.0         # hatch at least this far from straight outward: a smooth pool's worst 29 ->
                                        # 4.1 W into the core, 32 -> 16 W into the cladding (issue 451 §10.4; a
                                        # rippled pool can return more: sim/run_pool_ripple.py)
    bare_layers: int = 1                # layers that lie on the bare plate (a sparse first layer shows the plate)
    bare_max_W: Optional[float] = None  # power cap on those layers; None: no cap (every return scales with the power)


@dataclass(frozen=True)
class ScanField:
    """Where the scan card may mark in one state, with one bed (#357's note for #356; #363).

    Frame: the scan program's, i.e. cad/ft_model.py's machine frame at the bed's top face (mm; origin at the substrate's
    top centre, +X recoat, +Y back), before Scan's offsets turn it into the card's field coordinates (field y =
    machine y + 30 mm, the lens axis being 30 mm toward -Y). The offsets don't enter the check: the field limits were
    computed in the machine frame, with the lens axis where the CAD puts it.

    Two limits, both checked on every vector's ends (both shapes are convex, so a vector with both ends inside is
    inside):
    - optics: the largest round field, centred on the bed's field, that every aperture of the state passes (the
      window, the cover-slide holder, the dump's aperture), over the process worker's range of pivot heights:
      cad/ft_checks.py field_limits() on the merged model (#363). `limit` names the aperture that sets it.
    - area: the bed itself, so a recipe for a bigger bed is refused: ("circle", d) about the field's centre, or
      ("rect", x0, x1, y0, y1) for the T3 plate's three blanks (cad/ft_model.py field_rect). None where there is no
      bed (S2: the beam goes into the dump).
    """
    state: str
    bed: Optional[str]
    d_mm: float
    limit: str
    center: Tuple[float, float] = (0.0, 0.0)
    area: Optional[tuple] = None

    def describe(self) -> str:
        a = "" if self.area is None else (f", bed Ø{self.area[1]:g}" if self.area[0] == "circle" else
                                          f", bed x {self.area[1]:g}..{self.area[2]:g}, y {self.area[3]:g}..{self.area[4]:g}")
        return (f"{self.state}{'' if self.bed is None else ' ' + self.bed}: Ø{self.d_mm:g} about "
                f"({self.center[0]:g}, {self.center[1]:g}) ({self.limit}){a}")


# cad/ft_checks.py field_limits() on the merged model (#363), the smallest over the pivot range ("field_d_max_over_
# pivot_range_mm"); the CAD pivot alone gives S2 62.2, FT-0 and the Ø40/Ø25 108.3, T3 125.3, FT-1V 54.6. Every one
# passes its bed (the Ø40 needs Ø40; the T3 blanks 104 x 45 mm, Ø113.3 round their centre).
_T3_RECT = (-52.0, 52.0, -14.0, 31.0)
FIELDS = {
    # S2: this Ø62.1 was sized for the mouth of the EKSMA dump (Ø66.3), which was not bought. It is kept as the field of
    # S2's calibration grid (PR 556's 's2cal' bed takes its diameter from here). It is NOT a limit for lists aimed into
    # the Kentek dump that was bought: its lens has a 5.4 mm clear aperture, so the power check's list needs its own
    # limit, a circle of 1 mm or less about the lens's center (FT-1 audit 1 C-08a, C-08c; the builder is on PR 508).
    ("S2", None): ScanField("S2", None, 62.1, "S2's calibration field (not the Kentek dump, which takes a circle of "
                                              "1 mm or less on the lens's center)"),
    ("FT-0", "d40"): ScanField("FT-0", "d40", 106.0, "the cover-slide holder, Ø92", area=("circle", 39.8)),
    ("FT-1", "t3"): ScanField("FT-1", "t3", 120.3, "the cover-slide holder, Ø92",
                              center=((_T3_RECT[0] + _T3_RECT[1]) / 2, (_T3_RECT[2] + _T3_RECT[3]) / 2),
                              area=("rect",) + _T3_RECT),
    ("FT-1", "d40"): ScanField("FT-1", "d40", 106.0, "the cover-slide holder, Ø92", area=("circle", 39.8)),
    ("FT-1", "d25"): ScanField("FT-1", "d25", 106.0, "the cover-slide holder, Ø92", area=("circle", 24.8)),
    # issue 544: the tall Ø40 has the Ø40's well top and field; its plate is Ø39.6 (0.2 mm under the Ø40's: the tube
    # under the box runs cooler than the plate, build-modules/README.md)
    ("FT-1", "v40"): ScanField("FT-1", "v40", 106.0, "the cover-slide holder, Ø92", area=("circle", 39.6)),
    ("FT-1V", "d40"): ScanField("FT-1V", "d40", 49.0, "the cover-slide holder, Ø44", area=("circle", 39.8)),
}


def scan_field(state: str, bed: Optional[str] = None) -> ScanField:
    """The field of a state and bed. FT-0 and FT-1V always carry the Ø40 (cad/ft_model.py); FT-1's default is the Ø40,
    as the rest of Config's defaults. S1 has no field: nothing there is meant to be marked."""
    if bed is None and state != "S2":
        bed = "d40"
    try:
        return FIELDS[(state, bed)]
    except KeyError:
        raise KeyError(f"no scan field for {state} with bed {bed!r}; known: {sorted(FIELDS, key=str)}") from None


# ---------------------------------------------------------------- issue 490: supervisor features (every-step video)
@dataclass
class Cooling:
    """The chilled-water loop as the supervisor sees it (cooling/README.md §2.4-2.5; io-list W-01 to W-04). The loop's
    trip string (flow switches 1 and 2, the tank's low-level switch, the loop SOLO's two alarms, the leak detector's
    first contact) holds K6, a force-guided relay whose two NO contacts sit in both G9SE channels: any break opens the
    laser's loops in hardware. K6's third NO is the Pi's WATER_OK and its NC is K6_RELEASED, so the Pi can tell a
    welded or miswired K6 (the two disagree). K7, the pump's contactor, is sealed in by a START button and dropped by
    STOP or the leak detector's second contact; its aux contact is PUMP_ON. K5 is the door sign's relay in io-list.csv
    (S-16), so the string relay is K6 (cooling/README.md §2.5 called it K5 until issue 490)."""
    water_loop: bool = True             # FT-1's laser (parts.csv L1) is water-cooled, and so is the head's aperture
    supply_C: float = 22.0              # the loop's set point (cooling/README.md §2.4)
    low_trip_C: float = 20.5            # the loop SOLO's alarm 1, fail-safe, in K6's string (cooling/README.md §2.5)
    high_trip_C: float = 25.5           # alarm 2, likewise
    dew_margin_K: float = 2.0           # refuse to arm with the room's dew point within this of the supply
    #                                     (cooling/README.md §2.4: "ftctl refuses to arm when the dew point is within
    #                                     2 K of the loop's supply"; IPG: water "always above dew point")
    dew_stop_K: float = 0.0             # armed, DEW_POINT once the dew point reaches the supply (a warning before)
    room_sensor: bool = True            # the SHT45 on the Pi's I2C (parts-loop.csv W29; io-list W-03)
    supply_from_solo: bool = True       # the loop SOLO's PV over Modbus (io-list W-04); without it the check takes
    #                                     the low trip, the coldest the supply can run without opening K6
    # issue 544: under the $35,000 cap the laser, the head and the dump are cooled by a TEYU CW-6000DN chiller
    # (budget-35k adds A06); the loop (L10w) is later. With the chiller the dew-point check uses its set point.
    chiller: bool = False
    chiller_C: float = 22.0             # its set point in constant-temperature mode (estimate: IPG wants 21-25 C at
    #                                     the inlet; TEYU's "intelligent" mode follows the room, so don't use it)


@dataclass
class Contacts:
    """An input per safety contact (issue 490), so a trip names the open one. Each device's own auxiliary contact,
    never a tap on the chain: a tap wire shorted to 24 V would bridge every contact upstream of it. The four 75 C
    temperature switches have no auxiliary contact; their parts' thermocouples (window ring, beam tube) name them."""
    monitored: bool = True              # the monitor inputs are wired (io-list S-18 to S-21, W-01, W-02)
    ts_near_K: float = 10.0             # a temperature switch is named when its part's thermocouple reads within this
    #                                     of Thermal.stray_switch_C (estimate: the switch and the thermocouple sit a
    #                                     few mm apart on the same part)


@dataclass
class Stroke:
    """Per-stroke load check from the stages' encoders (issue 490; reliability causes P1 and R2). The Zaber
    controllers can't read their motor current (Zaber ASCII protocol manual: "No firmware 7.xx controllers support
    reading the current draw"), but both stages have encoders (X-VSR20A-E01: 500 CPR; X-LSM150B-E03: 200 CPR,
    zaber.com), and encoder.pos.error = pos - encoder.pos is the stepper's load angle: under a load F it lags by
    asin(F / F_pullout) of a quarter electrical cycle, one full step at pull-out. load = sin(err / full_step * 90 deg)
    is that fraction (ftctl/stroke.py). Fines in the piston's 0.1 mm gap show as a rise over the build; a blade hitting
    a curled part as one recoater stroke over warn_load."""
    enabled: bool = True
    warn_load: float = 0.5              # a warning above half the pull-out force (estimate)
    stop_load: float = 0.85             # STROKE_LOAD above this: the stall (FS) is near (estimate)
    stop_on_warn: Tuple[str, ...] = ("recoater",)   # these axes stop at warn_load: the blade's drag doesn't creep up,
    #                                                 so a stroke at half the stage's force has hit something
    rise_load: float = 0.2              # a warning when the median of the last baseline_strokes strokes is this much
    #                                     over the build's first ones (the piston's drag creeping up: vacuum the gap)
    baseline_strokes: int = 5
    check_current: float = 0.5          # the start-up's margin stroke: the piston's up-stroke to the build start at
    #                                     this fraction of its run current must not stall (drag under ~50 N of 100 N)


@dataclass
class SpreadCheck:
    """The layer camera's frame of each fresh spread, checked for bumps and bare patches (spread.py; issue 490).
    The frame reaches the check binned to px_mm. center_px is where the machine's origin (the bed's center) falls
    in it; set both at commissioning from a frame of the bare plate. The bed's outline is the scan field's area."""
    enabled: bool = True
    px_mm: float = 0.1                  # mm a pixel after binning (the HQ camera with the 16 mm lens sees about
    #                                     0.015 mm a pixel on the Ø40: binned by ~6; estimate until a frame is taken)
    center_px: Optional[Tuple[float, float]] = None   # (row, col) of the bed's center; None: the frame's center
    edge_mm: float = 1.0                # the bed's outer ring left out (the well's edge, the wiper's shadow)
    bump_sigma: float = 6.0             # a bump: the flat-fielded frame off its median by this many robust sigmas
    bare_texture: float = 0.45          # a bare patch: local texture under this x the powder's (smooth metal)
    bump_max_mm2: float = 0.3           # pass marks (estimates: set them from the first builds' frames)
    bare_max_mm2: float = 1.5
    respreads: int = 1                  # bare patches: re-spread this many times before holding (bumps never: the
    #                                     blade would hit them)
    melted_mm: float = 0.5              # a layer picked up after a hold: the frame within this of what was melted
    #                                     before the cut is left out of the check (it stays bare; PR 689; estimate)


@dataclass
class Hold:
    """Hold and resume (issue 490; reliability/maintenance-plan.md "If the build is held"). After a fault in Hold.codes
    during the layer loop the build is held, not ended: the list stopped, EMOFF, the stages stopped, the argon on
    (the idle flow), the heaters on while the box O2 is under heat_max_ppm. A person clears the fault, looks at the
    last camera frame and asks for the resume, then turns the key off and on and presses SAFETY RESET at the machine
    (within gate_timeout_s): nothing moves, heats or emits before that. The supervisor then purges back under
    o2_start_ppm, heats, homes the recoater hot (the piston only if it lost its reference, and then with the scale's
    zero kept: Supervisor.home_stages, PR 689), asks for LASER START by hand, and redoes the interrupted layer from
    its spread (the plate at that layer's height; only what the cut list hadn't melted is marked again). A fault in
    the dwell after a layer's scan goes on with the next layer. The layer and the pause go
    in the log and the summary: keep held builds out of fatigue tests unless the mark is machined away.
    Off by default until the first builds and the LSO's and EHS's review: then every fault ends the build, as before."""
    enabled: bool = False
    codes: Tuple[str, ...] = ("INTERLOCK_OPEN", "COOLING_FAULT", "DEW_POINT", "LASER_FAULT", "SCANNER_FAULT",
                              "RTC_ERROR", "O2_HIGH", "O2_TIMEOUT", "IO_LINK_LOST", "INTERNAL_ERROR", "POWER_LOST",
                              "STROKE_LOAD", "SPREAD_CHECK", "OPERATOR_HOLD", "GAS_FLOW_LOST")
    timeout_s: float = 36_000.0         # 10 h: AlSi10Mg paused 1-10 h kept its properties, 16 h did not (Moser et al.
    #                                     2024, reliability/maintenance-plan.md); then HOLD_TIMEOUT ends the build
    heat_max_ppm: float = 10_000.0      # heaters stay on in a hold only under 1 % O2 (Gas.heat_below_ppm's rule)
    max_per_layer: int = 2              # a third hold on the same layer ends the build
    state_file: bool = True             # <name>-state.json after every layer: `python -m ftctl resume` from it
    link_wait_s: float = 300.0          # the Pi lost in a hold: wait this long for it (its service restarts) before
    #                                     ending the build (estimate)
    poll_s: float = 1.0                 # the hold's poll period
    gate_timeout_s: float = 900.0       # a resume asked for must be finished at the machine within this (the key off
    #                                     and on, then SAFETY RESET), or the build stays held (estimate)
    lid_gas_s: float = 120.0            # decision 20 (c), c38-fable-check §4: once the lid has been open this long in a
    #                                     hold (all its openings together), the argon and the trace sample shut until
    #                                     it is closed: not hours of argon into the room. A lid lifted for a look keeps
    #                                     the box inert (estimate: 2 min of the 5 L/min idle flow is 10 L)


@dataclass
class Ups:
    """A UPS on the controls (issue 490; reliability F1; the Eaton 5PX1500RTG2 drawn for PR 266). It carries the PC,
    the Pi, the 24 V control supply (G9SE, relays, valves, both O2 instruments, the SOLOs) and the stages' 48 V
    supply; not the laser, the heater supply or the loop's pump. Its on-battery relay contact is the Pi's ON_BATTERY
    (io-list U-01). control/README.md §14.2 has the load and the runtime."""
    fitted: bool = False
    signal: str = "nut"                 # "nut": the UPS's USB into the Pi, read by NUT (hw/nut.py; free, and it gives
    #                                     LOW_BATTERY too); "relay": the Industrial Relay Card-MS's contact into the
    #                                     input module's input 8 (about $760-1,200, US retailers, search 2026-12-17)
    shutdown_after_s: float = 600.0     # on battery this long: write the state file and end the build so the PC can
    #                                     shut down cleanly (estimate: inside the 5PX1500's runtime at the controls'
    #                                     load, ~18 min at their 640 W maximum by a model, §14.2); LOW_BATTERY ends it
    #                                     sooner


@dataclass
class Recorder:
    """The PicoScope 4824A's acquisition of each layer (hw/picoscope.py; io-list P-07 to P-09, R-02, R-03, R-05).
    Channels: A photodiode, B acoustic emission, C LASERON, D the layer marker, E the laser's power monitor, F BUSY.
    Streams from pre_s before the list starts to post_s after it ends, into <name>-scope.h5, one group a layer."""
    fitted: bool = True
    sample_us: float = 1.0              # 1 MS/s a channel (AE runs to 400 kHz; 6 channels x 1 MS/s inside the 4824A's
    #                                     20 MS/s shared streaming, io-list P-09)
    pre_s: float = 0.05
    post_s: float = 0.05
    channels: Tuple[Tuple[str, str, str, float], ...] = (
        ("A", "photodiode", "DC", 10.0),        # PDA36A2: 0-10 V into Hi-Z (io-list P-07)
        ("B", "acoustic_emission", "AC", 2.0),  # R15I-AST through the DCPL2 (P-08): +/-2 V (estimate)
        ("C", "laseron", "DC", 5.0),            # TTL (R-03)
        ("D", "layer_marker", "DC", 5.0),       # TTL (R-02)
        ("E", "power_monitor", "DC", 5.0),      # 0-5 V (L-06)
        ("F", "busy", "DC", 5.0),               # TTL (R-05)
    )
    max_layer_s: float = 60.0           # the buffers hold a list this long


@dataclass
class Stages:
    """Which stages FT-1 has. The default is the Zaber pair this package was written for (X-VSR20A-E01 piston,
    X-LSM150B-E03 recoater), now the later upgrade. Under the $35,000 cap (issue 544, budget-35k/README.md "Motion")
    FT-1 is built with the BYU-built screw piston ("screw": ScrewPiston, hw/stepdir.py) and a used X-LSM150A recoater
    (no encoder: Rehome). Config.now_set() picks these."""
    piston: str = "X-VSR20A"            # or "screw"
    recoater: str = "X-LSM150B"         # or "X-LSM150A"


@dataclass
class ScrewPiston:
    """The BYU-built screw piston (issue 435; pareto/byu-built/research/stage_notes.md; budget-35k adds A07-A16): an
    SFU1204 C7 ball screw (4 mm lead) on BK10/BF10 supports and two MGN12H rails, a closed-loop NEMA 17 (1000-line
    encoder) on a StepperOnline CL42T V4.1 driver, inductive home (bottom) and over-travel (top) switches, and an AS5311
    magnetic scale (1 mm poles) on the platen. A Teensy 4.1 (A11) makes the step and direction pulses and reads the
    switches, the driver's alarm and the scale; ftctl talks to it over USB serial (hw/stepdir.py; its firmware is in
    control/firmware/steppiston/). The driver's own loop holds the motor on its encoder and raises ALM on a position
    error it can't correct (a jam or a stall); the scale on the platen is the step-to-step check of the whole drive."""
    lead_mm: float = 4.0                # SFU1204 (stage_notes.md)
    pulses_per_rev: int = 4000          # CL42T pulses a turn (its DIP switches): 1 um a pulse on the 4 mm lead, the
    #                                     encoder's 4000 counts a turn (estimate: set at commissioning)
    vmax: float = 10.0                  # mm/s: 150 rpm (estimate)
    amax: float = 100.0                 # mm/s2 (estimate)
    home_speed: float = 2.0             # mm/s, the first approach to the home switch (estimate)
    home_slow: float = 0.2              # mm/s, the second approach after backing off (estimate)
    home_backoff_mm: float = 1.0        # (estimate) the switch repeats to 0.10 mm (AutomationDirect DW spec sheet)
    home_repeat_um: float = 100.0       # the band the home switch trips in: 0.10 mm by its spec sheet, three 30 um
    #                                     layers. Measure it at commissioning (home 20 times, read the scale each
    #                                     time: ftctl's home_reference) and set it. The simulation draws each home
    #                                     from this band
    rehome_blind_um: float = 10.0       # a home in the middle of a build whose scale zero was lost (the Teensy reset,
    #                                     no scale) puts the plate back only as well as the switch repeats: accepted
    #                                     only if home_repeat_um is at most this, a third of a 30 um layer (PR 689)
    shift_max_um: float = 300.0         # a mid-build home that kept the scale's zero and tripped further than this
    #                                     from it (three times the band): the switch has moved or the scale has
    #                                     slipped, and the build ends for a look (estimate)
    travel_mm: float = 20.0             # the Ø40 bed's stroke; T3 needs about 85 mm (budget-35k/README.md)
    thrust_N: float = 294.0             # usable thrust on the 4 mm lead (budget-35k/README.md, a model)
    stiffness_N_um: float = 20.0        # the drive from motor to platen, axially (estimate: the jaw coupler's wind-up
    #                                     dominates); the simulation's scale lag is load / stiffness
    scale: bool = True                  # the AS5311 fitted (A16)
    scale_count_um: float = 2000.0 / 4096   # AS5311: a 2 mm pole pair in 4096 counts, 0.488 um (ams data sheet)
    warn_um: float = 4.0                # the scale behind the pulses by this much in a stroke: a warning (estimate:
    #                                     about 80 N at stiffness_N_um, 3.5 x the O-rings' hot drag)
    stop_um: float = 10.0               # STROKE_LOAD: about 200 N, two thirds of the usable thrust, before the driver's
    #                                     alarm (estimate; set both from the drive's measured stiffness)
    watchdog_s: float = 2.0             # the controller stops the pulses if the PC is silent this long in a move
    port: str = "/dev/ttyACM0"          # the Teensy's USB serial on the PC (or on the Pi, through the Pi node)


@dataclass
class Rehome:
    """The used Zaber X-LSM150A recoater (issue 483's option H; budget-35k/README.md "Motion"): no encoder, so a lost
    step isn't seen when it happens. Every every_layers layers, and before the re-home of a resume, the supervisor
    sends the stage to its Hall home sensor without resetting its position (Zaber ASCII `tools gotolimit home neg 1
    0`: retract to the sensor's edge, no position update). Where the controller thinks the sensor is, against where
    the last home put it, is what the stage lost since; then it homes. Its run current is capped, so a blade that
    meets a curled part slips steps instead of pushing it over, and its speed is the stage's 26 mm/s."""
    every_layers: int = 5               # "every few layers" (budget-35k/README.md; estimate)
    warn_um: float = 6.1                # a warning: half the least a slip loses (one electrical cycle, four full
    #                                     steps, 12.2 um), twice the sensor's repeatability (under 3 um, zaber.com), so
    #                                     every slip warns and the noise doesn't (estimate; it was 12.2 um, which a
    #                                     one-cycle slip crossed only when the noise read high: issue 490 review)
    stop_um: float = 50.0               # STROKE_LOAD: the stage's unidirectional accuracy, 50 um (zaber.com)
    run_current: float = 0.6            # the cap, a fraction of the stage's run current (estimate: the lowest at which
    #                                     commissioning's strokes lose nothing, plus margin; commission.py)
    vmax: float = 26.0                  # mm/s: the X-LSM150A's top speed (zaber.com, read 2026-12-17)
    full_step_um: float = 3.048         # 0.6096 mm a turn, 200 steps (zaber.com)


@dataclass
class Config:
    gas: Gas = field(default_factory=Gas)
    thermal: Thermal = field(default_factory=Thermal)
    motion: Motion = field(default_factory=Motion)
    laser: Laser = field(default_factory=Laser)
    scan: Scan = field(default_factory=Scan)
    poll_s: float = 0.05                # supervisor's poll period while waiting (real time)
    sample_s: float = 1.0               # log period of the slow channels
    overlap_heat_with_purge: bool = True
    argon_low_in_dwell: bool = True     # cross-flow only while recoating and scanning; the low flow holds the box in dwells
    flow_settle_s: float = 2.0          # main flow back on this long before a scan that follows a dwell (estimate)
    # #426: once-through, low flow whenever the laser is off, every layer: the main flow stays on scan_hold_s after
    # each scan (the plume), drops to ARGON_LOW through the recoat, and is back layer_settle_s before the next scan.
    # fast_track.py's argon count assumes this; off by default until a build shows the sheet is back in time.
    argon_low_between_scans: bool = False
    scan_hold_s: float = 0.3            # estimate
    layer_settle_s: float = 0.5         # the nozzle's plenum refills in well under 0.1 s at 110 L/min (estimate)
    # Issue 544 (build-modules/README.md, section D): the scan starts at least this long after the spread stroke ends,
    # so the frame's head-to-bed mode, rung by the recoater's stop, has died down: at 33.7 Hz and 2 % damping 0.3 s
    # leaves about a quarter of the ring (about 1 µm). Set it from the tap test's measured mode and damping.
    scan_settle_s: float = 0.3
    camera: bool = True
    vent_after_build: bool = True
    # The lit door sign (parts.csv S7, S8; io-list S-16, S-17) is optional since 2026-12-13: the machine is Class 1
    # in operation and the interlock chain doesn't depend on the sign. With it fitted, the supervisor won't arm, and
    # stops a build, while it is dark (DOOR_SIGN_DARK); without it, SIGN_LIT is not read.
    door_sign: bool = False
    scan_field: ScanField = field(default_factory=lambda: scan_field("FT-1", "d40"))   # ScanField; for_bed, for_state
    backref: BackReflection = field(default_factory=BackReflection)   # issue 451: keep-out, no parked beam, direction
    # issue 490: the every-step video's supervisor features
    cooling: Cooling = field(default_factory=Cooling)
    contacts: Contacts = field(default_factory=Contacts)
    stroke: Stroke = field(default_factory=Stroke)
    spread: SpreadCheck = field(default_factory=SpreadCheck)
    hold: Hold = field(default_factory=Hold)
    ups: Ups = field(default_factory=Ups)
    recorder: Recorder = field(default_factory=Recorder)
    # issue 544 (the $35,000 cap): which stages, and the two the cap buys
    stages: Stages = field(default_factory=Stages)
    screw: ScrewPiston = field(default_factory=ScrewPiston)
    rehome: Rehome = field(default_factory=Rehome)

    def now_set(self) -> "Config":
        """FT-1 as bought under the $35,000 hardware cap (issue 544; budget-35k/README.md): the BYU-built screw
        piston and the used X-LSM150A recoater (spreading at its 26 mm/s, not the powder studies' 40 mm/s); no layer
        camera (MON1) and no PicoScope (MON8), so no spread check and no per-layer traces; the TEYU CW-6000DN chiller
        in place of the chilled-water loop (L10w); no room SHT45 (B0334, bought with the loop), no input module for the
        contacts' monitor inputs (io-list P-10) and no UPS. Each is a later line; fit one and turn its flag back on."""
        mo = replace(self.motion, spread_speed=min(self.motion.spread_speed, self.rehome.vmax))
        return replace(self, stages=Stages(piston="screw", recoater="X-LSM150A"), motion=mo, camera=False,
                       spread=replace(self.spread, enabled=False), recorder=replace(self.recorder, fitted=False),
                       cooling=replace(self.cooling, water_loop=False, chiller=True, room_sensor=False),
                       contacts=replace(self.contacts, monitored=False), ups=replace(self.ups, fitted=False))

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=1, default=str)

    def for_bed(self, bed: str) -> "Config":
        """FT-1 with one of its beds ('t3', 'd40', 'd25', 'v40'): the gas, the heat, the hopper's parks and dose, the
        piston's window for the bed's module (modules.py), and the scan field."""
        return replace(self, gas=self.gas.for_bed(bed), thermal=self.thermal.for_bed(bed),
                       motion=self.motion.for_bed(bed), scan_field=scan_field("FT-1", bed))

    def with_loop(self) -> "Config":
        """#426: the same machine with the recirculating loop fitted (Gas.with_loop)."""
        return replace(self, gas=self.gas.with_loop())

    def for_state(self, state: str, bed: Optional[str] = None) -> "Config":
        """A state other than FT-1's default: 'FT-1' with a bed is for_bed(bed); 'FT-1V' is the X-LSM100B with the
        Ø40 and its own field; 'FT-0' and 'S2' change only the scan field (single tracks on the Ø40, and the beam into
        the dump)."""
        if state == "FT-1":
            return self.for_bed(bed or "d40")
        if state == "FT-1V":
            return replace(self.for_bed("d40"), motion=self.motion.x_lsm100b(), scan_field=scan_field("FT-1V", "d40"))
        return replace(self, scan_field=scan_field(state, bed))


P_BOX_KPA = 86.6                        # Provo's 85.6 kPa plus the box's ~+10 mbar (fast_track.P_PROVO_KPA)


def frost_point_C(ppm: float, p_kpa: float = P_BOX_KPA) -> float:
    """Frost point of ppm(v) water at p: Magnus over ice (Alduchov & Eskridge 1996), within 0.1 C of
    analysis/argon/loop.py's Murphy & Koop line at -80 to -40 C."""
    a = math.log(max(ppm, 1e-6) * 1e-6 * p_kpa * 1000.0 / 611.15)
    return 272.55 * a / (22.452 - a)


def ppm_at_frost_point(fp_C: float, p_kpa: float = P_BOX_KPA) -> float:
    """The inverse: ppm(v) of water whose frost point at p is fp_C."""
    return 611.15 * math.exp(22.452 * fp_C / (272.55 + fp_C)) / (p_kpa * 1000.0) * 1e6


def perfect_mixing_minutes(gas: Gas, target_ppm: float, flow_Lpm: float | None = None) -> float:
    """Ideal flow-purge time from air to target (the study's table): ln(C0/C) volume changes."""
    q = flow_Lpm or gas.purge_flow_Lpm
    return math.log(gas.air_o2_ppm / target_ppm) * gas.box_volume_L / q
