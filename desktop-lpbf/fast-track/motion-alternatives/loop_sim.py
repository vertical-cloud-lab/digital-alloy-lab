"""Loop simulation for issue 483, question 3: a cheap piston stage that is precise but not accurate, run open loop
or corrected by a sensor. What layer-to-layer error results over a 20 mm build?

Each layer the piston steps down t (30 um, and 15 um). The plate's true position is the nut's commanded travel plus
the stage's error terms, and a sensor reads the true position plus its own error terms. The layer thickness is the
difference between two successive true positions, so its error is

    e_k = (z_true[k-1] - z_true[k]) - t.

Three ways to run a stage:

- open: step the motor by t and trust it (the motor may lose steps; nothing reads them).
- encoder: a closed-loop stepper. Its motor encoder sees lost steps and the motor's own angle error, so those are
  corrected; the screw, nut, gearbox, compliance and drift below the motor are not seen.
- sensor: a sensor on the moving rod-end block (outside the box, beside the rod) reads the plate's travel. The
  controller creeps in from above: it moves to target + u, reads, then steps down in fine moves until the reading is
  within the tolerance of the target, and never moves up, so the nut stays on one flank. A move smaller than the
  stage's minimum incremental motion may not happen (stiction) until enough of them add up.

Stage error terms (each one labeled with where its number comes from, in STAGES below):

- lead error: a linear slope (the screw grade's per-300-mm figure) plus a once-per-turn wobble (half the per-turn
  fluctuation) plus a smooth random pitch error;
- microstep error: a sinusoid with the motor's electrical period (four full steps), its amplitude a fraction of a
  full step at the nut; a gearbox divides the full step at the nut;
- backlash and the load's sign: the drive force on the platform is S = W - f (W the lifted weight, f the seal's
  friction, which opposes the downward move). The nut sits on one flank while S keeps its sign; where |S| is under a
  dead band it floats in the gap, and where S changes sign it crosses the gap;
- compliance: S / k at the platform, so the seal friction's scatter from layer to layer moves the plate;
- thermal drift: a slow sinusoid of the stage's column (and of the sensor's mount), small per layer;
- lost steps (open loop only): a chance per move of losing one to four full steps.

Sensor error terms: resolution (quantization), noise per reading (averaged over n readings), a periodic
sub-division error (scales), and the drift of its mount.

Every number in STAGES and SENSORS is labeled published (with its source), model, or estimate. Results:
out/loop_sim.csv (every stage x sensor x layer case x seed) and out/loop_sim.md (the summary table).

Run: python loop_sim.py            (about 7 min on 4 cores; then python loop_report.py for the tables and chart)
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

BUILD_MM = 20.0          # the question: layer-to-layer error over a 20 mm build
SEEDS = 30               # Monte Carlo seeds per case


@dataclass
class Stage:
    key: str
    name: str
    lead_um: float                 # screw lead (um per screw turn)
    gear: float                    # reduction between motor and screw
    steps_rev: int                 # motor full steps per motor turn
    grade_um_300: float            # cumulative lead error per 300 mm (+-)
    wobble_pp_um: float            # lead error peak to peak within one screw turn
    pitch_rand_um: float           # smooth random pitch error, RMS
    ms_frac: float                 # microstep error amplitude, fraction of a full step at the motor
    backlash_um: float             # nut + gearbox + coupling play, at the platform
    k_n_per_um: float              # axial stiffness at the platform
    mim_um: float                  # minimum incremental motion (smallest move that reliably happens)
    p_lost: float                  # chance per open-loop move of losing 1-4 full steps
    enc_um: float = 0.0            # motor-encoder count at the platform (closed-loop stepper or servo)
    servo_sd_um: float = 0.0       # a servo's own scatter per move, 1 sigma (0 for steppers)
    sources: str = ""

    @property
    def full_step_um(self) -> float:
        return self.lead_um / (self.steps_rev * self.gear)


@dataclass
class Load:
    key: str
    name: str
    weight_n: float                # lifted weight (plate stack, rod, rod-end block)
    f_mean_n: float                # seal friction while moving (mean)
    f_sd_n: float                  # its scatter layer to layer
    dead_n: float = 1.0            # |S| under this: the nut floats in its gap
    sources: str = ""


@dataclass
class Sensor:
    key: str
    name: str
    mode: str                      # 'open', 'encoder' or 'sensor'
    res_um: float = 0.0            # resolution (quantization)
    noise_um: float = 0.0          # noise of one reading, 1 sigma
    n_avg: int = 1                 # readings averaged per check
    subdiv_um: float = 0.0         # periodic sub-division error amplitude
    period_um: float = 1000.0      # its period (scale pitch)
    drift_um_per_k: float = 0.0    # drift of the sensor's mount relative to the stage base, per kelvin
    sources: str = ""


# ---------------------------------------------------------------------------------------------------------------
# Stages. Zaber's own numbers are from its X-VSR20A-E01 page (read 2026-12-17 03:19 UTC); screw grades from THK's
# selection page as quoted in pareto/byu-built/research/stage_notes.md (C7 +-50 um/300 mm; C5 18 um/300 mm and 8 um
# per turn); the rest are estimates, labeled.
STAGES = [
    Stage("zaber_vsr20a", "Zaber X-VSR20A-E01 (reference)", lead_um=1219.2, gear=1.0, steps_rev=200,
          grade_um_300=50 * 300 / 20, wobble_pp_um=2.0, pitch_rand_um=1.0, ms_frac=0.03, backlash_um=10.0,
          k_n_per_um=20.0, mim_um=0.1, p_lost=0.0,
          sources="published: lead 1.2192 mm/rev, 200 steps, accuracy 50 um over 20 mm, repeatability < 1 um, "
                  "loaded backlash < 10 um (Zaber page). estimate: wobble, microstep fraction, stiffness, MIM"),
    Stage("ball_geared", "SFU1204 C7 ball screw, 5.18:1 geared NEMA 17", lead_um=4000.0, gear=5.18, steps_rev=200,
          grade_um_300=50.0, wobble_pp_um=12.0, pitch_rand_um=2.0, ms_frac=0.05, backlash_um=40.0,
          k_n_per_um=10.0, mim_um=0.5, p_lost=2e-3,
          sources="published: C7 +-50 um/300 mm (THK, via stage_notes.md); 4 mm lead; 5.18:1; gearbox backlash "
                  "<= 3 deg at no load (StepperOnline 17HS15-1684S-PG5 page, read 2026-12-17), up to 33 um at the "
                  "4 mm lead. estimate: wobble 12 um p-p (C5 is 8), nut play 5-10 um, stiffness, MIM, lost-step "
                  "rate"),
    Stage("ball_direct", "SFU1204 C7 ball screw, closed-loop NEMA 17 direct", lead_um=4000.0, gear=1.0,
          steps_rev=200, grade_um_300=50.0, wobble_pp_um=12.0, pitch_rand_um=2.0, ms_frac=0.05, backlash_um=15.0,
          k_n_per_um=10.0, mim_um=0.5, p_lost=2e-3,
          sources="published: C7 +-50 um/300 mm; 4 mm lead (20 um a full step); StepperOnline's closed-loop kit "
                  "1-CL42T-S05-V41 (US warehouse, read 2026-12-17), 1000-line encoder, 4000 counts a turn "
                  "(stage_notes.md), 1 um at the nut. estimate: as ball_geared, no gearbox play"),
    Stage("ball_cl_preload", "SFU1204 C7, closed-loop NEMA 17 direct, 40 N spring preload", lead_um=4000.0,
          gear=1.0, steps_rev=200, grade_um_300=50.0, wobble_pp_um=12.0, pitch_rand_um=2.0, ms_frac=0.05,
          backlash_um=15.0, k_n_per_um=10.0, mim_um=0.5, p_lost=2e-3,
          sources="as ball_direct (the US-stock closed-loop kit), with a 40 N extension spring pulling the "
                  "platform down (the load case adds it)"),
    Stage("t8_antibacklash", "T8 lead screw (4 mm lead), anti-backlash nut, NEMA 17 direct", lead_um=4000.0,
          gear=1.0, steps_rev=200, grade_um_300=150.0, wobble_pp_um=25.0, pitch_rand_um=4.0, ms_frac=0.05,
          backlash_um=8.0, k_n_per_um=3.0, mim_um=1.5, p_lost=3e-3,
          sources="estimate: rolled trapezoidal screws publish no grade here; spring nut keeps play low until the "
                  "load beats its spring; plastic nut is soft (k) and sticky (MIM)"),
    Stage("ball_geared_preload", "SFU1204 C7, geared, 40 N spring preload", lead_um=4000.0, gear=5.18,
          steps_rev=200, grade_um_300=50.0, wobble_pp_um=12.0, pitch_rand_um=2.0, ms_frac=0.05, backlash_um=40.0,
          k_n_per_um=10.0, mim_um=0.5, p_lost=2e-3,
          sources="as ball_geared, with a 40 N extension spring pulling the platform down (load case adds it)"),
    Stage("t8_preload", "T8 lead screw, anti-backlash nut, 40 N spring preload", lead_um=4000.0, gear=1.0,
          steps_rev=200, grade_um_300=150.0, wobble_pp_um=25.0, pitch_rand_um=4.0, ms_frac=0.05, backlash_um=8.0,
          k_n_per_um=3.0, mim_um=1.5, p_lost=3e-3, sources="as t8_antibacklash, with the 40 N spring"),
    Stage("thorlabs_mts50", "Thorlabs MTS50/M-Z8 + KDC101 (DC servo)", lead_um=1000.0, gear=67.49, steps_rev=200,
          grade_um_300=60.0, wobble_pp_um=2.0, pitch_rand_um=0.5, ms_frac=0.0, backlash_um=6.0, k_n_per_um=5.0,
          mim_um=0.8, p_lost=0.0, enc_um=0.029, servo_sd_um=0.3,
          sources="published (Thorlabs page, read 2026-12-17 03:18 UTC): 67.49:1 gear head, Hall encoder 29 nm, "
                  "min incremental movement 0.8 um, backlash < 6 um, bidirectional repeatability 15 um, 44 N "
                  "vertical. model: Z8-type 1 mm lead screw. estimate: lead error, wobble, stiffness, scatter "
                  "0.3 um a move (from the 0.8 um minimum move)"),
    Stage("thorlabs_counter", "Thorlabs MTS50/M-Z8 + an 8 N counter-spring lifting the rod-end block",
          lead_um=1000.0, gear=67.49, steps_rev=200, grade_um_300=60.0, wobble_pp_um=2.0, pitch_rand_um=0.5,
          ms_frac=0.0, backlash_um=6.0, k_n_per_um=5.0, mim_um=0.8, p_lost=0.0, enc_um=0.029, servo_sd_um=0.3,
          sources="as thorlabs_mts50, with a spring lifting the rod-end block by 8 N so the seal's drag always "
                  "wins and the nut pulls on one flank (estimate: spring force)"),
]
SERVO = {"thorlabs_mts50", "thorlabs_counter"}   # the motor runs its own loop: no microsteps, no lost steps

# Loads on the piston (up positive: S = W - f is the stage's force on the platform while it steps down)
LOADS = [
    Load("d40_two15", "Ø40, FT-1's two O-rings at 15 %", weight_n=4.2, f_mean_n=16.0, f_sd_n=4.0,
         sources="model: 4.2 N lifted (struct.md v2); friction 8-25 N running (struct.md 4d, estimate); "
                 "scatter 4 N (estimate)"),
    Load("d40_one15", "Ø40, one O-ring in the drawn 15 % groove", weight_n=4.2, f_mean_n=8.0, f_sd_n=2.0,
         sources="estimate: half of two O-rings' 8-25 N running drag at 15 % (struct.md 4d); 4.2 N lifted"),
    Load("d40_one10", "Ø40, one O-ring at 10 %", weight_n=4.2, f_mean_n=4.4, f_sd_n=1.5,
         sources="model: O-ring contact 22.2 N at 10 % (oring_fe.py); running friction 0.2 x 22.2 = 4.4 N "
                 "(estimate, 0.1-0.3); 4.2 N lifted"),
    Load("t3_one10", "T3, one O-ring at 10 %", weight_n=22.0, f_mean_n=4.4, f_sd_n=1.5,
         sources="model: 22.0 N of T3 stack (pareto/byu-built/checks.md); friction as d40_one10"),
]
PRELOAD_N = {"ball_geared_preload": 40.0, "ball_cl_preload": 40.0, "t8_preload": 40.0,   # pulling down adds to W
             "thorlabs_counter": -8.0}                            # a spring lifting it takes from W

# Sensors (published numbers from the sensors research where read; see sensors.csv and the README's section 3)
SENSORS = [
    Sensor("open", "none (open loop)", "open"),
    Sensor("encoder", "motor encoder only (closed-loop stepper or servo)", "encoder",
           sources="closed-loop stepper: 1000-line encoder, 4000 counts a turn (stage_notes.md); Thorlabs: 29 nm"),
    Sensor("dro_5um", "glass DRO scale, 5 um (Sino KA300 or VEVOR)", "sensor", res_um=5.0, subdiv_um=1.0,
           period_um=20.0, drift_um_per_k=0.5,
           sources="published: 5 um count, 20 um grating (Sino KA manual). estimate: 1 um sub-division error, "
                   "0.5 um/K mount drift"),
    Sensor("dro_1um", "glass DRO scale, 1 um (Sino KA300/KA500)", "sensor", res_um=1.0, noise_um=0.1,
           subdiv_um=0.5, period_um=20.0, drift_um_per_k=0.5,
           sources="published: 1 um count, 20 um grating. estimate: 0.5 um interpolation error (no cheap maker "
                   "publishes it), 0.1 um noise"),
    Sensor("dro_1um_poor", "glass DRO scale, 1 um, poor interpolation", "sensor", res_um=1.0, noise_um=0.1,
           subdiv_um=1.5, period_um=20.0, drift_um_per_k=0.5,
           sources="as dro_1um with a 1.5 um interpolation error (estimate: the case a bench check must rule out)"),
    Sensor("indicator_igaging", "digital indicator, iGaging 0.00005 in., data port", "sensor", res_um=1.27,
           noise_um=0.8, drift_um_per_k=0.7,
           sources="published: 0.00005 in. (1.27 um) count; 4-5 um accuracy claimed. estimate: 0.8 um noise"),
    Sensor("indicator_1um", "digital indicator 1 um, Mitutoyo ID-S/ID-C with SPC", "sensor", res_um=1.0,
           noise_um=0.5, drift_um_per_k=0.7,
           sources="published: 1 um count; repeatability (MPE_r) 2 um. model: noise = MPE_r / 4. estimate: "
                   "0.7 um/K (60 mm steel stem and mount)"),
    Sensor("indicator_01um", "digital indicator 0.1 um, Sylvac S_Dial WORK Nano", "sensor", res_um=0.1,
           noise_um=0.15, drift_um_per_k=0.7,
           sources="published: 0.1 um count, 0.3 um repeatability, 1.2 um max error. model: noise = half the "
                   "repeatability"),
    Sensor("length_gauge", "TTL length gauge, Heidenhain SPECTO ST 3078", "sensor", res_um=0.5, noise_um=0.2,
           subdiv_um=0.2, period_um=2.0, drift_um_per_k=0.3,
           sources="published: 2 um signal period (0.5 um counts with x4), +-0.2 um a period, 0.7 um "
                   "repeatability. model: noise 0.2 um. estimate: drift"),
    Sensor("lvdt", "LVDT probe + amplifier, Mahr Millimar P2004", "sensor", res_um=0.01, noise_um=0.05,
           drift_um_per_k=0.15,
           sources="published: 0.1 um repeatability, 0.15 um/K. model: noise = half the repeatability"),
    Sensor("magnetic_as5311", "magnetic encoder AS5311 on a 2 mm pole strip", "sensor", res_um=0.488,
           noise_um=0.3, subdiv_um=2.0, period_um=2000.0, drift_um_per_k=0.5,
           sources="published: 0.488 um counts, 2 mm pole pair (stage_notes.md). estimate: noise, 2 um "
                   "sub-division error within a pole"),
    Sensor("camera_x1", "Pi HQ camera (IMX477) at 1X, grating + fixed reference grating", "sensor",
           noise_um=0.15, n_avg=8, subdiv_um=0.05, period_um=10.0, drift_um_per_k=0.3,
           sources="published: 1.55 um pixels, 10 fps at full resolution. model: 1.55 um a pixel at 1X; "
                   "estimate: 1/10 pixel a frame (0.15 um), 8 frames (0.8 s), 0.05 um periodic error on a "
                   "100 lp/mm grating, 0.3 um/K differential drift"),
    Sensor("camera_x025", "Pi HQ camera at 0.25X (all 20 mm in view)", "sensor", noise_um=0.6, n_avg=8,
           subdiv_um=0.2, period_um=40.0, drift_um_per_k=0.3,
           sources="model: 6.2 um a pixel at 0.25X; estimate: 1/10 pixel a frame, 8 frames, 25 lp/mm grating"),
]

TOL_UM = {30.0: 0.5, 15.0: 0.5}     # creep-in stops when |reading - target| <= this (+ the sensor's resolution/2)
UNDERSHOOT_UM = 3.0                 # first move stops this far above the target
THERMAL_K = 1.0                     # slow swing of the column's temperature, +- K, period 2 h (estimate)
LAYER_S = 40.0                      # layer time (estimate), sets the drift per layer


def smooth_random(rng, x_um, rms_um, scales_um=(3000.0, 8000.0, 20000.0)):
    """A smooth random error along the screw: a few random sinusoids, scaled to rms_um."""
    if rms_um <= 0:
        return np.zeros_like(x_um)
    y = np.zeros_like(x_um)
    for L in scales_um:
        y += math.sqrt(2) * np.sin(2 * math.pi * x_um / L + rng.uniform(0, 2 * math.pi))
    return y * rms_um / math.sqrt(len(scales_um))


class World:
    """One stage with one load, one seed: the map from the nut's commanded travel to the plate's true travel."""

    def __init__(self, st: Stage, ld: Load, rng, preload_n=0.0):
        self.st, self.ld, self.rng = st, ld, rng
        self.W = ld.weight_n + preload_n
        self.slope = rng.uniform(-1, 1) * st.grade_um_300 / 300000.0
        self.ph_w = rng.uniform(0, 2 * math.pi)
        self.ph_ms = rng.uniform(0, 2 * math.pi)
        self.ph_th = rng.uniform(0, 2 * math.pi)
        self.rand_x = np.linspace(-1000, BUILD_MM * 1000 + 2000, 4000)
        self.rand_y = smooth_random(rng, self.rand_x, st.pitch_rand_um)
        self.flank = None            # +1: the nut pushes up (S > 0); -1: it pulls down (S < 0)
        self.gap_pos = 0.0           # where the platform sits in the gap, um (0 .. backlash)

    def screw_err(self, x):
        st = self.st
        e = self.slope * x + 0.5 * st.wobble_pp_um * math.sin(2 * math.pi * x / st.lead_um + self.ph_w)
        return e + float(np.interp(x, self.rand_x, self.rand_y))

    def motor_err(self, x):
        """Microstep error, in um at the platform: electrical period = 4 full steps at the motor."""
        fs = self.st.full_step_um
        return self.st.ms_frac * fs * math.sin(2 * math.pi * x / (4 * fs) + self.ph_ms)

    def settle(self):
        """The seal friction for this move and where the nut sits in its gap."""
        f = max(0.0, self.rng.normal(self.ld.f_mean_n, self.ld.f_sd_n))
        S = self.W - f
        b = self.st.backlash_um
        if abs(S) < self.ld.dead_n:
            self.gap_pos = self.rng.uniform(0, b)
            self.flank = 0
        elif S > 0:      # the platform rests on the nut: it sits at the gap's low side
            self.gap_pos = 0.0
            self.flank = 1
        else:            # the seal holds it up: the nut pulls it down, platform at the gap's high side
            self.gap_pos = b
            self.flank = -1
        return S

    def true_z(self, x_cmd, S, t_s):
        """The plate's travel down from the start (um, positive down) for a commanded nut travel x_cmd, before the
        motor's own microstep error (added by the caller where the motor runs open loop)."""
        st = self.st
        z = x_cmd + self.screw_err(x_cmd)
        z -= self.gap_pos                        # sitting high in the gap is less travel down
        z -= S / st.k_n_per_um                   # pushed up by the support force (compresses the column)
        z += THERMAL_K * 1.0 * math.sin(2 * math.pi * t_s / 7200.0 + self.ph_th)   # column ~1 um/K (estimate)
        return z


