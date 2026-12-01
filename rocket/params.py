"""Design inputs for the reference sounding rocket (issue #308).

Geometry is in millimetres, everything else is SI. Vehicle frame: +Z points to the nose, z = 0 is the
nozzle exit plane, so the rocket stands on the pad as drawn.

The vehicle is a deliberately small, generic, student-class pressure-fed LOX/ethanol sounding rocket sized
from textbook relations (Sutton & Biblarz; Huzel & Huang, NASA SP-125). Its total impulse (~0.07 MN s) is
an order of magnitude below the 0.841 / 1.1 MN s thresholds of EAR 9A105 / USML IV(d), it is unguided,
and its ballistic range is far below 300 km. See README.md, "Scope".
"""

from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
IMG = ROOT / "img"
OUT.mkdir(exist_ok=True)
IMG.mkdir(exist_ok=True)
G0 = 9.80665
IN = 25.4

# ------------------------------------------------------------------------------------------- engine
ENGINE = dict(
    thrust_sl=4500.0,          # N, sea-level design thrust
    pc=2.5e6,                  # Pa, chamber pressure
    pe=0.85e5,                 # Pa, design exit pressure (slightly under-expanded at the pad, ideal ~1.5 km)
    fuel_etoh_mass_frac=0.75,  # 75 % ethanol / 25 % water by mass (better coolant, lower Tc)
    eta_cstar=0.95,            # c* efficiency
    eta_cf=0.98,               # thrust-coefficient efficiency (bell divergence + boundary layer)
    l_star=1.10,               # m, characteristic length for LOX/ethanol
    contraction=5.5,           # Ac/At
    conv_half_angle=30.0,      # deg
    bell_fraction=0.80,        # Rao 80 % bell
    burn_time=16.0,            # s, nominal
    residual_frac=0.03,        # unusable propellant
    ullage_frac=0.08,          # tank ullage
)

# regen cooling channel layout (the feature that makes the chamber an AM part)
REGEN = dict(                  # layout picked by analysis/regen.py's search (lowest dp that keeps the walls cool)
    n_channels=48,
    hot_wall=1.0,              # mm, liner (hot wall) thickness
    rib_frac=0.65,             # fraction of the pitch that is rib (constant: channels are revolved wedges)
    h_chamber=1.4,             # mm, channel height in the barrel
    h_throat=0.9,              # mm, channel height at the throat (faster coolant where the flux peaks)
    h_exit=1.2,                # mm, channel height at the nozzle exit
    closeout=2.5,              # mm, outer jacket
    barrier_of_wall=0.5,       # near-wall O/F set by a fuel-rich outer injector row (barrier cooling)
)

# ------------------------------------------------------------------------------------------- airframe
AIRFRAME = dict(
    od=8.0 * IN,               # 203.2 mm
    tank_wall=0.125 * IN,      # 6061-T6 tube, tanks are integral (structural)
    body_wall=2.5,             # mm, composite / aluminium body tubes
    coupler_len=150.0,
    nose_len_cal=4.5,          # von Karman nose, length / diameter
)

TANKS = dict(
    meop=3.8e6,                # Pa, both tanks from one regulator
    rho_lox=1141.0,            # kg/m3 at 90 K
    rho_fuel=855.6,            # kg/m3, 75 % w/w ethanol-water at 20 C
    bulkhead_len=38.0,         # mm, machined plug bulkhead with two O-ring grooves
    n_radial_bolts=20,         # per tank joint; 16 x M6 failed the bearing check (analysis/handcalcs.py)
    bolt_d=8.0,                # mm (M8)
    bolt_minor_area_mm2=32.8,  # M8 x 1.25 thread root area
    bolt_edge_mm=16.0,         # bolt row distance from the tube end (2 D)
    tunnel_od=1.5 * IN,        # fuel-tank tunnel that the LOX downcomer passes through
    tunnel_wall=0.065 * IN,
    downcomer_od=0.75 * IN,    # LOX line
    downcomer_wall=0.049 * IN,
    fuel_line_od=0.75 * IN,
    fuel_line_wall=0.049 * IN,
    press_line_od=0.25 * IN,
)

PRESSURANT = dict(
    copv_volume_l=9.0,         # 4500 psi carbon cylinder class; 6.8 L was short (analysis/handcalcs.py)
    copv_p0=31.0e6,            # Pa, fill pressure
    copv_od=170.0,
    copv_len=530.0,
    gas="He",
)

