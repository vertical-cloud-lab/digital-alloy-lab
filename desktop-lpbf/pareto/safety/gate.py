"""Safety gate for the desktop LPBF Pareto study (issue #386, PR #294).

A design is on the Pareto front only if it passes all four areas: laser, gas (argon and O2), powder (aluminum) and
electrical. ``check(design)`` says which rules each area fails and what approvals and paperwork the design still needs.
Every rule cites where it comes from; ``RULES`` lists them, and the README has the same table.

STABLE API (gate version 1.x; other runs may rely on these names and return shapes)
-----------------------------------------------------------------------------------
    import sys; sys.path.insert(0, "desktop-lpbf/pareto/safety"); import gate

    gate.check(design, areas=gate.AREAS) -> dict
        {"gate_version": "1.x", "design": str, "pass": bool,
         "areas": {area: {"pass": bool,
                          "failed": [{"rule", "text", "why", "source"}],
                          "needs":  [{"key", "rule", "what", "who", "weeks": [low, exp, high],
                                      "when": "parallel" | "after_assembly", "estimate": bool,
                                      "variant": str (only on a variant, e.g. "LSO_CUSTOM" under key "LSO")}],
                                                    # keys are always from gate.NEED_KEYS
                          "notes":  [str]}},
         "failed_rules": ["LAS-05", ...],          # every failed rule id, in RULES order
         "needs": [...],                            # all areas' needs, de-duplicated
         "approval_weeks": {"parallel": [l, e, h], "after_assembly": [l, e, h]},
                                                    # parallel: the longest approval track, run alongside ordering and
                                                    # assembly (it must end before first light; it does not delay the
                                                    # order); after_assembly: steps that can only start once the machine
                                                    # is built, in series. ("before_order" = "parallel", kept from 1.0.)
         "numbers": {...}}                          # the laser and argon numbers the rules used
    gate.passes(design) -> bool                     # check(design)["pass"]
    gate.failed_rules(design) -> list[str]
    gate.first_print_weeks(design, build_weeks=[l, e, h] or one number) -> [l, e, h] | None
                                                    # max(build, parallel approvals) + after-assembly steps;
                                                    # None if the design fails (1.6)
    gate.baseline() -> dict                         # FT-1 at 300 W with the gate's fixes: a design that passes
    gate.ft1_as_drawn() -> dict                     # FT-1 as on claude/desktop-lpbf-fast-track (0ec1fe8d+), at 300 W
    gate.with_changes(changes, base=None) -> dict   # deep-merge your option onto baseline() (or onto `base`)
    gate.validate(design) -> {area: [problems]}     # the schema check that check() runs first (1.6)
    gate.SCHEMA, gate.NEED_KEYS, gate.TYPE_DEPENDENT
    gate.laser_numbers(power_w=300, ...) -> dict    # MPE, Class 1 limit, NHZ, eyewear and window OD
    gate.beam_irradiance_w_cm2(power_w, distance_m) -> float   # the beam's peak irradiance past the focus
    gate.rating_irradiance_w_cm2(power_w, distance_m, rated_beam_mm=1.0) -> float   # what a panel's 100 s rating
                                                    # must cover, with the EN 12254 beam-size factor (1.13)
    gate.guard_screen(power_w, material, thickness_mm) -> dict  # does a metal plate hold a stalled beam? (1.7)
    gate.names_reactive_metal(name) -> bool, gate.known_non_reactive(name) -> bool   # the powder-name screens (1.8-1.12)
    gate.NON_REACTIVE_POWDERS                       # the closed list known_non_reactive() reads (1.12)
    gate.bought_machine(...) -> dict                # a template for a commercial machine (the maker's enclosure,
                                                    # interlocks and chamber O2; the lab's room, gas and powder)
    gate.o2_after_release(gas_m3, space_m3) -> float, gate.o2_steady(...) -> float
    gate.RULES                                      # tuple of Rule(id, area, text, source, url, read)
    python desktop-lpbf/pareto/safety/gate.py [design.json | --rules | --baseline | --as-drawn]

How an area run uses it: describe only what your option changes, merged onto the passing baseline, e.g.

    r = gate.check(gate.with_changes({"enclosure": {"type": "clear_polymer", "wall_material": "acrylic"}}))
    r["pass"], r["failed_rules"]          # False, ['LAS-00', 'LAS-01'] (LAS-00: the new type's fields not restated)

Missing keys are not filled in by ``check``: a design that does not say something fails the rule that needs it
("not specified"), so build designs with ``with_changes`` unless you mean to describe everything.

FAIL CLOSED (1.6). ``check`` validates the design against SCHEMA before the rules run. A boolean that isn't True or
False, a value outside a field's listed choices, a non-finite or out-of-range number, an unknown key (a misspelling is
no longer ignored) and a type-dependent field inherited across a type change (TYPE_DEPENDENT: e.g. a new
``enclosure.type`` must restate its walls, scan-cone surfaces, panels, windows and beam path) each fail the area's
-00 rule (LAS-00, GAS-00, POW-00, ELE-00). An area whose check raises fails its -00 rule instead of crashing the
caller. Keys starting with "_" are the caller's own and are ignored, except with_changes()'s "_inherited" and
"_replaced", which fail every area's -00 rule if they are malformed (1.8).

LAS-13 SCREENS THE PLATE (1.7). 1.0-1.5 credited "thick_metal" (>= 6 mm Al or >= 3 mm steel or Cu) at any power, and
1.6 only up to 300 W. 1.7 runs PR 266's steady-state screening at the design's power on the stated
``scan_cone_material`` and ``scan_cone_thickness_mm`` (guard_screen): 1/4 in. aluminum holds to ~1.3 kW (1.8: taken as
the weakest common alloy; 1.7's 6061 gave ~2.3 kW), so 400 and 500 W lasers pass on the baseline's beam-catch plate,
while 3 mm 304 stainless (allowed by the old wording) holds only to ~140 W. "thick_metal" without the material and
thickness fails LAS-13, and both are type-dependent.

FAIL CLOSED, SECOND PASS (1.8), after a second independent review found 15 more ways in. A maker's Class 1
certification counts only on a commercial_class1 enclosure rated for the laser's power (1.7 let a lab-built box claim it
and skip LAS-13). A window that doesn't say what it sees is taken to see the direct beam; one no eye can reach still
needs its burn-through rating if the beam can reach it; ``rated_for: "diffuse"`` in the beam fails. Missing optics, an
unstated supply location, receptacle, circuit assignment, laser interlock loops, or lowest stable power under a
hardware cap now fail instead of taking FT-1's or the favorable value. "inert_gas: none" with cylinders connected,
argon flowing from none, a non-reactive flag on a powder named for aluminum or titanium, "listed" acceptance for an
unlisted machine and a design with no interlocked panel fail. GUARD_METALS are envelopes (aluminum: 5083's
conductivity and 7075's solidus; mild steel with mill scale, absorptance 0.86; oxidized copper 0.80). Inputs that
crashed (a 400-digit int, malformed "_inherited" or "_replaced", numpy scalars, tuples) are read or failed instead;
``first_print_weeks`` and ``guard_screen`` raise ValueError on bad arguments rather than returning nan.

FAIL CLOSED, THIRD PASS (1.9), after a third independent review found 10 more. A hardwired circuit has no plug to
pull, so it needs a lockable disconnect (ELE-05). ``reactive_metal: false`` counts only on a powder whose name the gate
knows to be non-reactive (steels, nickel, cobalt, copper, tungsten and molybdenum alloys: ``known_non_reactive``) and
that names no reactive metal (the screen now catches TiAl, NiTi, AZ91D, Zircaloy, 2219 and others); an unnamed powder
is reactive. A UL 2011 listing counts only on a bought machine (POW-11, ELE-08). "inert_gas: none" with a house line
or a process flow, and argon flowing from cylinders that hold nothing, fail. Every panel needs a name and every
interlock device the panel it is on, so an unnamed device can't guard an unnamed panel. An eye-reachable window that
"sees none" is checked as seeing diffuse light. A lowest stable power of 0 W, an empty circuit assignment and the
helpers' overflow and recursion crashes are failed or raise ValueError or TypeError; a new circuit no longer needs an
E1.0 assignment.

FAIL CLOSED, FOURTH PASS (1.10), after a fourth independent review found 11 more. A powder name is credited as
non-reactive only if all of it is known: every word outside parentheses is a known steel, nickel, cobalt, copper,
tungsten or molybdenum designation or a plain word (powder, lot, a size in um ...), so "W.Nr. 3.7165" (Ti-6Al-4V),
"319-T6" (cast aluminum), "Alu-Bronze", "Cu-Be" and blends such as "316L/TC4" are reactive, while "IN 718", "17/4 PH",
"316Ti", "UNS S31603" and "Cu-Cr-Zr" are known. Titanium, magnesium, zirconium and lithium powders need argon, not
nitrogen (GAS-06). A circuit marked new that E1.0 assigns to an instrument still needs Facilities' confirmation;
two panels can't share a name; "inert_gas: none" must state the connected count and the flow as 0. The public
numeric helpers validate every argument (ValueError), and ``bought_machine`` gives a hardwired circuit a lockable
disconnect.

FIFTH PASS (1.11), after a fifth independent review found 9 more. Every reactive powder needs argon; nitrogen counts
only for a powder marked non-reactive that the gate knows to be non-reactive (1.10's aluminum exception passed
"6Al-4V ELI" under nitrogen). Words in parentheses must be plain words, known designations or a few powder suppliers
("IN 625 (Silumin)" passed, because only the reactive-name screen read them). A powder name with letters outside
plain ASCII after normalization (a Cyrillic "Т" in "Ti") is unknown, so taken as reactive, and invisible format
characters (a zero-width space) are dropped; ™ is stripped before normalization; "Duralumin", "7075Al" and Al-Si
filler alloys (4047) are caught; digits before a size count only as a size (at most two numbers of up to three
digits). LAS-05's duplicate check is linear, and od_needed doesn't go below 0.

SIXTH PASS (1.12), after a sixth independent review found 27 more names that 1.11's parser read as non-reactive:
aluminum bronzes ("Alloy 954"), beryllium copper ("Copper Alloy 25 -325 mesh"), zirconium ("Alloy 702"), 6061 split
by an invisible character, symbol letters ("316L (🆃🅸)") and "316L + TiN". 1.12 drops the parser: a non-reactive flag
counts only on a name from the closed list NON_REACTIVE_POWDERS (69 since 1.14; iron, steel, nickel, cobalt, copper,
tungsten and molybdenum alloys with at most about 1 % aluminum or titanium), matched whole, give or take case, spaces,
hyphens, periods, slashes, a trademark sign, a steel's AISI/SS/stainless words and a trailing "powder", in printable
ASCII. A listed name with a size, lot, supplier or note added is unknown, so taken as reactive: keep those in a key of
your own that starts with "_". No rule changed, and no other run's result did (none marks its powder non-reactive).

BEAM-SIZE FACTOR (1.13), from PR 419's safety kit (issue 412). A panel's or window's 100 s rating is compared with the
beam's power density over its 1/e area (the Gaussian's peak irradiance, which 1.2-1.12 used) times F(d) = d^1.2233
(d its 1/e diameter in mm, held to 1-15 mm; EN 12254 tests screens with a 1 mm beam, and a wider beam is harder on
them): rating_irradiance_w_cm2, beam_size_factor. A rating tested with a wider beam can say so
(enclosure.panel_rated_beam_mm, windows[].rated_beam_mm). At 300 W through FT-1's optics, LSI's 4,000 W/cm² hardwall
holds a stalled beam from about 1.16 m past the focus, not 0.3 m (at 0.3 m only if its rating was tested with a beam
of 2.6 mm or more). No run calls the gate with rated panels or windows in the beam, so no other run's result changed.

SEVENTH PASS (1.14), after an independent review of 1.12 and 1.13 found four gaps. NON_REACTIVE_POWDERS drops "Alloy
718" (also 4047's old name, an Al-Si brazing alloy) and "Alloy 625" (also C62500, an aluminum bronze), and the generic
"Steel", "Stainless" and "Tool steel" (they take in 17-7PH, A-286 and maraging grades over the list's 1 % line); a
test beam under 1 mm is refused (schema, and ValueError from rating_irradiance_w_cm2), since the factor isn't fitted
there and clamping it to 1 mm overstated the rating; and enclosure.panel_rated_beam_mm is type-dependent, so a base's
stated test beam doesn't carry over to new panels after an enclosure.type change (baseline() doesn't state it, so no
caller that builds on it has to restate it).

EIGHTH PASS (1.15), after an independent review of 1.14 found one gap: a base's panel_rated_beam_mm still carried
over to a new panel rating stated without an enclosure.type change (a 4,000 W/cm² panel then counted as tested
with the old panel's 3 mm beam and passed LAS-13 at 0.3 m), directly or by way of another scan-cone surface.
TYPE_DEPENDENT now has enclosure.panel_rated_w_cm2 (restate panel_rated_beam_mm) and enclosure.scan_cone_surfaces
(restate panel_rated_w_cm2 and panel_rated_beam_mm). Only a base that states them is affected; baseline() doesn't.

DESIGN SCHEMA (all lengths in mm unless named otherwise; booleans mean "in the design", not "bought yet")
------------------------------------------------------------------------------------------------------
name: str
laser:      power_w, wavelength_nm, m2, beam_diameter_mm, focal_length_mm,
            hardware_interlock: bool          (the laser's own hardwired interlock input; IPG YLR: yes)
            interlock_channels: int           (IPG YLR: 2 loops)
            fiber_termination: "affixed_collimator" | "qbh_interlocked" | "bare_connector"
            min_stable_power_w: float > 0     (lowest stable output, used for alignment eyewear; taken as stated)
enclosure:  type: "metal_box" | "metal_cabinet" | "commercial_class1" | "laser_panel_kit" | "metal_glovebox"
                  | "vacuum_chamber" | "polymer_glovebox" | "clear_polymer" | "open"
            wall_material: "stainless" | "steel" | "aluminum" | "laser_panel" | "polycarbonate" | "acrylic" | ...
            wall_thickness_mm: float
            class1_claim: "maker_certified" | "design" | "none"
                          (maker_certified: the seller certifies the enclosure Class 1 with the laser power inside;
                           only on type commercial_class1 (1.8);
                           design: we claim Class 1 by construction and must measure it)
            rated_power_w: float | None       (for maker_certified enclosures: the laser power they are rated for)
            beam_path_enclosed: bool          (fiber to plate, no open beam outside the enclosure)
            scan_cone_surfaces: "thick_metal" | "watched" | "rated_panel" | "thin_unwatched" | "unknown"
                          (rated_panel: give scan_cone_min_distance_m and panel_rated_w_cm2, the panel's 100 s rating;
                           1.13: and panel_rated_beam_mm, the 1/e diameter of its test beam, if wider than 1 mm;
                           1.14: type-dependent, and at least 1 mm)
                          (thick_metal: give scan_cone_material, "aluminum" | "steel" | "stainless" | "copper", and
                           scan_cone_thickness_mm; the gate screens that plate at the laser's power (guard_screen))
                          (every surface a stalled or misdirected beam can reach through the process window:
                           thick_metal = a metal plate that guard_screen() passes, watched = a stray-beam sensor in the
                           chain)
            access_panels: [{"name", "tool_free": bool, "interlocked": bool}]
            windows: [{"name", "od_1070": float | None, "eye_accessible": bool, "sees": "direct" | "specular" |
                       "diffuse" | "none", "distance_m": float, "rated_for": "direct" | "diffuse",
                       "rated_w_cm2": float, "rated_s": float, "rated_beam_mm": float (1.13: the rating's test
                       beam, 1/e diameter, >= 1 mm; 1 mm unless stated)}]   (a window rating at 1070 nm, e.g. NoIR YAGW125:
                       300 W/cm² for 100 s; it passes a direct view only if that covers the irradiance at its distance.
                       1.8: "sees" unstated = "direct"; "eye_accessible" unstated = true; a window in the direct or
                       specular beam needs the rating even if no eye reaches it. 1.9: "none" on a window an eye can
                       reach is checked as "diffuse")
interlocks: devices: [{"part", "kind": "tongue_direct_opening" | "coded" | "guard_lock" | "hinge_safety" |
                       "plain_reed" | "microswitch" | "software_only", "channels": int, "on": panel name}]
                       (1.9: every device names its panel and every panel has a name)
            logic: {"part", "kind": "safety_relay" | "safety_controller" | "safety_plc" | "plc" | "software" | "none"
                    | "undocumented" (a bought machine whose maker hasn't documented its interlock circuit),
                    "pl": "a".."e", "manual_reset": bool, "response_ms": float}
            outputs_to_laser_hardware_interlock: bool
            achieved_pl: "a".."e" | None      (your ISO 13849-1 estimate for the guard function)
            key_switch, emission_indicator, estop: bool
            daily_proof_test: bool
service:    eyewear_od_1070: float | None, alignment_power_w: float, controlled_area_plan: bool,
            alignment_power_hw_limited: bool (1.3; default False: a power cap set only in software doesn't count,
                          so eyewear must cover the full beam),
            sop: "written" | "planned" | "none", lso_registration: "done" | "planned" | "none", signs_labels: bool
gas:        inert_gas: "argon" | "nitrogen" | "none", process_flow_lpm, build_hours, chamber_volume_l,
            supply: {"kind": "cylinder" | "liquid_dewar" | "house_line", "gas_m3_each": float, "connected": int,
                     "secured": bool, "regulator_rated": bool, "max_release_lpm": float | None (the most the supply
                     can release with its regulator failed open: an orifice counts only at cylinder pressure),
                     "space": "machine" | "other"}
            supply_shutoff_on_alarm: bool     (the room monitor's relay closes a normally closed supply valve)
            exhaust_to: "building_exhaust" | "outdoors" | "room"
            hepa_on_exhaust: bool
            overpressure: "rated_relief" | "open_vent" | "pressure_switch" | "none"
            chamber_o2_trace: bool            (ppm-range analyzer on the chamber or its exhaust)
            laser_o2_permissive: "hardware" | "software" | "none"
room:       name, machine_space_m3, supply_space_m3, fresh_air_ach: float | None (None = not confirmed, taken as 0),
            supply_space_monitor: bool (1.6: a complete fixed O2 monitor in the cylinders' own space, when
                                    gas.supply.space is "other")
            o2_monitor: {"fixed": bool, "alarm_pct": float, "sensors": int, "entry_alarm": bool,
                         "relay_to_supply": bool, "part": str}
powder:     material, reactive_metal: bool (1.9: false counts only if known_non_reactive(material); 1.12: give the
            alloy's name alone, from NON_REACTIVE_POWDERS, e.g. "316L" or "IN718"; a supplier, lot or size in the name
            makes it unknown, so put them in a key of your own such as "_lot"),
            inventory_kg: float, maq_kg: float | None (1.6: the Fire Marshal's maximum allowable quantity for this
            powder; needed at 5 lb (2.268 kg) or more),
            handling: "glovebox" | "glove_bag" | "enclosed_transfer" | "open_with_lev" | "open"
            bonded_grounded: bool, vacuum: "class_ii_group_e" | "wet_separator" | "shop_vac" | "none",
            class_d: {"present": bool, "travel_ft": float}, filter_changeout: "inert_bag_out" |
            "controlled_passivation" | "none", dha: "done" | "planned" | "none",
            powder_tested: "done" | "planned" | "none", respirator_program: bool, storage: "closed_grounded" | "open",
            listing: "UL2011_listed" (only on a commercial_class1 machine, 1.9) | "field_evaluation" | "none",
            field_eval_prebooked: bool,
            permit: "done" | "planned" | "none"
electrical: circuits: [{"id", "volts", "breaker_a", "receptacle_a", "hardwired": bool, "loads_a": [continuous A, ...],
                        "assigned_to": str | None, "confirmed_free": True | False | "pending", "new": bool}]
                       ("pending": we will ask Facilities; passes with a need. 1.8: receptacle_a is needed unless
                        hardwired is true, and assigned_to must be given, None meaning E1.0 assigns it to nothing.
                        1.9: not needed on a new circuit or one Facilities confirmed free; "" fails; a hardwired
                        circuit needs isolation "lockable_disconnect")
            control_panel: "UL508A_listed" | "UL508A_practice" | "ad_hoc", equipment_grounded: bool,
            isolation: "cord_and_plug" | "lockable_disconnect" (a disconnect, or the circuit's breaker, that takes a
                       lock: OSHA 1910.147(b) counts a manually operated breaker) | "none", heater_independent_limit: bool,
            safety_supply: "class2_24v" | "other", acceptance: "listed" | "field_evaluation" | "custom_test_data" | "none"

Informational keys, recorded for the other runs and the reader but read by no rule: enclosure.wall_thickness_mm,
interlocks.devices[].part, interlocks.logic.part and response_ms, gas.chamber_volume_l, room.o2_monitor.part and
electrical.circuits[].volts. powder.material is read only to check a non-reactive flag (1.8, 1.9).

The numbers are screening estimates for the design study (method: PR 266's safety_calcs.py and FT-1's day-0
lso_numbers.py). BYU's Laser Safety Officer, EHS and the Fire Marshal decide; nothing here is an approval.
"""
from __future__ import annotations

