#!/usr/bin/env python3
"""Generate the synthetic potentiostat exports for the rrde-catalyst task.

Not part of files/. Ground truth used here:
  Run A (2026-10-28, station 1): tip RRDE-1, disk 0.2472 cm2, N = 0.372,
      reference RE-1 Ag/AgCl (sat. KCl), E(RHE) = E(ref) + 0.267 V.
  Run B (2026-12-15, station 2): tip RRDE-3, disk 0.1963 cm2, N = 0.249,
      reference SCE-3, E(RHE) = E(ref) + 0.302 V.
  Same ink recipe and 15 uL (0.150 mg) on both, so loading is 0.607 vs 0.764 mg/cm2.
  The catalyst itself did not change. Higher loading in run B raises the kinetic
  current by (0.764/0.607)**0.6 and lowers the peroxide fraction by (0.607/0.764)**1.5.
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "files", "fenc14_rrde", "exports")
random.seed(20261215)

E_START, STEP, NPTS = 0.780, -0.005, 201
E_REF = [round(E_START + i * STEP, 3) for i in range(NPTS)]
TIME = [float(i) for i in range(NPTS)]          # 5 mV/s, one point per 5 mV

JL4 = 5.75     # mA/cm2, 4-electron limiting current density, 1600 rpm
B = 0.085      # V/dec, apparent Tafel slope
E_HALF_REF = 0.802
MASS_MG = 0.150

RUNS = {
    "A": dict(area=0.2472, N=0.372, off=0.267, Ru=24.6, ring_bg=0.00018, n2_o2=0.004),
    "B": dict(area=0.1963, N=0.249, off=0.302, Ru=27.1, ring_bg=0.00026, n2_o2=0.006),
}
LOAD_A = MASS_MG / RUNS["A"]["area"]


def x_peroxide_A(E):
    """Molar fraction of O2 reduced to H2O2 at the run-A loading."""
    if E <= 0.80:
        return 0.020 + 0.022 * (0.80 - E) / 0.70
    return 0.020 + 0.030 * (E - 0.80) / 0.15


def model(run, E_rhe_interface):
    p = RUNS[run]
    load = MASS_MG / p["area"]
    f_kin = (load / LOAD_A) ** 0.6
    f_x = (LOAD_A / load) ** 1.5
    jk = JL4 * f_kin * 10 ** ((E_HALF_REF - E_rhe_interface) / B)
    j_o2 = 1.0 / (1.0 / jk + 1.0 / JL4)           # O2 consumption as 4e- equivalent
    x = min(0.5, x_peroxide_A(E_rhe_interface) * f_x)
    j_disk = j_o2 * (1 - x / 2)                   # magnitude, mA/cm2
    i_ring = p["N"] * p["area"] * j_o2 * x / 2    # mA, anodic
    return j_disk, i_ring


def background(E):
    """Capacitive + quinone background of 0.150 mg FeNC-14, mA, cathodic sweep (negative)."""
    cap = -0.090 * (1 + 0.25 * (E - 0.55))
    qhq = -0.035 * math.exp(-((E - 0.585) / 0.055) ** 2)
    return cap + qhq


def simulate(run, gas):
    p = RUNS[run]
    r_res = 0.15 * p["Ru"]                         # ohm left after 85 % compensation
    disk, ring = [], []
    for k, e in enumerate(E_REF):
        e_app = e + p["off"]
        i_tot = 0.0
        for _ in range(8):                         # residual iR: interface more positive
            e_int = e_app + abs(i_tot) * r_res / 1000.0
            jd, ir = model(run, e_int)
            scale = 1.0 if gas == "O2" else p["n2_o2"]
            i_far = -jd * p["area"] * scale
            i_tot = i_far + background(e_int)
        t = TIME[k]
        disk.append(i_tot + random.gauss(0, 0.0008))
        rb = p["ring_bg"] + 0.00010 * math.exp(-t / 60.0)
        ring.append(ir * scale + rb + random.gauss(0, 0.00003))
    return disk, ring


def eclab_header(kind, channel, fname, started, comments, gas):
    tech = "Linear Sweep Voltammetry" if kind == "LSV" else "Chronoamperometry / Chronocoulometry"
    h = [
        "EC-Lab ASCII FILE",
        "Nb header lines : {N}",
        "",
        tech,
        "",
        f"Run on channel : {channel} (SN 0391)",
        "User : ",
        "Ewe ctrl range : min = -2.50 V, max = 2.50 V",
        "Ewe,Ece Range : min = -10.00 V, max = 10.00 V",
        "Safety Limits :",
        "\tDo not start on E overload",
        f"Acquisition started on : {started}",
        "Loaded Setting File : C:\\Users\\rrde\\Documents\\EC-Lab\\Methods\\FeNC_RRDE_5mVs.mps",
        "Saved on :",
        f"\tFile : {fname.replace('.mpt', '.mpr')}",
        "\tDirectory : C:\\Users\\rrde\\Documents\\EC-Lab\\Data\\2026-10-28\\",
        "Device : VSP-300 (SN 0391)",
        "Address : USB",
        "EC-Lab for windows v11.52 (software)",
        "Electrode connection : standard",
        "Potential control : Ewe",
        "Electrode material : GC disk / Pt ring (RRDE)" if channel == 1 else "Electrode material : Pt ring (RRDE)",
        "Initial state : ",
        f"Electrolyte : 0.1 M HClO4, {gas} sat.",
        f"Comments : {comments}",
        "Electrode surface area : 0.247 cm\u00b2" if channel == 1 else "Electrode surface area : 0.186 cm\u00b2",
        f"Characteristic mass : {MASS_MG:.3f} mg",
        "Reference electrode : Ag/AgCl / KCl (sat'd) (0.197 V)",
        "Cycle Definition : Charge/Discharge alternance",
    ]
    if kind == "LSV":
        h += [
            "Ns                  0",
            "tR (h:m:s)          0:00:00.0000",
            "dER/dt (mV/h)       0.0",
            "Ei (V)              0.780",
            "vs.                 Ref",
            "dE/dt               5.000",
            "dE/dt unit          mV/s",
            "EL (V)              -0.220",
            "vs.                 Ref",
            "Record              <I>",
            "dE (mV)             5.00",
            "E range min (V)     -2.500",
            "E range max (V)     2.500",
            "I Range             10 mA",
            "Bandwidth           7",
            "Compensation        ZIR 85 % (Ru = 24.6 Ohm, measured 14:20)",
        ]
    else:
        h += [
            "Ns                  0",
            "Ei (V)              0.950",
            "vs.                 Ref",
            "ti (h:m:s)          0:03:21.0000",
            "Imax                pass",
            "Record dI           0.000 mA",
            "Record dt (s)       1.0000",
            "E range min (V)     -2.500",
            "E range max (V)     2.500",
            "I Range             100 \u00b5A",
            "Bandwidth           7",
            "Synchronized with   channel 1 (LSV)",
        ]
    h += ["", "time/s\tcontrol/V\tEwe/V\t<I>/mA\tcycle number\tI Range"]
    n = len(h)
    h[1] = h[1].format(N=n)
    return h


def write_eclab(fname, kind, channel, started, comments, gas, control, current, irange):
    lines = eclab_header(kind, channel, fname, started, comments, gas)
    for t, c, i in zip(TIME, control, current):
        ewe = c + random.gauss(0, 0.00012)
        lines.append(f"{t:.4f}\t{c:.6f}\t{ewe:.6f}\t{i:.7e}\t1.000000000000000E+000\t{irange}")
    path = os.path.join(OUT, "station1_2026-10-28", fname)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="latin-1", newline="\r\n") as f:
        f.write("\n".join(lines) + "\n")


def write_bp2(fname, started, gas, disk, ring):
    hdr = [
        "# BP-2 Bipotentiostat data export (software 3.4.1)",
        "# Instrument: BP-2, S/N BP2-0417 (bench 7, station 2)",
        f"# Experiment: {fname[:-4]}",
        f"# Started: {started}",
        "# Technique: RRDE | K1 (disk) linear sweep | K2 (ring) constant potential",
        "# K1: initial 0.780 V, final -0.220 V, sweep rate 5.000 mV/s, sample interval 1.000 s",
        "# K2: 0.950 V",
        "# Method file: FeNC_RRDE_5mVs (imported)",
        "# Reference electrode: SCE-3 (Hg/Hg2Cl2, sat. KCl); potentials are vs reference",
        "# Working electrode: RRDE-3 ChangeDisk, GC insert 5.0 mm / Pt ring",
        "# Disk geometric area: 0.196 cm2",
        "# Rotator: 1600 rpm (external analog control)",
        "# K1 iR compensation: 85 % of 27.1 ohm (positive feedback)",
        "# Current sign convention: cathodic positive",
        f"# Gas: {gas}; cell temperature 21 C",
        "Time (s),K1 Potential (V),K1 Current (A),K2 Potential (V),K2 Current (A)",
    ]
    rows = []
    for t, e, d, r in zip(TIME, E_REF, disk, ring):
        e1 = e + random.gauss(0, 0.0001)
        e2 = 0.950 + random.gauss(0, 0.0001)
        rows.append(f"{t:.1f},{e1:.5f},{-d / 1000:.4E},{e2:.5f},{-r / 1000:.4E}")
    path = os.path.join(OUT, "station2_2026-12-15", fname)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="\n") as f:
        f.write("\n".join(hdr + rows) + "\n")


def main():
    dA_n2, _ = simulate("A", "N2")
    dA_o2, rA_o2 = simulate("A", "O2")
    dB_n2, rB_n2 = simulate("B", "N2")
    dB_o2, rB_o2 = simulate("B", "O2")
    write_eclab("FeNC14_N2_1600rpm_LSV_C01.mpt", "LSV", 1, "10/28/2026 14:31:52.406",
                "FeNC-14 ink 10/28, 3x5 uL, N2 background, 1600 rpm", "N2", E_REF, dA_n2, "10 mA")
    write_eclab("FeNC14_O2_1600rpm_LSV_C01.mpt", "LSV", 1, "10/28/2026 15:12:04.210",
                "FeNC-14 ink 10/28, 3x5 uL, O2 30 min, 1600 rpm, ring on ch2", "O2", E_REF, dA_o2, "10 mA")
    write_eclab("FeNC14_O2_1600rpm_CA_C02.mpt", "CA", 2, "10/28/2026 15:12:04.218",
                "ring for FeNC14_O2_1600rpm_LSV_C01", "O2", [0.950] * NPTS, rA_o2, "100 \u00b5A")
    write_bp2("FeNC14_N2_1600_20261215.csv", "2026-12-15 15:58:40", "N2", dB_n2, rB_n2)
    write_bp2("FeNC14_O2_1600_20261215.csv", "2026-12-15 16:42:07", "O2", dB_o2, rB_o2)


if __name__ == "__main__":
    main()
