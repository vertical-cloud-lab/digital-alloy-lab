#!/usr/bin/env python3
"""Does one hopper fill carry a build? Counted from the CAD numbers, not from the repo's scripts.

Dec 26 audit (issue 663). Inputs are read off PR 294 499a3a4 cad/ft_model.py (T3 dict, lines 215-262; the Ø40's
hopper, line 107) and PR 511 cc3a034 (the Ø40 hopper's rim raised from 35 to 60 mm).

The point the design's "1.8 x" and "2.0 x" counts miss: powder that is melted becomes solid, so a 30 um step of the
plate under a part needs 30 um of SOLID, about twice the powder a bare 30 um step holds. Over a T3 layer 71 % of the
bore is part.
"""
import math

RHO_SOLID = 2.67                  # AlSi10Mg, g/cm3
RHO_APP = (1.30, 1.45)            # apparent (poured) density of 20-63 um AlSi10Mg, g/cm3: 49-54 % of solid
LAYER = 0.030                     # mm


def need_per_layer(bore_mm2, part_mm2, rho_app):
    """g a layer that must stay in the bed: solid over the parts, loose powder over the rest."""
    return (part_mm2 * LAYER * RHO_SOLID + (bore_mm2 - part_mm2) * LAYER * rho_app) / 1000.0


def bare_per_layer(bore_mm2, rho_app):
    return bore_mm2 * LAYER * rho_app / 1000.0


def v_hopper(x, y, top, v_z, slit=1.5, lip_z=1.0, wall=1.5, freeboard=5.0):
    """Inside volume, cm3: a V from the slit (at lip_z) to full width at v_z, then straight walls to `top`."""
    xi, yi = x - 2 * wall, y - 2 * wall
    v = (slit + xi) / 2.0 * (v_z - lip_z) * yi          # the V, a trapezoid in x
    full = v + xi * yi * (top - v_z)
    usable = v + xi * yi * (top - freeboard - v_z)
    return full / 1000.0, usable / 1000.0


print("== T3 bed: three 104 x 13 mm bars, 11 mm (367 layers) ==")
bore = 112.2 * 51.2 - (4 - math.pi) * 5.0 ** 2
parts = 3 * 104.0 * 13.0
full, usable = v_hopper(30.0, 57.0, 95.0, 30.0)
ovf = 5.0 * 28.5 * 2 * 40.0 / 1000.0     # the slot 5 x 57 through the 40 mm block; the cup under it is no bigger (MK-30)
print(f"bore {bore:.0f} mm2, parts {parts:.0f} mm2 ({parts / bore:.0%}); hopper {full:.0f} cm3 brimful, "
      f"{usable:.0f} cm3 filled to 5 mm under the rim (the CAD's own note: ~125 cm3)")
print(f"overflow slot 5 x 57 x 40 mm: {ovf:.1f} cm3 before it backs up to the block's top")
for rho in RHO_APP:
    need = need_per_layer(bore, parts, rho)
    bare = bare_per_layer(bore, rho)
    fill = usable * rho
    print(f"\n  apparent density {rho:.2f}: bed keeps {need:.3f} g a layer ({need / bare:.2f} x a bare layer's {bare:.3f} g); "
          f"367 layers keep {367 * need:.0f} g; one fill holds {fill:.0f} g = {fill / (367 * need):.2f} x the need")
    print(f"  {'dose':>22} {'g/stroke':>9} {'dose/need':>10} {'367 layers, g':>14} {'hopper empty at layer':>22} {'overflow full at layer':>23}")
    for label, dose in (("1.8 x bare (PR 562)", 1.8 * bare), ("2.0 x bare (ftctl)", 2.0 * bare),
                        ("0.60 g (DEM, 0.15 s)", 0.60), ("0.85 g (config pulse)", 0.85)):
        empty = fill / dose
        spill = dose - need
        ovf_full = ovf * rho / spill if spill > 0 else float("inf")
        print(f"  {label:>22} {dose:>9.3f} {dose / need:>10.2f} {367 * dose:>14.0f} "
              f"{'not before 367' if empty >= 367 else f'{empty:.0f}':>22} "
              f"{'not before 367' if ovf_full >= 367 else f'{ovf_full:.0f}':>23}")

# How tall would MK-28 have to be for one fill to last the build, and does that fit under the cover-slide holder?
# The holder's lowest face is 4.5 mm under the slide's lower face, which is 130 mm over the bed (PR 294 499a3a4
# cad/ft_model.py:156 `cs_z=130.0`; the holder starts at `zs - 4.5`), and the hopper crosses the plate under it.
HOLDER = 130.0 - 4.5
print(f"\n  the T3 hopper's top is at 95 mm and the cover-slide holder's lowest face at {HOLDER:.1f} mm over the bed, so a straight")
print("  raise has about 25 mm to use (5 mm left under the holder). The rim one fill would need, walls straight up:")
xi, yi = 30.0 - 3.0, 57.0 - 3.0
for rho in RHO_APP:
    bare = bare_per_layer(bore, rho)
    for label, dose in (("2.0 x bare (ftctl)", 2.0 * bare), ("0.60 g (DEM, 0.15 s)", 0.60), ("0.85 g (config pulse)", 0.85)):
        need_cm3 = 367 * dose / rho * 1.1                       # 10 % in hand
        rim = 95.0 + (need_cm3 - usable) * 1000.0 / (xi * yi)
        print(f"    at {rho:.2f} g/cm3, {label:>22}: {need_cm3:4.0f} cm3 usable with 10 % in hand -> rim at {rim:4.0f} mm "
              f"({'fits' if rim <= HOLDER - 5 else 'does not fit under the holder'})")
print("  so raising the walls is enough only if the dose is held near 2 x a bare layer; at the modeled pulses the extra")
print("  volume has to come from a longer or flared top, clear of the beam at the lasing park, or from one bar a build.")

print("\n== Ø40 bed: five coupons (30 % of the bore scanned), by hopper rim ==")
bore40 = math.pi * 20.0 ** 2
part40 = 0.30 * bore40
for rim, src in ((35.0, "PR 294 and the Jan 4 list"), (60.0, "PR 511")):
    full, usable = v_hopper(20.0, 46.0, rim, 6.0)
    for rho in RHO_APP:
        need = need_per_layer(bore40, part40, rho)
        dose = 2.0 * bare_per_layer(bore40, rho)
        layers = usable * rho / dose
        print(f"  rim {rim:.0f} mm ({src}): {usable:.0f} cm3 usable, {usable * rho:.0f} g at {rho:.2f}; "
              f"at 2.0 x bare ({dose:.3f} g, {dose / need:.2f} x need) it feeds {layers:.0f} layers = {layers * LAYER:.1f} mm")

print("\n== Tall Ø40 module (PR 562 85ab455): three vertical bars, 107 mm, 3,567 layers ==")
bore_t = math.pi * 20.0 ** 2
part_t = 3 * 13.0 * 8.0                      # the bars' grip sections, the larger of their cross-sections
rho = 2.67 * 0.5                             # the bed at 0.5 packing, as PR 511 and PR 562 count it
need = need_per_layer(bore_t, part_t, rho)
bare = bare_per_layer(bore_t, rho)
for label, dose in (("1.8 x bare", 1.8 * bare), ("2.0 x bare (ftctl)", 2.0 * bare)):
    print(f"  {label}: bed keeps {3567 * need:.0f} g, dosed {3567 * dose:.0f} g, overflow {3567 * (dose - need):.0f} g "
          f"= {3567 * (dose - need) / 1.40:.0f} cm3 (PR 562 plans a 370 g hopper and a cup, neither drawn)")