import copy
import json
import math
import numbers
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass

GATE_VERSION = "1.15"
AREAS = ("laser", "gas", "powder", "electrical")

# ---------------------------------------------------------------------------------------------------------------
# Laser physics (ANSI Z136.1 MPE as tabulated in the NIU manual, PR 266 safety_calcs.py section 1)
# ---------------------------------------------------------------------------------------------------------------
PI = math.pi
MPE_EYE_W_CM2 = 5.0e-3      # 1050-1400 nm, t >= 10 s: 5.0 CC mW/cm^2 with CC = 1 below 1150 nm (Z136.1 via NIU)
MPE_SKIN_W_CM2 = 1.0        # 0.2 CA W/cm^2, CA = 5 at 1050-1400 nm, t >= 10 s
PUPIL_CM2 = PI * 0.35 ** 2  # 7 mm limiting aperture
AEL_CLASS1_W = MPE_EYE_W_CM2 * PUPIL_CM2   # ~1.9 mW; IEC 60825-1:2014 gives 3.9e-4 C4 C7 W = 1.95 mW at 1070 nm
PL_ORDER = "abcde"
PL_REQUIRED_GUARD = "d"     # ISO 13849-1 risk graph: S2 (irreversible eye injury), F1 (lid opened about once a build),
                            # P2 (invisible beam, scarcely avoidable) -> PLr d. An estimate; the LSO's review decides.


E2_TO_E = 1 / math.sqrt(2)  # a Gaussian beam's 1/e diameter (and divergence) is 1/sqrt(2) of its 1/e^2 (D4sigma) value


def nohd_m(power_w: float, phi_full_rad: float, exit_diameter_cm: float = 0.0) -> float:
    """Z136.1 nominal ocular hazard distance in m: (sqrt(4 P / (pi MPE)) - a) / phi, with the divergence phi and the
    exit diameter a at the 1/e irradiance points, as Z136.1 defines them (then 4P/(pi d^2) is the Gaussian peak).
    1.6: laser_numbers() now converts its 1/e^2 values first; 1.0-1.5 passed 1/e^2 values, which gave NHZs sqrt(2)
    too short (140 m instead of 199 m from the focus; PR 266's safety_calcs.py and day0/lso_numbers.py do the same)."""
    power_w, phi_full_rad = _positive("power_w", power_w, allow_zero=True), _positive("phi_full_rad", phi_full_rad)
    exit_diameter_cm = _positive("exit_diameter_cm", exit_diameter_cm, allow_zero=True)        # 1.10
    try:
        v = max(0.0, (math.sqrt(4 * power_w / (PI * MPE_EYE_W_CM2)) - exit_diameter_cm) / phi_full_rad / 100.0)
    except (ZeroDivisionError, OverflowError):
        raise ValueError("nohd_m: the inputs are out of range") from None
    return _finite_result("nohd_m", v)


def od_needed(power_w: float) -> float:
    """Optical density so that power_w through a 7 mm pupil falls to the MPE: log10(H0 / MPE)."""
    power_w = _positive("power_w", power_w, allow_zero=True)   # 1.10: nan gave 0.0
    h = power_w / PUPIL_CM2 / MPE_EYE_W_CM2
    return 0.0 if h <= 1 else _finite_result("od_needed", math.log10(h))   # 1.11: never below 0, as od_diffuse


def laser_numbers(power_w: float = 300.0, wavelength_nm: float = 1070.0, m2: float = 1.1,
                  beam_diameter_mm: float = 5.0, focal_length_mm: float = 254.0, specular_r: float = 0.9,
                  bare_fiber_divergence_rad: float = 0.140, alignment_power_w: float | None = None) -> dict:
    """The hazard numbers the laser rules use. Distances in m, OD dimensionless, irradiance in W/cm^2.
    1.10: ValueError for an argument that isn't a finite number > 0 (>= 0 for alignment_power_w and specular_r)."""
    power_w, wavelength_nm = _positive("power_w", power_w), _positive("wavelength_nm", wavelength_nm)
    m2, beam_diameter_mm = _positive("m2", m2), _positive("beam_diameter_mm", beam_diameter_mm)
    focal_length_mm, specular_r = _positive("focal_length_mm", focal_length_mm), _positive("specular_r", specular_r, True)
    bare_fiber_divergence_rad = _positive("bare_fiber_divergence_rad", bare_fiber_divergence_rad)
    if alignment_power_w is not None:
        alignment_power_w = _positive("alignment_power_w", alignment_power_w, allow_zero=True)
    try:
        out = _laser_numbers(power_w, wavelength_nm, m2, beam_diameter_mm, focal_length_mm, specular_r,
                             bare_fiber_divergence_rad, alignment_power_w)
    except (ZeroDivisionError, OverflowError):
        raise ValueError("laser_numbers: the inputs are out of range (overflow)") from None
    for k, v in out.items():                         # 1.11: inf for a wavelength of 1e-150
        if isinstance(v, float):
            _finite_result(f"laser_numbers ({k})", v)
    return out


def _laser_numbers(power_w, wavelength_nm, m2, beam_diameter_mm, focal_length_mm, specular_r,
                   bare_fiber_divergence_rad, alignment_power_w) -> dict:
    lam = wavelength_nm * 1e-9
    f = focal_length_mm * 1e-3
    w_in = beam_diameter_mm * 1e-3 / 2
    w0 = m2 * lam * f / (PI * w_in)
    zr = PI * w0 ** 2 / (m2 * lam)
    half = w_in / f
    phi_col = 4 * m2 * lam / (PI * beam_diameter_mm * 1e-3)
    align = alignment_power_w if alignment_power_w is not None else 0.1 * power_w
    out = {
        "power_w": power_w,
        "mpe_eye_w_cm2": MPE_EYE_W_CM2,
        "mpe_skin_w_cm2": MPE_SKIN_W_CM2,
        "ael_class1_w": AEL_CLASS1_W,
        "spot_diameter_um": 2 * w0 * 1e6,
        "rayleigh_mm": zr * 1e3,
        "peak_irradiance_w_cm2": 2 * power_w / (PI * (w0 * 100) ** 2),
        "full_angle_after_lens_mrad": 2 * half * 1e3,
        # 1/e^2 divergences and diameters converted to the 1/e values Z136.1's NHZ formula expects (1.6)
        "nhz_collimated_m": nohd_m(power_w, phi_col * E2_TO_E, exit_diameter_cm=beam_diameter_mm / 10 * E2_TO_E),
        "nhz_direct_from_focus_m": nohd_m(power_w, 2 * half * E2_TO_E),
        "nhz_specular_m": nohd_m(specular_r * power_w, 2 * half * E2_TO_E),
        "nhz_bare_fiber_m": nohd_m(power_w, bare_fiber_divergence_rad * E2_TO_E),
        "nhz_diffuse_rho_0p5_m": math.sqrt(0.5 * power_w / (PI * MPE_EYE_W_CM2)) / 100,
        "nhz_diffuse_rho_1_m": math.sqrt(power_w / (PI * MPE_EYE_W_CM2)) / 100,
        "od_eyewear_direct": od_needed(power_w),
        "od_eyewear_alignment": od_needed(align),
        "alignment_power_w": align,
        "od_window_class1_full_beam": max(0.0, math.log10(power_w / AEL_CLASS1_W)),
    }
    # A window that can only see light scattered off the bed (Lambertian, reflectance 1, normal, 0.1 m): conservative
    out["od_window_diffuse_0p1m"] = od_diffuse(power_w, 0.1)
    return out


def _positive(name: str, v, allow_zero: bool = False) -> float:
    """v as a finite float > 0 (>= 0 with allow_zero), else ValueError (1.8: the public helpers refuse nan, inf and
    negative inputs instead of returning nan or a pass)."""
    if isinstance(v, bool) or not isinstance(v, numbers.Real):
        raise ValueError(f"{name} must be a number, got {_r(v)}")
    try:
        f = float(v)
    except (OverflowError, ValueError, TypeError):
        raise ValueError(f"{name} must be a finite number, got {_r(v)}") from None
    if not math.isfinite(f) or f < 0 or (f == 0 and not allow_zero):
        raise ValueError(f"{name} must be a finite number {'>=' if allow_zero else '>'} 0, got {_r(v)}")
    return f


def _finite_result(name: str, v: float) -> float:
    """v if finite, else ValueError (1.9: inputs at the edge of float range gave inf or nan)."""
    if not math.isfinite(v):
        raise ValueError(f"{name}: the inputs are out of range (the result is {v})")
    return v


def _r(v, limit: int = 80) -> str:
    """repr(v), shortened, and never raising (1.8: repr of a 5,000-digit int raises ValueError)."""
    try:
        s = repr(v)
    except Exception:  # noqa: BLE001
        s = f"<{type(v).__name__}>"
    return s if len(s) <= limit else s[:limit - 3] + "..."


def beam_irradiance_w_cm2(power_w: float, distance_m: float, m2: float = 1.1, wavelength_nm: float = 1070.0,
                          beam_diameter_mm: float = 5.0, focal_length_mm: float = 254.0) -> float:
    """Peak irradiance (W/cm²) of the focused beam at distance_m from its focus (Gaussian, the beam past the focus)."""
    power_w, distance_m = _positive("power_w", power_w, allow_zero=True), _positive("distance_m", distance_m, True)
    m2, wavelength_nm = _positive("m2", m2), _positive("wavelength_nm", wavelength_nm)
    beam_diameter_mm, focal_length_mm = _positive("beam_diameter_mm", beam_diameter_mm), _positive("focal_length_mm",
                                                                                                    focal_length_mm)
    try:                                             # 1.9: overflow or underflow raises ValueError, not a crash
        lam, f, w_in = wavelength_nm * 1e-9, focal_length_mm * 1e-3, beam_diameter_mm * 1e-3 / 2
        w0 = m2 * lam * f / (PI * w_in)
        zr = PI * w0 ** 2 / (m2 * lam)
        w = w0 * math.sqrt(1 + (distance_m / zr) ** 2) * 100
        e = 2 * power_w / (PI * w ** 2)
    except (ZeroDivisionError, OverflowError):
        raise ValueError("beam_irradiance_w_cm2: the optics are out of range (overflow)") from None
    return _finite_result("beam_irradiance_w_cm2", e)



# Beam-size factor (1.13, after PR 419's day0/safety_kit.py §D). EN 12254 rates a screen for 100 s with a 1 mm (1/e)
# beam, and a wider beam is harder on a screen than its irradiance says: the power density (the EN convention: all the
# power over the 1/e area, which for a Gaussian equals its peak irradiance) is multiplied by F(d) = d^1.2233 (d the 1/e
# diameter in mm, held to 1-15 mm; Gappenach et al. 2015, doi:10.1515/aot-2015-0043, fitted on eyewear plastics, so
# for panels and windows an estimate) before it is compared with the rating. A rating tested with a wider beam gets
# F(d)/F(d_test), never below 1.
BEAM_SIZE_EXP = 1.2233
BEAM_SIZE_D_MM = (1.0, 15.0)


def beam_size_factor(d_mm: float) -> float:
    """F(d) = d^1.2233 for a beam of 1/e diameter d_mm, with d held to 1-15 mm (1.13)."""
    d = _positive("d_mm", d_mm)
    return min(max(d, BEAM_SIZE_D_MM[0]), BEAM_SIZE_D_MM[1]) ** BEAM_SIZE_EXP


def rating_irradiance_w_cm2(power_w: float, distance_m: float, rated_beam_mm: float = 1.0, m2: float = 1.1,
                            wavelength_nm: float = 1070.0, beam_diameter_mm: float = 5.0,
                            focal_length_mm: float = 254.0) -> float:
    """What a panel's or window's 100 s rating (W/cm²) must cover at distance_m past the focus (1.13): the beam's
    power density (the power over its 1/e area, equal to the Gaussian's peak irradiance, which 1.2-1.12 compared) times
    the beam-size factor F(d)/F(rated_beam_mm), at least 1. rated_beam_mm is the 1/e diameter of the beam the rating
    was tested with: 1 mm (EN 12254's) unless the maker states it, and at least 1 mm (1.14: the fit starts there, and
    a narrower test beam would overstate the rating, so ValueError)."""
    peak = beam_irradiance_w_cm2(power_w, distance_m, m2, wavelength_nm, beam_diameter_mm, focal_length_mm)
    k_test = beam_size_factor(rated_beam_mm)
    if float(rated_beam_mm) < BEAM_SIZE_D_MM[0]:
        raise ValueError(f"rating_irradiance_w_cm2: rated_beam_mm {_r(rated_beam_mm)} is under 1 mm, where the beam-size "
                         "factor isn't fitted; give a rating tested with a beam of 1 mm or more")
    if peak == 0:
        return 0.0
    w_mm = math.sqrt(2 * float(power_w) / (PI * peak)) * 10          # 1/e² radius, from the peak
    k = max(1.0, beam_size_factor(math.sqrt(2) * w_mm) / k_test)      # the 1/e diameter is sqrt(2) times it
    return _finite_result("rating_irradiance_w_cm2", peak * k)

# Beam-catch screening (1.7): PR 266 safety_calcs.py §2's steady-state model, at the design's power.
# rho kg/m3, c J/kgK, Tmelt C (the solidus for an alloy), L J/kg, k W/mK, absorptance cold, absorptance hot (molten,
# oxidized or sooted). 1.8: each entry is an envelope over the alloys a builder might call by that name, after the
# second review found 1.7's "aluminum" was 6061 (k 167, 600 C), which overstates 5083's or 7075's limit by half.
GUARD_METALS = {
    # the lowest conductivity of the common plate alloys (5083-O, 117 W/mK) with the lowest solidus (7075, 477 C):
    # 1/4 in. holds to ~1.3 kW, where 6061 alone holds to ~2.2 kW at its 582 C solidus. PR 266's absorptances.
    "aluminum": (2660, 900, 477, 397e3, 117, 0.08, 0.40),
    # PR 266 "Steel mild" with the absorptances Bergström et al. 2007 measured at 1.06 um (via Edison task d071c346):
    # 0.52 cold-rolled, 0.86 with mill scale or oxide (1.7 used PR 266's 0.35 and 0.60)
    "steel": (7850, 490, 1500, 270e3, 50, 0.52, 0.86),
    # PR 266 "Steel 304"; Bergström: 0.37 cold-rolled, 0.56 hot-rolled (PR 266's hot 0.60 kept, the higher)
    "stainless": (8000, 500, 1400, 270e3, 16, 0.37, 0.60),
    # C110 handbook values; 0.05 polished; 0.80 hot assumes black CuO (no measurement read; 1.7 assumed 0.40)
    "copper": (8960, 385, 1085, 205e3, 390, 0.05, 0.80),
}
GUARD_R_SINK_M = 0.25      # PR 266: heat sunk 0.25 m away (a panel edge), no convection or radiation credit
GUARD_T0_C = 20.0


def guard_screen(power_w: float, material: str, thickness_mm: float) -> dict:
    """Does a bare metal plate hold a stalled beam of power_w? PR 266 safety_calcs.py §2's steady-state screening,
    run with the hot absorptance (steady state is the worst case in time, with no convection credit):

    - sheet: the plate's centre rise with the heat sunk 0.25 m away, dT = a P (ln(R / t) + 0.5) / (2 pi k t), taking
      the plate's thickness t as the heated radius (conservative for a spot smaller than t), stays below melting;
    - pool: the melt pool under the spot, bounded by a point source on a half-space, r = a P / (2 pi k dT_melt),
      stays within half the plate's thickness.

    The surface under the spot can still melt a little; the screening is about burning through. Black-anodized,
    painted or coated plates absorb more than these values: use "watched" or a rated panel for those. A test
    (IEC 60825-4) decides. Returns the numbers, "pass" and "p_max_w", the highest power the plate passes at.
    1.8: raises ValueError for an unknown material or a power or thickness that isn't a finite number > 0."""
    if not isinstance(material, str) or material not in GUARD_METALS:
        raise ValueError(f"material must be one of {', '.join(GUARD_METALS)}, got {_r(material)}")
    power_w, thickness_mm = _positive("power_w", power_w), _positive("thickness_mm", thickness_mm)
    rho, c, tm, lat, k, a_c, a_h = GUARD_METALS[material]
    try:                                             # 1.9: a thickness that underflows raises ValueError
        t = float(thickness_mm) / 1e3
        dtm = tm - GUARD_T0_C
        f = max(math.log(GUARD_R_SINK_M / t), 0.0) + 0.5
        f /= 2 * PI * k * t
        sheet_hot, sheet_cold = a_h * power_w * f, a_c * power_w * f
        pool_mm = a_h * power_w / (2 * PI * k * dtm) * 1e3
        p_sheet = dtm / (a_h * f)
        p_pool = (t / 2) * 2 * PI * k * dtm / a_h
    except (ZeroDivisionError, OverflowError, ValueError):
        raise ValueError(f"guard_screen: power_w {_r(power_w)} or thickness_mm {_r(thickness_mm)} is out of range") from None
    for nm, v in (("sheet rise", sheet_hot), ("melt pool", pool_mm), ("p_max", min(p_sheet, p_pool))):
        _finite_result(f"guard_screen ({nm})", v)
    why = []
    if sheet_hot >= dtm:
        why.append(f"the plate would reach {GUARD_T0_C + sheet_hot:.0f} °C at hot absorptance (melts at {tm} °C)")
    if pool_mm > thickness_mm / 2:
        why.append(f"the melt pool reaches {pool_mm:.1f} mm, over half the {thickness_mm} mm plate")
    return {"material": material, "thickness_mm": float(thickness_mm), "power_w": float(power_w),
            "sheet_rise_hot_k": sheet_hot, "sheet_rise_cold_k": sheet_cold, "melt_pool_mm": pool_mm,
            "p_max_w": min(p_sheet, p_pool), "pass": not why, "why": "; ".join(why)}