def run_case(st: Stage, ld: Load, se: Sensor, t_um: float, seed: int, trace=False):
    rng = np.random.default_rng(seed)
    pre = PRELOAD_N.get(st.key, 0.0)
    w = World(st, ld, rng, pre)
    n = int(BUILD_MM * 1000 / t_um)
    fs = st.full_step_um
    sub_ph = rng.uniform(0, 2 * math.pi)
    sens_ph = rng.uniform(0, 2 * math.pi)
    z = np.zeros(n + 1)
    x_cmd = 0.0          # the nut's commanded travel (what the controller believes, open loop)
    lost = 0.0           # travel lost to missed steps (open loop: the controller doesn't know)
    S = w.settle()
    servo = st.key in SERVO
    enc_um = st.enc_um or st.lead_um / (st.gear * (2000.0 if st.key == "zaber_vsr20a" else 4000.0))

    def inner(x):
        """The inner loop's error at the platform: a servo's scatter, or a stepper's microstep error."""
        if servo:
            return float(rng.normal(0, st.servo_sd_um)) + float(rng.uniform(-enc_um / 2, enc_um / 2))
        return w.motor_err(x)

    z[0] = w.true_z(0.0, S, 0.0) + (inner(0.0) if se.mode != "encoder" else 0.0)
    z0 = z[0]

    def read(ztrue, t_s):
        r = ztrue + se.subdiv_um * math.sin(2 * math.pi * ztrue / se.period_um + sub_ph)
        r += se.drift_um_per_k * THERMAL_K * math.sin(2 * math.pi * t_s / 7200.0 + sens_ph + 1.0)
        if se.noise_um > 0:
            r += rng.normal(0, se.noise_um / math.sqrt(se.n_avg))
        if se.res_um > 0:
            r = se.res_um * round(r / se.res_um)
        return r

    for k in range(1, n + 1):
        t_s = k * LAYER_S
        target = k * t_um
        if se.mode == "open":
            x_cmd = target
            if not servo and rng.random() < st.p_lost:
                lost += rng.integers(1, 5) * fs
            S = w.settle()
            z[k] = w.true_z(x_cmd - lost, S, t_s) + inner(x_cmd - lost)
            continue
        if se.mode == "encoder":
            x_cmd = target
            S = w.settle()
            z[k] = w.true_z(x_cmd, S, t_s) + rng.uniform(-enc_um / 2, enc_um / 2) + (
                float(rng.normal(0, st.servo_sd_um)) if servo else 0.0)
            continue
        # sensor: read where the plate is now, move down by the reading's shortfall less an undershoot, then
        # creep in from above, never moving up
        goal = z0 + target                       # the reading we want (sensor zero taken at layer 0)
        S = w.settle()                           # this layer's seal drag (and where the nut sits in its gap)
        zt = w.true_z(x_cmd, S, t_s) + inner(x_cmd)
        first = (goal - read(zt, t_s)) - UNDERSHOOT_UM
        if first > 0:
            x_cmd += first
            zt = w.true_z(x_cmd, S, t_s) + inner(x_cmd)
        tol = TOL_UM[t_um] + se.res_um / 2
        for _ in range(40):
            r = read(zt, t_s)
            err = goal - r                       # positive: not far enough down yet
            if err <= tol:
                break
            step = err * 0.8
            if step < st.mim_um:                 # stiction: a fine move under the MIM happens only partly
                step *= rng.uniform(0.0, 1.0)
            else:
                step *= 1 + rng.normal(0, 0.1)
            x_cmd += max(step, 0.0)
            zt = w.true_z(x_cmd, S, t_s) + inner(x_cmd)
        z[k] = zt
    th = np.diff(z)                              # layer thicknesses (positive: down)
    e = th - t_um
    if trace:
        return e
    return dict(rms=float(np.sqrt(np.mean(e ** 2))), p99=float(np.percentile(np.abs(e), 99)),
                max=float(np.max(np.abs(e))), cum=float((z[-1] - z0) - n * t_um), n=n)


