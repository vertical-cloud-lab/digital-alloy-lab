"""The retry's own second check for G-1 (issue 663, written 2026-12-29 UTC): the powder enclosure's oxygen, worked a
different way, plus the releases that the design's own question to EHS and its gas design raise.

gas_checks.py section 1 used the closed-form well-mixed result. Here the enclosure's oxygen balance is stepped in time
(argon in, outside air in, mixture out at the same rate), so the cases with outside air come out of the same model as
the case without, and a release whose flow falls as its cylinder empties can be run too. Nothing is imported from the
repo.

Inputs, and where they were read:
- enclosure about 1,300 ft3, its air from a dehumidifier (PR 294 499a3a4 day0/cb154-facility.md:25-27);
- Provo 85.6 kPa, room at 25 C (as in gas_checks.py);
- a size-300 argon cylinder, 9.51 std m3 nameplate and 8.79 usable (argon_per_build.py's figures; std = 1 atm, 70 F);
- PR 505 59cf1d8 procedures/questions-ehs-lso.md:68, EHS-O6: "O2 would fall to about 17 % (model: 20.9 % x 37 /
  (37 + 9.5))";
- PR 506 2837a3a wiring/GAS.md:85-87: a failed-open regulator seat passes "about 950 std L/min at Cv 0.042 from
  2000 psig, model", vented through the 40 psig line relief, upstream of both argon solenoids;
- the atomizer's argon in the same room, 15 L/min on average and up to 100 while purging (day0/cb154-facility.md,
  "Argon");
- the build flows: 27 L/min (Ø40) and 86 L/min (T3), in the box at about +15 mbar.
"""
import math

P_ROOM, T_ROOM = 85.6e3, 298.15                 # Pa, K
P_BOX = P_ROOM + 1500.0
STD_TO_ROOM = 101325.0 / P_ROOM * T_ROOM / 294.26  # 1 std m3 (1 atm, 70 F) -> m3 in the enclosure
V = 1300 * 0.0283168                            # m3
CFM = 28.3168                                   # L/min per CFM
X_AIR = 20.9


def step_room(q_ar_of_t, q_air_lpm, t_end_min, dt=0.01):
    """Step the enclosure's O2 (%) with argon q_ar_of_t(t) (L/min at room conditions) and outside air q_air_lpm.

    Returns the times (min) it first falls under 19.5, 18 and 16 %, and the lowest value reached."""
    x, t, low = X_AIR, 0.0, X_AIR
    hit = {19.5: None, 18.0: None, 16.0: None}
    v_l = V * 1000.0
    while t < t_end_min:
        q_ar = q_ar_of_t(t)
        # O2 balance: outside air brings 20.9 %, the mixture leaves at x, argon brings none
        x += dt * (q_air_lpm * X_AIR - (q_air_lpm + q_ar) * x) / v_l
        t += dt
        low = min(low, x)
        for k in hit:
            if hit[k] is None and x < k:
                hit[k] = t
    return hit, low


def fmt(hit, low):
    parts = [f"under {k:g} % at {v:.1f} min" if v is not None else f"never under {k:g} %" for k, v in hit.items()]
    return "; ".join(parts) + f"; lowest {low:.1f} %"


print(f"enclosure {V:.1f} m3; 1 std m3 of argon takes {STD_TO_ROOM:.3f} m3 here")

print("\n1. A steady flow into the enclosure, over 4.7 h (the T3's layers on the bought stage)")
for label, q_box in (("Ø40 build, 27 L/min", 27.0), ("T3 build, 86 L/min", 86.0)):
    q_room = q_box * P_BOX / P_ROOM
    for cfm in (0, 5, 14, 43, 50):
        hit, low = step_room(lambda t, q=q_room: q, cfm * CFM, 282.0)
        print(f"  {label}, {cfm:>2} CFM of outside air: {fmt(hit, low)}")
print("  outside air that holds 19.5 % at steady state (13.9 L of air per L of argon):")
for label, q in (("Ø40 alone", 27.0 * P_BOX / P_ROOM), ("T3 alone", 86.0 * P_BOX / P_ROOM),
                 ("Ø40 + atomizer's 15", 27.0 * P_BOX / P_ROOM + 15.0),
                 ("T3 + atomizer's 15", 86.0 * P_BOX / P_ROOM + 15.0),
                 ("T3 + atomizer purging (100)", 86.0 * P_BOX / P_ROOM + 100.0)):
    print(f"    {label:30s} {q * 19.5 / (X_AIR - 19.5) / CFM:5.1f} CFM")

print("\n2. A whole cylinder released at once (no outside air)")
for label, std_m3 in (("nameplate 9.51 std m3", 9.51), ("usable 8.79 std m3", 8.79)):
    v_ar = std_m3 * STD_TO_ROOM
    as_written = X_AIR * 37.0 / (37.0 + std_m3)
    mixed_then_spill = X_AIR * V / (V + v_ar)
    spill_while_mixing = X_AIR * math.exp(-v_ar / V)
    print(f"  {label}: {v_ar:.2f} m3 here. EHS-O6's sum as written (std m3, no expansion): {as_written:.1f} %;"
          f" with the expansion, mixed then spilled {mixed_then_spill:.1f} %, spilled while mixing {spill_while_mixing:.1f} %")
print("  so the question to EHS should read about 15.5-16 %, not about 17 %. Under 16 % is where the usual tables put")
print("  impaired coordination and judgment; the 19.5 % alarm cannot stop a release upstream of the argon solenoids.")

print("\n3. A failed-open regulator seat venting through the 40 psig line relief (PR 506's 950 std L/min)")
q0_room = 950.0 * STD_TO_ROOM
tau = 9.51e3 / 950.0              # min: a choked seat's flow falls with the cylinder's pressure
for cfm in (0, 14, 43):
    hit, low = step_room(lambda t: q0_room * math.exp(-t / tau), cfm * CFM, 120.0)
    print(f"  {cfm:>2} CFM of outside air: {fmt(hit, low)}  (flow falls with a {tau:.0f} min time constant)")
print("  the room monitor alarms within a couple of minutes, but its relay only shuts the solenoids downstream; only")
print("  the cylinder valve stops this. Leaving at the alarm is the protection, so the alarm must be heard where people work.")

print("\n4. A faulted T3 build left flowing at 86 L/min until the cylinder is empty (G-3: the safe stop leaves it open)")
q_room = 86.0 * P_BOX / P_ROOM
t_empty = 8.79 * STD_TO_ROOM * 1000.0 / q_room   # min
for cfm in (0, 14, 43):
    hit, low = step_room(lambda t: q_room if t < t_empty else 0.0, cfm * CFM, t_empty + 1.0)
    print(f"  {cfm:>2} CFM of outside air: {fmt(hit, low)}  (cylinder empty at {t_empty:.0f} min)")
print("  with the room monitor working the argon stops at 19.5 %; this is what is left if it is not working or not wired")