def od_diffuse(power_w: float, distance_m: float, rho: float = 1.0) -> float:
    """OD for a window that sees only diffuse light from the bed at distance_m (Lambertian, normal, point-source MPE)."""
    power_w, distance_m = _positive("power_w", power_w, allow_zero=True), _positive("distance_m", distance_m)
    rho = _positive("rho", rho, allow_zero=True)              # 1.10: nan gave 0.0
    if rho > 1:
        raise ValueError(f"rho must be a reflectance in [0, 1], got {_r(rho)}")
    if power_w == 0 or rho == 0:
        return 0.0
    try:                                             # 1.9: a distance that underflows raises ValueError
        e = rho * power_w / (PI * (distance_m * 100) ** 2)   # W/cm^2
        od = max(0.0, math.log10(e / MPE_EYE_W_CM2))
    except (ZeroDivisionError, OverflowError, ValueError):
        raise ValueError(f"od_diffuse: power_w {_r(power_w)} or distance_m {_r(distance_m)} is out of range") from None
    return _finite_result("od_diffuse", od)


# ---------------------------------------------------------------------------------------------------------------
# Argon arithmetic (well-mixed space, PR 266 safety_calcs.py section 3)
# ---------------------------------------------------------------------------------------------------------------
O2_AIR = 20.9
O2_DEFICIENT = 19.5        # OSHA 29 CFR 1910.134(b): oxygen-deficient atmosphere is below 19.5 % by volume
O2_DANGER = 16.0           # below ~16 %: dizziness, impaired judgement follows (LBNL table, PR 266 safety.md 5.2)
CB154_FLOOR_M2 = 25.8 * 31.4 * 0.3048 ** 2          # byu-vcl cb154.pdf, 25.8 x 31.4 ft
CB154_CEILING_M = 2.74                               # 9 ft: an assumption (not on the public plan); lower = worse
CB154_ROOM_M3 = CB154_FLOOR_M2 * CB154_CEILING_M     # ~206 m^3
CB154_CONTAINMENT_M3 = 1300 * 0.3048 ** 3            # ~36.8 m^3, implied by the dehumidifier's CFM and ACH (cb154-facility.md)


def o2_after_release(gas_m3: float, space_m3: float, o2_0: float = O2_AIR) -> float:
    """O2 % after gas_m3 of inert gas mixes into space_m3 and pushes the same volume out (no fresh air).
    1.10: ValueError for a negative gas volume, a space that isn't > 0, or a non-finite argument."""
    gas_m3, space_m3 = _positive("gas_m3", gas_m3, allow_zero=True), _positive("space_m3", space_m3)
    o2_0 = _positive("o2_0", o2_0)
    try:
        return _finite_result("o2_after_release", o2_0 * math.exp(-gas_m3 / space_m3))
    except (ZeroDivisionError, OverflowError):
        raise ValueError("o2_after_release: the inputs are out of range") from None


def o2_steady(leak_lpm: float, space_m3: float, fresh_ach: float, o2_0: float = O2_AIR) -> float:
    """Steady O2 % for a continuous leak into a space with fresh_ach once-through air changes per hour.
    1.10: ValueError for a negative or non-finite argument, or a space that isn't > 0."""
    leak_lpm, space_m3 = _positive("leak_lpm", leak_lpm, allow_zero=True), _positive("space_m3", space_m3)
    fresh_ach, o2_0 = _positive("fresh_ach", fresh_ach, allow_zero=True), _positive("o2_0", o2_0)
    try:
        q_vent = fresh_ach * space_m3          # m^3/h
        q_leak = leak_lpm * 60 / 1000          # m^3/h
        return _finite_result("o2_steady", o2_0 if q_leak <= 0 else o2_0 * q_vent / (q_vent + q_leak))
    except (ZeroDivisionError, OverflowError):
        raise ValueError("o2_steady: the inputs are out of range") from None


def o2_after_hours(leak_lpm: float, hours: float, space_m3: float, fresh_ach: float, o2_0: float = O2_AIR) -> float:
    """O2 % after a continuous leak for `hours` (well mixed, fresh_ach of once-through air).
    1.10: ValueError for a negative or non-finite argument, or a space that isn't > 0."""
    leak_lpm, hours = _positive("leak_lpm", leak_lpm, allow_zero=True), _positive("hours", hours, allow_zero=True)
    space_m3, fresh_ach = _positive("space_m3", space_m3), _positive("fresh_ach", fresh_ach, allow_zero=True)
    o2_0 = _positive("o2_0", o2_0)
    try:
        q_vent = fresh_ach * space_m3
        q_leak = leak_lpm * 60 / 1000
        if q_vent + q_leak <= 0:
            return o2_0
        x_ss = o2_0 * q_vent / (q_vent + q_leak)
        return _finite_result("o2_after_hours", x_ss + (o2_0 - x_ss) * math.exp(-(q_vent + q_leak) * hours / space_m3))
    except (ZeroDivisionError, OverflowError):
        raise ValueError("o2_after_hours: the inputs are out of range") from None


# ---------------------------------------------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Rule:
    id: str
    area: str
    text: str
    source: str
    url: str = ""
    read: str = ""          # how the source was read: "read", "secondary", "not read (paywalled)", ...


_Z1361 = "ANSI Z136.1-2022 (paywalled; working parts read through university manuals: NIU, Stanford)"
_Z1369 = "ANSI Z136.9-2013 (manufacturing environments; paywalled, not read)"
_CFR = "21 CFR 1040.10"
_CFR_URL = "https://www.law.cornell.edu/cfr/text/21/1040.10"
_IFC319 = "IFC 2024 §319 (Utah State Fire Code since 2026-07-01, HB 45 (2026)); text read from the 2025 California Fire Code §319, which reproduces it"
_IFC319_URL = "https://gocodebook.com/library/us/ca/ca-fire-code/chapter-3-general-requirements/section-319-additive-manufacturing-3d-printing"
_IFC5307_URL = "https://gocodebook.com/library/us/ca/ca-fire-code/chapter-53-compressed-gases/section-5307-compressed-gases-not-otherwise-regulated"

_SCHEMA_RULE = ("The design states this area's inputs in the gate's schema: booleans are true or false, every choice is one "
                "of the listed values, numbers are finite and in range, no key is unknown (a misspelling is not ignored), "
                "and nothing is inherited across a change of type. Anything else fails, and so does an input the gate "
                "can't evaluate.")
_SCHEMA_SRC = "gate.py design schema (1.6: fail closed, after an independent review found inputs that passed by default)"

RULES: tuple[Rule, ...] = (
    Rule("LAS-00", "laser", _SCHEMA_RULE + " The laser numbers hold for 1050-1150 nm only.", _SCHEMA_SRC, "", "repo"),
    # ---- laser ----
    Rule("LAS-01", "laser", "The beam is inside an opaque enclosure in operation (program rule: Class 1 in operation, Class 4 only for service). "
         "A clear polymer box or polymer glovebox is not a laser enclosure.",
         f"{_Z1361} §4.3 engineering controls (enclosed beam path); {_Z1369}; IEC 60825-4 guards (paywalled); "
         "Edison review of Heriot-Watt's polymer box (fast-track README §3.7)", "", "secondary"),
    Rule("LAS-02", "laser", "The design claims Class 1 in operation, either certified by the enclosure's maker for this laser power or "
         "by our own construction (then measured at every seam and window before first powder).",
         f"{_CFR}(f)(1) protective housing; IEC 60825-1:2014 Class 1 (AEL 1.95 mW at 1070 nm, t > 100 s)", _CFR_URL, "read (CFR); IEC paywalled"),
    Rule("LAS-03", "laser", "Every window an eye can reach has OD at 1070 nm >= what it can see: the full beam's Class 1 OD if it can see the "
         "direct or specular beam (and a rating for the direct beam), else the diffuse OD at its distance. A window no eye "
         "can reach still needs the direct-beam rating if the beam can reach it, since a window that burns through "
         "opens the enclosure; one rated only for diffuse light can't see the direct beam. A window that doesn't say "
         "what it sees is taken to see the direct beam (1.8), and one an eye can reach that \"sees none\" is checked "
         "for diffuse light (1.9).",
         f"{_Z1361} §4.6 / Appendix optical density; IEC 60825-4 (window rating); OD = log10(H0/MPE)", "", "secondary"),
    Rule("LAS-04", "laser", "The beam path is enclosed from the fiber to the plate, and the fiber ends in an affixed collimator or an "
         "interlocked connector (a bare fiber end is a ~28 m hazard).",
         f"{_CFR}(f)(1); {_Z1361} enclosed beam path; IPG YLR data sheet (affixed 5 mm collimator up to 400 W)", _CFR_URL, "read (CFR)"),
    Rule("LAS-05", "laser", "Every enclosure panel that opens without tools is interlocked so that opening it stops emission, and "
         "so is at least one panel: the chamber is opened every build to load powder and take out the part, and "
         "(f)(2) covers a panel removed during operation or maintenance whether or not it needs tools (1.8). Every "
         "panel has a name, no two panels share one, and every interlock device names the panel it is on (1.9, 1.10).",
         f"{_CFR}(f)(2) safety interlocks", _CFR_URL, "read"),
    Rule("LAS-06", "laser", "Interlock devices are safety-rated: direct-opening (IEC 60947-5-1 Annex K), coded (ISO 14119) or guard-locking. "
         "Plain reed switches, microswitches and software do not count.",
         "ISO 14119:2024 and IEC 60947-5-1 Annex K (paywalled; Omron D4NS catalog read); control/README.md §2",
         "https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf", "secondary"),
    Rule("LAS-07", "laser", "Each interlock device has two channels (Category 3), a safety relay or safety controller (PL >= d) takes "
         "them, and its outputs open the laser's hardware interlock loops (with a single-loop laser the second output "
         "must remove power or close a shutter, which the gate notes but can't see); the guard function reaches PLr d "
         "(ISO 13849-1), by the designer's estimate. Software may only request emission.",
         "ISO 13849-1:2023 risk graph (paywalled; PLr estimated S2-F1-P2 = d); Omron G9SE data sheet (PLe/Cat 4); "
         "IPG YLR guide (two interlock loops)", "", "secondary"),
    Rule("LAS-08", "laser", "Emission resumes only after a manual reset following an interlock trip or a power loss.",
         f"{_CFR}(f)(10) manual reset; Omron G9SE-201 manual-reset input", _CFR_URL, "read"),
    Rule("LAS-09", "laser", "A removable key is needed to enable the laser.", f"{_CFR}(f)(4) key control; {_Z1361} Class 4 controls",
         _CFR_URL, "read"),
    Rule("LAS-10", "laser", "A visible emission indicator lights before and during emission.",
         f"{_CFR}(f)(5) emission indicator; {_Z1361} warning systems", _CFR_URL, "read"),
    Rule("LAS-11", "laser", "The laser has a remote interlock connector (at least one interlock loop), and the chain is wired into it.",
         f"{_CFR}(f)(3) remote interlock connector", _CFR_URL, "read"),
    Rule("LAS-12", "laser", "An emergency stop removes laser enable, motion and heat.",
         "NFPA 79 §10.7 / ISO 13850 (paywalled, not read); PR 266 safety.md §4.4", "", "not read (paywalled)"),
    Rule("LAS-13", "laser", "A stalled or misdirected beam can't burn out: every surface reachable through the process window is "
         "a metal plate that holds at the laser's power, a rated laser panel far enough from the focus, or watched by a "
         "stray-beam sensor in the safety chain. For a plate the gate runs PR 266's steady-state screening at the "
         "design's power with the hot absorptance: the plate, heat sunk 0.25 m away, stays below its melting point, and "
         "the melt pool under the spot stays within half its thickness (guard_screen; 1/4 in. aluminum, taken as the "
         "weakest common alloy, holds to ~1.3 kW, 3 mm 304 stainless only to ~140 W). A maker's Class 1 certification at "
         "the laser's power covers a bought machine's own enclosure (type commercial_class1) without the screening.",
         "IEC 60825-4 passive and active guards (paywalled); PR 266 safety_calcs.py §2 burn-through screening; "
         "MIT stray-beam thermistors (Griggs et al. 2022, via Edison)", "", "secondary"),
    Rule("LAS-14", "laser", "Service with the guard open is Class 4: eyewear OD at 1070 nm >= the full beam's OD (the alignment "
         "power's OD only if a hardware cap holds the laser there), a temporary controlled area and a written SOP "
         "(alignment with the guide laser or the lowest stable power).",
         f"{_Z1361} §4.4 (controlled area), §4.6 (PPE), alignment procedures; {_Z1369}", "", "secondary"),
    Rule("LAS-15", "laser", "The laser is registered with BYU's laser safety program before first light.",
         "BYU Risk Management and Safety, Laser Safety program (page needs a BYU login; not read)",
         "https://risk.byu.edu/ehs/shp/laser-safety", "not read (login)"),
    Rule("LAS-16", "laser", "Warning signs and labels are on the machine and at the room or area entry.",
         f"{_CFR}(g) labels; {_Z1361} §4.7 signs", _CFR_URL, "read (CFR)"),
    # ---- gas ----
    Rule("GAS-00", "gas", _SCHEMA_RULE, _SCHEMA_SRC, "", "repo"),
    Rule("GAS-01", "gas", "Where a release can make the space O2-deficient, a fixed O2 monitor alarms at 19.5 % or higher, audibly "
         "and visibly inside and at the entry, and its relay closes the argon supply.",
         "IFC 2024 §319.3.9 -> §5307.2: ventilation per §5004.3 (not read), or a gas detection system or approved O2-depletion alarm, audible and visible in the room (§5307.2.1); "
         "OSHA 29 CFR 1910.134(b) (19.5 %); CGA P-1 / SB-2 practice (paywalled)", _IFC5307_URL, "read (§319.3.9; §5307 via the 2025 California Fire Code)"),
    Rule("GAS-02", "gas", "A full release of every connected cylinder can't take the space below 16 % O2 (below 19.5 % only with GAS-01's "
         "detection), and a supply leak at its maximum flow is stopped by the monitor or diluted by confirmed ventilation. "
         "With an inert gas, the design says where the supply is and how many cylinders are connected, and the gas it "
         "flows comes from them: cylinders that hold something (1.8, 1.9).",
         "OSHA 29 CFR 1910.134(b); IFC 2024 §5307.2 (via the 2025 California Fire Code); program rule from PR 266 safety.md §5 (LBNL effects table)",
         "", "secondary"),
    Rule("GAS-03", "gas", "Process exhaust goes to the building exhaust or outdoors, unless the room's confirmed fresh air keeps it "
         ">= 19.5 % through a whole build.",
         "IFC 2024 §319.3.9 (ventilation); FT-1 day-0 plan (exhaust to the building exhaust)", _IFC319_URL, "read (§319.3.9)"),
    Rule("GAS-04", "gas", "Cylinders are secured against falling, with a regulator rated for the cylinder and the gas (CGA 580 for argon); "
         "use the smallest cylinder that does the job.",
         "IFC 2024 §5303.5.3 (not read); BYU chemical hygiene plan (smallest cylinder, strap or chain; read by PR 266)", "", "secondary"),
    Rule("GAS-05", "gas", "The chamber can't be pressurized past its rating: a rated relief, a vent that can't be closed, or a pressure "
         "switch in the supply chain.",
         "Design rule (FT-1 README: blocked exhaust takes the box from +10 to +22 mbar in 0.23 s; structural FEA, door opens at +22 mbar)",
         "", "repo"),
    Rule("GAS-06", "gas", "With reactive metal powder, chamber O2 is measured in ppm and lasing needs it below the set point. "
         "Reactive powders need argon: titanium, magnesium, zirconium and lithium react with nitrogen, and the gate doesn't "
         "try to tell which aluminum alloys nitrogen could inert. Nitrogen counts only for a powder marked non-reactive "
         "that the gate knows to be non-reactive (1.10, 1.11; a conservative program rule).",
         "IFC 2024 §319.3.6 -> NFPA 484 (AM provisions, paywalled); industry practice (LPBF makers interlock lasing on chamber O2); "
         "nitrogen: AIST Safety First, Nov. 2020 (some metals react with nitrogen, so argon; via a search summary), NFPA 484 "
         "(not read)",
         _IFC319_URL, "secondary"),
    Rule("GAS-07", "gas", "The exhaust passes a HEPA filter before it leaves the machine (condensate stays in a filter that can be "
         "changed under argon).",
         "IFC 2024 §319.3.7 (ancillary equipment approved for combustible powders); NFPA 484 (not read)", _IFC319_URL, "read (§319.3.7)"),
    # ---- powder ----
    Rule("POW-00", "powder", _SCHEMA_RULE, _SCHEMA_SRC, "", "repo"),
    Rule("POW-01", "powder", "A dust hazard analysis (DHA) covers the powder, the machine and its filter before first powder.",
         "NFPA 660 (2025) Ch. 7 (DHA) and Ch. 22 (metals, 22.15 AM), which absorbed NFPA 652 and 484 (paywalled; free read needs an NFPA account)",
         "", "not read (account)"),
    Rule("POW-02", "powder", "The powder's combustibility is tested (or test data accepted by the fire code official).",
         "IFC 2024 §319.3.4 powder evaluation (NFPA 484 or 652 tests)", _IFC319_URL, "read"),
    Rule("POW-03", "powder", "Powder is loaded and unloaded in a glovebox, glove bag or enclosed transfer; never poured open.",
         "NFPA 660 Ch. 22 (not read); FT-1 plan (glovebox); PR 266 safety.md §7", "", "secondary"),
    Rule("POW-04", "powder", "Every conductive part in the powder path is bonded and grounded.",
         "NFPA 77 and NFPA 660 Ch. 22 (paywalled; values as usually quoted, PR 266 safety.md §7.3)", "", "not read (paywalled)"),
    Rule("POW-05", "powder", "Cleanup uses a vacuum listed for combustible metal dust (Class II Div 1 Group E) or a wet separator; never "
         "a shop vacuum.",
         "IFC 2024 §319.3.7 (vacuuming equipment designed and approved); NFPA 660 Ch. 22 (not read)", _IFC319_URL, "read (§319.3.7)"),
    Rule("POW-06", "powder", "A Class D extinguisher is within 75 ft of travel; no water on a metal fire.",
         "NFPA 10 Class D travel distance (paywalled; BYU Fire Marshal: 'an extinguisher within 75 feet', read by PR 266)", "", "secondary"),
    Rule("POW-07", "powder", "Inventory: at 5 lb (2.268 kg) or more, notify the local emergency response agency and keep a written "
         "emergency plan; stay within the IFC Chapter 50 maximum allowable quantities. At 5 lb or more the gate needs the Fire "
         "Marshal's MAQ for this powder (powder.maq_kg): Chapter 50's limit depends on how the powder is classified.",
         "NFPA 660 22.10.1.1 (as quoted in FT-1 day0/README.md); IFC 2024 §319.3.8; IFC Chapter 50 tables (not read)",
         _IFC319_URL, "secondary"),
    Rule("POW-08", "powder", "The filter and condensate are changed under argon and bagged out, or passivated by a written controlled "
         "procedure.", "EOS condensate notice and Sintavia practice (via PR 266 safety.md §7.2); NFPA 660 (not read)", "", "secondary"),
    Rule("POW-09", "powder", "Anyone opening the chamber or handling powder outside the glovebox is in BYU's respiratory protection program.",
         "OSHA 29 CFR 1910.134", "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134", "read"),
    Rule("POW-10", "powder", "Powder is stored in closed, labeled, grounded containers, away from water.",
         "NFPA 660 Ch. 22 (not read); PR 266 safety.md §7.3", "", "secondary"),
    Rule("POW-11", "powder", "The printer is listed to UL 2011, or approved after a field evaluation by an approved agency. "
         "Only a bought machine (enclosure type commercial_class1) arrives listed; one we build or assemble is "
         "field-evaluated (1.9).",
         "IFC 2024 §319.3.2 (an LPBF on argon is 'industrial': §319.2.1 item 4 excludes inert gas)", _IFC319_URL, "read"),
    Rule("POW-12", "powder", "An operational permit from the fire code official before industrial AM begins.",
         "IFC 2024 §319.3.1", _IFC319_URL, "read"),
    Rule("POW-13", "powder", "Industrial AM only in an occupancy associated with manufacturing and within Chapter 50 quantities: the "
         "Fire Marshal's reading for a university lab (Group B) is needed for any LPBF, bought or assembled. Advisory: "
         "the gate can't evaluate it, so it never fails; it is noted on every design and asked in the permit (POW-12).",
         "IFC 2024 §319.3.12", _IFC319_URL, "read"),
    # ---- electrical ----
    Rule("ELE-00", "electrical", _SCHEMA_RULE, _SCHEMA_SRC, "", "repo"),
    Rule("ELE-01", "electrical", "Each circuit's continuous load is <= 80 % of its breaker, and each cord-and-plug load <= 80 % of its "
         "receptacle (16 A on a 20 A circuit). Each circuit gives its receptacle's rating or says it is hardwired (1.8).",
         "NFPA 70 (NEC 2023) 210.19(A), 210.20(A), 210.21(B)(2) (free read needs an NFPA account; as usually quoted)", "", "secondary"),
    Rule("ELE-02", "electrical", "Every circuit the design uses is free: not assigned to another instrument on R4939's sheet E1.0 "
         "unless Facilities confirms it, or new. Each circuit that isn't new or confirmed free says what E1.0 assigns it to "
         "(null if nothing; 1.8, 1.9).",
         "CB 154 sheet E1.0 (fast-track day0/cb154-facility.md)", "", "repo"),
    Rule("ELE-03", "electrical", "The control panel is UL 508A listed, or built to UL 508A practice (listed parts, branch protection, "
         "SCCR marked) and accepted by field evaluation or OSHA's custom-equipment route.",
         "NEC 409 (industrial control panels; not read); UL 508A (paywalled)", "", "not read (paywalled)"),
    Rule("ELE-04", "electrical", "All exposed metal is bonded to the equipment grounding conductor.",
         "NEC 250.4, 250.110 (not read); NFPA 79 Ch. 8 (not read)", "", "not read (paywalled)"),
    Rule("ELE-05", "electrical", "Energy isolation can be locked out: a lockable disconnect, or a cord and plug under the servicer's "
         "exclusive control. A hardwired circuit has no plug to pull, so it needs the lockable disconnect (1.9).",
         "OSHA 29 CFR 1910.147(a)(2)(iii)(A) (cord and plug under exclusive control); 1910.147(c)(2)(iii) (new "
         "equipment: isolating devices designed to accept a lockout device)",
         "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147", "read"),
    Rule("ELE-06", "electrical", "Heaters have an independent, latching over-temperature limit.",
         "PR 266 safety.md §8 design rule (CN708 latching limit and 240 °C cutoff); NFPA 79 (not read)", "", "repo"),
    Rule("ELE-07", "electrical", "The safety circuit runs on a limited-energy 24 VDC supply with the relay maker's fusing.",
         "Omron G9SE data sheet (24 VDC supply, fuse); NEC 725 Class 2 (not read)", "", "secondary"),
    Rule("ELE-08", "electrical", "The assembled machine is 'acceptable' to OSHA: listed, field-evaluated, or custom-made equipment "
         "with test data the employer keeps. 'Listed' means the machine itself is listed (UL 2011, powder.listing; 1.8), "
         "which only a bought machine can be (1.9).", "OSHA 29 CFR 1910.303(a) and 1910.399 'Acceptable' (c)",
         "https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.399", "read"),
)
RULE_BY_ID = {r.id: r for r in RULES}

