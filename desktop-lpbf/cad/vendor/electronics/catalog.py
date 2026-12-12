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
    "fan": dict(pn="ebm-papst 4414 F, 119 x 119 x 25.4 mm, 24 VDC, 170 m3/h", frame=119.0, depth=25.55, corner_r=7.1,
                flange_t=4.0, hole_pitch=104.8, hole_d=4.3, venturi_d=118.0, hub_d=47.0, blades=7, struts=4),
    "fan_guard": dict(pn="ebm-papst LZ30-4 finger guard, steel wire", wire_d=1.6,
                      rings=(25.75, 30.3, 34.85, 39.4, 43.95, 48.5, 53.05, 57.6), height=4.7, hole_pitch=104.8,
                      hole_d=4.3),
    # ---- the control cabinet (wall-mount steel enclosure) ----
    "cabinet": dict(pn="Saginaw SCE-24H2408LP, 24 x 24 x 8 in, NEMA 4/12 carbon steel, with an SCE-24P24 back panel",
                    # #407: every number below measured on Saginaw's own STEP for this part number (its CAD package,
                    # read 2026-12-12; the file is not committed), in enclosures.py's cabinet frame
                    W=24 * IN, H=24 * IN, D=8 * IN, t=1.905,          # 14 ga; D to the front flange's outer face
                    collar=(34.925, 223.84),     # the opening's formed collar: its outer face in from each side; its top
                    door=(7.48, 586.6, 24.6, 585.0, 209.37, 230.33),   # the pan (22.80 x 22.06 in.), 20.96 deep returns
                    gasket=(26.73, 582.43, 27.17, 582.43, 15.5, 221.31, 228.42, 5.588),   # outline x, y; bead; z; radius
                    pocket=(67.04, 84.19, 379.08, 396.23, 102.71, 356.71, 197.82, 2.03),   # the door's print pocket, a
                    # hat section: its flanges' x, walls' x, y, floor z, sheet; the U its top edge dips to (x, y):
                    pocket_dip=((118.0, 356.71), (130.0, 354.18), (145.0, 346.28), (160.0, 327.95), (175.0, 301.44),
                                (190.0, 276.8), (205.0, 262.65), (220.0, 256.46), (231.6, 255.11), (245.0, 256.9),
                                (260.0, 263.76), (275.0, 279.44), (290.0, 304.4), (305.0, 331.11), (320.0, 347.54),
                                (335.0, 354.71), (342.0, 356.71)),
                    panel=(38.89, 38.89, 531.82, 531.82), panel_t=3.175, panel_z=(8.26, 30.48),   # a pan: returns, face
                    panel_ret=50.8, panel_holes=(12.7, 7.14, ((76.04, 76.04), (534.55, 76.97), (76.04, 533.56),
                                                               (533.56, 533.56))),   # returns 2 in. short of the corners
                    studs=((60.35, 60.35), (549.25, 60.35), (60.35, 549.25), (549.25, 549.25)),
                    stud=(8.39, 24.51, 13.09, 27.31, 9.53, 43.18),    # 3/8-16 collar stud: d to z (neck, collar, thread)
                    nut=(18.9, 8.5),                                   # the panel's flange nuts
                    feet=(76.2, 533.4), foot=(50.8, 63.5, 31.75, 5.08, 0.38),  # x; w, l, past the edge, thick, off the back
                    foot_hole=(11.13, 15.87), foot_bolt=(19.05, 9.5, 10.4, 17.0, 7.3),   # hole d, past the edge; bolt
                    hinge_y=(120.65, 488.95), clamp_y=(122.55, 487.05), hasp_y=302.9),
    "station_box": dict(pn="IDEC FB3W-413Z control box, 4 holes at 36 mm centers, polycarbonate, beige cover",
                        L=200.0, W=76.0, H=59.5, cover_t=3.0, wall=2.5, floor=2.0, r=6.0, cover_h=22.0, pitch=36.0,
                        n_holes=4, hole_d=22.3, key=(3.2, 24.1), ko_d=21.3, ko_z=18.0, screws=(6.5, 6.5),
                        rear_m4=(144.0, 62.0), inner=(150.0, 45.0), color="cream", base_color="dark"),
    # ---- operator devices (IDEC HW / XW, 22 mm): z 0 on the panel's front face, the operator +z. Profiles are
    #      (z0, z1, diameter) read off IDEC's catalog drawings and measured off its STEP files (sections every 1-3 mm) ----
    "estop": dict(pn="IDEC XW1E-BV403M-R, 40 mm mushroom, push-lock turn-reset, 3 NC", proj=32.0, behind=47.2,
                  behind_cover=48.7, housing=(-20.1, 18.5, -18.5, 18.5, -47.2, -11.0), cover=(16.0, 16.7, -48.7, -39.8),
                  front=((0.0, 0.5, 33.0), (0.5, 6.8, 30.0), (6.8, 7.9, 33.4), (7.9, 19.4, 34.2), (19.4, 20.5, 39.2),
                         (20.5, 28.5, 40.0), (28.5, 29.7, 39.8), (29.7, 30.8, 38.8), (30.8, 31.6, 35.6),
                         (31.6, 32.0, 19.6)), red_from=7.4, neck=(-11.0, 0.0, 22.0)),
    "key_switch": dict(pn="IDEC HW1K-2PB11, 2-position key selector, maintained, 1 NO + 1 NC", behind=49.4,
                       front=((0.0, 2.0, 29.4), (2.0, 5.5, 28.4), (5.5, 13.0, 24.0)), key=(13.0, 30.5, 13.3, 2.4),
                       blocks=2),
    "push_button": dict(pn="IDEC HW1B-M1F10-S, flush, momentary, 1 NO, blue", behind=49.4,
                        front=((0.0, 4.0, 29.0), (4.0, 9.8, 27.8)), button=(9.8, 12.8, 23.6), blocks=1),
    "pilot_light": dict(pn="IDEC HW1P-1FQD-R-24V, LED pilot light, 24 V, red", behind=44.35,
                        front=((0.0, 3.0, 28.9),), lens=(3.0, 7.0, 23.5)),
    # HW contact block HW-C10 / HW-C01 (one per half of the adapter, IDEC's STEP): x 0-14.7, y +-20.7, 32.4 deep;
    # the operator's mounting adapter with its latch lever (z -28.5 to -9.4, y -18.5 to +25.0)
    "hw_block": dict(x=(0.0, 14.7), y=(-20.7, 20.7), z=(-49.4, -17.0), adapter=(-14.7, 14.7, -18.5, 25.0, -28.5, -9.4),
                     lock_ring=(-7.5, -2.5, 28.4)),
    "solo": dict(pn="AutomationDirect SOLO SL4848-VR-D", front=(48.0, 48.0), bezel_t=9.4, gasket=(48.77, 2.28),
                 display_h=20.0, case=(44.7, 44.7), depth=77.73, tb_d=0.0, cutout=(45.0, 45.0)),
    "cn708": dict(pn="DwyerOmega CN708 limit controller (discontinued; TSF-4040 fits the same cutout)", front=(75.0, 34.0),
                  bezel_t=8.0, gasket=(75.0, 0.0), display_h=16.0, case=(70.0, 28.0), depth=69.0, tb_d=0.0,
                  cutout=(71.0, 29.0), keys_x=(-24.0, -12.0, 12.0, 24.0)),
    "stack_light": dict(pn="PATLITE LR4-302WJNW-RYG signal tower, 3 tiers, 24 VDC, direct mount", d=40.0, body_h=80.0,
                        tier_h=40.0, cap_h=19.0, cap_dome=3.5, studs=((0.0, -15.0), (12.99, 7.5), (-12.99, 7.5)),
                        stud=(3.0, 12.0), packing=(37.7, 0.5), cable_d=7.5),
    # ---- supplies (Mean Well, Zaber) ----
    "hrp600": dict(pn="Mean Well HRP-600-24 (24 V 27 A, PFC, fan cooled)", L=218.0, W=105.0, H=63.5, color="mw",
                   blocks=(("ac", (-10.95, 14.42, 3.0, 37.5, 8.42, 23.97), -1, (29.9, 20.3, 10.6), 15.8, 7.0),
                           ("dc", (213.0, 233.5, 23.25, 91.75, 8.6, 29.26), 1, (85.3, 74.3, 63.3, 52.3, 41.3, 30.0),
                            18.2, 6.0)),
                   fan_end=(47.5, 92.5, 9.7, 54.7), exhaust=(10, 7.5, 25.5, 5.0, 24.0, 47.06),
                   holes_side=((32.8, 12.5), (32.8, 50.8), (185.2, 12.5), (185.2, 50.8)),
                   holes_bottom=((32.8, 20.75), (32.8, 84.25), (185.2, 20.75), (185.2, 84.25)), hole_d=4.0,
                   label=(60.0, 170.0, 15.0, 90.0), side_mount=True),
    "lrs350": dict(pn="Mean Well LRS-350-24 (24 V 14.6 A)", L=215.0, W=115.0, H=30.0, color="mw",
                   term=dict(n=9, pitch=9.5, depth=15.0, y0=4.5, z0=8.0, h=15.0, screw_d=6.0, cover=False),
                   fan=(167.4, 78.3, 56.0, "top"), cover_x0=15.0,
                   holes_bottom=((32.5, 32.5), (32.5, 82.5), (182.5, 32.5), (182.5, 82.5)), hole_d=4.0,
                   label=(40.0, 130.0, 15.0, 100.0), side_mount=True),
    "sdr240": dict(pn="Mean Well SDR-240-24 (24 V 10 A, DIN)", W=63.0, color="mw",
                   profile=[(-62.03, 12.9), (63.17, 12.9), (63.17, 119.8), (49.70, 121.18), (30.68, 123.8),
                            (0.57, 126.85), (-29.54, 123.8), (-49.70, 121.1), (-62.03, 119.8)],
                   bracket=(4.5, 58.5, -57.33, 27.17, 3.0, 12.9),
                   terms=((3, 10.0, 17.3, -54.48, 123.45, (12.15, 42.85, 101.7, 113.6), -1),
                          (6, 6.38, 12.6, 54.47, 124.0, (8.45, 48.6, 101.7, 113.6), 1)),
                   led=(49.0, 56.4, 23.83, 28.83, 124.29), label=(5.0, 46.0, -40.0, 20.0)),
    "hdr150_15": dict(pn="Mean Well HDR-150-15 (15 V 9.5 A, adj. 13.5-18 V)", w=105.0, H=90.0, D=53.7, color="light_gray",
                      profile=[(-45.0, 7.5), (45.0, 7.5), (45.0, 38.0), (31.82, 38.0), (31.82, 49.7), (22.58, 49.7),
                               (22.58, 61.2), (-22.58, 61.2), (-22.58, 49.7), (-31.82, 49.7), (-31.82, 38.0),
                               (-45.0, 38.0)],
                      screws=((10.0, 36.0, 38.0), (17.5, 36.0, 38.0), (25.0, 36.0, 38.0), (32.5, 36.0, 38.0),
                              (85.82, -36.0, 38.0), (95.82, -36.0, 38.0)), led=(8.0, 26.0, 61.2)),
    "hdr60_5": dict(pn="Mean Well HDR-60-5 (5 V 6.5 A, adj. 4.5-5.5 V)", w=52.52, H=90.0, D=54.4, color="light_gray",
                    profile=[(-45.15, 7.5), (44.85, 7.5), (44.85, 38.7), (31.82, 38.7), (31.82, 50.4), (22.58, 50.4),
                             (22.58, 61.9), (-22.58, 61.9), (-22.58, 50.4), (-31.82, 50.4), (-31.82, 38.7),
                             (-45.15, 38.7)],
                    screws=((8.0, 36.0, 38.7), (15.5, 36.0, 38.7), (23.0, 36.0, 38.7), (30.5, 36.0, 38.7),
                            (35.0, -36.0, 38.7), (45.0, -36.0, 38.7)), led=(6.0, 26.0, 61.9)),
    "ddr30_12": dict(pn="Mean Well DDR-30G-12 (9-36 VDC in, 12 V 2.5 A out, DIN)", w=35.02, H=90.0, D=54.4,
                     color="light_gray",
                     profile=[(-45.15, 7.5), (44.85, 7.5), (44.85, 38.7), (31.82, 38.7), (31.82, 50.4), (22.58, 50.4),
                             (22.58, 61.9), (-22.58, 61.9), (-22.58, 50.4), (-31.82, 50.4), (-31.82, 38.7),
                             (-45.15, 38.7)],
                     screws=((22.67, 36.8, 38.7), (27.67, 36.8, 38.7), (13.81, -37.55, 38.7), (23.81, -37.55, 38.7)),
                     led=(4.5, 18.0, 61.9)),
    # Zaber PS14S-48V37 = EDAC EA11701S, the EA1170 housing (fit/zaber_ps14s.py). A US import record (ImportGenius,
    # Zaber Technologies, 2021-11-06) lists the four Zaber isolated supplies by EDAC model number; Wall Industries'
    # DTEA1170 drawing (2015-10-07) dimensions the housing, 179 x 65 x 40 (+-1; EDAC's catalog: 179 x 64.2 x 40), and its
    # features are read off it at 1.637 px/mm (+-1): the top's three grooves 6.65 apart, jogging 15.3 at 37 deg (1.0
    # wide, 0.8 deep: est.); the LED (1.5 x 6) at (152, 14.5); the ribbed DC boot (12.4 wide, 17 long) at y 18.2, mid-
    # height; the C14 end's recess (35 x 28, 32 x 25 at its floor) and the C14 inlet (IEC 60320: 24.2 x 16.1, earth pin
    # up) centered; four feet dia. 9 (1.5 tall, est.) 9.5 from the ends and 6.4 from the long edges; a 73 x 43 label
    # recess underneath; the parting line at mid-height. Frame: x from the C14 end, y from the LED's long edge, z up.
    # Zaber's photo: the LED and the six bends of the grooves' jog land 3.5 mm (median) from these places.
    "ps14s": dict(pn="Zaber PS14S-48V37 (48 V 3.75 A, isolated): EDAC EA11701S, the EA1170 housing",
                  L=179.0, W=65.0, H=40.0, r_edge=3.0, r_corner=2.0, feet=(9.0, 1.5, 9.5, 6.4),
                  grooves=[[(-1.0, 26.3), (40.0, 26.3), (60.6, 41.5), (180.0, 41.5)],
                           [(-1.0, 32.9), (37.7, 32.9), (58.7, 48.2), (180.0, 48.2)],
                           [(-1.0, 39.6), (35.8, 39.6), (55.9, 54.9), (180.0, 54.9)]],
                  groove=(1.0, 0.8), led=(152.0, 14.5, 1.5, 6.0), boot=(18.2, 12.4, 7.0, 17.0, 5), cable_d=5.0,
                  cable_stub=25.0, recess=(35.0, 28.0, 32.0, 25.0, 3.0), c14=(24.2, 16.1, 12.0), label=(73.0, 43.0, 0.3)),
    # ---- DIN devices ----
    "breaker_2p": dict(pn="Eaton FAZ-C20-2-NA, 2-pole 20 A C curve (UL 489)", w=35.4, H=105.0, D=67.5, color="white",
                       profile=[(-52.25, 2.0), (52.75, 2.0), (52.75, 51.5), (22.75, 51.5), (22.75, 67.5), (-22.25, 67.5),
                               (-22.25, 51.5), (-52.25, 51.5)],
                       screws=((8.85, 33.25, 49.3), (26.55, 33.25, 49.3), (8.85, -32.75, 49.3), (26.55, -32.75, 49.3)),
                       screw_d=7.15, toggle=(-4.0, 4.0, 67.5, 75.04)),
    "breaker_1p": dict(pn="Eaton FAZ-C10-1-NA class, 1-pole C curve (UL 489)", w=17.7, H=105.0, D=67.5, color="white",
                       profile=[(-52.25, 2.0), (52.75, 2.0), (52.75, 51.5), (22.75, 51.5), (22.75, 67.5), (-22.25, 67.5),
                               (-22.25, 51.5), (-52.25, 51.5)],
                       screws=((8.85, 33.25, 49.3), (8.85, -32.75, 49.3)), screw_d=7.15, toggle=(-4.0, 4.0, 67.5, 75.04)),
    "g9se": dict(pn="Omron G9SE-201 safety relay (push-in terminals)", w=17.5, H=124.0, D=105.0, color="relay",
                 profile=[(-62.0, 7.5), (62.0, 7.5), (62.0, 109.5), (59.0, 112.5), (-59.0, 112.5), (-62.0, 109.5)],
                 tabs=(71.0, -73.5, 11.4),                     # the screw-mount tabs, pushed in when on the rail
                 holes=[(6.4, y) for y in (20.6, 13.2, 5.6, -1.8, -9.3, -40.3, -49.0)] +
                       [(11.1, y) for y in (16.8, 9.4, 1.9, -5.5, -13.0, -44.0, -52.7)], hole_d=4.3, hole_z=112.5,
                 led_block=(2.0, 15.5, 29.5, 59.0, 112.5, 116.5)),
    # WEG CWBS12-33-30C03 (K1, K2): the side profile traced off AutomationDirect's vector 2D drawing (fit/weg_cwbs12.py:
    # 0.25 mm tolerance; its depth 137.5, height 78.4 and width 44.8 read back within 0.03 %), the main body's part of it
    # matching the STEP's projected silhouette at IoU 0.9986. (y, z) in the din.py frame: the rail's center at the
    # middle of the drawing's "35mm DIN RAIL" note, the rail's top on the two clip lugs, so the feet stand 2.5 off the
    # panel and the front plate is 140.0 out. The body is 44.8 wide; the front auxiliary block (3 NO / 3 NC safety
    # contacts with the body's own 1 NO + 1 NC) from z 101.1 is 42.0 wide (from the front view's outline, +-0.4; the
    # BFB-22's housing, which fit/weg_bfb22.py matches to this block, is 42.0). Screws (x, y, z of the head's top): the
    # 12 terminal screws measured off the STEP (heads dia. 5.8); the block's 8 where the front view has them (the
    # BFB-22's lie within 0.03 mm), with the BFB-22's heads (dia. 5.8, tops 7.0 under the front plate) in its wells (8.0
    # across). block_tab: the BFB-22's front tab (x0, x1, y0, y1, height), 1.7 proud of the plate, which WEG's 139.2
    # overall includes and AutomationDirect's 137.5 leaves out; so D is 141.7.
    "contactor": dict(pn="WEG CWBS12-33-30C03 safety contactor, 24 VDC coil, 3 NO / 3 NC safety auxiliaries (DC-1 20 A per pole)",
                      w=44.8, H=78.4, D=141.7, color="#c4c7cb", block_color="#b9bcc1", body_x=(0.0, 44.8),
                      block_x=(1.4, 43.4), block_z0=101.1,
                      profile=[
                               (40.16, 3.18), (36.21, 2.48), (15.16, 2.48), (15.43, 5.50), (16.28, 6.02), (19.11, 6.28),
                               (19.11, 7.48), (15.41, 7.48), (15.36, 6.98), (10.86, 6.98), (10.81, 7.48), (3.13, 7.48),
                               (1.88, 7.08), (-0.81, 7.48), (-17.59, 7.48), (-17.62, 6.25), (-16.64, 6.05), (-16.62, 5.30),
                               (-18.92, 2.48), (-37.86, 2.50), (-37.86, 18.70), (-31.36, 18.75), (-31.36, 42.85), (-36.36, 42.90),
                               (-36.36, 48.20), (-35.86, 48.25), (-35.86, 55.30), (-34.67, 55.40), (-37.24, 55.42), (-37.79, 57.78),
                               (-38.06, 77.47), (-35.32, 79.03), (-27.72, 79.10), (-27.72, 79.78), (-26.92, 80.30), (-26.74, 94.22),
                               (-22.92, 95.68), (-14.26, 95.70), (-14.24, 100.10), (-14.87, 100.15), (-14.87, 101.10), (-15.22, 101.22),
                               (-16.87, 110.45), (-21.47, 115.05), (-21.44, 137.20), (-16.89, 137.20), (-16.84, 138.60), (-6.97, 140.00),
                               (9.06, 140.00), (18.96, 138.60), (19.01, 137.20), (23.58, 137.18), (23.58, 115.05), (18.98, 110.45),
                               (18.18, 105.78), (22.16, 105.70), (22.18, 102.65), (18.68, 102.62), (17.28, 101.12), (16.78, 101.10),
                               (16.58, 95.70), (25.24, 95.68), (28.98, 94.28), (29.24, 80.30), (30.04, 79.78), (30.04, 79.10),
                               (37.61, 79.03), (40.36, 77.55), (40.18, 58.38), (39.56, 55.42), (36.98, 55.40), (38.18, 55.30),
                               (38.18, 48.25), (38.68, 48.20), (38.68, 42.90), (33.68, 42.85), (33.68, 9.55), (40.16, 9.52)],
                      screws=((8.4, 33.43, 75.73), (22.4, 33.43, 75.73), (36.4, 33.43, 75.73), (7.25, 21.16, 92.35),
                              (17.35, 21.16, 92.35), (37.55, 21.51, 92.37), (7.25, -18.84, 92.35), (17.35, -18.84, 92.35),
                              (37.55, -19.19, 92.37), (8.4, -31.11, 75.73), (22.4, -31.11, 75.73), (36.4, -31.11, 75.73)),
                      screw_d=5.8,
                      block_screws=tuple((x, y, 133.0) for y in (13.56, -11.43) for x in (7.25, 17.33, 27.45, 37.57)),
                      block_screw_d=5.8, block_well_d=8.0, block_tab=(33.8, 40.8, -0.69, 2.81, 1.7),
                      marker=(5.4, 25.4, -2.45, 4.56, 1.0, 0.3, 0.2),
                      holes=((4.9, 36.16), (39.9, 36.16), (4.9, -33.84), (39.9, -33.84)), hole_d=4.5,
                      hole_z=18.7),
    "ssr_hs": dict(pn="Sensata Crydom D1D20 DC SSR on an HS201DR DIN heat sink (2.0 C/W)", w=45.0, H=81.0, D=86.5,
                   tabs=88.1, fins=4, channel=(6.8, 10.5, 71.0), ssr=(57.3, 44.5, 22.6), ssr_screws=23.85),
    # Phoenix Contact PLC-RSC-24DC/21 (2966171). The side profile traced off Phoenix's vector drawings of a 6.2 mm
    # PLC module on NS 35 (fit/plc_rsc.py: PLC-V8/FLK14/OUT 2295554 p. 6 for the lever half, PLC-V8/FLK14/IN 2296553
    # p. 8 for the latch half; the halves agree at IoU 0.9999 where both drawings show the module; the polygon lies
    # 0.03 mm (median) and 0.06 mm (p95) from the drawn lines): -40.52..40.03 across the rail, the lever's top 94.53 off
    # the panel (87.0 above the rail's top), the bridge shafts open through the width. The relay (REL-MR-24DC/21,
    # 28 x 15 x 5) shows in the window -16.3..10.15 x 72.4..87.58, the lever above the line (10.15, 87.58)-(19.0, 85.3),
    # the LED is the bump at -25.6..-22.6 on the coil side's top; colors from Phoenix's 2025 data sheet photo. The coil's
    # two terminals (A2- top, A1+ middle) on the latch side, the contacts' three (11, 14, 12 from the top) on the lever
    # side, per the photo: the wire entries in the step walls (3.0 x 3.4, est.), the screws from the front through the
    # steps (dia. 3.8, est.). PLC-ATP BK end plates (2966841): 97.4 across (53.7 toward the coil side, so that the plate
    # covers the module's outline), 85.1 above the rail's top, 2 thick; its outline read off the drawing at 1.8 px/mm
    # (+-1).
    "plc_rsc": dict(pn="Phoenix Contact PLC-RSC-24DC/21 (2966171) relay module", w=6.2, H=80.6, D=94.5, end_plate=2.0,
                    profile=[(20.72, 91.12), (19.67, 91.38), (18.78, 91.22), (17.67, 89.83), (17.67, 89.58),
                             (18.03, 89.42), (17.88, 88.78), (16.17, 89.08), (15.92, 89.67), (15.53, 89.62),
                             (15.33, 89.08), (14.33, 89.22), (14.33, 89.88), (14.08, 90.08), (13.77, 90.03),
                             (13.58, 89.72), (11.83, 90.08), (11.88, 90.62), (12.42, 90.83), (12.02, 92.67),
                             (11.58, 93.08), (10.33, 93.33), (10.27, 94.28), (10.12, 94.47), (9.08, 94.53),
                             (8.42, 93.92), (8.83, 91.92), (8.83, 90.28), (8.42, 88.33), (8.88, 87.72),
                             (8.83, 87.58), (-17.58, 87.58), (-22.62, 86.53), (-23.07, 87.38), (-23.38, 87.58),
                             (-24.27, 87.72), (-25.02, 87.42), (-25.27, 87.12), (-25.57, 85.83), (-28.43, 85.22),
                             (-28.48, 73.12), (-27.02, 66.33), (-33.12, 65.03), (-33.48, 64.83), (-33.48, 57.98),
                             (-31.23, 47.67), (-30.62, 47.42), (-30.12, 47.83), (-29.82, 47.38), (-27.62, 46.77),
                             (-27.18, 45.58), (-22.93, 44.48), (-22.62, 44.12), (-22.98, 43.33), (-27.43, 44.52),
                             (-28.32, 43.73), (-28.62, 43.73), (-30.57, 44.27), (-31.12, 44.02), (-31.43, 44.48),
                             (-34.08, 45.17), (-40.17, 43.88), (-40.52, 43.67), (-40.52, 36.83), (-38.27, 26.53),
                             (-37.62, 26.33), (-37.17, 26.67), (-36.88, 26.22), (-34.73, 25.62), (-34.52, 25.42),
                             (-34.23, 24.42), (-29.93, 23.33), (-29.68, 23.08), (-29.88, 22.28), (-30.23, 22.17),
                             (-34.48, 23.38), (-35.38, 22.58), (-37.62, 23.12), (-38.17, 22.88), (-38.48, 23.33),
                             (-39.58, 23.62), (-40.17, 23.62), (-40.52, 23.28), (-40.42, 15.42), (-39.98, 14.97),
                             (-37.27, 14.42), (-36.73, 14.03), (-35.62, 9.12), (-35.67, 8.62), (-36.12, 8.17),
                             (-40.42, 5.67), (-40.52, 2.72), (-40.17, 2.03), (-36.77, 1.17), (-18.88, 1.17),
                             (-18.18, 1.58), (-17.62, 2.47), (-17.58, 7.58), (17.58, 7.58), (17.62, 3.67),
                             (35.03, 3.67), (39.33, 4.62), (39.88, 5.03), (40.03, 5.38), (39.97, 7.03),
                             (38.53, 8.42), (38.53, 8.78), (40.03, 15.67), (40.03, 22.58), (33.58, 24.03),
                             (30.92, 23.33), (30.62, 22.88), (30.12, 23.12), (28.17, 22.58), (27.88, 22.58),
                             (27.08, 23.38), (22.67, 22.17), (22.33, 22.33), (22.17, 22.88), (22.22, 23.17),
                             (22.42, 23.33), (26.67, 24.42), (26.92, 25.28), (27.22, 25.67), (29.33, 26.22),
                             (29.62, 26.67), (29.83, 26.67), (30.08, 26.33), (30.53, 26.38), (30.78, 26.58),
                             (33.03, 36.83), (33.03, 43.62), (32.62, 43.88), (26.58, 45.17), (23.92, 44.48),
                             (23.62, 44.02), (23.08, 44.27), (21.17, 43.73), (20.83, 43.73), (20.03, 44.52),
                             (15.67, 43.33), (15.33, 43.42), (15.12, 44.02), (15.38, 44.48), (19.67, 45.58),
                             (19.88, 46.38), (20.33, 46.88), (22.33, 47.38), (22.62, 47.83), (23.12, 47.42),
                             (23.72, 47.73), (25.97, 57.98), (25.97, 64.83), (25.62, 65.03), (19.53, 66.33),
                             (20.92, 73.03), (20.92, 90.83)],
                    relay=(-16.3, 10.15, 72.4, 87.58), relay_w=5.0,
                    lever_cut=[(8.0, 87.58), (10.15, 87.58), (19.0, 85.3), (21.5, 85.2), (21.5, 96.0), (8.0, 96.0)],
                    lever_w=5.0, led=(-25.8, -22.4, 86.3, 88.2), led_w=3.0,
                    # (y of the step wall, z0, z1) and the screw on the step above it (y, z of the step's surface)
                    walls=dict(contacts=[(40.03, 15.67, 22.58), (33.03, 36.83, 43.62), (25.97, 57.98, 64.83)],
                               coil=[(-40.52, 36.83, 43.67), (-33.48, 57.98, 64.83)]),
                    screws=dict(contacts=[(36.8, 23.3), (29.8, 44.5), (22.75, 65.6)],
                                coil=[(-37.3, 44.4), (-30.25, 65.6)]),
                    entry=(3.0, 3.4, 8.0), screw_d=3.8,
                    atp=[(-53.7, 7.5), (-53.1, 16.4), (-50.4, 24.8), (-44.8, 41.4), (-39.2, 58.1), (-38.1, 69.3),
                         (-35.3, 77.6), (-25.3, 91.5), (-23.5, 92.6), (17.0, 92.6), (18.6, 91.5), (28.1, 77.6),
                         (30.9, 69.3), (32.0, 58.1), (37.6, 41.4), (43.1, 24.8), (43.7, 16.4), (43.7, 7.5), (19.2, 7.5),
                         (19.2, 2.6), (-19.2, 2.6), (-19.2, 7.5)]),
    # the HATs from the Pi up: (key, address-jumper rows with a shunt); MCC 128 at address 0, MCC 134 at 1 on top
    # (MCC: the MCC 134 farthest from the Pi). The stack's heights are mcc_hat.stack_heights().
    "pi_node": dict(pn="Raspberry Pi 5 + MCC 128 + MCC 134 on a Winford DINP07-PI01M DIN plate",
                    carrier=(69.6, 85.85, 3.23), board_at=(7.3, -42.9),
                    pi_edge=((2.28, 18.22, 15.3), (21.75, 36.25, 18.2), (39.75, 54.25, 18.0)),
                    hats=(("mcc128", ()), ("mcc134", (0,))), clip=(24.9, 31.25, 95.67)),
    # eletechsup 24DIA16_R on a Phoenix UM 72 carrier (um72.py, fit/um72.py). Phoenix: profile 2906225 86.8 wide, its
    # grooves 71.9 apart at the bottom, lips 68.5 apart, walls' tops 37.5 off the panel on NS 35/7.5, the board groove
    # 3.7 and the second 12.3 below the top, the floor 15.4 below it; side element 2959353 5 thick, 89.6 long, its top
    # 39.0 off the panel, its outline traced off the drawing (fit/um72.py: IoU, deviation); the order key 2959256:
    # profile = board - 3.5, module = profile + 3 per element. The board: eletechsup's 68 x 72 (72 across, in the
    # grooves, drawn 71.6 to fit the 71.9). 2EDGK plug 15.1 x 8.4 (+8.8 tower) at 5.08, screw 5.35 below its top,
    # contact 11.2 from its screw face; 2EDGVC header 8.2 x 12.1, 5.08 n + 1.4 (makers' drawings). The photos show
    # 4 + 8 ways edge to edge on one edge between the side elements, which are 60.5 apart where 12 ways take 60.96
    # (63.8 with the 2EDGVC's end walls): drawn 5.08 n long, centered, the elements notched 0.23 for them; the blocks'
    # places along the edges and the components est. from the photos, +-3.
    "opto16": dict(pn="eletechsup 24DIA16_R, 16-channel NPN opto input, RS485 Modbus RTU, on a Phoenix UM 72 carrier",
                   length=70.5, sefe_t=5.0, sefe_overlap=2.0,
                   # the side element's outline (y, z), traced off 2959353 at 3.48 px/mm (+-0.5)
                   sefe_profile=[(-43.7, 5.7), (-21.0, 5.7), (-21.0, 2.0), (-17.6, 2.0), (-17.6, 7.5), (17.6, 7.5),
                                 (17.6, 5.0), (21.7, 5.0), (40.0, 15.4), (44.8, 20.4), (44.8, 29.8), (37.9, 39.0),
                                 (35.4, 39.0), (35.4, 35.7), (5.2, 35.7), (5.2, 37.6), (-5.0, 37.6), (-5.0, 35.7),
                                 (-35.4, 35.7), (-35.4, 39.0), (-38.0, 39.0), (-44.8, 30.0), (-44.8, 20.4),
                                 (-40.5, 16.8), (-40.5, 10.4), (-43.7, 8.9)],
                   # the profile's half outline (y >= 0, z) off 2906225 at 2.92 px/mm (+-0.5): floor, slotted
                   # underside, the wall with its screw-channel bulge and its top hook
                   profile_half=[(0.0, 15.2), (40.5, 15.2), (40.5, 20.0), (43.4, 21.5), (43.4, 27.0), (37.6, 27.6),
                                 (37.6, 35.4), (39.4, 36.4), (38.6, 37.5), (34.25, 37.5), (34.25, 22.1), (0.0, 22.1)],
                   profile_ztop=37.5, profile_z0=15.2, lip_gap=68.5, groove_w=71.9, grooves=(3.7, 12.3),
                   tslots=(-34.3, -0.6, 32.5), screw_yz=(40.3, 24.0), screw_head=(6.1, 1.2),
                   board=(68.0, 71.6, 1.6), vc_header=(8.2, 12.1), plug=(15.1, 8.4), hdr_y=34.0, hdr_extra=0.0,
                   wire_from_screw_face=11.2, screw_below_top=5.35,
                   # (port, ways, x of the header's start, side): the 4-way (VIN, GND, A+, B-) and an 8-way edge to
                   # edge on the -y edge, the other 8-way at the DIP switch's end of the +y edge
                   blocks=(("power_rs485", 4, 4.77, -1), ("inputs_x00_x07", 8, 25.09, -1),
                           ("inputs_x08_x15", 8, 25.09, 1)),
                   # (x, y, w, l, h, kind) on the board's top, est. from eletechsup's photos (+-3)
                   parts=((13.0, 12.0, 16.0, 16.0, 4.0, "module"), (21.5, 24.0, 5.0, 7.6, 8.5, "header"),
                          (11.0, -6.0, 6.3, 6.3, 11.0, "cap"), (18.0, -14.0, 6.3, 6.3, 11.0, "cap"),
                          (26.0, 0.0, 7.0, 7.0, 4.5, "inductor"), (60.0, 15.0, 9.5, 16.5, 4.8, "dip"),
                          (40.0, 21.0, 26.0, 4.5, 2.2, "optos"), (45.0, -21.0, 38.0, 4.5, 2.2, "optos"),
                          (40.0, 6.0, 10.0, 6.0, 1.6, "ic"), (52.0, -4.0, 10.0, 6.0, 1.6, "ic")),
                   carrier_color="#3d9a4b", term_color="#55c06a"),
    # Weidmüller MICROOPTO MOS 5VTTL/24VDC 0,1A (8937920000): 6.1 wide, 88.1 across the rail, 90.3 above its top
    # (97.8 above the panel), data sheet p. 5 (Maßbild). The stepped profile is traced off that drawing at 6.86 px/mm,
    # its two dimensioned extents agreeing within 0.1 %; (y across the rail from its center, z from the panel)
    "mos_ttl": dict(pn="Weidmüller MICROOPTO MOS 5VTTL/24VDC 0,1A (8937920000)", w=6.1,
                    profile=[(-41.9, 12.3), (45.5, 12.3), (45.5, 53.6), (36.2, 55.1), (39.1, 74.5), (30.3, 76.5),
                             (33.5, 95.5), (33.5, 97.8), (-29.5, 97.8), (-29.5, 95.5), (-26.3, 76.5), (-35.3, 74.5),
                             (-32.5, 55.1), (-41.9, 53.6)],
                    foot=(-42.3, 25.2, 7.5, 12.3), latch=(-42.3, -18.0, 0.5, 7.5),
                    screws=((-37.2, 53.6), (-30.6, 76.5), (-23.8, 97.8), (40.5, 53.6), (33.5, 76.5), (27.0, 97.8))),
    "uln8": dict(pn="ULN2803A relay-interface board, 8 channels, on a DIN carrier", carrier=(72.0, 90.0, 3.0),
                 standoff=6.0, board=(65.0, 80.0), terms=((-30.0, 10, 5.08), (30.0, 10, 5.08)), chips=((0, 0),)),
    "rs485": dict(pn="Waveshare USB TO RS485 (FT232 + SP485EEN) on a printed DIN carrier", carrier=(30.0, 90.0, 3.0),
                  standoff=0.0, dongle=(23.5, 53.0, 14.6), tb=(12.3, 9.1, 11.2), plug=13.0),
    "duct": dict(pn="Panduit G1X2LG6 slotted duct, 1 x 2 in, light gray, with cover", w=32.0, d=53.8, t=2.0, finger=12.4,
                 slot=7.9),
    # ---- computing ----
    "pc": dict(pn="Dell Pro Tower QCT1250 (or OptiPlex Tower 7020: same case), a free full-height PCIe x16 slot", W=154.0,
               D=293.0, H=324.3, slot_z0=91.04, n_slots=4, card_slot=1, mb_x=141.0),   # drawn in dell_tower.py
    "rtc4": dict(pn="SCANLAB RTC4 PCIe board (used, tested)", board=(161.0, 106.65),    # drawn in rtc4.py (CEM r2.0)
                 # read off SCANLAB's data sheet photo solved on the CEM's datums (fit/rtc4_photo.py, 0.55 px RMS):
                 # u from the card's end, v (z) up from its lowest edge, +-1.0 mm. Headers: (label, columns, rows, u of
                 # the center, v of the base's lower edge, color), 2.54 mm pitch; pin counts from the photo, the manual
                 # agreeing where it gives them (EXTENSION 1 40, 2. SCANHEAD 26, LASER EXTENSION 26)
                 headers=(
                     ("EXTENSION 1", 20, 2, 100.26, 99.28, "term_green"), ("MARKING ON THE FLY", 8, 2, 46.32, 99.03, "term_green"),
                     ("2. SCANHEAD", 13, 2, 53.60, 89.15, "term_green"), ("LASER EXTENSION", 13, 2, 141.78, 90.03, "term_green"),
                     ("EXTENSION 2", 10, 2, 144.70, 98.78, "black"), ("J1", 7, 2, 122.74, 65.53, "term_green"),
                     ("J401", 5, 2, 62.62, 58.78, "black"), ("X5", 1, 4, 38.44, 35.60, "black"),
                 ),
                 # chips: (label, u0, u1, v0, v1, height); the corner hidden by the Ethernet board in the photo is bare
                 chips=(
                     ("U600 Cyclone IV E (BGA)", 73.5, 90.8, 49.1, 66.3, 1.9), ("U5 TI DSP (LQFP-144)", 105.9, 128.0, 40.7, 62.3, 1.6),
                     ("U2 (LQFP)", 80.7, 101.6, 14.1, 37.0, 1.6), ("U401", 66.4, 78.2, 9.6, 22.1, 1.4),
                     ("U209", 72.3, 85.6, 86.1, 96.7, 2.65), ("U210", 92.6, 105.5, 86.1, 96.7, 2.65),
                     ("U23", 124.3, 137.7, 72.1, 83.3, 2.65), ("U208", 111.2, 119.8, 89.2, 96.1, 1.75),
                     ("U12a", 32.4, 40.4, 75.4, 87.7, 1.75), ("U12b", 42.0, 50.0, 75.4, 87.7, 1.75),
                     ("U14", 52.0, 63.8, 77.3, 85.9, 1.75), ("U215", 17.9, 30.5, 61.6, 70.3, 1.75),
                     ("U9", 14.9, 26.3, 48.0, 56.0, 1.75), ("U13", 17.6, 30.1, 95.8, 102.6, 1.75),
                 ),
                 caps=((136.7, 31.0, 4.5, 8.0),),          # (u, v, radius, height): the round part by the DSP (est.)
                 holes=((3.7, 97.6), (2.1, 9.5)),   # the two holes by the card's end (photo, +-1)
                 # the D-subs' center heights on the bracket, from the jackscrew axes in the photo (+-1.0)
                 connectors={"scan_head": ("B", 64.45), "laser": ("E", 20.00)}),
}

SOURCES = {}
