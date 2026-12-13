"""FT-1T3 numbers the coupled model uses, each with its source in this repo (branch claude/desktop-lpbf-fast-track).

Units: SI (m, W, K, s) unless a name says otherwise.
"""
from __future__ import annotations

# --- Bed: FT-1T3 (fast-track README "FT-1T3", cad/ft_model.py T3, control/ftctl/config.py Thermal.for_bed("t3")) ---
SETPOINT_C = 200.0            # plate and well block set point (ftctl Thermal.setpoint_C)
BOX_AIR_C = 35.0              # box air with the fan on (ftctl Thermal.ambient_C; thermal FE: 39 C at the X-LSM150B)
STAGE_C = 27.0                # X-VSR20A under the box (fast-track README 3.5: "stays at 27 C either way")
PLATE_JK = 404.0              # heater plate + substrate (ftctl for_bed("t3"), from the thermal FE)
BLOCK_JK = 616.0              # 136 x 91 x 40 mm well block (ftctl for_bed("t3"))
PLATE_HEATER_W = 200.0        # 4 x 50 W cartridges
BLOCK_HEATER_W = 200.0        # 4 x 50 W cartridges
PLATE_LOSS_WK = 31.3 / 165.0  # plate's loss at the set point, fan and argon on (thermal_t3.md MK-27 as drawn)
BLOCK_LOSS_WK = 77.2 / 165.0  # block's loss at the set point
PLATE_BLOCK_WK = 2.0          # plate to block across the 0.1 mm argon gap (thermal FE laser sweep)
PID_PLATE = (0.06, 150.0)     # (Kp as heater fraction per K, Ti s), ftctl Thermal.pid_plate
PID_BLOCK = (0.10, 400.0)     # ftctl Thermal.pid_block

# Cross-flow share of the losses (thermal_t3.json steady t3_pz0_fan_asdrawn: 21.53 W from the bed under the jet,
# gas 36.4 C at the nozzle exit, 45.1 C mean over the bed, 62.6 C out). The jet region is x +-60 mm, y -24..41 mm
# (ft_thermal.py BED_SPEC["t3"]); it covers the 112 x 51 plate (5,712 mm2) and ~2,055 mm2 of block top.
Q_BED_GAS_W = 21.53
T_BED_GAS_C = 45.1
T_NOZZLE_EXIT_C = 36.4
A_PLATE_TOP = 0.112 * 0.051
A_BLOCK_TOP_JET = 0.120 * 0.065 - 0.1122 * 0.0512
H_BED_FE = Q_BED_GAS_W / ((A_PLATE_TOP + A_BLOCK_TOP_JET) * (SETPOINT_C - T_BED_GAS_C))   # ~17.9 W/m2K, laminar flat plate

# Plate stack and bore (cad/ft_model.py T3)
PLATE_XY = (0.112, 0.051)
BORE_XY = (0.1122, 0.0512)    # 0.1 mm a side
SUB_T = 0.006                 # 6061 substrate
HP_T = 0.024                  # 6061 heater plate
SOCKET = 0.008                # rod socket depth in the heater plate
BLANKS = ((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5))   # mm, 3 x 104 x 13
BLANK_H = 0.011
A_BLANKS = 3 * 0.104 * 0.013
WELL = (0.136, 0.091, 0.040)

# Rod: 1/2 in. thin-wall 304 tube, OD 12.7, wall 0.89 mm, 76.61 mm visible below the heater plate at pz 0
# (cad/ft_model.py P rod_od, rod_wall; levels("FT-1") rod_vis)
ROD_OD, ROD_WALL, ROD_L = 0.0127, 0.00089, 0.07661

# Materials
AL6061 = dict(k=167.0, rho=2700.0, cp=896.0, alpha=23.6e-6, E=68.9e9, nu=0.33)
SS304 = dict(k=16.2, rho=7900.0, cp=500.0, alpha=17.3e-6, E=193e9, nu=0.29)
ALSI10MG = dict(k=130.0, rho=2670.0, cp=900.0, alpha=21.0e-6)   # as-built LPBF AlSi10Mg (k 110-150 W/m K)
POWDER_PACK = 0.55

# Process at 300 W (desktop-lpbf/pareto/process/out/thermal_300w.md, t3 rows; process/out/ft1t3-optics.md section 6)
LAYER_M = 30e-6
LAYERS = 367
PROCESS = {
    "AlSi10Mg": dict(E_layer=8329.0, t_cycle=4.03 * 3600 / 367, t_recoat=5.6),
    "316L": dict(E_layer=13295.0, t_cycle=5.94 * 3600 / 367, t_recoat=5.6),
}
ABSORPTIVITY = (0.3, 0.45, 0.6)
LASER_W = 300.0
OPTICS_T = 0.870              # transmission of the optics as drawn (thermal_300w.md)

# Gas (fast-track README FT-1T3 gas; analysis/out/cfd/ft1t3.md)
ARGON_LPM = 86.0
SLOT = (0.120, 0.004)
SHEAR_LIFT_PA = 0.118         # where 63 um powder starts to lift (README FT-1T3 checks)
SHEAR_LIFT_LOW_PA = 0.053     # lowest pick-up threshold quoted for 63 um AlSi10Mg (README 3.4, round 2)

# Optics (process/out/ft1t3-optics.md)
F_THETA = 0.2544
BEAM_D = 0.005
M2 = 1.1
W0 = 38.1e-6
Z_R = 3.88e-3
LAMBDA = 1.07e-6