# Approval and paperwork tracks, in weeks (low, expected, high). No BYU office publishes a timeline: all are estimates.
# 1.4: widened after Edison's literature query (desktop-lpbf/edison/pareto-safety-approval), which found no published
# timelines either; its practice-based estimates: field evaluation 4-12 weeks from request ($5,000-25,000+), LSO review
# of a lab-built enclosure 2-8+ weeks against 1-4 for a commercial one, fire permit 4-12 weeks. UL's field-evaluation
# page says the label goes on during the visit if the machine complies.
NEED_WEEKS = {
    "LSO": ("BYU laser safety program: register the laser, approve the SOP and service rules, walk through before first light",
            "BYU RMS (laser safety)", (1, 2, 4), "parallel"),
    "LSO_CUSTOM": ("BYU laser safety program for a lab-built Class 1 enclosure: design review of the enclosure, interlocks and "
                   "windows, registration, SOP and service rules (the measurement is a separate step after assembly)",
                   "BYU RMS (laser safety)", (1, 3, 8), "parallel"),
    "SOP": ("Write the Class 4 service/alignment SOP and the operating SOP (template from BYU's metal-AM lab)",
            "lab", (0.5, 1, 2), "parallel"),
    "EHS": ("EHS confirms its aluminum approval covers this machine's powder steps, PPE and storage",
            "BYU RMS (EHS)", (1, 2, 4), "parallel"),
    "DHA": ("Dust hazard analysis for the powder, the machine and its filter (NFPA 660 Ch. 7)", "lab + EHS", (1, 3, 6), "parallel"),
    "POWDER_TEST": ("Powder combustibility data for the fire code official (IFC §319.3.4): published AlSi10Mg data if accepted, "
                    "else a lab test (Kst, MIE)", "lab / test lab", (0, 2, 8), "parallel"),
    "PERMIT": ("IFC §319.3.1 operational permit and the §319.3.12 occupancy reading from the fire code official",
               "BYU Fire Marshal Office", (1, 3, 8), "parallel"),
    "FIELD_EVAL": ("Field evaluation of the assembled machine by an approved agency (IFC §319.3.2), requested after assembly: "
                   "scheduling, the visit, and rework if it fails", "an NRTL or NFPA 790 field evaluation body, booked by BYU",
                   (2, 4, 12), "after_assembly"),
    "FIELD_EVAL_PREBOOKED": ("Field evaluation booked during procurement for the week after assembly; label on site if it "
                             "passes, rework and a second visit if not", "an NRTL or NFPA 790 field evaluation body, booked by BYU",
                             (0.5, 1.5, 6), "after_assembly"),
    "LISTED_INSPECTION": ("Fire Marshal and LSO inspection of a listed machine as installed", "BYU RMS + Fire Marshal", (0.5, 1, 2),
                          "after_assembly"),
    "CLASS1_MEASURE": ("Measure accessible emission at every seam and window at full power (power meter), with the LSO",
                       "lab + LSO", (0.2, 0.5, 1), "after_assembly"),
    "TEST_DATA": ("OSHA 1910.399 custom-equipment test record: grounding continuity, insulation, interlock proof tests",
                  "lab", (0.2, 0.5, 1), "after_assembly"),
    "CIRCUIT_CONFIRM": ("Facilities confirms an assigned CB 154 circuit is free", "BYU Physical Facilities", (0.5, 1, 2), "parallel"),
    "CIRCUIT_NEW": ("New branch circuit in CB 154 (revision to work order R4939)", "BYU Physical Facilities", (2, 4, 8), "parallel"),
    "EXHAUST": ("Connect the machine's exhaust to the building exhaust (duct and a flow check)", "BYU Physical Facilities", (1, 3, 6),
                "parallel"),
    "ERP": ("Notify the local emergency response agency and write the emergency plan (5 lb or more of powder)", "lab + EHS",
            (0.5, 1, 2), "parallel"),
    "RESPIRATOR": ("Respirator medical clearance and fit test in BYU's respiratory protection program", "BYU RMS", (1, 2, 4),
                   "parallel"),
}


NEED_KEYS = ("LSO", "SOP", "EHS", "DHA", "POWDER_TEST", "PERMIT", "FIELD_EVAL", "FIELD_EVAL_PREBOOKED", "LISTED_INSPECTION",
             "CLASS1_MEASURE", "TEST_DATA", "CIRCUIT_CONFIRM", "CIRCUIT_NEW", "EXHAUST", "ERP", "RESPIRATOR")
"""The keys a need can carry. Callers group needs by key (the optimizer's gatelink.needs_weeks does), so a new approval
track comes in as a variant of an existing key, named in the need's "variant" field, never as a new key. LSO_CUSTOM
(the LSO's review of a lab-built enclosure, 1.4) is reported under "LSO" since 1.5."""


def _need(key: str, rule: str, variant: str | None = None) -> dict:
    what, who, weeks, when = NEED_WEEKS[variant or key]
    n = {"key": key, "rule": rule, "what": what, "who": who, "weeks": list(weeks), "when": when, "estimate": True}
    if variant:
        n["variant"] = variant
    return n


def _get(d: dict, path: str, default=None):
    cur = d
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return default
        cur = cur[part]
    return cur


_MISSING = object()


class _Area:
    def __init__(self, name: str):
        self.name = name
        self.failed: list[dict] = []
        self.needs: list[dict] = []
        self.notes: list[str] = []

    def fail(self, rule_id: str, why: str):
        r = RULE_BY_ID[rule_id]
        self.failed.append({"rule": rule_id, "text": r.text, "why": why, "source": r.source})

    def need(self, key: str, rule_id: str, variant: str | None = None):
        self.needs.append(_need(key, rule_id, variant))

    def result(self) -> dict:
        return {"pass": not self.failed, "failed": self.failed, "needs": self.needs, "notes": self.notes}


def _req(area: _Area, d: dict, path: str, rule_id: str):
    """Value at path, or record 'not specified' against rule_id and return _MISSING."""
    v = _get(d, path, _MISSING)
    if v is _MISSING or v is None:
        area.fail(rule_id, f"not specified: {path}")
        return _MISSING
    return v


def _req_true(area: _Area, d: dict, path: str, rule_id: str, why: str) -> None:
    """Fail rule_id unless the value at path is exactly True (None fails as 'not specified'; 1.6)."""
    v = _req(area, d, path, rule_id)
    if v is not _MISSING and v is not True:
        area.fail(rule_id, f"{why} ({path} = {v!r})")


# ---------------------------------------------------------------------------------------------------------------
# Schema validation (1.6). None always means "not specified" and is left to the rules, which fail where it matters.
# ---------------------------------------------------------------------------------------------------------------
class _B:                               # a boolean: True or False only
    pass


class _S:                               # a free string
    pass


class _E:                               # one of these values (compared by type and value)
    def __init__(self, *values):
        self.values = values


class _N:                               # a finite number in [lo, hi] (lo excluded if open_lo)
    def __init__(self, lo=0.0, hi=1e9, open_lo=False, integer=False):
        self.lo, self.hi, self.open_lo, self.integer = lo, hi, open_lo, integer


class _L:                               # a list of items
    def __init__(self, item):
        self.item = item


B, S = _B(), _S()
PL_ENUM = _E(*PL_ORDER)
SCHEMA = {
    "name": S,
    "laser": {"power_w": _N(0, 1e5, open_lo=True), "wavelength_nm": _N(150, 20000), "m2": _N(1, 1000),
              "beam_diameter_mm": _N(0, 1000, open_lo=True), "focal_length_mm": _N(0, 1e4, open_lo=True),
              "hardware_interlock": B, "interlock_channels": _N(0, 10, integer=True),
              "fiber_termination": _E("affixed_collimator", "qbh_interlocked", "bare_connector"),
              "min_stable_power_w": _N(0, 1e5, open_lo=True)},
    "enclosure": {"type": _E("metal_box", "metal_cabinet", "commercial_class1", "laser_panel_kit", "metal_glovebox",
                             "vacuum_chamber", "polymer_glovebox", "clear_polymer", "open"),
                  "wall_material": _E("stainless", "steel", "aluminum", "copper", "laser_panel", "polycarbonate",
                                      "acrylic", "pmma", "pvc", "petg", "polymer", "glass", "fabric"),
                  "wall_thickness_mm": _N(0, 1000, open_lo=True),
                  "class1_claim": _E("maker_certified", "design", "none"), "rated_power_w": _N(0, 1e6, open_lo=True),
                  "beam_path_enclosed": B,
                  "scan_cone_surfaces": _E("thick_metal", "watched", "rated_panel", "thin_unwatched", "unknown"),
                  "scan_cone_min_distance_m": _N(0, 100, open_lo=True), "panel_rated_w_cm2": _N(0, 1e9, open_lo=True),
                  "panel_rated_beam_mm": _N(1, 1000),
                  "scan_cone_material": _E(*GUARD_METALS), "scan_cone_thickness_mm": _N(0, 1000, open_lo=True),
                  "access_panels": _L({"name": S, "tool_free": B, "interlocked": B}),
                  "windows": _L({"name": S, "od_1070": _N(0, 30), "eye_accessible": B,
                                 "sees": _E("direct", "specular", "diffuse", "none"), "distance_m": _N(0, 100, open_lo=True),
                                 "rated_for": _E("direct", "diffuse"), "rated_w_cm2": _N(0, 1e9), "rated_s": _N(0, 1e7),
                                 "rated_beam_mm": _N(1, 1000)})},
    "interlocks": {"devices": _L({"part": S, "kind": _E("tongue_direct_opening", "coded", "guard_lock", "hinge_safety",
                                                        "plain_reed", "microswitch", "software_only"),
                                  "channels": _N(0, 10, integer=True), "on": S}),
                   "logic": {"part": S, "kind": _E("safety_relay", "safety_controller", "safety_plc", "plc", "software",
                                                   "none", "undocumented"),
                             "pl": PL_ENUM, "manual_reset": B, "response_ms": _N(0, 1e6)},
                   "outputs_to_laser_hardware_interlock": B, "achieved_pl": PL_ENUM, "key_switch": B,
                   "emission_indicator": B, "estop": B, "daily_proof_test": B},
    "service": {"eyewear_od_1070": _N(0, 30), "alignment_power_w": _N(0, 1e5), "controlled_area_plan": B,
                "alignment_power_hw_limited": B, "sop": _E("written", "planned", "none"),
                "lso_registration": _E("done", "planned", "none"), "signs_labels": B},
    "gas": {"inert_gas": _E("argon", "nitrogen", "none"), "process_flow_lpm": _N(0, 1e5), "build_hours": _N(0, 1e4, open_lo=True),
            "chamber_volume_l": _N(0, 1e7),
            "supply": {"kind": _E("cylinder", "liquid_dewar", "house_line"), "gas_m3_each": _N(0, 1e6),
                       "connected": _N(0, 1000, integer=True), "secured": B, "regulator_rated": B,
                       "max_release_lpm": _N(0, 1e7), "space": _E("machine", "other")},
            "supply_shutoff_on_alarm": B, "exhaust_to": _E("building_exhaust", "outdoors", "room"), "hepa_on_exhaust": B,
            "overpressure": _E("rated_relief", "open_vent", "pressure_switch", "none"), "chamber_o2_trace": B,
            "laser_o2_permissive": _E("hardware", "software", "none")},
    "room": {"name": S, "machine_space_m3": _N(0, 1e8, open_lo=True), "supply_space_m3": _N(0, 1e8, open_lo=True),
             "fresh_air_ach": _N(0, 1e4), "supply_space_monitor": B,
             "o2_monitor": {"fixed": B, "alarm_pct": _N(0, 25), "sensors": _N(0, 1000, integer=True), "entry_alarm": B,
                            "relay_to_supply": B, "part": S}},
    "powder": {"material": S, "reactive_metal": B, "inventory_kg": _N(0, 1e7), "maq_kg": _N(0, 1e7),
               "handling": _E("glovebox", "glove_bag", "enclosed_transfer", "open_with_lev", "open"),
               "bonded_grounded": B, "vacuum": _E("class_ii_group_e", "wet_separator", "shop_vac", "none"),
               "class_d": {"present": B, "travel_ft": _N(0, 1e5)},
               "filter_changeout": _E("inert_bag_out", "controlled_passivation", "none"),
               "dha": _E("done", "planned", "none"), "powder_tested": _E("done", "planned", "none"),
               "respirator_program": B, "storage": _E("closed_grounded", "open"),
               "listing": _E("UL2011_listed", "field_evaluation", "none"), "field_eval_prebooked": B,
               "permit": _E("done", "planned", "none")},
    "electrical": {"circuits": _L({"id": S, "volts": _N(0, 1000, open_lo=True), "breaker_a": _N(0, 1000, open_lo=True),
                                   "receptacle_a": _N(0, 1000, open_lo=True), "hardwired": B, "loads_a": _L(_N(0, 1000)),
                                   "assigned_to": S, "confirmed_free": _E(True, False, "pending"), "new": B}),
                   "control_panel": _E("UL508A_listed", "UL508A_practice", "ad_hoc"), "equipment_grounded": B,
                   "isolation": _E("cord_and_plug", "lockable_disconnect", "none"), "heater_independent_limit": B,
                   "safety_supply": _E("class2_24v", "other"),
                   "acceptance": _E("listed", "field_evaluation", "custom_test_data", "none")},
}
AREA_OF_KEY = {"laser": "laser", "enclosure": "laser", "interlocks": "laser", "service": "laser", "gas": "gas",
               "room": "gas", "powder": "powder", "electrical": "electrical"}
AREA_PREFIX = {"laser": "LAS", "gas": "GAS", "powder": "POW", "electrical": "ELE"}

# Fields that depend on a type: when with_changes() changes the type, these must be restated, not inherited (1.6).
# 1.8 adds the rated-panel distance and rating, and the supply's regulator, restraint and location. Not listed, on
# purpose: enclosure.class1_claim and rated_power_w (a maker's certification counts only on a commercial_class1
# enclosure, so one inherited onto another type fails LAS-02, and "design" inherited is the conservative claim), and
# interlocks.achieved_pl (LAS-06 and LAS-07 check every device's kind and channels and the logic's own PL, which bound
# the chain's PL, and LAS-05 needs at least one interlocked panel).
TYPE_DEPENDENT = {
    "enclosure.type": ("enclosure", ["wall_material", "wall_thickness_mm", "scan_cone_surfaces", "scan_cone_material",
                                     "scan_cone_thickness_mm", "scan_cone_min_distance_m", "panel_rated_w_cm2",
                                     "panel_rated_beam_mm", "access_panels", "windows", "beam_path_enclosed"]),
    "gas.supply.kind": ("gas.supply", ["gas_m3_each", "max_release_lpm", "connected", "regulator_rated", "secured",
                                       "space"]),
    "interlocks.logic.part": ("interlocks.logic", ["kind", "pl", "manual_reset"]),
    "interlocks.logic.kind": ("interlocks.logic", ["pl"]),
    # 1.15: a panel's test beam belongs to its rating, and the rating to the rated surface. A new rating, or a change
    # of scan-cone surface, must restate them (None: a 1 mm test), as an enclosure.type change already must.
    "enclosure.scan_cone_surfaces": ("enclosure", ["panel_rated_w_cm2", "panel_rated_beam_mm"]),
    "enclosure.panel_rated_w_cm2": ("enclosure", ["panel_rated_beam_mm"]),
}


def _same(v, x) -> bool:
    """Same type and equal; False when the comparison itself fails (1.9: an array's == has no single truth value)."""
    try:
        return type(v) is type(x) and bool(v == x)
    except Exception:  # noqa: BLE001
        return False


