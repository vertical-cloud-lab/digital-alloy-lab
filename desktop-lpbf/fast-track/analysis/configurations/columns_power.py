"""Headline columns for power and cooling (power/results.json, from power_table.py; imported by columns_areas.py).

Machine rows assume the planned laser (L1: 400 W, 208/240 V, probably water-cooled). Laser rows put that laser on FT-1
with the T3 bed, whose own 120 V branch is the largest of the fast-track machines'.
"""
from __future__ import annotations

import columns as C

M, LZ = "machine", "laser"
BOTH = f"{M}|{LZ}"


def either(machine_metric, laser_metric):
    def g(row):
        return C.rec("power", machine_metric if row["kind"] == M else laser_metric)(row)
    return g


for name, metric, unit, meaning in [
    ("power_machine_branch_peak_A", "machine_branch_peak", "A",
     "the machine's own 120 V branch (everything but the laser and the chiller) in warm-up, every heater on, at 115 V"),
    ("power_machine_branch_held_A", "machine_branch_held", "A", "the same branch with the heaters at their held load"),
    ("power_machine_fits_15A_outlet", "machine_branch_fits_15A_outlet", "", "does that branch fit an ordinary 15 A, 120 V outlet (peak at most 15 A, held at most 12 A)"),
    ("power_heater_supply", "heater_supply", "", "the 24 V heater supply the electrical model gives this state"),
    ("power_circuits_with_planned_laser", "circuits_with_planned_laser", "", "the circuits the machine needs with the planned 400 W laser"),
    ("power_vacuum_pump_A", "vacuum_pump_current", "A", "FT-1V's rotary-vane pump: full-load current of a 1/2 hp, 115 V motor (NEC table; the nameplate wasn't read)"),
]:
    C.col(name, unit, M, meaning, C.rec("power", metric))

for name, metric, unit, meaning in [
    ("power_laser_supply", "laser_supply", "", "the supply the laser takes: 120 V, 208/240 V, or either if its label reads 100-240 V"),
    ("power_laser_current_A", "laser_current", "A", "laser current at that supply, from its rated input at power factor 0.95 (at 208 V for the 208/240 V units)"),
    ("power_laser_breaker", "laser_breaker", "", "the breaker the laser's own circuit needs (80 % continuous rule)"),
    ("power_laser_share_of_continuous_limit_pct", "laser_share_of_continuous_limit", "%", "laser current over that breaker's continuous limit"),
    ("power_laser_fits_120V_15A_circuit", "laser_fits_120V_15A_circuit", "", "would the laser alone also fit an ordinary 15 A, 120 V circuit (12 A continuous); n/a = no 120 V input"),
    ("power_two_pole_circuit_needed", "two_pole_circuit_needed", "", "does the laser need the two-pole 208/240 V circuit that CB 154's sheet did not plan"),
    ("power_chiller_needed", "chiller_needed", "", "yes, no, or probably (the model is usually water-cooled and the listing doesn't say)"),
    ("power_chiller_duty_W", "chiller_duty_full_output", "W", "heat a water-cooled laser gives its water at full output: rated input minus rated output"),
    ("power_chiller_class", "chiller_class", "", "the chiller class that covers that duty"),
    ("power_circuits_total", "circuits_total", "circuits", "circuits FT-1 needs with this laser: the laser's, the machine's own, and the chiller's if it has one"),
    ("power_what_the_room_provides", "what_the_room_provides", "", "what CB 154 has to provide for FT-1 with this laser"),
    ("power_laser_typical_input_W", "laser_typical_input", "W", "the laser's input with the beam on at its best AlSi10Mg point (150 W idle plus the rest in proportion; an estimate)"),
]:
    C.col(name, unit, LZ, meaning, C.rec("power", metric))

C.col("power_total_typical_W", "W", BOTH,
      "electrical input while building: the machine's branch, the laser at its best AlSi10Mg point and the chiller if it has one "
      "(machine rows: with the planned laser; laser rows: on FT-1 with the T3 bed)", either("total_typical_planned_laser", "total_typical"))
C.col("power_total_max_VA", "VA", BOTH, "every circuit at its rated input at once: the size of the service, not a running state",
      either("total_max_planned_laser", "total_max"))
C.col("power_heat_to_room_W", "W", BOTH, "heat released into the room while building: nearly all of the typical input",
      either("heat_to_room_typical_planned_laser", "heat_to_room_typical"))
