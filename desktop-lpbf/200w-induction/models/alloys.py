"""Aluminum alloys for the 200 W study (issue 450): constant effective properties for the Eagar-Tsai model.

The model in desktop-lpbf/fast-track/process/meltpool.py takes one density, specific heat and conductivity per
alloy, "between the hot solid and the liquid". AlSi10Mg, 6061 and 7075 are that module's own values, unchanged.
The others follow the same convention: the handbook room-temperature conductivity, lowered a little for the hot
solid (liquid aluminum conducts about 90-100 W/m K), and a specific heat of about 1000 J/kg K. Values marked
"estimate" are not taken from a data sheet in this run.

Absorptivity (A) is not a property of the alloy here but of the surface: A = 0.20 is the repo's effective value for an
AlSi10Mg powder layer in this model (process/README.md 2.1, 15 published tracks); a bare cast or machined surface
absorbs less in conduction mode (flat aluminum about 0.05 by Boley et al. 2016's ray tracing, bead-blasted more),
so 0.10 is used for bead-blasted bare plate and 0.05 for a ground or polished one.
"""
from __future__ import annotations

import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DL = HERE.parents[1]                                   # desktop-lpbf/
sys.path.insert(0, str(DL / "fast-track" / "process"))
import meltpool as mp  # noqa: E402

Material = mp.Material

# name, rho, cp, k_eff, T_sol, T_liq, T_boil (most volatile major element), Lf, note
ALLOYS = {
    "AlSi10Mg": mp.ALSI10MG,
    "6061": mp.AL6061,
    "7075": mp.AL7075,
    "2024": Material("2024", 2780.0, 1000.0, 115.0, 502.0, 638.0, 2467.0, 3.9e5,
                     "2024-T3: rho 2780, k 121 W/m K at RT, solidus-liquidus 502-638 C (ASM/MatWeb handbook values); "
                     "k_eff 115 and cp 1000 follow the module's convention (estimate)"),
    "Al-Mg (5083, for Al-Mg-Sc-Zr)": Material("Al-Mg (5083, for Al-Mg-Sc-Zr)", 2660.0, 1000.0, 110.0, 574.0, 638.0,
                                              1090.0, 3.9e5,
                                              "5083-O: rho 2660, k 117 W/m K at RT, 574-638 C (handbook values); a proxy "
                                              "for Scalmalloy-type Al-Mg-Sc-Zr; Mg boils at 1090 C (estimate)"),
    "1100 (pure Al)": Material("1100 (pure Al)", 2710.0, 1050.0, 200.0, 643.0, 657.0, 2467.0, 3.97e5,
                               "1100-O: rho 2710, k 222 W/m K at RT, 643-657 C (handbook values); k_eff 200 (estimate)"),
    "Al-Ce (Al-10Ce, estimate)": Material("Al-Ce (Al-10Ce, estimate)", 2900.0, 950.0, 160.0, 640.0, 645.0, 2467.0,
                                          3.6e5,
                                          "near-eutectic Al-Ce (eutectic about 640 C); rho, cp and k are estimates, "
                                          "not read from a data sheet"),
    "Al-Fe (Al-2Fe, estimate)": Material("Al-Fe (Al-2Fe, estimate)", 2740.0, 1000.0, 185.0, 652.0, 657.0, 2467.0,
                                         3.9e5,
                                         "dilute near-eutectic Al-Fe (eutectic about 655 C); k_eff 185 is an estimate"),
}

A_POWDER = 0.20        # process/README.md 2.1 (fitted to 15 AlSi10Mg tracks)
A_BARE = 0.10          # bead-blasted bare plate, conduction mode (estimate; README 2.2 brackets 0.1-0.2)
A_POLISHED = 0.05      # flat aluminum, Boley et al. 2016 (doi:10.1364/AO.55.006496), via process/README.md


def generic(k, T_liq=640.0, rho=2700.0, cp=1000.0, name=None):
    """A generic aluminum alloy for the reach map: only k (and T_liq) change."""
    return Material(name or f"generic k{k:.0f}", rho, cp, float(k), T_liq - 40.0, T_liq, 2467.0, 3.9e5, "generic")