def _check_value(spec, v, path: str, out: list[str]):
    if v is None:
        return
    if isinstance(spec, dict):
        if not isinstance(v, dict):
            out.append(f"{path}: expected a mapping, got {type(v).__name__}")
            return
        for k, sub in v.items():
            if isinstance(k, str) and k.startswith("_"):
                continue                                     # caller bookkeeping
            if k not in spec:
                out.append(f"{path}.{_r(k)}: unknown key (misspelled? it would be ignored)")
            else:
                _check_value(spec[k], sub, f"{path}.{k}", out)
    elif isinstance(spec, _L):
        if not isinstance(v, list):
            out.append(f"{path}: expected a list, got {type(v).__name__}")
            return
        for i, item in enumerate(v):
            _check_value(spec.item, item, f"{path}[{i}]", out)
    elif isinstance(spec, _B):
        if not isinstance(v, bool):
            out.append(f"{path}: {_r(v)} is not true or false")
    elif isinstance(spec, _S):
        if not isinstance(v, str):
            out.append(f"{path}: {_r(v)} is not a string")
    elif isinstance(spec, _E):
        if not any(_same(v, x) for x in spec.values):
            out.append(f"{path}: {_r(v)} is not one of {', '.join(repr(x) for x in spec.values)}")
    elif isinstance(spec, _N):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            out.append(f"{path}: {_r(v)} is not a number")
            return
        try:
            fv = float(v)                                    # 1.8: an int too large for a float is out of range
        except OverflowError:
            out.append(f"{path}: {_r(v)} is out of range (<= {spec.hi:g})")
            return
        if not math.isfinite(fv):
            out.append(f"{path}: {_r(v)} is not a finite number")
        elif fv < spec.lo or fv > spec.hi or (spec.open_lo and fv <= spec.lo):
            out.append(f"{path}: {_r(v)} is out of range ({'>' if spec.open_lo else '>='} {spec.lo:g}, <= {spec.hi:g})")
        elif spec.integer and fv != int(fv):
            out.append(f"{path}: {_r(v)} is not a whole number")


def _plain(v):
    """v with numpy scalars and arrays turned into Python values and tuples into lists, recursively (1.8: an
    optimizer's np.int64, np.float32 or np.bool_ failed the schema). Other values are returned as they are."""
    if isinstance(v, dict):
        return {k: _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_plain(x) for x in v]
    if type(v).__module__ == "numpy" and hasattr(v, "tolist"):
        try:
            return _plain(v.tolist())
        except Exception:  # noqa: BLE001
            return v
    return v


def _replaced_ok(rep) -> bool:
    """with_changes()'s "_replaced": a mapping of a list's path (str) to the names it dropped (a list)."""
    return isinstance(rep, dict) and all(isinstance(k, str) and isinstance(v, list) for k, v in rep.items())


def _bookkeeping_problems(design: dict) -> list[str]:
    """Problems with with_changes()'s own keys: "_inherited" is a list of dotted paths, "_replaced" maps a list's
    path to the names it dropped (1.8: malformed values crashed check())."""
    out = []
    inh = design.get("_inherited", [])
    if inh is not None and not (isinstance(inh, list) and all(isinstance(p, str) for p in inh)):
        out.append(f"_inherited is {_r(inh)}, not a list of paths: rebuild the design with with_changes()")
    rep = design.get("_replaced", {})
    if rep is not None and not _replaced_ok(rep):
        out.append(f"_replaced is {_r(rep)}, not a mapping of list paths to names: rebuild the design with "
                   "with_changes()")
    return out


def validate(design) -> dict:
    """{area: [problems]} for a design: unknown keys, wrong types, values outside the allowed lists, non-finite or
    out-of-range numbers, and fields inherited across a type change by with_changes(). Empty lists mean valid.
    1.8: numpy scalars and tuples count as their Python values and lists; malformed "_inherited" or "_replaced"
    fail every area; nothing raises."""
    probs = {a: [] for a in AREAS}
    try:
        _validate(_plain(design), probs)
    except Exception as e:  # noqa: BLE001 (fail closed, never crash the caller)
        for a in AREAS:
            probs[a].append(f"the design could not be validated: {type(e).__name__}: {_r(str(e), 120)}")
    return probs


def _validate(design, probs: dict) -> None:
    if not isinstance(design, dict):
        for a in AREAS:
            probs[a].append(f"the design is a {type(design).__name__}, not a mapping")
        return
    bad = _bookkeeping_problems(design)
    for a in AREAS:
        probs[a] += bad
    for k, v in design.items():
        if isinstance(k, str) and k.startswith("_"):
            continue
        if k == "name":
            out: list[str] = []
            _check_value(S, v, "name", out)
            for a in AREAS:
                probs[a] += out
            continue
        area = AREA_OF_KEY.get(k)
        if area is None:
            for a in AREAS:
                probs[a].append(f"{_r(k)}: unknown top-level key (misspelled? it would be ignored)")
            continue
        _check_value(SCHEMA[k], v, k, probs[area])
    inh = design.get("_inherited", []) or []
    for path in (inh if isinstance(inh, list) and all(isinstance(p, str) for p in inh) else []):
        top = path.split(".")[0]
        area = AREA_OF_KEY.get(top, "laser")
        probs[area].append(f"{path} was inherited from the base across a change of type (or of the rating it belongs "
                           "to): restate it in the changes")


# ---------------------------------------------------------------------------------------------------------------
# Area checks
# ---------------------------------------------------------------------------------------------------------------
OPAQUE_ENCLOSURES = {"metal_box", "metal_cabinet", "commercial_class1", "laser_panel_kit", "metal_glovebox", "vacuum_chamber"}
POLYMER_WALLS = {"polycarbonate", "acrylic", "pmma", "pvc", "petg", "polymer"}
OPAQUE_WALLS = {"stainless", "steel", "aluminum", "copper", "laser_panel"}   # glass and fabric pass 1070 nm or burn
SAFE_DEVICES = {"tongue_direct_opening", "coded", "guard_lock", "hinge_safety"}
SAFE_LOGIC = {"safety_relay", "safety_controller", "safety_plc"}


OPTICS_DEFAULTS = {"m2": 1.1, "wavelength_nm": 1070.0, "beam_diameter_mm": 5.0, "focal_length_mm": 254.0}   # FT-1


def _optics(d: dict) -> dict:
    """The laser's optics as stated. 1.8: _check_laser fails LAS-00 for any that is missing; FT-1's values only stand
    in so the remaining messages can still be worked out (1.7 used them silently)."""
    lp = _get(d, "laser", {}) or {}
    return {k: float(lp.get(k) or v) for k, v in OPTICS_DEFAULTS.items()}


def _label(v) -> str | None:
    """A panel's or device's name, stripped; None if it isn't a non-empty string (1.9)."""
    return v.strip() if isinstance(v, str) and v.strip() else None


def _maker_cert(d: dict, p: float) -> bool:
    """A maker's Class 1 certification that covers this laser: a bought machine's (or bought enclosure's) own
    certified enclosure, type commercial_class1, rated for at least the laser's power (1.8: 1.7 credited the claim on
    any enclosure type, so a lab-built box could skip LAS-13's screening)."""
    rated = _get(d, "enclosure.rated_power_w")
    return (_get(d, "enclosure.type") == "commercial_class1" and _get(d, "enclosure.class1_claim") == "maker_certified"
            and isinstance(rated, (int, float)) and not isinstance(rated, bool) and rated >= p)


def _check_laser(d: dict, nums: dict) -> _Area:
    a = _Area("laser")
    p = _get(d, "laser.power_w")
    if p is None:
        a.fail("LAS-02", "not specified: laser.power_w")
        return a
    p = float(p)
    for k in OPTICS_DEFAULTS:                       # 1.8: no silent FT-1 optics
        if _get(d, f"laser.{k}") is None:
            a.fail("LAS-00", f"not specified: laser.{k} (the beam's irradiance, the NHZ and the window ratings depend on it)")
    wl = _get(d, "laser.wavelength_nm")
    if wl is not None and not 1050 <= float(wl) <= 1150:
        a.fail("LAS-00", f"wavelength {wl} nm: the gate's MPE, ODs and window ratings hold for 1050-1150 nm only")
    cert = _maker_cert(d, p)
    # LAS-01 enclosure
    etype = _req(a, d, "enclosure.type", "LAS-01")
    wall = _get(d, "enclosure.wall_material")
    if etype is not _MISSING:
        if etype not in OPAQUE_ENCLOSURES:
            a.fail("LAS-01", f"enclosure type '{etype}' is not an opaque laser enclosure")
        elif wall not in OPAQUE_WALLS and not cert:
            a.fail("LAS-01", f"walls of {wall!r}: not metal or rated laser panel; a polymer or glass wall is a window, not "
                             "an enclosure (rate it as a window instead; only a maker's Class 1 certification covers it)")
    # LAS-02 Class 1 claim
    claim = _req(a, d, "enclosure.class1_claim", "LAS-02")
    if claim is not _MISSING:
        if claim == "none":
            a.fail("LAS-02", "no Class 1 claim: an open Class 4 machine would need CB 154 run as a laser controlled area")
        elif claim == "maker_certified":
            rated = _get(d, "enclosure.rated_power_w")
            if etype is not _MISSING and etype != "commercial_class1":
                a.fail("LAS-02", f"a maker's Class 1 certification covers only the enclosure it was certified on (type "
                                 f"commercial_class1), not a {etype} we build or assemble: claim Class 1 by design "
                                 "('design') and measure it")
            elif rated is None or rated < p:
                a.fail("LAS-02", f"maker's Class 1 rating ({rated} W) does not cover {p:.0f} W")
            else:
                a.need("LISTED_INSPECTION", "LAS-02")
        elif claim == "design":
            a.need("CLASS1_MEASURE", "LAS-02")
        else:
            a.fail("LAS-02", f"class1_claim {claim!r} is not maker_certified, design or none")
    # LAS-03 windows (1.6: the windows key is required, [] for none; a window that can see the beam needs its rating)
    windows = _get(d, "enclosure.windows", _MISSING)
    if windows is _MISSING or windows is None:
        a.fail("LAS-03", "not specified: enclosure.windows (give [] if the enclosure has none)")
        windows = []
    for w in windows:
        name = w.get("name", "window")
        sees = w.get("sees")
        if sees is None:                             # 1.8: unstated is the worst case, not "skip"
            sees = "direct"
            a.notes.append(f"{name}: what the window sees is not given; taken as the direct beam")
        eye = w.get("eye_accessible") is not False   # unstated counts as reachable
        if sees == "none" and eye:                   # 1.9: the gate can't see that no light reaches it
            sees = "diffuse"
            a.notes.append(f"{name}: an eye can reach it, so 'sees: none' is checked as diffuse light")
        beam = sees in ("direct", "specular")
        if not eye and not beam:
            continue                                 # no eye reaches it and no beam can burn it
        od = w.get("od_1070")
        dist = w.get("distance_m")
        if eye and od is None:
            a.fail("LAS-03", f"{name}: OD at 1070 nm not specified")
            continue
        if sees != "none" and dist is None:
            a.fail("LAS-03", f"{name}: distance from the focus not specified")
            continue
        if beam:
            need = nums["od_window_class1_full_beam"]
            if eye and od < need:
                a.fail("LAS-03", f"{name} can see the {sees} beam: OD {od} < {need:.1f}")
            if w.get("rated_for") == "diffuse":      # 1.8: rated_for was never read
                a.fail("LAS-03", f"{name} is rated for diffuse light only but can see the {sees} beam"
                                 + ("" if eye else " (no eye reaches it, but if it burns through the enclosure is open)"))
            dist = float(dist)
            rb = w.get("rated_beam_mm")                # 1.13: the EN 12254 beam-size factor, a 1 mm test unless stated
            e = rating_irradiance_w_cm2((0.9 if sees == "specular" else 1.0) * p, dist, 1.0 if rb is None else rb,
                                        **_optics(d))
            r_w, r_s = w.get("rated_w_cm2"), w.get("rated_s")
            if r_w is None or r_s is None:
                a.fail("LAS-03", f"{name} can see the {sees} beam ({e:.0f} W/cm² at {dist} m) and has no 1070 nm rating "
                                 "(W/cm² for 100 s): a window without one can burn through"
                                 + ("" if eye else ", and then the enclosure is open, though no eye reaches the window"))
            elif r_w < e or r_s < 100:
                a.fail("LAS-03", f"{name} can see the {sees} beam: {e:.0f} W/cm² at {dist} m (with the beam-size "
                                 f"factor, 1.13) against its rating of {r_w} W/cm² for {r_s} s (needs >= that for 100 s)")
        elif sees == "diffuse":
            need = od_diffuse(p, float(dist))
            if od < need:
                a.fail("LAS-03", f"{name}: OD {od} < {need:.1f} for diffuse light at {dist} m")
    # LAS-04 beam path and fiber
    _req_true(a, d, "enclosure.beam_path_enclosed", "LAS-04", "beam path open between the fiber and the plate")
    term = _req(a, d, "laser.fiber_termination", "LAS-04")
    if term == "bare_connector":
        a.fail("LAS-04", f"bare fiber connector: NHZ {nums['nhz_bare_fiber_m']:.0f} m if it is unplugged while enabled")
    elif term is not _MISSING and term not in ("affixed_collimator", "qbh_interlocked"):
        a.fail("LAS-04", f"fiber termination {term!r} is not an affixed collimator or an interlocked connector")
    # LAS-05 panels
    panels = _req(a, d, "enclosure.access_panels", "LAS-05")
    devices = _get(d, "interlocks.devices", []) or []
    # 1.9: only named panels and devices match (an unnamed device guarded an unnamed panel in 1.8)
    guarded = {_label(dev.get("on")) for dev in devices if dev.get("kind") in SAFE_DEVICES} - {None}
    if panels is not _MISSING:
        if not panels:
            a.fail("LAS-05", "no access panels listed: every chamber opens somewhere (list each with tool_free and "
                             "interlocked)")
        elif not any(isinstance(pn, dict) and pn.get("interlocked") is True for pn in panels):
            a.fail("LAS-05", "no panel is interlocked: the chamber is opened every build to load powder and take out the "
                             "part, and 21 CFR 1040.10(f)(2) covers a panel removed in operation or maintenance whether "
                             "or not it needs tools")
        labels = [_label(pn.get("name")) for pn in panels if isinstance(pn, dict)]
        counts = Counter(x for x in labels if x is not None)          # 1.11: linear, not quadratic
        dups = sorted(x for x, k in counts.items() if k > 1)
        if dups:                                     # 1.10: two panels named "lid" shared one device
            a.fail("LAS-05", f"panels share a name ({', '.join(dups)}): name each panel once, so each one's interlock "
                             "device can be matched to it")
        for pn in panels:
            pname = _label(pn.get("name"))
            if pname is None:
                a.fail("LAS-05", f"a panel has no name ({_r(pn.get('name'))}): name each access panel, so the gate "
                                 "can match it to its interlock device")
            if pn.get("tool_free", True) is not False and pn.get("interlocked") is not True:
                a.fail("LAS-05", f"panel '{pname or '?'}' opens without tools and is not interlocked")
            if pn.get("interlocked") is True and pname not in guarded:
                a.fail("LAS-06", f"{pname or 'an unnamed panel'} is marked interlocked but no safety-rated device "
                                 "names it")
    # LAS-06 devices
    for dev in devices:
        if _label(dev.get("on")) is None:            # 1.9
            a.fail("LAS-06", f"{_r(dev.get('part', '?'))} doesn't say which panel it is on (interlocks.devices[].on)")
        if dev.get("kind") not in SAFE_DEVICES:
            a.fail("LAS-06", f"{dev.get('part', '?')} ({dev.get('kind')}) is not a safety-rated interlock device")
        elif (dev.get("channels") or 0) < 2:
            a.fail("LAS-07", f"{dev.get('part', '?')} on {dev.get('on')}: {dev.get('channels')} channel(s); the gate credits "
                             "PL d only with two channels (Category 3), a Category 2 claim needs its own PL calculation")
    # LAS-07 logic and PL
    kind = _req(a, d, "interlocks.logic.kind", "LAS-07")
    if kind is not _MISSING:
        lpl = _get(d, "interlocks.logic.pl")
        if kind == "undocumented":
            a.fail("LAS-07", "the maker's interlock circuit is undocumented: get its PL and category in writing, or add our "
                             "own chain (safety relay into the laser's interlock)")
        elif kind not in SAFE_LOGIC:
            a.fail("LAS-07", f"interlock logic '{kind}' is not a safety relay or safety controller")
        elif lpl is None:
            a.fail("LAS-07", "the safety relay's PL is not given")
        elif lpl not in PL_ORDER or len(str(lpl)) != 1 or PL_ORDER.index(lpl) < PL_ORDER.index(PL_REQUIRED_GUARD):
            a.fail("LAS-07", f"logic PL {lpl!r} is not 'd' or 'e' (PLr {PL_REQUIRED_GUARD})")
    _req_true(a, d, "interlocks.outputs_to_laser_hardware_interlock", "LAS-07", "the safety outputs do not open the laser's hardware interlock")
    loops = _get(d, "laser.interlock_channels")
    if loops is None:                                # 1.8: 0 or unstated was a note only
        a.fail("LAS-11", "not specified: laser.interlock_channels (the laser's interlock loops)")
    elif loops < 1:
        a.fail("LAS-11", f"the laser has no interlock loop (laser.interlock_channels = {_r(loops)}): the chain has "
                         "nothing to open")
    elif loops < 2:
        a.notes.append("laser has a single interlock loop: the second channel must remove power or close a shutter")
    apl = _get(d, "interlocks.achieved_pl")
    if apl is None:
        if _get(d, "interlocks.logic.kind") != "undocumented":   # an undocumented chain already failed above
            a.fail("LAS-07", "achieved PL for the guard function not estimated")
    elif apl not in PL_ORDER or len(str(apl)) != 1 or PL_ORDER.index(apl) < PL_ORDER.index(PL_REQUIRED_GUARD):
        a.fail("LAS-07", f"achieved PL {apl!r} is not 'd' or 'e' (PLr {PL_REQUIRED_GUARD})")
    # LAS-08..12
    _req_true(a, d, "interlocks.logic.manual_reset", "LAS-08", "automatic reset")
    for path, rid in (("interlocks.key_switch", "LAS-09"), ("interlocks.emission_indicator", "LAS-10"),
                      ("laser.hardware_interlock", "LAS-11"), ("interlocks.estop", "LAS-12")):
        _req_true(a, d, path, rid, f"{path} is not true")
    # LAS-13 stationary beam
    cone = _req(a, d, "enclosure.scan_cone_surfaces", "LAS-13")
    if cone == "rated_panel":
        dist = _get(d, "enclosure.scan_cone_min_distance_m")
        r_w = _get(d, "enclosure.panel_rated_w_cm2")
        if dist is None or r_w is None:
            a.fail("LAS-13", "rated panels: give scan_cone_min_distance_m and panel_rated_w_cm2 (100 s rating at 1064/1070 nm)")
        else:
            rb = _get(d, "enclosure.panel_rated_beam_mm")   # 1.13: a 1 mm (EN 12254) test beam unless stated
            e = rating_irradiance_w_cm2(p, float(dist), 1.0 if rb is None else rb, **_optics(d))
            if r_w < e:
                a.fail("LAS-13", f"panels at {dist} m see {e:.0f} W/cm² (with the EN 12254 beam-size factor for a "
                                 f"{1.0 if rb is None else rb} mm test beam, 1.13), over their {r_w} W/cm² (100 s) rating")
    elif cone is not _MISSING and cone not in ("thick_metal", "watched"):
        a.fail("LAS-13", f"surfaces reachable through the window are '{cone}': add a thick beam-catch plate or a stray-beam "
                         "sensor in the chain")
    elif cone == "thick_metal" and not cert:
        mat, thk = _get(d, "enclosure.scan_cone_material"), _get(d, "enclosure.scan_cone_thickness_mm")
        if mat is None or thk is None:
            a.fail("LAS-13", "'thick_metal' needs scan_cone_material and scan_cone_thickness_mm, so the gate can screen "
                             f"the plate at {p:.0f} W (1.7)")
        else:
            try:
                g = guard_screen(p, mat, float(thk))
            except ValueError as e:                  # 1.9: e.g. a thickness that underflows
                g = {"pass": False, "why": str(e), "p_max_w": 0.0}
            if not g["pass"]:
                a.fail("LAS-13", f"{float(thk):g} mm {mat} under a stalled {p:.0f} W beam: {g['why']} (PR 266 "
                                 f"steady-state screening; this plate holds to {g['p_max_w']:.0f} W): add a thicker "
                                 "aluminum beam-catch plate, rated panels or a stray-beam sensor (watched)")
    # LAS-14 service
    od = _get(d, "service.eyewear_od_1070")
    align_w = _get(d, "service.alignment_power_w")
    if od is None or align_w is None:
        a.fail("LAS-14", "eyewear OD at 1070 nm or the alignment power not specified")
    else:
        # A service power cap set in software can fail, so the eyewear covers the full beam unless the cap is hardware;
        # with a hardware cap, the eyewear covers the cap or the laser's lowest stable power, whichever is higher (1.6).
        hw_cap = _get(d, "service.alignment_power_hw_limited", False) is True
        p_min = _get(d, "laser.min_stable_power_w")
        if hw_cap and p_min is None:                 # 1.8: unstated was taken as 0 W
            a.fail("LAS-14", "a hardware power cap needs laser.min_stable_power_w: the eyewear covers the cap or the "
                             "laser's lowest stable power, whichever is higher")
            p_min = p
        p_min = float(p_min or 0.0)
        p_eye = max(float(align_w), p_min) if hw_cap else max(float(align_w), p)
        if p_eye <= 0:
            p_eye = p
        need = od_needed(p_eye)
        nums["od_eyewear_needed"] = round(max(need, 0.0), 2)
        if od < need:
            a.fail("LAS-14", f"eyewear OD {od} < {need:.1f} needed at {p_eye:g} W"
                             + ("" if hw_cap else " (the alignment power cap is not hardware, so the full beam counts)"))
    _req_true(a, d, "service.controlled_area_plan", "LAS-14", "no temporary controlled area for service")
    sop = _req(a, d, "service.sop", "LAS-14")
    if sop == "planned":
        a.need("SOP", "LAS-14")
    elif sop is not _MISSING and sop != "written":
        a.fail("LAS-14", f"no SOP (sop = {sop!r})")
    reg = _req(a, d, "service.lso_registration", "LAS-15")
    if reg is not _MISSING and reg not in ("done", "planned"):
        a.fail("LAS-15", f"not registered and not planned (lso_registration = {reg!r})")
    elif reg == "planned":
        a.need("LSO", "LAS-15", "LSO_CUSTOM" if _get(d, "enclosure.class1_claim") == "design" else None)
    _req_true(a, d, "service.signs_labels", "LAS-16", "no signs or labels")
    if not _get(d, "interlocks.daily_proof_test", False):
        a.notes.append("no daily proof test: a stuck contact in a series chain only shows when each device is operated alone")
    return a


