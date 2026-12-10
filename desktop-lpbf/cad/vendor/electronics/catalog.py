"""Specifications and sources of the electronics parts (#352).

SPEC holds the numbers each builder draws from (mm). SOURCES says where each part's geometry comes from, graded as in
FIDELITY.md: A the maker's own CAD, B a dimensioned drawing, C scaled photos (which photo, which known dimension),
D an envelope. A number that is not from the source is marked est. in the part's note.
"""
from __future__ import annotations

READ = "2026-12-10"
IN = 25.4

SPEC = {
    # ---- the 120 mm fan and its guard ----
    "fan": dict(pn="120 mm 24 VDC axial fan", frame=119.0, depth=25.0, corner_r=4.0, flange_t=4.0, hole_pitch=104.8,
                hole_d=4.3, venturi_d=116.0, hub_d=40.0, blades=7, struts=4),
    "fan_guard": dict(pn="Wire finger guard, 119 mm", wire_d=1.6, rings=(14.0, 26.0, 38.0, 50.0), height=8.0,
                      hole_pitch=104.8, hole_d=4.5),
    # ---- the control cabinet (wall-mount steel enclosure) ----
    "cabinet": dict(pn="Wall-mount enclosure 16 x 20 x 8 in", W=20 * IN, H=16 * IN, D=8 * IN, t=1.5, lip=19.0,
                    door_t=1.9, door_lap=6.0, gasket_w=8.0, foot=(38.0, 22.0, 2.7), foot_x=60.0, foot_hole_off=9.0,
                    foot_slot=(7.9, 12.7), panel=(17 * IN, 13 * IN), panel_t=2.7, panel_z=12.0, stud_d=6.35,
                    studs=((63.5, 63.5), (444.5, 63.5), (63.5, 342.9), (444.5, 342.9)), hinge=(6.0, 60.0),
                    hinge_y=(80.0, 326.4), latch_y=(203.2,)),
    "station_box": dict(pn="Push-button enclosure, 4 holes", W=80.0, L=280.0, H=65.0, t=3.0, lid_t=4.0, r=4.0,
                        lid_screws=((8, 8), (72, 8), (8, 272), (72, 272)), gland=("M20", 30.0, 20.5)),
    # ---- operator devices (22 mm) ----
    "estop": dict(pn="E-stop, 40 mm mushroom, 3 NC", bezel_d=29.6, bezel_h=6.0, stem_d=22.0, head_d=40.0, head_h=24.0,
                  head_z=36.0, body_d=27.0, nut_t=4.0, blocks=3, depth=58.0, yellow_ring=True),
    "key_switch": dict(pn="Key selector, 2 position, 3 NO", bezel_d=29.6, bezel_h=6.0, cyl_d=24.0, front_h=24.0,
                       body_d=27.0, blocks=3, depth=58.0),
    "push_button": dict(pn="Flush push button, 22 mm", bezel_d=29.6, bezel_h=11.0, btn_d=24.0, btn_proud=0.0,
                        body_d=27.0, depth=48.0),
    "pilot_light": dict(pn="LED pilot light 24 V, 22 mm", bezel_d=29.6, bezel_h=11.0, lens_d=24.0, lens_proud=1.0,
                        body_d=27.0, depth=45.0),
    "solo": dict(pn="AutomationDirect SOLO SL4848-VR-D", front=(48.0, 48.0), bezel_t=10.0, display_h=20.0,
                 case=(44.8, 44.8), depth=80.0, tb_d=12.0, cutout=(45.0, 45.0)),
    "cn708": dict(pn="DwyerOmega CN708", front=(48.0, 24.0), bezel_t=9.0, display_h=12.0, case=(44.5, 22.0),
                  depth=80.0, tb_d=12.0, cutout=(45.0, 22.2), keys_x=(-14.0, 14.0)),
    "stack_light": dict(pn="LED stack light, 3 tiers, 24 VDC", base_d=40.0, base_h=18.0, pole_d=20.0, pole_l=60.0, d=40.0,
                        body_h=20.0, tier_h=30.0, cap_h=12.0),
}

SOURCES = {}
