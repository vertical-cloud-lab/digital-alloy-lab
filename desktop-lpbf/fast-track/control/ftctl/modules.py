"""FT-1's swappable heated build modules (issue 544; desktop-lpbf/fast-track/build-modules/README.md).

A module is everything above the piston drive's rod clamp: the well, its plate stack (substrate, heater plate,
cartridges, thermocouple), its rod with the leads potted in it, and the port plate that seals the box floor's Ø57 port
around it. The drive, the deck, the gas panel, the heater supply and the recoater stay on the machine.

Every module's rod is cut so that its end meets the clamp's top position when its plate is at the top of its stroke
(5 mm above the powder plane, where the substrate is loaded). So the drive's top position is the same for every
module, and each module allows only its own stroke below it:

- the supervisor never moves the plate lower than that (Motion.piston_min_mm, set by Motion.for_bed);
- a recipe taller than the module's build height is refused before the purge (Supervisor.check_recipe);
- the module's plug carries a 1 % resistor across two ID pins, read on the Pi's MCC 128 channel 6 (io-list.csv M-01),
  and a module that doesn't match the recipe's bed stops the run before anything moves or heats (MODULE_MISMATCH).

The tall Ø40 (v40) leaves about 0.14 L of air in its tube under the plate after a swap, about 1,200 ppm if it mixed
into the box. The supervisor flushes it in the purge, while the plate is still bare and once the box is below
Gas.deadleg_below_pct (1.5 %), by stroking the plate through its whole travel deadleg_strokes times: each stroke down
pushes the gas under the plate up through the rope wiper into the box being purged, and each stroke up draws the box's
argon back under it. With 2 mm left at the bottom of the stroke, each stroke leaves about 2 % of what was there, so
the tube ends at the box's 1.5 % (build-modules/README.md, "The dead-leg flush"). Unflushed, the tube's air would
still add only about 23 ppm to the box at the 2 L/min low flow, bled out as the plate goes down through a build.

The tall Ø40's tube is one piece with its well top, so it runs within about 7-33 K of it (build-modules/README.md,
"The tall tube as a fin"). Port plate T's FKM O-rings and the gland cap's rod seals then sit at 167-193 °C with the well
at 200 °C, and over FKM's 200 °C rating above that: a recipe that would run its well hotter is refused
(Module.max_setpoint_C).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

LIFT_MM = 5.0               # the plate's top above the powder plane at the top of every stroke (substrate loading)
ID_PULLUP_OHM = 10_000.0    # the Pi's 3.3 V through 10 kOhm to the ID pin; the module's resistor to ground
ID_SUPPLY_V = 3.3
ID_TOLERANCE = 0.05         # a reading within 5 % of a module's resistor is that module (1 % parts, 10 k pull-up)


@dataclass(frozen=True)
class Module:
    bed: str                # the bed name the recipes, Config.for_bed and the CAD use
    name: str
    stroke_mm: float        # plate travel from the top of its stroke (LIFT_MM above the powder plane) to the bottom
    build_mm: float         # tallest build: the stroke less the lift and a margin
    area_mm2: float         # the bed's area, for the powder it takes
    id_ohm: float           # the ID resistor in its plug
    hopper_g: float         # AlSi10Mg its hopper holds as loaded
    deadleg_strokes: int    # full strokes in the purge that flush the gas under the plate (0: not needed)
    max_setpoint_C: float = math.inf    # the hottest well (plate set point, block offset included) its seals allow

    def id_volts(self) -> float:
        """What the MCC 128 reads with this module plugged in."""
        return ID_SUPPLY_V * self.id_ohm / (ID_PULLUP_OHM + self.id_ohm)


_D40 = math.pi / 4 * 40.0 ** 2
_T3 = 112.2 * 51.2 - (4 - math.pi) * 5.0 ** 2      # the T3 bore, 112.2 x 51.2 mm with R5 corners

# Hoppers (cad/ft_model.py): the Ø40's MK-08, about 30 cm3; T3's MK-28, about 125 cm3; the tall Ø40's MK-41, about
# 275 cm3, MK-08's 1.5 mm slit outlet on a body 40 mm long in x. As loaded about 1.34 g/cm3 (MK-28: 164 g in 122 cm3).
MODULES = {
    "d40": Module("d40", "shallow Ø40 (first tracks and coupons)", 20.0, 15.0, _D40, 1_000.0, 40.0, 0),
    "d25": Module("d25", "Ø25 sleeve in the shallow Ø40's well", 20.0, 15.0, math.pi / 4 * 25.0 ** 2, 2_200.0,
                  40.0, 0),
    "t3": Module("t3", "T3 (three flat E8 sub-size bars)", 20.0, 15.0, _T3, 4_700.0, 168.0, 0),
    "v40": Module("v40", "tall Ø40 (three vertical E8 sub-size bars)", 120.0, 110.0, _D40, 10_000.0, 370.0, 3,
                  200.0),
}

# The piston drives and their travel (mm): the Zaber X-VSR20A (20 mm, "later" since issue 544's cap) and the BYU-built
# screw drive (SFU1204 screw, 250 mm; MGN12 rails, 200 mm: about 150 mm of travel with the nut and the BK10/BF10
# supports, build-modules/README.md). Only the BYU drive carries the tall Ø40.
DRIVES = {"x-vsr20a": 20.0, "byu-screw": 150.0}


def module_for_ohm(ohm: float) -> Optional[Module]:
    """The module whose ID resistor this is, or None (unplugged, shorted, or not one of ours)."""
    if not math.isfinite(ohm) or ohm <= 0:
        return None
    for m in MODULES.values():
        if abs(ohm - m.id_ohm) <= ID_TOLERANCE * m.id_ohm:
            return m
    return None


def ohm_from_volts(v: float) -> float:
    """The ID resistor from the MCC 128's reading (the pull-up to 3.3 V): inf when the plug is open."""
    if not math.isfinite(v):
        return float("nan")
    if v >= ID_SUPPLY_V * 0.995:
        return float("inf")
    return ID_PULLUP_OHM * v / (ID_SUPPLY_V - v)