# Powder names. A design that marks its powder non-reactive is taken at its word only if the name is on a closed list
# (1.12, NON_REACTIVE_POWDERS) and names no reactive metal (names_reactive_metal, the deny screen of 1.8-1.11). 1.8-1.11
# parsed designations, sizes, lots and suppliers instead, and each of five independent reviews found names that the
# parser read as non-reactive although they name an aluminum bronze, a beryllium copper, a zirconium or titanium alloy,
# or hide 6061 behind an invisible character; the sixth found 27 more in 1.11. Anything not on the list is reactive,
# which only means GAS-06 asks for an argon-inerted chamber with its O2 interlock.
_POWDER_NAME_MAX = 200
_AL_WORD_RE = re.compile(r"(?<![a-z])alu|alumin(?!a)|alsi|scalmalloy|addalloy|aheadd|(?<![a-z])a[cw][\s-]?\d{4,5}")   # EN AC-, AW-
_OTHER_WORD_RE = re.compile(r"magnes|elektron|titan|zirc|lithium|nitinol|hafn|niob|tantal|beryll")
_AL_TOKEN_RES = tuple(re.compile(p) for p in (
    r"al", r"al\d.*", r"\d{1,2}al(\d.*)?",                       # the element; Al7075; the 6Al in Ti-6Al-4V
    r"al(\d|si|mg|cu|zn|mn|sc|li|fe|ce|cr|ni|co|ti|zr|ag|er).*",  # AlSi10Mg, AlMgSc, AlCu4Mg, AlCrFeNi
    r"[acf](201|205|319|355|356|357|360|380|413)[a-z]?|a20x",    # cast aluminum: A356, F357, A20X
    r"adc\d+|a[1-8]\d{3}",                                       # JIS aluminum: ADC12, A6061
))
_OTHER_TOKEN_RES = tuple(re.compile(p) for p in (
    r"(mg|ti|zr|li|hf|nb|ta|be|niti|tial)",                     # the element alone, NiTi, TiAl
    r"(mg|ti|zr|li)\d.*", r"\d{1,2}(ti|zr)(\d.*)?",              # Ti64, Mg3...; not 316Ti (three digits)
    r"ti(\d|al|nb|v|mo|zr|ta|cu|fe|ni|cr|si|mn|sn).*",          # TiAl, TiNb, Ti6242
    r"mg(\d|al|zn|y|re|ca|li|mn|zr|nd|gd).*",                   # MgAl, MgZnCa
    r"zr(\d|cu|nb|sn|al|ti|fe|ni).*",                           # Zr702, ZrCu
    r"niti.*",                                                  # NiTi, NiTiHf
    r"(az|am|we|zk|ze|ae|ws|ez)\d\d[a-z]?",                     # magnesium alloys: AZ91D, WE43, ZK60
    r"t[ca]\d{1,2}[a-z]?",                                      # titanium (GB/T): TC4, TA15
    r"cube\d*|c17\d{3}|\d{1,2}be",                               # beryllium copper: CuBe2, C17200, Cu-2Be
))
_TI_GRADE_RE = re.compile(r"(?<![a-z0-9])gr(?:ade)?[\s.-]*(?:1|2|3|4|5|7|9|11|12|23|29)(?![0-9])")   # titanium grades
_WNR_LIGHT_RE = re.compile(r"(?<![0-9.])3\.(\d)\d{3}(?![0-9])")     # W.Nr. 3.0-3.4 aluminum, 3.5 magnesium, 3.7 titanium
# Wrought aluminum numbers count anywhere, except a number that is also a recent year right after a date or lot word
# ("received 2024", "lot 2024-118"), unless it has "AA", "Al" or a temper (2024-T3).
_AL_WROUGHT = ("1050", "1060", "1100", "2011", "2014", "2017", "2024", "2050", "2099", "2139", "2195", "2219", "2618",
               "3003", "3004", "4032", "4043", "4047", "5005", "5052", "5083", "5086", "5454", "5754", "6005", "6013",
               "6060", "6061", "6063", "6082", "6101", "7020", "7050", "7068", "7075", "7175")
_AL_YEARS = ("2011", "2014", "2017", "2024")
_DATE_WORDS = {"lot", "batch", "received", "bought", "purchased", "dated", "date", "year", "since", "in", "from",
               "jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "sept", "oct", "nov", "dec", "january",
               "february", "march", "april", "june", "july", "august", "september", "october", "november", "december"}

# 1.12: the closed list. Iron, steel, nickel, cobalt, copper, tungsten and molybdenum alloys that LPBF machines print,
# with no more than about 1 % aluminum or titanium (IN718: Ti up to 1.15 %) and no beryllium, magnesium or lithium;
# CuCrZr's zirconium is a trace (0.05-0.25 %), and niobium is only an alloying addition (IN718 ~5 %, IN625 ~3.6 %,
# GRCop's bound in Cr2Nb). There are 69 names. Left out on purpose, so taken as reactive: gamma-prime nickel alloys
# with a few percent of aluminum and titanium (Haynes 282, IN738LC, IN939, Monel K-500), aluminum bronzes, beryllium,
# zirconium and titanium coppers (C17200, C15000, C19900), brasses, and names too vague to rule those out ("bronze",
# "copper alloy", "nickel alloy", "maraging steel", and since 1.14 "steel", "stainless" and "tool steel", which take
# in 17-7PH, A-286 or maraging grades), and "Alloy 718" and "Alloy 625" (1.14: also an Al-Si brazing alloy, 4047's
# old name, and the aluminum bronze C62500). Add a name only after checking its composition and its other meanings.
NON_REACTIVE_POWDERS = {
    "steels": ("316L", "316", "316LN", "316Ti", "304L", "304", "17-4PH", "15-5PH", "420", "410", "430", "440C", "PH1",
               "GP1", "1.4404", "1.4401", "1.4542", "1.4545", "UNS S31603", "UNS S17400", "X2CrNiMo17-12-2", "4140",
               "4340", "8620", "H13", "1.2344", "MS1", "18Ni300", "Maraging 300", "1.2709"),
    "nickel": ("IN718", "Inconel 718", "UNS N07718", "2.4668", "IN625", "Inconel 625", "UNS N06625", "2.4856",
               "Hastelloy X", "Hastelloy C-276", "Nickel 200", "Monel 400", "Invar 36", "Nickel", "Ni"),
    "cobalt": ("CoCrMo", "CoCr", "CoCrW", "MP1", "F75", "Stellite 6", "Stellite 21", "Cobalt", "Co"),
    "copper": ("Copper", "Cu", "CuCrZr", "CuCr1Zr", "C18150", "GRCop-42", "GRCop-84", "CuNi2SiCr", "CuSn10"),
    "refractory": ("Tungsten", "W", "Molybdenum", "Mo"),
    "iron": ("Iron", "Fe"),
}
# What may surround a listed name: a steel's prefix and suffix words, and a trailing "powder" on any name.
_NR_PREFIXES = ("", "aisi ", "sae ", "ss ", "sus ", "uns ", "w.nr. ", "stainless ", "stainless steel ", "steel ")
_NR_SUFFIXES = ("", " ss", " stainless", " stainless steel", " steel")
_TM_RE = re.compile(r"[®™©℠]")
_DASH_RE = re.compile(r"[‐-―−]")                  # Unicode hyphens and dashes, and the minus sign
_SEP_RE = re.compile(r"[ ./-]+")


def _name_key(material) -> str | None:
    """The name as compared with the list (1.12): ™, ®, © and ℠ dropped, Unicode dashes read as "-", leading and trailing
    whitespace ignored, then lower case with spaces, periods, slashes and hyphens removed ("17/4 PH" and "17-4PH" are
    both "174ph"). None unless it is a string of at most 200 characters, non-empty, and every character left is
    printable ASCII: an invisible character, a look-alike or symbol letter, a tab inside or a "µ" makes it unknown."""
    if not isinstance(material, str) or len(material) > _POWDER_NAME_MAX:
        return None
    m = _DASH_RE.sub("-", _TM_RE.sub("", material)).strip()
    if not m or not all(" " <= ch <= "~" for ch in m):
        return None
    return _SEP_RE.sub("", m.lower())


def _non_reactive_keys() -> frozenset:
    keys = set()
    for family, names in NON_REACTIVE_POWDERS.items():
        for n in names:
            for pre in (_NR_PREFIXES if family == "steels" else ("",)):
                for suf in (_NR_SUFFIXES if family == "steels" else ("",)):
                    for tail in ("", " powder"):
                        keys.add(_name_key(pre + n + suf + tail))
    keys.discard(None)
    return frozenset(keys)


_NON_REACTIVE_KEYS = _non_reactive_keys()


def _powder_name(material) -> str | None:
    """The name normalized: ™ and ® dropped, accents and invisible format characters dropped, lower case, dashes as
    "-", 17/4 as 17-4, µm as um, and Cu-Cr-Zr as cucrzr. None if it isn't a non-empty string of at most 200 characters
    (1.10), or if a letter or digit outside plain ASCII is left (1.11: a Cyrillic "Т" or a zero-width space split
    "Ti" so that no screen saw it). 1.10: "et al" is no longer removed, since "Fe et Al" hid the Al."""
    if not isinstance(material, str) or not material.strip() or len(material) > _POWDER_NAME_MAX:
        return None
    m = re.sub(r"[®™©℠]", "", material)                          # 1.11: before NFKD, which turns ™ into "TM"
    m = unicodedata.normalize("NFKD", m)
    m = "".join(ch for ch in m if not unicodedata.combining(ch) and unicodedata.category(ch) != "Cf").lower()
    m = re.sub(r"[‐-―−]", "-", m)
    m = re.sub(r"[µμ]m", "um", m)
    m = re.sub(r"(?<=\d)\s*/\s*(?=\d)", "-", m)                 # 17/4 PH
    m = re.sub(r"cu[\s-]*cr[\s-]*(?:\d+[\s-]*)?zr", "cucrzr", m)
    if any(ord(ch) > 127 and (ch.isalnum() or unicodedata.category(ch).startswith(("L", "N"))) for ch in m):
        return None                                  # 1.11: look-alike letters (Cyrillic, dotless i) are unknown
    return m


