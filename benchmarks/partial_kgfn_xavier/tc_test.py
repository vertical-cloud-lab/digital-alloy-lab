from tc_python import *
import numpy as np
import csv

def test0():
    with TCPython() as session:
        dbs = session.get_databases()           # list of installed database short names
        print("Installed databases:")
        for d in sorted(dbs):
            print("  ", d)

        # Pick the Al database (TCAL*) for later tests and confirm elements.
        al_dbs = [d for d in dbs if d.upper().startswith("TCAL")]
        print("\nAl alloy database(s) found:", al_dbs)

def test1():
    DB = "TCAL8"  # <-- replace with the exact name from Test 0

    with TCPython() as session:
        calc = (
            session
            .select_database_and_elements(DB, ["Al", "Si", "Mg"])
            .get_system()
            .with_single_equilibrium_calculation()
            .set_condition("W(Si)", 0.10)
            .set_condition("W(Mg)", 0.004)
            .set_condition(ThermodynamicQuantity.temperature(), 573.15)  # 300 C
            .set_condition(ThermodynamicQuantity.pressure(), 1e5)
        )
        result = calc.calculate()
        phases = result.get_stable_phases()
        print("Stable phases at 300 C:", phases)
        for ph in phases:
            f = result.get_value_of(f"NP({ph})")   # moles of phase
            print(f"  {ph}: NP = {f:.4f}")