def piston_window(module: Module, drive_travel_mm: float) -> tuple:
    """(build start, lowest position), mm in the drive's frame (0 = the bottom of its travel), for this module. The
    build start is 4.5 mm under the drive's top, as on the X-VSR20A (15.5 of 20): the substrate's top at the powder
    plane, with the lift's last 0.5 mm as set at commissioning."""
    if module.stroke_mm > drive_travel_mm + 1e-9:
        raise ValueError(f"the {module.name} needs {module.stroke_mm:g} mm of piston travel; the drive has "
                         f"{drive_travel_mm:g} mm (only the BYU screw drive carries it)")
    top = drive_travel_mm
    return top - (LIFT_MM - 0.5), top - module.stroke_mm + 0.3


def powder_plan(module: Module, n_layers: int, layer_mm: float, packing: float = 0.50,
                dose_factor: float = 1.8, rho: float = 2.67) -> dict:
    """The powder a build of n_layers takes on this module, against its hopper: grams in the bed, grams dosed (the
    dose factor's overflow included), the 0.5 kg lots that is, and the layer after which the hopper runs dry (None if it
    doesn't). Packing, dose factor and density as fast_track.py has them."""
    per_layer = module.area_mm2 * layer_mm / 1000.0 * rho * packing * dose_factor
    dosed = per_layer * n_layers
    dry = None if dosed <= module.hopper_g else int(module.hopper_g // per_layer)
    return dict(module=module.bed, layers=n_layers, height_mm=round(n_layers * layer_mm, 2),
                bed_g=round(dosed / dose_factor, 1), dosed_g=round(dosed, 1), lots=round(dosed / 500.0, 2),
                hopper_g=module.hopper_g, refills=max(0, math.ceil(dosed / module.hopper_g) - 1),
                hopper_dry_after_layer=dry)


__all__ = ["Module", "MODULES", "DRIVES", "module_for_ohm", "ohm_from_volts", "piston_window", "powder_plan"]