def _tokens(m: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", m) if t]


def _names_al(m: str) -> bool:
    if _AL_WORD_RE.search(m):
        return True
    w = _WNR_LIGHT_RE.search(m)
    if w and w.group(1) in "01234":
        return True
    toks = _tokens(m)
    if any(rx.fullmatch(t) for t in toks for rx in _AL_TOKEN_RES):
        return True
    for i, t in enumerate(toks):
        mm = re.fullmatch(r"(aa|al)?(\d{4})(al|[a-z]\d*)?", t)     # 1.11: 7075Al
        if not mm or mm.group(2) not in _AL_WROUGHT:
            continue
        nxt = toks[i + 1] if i + 1 < len(toks) else ""
        tempered = bool(mm.group(3)) or bool(re.fullmatch(r"t\d+|o|f|h\d+", nxt))
        prefixed = bool(mm.group(1)) or (i > 0 and toks[i - 1] in ("aa", "al", "alloy"))
        dated = i > 0 and toks[i - 1] in _DATE_WORDS
        if mm.group(2) not in _AL_YEARS or tempered or prefixed or not dated:
            return True
    return False


def _names_other(m: str) -> bool:
    if _OTHER_WORD_RE.search(m) or _TI_GRADE_RE.search(m):
        return True
    w = _WNR_LIGHT_RE.search(m)
    if w and w.group(1) not in "01234":
        return True
    return any(rx.fullmatch(t) for t in _tokens(m) for rx in _OTHER_TOKEN_RES)


def names_reactive_metal(material) -> bool:
    """True if a powder's name names aluminum, magnesium, titanium, zirconium, lithium, hafnium, niobium, tantalum or
    beryllium, or one of their alloys (AlSi10Mg, Ti-6Al-4V, TiAl, NiTi, AZ91D, WE43, Zircaloy-4, 6061, 2219, A20X,
    TC4, Grade 5, CuBe, W.Nr. 3.7165 ...), anywhere in the name, parentheses included. A screen on the name, not a
    materials database: False means only that the name doesn't say. known_non_reactive() is the check that credits a
    non-reactive flag (1.9)."""
    m = _powder_name(material)
    return m is not None and (_names_al(m) or _names_other(m))


def known_non_reactive(material) -> bool:
    """True only if the powder's name is on the closed list NON_REACTIVE_POWDERS (1.12), give or take case, spaces,
    hyphens, periods, slashes, a trademark sign, a steel's prefix or suffix ("AISI 316L", "17-4PH SS", "316L stainless
    steel") and a trailing "powder", and names no reactive metal (names_reactive_metal). Anything else is unknown,
    including a listed name with a size, lot, supplier or note added ("316L 15-45 um", "316L (Carpenter)"): give the
    name alone, and keep the rest in a key of your own that starts with "_" (e.g. powder._lot). The gate credits
    ``powder.reactive_metal: false`` only on a known name (1.9)."""
    k = _name_key(material)
    return k is not None and k in _NON_REACTIVE_KEYS and not names_reactive_metal(material)


def _reactive(d: dict) -> tuple[bool, str | None]:
    """(reactive, note): unknown counts as reactive (1.6), and so does a powder marked non-reactive whose name says it
    is reactive (1.8) or isn't on the gate's closed list of non-reactive powders (1.12; 1.9-1.11 parsed the name), or
    isn't given (1.9)."""
    flag, mat = _get(d, "powder.reactive_metal"), _get(d, "powder.material")
    if flag is not False:
        return True, None
    if not isinstance(mat, str) or not mat.strip():
        return True, "powder.reactive_metal is false but powder.material is not given: taken as reactive"
    if names_reactive_metal(mat):
        return True, (f"powder.reactive_metal is false but powder.material {_r(mat)} names a reactive metal: "
                      "taken as reactive")
    if not known_non_reactive(mat):
        return True, (f"powder.reactive_metal is false but {_r(mat)} is not on the gate's list of non-reactive powders "
                      "(gate.NON_REACTIVE_POWDERS; give the name alone, with no size, lot, supplier or note, in "
                      "plain ASCII): taken as reactive")
    return False, None


def _check_gas(d: dict, nums: dict) -> _Area:
    a = _Area("gas")
    gas = _req(a, d, "gas.inert_gas", "GAS-06")
    reactive, why = _reactive(d)
    if why:
        a.notes.append(why)
    if gas == "none":
        if reactive:
            a.fail("GAS-06", "no inert gas with a reactive metal powder: the chamber must be inert while lasing")
        n0, k0, f0 = (_get(d, "gas.supply.connected"), _get(d, "gas.supply.kind"), _get(d, "gas.process_flow_lpm"))
        for path, v in (("gas.supply.connected", n0), ("gas.process_flow_lpm", f0)):   # 1.10: unstated passed
            if v is None:
                a.fail("GAS-00", f"inert_gas is 'none' but {path} is not given: state it as 0")
        said = ([f"gas.supply.connected is {_r(n0)}"] if n0 else []) + (
            ["the supply is a house line"] if k0 == "house_line" else []) + (
            [f"gas.process_flow_lpm is {_r(f0)}"] if f0 else [])
        if said:                                     # 1.8: connected cylinders; 1.9: a house line or a flow too
            a.fail("GAS-00", f"inert_gas is 'none' but {', '.join(said)}: say which gas the supply holds and flows, "
                             "or connect none (0) and flow none (0)")
        elif not reactive:
            a.notes.append("no inert gas")
        return a
    if reactive and gas == "nitrogen":                                   # 1.10; 1.11: every reactive powder
        a.fail("GAS-06", f"nitrogen with a reactive powder ({_r(_get(d, 'powder.material'))}): titanium, magnesium, "
                         "zirconium and lithium react with nitrogen, and the gate doesn't tell which aluminum alloys "
                         "nitrogen could inert: use argon")
    v_machine = _req(a, d, "room.machine_space_m3", "GAS-02")
    ach = _get(d, "room.fresh_air_ach")
    ach_eff = 0.0 if ach is None else float(ach)
    if ach is None:
        a.notes.append("room fresh-air rate not confirmed: taken as 0 air changes per hour")
    if v_machine is _MISSING:
        return a
    each = _req(a, d, "gas.supply.gas_m3_each", "GAS-02")
    n = _req(a, d, "gas.supply.connected", "GAS-02")
    space = _req(a, d, "gas.supply.space", "GAS-02")       # 1.8: unstated was taken as the machine's space
    if space is _MISSING:
        space = "machine"                                  # (already failed) so the rest can still be worked out
    flow0, kind = _get(d, "gas.process_flow_lpm"), _get(d, "gas.supply.kind")
    if flow0 and kind != "house_line":
        if n is not _MISSING and n == 0:
            a.fail("GAS-02", f"{gas} flows at {flow0} L/min but no {kind or 'supply'} is connected "
                             "(gas.supply.connected = 0): give the number connected at once")
        elif each is not _MISSING and each == 0:     # 1.9: a 0 m3 cylinder made the full release 0
            a.fail("GAS-02", f"{gas} flows at {flow0} L/min from a {kind or 'supply'} that holds nothing "
                             "(gas.supply.gas_m3_each = 0): give what each holds")
    if kind == "house_line":
        a.notes.append("house line: no full-release check; the leak at max_release_lpm and the monitor's shutoff "
                       "decide GAS-02")
    v_rel_space = v_machine
    if space == "other":
        v_rel_space = _req(a, d, "room.supply_space_m3", "GAS-02")
    mon = _get(d, "room.o2_monitor", {}) or {}
    # a deficiency alarm set at 19.5-20.9 % (23.5 % is an O2-enrichment alarm, not a deficiency one; 1.6)
    shutoff_ok = (mon.get("fixed") is True and O2_DEFICIENT <= (mon.get("alarm_pct") or 0) < O2_AIR
                  and (mon.get("sensors") or 0) >= 1 and mon.get("relay_to_supply") is True
                  and _get(d, "gas.supply_shutoff_on_alarm") is True)
    mon_ok = shutoff_ok and mon.get("entry_alarm") is True
    if space == "other":                    # the room monitor watches the machine room; the release is elsewhere
        mon_ok = mon_ok and _get(d, "room.supply_space_monitor") is True
    min_o2 = None
    if each is not _MISSING and n is not _MISSING and v_rel_space is not _MISSING:
        total = float(each) * n
        min_o2 = o2_after_release(total, float(v_rel_space))
        nums["o2_after_full_release_pct"] = round(min_o2, 2)
        nums["release_m3"] = total
        nums["release_space_m3"] = round(float(v_rel_space), 1)
        if min_o2 < O2_DEFICIENT and not mon_ok:
            a.fail("GAS-01", f"a full release ({total:.1f} m3) takes the space to {min_o2:.1f} % O2 and the fixed monitor is "
                             "missing or incomplete (alarm >= 19.5 %, entry alarm, relay closing the supply"
                             + (", and a monitor in the cylinders' own space)" if space == "other" else ")"))
        if min_o2 < O2_DANGER:
            a.fail("GAS-02", f"a full release ({total:.1f} m3 into {v_rel_space:.0f} m3) takes the space to {min_o2:.1f} % O2: "
                             "fewer or smaller cylinders, or the cylinders in a larger or ventilated space")
    if not mon_ok and (min_o2 is None or min_o2 >= O2_DEFICIENT):
        a.notes.append("no complete fixed O2 monitor; not required by GAS-01 for this release, but the process flow needs GAS-03")
    # supply leak at max flow
    leak = _get(d, "gas.supply.max_release_lpm")
    # a leak in the cylinders' own space is only stopped by a monitor there (1.6)
    shutoff_eff = shutoff_ok and (space != "other" or _get(d, "room.supply_space_monitor") is True)
    v_leak = float(v_rel_space) if (space == "other" and v_rel_space is not _MISSING) else float(v_machine)
    if leak:
        o2_leak = o2_steady(float(leak), v_leak, ach_eff)
        nums["o2_steady_at_max_leak_pct"] = round(o2_leak, 2)
        if o2_leak < O2_DEFICIENT and not shutoff_eff:
            a.fail("GAS-02", f"a supply leak at {leak} L/min holds the space at {o2_leak:.1f} % and nothing closes the supply")
    elif not shutoff_eff:
        a.fail("GAS-02", "no flow limit, and no fixed monitor whose relay closes a normally closed supply valve")
    # GAS-03 process exhaust
    flow = _req(a, d, "gas.process_flow_lpm", "GAS-03")
    hours = _req(a, d, "gas.build_hours", "GAS-03")
    to = _req(a, d, "gas.exhaust_to", "GAS-03")
    if flow is not _MISSING and hours is not _MISSING:
        flow, hours = float(flow), float(hours)
        o2_build = o2_after_hours(flow, hours, float(v_machine), ach_eff)
        nums["o2_after_build_if_vented_to_room_pct"] = round(o2_build, 2)
        nums["argon_per_build_m3"] = round(flow * 60 * hours / 1000, 1)
        if to == "room" and o2_build < O2_DEFICIENT:
            a.fail("GAS-03", f"{flow} L/min for {hours} h into the room leaves {o2_build:.1f} % O2 (ventilation {ach_eff} ACH)")
        if to in ("building_exhaust", "outdoors"):
            a.need("EXHAUST", "GAS-03")
    if to is not _MISSING and to not in ("building_exhaust", "outdoors", "room"):
        a.fail("GAS-03", f"exhaust goes to {to!r}")
    # GAS-04
    _req_true(a, d, "gas.supply.secured", "GAS-04", "cylinders not secured")
    _req_true(a, d, "gas.supply.regulator_rated", "GAS-04", "regulator not rated for the cylinder and gas")
    # GAS-05
    op = _req(a, d, "gas.overpressure", "GAS-05")
    if op is not _MISSING and op not in ("rated_relief", "open_vent", "pressure_switch"):
        a.fail("GAS-05", f"overpressure protection '{op}'")
    # GAS-06
    if reactive:
        _req_true(a, d, "gas.chamber_o2_trace", "GAS-06", "no ppm-range chamber O2 measurement")
        lop = _req(a, d, "gas.laser_o2_permissive", "GAS-06")
        if lop is not _MISSING and lop not in ("hardware", "software"):
            a.fail("GAS-06", f"lasing is not conditioned on chamber O2 (laser_o2_permissive = {lop!r})")
    # GAS-07
    _req_true(a, d, "gas.hepa_on_exhaust", "GAS-07", "no HEPA on the exhaust")
    return a


POW07_KG = 2.26796185              # 5 lb exactly (1.8: 1.7 used 2.27 kg; 1.9: 5 * 0.45359237 rounds above it)


def _listed_machine(d: dict) -> bool:
    """A UL 2011 listing counts only on a bought machine, enclosure type commercial_class1 (1.9)."""
    return _get(d, "powder.listing") == "UL2011_listed" and _get(d, "enclosure.type") == "commercial_class1"


def _check_powder(d: dict, nums: dict) -> _Area:
    a = _Area("powder")
    reactive, why = _reactive(d)
    if why:
        a.notes.append(why)
    elif not reactive:
        a.notes.append("no reactive metal powder")
    dha = _req(a, d, "powder.dha", "POW-01")
    if dha is not _MISSING and dha not in ("done", "planned"):
        a.fail("POW-01", f"no DHA planned (dha = {dha!r})")
    elif dha == "planned":
        a.need("DHA", "POW-01")
        a.need("EHS", "POW-01")
    pt = _req(a, d, "powder.powder_tested", "POW-02")
    if pt is not _MISSING and pt not in ("done", "planned"):
        a.fail("POW-02", f"no combustibility data planned (powder_tested = {pt!r})")
    elif pt == "planned":
        a.need("POWDER_TEST", "POW-02")
    h = _req(a, d, "powder.handling", "POW-03")
    if h is not _MISSING and h not in ("glovebox", "glove_bag", "enclosed_transfer"):
        a.fail("POW-03", f"powder handled '{h}': the rule asks for a glovebox, glove bag or enclosed transfer")
    _req_true(a, d, "powder.bonded_grounded", "POW-04", "not bonded and grounded")
    vac = _req(a, d, "powder.vacuum", "POW-05")
    if vac is not _MISSING and vac not in ("class_ii_group_e", "wet_separator"):
        a.fail("POW-05", f"vacuum '{vac}'")
    cd = _get(d, "powder.class_d", {}) or {}
    if cd.get("present") is not True:
        a.fail("POW-06", "no Class D extinguisher")
    elif cd.get("travel_ft") is None:
        a.fail("POW-06", "travel distance to the Class D extinguisher not given")
    elif cd.get("travel_ft") > 75:
        a.fail("POW-06", f"Class D {cd.get('travel_ft')} ft away (> 75 ft)")
    inv = _req(a, d, "powder.inventory_kg", "POW-07")
    if inv is not _MISSING and inv >= POW07_KG - 1e-9:
        a.need("ERP", "POW-07")
        maq = _get(d, "powder.maq_kg")
        if maq is None:
            a.fail("POW-07", f"{inv} kg is 5 lb or more: give the Fire Marshal's maximum allowable quantity for this powder "
                             "(powder.maq_kg); IFC Chapter 50's limit depends on how the powder is classified")
        elif inv > maq:
            a.fail("POW-07", f"{inv} kg is over the {maq} kg maximum allowable quantity")
    fc = _req(a, d, "powder.filter_changeout", "POW-08")
    if fc is not _MISSING and fc not in ("inert_bag_out", "controlled_passivation"):
        a.fail("POW-08", f"no filter change-out procedure (filter_changeout = {fc!r})")
    _req_true(a, d, "powder.respirator_program", "POW-09", "no respirator program")
    if _get(d, "powder.respirator_program") is True:
        a.need("RESPIRATOR", "POW-09")
    st = _req(a, d, "powder.storage", "POW-10")
    if st is not _MISSING and st != "closed_grounded":
        a.fail("POW-10", f"storage {st!r} is not closed and grounded")
    lst = _req(a, d, "powder.listing", "POW-11")
    if lst is not _MISSING and lst not in ("UL2011_listed", "field_evaluation"):
        a.fail("POW-11", f"not listed and no field evaluation planned (listing = {lst!r})")
    elif lst == "field_evaluation":
        a.need("FIELD_EVAL_PREBOOKED" if _get(d, "powder.field_eval_prebooked") is True else "FIELD_EVAL", "POW-11")
    elif lst == "UL2011_listed" and not _listed_machine(d):   # 1.9
        a.fail("POW-11", f"listing 'UL2011_listed' on a {_r(_get(d, 'enclosure.type'))} enclosure: only a bought "
                         "machine (commercial_class1) arrives listed; one we build or assemble is field-evaluated")
    elif lst == "UL2011_listed":
        a.need("LISTED_INSPECTION", "POW-11")
    pm = _req(a, d, "powder.permit", "POW-12")
    if pm is not _MISSING and pm not in ("done", "planned"):
        a.fail("POW-12", f"no operational permit planned (permit = {pm!r})")
    elif pm == "planned":
        a.need("PERMIT", "POW-12")
    a.notes.append("POW-13 (advisory, never fails): the Fire Marshal's reading of §319.3.12 for a Group B lab applies to "
                   "every LPBF, bought or assembled")
    return a


def _check_electrical(d: dict, nums: dict) -> _Area:
    a = _Area("electrical")
    circuits = _req(a, d, "electrical.circuits", "ELE-01")
    if circuits is not _MISSING:
        if not circuits:
            a.fail("ELE-01", "no circuits listed: list every circuit the machine uses with its loads")
        for c in circuits:
            cid = c.get("id", "?")
            brk = float(c.get("breaker_a") or 0)
            if not c.get("loads_a"):
                a.fail("ELE-01", f"{cid}: no loads listed")
            loads = [float(x) for x in (c.get("loads_a") or [])]
            total = sum(loads)
            if brk <= 0 or total > 0.8 * brk + 1e-9:
                a.fail("ELE-01", f"{cid}: {total:.1f} A continuous on a {brk:.0f} A breaker (limit {0.8 * brk:.1f} A)")
            rec = c.get("receptacle_a")
            if rec is not None and c.get("hardwired") is True:   # 1.10: a contradiction
                a.fail("ELE-01", f"{cid} is marked hardwired and gives a receptacle rating ({rec} A): say which it is")
            if rec is None and c.get("hardwired") is not True:   # 1.8: unstated skipped the cord-and-plug check
                a.fail("ELE-01", f"{cid}: receptacle rating not given (receptacle_a), and the circuit isn't marked "
                                 "hardwired")
            elif rec is not None:
                for x in loads:
                    if x > 0.8 * float(rec) + 1e-9:
                        a.fail("ELE-01", f"{cid}: a {x:.1f} A cord-and-plug load on a {rec} A receptacle (limit {0.8 * rec:.1f} A)")
            at, cf = c.get("assigned_to", _MISSING), c.get("confirmed_free")
            if c.get("new") is True:                             # 1.9: a new circuit isn't on E1.0
                a.need("CIRCUIT_NEW", "ELE-02")
                if isinstance(at, str) and at.strip():          # 1.10: "new" no longer overrides it
                    if _same(cf, "pending"):
                        a.need("CIRCUIT_CONFIRM", "ELE-02")
                    elif cf is not True:
                        a.fail("ELE-02", f"{cid} is marked new but E1.0 assigns it to {at}, and Facilities hasn't "
                                         "confirmed it is free: drop the assignment if the circuit is new, or confirm it")
            elif at is _MISSING:                                 # 1.8: unstated counted as free
                if cf is not True:                               # 1.9: unless Facilities confirmed it free
                    a.fail("ELE-02", f"{cid}: say what E1.0 assigns this circuit to (assigned_to: the instrument, or "
                                     "null if nothing)")
            elif isinstance(at, str) and not at.strip():         # 1.9: "" is not "nothing"
                a.fail("ELE-02", f"{cid}: assigned_to is empty; name what E1.0 assigns it to, or null if nothing")
            elif at is not None:
                if _same(cf, "pending"):
                    a.need("CIRCUIT_CONFIRM", "ELE-02")
                elif cf is not True:
                    a.fail("ELE-02", f"{cid} is assigned to {_r(at) if not isinstance(at, str) else at} on E1.0; "
                                     "Facilities hasn't confirmed it is free")
    cp = _req(a, d, "electrical.control_panel", "ELE-03")
    if cp is not _MISSING and cp not in ("UL508A_listed", "UL508A_practice"):
        a.fail("ELE-03", f"control panel {cp!r} is not built to UL 508A practice")
    _req_true(a, d, "electrical.equipment_grounded", "ELE-04", "exposed metal not bonded to ground")
    iso = _req(a, d, "electrical.isolation", "ELE-05")
    if iso is not _MISSING and iso not in ("cord_and_plug", "lockable_disconnect"):
        a.fail("ELE-05", f"no lockable isolation (isolation = {iso!r})")
    elif iso == "cord_and_plug" and isinstance(circuits, list):   # 1.9
        hw = [c.get("id", "?") for c in circuits if isinstance(c, dict) and c.get("hardwired") is True]
        if hw:
            ids = ", ".join(f"'{x}'" if isinstance(x, str) else _r(x) for x in hw)
            a.fail("ELE-05", f"circuit {ids} is hardwired, so there is no plug to pull: isolation needs a lockable "
                             "disconnect (isolation = 'lockable_disconnect', not 'cord_and_plug')")
    _req_true(a, d, "electrical.heater_independent_limit", "ELE-06", "no independent heater limit")
    ss = _req(a, d, "electrical.safety_supply", "ELE-07")
    if ss is not _MISSING and ss != "class2_24v":
        a.fail("ELE-07", f"safety circuit supply '{ss}': the rule asks for a limited-energy (Class 2) 24 VDC supply")
    acc = _req(a, d, "electrical.acceptance", "ELE-08")
    if acc is not _MISSING and acc not in ("listed", "field_evaluation", "custom_test_data"):
        a.fail("ELE-08", f"no route to OSHA acceptance (acceptance = {acc!r})")
    elif acc == "listed" and not _listed_machine(d):   # 1.8, 1.9
        a.fail("ELE-08", f"acceptance 'listed' but the machine isn't a listed bought machine (powder.listing = "
                         f"{_r(_get(d, 'powder.listing'))}, enclosure.type = {_r(_get(d, 'enclosure.type'))}): an "
                         "assembled machine is accepted by a field evaluation or with custom-equipment test data")
    elif acc == "custom_test_data":
        a.need("TEST_DATA", "ELE-08")
    elif acc == "field_evaluation":
        a.need("FIELD_EVAL_PREBOOKED" if _get(d, "powder.field_eval_prebooked") is True else "FIELD_EVAL", "ELE-08")
    return a


_CHECKS = {"laser": _check_laser, "gas": _check_gas, "powder": _check_powder, "electrical": _check_electrical}


def _approval_weeks(needs: list[dict]) -> dict:
    """The longest parallel approval track, and the after-assembly steps added in series."""
    out = {}
    for when in ("parallel", "after_assembly"):
        ws = [n["weeks"] for n in needs if n["when"] == when]
        if not ws:
            out[when] = [0, 0, 0]
        elif when == "parallel":
            out[when] = [max(w[i] for w in ws) for i in range(3)]
        else:
            out[when] = [round(sum(w[i] for w in ws), 1) for i in range(3)]
    out["before_order"] = out["parallel"]          # gate 1.0's name, kept as an alias
    return out


def _build_weeks3(build_weeks) -> list[float]:
    """[low, exp, high] from one number or three (numpy scalars and tuples allowed); ValueError otherwise (1.8)."""
    def one(x):
        if isinstance(x, bool) or not isinstance(x, numbers.Real):
            raise ValueError(f"build_weeks must be numbers, got {_r(x)}")
        try:
            f = float(x)                             # 1.9: 10**400 or a huge Fraction raised OverflowError
        except (OverflowError, ValueError, TypeError):
            raise ValueError(f"build_weeks must be finite numbers, got {_r(x)}") from None
        if not math.isfinite(f) or f < 0:
            raise ValueError(f"build_weeks must be finite and >= 0, got {_r(x)}")
        return f
    try:
        bw = _plain(build_weeks)
    except RecursionError:                           # 1.10: a list that contains itself
        raise ValueError("build_weeks is nested too deeply (or contains itself)") from None
    if isinstance(bw, numbers.Real) and not isinstance(bw, bool):
        return [one(bw)] * 3
    if isinstance(bw, list) and len(bw) == 3:
        return [one(x) for x in bw]
    raise ValueError(f"build_weeks must be one number or [low, exp, high], got {_r(build_weeks)}")


def first_print_weeks(design: dict, build_weeks) -> list[float] | None:
    """Weeks from the order to first print: max(build_weeks, the parallel approvals) + the after-assembly steps.

    build_weeks is [low, exp, high] (or one number) for ordering, delivery and assembly. Approvals are estimates (no
    BYU office publishes a timeline). None for a design that fails the gate (1.6): a failing design drops the needs
    of the rules it fails, so its weeks would look shorter than a passing one's. 1.8: ValueError for build_weeks
    that aren't one finite number >= 0 or three of them (1.7 raised IndexError or returned nan)."""
    build_weeks = _build_weeks3(build_weeks)
    r = check(design)
    if not r["pass"]:
        return None
    aw = r["approval_weeks"]
    return [round(max(float(build_weeks[i]), aw["parallel"][i]) + aw["after_assembly"][i], 1) for i in range(3)]


def _finite(v, default: float) -> float:
    """v as a finite float, or default (the validator has already failed an invalid value)."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return default
    return f if math.isfinite(f) and f > 0 else default


def check(design: dict, areas=AREAS) -> dict:
    """Run the gate. See the module docstring for the design schema and the result shape.

    1.6: the design is validated first (see SCHEMA and validate()); a problem fails the area's -00 rule. An area whose
    check raises fails its -00 rule with the error instead of crashing the caller."""
    try:                                             # 1.10: a nested or unhashable areas raised TypeError
        areas = tuple(AREAS if areas is None else areas)
        bad = not areas or any(not isinstance(a, str) or a not in _CHECKS for a in areas)
    except TypeError:
        bad = True
    if bad or isinstance(areas, str):
        raise ValueError(f"areas must be one or more of {AREAS}, got {_r(areas)}")
    try:
        design = _plain(design)                      # 1.8: numpy scalars and tuples as Python values and lists
    except Exception:  # noqa: BLE001 (validate() reports what it can't read)
        pass
    problems = validate(design)                      # never raises (1.8)
    d = design if isinstance(design, dict) else {}
    lp = _get(d, "laser", {})
    lp = lp if isinstance(lp, dict) else {}
    try:
        nums = laser_numbers(
            power_w=_finite(lp.get("power_w"), 300.0), wavelength_nm=_finite(lp.get("wavelength_nm"), 1070.0),
            m2=_finite(lp.get("m2"), 1.1), beam_diameter_mm=_finite(lp.get("beam_diameter_mm"), 5.0),
            focal_length_mm=_finite(lp.get("focal_length_mm"), 254.0),
            alignment_power_w=_finite(_get(d, "service.alignment_power_w"), 30.0))
    except Exception as e:  # noqa: BLE001 (fail closed, never crash the caller)
        problems["laser"].append(f"laser numbers could not be computed: {type(e).__name__}: {e}")
        nums = laser_numbers()
    res_areas, failed, needs, seen = {}, [], [], set()
    for area in areas:
        try:
            ar = _CHECKS[area](d, nums)
        except Exception as e:  # noqa: BLE001
            ar = _Area(area)
            ar.fail(f"{AREA_PREFIX[area]}-00", f"could not check this area: {type(e).__name__}: {e}")
        pre = _Area(area)
        for msg in problems[area]:
            pre.fail(f"{AREA_PREFIX[area]}-00", msg)
        ar.failed = pre.failed + ar.failed
        rep = d.get("_replaced")
        if area == "laser" and _replaced_ok(rep):     # 1.9: keys checked too (a huge-int key crashed the note)
            ar.notes += [f"{p} replaced the base's list: {', '.join(_r(n) for n in names)} no longer checked"
                         for p, names in rep.items()]
        r = ar.result()
        res_areas[area] = r
        failed += [f["rule"] for f in r["failed"]]
        for n in r["needs"]:
            if n["key"] not in seen:
                seen.add(n["key"])
                needs.append(n)
    order = {r.id: i for i, r in enumerate(RULES)}
    failed_ids = sorted(set(failed), key=lambda x: order.get(x, 999))
    name = d.get("name", "(unnamed)")
    return {
        "gate_version": GATE_VERSION,
        "design": name if isinstance(name, str) else _r(name),
        "pass": all(r["pass"] for r in res_areas.values()),
        "areas": res_areas,
        "failed_rules": failed_ids,
        "needs": needs,
        "approval_weeks": _approval_weeks(needs),
        "numbers": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in nums.items()},
    }


def passes(design: dict, areas=AREAS) -> bool:
    return check(design, areas)["pass"]


def failed_rules(design: dict, areas=AREAS) -> list[str]:
    return check(design, areas)["failed_rules"]


# ---------------------------------------------------------------------------------------------------------------
# Reference designs
# ---------------------------------------------------------------------------------------------------------------
def ft1_as_drawn() -> dict:
    """FT-1 as drawn on claude/desktop-lpbf-fast-track (README §3.7, control/README §2, day0/), with the 300 W YLR-300-AC.

    Where the drawings are silent, the value is the one the gate can't credit ("unknown", None), so the gate shows
    the gaps. ``baseline()`` is this design with the fixes."""
    return {
        "name": "FT-1 as drawn (Saginaw SCE-16EL1208SSLP box, YLR-300-AC)",
        "laser": {"power_w": 300.0, "wavelength_nm": 1070.0, "m2": 1.1, "beam_diameter_mm": 5.0, "focal_length_mm": 254.0,
                  "hardware_interlock": True, "interlock_channels": 2, "fiber_termination": "affixed_collimator",
                  "min_stable_power_w": 30.0},
        "enclosure": {
            "type": "metal_box", "wall_material": "stainless", "wall_thickness_mm": 1.9, "class1_claim": "design",
            "rated_power_w": None, "beam_path_enclosed": True,
            # nhz.py §B: at the card's full field the beam can land 96-105 mm in front of the lens axis at deck level,
            # past the 3/8 in. 6061 deck's front edge (y -77.5) onto the argon feed tube (y -88, 0.9 mm wall) and the
            # 1.9 mm 304 floor. Nothing watches them (the bimetal switches are on the tube and window ring only), and
            # no check has yet said whether the well block, nozzle or hopper shadow them.
            "scan_cone_surfaces": "unknown",
            "access_panels": [{"name": "lid", "tool_free": True, "interlocked": True},
                              {"name": "beam tube", "tool_free": True, "interlocked": True},
                              {"name": "box side panels", "tool_free": False, "interlocked": False}],
            # The camera looks through its own window in the lid; its OD isn't specified (README §3.7, day0 §1.1).
            "windows": [{"name": "camera port", "od_1070": None, "eye_accessible": True, "sees": "specular",
                         "distance_m": 0.2, "rated_for": "diffuse"}],
        },
        "interlocks": {
            "devices": [{"part": "Omron D4NS-2CF", "kind": "tongue_direct_opening", "channels": 2, "on": "lid"},
                        {"part": "Omron D4NS-2CF", "kind": "tongue_direct_opening", "channels": 2, "on": "beam tube"}],
            "logic": {"part": "Omron G9SE-201", "kind": "safety_relay", "pl": "e", "manual_reset": True, "response_ms": 15},
            "outputs_to_laser_hardware_interlock": True, "achieved_pl": None,
            "key_switch": True, "emission_indicator": True, "estop": True, "daily_proof_test": True,
        },
        # eyewear: parts.csv S2, Thorlabs LG1, OD 7+ at 950-1080 nm (Thorlabs page read 2026-12-12)
        "service": {"eyewear_od_1070": 7.0, "alignment_power_w": 30.0, "controlled_area_plan": True, "sop": "planned",
                    "lso_registration": "planned", "signs_labels": False},
        "gas": {
            "inert_gas": "argon", "process_flow_lpm": 86.0, "build_hours": 4.1, "chamber_volume_l": 24.0,
            "supply": {"kind": "cylinder", "gas_m3_each": 9.5, "connected": 2, "secured": True, "regulator_rated": True,
                       "max_release_lpm": None, "space": "machine"},
            "supply_shutoff_on_alarm": True, "exhaust_to": "building_exhaust", "hepa_on_exhaust": True,
            "overpressure": "rated_relief", "chamber_o2_trace": True, "laser_o2_permissive": "software",
        },
        "room": {"name": "CB 154 (whole room, 9 ft ceiling assumed)", "machine_space_m3": round(CB154_ROOM_M3, 1),
                 "supply_space_m3": round(CB154_ROOM_M3, 1), "fresh_air_ach": None,
                 "o2_monitor": {"fixed": True, "alarm_pct": 19.5, "sensors": 1, "entry_alarm": False,
                                "relay_to_supply": True, "part": "Macurco OX-6"}},
        "powder": {"material": "AlSi10Mg", "reactive_metal": True, "inventory_kg": 2.0, "handling": "glovebox",
                   "bonded_grounded": True, "vacuum": "class_ii_group_e", "class_d": {"present": True, "travel_ft": 30},
                   "filter_changeout": "inert_bag_out", "dha": "planned", "powder_tested": "none",
                   "respirator_program": True, "storage": "closed_grounded", "listing": "none", "permit": "none"},
        "electrical": {
            "circuits": [
                {"id": "1PA-12", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [8.8],
                 "assigned_to": "Mastrex MX120 (planned)", "confirmed_free": False},
                {"id": "circuit B (unassigned)", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [15.2],
                 "assigned_to": None, "new": True},
            ],
            "control_panel": "UL508A_practice", "equipment_grounded": True, "isolation": "cord_and_plug",
            "heater_independent_limit": True, "safety_supply": "class2_24v", "acceptance": "none",
        },
    }


# The fixes the gate asks of FT-1 as drawn; each is a row in options.csv (option ids in brackets)
BASELINE_FIXES = {
    "LAS-13": "run the CAD's beam-hit check over the card's full ±88.9 mm field through the Ø90 window; if the feed tube or "
              "the floor in front of the deck is reachable, add a 1/4 in. 6061 beam-catch strip over them [SAF-BEAMCATCH]",
    "LAS-03": "camera-port window with OD >= 6 at 1070 nm (NoIR YAGW125: OD 7+, rated 300 W/cm² for 100 s) behind a baffle "
              "so it sees no direct or specular beam, or a camera housing that covers the port with tools [SAF-WIN-CAM]",
    "LAS-07": "estimate the achieved PL for the lid function (one D4NS with fault exclusion + G9SE-201 -> PL d) and record it",
    "LAS-14": "eyewear with OD >= 5.2 at 1070 nm for the full 300 W beam (FT-1's LG1 reads OD 7+) [SAF-EYEWEAR]",
    "LAS-16": "Class 4 signs and labels [SAF-SIGNS]",
    "GAS-01": "horn/strobe at the entry on the OX-6's relay [SAF-O2-STROBE]",
    "GAS-02": "one size-300 cylinder connected at a time (an orifice after the regulator doesn't cap a regulator failure: "
              "at cylinder pressure it passes ~35x its rated flow) [SAF-AR-STAND, SAF-O2-ROOM]",
    "POW-02": "send published AlSi10Mg combustibility data to the Fire Marshal (test only if asked)",
    "POW-11": "plan a field evaluation of the assembled machine [SAF-FIELD-EVAL]",
    "POW-12": "apply for the IFC §319.3.1 operational permit",
    "ELE-02": "Facilities confirms 1PA-12 is free (the MX120 wasn't bought) and runs a new 20 A circuit for circuit B, or "
              "frees a second assigned circuit",
    "ELE-08": "keep a custom-equipment test record (OSHA 1910.399) or use the field evaluation",
}


def baseline() -> dict:
    """FT-1 at 300 W with BASELINE_FIXES applied: the reference design that passes. Area runs merge onto this."""
    d = ft1_as_drawn()
    d["name"] = "FT-1 baseline (300 W, Saginaw box, with the gate's fixes)"
    d["enclosure"]["scan_cone_surfaces"] = "thick_metal"
    d["enclosure"]["scan_cone_material"] = "aluminum"           # SAF-BEAMCATCH: 1/4 in. 6061
    d["enclosure"]["scan_cone_thickness_mm"] = 6.35
    d["enclosure"]["windows"] = [{"name": "camera port", "od_1070": 6.0, "eye_accessible": True, "sees": "diffuse",
                                  "distance_m": 0.2, "rated_for": "diffuse"}]
    d["interlocks"]["achieved_pl"] = "d"
    d["service"]["eyewear_od_1070"] = 7.0
    d["service"]["signs_labels"] = True
    d["room"]["o2_monitor"]["entry_alarm"] = True
    d["gas"]["supply"]["connected"] = 1
    d["powder"]["powder_tested"] = "planned"
    d["powder"]["listing"] = "field_evaluation"
    d["powder"]["permit"] = "planned"
    d["electrical"]["circuits"] = [
        {"id": "1PA-12", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [8.8],
         "assigned_to": "Mastrex MX120 (planned)", "confirmed_free": "pending"},
        {"id": "new 120 V 20 A circuit (circuit B)", "volts": 120, "breaker_a": 20, "receptacle_a": 20, "loads_a": [15.2],
         "assigned_to": None, "new": True},
    ]
    d["electrical"]["acceptance"] = "custom_test_data"
    return d


def bought_machine(name: str, power_w: float = 300.0, listed_ul2011: bool = False, class1_certified: bool | None = None,
                   interlock_pl: str | None = None, window_od_1070: float | None = None, argon_lpm: float = 20.0,
                   build_hours: float = 4.0, chamber_o2_trace: bool = True, circuits: list | None = None,
                   field_eval_prebooked: bool = False) -> dict:
    """A commercial LPBF machine in CB 154: the maker supplies the enclosure, interlocks, window and chamber O2; the lab
    supplies what baseline() has for the room, argon supply, powder handling, PPE and approvals.

    class1_certified: True if the maker certifies the product Class 1 at this power (a 21 CFR 1040.10 report, a
    CDRH accession number, or an IEC 60825-1 report); None if unknown, which the gate treats as a Class 1 claim we
    must verify by measurement, with the interlock PL and window OD unknown until the maker documents them.
    listed_ul2011: True only for a machine with an NRTL listing to UL 2011; otherwise it needs a field evaluation like
    an assembled machine (IFC 2024 §319.3.2). circuits: a hardwired one gets isolation "lockable_disconnect", which the
    lab installs (a breaker lockout can serve; 1.10)."""
    d = baseline()
    d["name"] = name
    power_w, argon_lpm, build_hours = _num(power_w), _num(argon_lpm), _num(build_hours)   # 1.8: no float(None) crash
    d["laser"].update({"power_w": power_w, "fiber_termination": "affixed_collimator"})
    cert = class1_certified is True              # 1.6: only True counts ("unknown", "yes" or 1 don't)
    listed_ul2011 = listed_ul2011 is True
    field_eval_prebooked = field_eval_prebooked is True
    d["enclosure"] = {
        "type": "commercial_class1", "wall_material": "steel", "wall_thickness_mm": None,
        "class1_claim": "maker_certified" if cert else "design", "rated_power_w": power_w if cert else None,
        "beam_path_enclosed": True, "scan_cone_surfaces": "thick_metal" if cert else "unknown",
        "access_panels": [{"name": "door", "tool_free": True, "interlocked": True},
                          {"name": "service panels", "tool_free": False, "interlocked": False}],
        "windows": [{"name": "maker's viewing window", "od_1070": window_od_1070 if window_od_1070 is not None else
                     (7.0 if cert else None), "eye_accessible": True, "sees": "diffuse", "distance_m": 0.3,
                     "rated_for": "direct" if cert else "diffuse"}],
    }
    d["interlocks"] = {
        "devices": [{"part": "maker's door interlock", "kind": "coded", "channels": 2, "on": "door"}],
        "logic": {"part": "maker's safety circuit", "kind": "safety_relay" if (cert or interlock_pl) else "undocumented",
                  "pl": interlock_pl or ("d" if cert else None), "manual_reset": True, "response_ms": None},
        "outputs_to_laser_hardware_interlock": True, "achieved_pl": interlock_pl or ("d" if cert else None),
        "key_switch": True, "emission_indicator": True, "estop": True, "daily_proof_test": True,
    }
    d["gas"].update({"process_flow_lpm": argon_lpm, "build_hours": build_hours,
                     "chamber_o2_trace": chamber_o2_trace, "laser_o2_permissive": "hardware" if chamber_o2_trace else "none"})
    d["powder"].update({"listing": "UL2011_listed" if listed_ul2011 else "field_evaluation",
                        "field_eval_prebooked": field_eval_prebooked})
    d["electrical"].update({"control_panel": "UL508A_listed" if listed_ul2011 else "UL508A_practice",
                            "acceptance": "listed" if listed_ul2011 else "field_evaluation"})
    if circuits is not None:
        d["electrical"]["circuits"] = circuits
        if isinstance(circuits, (list, tuple)) and any(isinstance(c, dict) and c.get("hardwired") is True
                                                         for c in circuits):
            d["electrical"]["isolation"] = "lockable_disconnect"   # 1.10: no plug to pull (ELE-05)
    return d


def _num(v):
    """float(v) for a real number, else v unchanged so that check() fails it as not a number (1.8)."""
    if isinstance(v, numbers.Real) and not isinstance(v, bool):
        try:
            return float(v)
        except (OverflowError, ValueError, TypeError):
            return v
    return v


def _deep_merge(base: dict, changes: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (changes or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def with_changes(changes: dict, base: dict | None = None) -> dict:
    """baseline() (or `base`) with `changes` deep-merged in. Lists replace lists; dicts merge key by key.

    1.6: misspelled or unknown keys are merged in as given, and check() fails them (LAS-00 etc.) rather than ignoring
    them. Changing a type (enclosure.type, gas.supply.kind, interlocks.logic.part or .kind) without restating the
    fields that depend on it (TYPE_DEPENDENT) records those fields in "_inherited", and check() fails them: e.g. a new
    enclosure type must restate its walls, scan-cone surfaces, panels, windows and beam path. A list that replaces a
    base list is noted in "_replaced" with the names it drops (a note, not a failure)."""
    b = base if base is not None else baseline()
    if not isinstance(changes, dict):
        raise TypeError(f"changes must be a mapping, got {type(changes).__name__}")
    if not isinstance(b, dict):
        raise TypeError(f"base must be a mapping, got {type(b).__name__}")
    try:                                             # 1.9: numpy values compare as Python values; no RecursionError
        return _with_changes(_plain(changes), _plain(b))
    except RecursionError:
        raise TypeError("changes or base is nested too deeply (or contains itself)") from None


def _with_changes(changes: dict, b: dict) -> dict:
    base_inh = b.get("_inherited")
    if base_inh is None:                             # 1.9: 0, False, "" and {} are malformed, not "none"
        base_inh = []
    if not isinstance(base_inh, list) or not all(isinstance(p, str) for p in base_inh):   # 1.8: was AttributeError
        raise TypeError(f"base['_inherited'] must be a list of paths, got {_r(base_inh)}")
    out = _deep_merge(b, changes)
    out.pop("_inherited", None)
    inherited = [p for p in base_inh if _get(changes, p, _MISSING) is _MISSING]
    for tpath, (parent, deps) in TYPE_DEPENDENT.items():
        new_v, old_v = _get(changes, tpath, _MISSING), _get(b, tpath, _MISSING)
        if new_v is _MISSING or _same(new_v, old_v):
            continue
        ch_parent = _get(changes, parent, {}) or {}
        base_parent = _get(b, parent, {}) or {}
        for k in deps:
            if isinstance(base_parent, dict) and k in base_parent and not (isinstance(ch_parent, dict) and k in ch_parent):
                inherited.append(f"{parent}.{k}")
    if inherited:
        out["_inherited"] = sorted(set(inherited))
    replaced = {}
    for lpath, key in (("enclosure.access_panels", "name"), ("enclosure.windows", "name"), ("interlocks.devices", "on")):
        new_l, old_l = _get(changes, lpath, _MISSING), _get(b, lpath, _MISSING)
        if isinstance(new_l, list) and isinstance(old_l, list):
            new_names = [x.get(key) for x in new_l if isinstance(x, dict)]   # 1.9: a list, so unhashable names work
            dropped = [x.get(key) for x in old_l if isinstance(x, dict)
                       and not any(_same(x.get(key), n) for n in new_names)]
            if dropped:
                replaced[lpath] = dropped
    if replaced:
        out["_replaced"] = replaced
    return out


# ---------------------------------------------------------------------------------------------------------------
# Tables and CLI
# ---------------------------------------------------------------------------------------------------------------
def rules_markdown() -> str:
    lines = ["| Rule | Area | Requirement | Source | How it was read |", "|---|---|---|---|---|"]
    for r in RULES:
        src = f"[{r.source}]({r.url})" if r.url else r.source
        lines.append(f"| {r.id} | {r.area} | {r.text} | {src} | {r.read} |")
    return "\n".join(lines)


def summary(result: dict) -> str:
    lines = [f"{result['design']}: {'PASS' if result['pass'] else 'FAIL'} (gate {result['gate_version']})"]
    for area, r in result["areas"].items():
        lines.append(f"  {area:<10s} {'pass' if r['pass'] else 'FAIL'}")
        for f in r["failed"]:
            lines.append(f"     {f['rule']}: {f['why']}")
    aw = result["approval_weeks"]
    lines.append(f"  approvals in parallel with ordering and assembly {aw['parallel']} weeks (longest track); after "
                 f"assembly {aw['after_assembly']} weeks (in series); all estimates")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) > 1 and argv[1] == "--rules":
        print(rules_markdown())
        return 0
    if len(argv) > 1 and argv[1] not in ("--baseline", "--as-drawn"):
        with open(argv[1]) as fh:
            design = json.load(fh)
        if design.get("_merge_onto_baseline"):
            design = with_changes(design)
        print(json.dumps(check(design), indent=1))
        return 0
    which = argv[1] if len(argv) > 1 else None
    if which in (None, "--as-drawn"):
        print(summary(check(ft1_as_drawn())))
    if which in (None, "--baseline"):
        print(summary(check(baseline())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
