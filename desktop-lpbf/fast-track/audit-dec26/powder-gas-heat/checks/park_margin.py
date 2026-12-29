#!/usr/bin/env python3
"""How far short of its park the Ø40 hopper can stop before it is in the beam's path (report: P-1).

Nothing is imported from the repo. The numbers are read from PR 511 cc3a034 `cad/ft_model.py` (:107 hopper 20 x 46 mm,
:118 cord Ø3, :138 EFL 254.4, :143 pivot 394.3, :163 beam Ø5 and field Ø40, :323 the beam counted to twice its 1/e2
radius, :585-591 the envelope's half-width) and `cad/ft_checks.py:461-486` (how the parks are set), and from the
supervisor's own table, PR 510 bda5bdc `control/ftctl/config.py:193` (`"d40": (-31.1, 35.5)`).
"""
PIVOT, EFL, BEAM_D, CLIP = 394.3, 254.4, 5.0, 2.0
HOP_L, CORD_D = 20.0, 3.0
PARKS = (-31.1, 35.5)


def envelope(field_d, z):
    """Half-width of the scanned envelope z mm over the bed: the chief ray to the field's edge plus the beam's own."""
    return field_d / 2 * (PIVOT - z) / PIVOT + CLIP * BEAM_D / 2 * z / EFL + 0.1


print("half-width of the scanned envelope, mm        at z 1.5    z 2    z 35    z 48    z 60")
for name, d in (("the whole Ø40 field", 40.0), ("the Ø30 build area", 30.0)):
    print(f"  {name:38s} " + "  ".join(f"{envelope(d, z):6.2f}" for z in (1.5, 2.0, 35.0, 48.0, 60.0)))
print("the CAD sets the left park 3 mm (plus half the hopper) outside the Ø40 envelope at the hopper's top:")
for z_top in (48.0, 60.0):
    print(f"  top at z {z_top:.0f}: left park {-(envelope(40.0, z_top) + 3.0 + HOP_L / 2):.1f}"
          f" (the supervisor's table has {PARKS[0]})")
lips = abs(PARKS[0]) - HOP_L / 2                      # the hopper's inner face at the left park
cord = PARKS[1] - HOP_L / 2 - 2.0 - CORD_D / 2        # the cord's inner edge at the right park
print(f"at the left park the hopper's inner face is {lips:.1f} mm from the plate's center; at the right park the")
print(f"cord's inner edge is {cord:.1f} mm from it. Margins at bed height:")
print(f"  to the whole Ø40 field's envelope: {lips - envelope(40.0, 2.0):.1f} mm (lips), {cord - envelope(40.0, 1.5):.1f} mm (cord)")
print(f"  to the Ø30 build area's envelope:  {lips - envelope(30.0, 2.0):.1f} mm (lips), {cord - envelope(30.0, 1.5):.1f} mm (cord)")
print("so a carriage that stops 6-7 mm or more short of either park is in the path of the outermost vectors of a")
print("build that uses the whole Ø30 area, and one that stops 1-2 mm short is inside the full field's envelope.")