# section lengths (mm), aft -> fore; tanks are computed from propellant volume in assembly.py
SECTIONS = dict(
    boattail=60.0,
    fin_can=470.0,
    engine_bay=330.0,
    intertank=150.0,
    press_bay=760.0,
    avionics=300.0,
    recovery=620.0,
)

FINS = dict(n=4, root=340.0, tip=120.0, span=190.0, sweep=200.0, thickness=4.8, te_from_aft=40.0)

# ------------------------------------------------------------------------------------------- materials
# density kg/m3; E Pa; yield Pa; k W/m K; alpha 1/K; t_max K (allowable hot-wall temperature for the regen study)
MATERIALS = {
    "Al 6061-T6":        dict(rho=2700, E=68.9e9, sy=276e6, su=310e6, k=167, alpha=23.6e-6, color="#b8bcc2"),
    "AlSi10Mg (LPBF)":   dict(rho=2670, E=70e9, sy=230e6, su=350e6, k=140, alpha=21e-6, t_max=500, color="#c9ccd1"),
    "Scalmalloy (LPBF)": dict(rho=2670, E=70e9, sy=470e6, su=520e6, k=110, alpha=23e-6, color="#c9ccd1"),
    "Ti-6Al-4V (LPBF+HIP)": dict(rho=4430, E=113e9, sy=880e6, su=950e6, k=6.7, alpha=8.6e-6, color="#a9a9b0"),
    "Inconel 718 (LPBF+HIP)": dict(rho=8190, E=200e9, sy=1100e6, su=1300e6, k=11.4, alpha=13e-6, t_max=1000,
                                   color="#9a9a9a"),
    "GRCop-42 (LPBF+HIP)": dict(rho=8790, E=110e9, sy=190e6, su=360e6, k=320, alpha=17.7e-6, t_max=1000,
                                color="#c87533"),
    "CuCrZr (LPBF)":     dict(rho=8890, E=120e9, sy=280e6, su=380e6, k=320, alpha=17e-6, t_max=800, color="#c87533"),
    "316L":              dict(rho=7990, E=193e9, sy=290e6, su=560e6, k=16, alpha=16e-6, color="#a8acb0"),
    "316L (LPBF)":       dict(rho=7990, E=193e9, sy=450e6, su=600e6, k=16, alpha=16e-6, color="#a8acb0"),
    "CFRP":              dict(rho=1550, color="#2b2b2b"),
    "Fiberglass (G10)":  dict(rho=1850, color="#e8e2c8"),
    "COPV (CF/Al liner)": dict(rho=1700, color="#3a3a3a"),
    "Nylon soft goods":  dict(rho=600, color="#e0a030"),
    "Avionics":          dict(rho=1200, color="#2e7d32"),
    "Steel fasteners":   dict(rho=7900, color="#6d6d6d"),
    "Delrin":            dict(rho=1410, color="#f0f0f0"),
}

# ------------------------------------------------------------------------------------------- printers
# Nominal build envelopes (mm). "cyl" = round plate (diameter, height). Heights marked * are assumptions.
PRINTERS = {
    "AconityMINI (U of Utah, Ø140 plate)": dict(kind="cyl", d=140, h=200, process="LPBF", note="height assumed"),
    "AconityMIDI (U of Utah, Ø170 plate)": dict(kind="cyl", d=170, h=200, process="LPBF", note="height assumed"),
    "Concept Laser M2 (BYU)": dict(kind="box", x=250, y=250, z=280, process="LPBF", note="nominal, verify"),
    "EOS M 290 class": dict(kind="box", x=250, y=250, z=325, process="LPBF", note="nominal"),
    "EOS M 400 class": dict(kind="box", x=400, y=400, z=400, process="LPBF", note="nominal"),
    "Large-format DED (blown powder / wire)": dict(kind="box", x=1500, y=1500, z=1500, process="DED",
                                                   note="typical cell"),
}

# categorical colours (validated reference palette, slots 1-3) + neutral for conventional parts
AM_COLORS = {"strong": "#f47230", "possible": "#257de0", "no": "#c2c2c2"}
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]


def engine_result() -> dict:
    p = OUT / "engine.json"
    if not p.exists():
        raise SystemExit("run engine/design.py first (writes out/engine.json)")
    return json.loads(p.read_text())


def mpl_style():
    import matplotlib as mpl
    mpl.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
        "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold", "xtick.color": INK2,
        "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight", "lines.linewidth": 2.0,
    })


def circle_area(d_mm: float) -> float:
    return math.pi * d_mm ** 2 / 4.0