def test2():
    DB = "TCAL8"  # <-- from Test 0

    # (label, elements, weight-fraction conditions)
    CASES = [
        ("AlSi10Mg",  ["Al", "Si", "Mg"], {"Si": 0.10, "Mg": 0.004}),
        ("Al-0.5Zr",  ["Al", "Zr"],       {"Zr": 0.005}),
        ("Al-1.0Zr",  ["Al", "Zr"],       {"Zr": 0.010}),
    ]

    with TCPython() as session, open("scheil_freezing_ranges.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["alloy", "T_liquidus_C", "T_solidus_C", "freezing_range_C"])
        for label, elems, conds in CASES:
            calc = session.select_database_and_elements(DB, elems).get_system() \
                .with_scheil_calculation()
            for el, w in conds.items():
                calc = calc.set_composition_unit(CompositionUnit.MASS_FRACTION) \
                        .set_composition(el, w)
            scheil = calc.calculate()
            # Temperature vs. fraction-solid curve for the liquid:
            T, fs = scheil.get_values_grouped_by_quantity_of(
                ScheilQuantity.mole_fraction_of_all_solid_phases(),
                ScheilQuantity.temperature(),
            ).get_lines()[0].get_x(), None
            # Liquidus = first T, solidus ~= last T where solid fraction ~1:
            temps = scheil.get_values_of(ScheilQuantity.temperature())
            T_liq = max(temps) - 273.15
            T_sol = min(temps) - 273.15
            writer.writerow([label, f"{T_liq:.1f}", f"{T_sol:.1f}", f"{T_liq - T_sol:.1f}"])
            print(f"{label}: liquidus {T_liq:.1f} C, solidus {T_sol:.1f} C, "
                f"range {T_liq - T_sol:.1f} C")

def test3():
    DB = "TCAL8"  # <-- from Test 0

    with TCPython() as session, open("alzr_phase_vs_T.csv", "w", newline="") as f:
        calc = (
            session
            .select_database_and_elements(DB, ["Al", "Zr"]).get_system()
            .with_property_diagram_calculation()
            .with_axis(CalculationAxis(ThermodynamicQuantity.temperature())
                    .set_min(573.15).set_max(933.15).with_axis_type(Linear().set_max_step_size(2.0)))
            .set_condition("W(Zr)", 0.01)
            .set_condition(ThermodynamicQuantity.pressure(), 1e5)
        )
        result = calc.calculate()
        groups = result.get_values_grouped_by_stable_phases_of(
            ThermodynamicQuantity.temperature(),
            ThermodynamicQuantity.volume_fraction_of_a_phase("ALL_PHASES"),
        )
        writer = csv.writer(f)
        writer.writerow(["phase", "T_K", "volume_fraction"])
        for label, group in groups.items():
            for x, y in zip(group.get_x(), group.get_y()):
                writer.writerow([label, f"{x:.2f}", f"{y:.5f}"])
        print("Phases observed:", list(groups.keys()))


def test4():
    THERMO_DB = "TCAL8"     # <-- from Test 0
    MOB_DB    = "MOBAL"     # mobility database; confirm exact name in Test 0 list

    MATRIX = "FCC_A1"
    PRECIP = "AL3ZR"        # <-- use the exact Al3Zr/L1_2 phase label from Test 3

    with TCPython() as session, open("alzr_prisma.csv", "w", newline="") as f:
        calc = (
            session
            .select_thermodynamic_and_kinetic_databases_with_elements(
                THERMO_DB, MOB_DB, ["Al", "Zr"])
            .get_system()
            .with_isothermal_precipitation_calculation()
            .set_composition_unit(CompositionUnit.MASS_PERCENT)
            .set_composition("Zr", 1.0)
            .set_temperature(648.15)        # 375 C aging
            .set_simulation_time(3600 * 8)  # 8 h
            .with_matrix_phase(
                MatrixPhase(MATRIX).add_precipitate_phase(PrecipitatePhase(PRECIP)))
        )
        result = calc.calculate()
        time_s, mean_r = result.get_mean_radius_of(PRECIP)
        _, vol_frac    = result.get_volume_fraction_of(PRECIP)
        _, num_den     = result.get_number_density_of(PRECIP)

        writer = csv.writer(f)
        writer.writerow(["time_s", "mean_radius_m", "volume_fraction", "number_density_m-3"])
        for t, r, v, n in zip(time_s, mean_r, vol_frac, num_den):
            writer.writerow([f"{t:.1f}", f"{r:.4e}", f"{v:.5e}", f"{n:.4e}"])
        print(f"Final: r={mean_r[-1]:.3e} m, Vf={vol_frac[-1]:.3e}, "
            f"N={num_den[-1]:.3e} /m^3")

def test5():
    DB = "TCAL8"  # <-- from Test 0
    ELEMENTS = ["Al", "Mn", "Cr", "Zr"]   # quaternary — this is the database stress test

    with TCPython() as session:
        try:
            system = session.select_database_and_elements(DB, ELEMENTS).get_system()
        except Exception as e:
            print("DATABASE GAP: cannot build Al-Mn-Cr-Zr system with", DB, "->", e)
            print("This indicates the TCAl10 upgrade is required for quaternary work.")
            raise SystemExit

        batch = system.with_batch_equilibrium_calculation()
        grid, cid = [], 0
        for mn in (0.005, 0.01, 0.02):
            for cr in (0.005, 0.01):
                for zr in (0.005, 0.01):
                    batch.set_condition_for_calculation(cid, ThermodynamicQuantity.temperature(), 673.15)
                    batch.set_condition_for_calculation(cid, "W(Mn)", mn)
                    batch.set_condition_for_calculation(cid, "W(Cr)", cr)
                    batch.set_condition_for_calculation(cid, "W(Zr)", zr)
                    grid.append((cid, mn, cr, zr)); cid += 1

        print(f"Running {cid} quaternary equilibria...")
        res = batch.calculate()
        with open("almncrzr_screen.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow(["id", "Mn", "Cr", "Zr", "stable_phases"])
            for cid, mn, cr, zr in grid:
                try:
                    phases = res.get_stable_phases(cid)
                    w.writerow([cid, mn, cr, zr, ";".join(phases)])
                except Exception as e:
                    w.writerow([cid, mn, cr, zr, f"error: {e}"])
        print("Saved almncrzr_screen.csv")

test1()
