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
    "cabinet": dict(pn="Wall-mount enclosure 24 x 24 x 8 in, painted steel, with a 21 x 21 in back panel", W=24 * IN,
                    H=24 * IN, D=8 * IN, t=1.5, lip=19.0, door_t=1.9, door_lap=6.0, gasket_w=8.0, foot=(38.0, 22.0, 2.7),
                    foot_x=60.0, foot_hole_off=9.0, foot_slot=(7.9, 12.7), panel=(21 * IN, 21 * IN), panel_t=2.7,
                    panel_z=12.0, stud_d=6.35, studs=((63.5, 63.5), (546.1, 63.5), (63.5, 546.1), (546.1, 546.1)),
                    hinge=(6.0, 60.0), hinge_y=(110.0, 499.6), latch_y=(150.0, 459.6)),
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
    # ---- supplies (Mean Well, Zaber) ----
    "hrp600": dict(pn="Mean Well HRP-600-24 (24 V 27 A, PFC)", L=218.0, W=105.0, H=63.5, color="mw",
                   term=dict(n=7, pitch=9.5, depth=20.0, y0=18.0, z0=6.0, h=16.0, screw_d=6.0, cover=True),
                   vents=(("top", 14, 6.0, 3.0, 40.0, 120.0, 52.5),), fan=(165.0, 52.5, 56.0, "top"),
                   holes_bottom=((32.5, 20.0), (32.5, 85.0), (182.5, 20.0), (182.5, 85.0)), hole_d=3.3,
                   label=(60.0, 140.0, 10.0, 40.0), side_mount=True),
    "lrs350": dict(pn="Mean Well LRS-350-24 (24 V 14.6 A)", L=215.0, W=115.0, H=30.0, color="mw",
                   term=dict(n=9, pitch=9.5, depth=18.0, y0=14.0, z0=4.0, h=14.0, screw_d=6.0, cover=True),
                   vents=(("top", 20, 5.0, 2.5, 60.0, 60.0, 57.5),), fan=(165.0, 57.5, 50.0, "top"),
                   holes_bottom=((32.5, 15.0), (32.5, 100.0), (182.5, 15.0), (182.5, 100.0)), hole_d=3.3,
                   label=(60.0, 140.0, 75.0, 105.0), side_mount=False),
    "sdr240": dict(pn="Mean Well SDR-240-24 (24 V 10 A, DIN)", W=63.0, H=125.2, D=113.5, color="mw",
                   profile=[(-62.6, 7.5), (62.6, 7.5), (62.6, 7.5 + 85.0), (40.0, 7.5 + 113.5), (-40.0, 7.5 + 113.5),
                            (-62.6, 7.5 + 85.0)],
                   terms=((-1, 4, 7.62, -55.0, 7.5 + 70.0, 1.0), (1, 6, 7.62, 55.0, 7.5 + 70.0, 1.0)),
                   vents=((8, 7.0, 3.0, 40.0, 7.0, 0.0, 7.5 + 113.5),), label=(-30.0, 30.0, 7.5 + 113.5),
                   led=(42.0, 7.5 + 113.5)),
    "hdr150_15": dict(pn="Mean Well HDR-150-15 (15 V 9.5 A, adj. 13.5-18 V)", w=105.0, H=90.0, D=54.5, front=45.0,
                      step_z=30.0, n_top=5, n_bot=3, color="light_gray"),
    "hdr60_5": dict(pn="Mean Well HDR-60-5 (5 V 6.5 A, adj. 4.5-5.5 V)", w=52.5, H=90.0, D=54.5, front=45.0,
                    step_z=30.0, n_top=4, n_bot=3, color="light_gray"),
    "ps14s": dict(pn="Zaber PS14S-48V37 (48 V 3.75 A, isolated)", L=200.0, W=69.0, H=44.0, r=6.0),
    # ---- DIN devices ----
    "breaker_2p": dict(pn="Miniature circuit breaker, 2-pole, 15 A, C curve", w=36.0, H=90.0, D=70.0, front=45.0,
                       n_top=2, n_bot=2, color="white"),
    "breaker_1p": dict(pn="Miniature circuit breaker, 1-pole (supplementary), 2-10 A", w=18.0, H=90.0, D=70.0,
                       front=45.0, n_top=1, n_bot=1, color="white"),
    "g9se": dict(pn="Omron G9SE-201 safety relay", w=17.5, H=100.0, D=115.0, front=60.0, step_z=75.0, n_top=3,
                 n_bot=3, color="relay"),
    "contactor": dict(pn="DC contactor, 24 VDC coil (heater bus K1, K2)", w=45.0, H=77.0, D=93.0, front=45.0,
                      step_z=50.0, n_top=4, n_bot=4, color="gray"),
    "ssr_hs": dict(pn="Crydom D1D20 DC SSR on a DIN-rail heat sink", w=45.0, H=100.0, D=95.0, fins=9,
                   ssr=(57.2, 44.5, 22.6)),
    "plc_rsc": dict(pn="Phoenix Contact PLC-RSC-24DC/21 relay", w=6.2, H=80.0, D=94.0),
    "pi_node": dict(pn="Raspberry Pi 5 + MCC 134 + MCC 128 on a DIN carrier", carrier=(110.0, 100.0, 3.0),
                    board_at=(12.0, -28.0), standoff=8.0, pi_edge=((2.0, 18.0, 16.0), (21.0, 38.0, 16.0),
                                                               (39.0, 55.0, 13.5)),
                    hats=(("MCC 134", 9.0), ("MCC 128", 9.0)), stack=14.0, hat_term=(30.0, 8.0, 10.0)),
    "opto16": dict(pn="16-channel opto-isolated input board, 24 V, on a DIN carrier", carrier=(120.0, 90.0, 3.0),
                   standoff=6.0, board=(112.0, 80.0), terms=((-30.0, 16, 5.08), (30.0, 10, 5.08)),
                   chips=((-30, 0), (-10, 0), (10, 0), (30, 0))),
    "uln8": dict(pn="ULN2803A relay-interface board, 8 channels, on a DIN carrier", carrier=(72.0, 90.0, 3.0),
                 standoff=6.0, board=(65.0, 80.0), terms=((-30.0, 10, 5.08), (30.0, 10, 5.08)), chips=((0, 0),)),
    "rs485": dict(pn="USB-RS485 adapter on a DIN carrier", carrier=(45.0, 90.0, 3.0), standoff=6.0,
                  board=(40.0, 70.0), terms=((-28.0, 4, 5.08),), chips=((0, 10),)),
    "duct": dict(pn="Slotted wiring duct 40 x 60 mm with cover", w=40.0, d=60.0, t=1.8, finger=6.0, slot=4.0),
    # ---- computing ----
    "pc": dict(pn="Tower PC with a free full-height PCIe slot (Dell OptiPlex Tower class)", W=154.0, D=292.6, H=324.3,
               feet_h=0.0, r=3.0, bezel=15.0, slots_x=(14.0, 134.0), slot_z0=130.0, n_slots=4, card_slot=0,
               mb_x=134.0 + 4.0, psu=(8.0, 146.0, 10.0, 95.0), psu_grille=(14.0, 74.0, 18.0, 88.0), iec=(116.0, 52.0),
               rear_io=((96.0, 140.0, 225.0, 305.0),), front_ports=((50.0, 104.0, 280.0, 290.0),),
               power_button=(77.0, 300.0), side_vents=((12, 8.0, 3.0, 60.0, 60.0, 180.0),),
               rear_ports={"eth": (130.0, 240.0), "usb": (110.0, 260.0)}),
    "rtc4": dict(pn="SCANLAB RTC4 PCIe board", board=(167.6, 106.7), pcie_y=(40.0, 129.0), bracket=(120.0, 18.42, 1.0),
                 chips=((60.0, 55.0, 27.0, 27.0, 2.5), (110.0, 40.0, 20.0, 20.0, 2.0), (120.0, 80.0, 14.0, 10.0, 2.0)),
                 connectors={"scan_head": ("B", 36.0), "laser": ("A", 88.0)}),
}

SOURCES = {}
