"""Shared model for the CuDED-1 motion study (issue 522): loads, gates, nozzle error and risk.

Used by options_build.py (which writes options.csv) and front.py (which scores it). Every input is either read from
the repo (the CAD's part masses), taken from a live read logged in reads.csv, or labeled an estimate here.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                     # repo root (custom-ded/pareto/subsystems/motion -> root)
G = 9.81

# ---------------------------------------------------------------------------------------------------------------
# Loads, from the CAD's part list (custom-ded/cad/out/parts.json, mass_kg by motion group)
# ---------------------------------------------------------------------------------------------------------------
def cad_loads():
    p = json.loads((ROOT / "custom-ded/cad/out/parts.json").read_text())
    parts = p["parts"] if isinstance(p, dict) else p
    by = {}
    for q in parts:
        by[q.get("motion_group")] = by.get(q.get("motion_group"), 0.0) + float(q.get("mass_kg", 0.0))
    x_payload = by.get("xy", 0.0)                                   # table top, heater stack, substrate, meter, wall
    y_payload = x_payload + by.get("y", 0.0) + by.get("flexxy", 0.0)   # + X module, Y carriage plate, X covers
    z_payload = by.get("z", 0.0) + by.get("flexz", 0.0) + 0.5 * by.get("bellows", 0.0)  # head group + half bellows
    return dict(x_payload_kg=round(x_payload, 2), y_payload_kg=round(y_payload, 2), z_payload_kg=round(z_payload, 2))


LOADS = cad_loads()
Z_ARM_M = 0.300          # the CAD's Z arm from carriage to head (custom-ded/design/parts-for-cad.md P4, M3)
X_HALF_TRAVEL_M = 0.150  # X carriage at the end of its 300 mm travel
DEPOSIT_HEIGHT_M = 0.18  # deposit point above the Y module's guide plane: substrate top 242 mm above the chamber floor
                         # (cad/README.md section 1) less the base plate and half the lower module (estimate)
Z_MOMENT_NM = LOADS["z_payload_kg"] * G * Z_ARM_M

# Gates (CuDED-1, custom-ded/design/architecture.md section 5 and parts-for-cad.md section 0)
GATE = dict(travel_mm=(300, 300, 200), payload_h_kg=LOADS["y_payload_kg"], payload_v_kg=LOADS["z_payload_kg"],
            z_moment_nm=Z_MOMENT_NM, wall_kw=0.6)

# ---------------------------------------------------------------------------------------------------------------
# Thermal drift of the X screw under the 400 C heater (first estimate; table_model.py refines it)
# ---------------------------------------------------------------------------------------------------------------
ALPHA_STEEL = 11.7e-6    # 1/K, ball or lead screw steel
SCREW_FREE_LEN_M = 0.30  # fixed bearing to nut at the far end of travel (estimate)
DT_TABLE_K = 15.0        # X carriage and screw rise over a build with no cooled plate under the heater (estimate;
                         # replaced by table_model.py's result when out/table_model.json exists)


def table_dt_k():
    f = HERE / "out" / "table_model.json"
    if f.exists():
        try:
            return float(json.loads(f.read_text())["screw_dt_k_no_cooling"])
        except (KeyError, ValueError):
            pass
    return DT_TABLE_K


def nozzle_error_um(fm, dt_k=None):
    """Variation of the deposit point's XY position over the travel and a build, um (not the constant offsets,
    which homing and a touch-off remove): repeatability + backlash + carriage roll under the moving payload x deposit
    height + screw growth under the heater."""
    if dt_k is None:
        dt_k = table_dt_k()
    rep = float(fm.get("repeatability_um", 50))
    bl = float(fm.get("backlash_um", 50))
    if fm.get("kind") == "robot":                          # arm on a pedestal: its repeatability band only
        return dict(rep=rep, backlash=bl, defl=0.0, thermal=0.0, total=round(2 * rep + bl, 1))
    k = float(fm.get("k_roll_nm_per_deg", 1000))           # N m per degree
    m_moment = LOADS["x_payload_kg"] * G * X_HALF_TRAVEL_M
    tilt_rad = math.radians(m_moment / k)
    defl = tilt_rad * DEPOSIT_HEIGHT_M * 1e6
    therm = ALPHA_STEEL * SCREW_FREE_LEN_M * dt_k * 1e6 if fm.get("kind") == "cartesian" else 0.0
    if fm.get("layout") == "gantry":                       # plate fixed: no heater under the axes
        therm *= 0.3
    return dict(rep=rep, backlash=bl, defl=round(defl, 1), thermal=round(therm, 1),
                total=round(rep + bl + defl + therm, 1))


def risk(fm):
    """1 - product of (1 - p) over the four named risks in function_metrics (all estimates, README section 4)."""
    p = 1.0
    for key in ("p_ingress", "p_thermal", "p_integration", "p_supply"):
        p *= 1.0 - float(fm.get(key, 0.0))
    return round(1.0 - p, 3)


def gates(fm, wall_kw):
    """Hard gates for CuDED-1. Returns a list of failed gate names (empty = passes)."""
    fails = []
    tx, ty, tz = fm.get("travel_mm", (0, 0, 0))
    if tx < GATE["travel_mm"][0] or ty < GATE["travel_mm"][1] or tz < GATE["travel_mm"][2]:
        fails.append("travel")
    if fm.get("kind") == "cartesian":
        if float(fm.get("payload_kg", 0)) < GATE["payload_h_kg"]:
            fails.append("table payload")
        if float(fm.get("payload_v_kg", 0)) < GATE["payload_v_kg"]:
            fails.append("Z payload")
        if fm.get("z_moment_nm") is not None and float(fm["z_moment_nm"]) < GATE["z_moment_nm"]:
            fails.append("Z moment")
    if not fm.get("fits_cuded1", True):
        fails.append("CuDED-1 layout / 0.38 m3 chamber")
    if not fm.get("step_dir", False):
        fails.append("step/dir for LinuxCNC")
    if wall_kw > GATE["wall_kw"]:
        fails.append("power")
    return fails


if __name__ == "__main__":
    print(json.dumps(dict(loads=LOADS, z_moment_nm=round(Z_MOMENT_NM, 1), gate=GATE), indent=1))