def one_case(args):
    """All seeds of one stage x load x sensor x layer case, summarized (run in a worker process)."""
    t_um, sk, lk, ek = args
    st = next(x for x in STAGES if x.key == sk)
    ld = next(x for x in LOADS if x.key == lk)
    se = next(x for x in SENSORS if x.key == ek)
    res = [run_case(st, ld, se, t_um, seed) for seed in range(SEEDS)]
    agg = {k: float(np.mean([r[k] for r in res])) for k in ("rms", "p99", "max")}
    cum = [abs(r["cum"]) for r in res]
    return dict(layer_um=t_um, stage=sk, load=lk, sensor=ek, rms_um=round(agg["rms"], 2),
                p99_um=round(agg["p99"], 2), max_um=round(agg["max"], 2), cum_mean_um=round(float(np.mean(cum)), 1),
                cum_max_um=round(float(np.max(cum)), 1), layers=res[0]["n"], seeds=SEEDS)


def main():
    from multiprocessing import Pool
    OUT.mkdir(exist_ok=True)
    cases = [(t_um, st.key, ld.key, se.key) for t_um in (30.0, 15.0) for st in STAGES for ld in LOADS for se in SENSORS
             if not (st.key == "zaber_vsr20a" and se.key not in ("encoder", "open"))]
    with Pool() as pool:
        rows = pool.map(one_case, cases, chunksize=4)
    with open(OUT / "loop_sim.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    return rows


if __name__ == "__main__":
    rows = main()
    for r in rows:
        if r["layer_um"] == 30.0:
            print(f"{r['stage']:22} {r['load']:10} {r['sensor']:16} rms {r['rms_um']:6.2f}  p99 {r['p99_um']:6.2f}  "
                  f"max {r['max_um']:6.2f}  cum {r['cum_mean_um']:7.1f}")
