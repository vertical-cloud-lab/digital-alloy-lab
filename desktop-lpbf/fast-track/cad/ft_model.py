"""Parametric CadQuery model of the fast-track machines (FT-0, FT-1, FT-1V) and the states between them (#260).

One model, five states, in the order the parts arrive (``STATES``):

  S1     optics bench: laser, scan head, lens and RTC4 (or RTC5) on the T-slot frame, guide laser onto a target
  S2     the stainless box closed round the beam: window, beam tube, interlocks; full power into a water-cooled dump
  FT-0   single-track bench: heated plate on a fixed rod in the well block, gas, O2 analyzer; layers spread by hand
  FT-1   purge-box LPBF (FT-1T3): three sub-size E8 bar blanks on a 112 x 51 plate in a heated well block, the rod
         on a Zaber X-VSR20A under the box, a Zaber X-LSM150B moving a hopper-blade; the Ø40 plate and a Ø25
         sleeve swap in by hand (bed='d40', 'd25')
  FT-1V  the Ø40 cassette, rod drive and optics moved onto an Ideal Vacuum 12 in cube with a pump-purge kit; the
         cube (289.6 mm inside) can't take the X-LSM150B, so FT-1V keeps an X-LSM100B on its own 245 mm deck

Run:  python desktop-lpbf/fast-track/cad/ft_model.py            # builds every state, writes out/ft-*.step
      xvfb-run -a python desktop-lpbf/fast-track/cad/ft_render.py   # renders (img/)
      python desktop-lpbf/fast-track/cad/ft_checks.py               # interference, beam, travel, fit, gas, sight lines

Frame: mm. Origin at the centre of the substrate's top face at the start of a build (the powder plane) in the box
states. +X is the recoat direction, +Y points to the back, +Z up. The bench stays put; in FT-1V the cassette and
the optics sit DZ_CUBE higher, because the cube's floor plate is thicker than the box's sheet floor.

Round 2 (2026-11-27): the bought parts that decide fit are drawn in ft_vendor.py from the makers' STEP files (Zaber
X-VSR20A, X-LSM100B; Thorlabs MTS50/M-Z8) or drawings (SCANLAB hurrySCAN 20/30 housing, LINOS 4401-288-000-20,
Saginaw SCE-16EL1208SSLP). The rest are envelopes from published dimensions or estimates, marked in ``P``. Nothing
here is copied from a vendor CAD file. Every part carries its parts.csv line (L1, M2, E1, ...), an MK number for a part
we make (``MADE``), or a MON number for the monitoring parts (``MON``).

build(state, pz, hx, lid_open=False, piston="zaber", monitoring=True, bed=None): ``piston="thorlabs"`` draws the PCard
route's MTS50/M-Z8 standing on end in place of the X-VSR20A; ``monitoring=False`` leaves out the MON parts;
``lid_open=True`` (box states) takes the beam tube's centre section off and opens the door by P['door_open_deg'];
``bed`` picks FT-1's plate ("t3", the default; "d40" or "d25" for the hand swaps; FT-0 and FT-1V are always "d40").

FT-1T3 (2026-12-09, PR 294 from PR 339's tensile-bars.md §5.3, §5.4 and §10): FT-1's bed is the 112 x 51 T3 plate
(``T3``), the X-LSM150B (``RC150``) carries a 57 mm hopper, the box's window stack takes Edmund #29-606 (Ø100 x 5
fused silica, ``P["win_t3"]``) and the deck grows to 306 mm on the box's panel studs. The Ø25 sleeve is ``D25``.
"""
from __future__ import annotations

import math
import pathlib
import sys
from dataclasses import dataclass

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "cad"))
sys.path.insert(0, str(HERE))
from lpbf_model import box, comp, cyl, kf_stub, polyline_pipe, rbox, tslot, tube  # noqa: E402


def tslot45(p0, axis, L):
    """80/20 45-4545, length L along axis (#350: vendor/enclosure-frame/ef_tslot.py, from 80/20's drawing)."""
    return EFT.profile(45, p0, axis, L)


def tslot30(p0, axis, L):
    """80/20 30-3030, length L along axis (#350: vendor/enclosure-frame/ef_tslot.py, from 80/20's drawing)."""
    return EFT.profile(30, p0, axis, L)
import ft_vendor as VEN  # noqa: E402
sys.path.insert(0, str(HERE / "vendor" / "laser-optics"))
import lo_parts as LO  # noqa: E402  (#348: the laser source and beam path, reconstructed; FIDELITY.md)
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "vendor" / "motion-powder"))
import mp_model as MP  # noqa: E402  (#349: the stages, piston and bed, and recoater as real parts)

sys.path.insert(0, str(HERE / "vendor" / "enclosure-frame"))   # #350: the enclosure, frame and gantry as drawn
import ef_parts as EFP  # noqa: E402
import ef_saginaw as EFS  # noqa: E402
import ef_tslot as EFT  # noqa: E402
import ef_fixture as FIX  # noqa: E402  (#409: the bench, foot plates, hold-downs, chocks and anchors)
sys.path.insert(0, str(HERE / "vendor" / "gas-vacuum"))
import gv_model as GV  # noqa: E402  (#351: the gas, vacuum and O2 parts, placed by their ports)
sys.path.insert(0, str(HERE / "vendor" / "monitoring"))
import mon_parts as MOP  # noqa: E402  (issue 353 as MOP: #349 has MP: the monitoring parts drawn to the makers' numbers)

V = cq.Vector
IN = 25.4

# --------------------------------------------------------------------------------------------------
# Parameters. Sources: vendor STEP/drawing (measured 2026-11-27, see ft_vendor.SOURCES), datasheet, study
# (fast_track.py / README), or "est." (estimate).
# --------------------------------------------------------------------------------------------------
P = dict(
    # --- the well and the plate (study; plate redrawn here, see MADE MK-04) ---
    deck_t=10.0,                 # 6061 deck plate (study)
    so_l=12.7, so_d=6.35,        # Macor standoffs under the well block (study: McMaster 8489K75 class)
    so_xy=33.0,                  # standoff positions (+-33, +-33), clear of the overflow cup
    well=(80.0, 80.0, 40.0),     # 6061 well block (study)
    bore=40.00, plate_d=39.80,   # 0.1 mm radial clearance, same alloy at the same temperature (study)
    sub_t=6.0,                   # substrate disc (study)
    hp_t=24.0,                   # heater plate: 21 mm heater holes from below + a 3 mm web (was 28 for 1 in. heaters)
    heater_d=6.0, heater_l=20.0, heater_hole=(6.1, 21.0),   # 3D-printer cartridges, Ø6 x 20, 24 V 50 W (LulzBot KT-CP0013 class)
    blk_heaters=((-30.0, -15.0, 15.0, 30.0)),               # 4 in the well block from its -x face, at these y (this model)
    heater_r=11.5,               # plate heater pitch radius: clear of the rod socket and of the rope groove
    spreader=(48.0, 12.0, 30.0), # FT-0 spreader bar (width in y, thickness, height): fits the 54 mm between nozzle and collector
    spreader_x=26.0,             # its parked position (x of its -x face): right of the plate, so MON2's light from -x is clear
    rod_od=12.7, rod_wall=0.89,  # 1/2 in. thin-wall 304 tube: rod, thermal break and wire duct (this model)
    socket=8.0,                  # rod socket depth in the heater plate
    lead_groove=(7.0, 3.5),      # lead grooves in the plate's underside, heater/TC hole -> socket (width, depth); #364:
                                 # was 3.0 x 2.5: a KT-CP0013's two leads, Ø3.08 sleeves over their first 41 mm (child 8's
                                 # photo fit), lie side by side in it (2 x 3.08 + 0.84 wide, 3.08 + 0.42 deep)
    plug_l=15.0,                 # potted plug (vacuum epoxy) in the rod's lower end (this model)
    rope=3.0,                    # fiberglass rope wiper groove (study), square
    pz_top=5.0, pz_bot=-15.0,    # plate travel: +5 lifted for removal, -15 at the end of a 15 mm build (20 mm)
    # --- recoater: Zaber X-LSM100B-E03 (STEP of the X-LSM100A-E03: 239.2 x 45 x 21.0; 101.6 mm travel, datasheet) ---
    rc_stage="X-LSM100B-E03", rc_travel=101.6, rc_x0=5.0, rc_y=82.0, rc_w=45.0, rc_h=21.0,
    hopper=(20.0, 46.0, 35.0),   # 20 x 46 mm hopper, ~30 cm3 (this model; the study's was ~30 cm3 too)
    hopper_v=6.0, hopper_slit=1.5, hopper_lip_z=1.0,   # #413: the Ø40's V re-cut to the T3's outlet: a 1.5 mm slit
                                 # (between the lips' inner corners) with the lips' lowest corners 1.0 above the powder
                                 # plane; the wall's flat still ends at the lip's bend, z 6 (fab/parts.py lip_fold()).
                                 # As drawn until #413: a 3.0 mm slot at z 2, which kept flowing after the vibrator
                                 # stopped (#355's DEM: ~6 g a stroke); issue 388's DEM re-cut it
    cord_d=3.0,                  # silicone cord blade (study, after Heriot-Watt)
    hx_default=37.5,             # hopper parked at the right while lasing (the right park is +35.5, ft_checks)
    # --- gas on the well block top (study: 45 x 4 mm slot at 2.5 m/s) ---
    nozzle_slot=(45.0, 4.0), ovf_x=(22.0, 29.0), ovf_y=22.0,
    # --- deck cassette: 245 mm; it lies in the cube's bottom pocket, as big as the face opening, so the opening must be
    #     >= 245 mm + clearance with sharp corners, 245 + 0.586 r with corner radius r (ft_cassette.py; not published) ---
    deck=(245.0, 245.0), deck_c=(-28.0, 45.0),
    # --- the box: Saginaw SCE-16EL1208SSLP, 16 x 12 x 8 in. outside, 0.075 in. 304 (drawing; see ft_vendor.SAG) ---
    box_out=(16 * IN, 12 * IN, 8 * IN), box_t=0.075 * IN,
    # --- the cube: Ideal Vacuum 12 in. (#350, measured on its STEP files: a plate is a 7.62 flange + a 7.62 boss,
    #     grips 7.62 proud of the flange outside; the face opening 256.54 R11.43). cube_plate_t: flange + boss ---
    cube_frame=12 * IN, cube_plate=301.75, cube_plate_t=15.24, cube_boss=7.62, cube_open=256.54,
    cube_mills={"left": [(-92.0, -28.0, 63.0, 127.0)]},   # our machining: grips milled flat under a KF-25 U-clamp
    # --- the piston stage: Zaber X-VSR20A-E01 (STEP: 88 x 101 x 73 retracted, 64 x 64 platform; 20 mm travel) ---
    vs_h=73.0, vs_travel=20.0, vs_foot=(88.0, 101.0), vs_plat=(64.0, 64.0, 7.0),
    blk_h=40.0, rod_end_z=18.0, gap_top=3.0,   # rod-end block (MK-15): height, rod end above its base, gap to the gland
    gland_t=12.0,
    gland_screw=12.5,            # M5 gland screws at (+-12.5, +-12.5): inside the gland's face O-ring, so the box floor has no
                                 # open screw holes outside the seal (fab worker); in the box they go into M5 taps in the deck
    # --- optics: LINOS 4401-288-000-20 (datasheet: WD 296.2, FFL 344.8, Ø118/119.8); hurrySCAN (20/30 drawing) ---
    lens_wd=299.5, lens_ffl=348.1, lens_d=119.8, lens_l=48.6, efl=254.4,   # datasheet WD 296.2 / FFL 344.8 + 3.27 mm
                                 # focus shift from the window (9.53) and cover slide (1.0) in the beam (process worker)
    head=(206.9, 140.0, 180.0), head_obj_x=57.15, head_side=(79.88, 60.12), head_disp=29.88, head_in_z=30.0,
                                 # #363: SCANLAB's own hurrySCAN 25 drawings (2002, 2003), read off their vector paths
                                 # (lo_parts.py HS25; were 57.3, (84.9, 55.1) and 43.5 est.)
    pivot=394.3,                 # chief-ray pivot (the entrance pupil) above the focus: midway between the drawn mirrors,
                                 # the Y mirror 34.6 above flange A (18.6 before the lens's first surface, 360.8 above the
                                 # focus) and the X mirror 29.88 beyond it (#364: process/optics_v2.v2_pupil; was 392.9,
                                 # the lens nose top + the mean of its recommended mirror distances, est.; the process
                                 # worker's range is 296-424 mm above the focus)
    laser_at=(-613.7, -130.0),    # #348: the 6U chassis' center x and its front panel's face y (it faces -y); its
                                  # handles 15 mm behind FT-1V's pump, which keeps its place in front of it
    fiber_R=145.0, fiber_lead=150.0,   # #348: the process fiber's bend radius (IPG: >= 100 unstressed) and straight lead
    fiber_coil=(150.0, 10.0),          # #348: the spare coil hung on the riser (unused since #363's integration: the
                                       # spare is on the support mast's reel, lo_parts.FSUP, at R 172.4)
    laser="L1",                  # #348: "L1" the YLR-400-SM-EOS, "L1b" the backup YLR-200-SM-EOS (same 6U chassis)
    axis_off=(0.0, -30.0),       # lens axis 30 mm in front of the plate centre: no specular return into the fiber core
                                 # (process worker, 2026-11-27); the head, lens, input stack and collar follow it
    win_c={"box": (0.0, -11.0), "cube": (0.0, -21.0)},   # window stack centres: where the scanned cone crosses them
    tube_c={"box": (0.0, -17.0), "cube": (0.0, -24.0)},  # beam-tube centre section (Ø54 bore) centres
    tube_spigot=(26.5, 3.0),     # outer radius and height of the locating spigots inside the section's ends (this model)
    tube_split={"box": "x", "cube": "y"},   # the half-shells slide off along this axis (the split plane is normal to it)
    cs_id=44.0,                  # cover-slide holder opening (was 40): needs Ø41.6 (box), Ø43.4 (cube)
    cs_z=130.0, cs_c=(0.0, -11.0),  # cover slide's lower face above the bed, and its centre, in the box and the cube
    cs_drop_c=(0.0, -16.0),      # FT-1V drop tube axis: between the window (y -21) and the slide holder (y -11)
    window_d=50.8, window_t=9.53, beam_d=5.0, field_d=40.0,
    # --- frame: 30 mm T-slot (McMaster 5537T101 class, study) ---
    bench_z=-272.6,               # bench top: leaves a 10 mm riser under the X-VSR20A
    rail_dy=5.25 * IN,            # support rails at the box's mounting holes (10.50 in. apart)
    gantry="four_post_braced_front_g3",  # structural FEA (analysis/out/fea/struct.md 4c): four 45 mm posts, a front
                                  # cross-beam, a diagonal per side, knee braces at the back ("four_post": 43.1 Hz as drawn,
                                  # FEA addendum) and at the front, MK-09 with a top flange on both beams and gussets under
                                  # the head (g2), and a 10 mm plate on the head's far (+x) face from both beams (g3):
                                  # 62.0 / 100.6 / 179.4 Hz, the only variant over the 60 Hz minimum (default since round 3);
                                  # "four_post_braced_front" 50.0 Hz, "four_post" 43.1 Hz, "two_post" = round 1's frame (13 Hz);
                                  # round 3, not the default: "four_post_braced_front_g4" = g3 + both portals braced, 72.8 Hz
                                  # with bolted joints and stiffened brace ends (ft_joints.py "portals_braced");
                                  # "four_post_braced_front_g4b" = g3 + the lower front and the back diagonal, 70.7 Hz
                                  # ("front_lower_back"): no upper front diagonal across the opened door's front gap
    portal_diag={                 # the added portal diagonals: portal, z on the left post's axis, z on the right post's
                                  # axis (world mm, FT-1 frame), as the FEA's VARIANTS (analysis/fea/ft_joints.py, round 3)
        "four_post_braced_front_g4": (("front", 160.0, 285.0), ("front", -240.0, 140.0), ("back", 185.0, 275.0)),
        "four_post_braced_front_g4b": (("front", -240.0, 140.0), ("back", 185.0, 255.0)),   # the back one's right end
        # decision 18 (Sterling, Dec 31; drawn Jan 1): g4b's two diagonals on 80/20 14014 pivots at both ends, cut square
        # and tapped M8 in 117 EB like the side diagonals (shop/braces/README.md). As drawn, the front one meets the lid
        # switch on the box's front wall and the back one stops the Wiegmann's lid at 22 to 23 degrees. g5m: g5 with the
        # front one mirrored (high on the left post, clear of the lid switch): decision 18 on the Jan 4 list. g5b: the
        # front one only, with both back knees 80/20 30-2570 (the left one then touches MK-09); g5c: the front one
        # mirrored, the back right knee a 30-2570, the back left one as drawn (stiffer, and the lid swings free)
        "four_post_braced_front_g5": (("front", -240.0, 140.0), ("back", 185.0, 255.0)),
        "four_post_braced_front_g5m": (("front", 140.0, -240.0), ("back", 185.0, 255.0)),
        "four_post_braced_front_g5b": (("front", -240.0, 140.0),),
        "four_post_braced_front_g5c": (("front", 140.0, -240.0),),
    },                            # 20 mm lower than the FEA's (275): it grazed the back right knee brace (joints worker)
    knee_back_support={           # the back knees that are 80/20 45 degree supports, (left, right): the long edge (mm);
        "four_post_braced_front_g5b": (320.0, 320.0),       # None: the 120 mm pivoted knee as drawn. 320 = 30-2570
        "four_post_braced_front_g5c": (None, 320.0),
    },
    post=45.0, front_post_gap=25.0, knee=120.0,   # post size; front posts this far in front of the front rail; knee brace
    knee_front=80.0,              # front knee braces ("four_post_braced_front"): clear of the collimator
    head_flange=83.0, head_gussets_y=(-10.0, 40.0, 90.0),   # MK-09's top flange depth (-x) on both beams, gusset positions
                                 # (#364: was 60; 83 puts the POWER IN slot's bridge 30.6 mm past the +-15 V plug)
    head_gusset_w=55.0,          # #364: the gussets' top edge (-x), held at the old flange depth less 5 when the flange grew
    head_gussets_y_g2=(-100.6, -15.0, 22.0),     # "four_post_braced_front_g2": under the head, down to the plate's bottom
    head_gusset_stop=2.0,        # #364: the gussets over the input stack (y -100.6, -15) stop this far above its input
                                 # plate (the stack is the bought unit's, fitted to its photos); the one at y 22 runs full
    diag_top_drop=(70.0, 0.0),   # #364: the left side diagonal's top pivot this far below the front post's top -30 (it
                                 # crossed MON4's fold cube); (left, right)
                                                  # (#348: the third moved from 15 to 22, off the POWER IN plug)
                                                  # (#348: were -100.6, -15, 15; the real input stack's plate takes
                                                  # -118..-60 and the sockets' plugs -3..14, so two moved: #350 FEA)
    # --- monitoring (MON parts; positions chosen here, checked in ft_checks) ---
    cam_xy=(-70.0, -55.0),        # layer camera port, front-left of the window stack (upstream of the plume): box door
    cam_xy_cube=(-100.0, -50.0),  # on the cube's top plate: further out, so its sight lines pass outside the drop tube
    cam_f=(16.0, 25.0),           # C-mount lens focal length in the box, in the cube
    light_el=(15.0, 30.0),        # raking lights: from -x at 15 deg, from -y at 30 deg (over the nozzle)
    door_open_deg=21.0,           # box door opened this far for build(lid_open=True), the bed swap, the renders and the
                                  # robot study: #350's free angle with the camera on it (21 on the hinges' real L-pins,
                                  # ef_checks.py, against the old mirror-block envelope; 24 about the estimated axis)
    door_free_deg=25.0,           # #493: its free swing on the merged model, camera on or off (ft_checks door_swing,
                                  # 2026-12-17); at 26 the door's camera port meets the beam-tube lens collar (MK-10)
)
P["bed_floor"] = P["deck_t"] + P["so_l"] + P["well"][2]        # 62.7: powder plane above the enclosure floor
P["box_in"] = (P["box_out"][0] - 2 * P["box_t"], P["box_out"][1] - 2 * P["box_t"], VEN.SAG["usable"])
P["dz_cube"] = P["cube_plate_t"] - P["box_t"]                    # 13.3 (#350; 21.0 before): the cube's floor is this much thicker
P["cube_in"] = P["cube_frame"] - 2 * P["cube_boss"]              # 289.6 plate to plate inside
P["lens_l"] = P["lens_ffl"] - P["lens_wd"]                       # 48.6 below the head's bottom face
P["box_t_old"] = 1.9

# --------------------------------------------------------------------------------------------------
# FT-1T3 (2026-12-09): three sub-size ASTM E8 flat bars a build on FT-1, laid out as PR 339's tensile-bars.md §10 gives
# it, with Sterling's decisions (§5.3): the X-LSM150B in FT-1's first order, the Ø40 kept as a hand swap, a new Ø25
# sleeve. World frame as above (the Ø40's centre at the origin); "plate-local" means about the T3 plate's centre T3["c"].
# FT-1's bed is T3 by default (build(..., bed="t3")); bed="d40" is the Ø40 swapped in by hand, bed="d25" the Ø25 sleeve
# in the Ø40 well. FT-0 and FT-1V keep the Ø40 (FT-1V's 12 in. cube can't take the 290 mm X-LSM150B: PR 339 §5.4).
# --------------------------------------------------------------------------------------------------
T3 = dict(
    plate=(112.0, 51.0), plate_r=4.9,        # 6061 from 2-1/4 in. bar; R4.9 corners in the bore's R5 (0.1 mm a side)
    c=(0.0, 8.5),                            # 38.5 mm behind the lens axis (y -30): the blanks keep 16 mm off it (R3.1)
    bore=(112.2, 51.2), bore_r=5.0,          # through the block, by wire EDM (PR 339 §10.2)
    well=(136.0, 91.0, 40.0),                # 6061, centred on the plate; 136 long (was 132: fab found the collector's
                                             # end screws 0.95 mm from the block's ends)
    sub_t=6.0, hp_t=24.0,                    # substrate on a heater platen: the Ø40's 30 mm stack, so the same rod
    blanks=((-52.0, 52.0, -22.5, -9.5), (-52.0, 52.0, -6.5, 6.5), (-52.0, 52.0, 9.5, 22.5)),   # 104 x 13, plate-local
    blank_h=11.0,                            # an 8 mm blank on a 3 mm base for the cut-off (PR 339 §1.3)
    socket=(0.0, -8.5),                      # the rod stays on the Ø40's centre: 8.5 mm in front of the plate's centre
    hp_heaters=((-36.0, -12.0), (36.0, -12.0), (-36.0, 13.0), (36.0, 13.0)),   # 4 x Ø6 x 20, 50 W, from below
    hp_tc=(0.0, 13.0),                       # platen thermocouple hole, from below
    sub_screws=((-50.0, -19.0), (50.0, -19.0), (-50.0, 19.0), (50.0, 19.0)),   # 4 x M3 from below (no room on top)
    dowels=((-50.0, 0.0), (50.0, 0.0)),      # Ø4 dowels in the platen, 3 mm into the substrate
    blk_heaters=((-1, -35.55), (1, -35.55), (-1, 35.55), (1, 35.55)),   # 4 x Ø6 x 20 along x from the -x/+x faces in
                                             # the front and back walls (plate-local y), at z -20: the walls are 19.9 thick
    so=((-48.0, -40.0), (48.0, -40.0), (-48.0, 40.0), (48.0, 40.0)),   # Macor standoffs, plate-local
    ovf_x=(58.0, 63.0), ovf_y=28.5,          # overflow slot 2 mm past the plate's end, 5 wide: 5 mm of block beyond it
    slot=(120.0, 4.0), gap=7.0,              # slot nozzle 120 x 4, its exit 7 mm in front of the plate (PR 339 §10.2)
    noz_x=67.5, noz_h=14.0,                  # nozzle body |x| <= 67.5 (65 as first drawn: fab's M2 screws were 1.3 mm
                                             # from the slot's ends), 14 tall (MK-27: a 6061 body on a 2 mm PEEK base)
    noz_chan=13.0, noz_web=2.0, noz_plen=15.0,  # slot channel 13 long; a 2 mm distributor web; plenum section 15 deep
    noz_plen_sq=10.0, noz_holes=(30, 4.0, 1.5),  # plenum: a 10 x 10 channel along x, milled from below (z 2-12, the
                                             # base plate its floor; fab MK-27), fed at its center from the front;
                                             # 30 distributor holes Ø1.5 at 4 mm pitch, plenum to channel, at the slot's z
    noz_feed=(8.0, 6.6),                     # the feed bore: its axis at z 8 on the 14 x 8 boss, Ø6.6 (the fab's drill)
    noz_pin=4.0,                             # MK-27f: a Ø4 dowel pin standing in the plenum on the feed's axis, pressed
                                             # from the body's top onto the base plate: splits the feed's jet +-x (CFD
                                             # ft1t3.md §5)
    noz_strip=(4.0, 3.0),                    # MK-27e: a porous strip filling the slot channel's section 4 mm after the
    noz_strip_mesh=(3, 100.0, 0.114),        # web, 3 deep: three 100 x 100 mesh 304 screens, 0.114 mm (0.0045 in.)
                                             # wire, about 300 Pa at the channel's 3 m/s (Armour & Cannon 1968)
    noz_strip_seat=0.5,                      # fab MK-27e: the screens, with two 12 mesh spacers between them, make a
                                             # pack 5 tall whose edges sit 0.5 deep in 3.1 wide grooves in the body's
                                             # roof and the base plate's top, so nothing bypasses it
    col=(125.0, 6.0), col_x=67.5, col_h=15.0,   # collector opening 125 x 6 (z 2-8), body |x| <= 67.5, 15 tall, its face
    col_chan=7.0, col_web=1.5, col_man=(9.5, 12.0),   # 7 mm behind the plate; a 7 mm channel, a 1.5 mm baffle, and a rear
    col_holes=(25, 5.0, 3.0),                # manifold 9.5 deep x 12 tall; baffle: 25 holes Ø3 at 5 mm pitch at z 5
    col_port=(4.75, 8.0, 6.0),               # an end port at each end of the manifold: Ø9.5 bore, a boss 6 long (a tab)
    col_port_z=8.5,                          # the ports' axis (fab: 1.7 mm of wall over the split at z 2 and under the top)
    base_t=2.0,                              # MK-27's bodies sit on 2 mm PEEK base plates: the floor of the slot channel,
                                             # the plenum and the manifold, and the insulating spacer the thermal FE asks
                                             # for (analysis/out/fea/thermal_t3.md: 165 -> ~106 W held with 3 mm)
    hose_run_y=70.0,                         # both 1/2 in. exhaust branches meet at a tee behind the collector, at y 70
    tee_x=88.0,                              # the tee, right of the collector's boss; the 3/4 in. main runs to the wall
    hopper=(30.0, 57.0, 95.0), hopper_v=30.0,   # 30 (x) x 57 (y), top 95 above the bed, a 64 deg V below z 30: ~125 cm3,
                                             # the 164 g smallest load (~122 cm3, PR 339 §10.2) without a refill
    park=(-64.0, 76.5),                      # hopper centre: outlet 8 mm left of the plate; blade 1.5 mm into the slot
    feed_od=9.525, exh_od=12.7, exh_main_od=19.05,   # 3/8 in. feed; 1/2 in. branches; 3/4 in. main exhaust (86 L/min):
                                             # thin-wall (1/2 x 0.035, 3/4 x 0.049 in.), a 1 in. bore outside and a
                                             # HEPA housing with 3/4 NPT ports keep the box at +14.9 mbar lasing with
                                             # the CB75 (as first drawn +19.6: no room for the relief under the door's
                                             # +22; fast_track.py gas_line())
    lpm=86.0,                                # argon while lasing: 1.2 x FT-1's 0.6 L/min per mm of slot (PR 339 §6.2)
)
D25 = dict(plate_d=24.8, sleeve=(39.8, 25.0, 40.0), flange=(60.0, 4.0),   # Ø25 sleeve in the Ø40 well: a bottom flange
           flange_flat=19.75, flange_screws_r=26.0,   # under the block (a flat at x 19.75 clears the Ø40's overflow cup),
           screws_r=9.6,                     # 3 x M3 at r 26 (90/180/270 deg) into it; the Ø24.8 substrate's 2 M2 at
                                             # r 9.6 (fab: at r 21.5 an M3 broke into the Ø40 bore, at 10.4 the disc's edge)
           insert_w=30.0)                    # the Ø40 hopper's outlet cut to 30 mm by an insert (PR 339 §10.6)
RC150 = dict(stage="X-LSM150B-E03", travel=152.4, x0=6.25, y=106.0)   # FT-1's recoat stage, mid-travel at x 6.25; 24 mm
                                             # behind the X-LSM100B's y 82: the exhaust tee and hoses pass behind the
                                             # collector, 4 mm clear of the carriage bracket's upright
P["deck_box"] = (-181.0, 125.0)              # the box deck (S1..FT-1) along x: 306 mm, so it carries the whole X-LSM150B
                                             # and reaches the box's four panel studs (nuts in counterbores: no MK-23 clamps;
                                             # 298 as first drawn: fab found the studs' Ø16 counterbores broke out)
P["win_t3"] = dict(c=(0.0, -6.5), cs_c=(0.0, -3.0), tube_c=(0.0, -10.0),     # box: the stack for the T3 plate (S2 on)
                   window=(100.0, 5.0), ca=90.0,      # Edmund #29-606: Ø100 x 5 Corning 7980, NIR II coat, 90 mm clear
                   ring_or=60.0, ring_ir=45.0, door_bore_r=47.0,   # ring Ø120: clear of the door's latch at the front
                   cs_id=92.0, cs_or=60.0, slide=(101.6, 1.0),   # holder Ø92 at y -3: 2.9 mm a side at the worst pivot
                                                                 # (Ø88 at y -4.5 had 0.26; process/out/ft1t3-optics.md
                                                                 # §2); Ø4 in. x 1.0 slide, uncoated, as bought (parts.csv
                                                                 # L8b: Esco P140040); drawn 1.1 thick until #348
                   tube_ir=44.0, tube_or=47.5, spigot=(43.5, 3.0))   # beam tube Ø88 bore at y -10 (was -13: its Ø84
                                                                 # lower spigot clipped the beam by 0.05 mm); spigots
                                                                 # stay inside the bore, so the half-shells still slide
                                                                 # out sideways
P["win_t3"]["spigot_lo"] = (45.5, 3.0)       # box: the flange's spigot Ø91 x Ø88 (1.5 wall) about the tube's center,
P["win_t3"]["tube_cb"] = (46.0, 3.5)         # in a Ø92 x 3.5 counterbore in the half-shells' lower ends; the flange is
P["win_t3"]["flange_ir"] = 44.0              # bored Ø88 about the tube's center too, so the bore is Ø88 from the window
                                             # up. As first drawn (flange Ø90 about the window, spigot Ø87 x Ø84) the
                                             # spigot hung over the bore over 227 deg and the bore ran 1.0 mm past the
                                             # tube's outside at +y, a light path out of the beam enclosure (fab, 2026-12-
                                             # 09); and the spigot's foot had +1.0 mm to the beam (2w, pivot 439): now
                                             # +2.1 at the flange's lower face
P["win_t3"]["collar_ir"] = 40.0              # box: the lens collar's floor ring and upper spigot bored Ø80 about the
                                             # tube's center (fab: Ø88 reached past the lens bore; the beam needs r 27 there)
P["win_t3"]["screws"] = (55.0, 8, (1.6, 3.0, 1.5), "M3")   # box: 8 x M3 flat heads at r 55 (fab: an M4's countersink
                                             # broke the Ø120 rim); (r, n, countersink cone r0, r1, h, size)
P["lead_x"] = -95.0      # box states: the well block's heater and TC leads run along x -95 to their M20 gland in
                         # the back wall (ft_electrical's HUMMEL HSK-K, 6-13 mm, which replaces the "IP68 cable
                         # glands M16" drawn below), outside the X-LSM150B carriage bracket's sweep (hx +/- 20 over its
                         # whole travel, -70 to 82.5, so homing at either end clears them); the cube keeps x -85
P["cam_xy_t3"] = (-95.0, -50.0)              # box camera port: out past the Ø120 window ring (22.5 mm clear)
N_FS = 1.4496                                # fused silica at 1070 nm
P["focus_shift_box"] = (P["win_t3"]["window"][1] + P["win_t3"]["slide"][1]) * (1 - 1 / N_FS)   # 1.86 mm (5 + 1.0 mm)
P["glass_head_box"] = 6.1    # the box's head height was set for 5 + 1.1 mm of glass (1.89 mm of shift), and the
                             # gantry's and the beam tube's pieces (fab/) are cut to it. With the 1.0 mm slides bought
                             # (#348) the focus sits 0.03 mm (0.01 z_R) above the powder plane; commissioning's focus
                             # ladder, which steps the plate height, takes it up
P["lens_wd_box"] = 296.2 + P["glass_head_box"] * (1 - 1 / N_FS)    # 298.09: the box's thinner window (the cube keeps
                                                                    # 299.5: 9.53 + 1.0)
P["lens_ffl_box"] = 344.8 + P["glass_head_box"] * (1 - 1 / N_FS)   # 346.69
P["beam_clip_w"] = 2.0       # apertures count the converging beam to twice its 1/e2 radius, as the optics check does
                             # (process/out/ft1t3-optics.md); round 3 counted it to w + 0.1 mm
P["cam_f_t3"] = 8.0                          # FT-1's lens for the 112 x 51 plate (16 mm for FT-0's Ø40)
P["exh_port"] = (70.0, 7.5, 13.75)           # box right wall: the 3/4 in. exhaust bulkhead at y 70, z 7.5 (S2 on)
DUMP_GLAND_Y = (0.0, 115.0)   # #363 (#357's note): S2's dump supply and return leave the box's right wall here,
                              # 19 mm above the deck, in M25 glands (E8); blanked from FT-0 on
BEDS = ("t3", "d40", "d25")


def bed_of(state, bed=None):
    """The bed a state carries: FT-1 the T3 plate unless told otherwise ('d40': the Ø40 block swapped in by hand with
    its own nozzle, collector and hopper; 'd25': the Ø25 sleeve in the Ø40 well); FT-0 and FT-1V the Ø40."""
    if state == "FT-1":
        b = bed or "t3"
        assert b in BEDS, b
        return b
    return "d40"


def rc_of(state):
    """The recoat stage for a state: FT-1 the X-LSM150B (RC150); FT-1V keeps the X-LSM100B in the 245 mm cassette."""
    if state == "FT-1V":
        return dict(stage=P["rc_stage"], travel=P["rc_travel"], x0=P["rc_x0"], y=P["rc_y"])
    return dict(RC150)


def t3_gas():
    """FT-1T3's slot nozzle and exhaust collector (MK-27): world x and y, z above the powder plane. The one source for
    the CAD (build) and the CFD (analysis/cfd/geom.py)."""
    cx, cy = T3["c"]
    pw = T3["plate"][1]
    sw, sh = T3["slot"]
    y_exit = cy - pw / 2 - T3["gap"]                                   # -24.0
    y_face = cy + pw / 2 + T3["gap"]                                   # 41.0
    y_web1 = y_exit - T3["noz_chan"]                                   # channel's back = distributor web's front
    y_web0 = y_web1 - T3["noz_web"]
    pq = T3["noz_plen_sq"]
    pr = pq / 2
    y_n0 = y_exit - T3["noz_chan"] - T3["noz_plen"]                    # nozzle body's front face (-52)
    y_pl = y_web0 - 0.5 - pr                                           # plenum's center: 0.5 mm of web behind it
    z_slot = (2.0, 2.0 + sh)
    z_pl = T3["base_t"] + pr                                           # plenum's center z: its floor the base plate
    n_h, pitch_h, d_h = T3["noz_holes"]
    fz, fd_ = T3["noz_feed"]
    g_st, t_st = T3["noz_strip"]
    noz = dict(x=(-T3["noz_x"], T3["noz_x"]), y=(y_n0, y_exit), z=(0.0, T3["noz_h"]),
               slot=dict(x=(-sw / 2, sw / 2), y=(y_web1, y_exit), z=z_slot),
               web=(y_web0, y_web1),
               plenum=dict(x=(-sw / 2 - 1.0, sw / 2 + 1.0), y=y_pl, z=z_pl, r=pr, w=pq, h=pq, square=True),  # pq x pq
               holes=dict(x=[(-(n_h - 1) / 2 + k) * pitch_h for k in range(n_h)], r=d_h / 2,
                          y=(y_pl, y_web1 + 0.5), z=sum(z_slot) / 2),
               feed=dict(x=0.0, y=(y_n0, y_pl), z=fz, r=fd_ / 2),
               pin=dict(x=0.0, y=y_pl, z=(T3["base_t"], T3["noz_h"]), r=T3["noz_pin"] / 2),   # MK-27f
               strip=dict(x=(-sw / 2, sw / 2), y=(y_web1 + g_st, y_web1 + g_st + t_st),         # MK-27e, in its
                          z=(z_slot[0] - T3["noz_strip_seat"], z_slot[1] + T3["noz_strip_seat"]),   # grooves
                          screens=T3["noz_strip_mesh"]))
    cw, chh = T3["col"]
    y_cw1 = y_face + T3["col_chan"]                                    # channel's back = baffle's front
    y_cm0 = y_cw1 + T3["col_web"]
    md, mh = T3["col_man"]
    y_cm1 = y_cm0 + md
    z_c0 = 2.0
    n_c, pitch_c, d_c = T3["col_holes"]
    zm0 = T3["base_t"]                                                 # the manifold's floor is the base plate (z 2)
    mh = mh - 0.5                                                      # 11.5 tall (fab MK-27c), under a 1.5 mm top
    rb, rboss, lboss = T3["col_port"]
    col = dict(x=(-T3["col_x"], T3["col_x"]), y=(y_face, y_cm1 + 2.0), z=(0.0, T3["col_h"]),
               opening=dict(x=(-cw / 2, cw / 2), y=(y_face, y_cw1), z=(z_c0, z_c0 + chh)),
               baffle=(y_cw1, y_cm0),
               holes=dict(x=[(-(n_c - 1) / 2 + k) * pitch_c for k in range(n_c)], r=d_c / 2,
                          y=(y_cw1 - 0.5, y_cm0 + 0.5), z=z_c0 + chh / 2),
               manifold=dict(x=(-T3["col_x"] + 2.0, T3["col_x"] - 2.0), y=(y_cm0, y_cm1), z=(zm0, zm0 + mh)),
               ports=[dict(x=(sgn * (T3["col_x"] - 2.0), sgn * (T3["col_x"] + lboss)), y=(y_cm0 + y_cm1) / 2,
                           z=T3["col_port_z"], r=rb, boss_r=rboss) for sgn in (-1, 1)])
    return dict(noz=noz, col=col, y_exit=y_exit, y_face=y_face, slot=(sw, sh), col_open=(cw, chh))


def field_rect(state, bed=None):
    """The scanned field as a rectangle (x0, x1, y0, y1, world) for the T3 plate: the three blanks' outline. None for
    the round beds (the Ø40 field, P['field_d'])."""
    if bed_of(state, bed) != "t3":
        return None
    cx, cy = T3["c"]
    bl = T3["blanks"]
    return (cx + min(b[0] for b in bl), cx + max(b[1] for b in bl), cy + min(b[2] for b in bl), cy + max(b[3] for b in bl))

C = dict(
    tslot="#c3c9cf", alu="#b9c0c7", alu_dark="#8e979f", ss="#a8b1b9", ss_dark="#7d868e", macor="#efe6cf",
    hot="#e8894a", sub="#d0d4d8", zaber="#2a2f36", zaber_top="#596470", black="#151719", glass="#9fd3ff",
    head="#3b4046", lens="#5d6268", laser="#e6e8ea", fiber="#f08c1a", rubber="#3a3a3a", silicone="#d4553b",
    pcb="#2f7d4f", red="#d22b2b", yellow="#f0c419", green="#2bb24c", blue="#2b6cd2", wood="#c8b28a",
    hose="#7f8890", white="#f2f2f2", cube="#b4bcc4", powder="#8b8d8f", copper="#c87533", target="#30343a",
    water="#3d8fd1", gas="#6cb6e0", thor="#1d1f22", epoxy="#2b2420", mon="#8a4fbf", cable="#202326", peek="#cdb88f",
    steel_gray="#6f767d",               # #409: the fixturing's zinc-plated and black-oxide steel
    satin="#b4ada2", brass="#b8963c",   # #407: the hurrySCAN's satin stainless cover and brass push-in bodies (photos)
    anodized="#232528",                 # #407: black anodized aluminum (the LINOS lens's barrel)
    silver="#d3d8dc",                   # #407: a protected silver mirror (the CCM1-P01's MRA25-P01)
)


@dataclass
class Part:
    name: str
    shape: cq.Shape
    color: str
    pid: str = ""            # parts.csv line, MK-nn for a part we make, MONn for a monitoring part, "" for context
    sub: str = ""            # optics | frame | enclosure | cassette | drive | recoater | gas | safety | bench | monitoring
    group: str = ""          # moving group: "piston" or "recoater"
    opacity: float = 1.0


# Parts we make (MK numbers): what each is, from what, and in which states it exists.
MADE = {
    "MK-01": "deck plates, 10 mm 6061: 306 x 245 in the box (FT-0, FT-1; on the box's four panel studs, nuts in "
             "counterbores, carries the X-LSM150B and both beds' overflow cups) and 245 x 245 in the cube (FT-1V, M6 "
             "into MK-14, carries the X-LSM100B)",
    "MK-02": "window stack, 6061. Box (S2 on): Ø120 window ring with a Ø100 seat for Edmund #29-606 (Ø100 x 5 fused "
             "silica), retaining flange bored Ø88 about the beam tube's center with its Ø91 spigot, 8 M3 flat heads at r 55, Ø120 inner clamp ring, "
             "cover-slide holder with a Ø92 opening for a Ø101.6 x 1.0 slide. Cube (FT-1V): the round-2 Ø50.8 stack, "
             "the Ø44 holder and its drop tube",
    "MK-03": "Ø40 well block, 80 x 80 x 40 mm 6061, Ø40.00 bore, four Ø6.1 x 21 heater holes and a TC hole from -x, "
             "overflow slot (FT-0, FT-1V; a hand swap on FT-1)",
    "MK-04": "Ø40 heater plate, Ø39.8 x 24 mm 6061, two Ø6.1 x 21 axial heater holes, TC hole, lead grooves, rod socket, "
             "rope groove",
    "MK-05": "Ø40 substrate discs, Ø39.8 x 6 mm 6061, three M2 countersunk screws at r = 17.1 mm",
    "MK-06": "piston rods, 1/2 in. thin-wall 304 tube with a potted lead plug: one for the box, one 21 mm longer for the cube",
    "MK-07": "rod gland plate, two O-rings (rated for rough vacuum so it moves to the cube unchanged), 4 x M5",
    "MK-08": "Ø40 hopper (bent 304, 46 mm blade, 1.5 mm outlet slit with its lips 1.0 mm up: #413), cord clamp, arm and "
             "carriage bracket (FT-1V; swapped in with MK-03 on FT-1)",
    "MK-09": "scan-head flange plate, 12 mm 6061: bolts to the head's entrance face, hangs between both cross-beams on "
             "angle brackets, with a top flange on the beams and three gussets; on g3 (the default) also a 10 mm support "
             "plate on the head's far face between both cross-beams, with its own angle brackets",
    "MK-10": "beam tube: lens collar (floor ring, spigot) and a center section split in two half-shells with 2 toggle "
             "clamps: long, Ø95 x Ø88, for the box's Ø100 window; short, the round-2 size, for the cube",
    "MK-11": "Ø40 slot nozzle (45 x 4) and exhaust collector, 304 (FT-0, FT-1V; swapped in with MK-03 on FT-1)",
    "MK-12": "stage shield, bent 304 sheet with a slot for the carriage bracket: 51 mm longer for the X-LSM150B (box) "
             "than for the X-LSM100B (cube)",
    "MK-13": "cube top plate: Ideal Vacuum blank P108171 bored for the window ring and the camera port",
    "MK-14": "cube bottom plate: blank bored for the rod gland, tapped for the deck and the gland",
    "MK-15": "piston-stage bracket plate, riser and rod-end block (clamp, lead pocket, AE face)",
    "MK-16": "Ø40 overflow cup, 304",
    "MK-17": "FT-0 rod collar and lead terminal bracket (hold the plate at the powder plane until the stage arrives)",
    "MK-18": "guide-laser target stand (S1), anodized 6061",
    "MK-19": "camera port: window ring with a Ø1 in. window and a cover slide (box door at (-95, -50), out past the Ø100 "
             "window stack; cube top plate bore)",
    "MK-20": "camera post, clamp and Scheimpflug wedges: 1.7 deg (8 mm lens, FT-1's T3 plate) and 3.4 deg (16 mm lens, "
             "FT-0 and the Ø40 or Ø25 swaps) in the box, 2.3 deg in the cube",
    "MK-21": "light ports: window rings on the box's left and front walls; bores in the cube's left plate and door",
    "MK-22": "coaxial branch adapter: cage-cube plate on the head flange; collimator adapter (MK-22b, #348, #363, "
             "redrawn Dec 29 on PR 294: an 84 x 84 x 8 flange on the input plate's 4 tapped M4 round its port (a Ø70 "
             "circle on the stack's axes), a plain Ø35 sleeve bored to the collimator's measured diameter + 0.03, one "
             "saw cut across both walls, closed by a bought two-piece collar (Climax GM2C-35-B); shop/mk-22b/ is the "
             "source, from 3-1/2 in. square bar; fab/parts.py mk22_adapter() is the superseded boss-and-M4 piece)",
    "MK-23": "dropped with FT-1T3: the box's 306 mm deck (MK-01) sits on the panel studs with its nuts in counterbores",
    "MK-24": "T3 well block, 136 x 91 x 40 mm 6061: 112.2 x 51.2 R5 bore, four Ø6.1 x 21 heater holes from the end "
             "faces (two each end, 35.55 mm either side of the plate's center), TC hole from -x, overflow slot at +x "
             "(PR 339 §10.2)",
    "MK-25": "T3 heater plate, 112 x 51 R4.9 x 24 mm 6061: four Ø6.1 x 21 heater holes and a TC hole from below, lead "
             "grooves to the rod socket on the Ø40's center (8.5 mm in front of the plate's), rope groove, four M3 "
             "counterbored clearance holes and two Ø4 dowel pins for the substrate",
    "MK-26": "T3 substrates, 112 x 51 R4.9 x 6 mm 6061 (from 2-1/4 in. bar): four M3 taps and two Ø4 dowel holes from "
             "below; three 104 x 13 bar blanks a build (PR 339 §10.1)",
    "MK-27": "T3 slot nozzle (120 x 4 slot, 15 mm plenum, 30-hole distributor) and exhaust collector (125 x 6 opening, "
             "baffle, rear manifold, two end ports into the tee): 6061 bodies split at z 2 on 2 mm PEEK base plates, "
             "which close their channels from below and insulate them from the 200 C block",
    "MK-28": "T3 hopper (bent 304, 30 x 57 x 95, ~125 cm3, hollow V with a 1.5 mm outlet slit), cord clamp, arm and "
             "carriage bracket for the X-LSM150B",
    "MK-29": "Ø25 set for small loads (15 g): sleeve in the Ø40 well with a Ø60 flange (flat at x 19.75, 3 x M3), Ø24.8 "
             "substrate disc and heater plate, and a 30 mm outlet insert for the Ø40's hopper (MK-08)",
    "MK-30": "T3 overflow cup, 6061 (machined, 10.4 x 61 outside), under the block's +x slot",
    "MK-31": "S2 dump stand (#348): Ø100 x 6 plate on three Ø12 x 22 legs and an M6 spacer, the legs clocked between "
             "the banjos' barbs, the banjo bolts' heads 2 mm above the plate, each over a Ø16 hole through it",
}

# Monitoring parts (MON numbers; product suggestions, prices for the lead to read). first = first state that has it.
MON = {
    "MON1": dict(first="FT-0", what="layer camera: Raspberry Pi HQ Camera (IMX477, C/CS mount) + 16 mm C-mount lens "
                 "(+ 8 mm for FT-1's T3 plate, + 25 mm for FT-1V), Thorlabs FESH1000 short-pass in front, Pi 5 camera cable; through MK-19"),
    "MON2": dict(first="FT-0", what="raking light from -x at 15 deg: Thorlabs mounted white LED (MCWHL7 class) + SM1 "
                 "tube with an aspheric condenser (ACL2520U class) + LEDD1B driver (TTL, fired in turn by the Pi)"),
    "MON3": dict(first="FT-0", what="raking light from -y at 30 deg over the nozzle: as MON2 (parts.csv MON2 has both, "
                 "quantity 2)"),
    "MON4": dict(first="S1", what="coaxial photodiode: a short-pass dichroic (DMSP1000 class, cut to the head's input "
                 "mirror) in place of the hurrySCAN's 45 deg input mirror, so it still folds the 1070 nm beam into the "
                 "head and passes 400-1000 nm straight back out of the mirror block's back port; there an SM1 tube "
                 "with FESH1000 + bandpass + AC254-050-B + 500 um pinhole, and a PDA36A2. Fitted at S1 because it is in "
                 "the beam path and is aligned once; the photodiode is used from FT-0. Check the dichroic's CW damage "
                 "threshold at 2 kW/cm2 (400 W in 5 mm)"),
    "MON5": dict(first="FT-1", what="acoustic emission: a resonant 150 kHz sensor with integrated preamp (MISTRAS "
                 "R15I-AST or Vallen VS150-RIC class) on the rod-end block, couplant, 28 V decoupler to the digitizer"),
    "MON6": dict(first="S2", what="thermocouples: beam tube and window ring (S2, self-adhesive type K patches); plate, "
                 "well block (1/16 in. sheathed type K in their holes) and box air (1/16 in. probe through a "
                 "compression fitting) from FT-0"),
    "MON7": dict(first="FT-0", what="RTC4 (or RTC5) sync (no geometry): laser gate and a job-list layer/trigger bit "
                 "from the card's I/O to the digitizer and the Pi through an isolator"),
    "MON8": dict(first="FT-0", what="digitizer: PicoScope 4824A class, 8 channels on one clock (photodiode, AE, laser "
                 "gate, layer sync, spares)"),
    "MON9": dict(first="S2", what="thermocouple logger: MCC 134 4-channel HAT on the Pi I/O node (parts.csv row C3); "
                 "no geometry"),
    "MON10": dict(first="FT-1", what="closed-loop box (option, PR 266 closed-loop.md route A): Red Pitaya STEMlab "
                  "125-14 Gen 2 and our front-end board (0-10 V stage, photodiode buffers, power-ceiling clamp, watchdog, "
                  "Finder 40.52 enable relay whose NC contacts carry the recipe path) in a Hammond 1590E with the enable "
                  "key switch; on top of the PicoScope"),
}

STATES = ("S1", "S2", "FT-0", "FT-1", "FT-1V")
TITLES = {
    "S1": "S1  optics bench: guide-laser and scanner checks",
    "S2": "S2  box closed round the beam: full power into a dump (Class 1)",
    "FT-0": "FT-0  single-track bench: heated plate, argon, hand-spread layers",
    "FT-1": "FT-1  purge-box LPBF: piston stage under the box, hopper-blade inside",
    "FT-1V": "FT-1V  the same cassette in a 12 in. vacuum cube, pump-purge",
}


FIBER = {}   # #348: the process fiber's route per state (bends, radii, length), filled by build()

# --------------------------------------------------------------------------------------------------
# Derived geometry
# --------------------------------------------------------------------------------------------------
def levels(state):
    """z levels for a state, in the world (bench-fixed) frame."""
    cube = state == "FT-1V"
    dz = P["dz_cube"] if cube else 0.0
    bf = P["bed_floor"]
    L = dict(dz=dz, cube=cube)
    L["floor_top"] = -bf + dz                                    # enclosure inside floor = deck underside
    L["deck_top"] = L["floor_top"] + P["deck_t"]
    L["under"] = -bf - P["box_t"]                                # enclosure underside (same in both: see dz_cube)
    L["gland_bot"] = L["under"] - P["gland_t"]
    if cube:
        c0 = L["floor_top"] - P["cube_boss"] + P["cube_frame"] / 2  # cube centre: boss top = floor_top
        L["cube_c"] = c0
        L["roof_in"] = c0 + P["cube_frame"] / 2 - P["cube_boss"]  # top plate boss underside
        L["roof_out"] = L["roof_in"] + P["cube_plate_t"]
        L["rim"] = L["roof_in"]
    else:
        L["rim"] = L["floor_top"] + VEN.SAG["out"][2] - P["box_t"]  # body rim (the gasket lands here)
        L["roof_in"] = L["floor_top"] + EFS.LID_IN               # the door's inner face (#350: Saginaw's STEP)
        L["roof_out"] = L["roof_in"] + P["box_t"]
    wd, ffl = (P["lens_wd"], P["lens_ffl"]) if cube else (P["lens_wd_box"], P["lens_ffl_box"])
    L["lens_bot"] = wd + dz                                       # the box's Ø100 x 5 window shifts focus 1.4 mm less
    L["lens_top"] = ffl + dz                                      # the lens's flange A
    L["head_bot"] = L["lens_top"] + LO.HS25["obj_plate"][1]       # #363: the lens seats on the head's round objective
    #                                                               plate, 4.6 proud of its bottom face (SCANLAB's drawing)
    # the rod: at the top of the stroke the rod-end block stops gap_top under the gland (cassette frame -> world)
    gland_bot_c = L["gland_bot"] - dz
    plate_bot_top = P["pz_top"] - P["sub_t"] - P["hp_t"]
    rod_bot_top = gland_bot_c - P["gap_top"] - (P["blk_h"] - P["rod_end_z"])
    L["rod_vis"] = plate_bot_top - rod_bot_top                    # rod length below the heater plate
    return L


def beam_centre(z_rel):
    """Centre of the scanned-beam envelope at height z_rel: the chief rays run from the pivot on the lens axis
    (axis_off) to the Ø40 field centred on the plate, so the envelope's centre moves from the plate centre (z = 0)
    to the lens axis (z = pivot)."""
    dx, dy = P["axis_off"]
    f = z_rel / P["pivot"]
    return (dx * f, dy * f)


def beam_radius(z_rel):
    """Half-width of the scanned-beam envelope at height z_rel above the powder plane: the chief ray to the Ø40 field
    pivots at the scan mirrors (P['pivot'], est. from the lens's recommended mirror distances), plus the converging
    beam's own half-width (beam_d over the EFL, counted to P['beam_clip_w'] times its 1/e2 radius)."""
    pivot = P["pivot"]
    chief = P["field_d"] / 2 * (pivot - z_rel) / pivot
    return chief + P["beam_clip_w"] * P["beam_d"] / 2 * z_rel / P["efl"] + 0.1


def air_height(state, z_rel):
    """Height above the bed with the glass below it counted at t/n (air-equivalent), for the chief rays' convergence
    over the T3 plate: the cover slide and, above it, the window (box: 1.0 + 5 mm; cube: 1.0 + 9.53 mm)."""
    L = levels(state)
    cube = state == "FT-1V"
    slide_t, win_t = (1.0, P["window_t"]) if cube else (P["win_t3"]["slide"][1], P["win_t3"]["window"][1])
    z_win = L["roof_out"] + 2 - L["dz"]                        # the window's lower face above the bed
    h = z_rel
    if z_rel > P["cs_z"]:
        h -= min(z_rel - P["cs_z"], slide_t) * (1 - 1 / N_FS)
    if z_rel > z_win:
        h -= min(z_rel - z_win, win_t) * (1 - 1 / N_FS)
    return h


def beam_rect(state, z_rel, bed=None, pad=True):
    """The scanned beam's footprint at height z_rel for a rectangular field (field_rect): the field shrunk toward the
    lens axis as the chief rays converge on the pivot (glass counted at t/n, air_height), plus the converging beam's
    half-width when pad (a padded rectangle: conservative at its corners, for the beam-envelope solid).
    (x0, x1, y0, y1)."""
    fr = field_rect(state, bed)
    ax, ay = P["axis_off"]
    h = air_height(state, z_rel)
    f = h / P["pivot"]
    w = (P["beam_clip_w"] * P["beam_d"] / 2 * h / P["efl"] + 0.1) if pad else 0.0
    return (fr[0] + (ax - fr[0]) * f - w, fr[1] + (ax - fr[1]) * f + w,
            fr[2] + (ay - fr[2]) * f - w, fr[3] + (ay - fr[3]) * f + w)


def beam_need_r(state, z_rel, c, bed=None):
    """Radius a round aperture centred at c = (x, y) needs at height z_rel to pass the scanned beam: for the T3 plate
    the farthest chief-ray corner plus the beam's own half-width (as process/out/ft1t3-optics.md counts it)."""
    if field_rect(state, bed) is None:
        bc = beam_centre(z_rel)
        return math.hypot(bc[0] - c[0], bc[1] - c[1]) + beam_radius(z_rel)
    x0, x1, y0, y1 = beam_rect(state, z_rel, bed, pad=False)
    h = air_height(state, z_rel)
    w = P["beam_clip_w"] * P["beam_d"] / 2 * h / P["efl"] + 0.1
    return max(math.hypot(x - c[0], y - c[1]) for x in (x0, x1) for y in (y0, y1)) + w


def beam_cone(state, z0=0.0, z1=None, bed=None):
    """The scanned-beam envelope from z0 to z1 above the powder plane: coaxial cone, or an oblique (lofted) one when
    the lens axis is offset; for the T3 plate a lofted rectangle (beam_rect)."""
    L = levels(state)
    z1 = (L["lens_bot"] - L["dz"]) if z1 is None else z1
    if field_rect(state, bed) is not None:
        ws = []
        for z in (z0, z1):
            x0, x1, y0, y1 = beam_rect(state, z, bed)
            ws.append(cq.Wire.makePolygon([V(x0, y0, z + L["dz"]), V(x1, y0, z + L["dz"]), V(x1, y1, z + L["dz"]),
                                           V(x0, y1, z + L["dz"])], close=True))
        return cq.Solid.makeLoft(ws, True)
    r0, r1 = beam_radius(z0), beam_radius(z1)
    c0, c1 = beam_centre(z0), beam_centre(z1)
    if max(abs(c) for c in c0 + c1) < 1e-9:
        return cq.Solid.makeCone(r0, r1, z1 - z0, V(0, 0, z0 + L["dz"]), V(0, 0, 1))
    w0 = cq.Wire.makeCircle(r0, V(c0[0], c0[1], z0 + L["dz"]), V(0, 0, 1))
    w1 = cq.Wire.makeCircle(r1, V(c1[0], c1[1], z1 + L["dz"]), V(0, 0, 1))
    return cq.Solid.makeLoft([w0, w1], True)


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _place_axis(shape, origin, u):
    """Place a shape built with its axis along local +z at origin, local +z -> u (unit)."""
    ux, uy, uz = u
    xd = (-uy, ux, 0.0) if abs(uz) < 0.999 else (1.0, 0.0, 0.0)
    xd = _unit(xd)
    return shape.moved(cq.Location(cq.Plane(origin=V(*origin), xDir=V(*xd), normal=V(*u))))


def window_centre(state):
    """(x, y) of the window stack (window ring, flange, window, inner clamp ring, bore): in the box (S2 on) the Ø100
    stack drawn for the T3 plate (P['win_t3']), in the cube the Ø50.8 one; where the scanned beam crosses those
    heights (checked in ft_checks)."""
    return P["win_c"]["cube"] if state == "FT-1V" else P["win_t3"]["c"]


def cs_centre(state):
    """(x, y) of the cover-slide holder and slide."""
    return P["cs_c"] if state == "FT-1V" else P["win_t3"]["cs_c"]


def tube_centre(state):
    """(x, y) of the beam tube's centre section."""
    return P["tube_c"]["cube"] if state == "FT-1V" else P["win_t3"]["tube_c"]


def camera_geometry(state, bed=None):
    """Layer camera: window centre, unit axis toward the camera, tilt off vertical, distance to the plate centre,
    focal length, magnification, um/px and the Scheimpflug angle (IMX477: 4056 x 3040 px of 1.55 um). In the box
    the port is out past the Ø100 window stack; FT-1 with the T3 plate takes the 8 mm lens, FT-0 (and the hand-swapped
    Ø40 or Ø25) the 16 mm one."""
    L = levels(state)
    cx, cy = P["cam_xy_cube"] if state == "FT-1V" else P["cam_xy_t3"]
    zw = L["roof_out"]
    W = (cx, cy, zw)
    b = bed_of(state, bed)
    bed_c = (T3["c"][0], T3["c"][1], L["dz"]) if b == "t3" else (0.0, 0.0, L["dz"])
    d = (W[0] - bed_c[0], W[1] - bed_c[1], W[2] - bed_c[2])
    u = _unit(d)
    dist = math.sqrt(sum(c * c for c in d)) + 25.0                 # entrance pupil ~25 mm above the window (est.)
    f = P["cam_f"][1] if state == "FT-1V" else (P["cam_f_t3"] if b == "t3" else P["cam_f"][0])
    m = f / (dist - f)
    tilt = math.degrees(math.acos(u[2]))
    px = 1.55e-3 / m * 1000                                         # um per pixel at the plate, across the tilt
    sch = math.degrees(math.atan(m * math.tan(math.radians(tilt))))
    out = dict(W=W, u=u, tilt_deg=tilt, dist_mm=dist, f_mm=f, m=m, um_px_across=px,
               um_px_along=px / math.cos(math.radians(tilt)), field_mm=(6.287 / m, 4.712 / m), scheimpflug_deg=sch)
    out["port_u"] = u if state == "FT-1V" or b == "t3" else camera_geometry("FT-1", "t3")["u"]   # MK-19b's axis: the
    #                                                               box's port is bored for the T3 view (issue 353)
    out["pupil_s"] = MOP.camera_stack(out)["s_pupil"]                # the real lens's entrance pupil along u (issue 353)
    return out


# --------------------------------------------------------------------------------------------------
# Builders
# --------------------------------------------------------------------------------------------------
def _lead_groove(p_a, p_b, z0, w, d):
    """A lead groove w wide and d deep in a plate's underside at z0, from p_a to p_b (x, y)."""
    dx, dy = p_b[0] - p_a[0], p_b[1] - p_a[1]
    g = box(0, math.hypot(dx, dy), -w / 2, w / 2, z0 - 1, z0 + d)
    return g.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(dy, dx))).translate(V(p_a[0], p_a[1], 0))


def _rrect_ring(x0, x1, y0, y1, z0, h, r_out, inset):
    """A rounded-rectangle ring h tall: the outline (x0..x1, y0..y1, corner r_out) less the same inset by `inset`."""
    outer = rbox(x0, x1, y0, y1, z0, z0 + h, r=r_out)
    return outer.cut(rbox(x0 + inset, x1 - inset, y0 + inset, y1 - inset, z0 - 1, z0 + h + 1, r=max(r_out - inset, 0.5)))


def _cassette_t3(add, L, zbed, z0, zb0, zt, hp_z0, x_wall_in, x_wall_out, y_back, z_back, tc_on):
    """FT-1T3's cassette on the deck (FT-1, bed 't3', PR 339 §10.2): Macor standoffs, the 136 x 91 x 40 well block
    with its 112.2 x 51.2 R5 bore, the 112 x 51 substrate on its heater plate (the rod stays at the Ø40's centre, 8.5 mm
    in front of the plate's), the rope wiper, 4 + 4 heaters, the overflow cup, the slot nozzle and exhaust collector
    with their manifolds (t3_gas), the feed tube, the exhaust branches, tee and main, and the block's heater leads.
    Returns the rod's lead-notch angles (deg)."""
    cx, cy = T3["c"]
    bw_, bd_, bh_ = T3["well"]
    hd_, hdep = P["heater_hole"]
    gw_, gd_ = P["lead_groove"]
    sos = [cyl(P["so_d"] / 2, (cx + a, cy + b, z0), "z", P["so_l"]) for a, b in T3["so"]]
    add("Macor standoffs under the T3 well block (4)", comp(sos), C["macor"], "H4", "cassette")
    bx_, by_ = T3["bore"]
    blk = box(cx - bw_ / 2, cx + bw_ / 2, cy - bd_ / 2, cy + bd_ / 2, zb0, zbed)
    blk = blk.cut(rbox(cx - bx_ / 2, cx + bx_ / 2, cy - by_ / 2, cy + by_ / 2, zb0 - 1, zbed + 1, r=T3["bore_r"]))
    blk = blk.cut(box(T3["ovf_x"][0], T3["ovf_x"][1], cy - T3["ovf_y"], cy + T3["ovf_y"], zb0 - 1, zbed + 1))
    zh = zb0 + bh_ / 2
    for side, yl in T3["blk_heaters"]:                                       # from the -x and +x end faces
        blk = blk.cut(cyl(hd_ / 2, (cx + side * (bw_ / 2 + 1), cy + yl, zh), "-x" if side > 0 else "x", hdep + 1))
    blk = blk.cut(cyl(1.0, (cx - bw_ / 2 - 1, cy, zbed - 8.0), "x", 9.0))      # TC hole Ø2 from -x, 8 into the end wall
    add(f"Well block {bw_:g} x {bd_:g} x {bh_:g}, 112.2 x 51.2 R5 bore (MK-24)", blk, C["hot"], "MK-24", "cassette")
    hs = [cyl(P["heater_d"] / 2, (cx + side * (bw_ / 2 + 0.5), cy + yl, zh), "-x" if side > 0 else "x", P["heater_l"])
          for side, yl in T3["blk_heaters"]]
    add("Well-block heaters, 4 x Ø6 x 20, 50 W, from both ends (T3)", comp(hs), C["copper"], "H1", "cassette")
    # plate stack: substrate on the heater plate on the rod (moves with pz)
    pl, pw_ = T3["plate"]
    rr, st, ht = T3["plate_r"], T3["sub_t"], T3["hp_t"]
    sub = rbox(cx - pl / 2, cx + pl / 2, cy - pw_ / 2, cy + pw_ / 2, zt - st, zt, r=rr)
    hol = [cyl(1.25, (cx + a, cy + b, zt - st - 1), "z", 6.0) for a, b in T3["sub_screws"]]    # M3 taps, 5 deep
    hol += [cyl(2.0, (cx + a, cy + b, zt - st - 1), "z", 4.0) for a, b in T3["dowels"]]        # dowel holes, 3 deep
    sub = sub.cut(comp(hol))
    add("Substrate 112 x 51 x 6 (MK-26)", sub, C["sub"], "MK-26", "cassette", "piston")
    hpl = rbox(cx - pl / 2, cx + pl / 2, cy - pw_ / 2, cy + pw_ / 2, hp_z0, hp_z0 + ht, r=rr)
    zr = zt - st - 7
    hpl = hpl.cut(_rrect_ring(cx - pl / 2 - 1, cx + pl / 2 + 1, cy - pw_ / 2 - 1, cy + pw_ / 2 + 1, zr, P["rope"], rr + 1,
                              P["rope"] + 1))                                  # rope groove, 3 x 3
    sx0, sy0 = cx + T3["socket"][0], cy + T3["socket"][1]                     # the rod: (0, 0)
    cuts = [cyl(P["rod_od"] / 2 + 0.05, (sx0, sy0, hp_z0 - 1), "z", P["socket"] + 1)]
    notch_a = []
    for (a, b) in tuple(T3["hp_heaters"]) + (T3["hp_tc"],):
        px, py = cx + a, cy + b
        cuts.append(cyl(hd_ / 2 if (a, b) != T3["hp_tc"] else 0.8, (px, py, hp_z0 - 1), "z", hdep + 1))
        cuts.append(_lead_groove((sx0, sy0), (px, py), hp_z0, gw_, gd_))
        notch_a.append(math.degrees(math.atan2(py - sy0, px - sx0)))
    for a, b in T3["sub_screws"]:                                              # M3 from below: Ø3.4, Ø6.5 x 5 counterbore
        cuts.append(cyl(1.7, (cx + a, cy + b, hp_z0 - 1), "z", ht + 2))
        cuts.append(cyl(3.25, (cx + a, cy + b, hp_z0 - 1), "z", 6.0))
    for a, b in T3["dowels"]:
        cuts.append(cyl(2.0, (cx + a, cy + b, hp_z0 + ht - 4.0), "z", 5.0))
    for c_ in cuts:                                                          # one at a time: the grooves overlap
        hpl = hpl.cut(c_)
    add(f"Heater plate 112 x 51 x {ht:g} (MK-25)", hpl, C["hot"], "MK-25", "cassette", "piston")
    rope = _rrect_ring(cx - pl / 2 - 0.08, cx + pl / 2 + 0.08, cy - pw_ / 2 - 0.08, cy + pw_ / 2 + 0.08, zr, P["rope"],
                       rr + 0.08, P["rope"] + 0.08)
    add("Fiberglass rope wiper, round the T3 plate", rope, C["white"], "H4", "cassette", "piston")
    ph = [cyl(P["heater_d"] / 2, (cx + a, cy + b, hp_z0 + 0.5), "z", P["heater_l"]) for a, b in T3["hp_heaters"]]
    add("Plate heaters, 4 x Ø6 x 20, 50 W (T3)", comp(ph), C["copper"], "H1", "cassette", "piston")
    pins = [cyl(1.98, (cx + a, cy + b, zt - st - 4.0), "z", 7.0) for a, b in T3["dowels"]]
    add("Dowel pins Ø4 x 8, heater plate to substrate (2)", comp(pins), C["ss_dark"], "MK-25", "cassette", "piston")
    heads = [cyl(2.75, (cx + a, cy + b, hp_z0 + 2.0), "z", 3.0) for a, b in T3["sub_screws"]]
    add("Substrate screws, M3 x 25 socket head from below (4)", comp(heads), C["ss_dark"], "MK-25", "cassette", "piston")
    if tc_on:
        a, b = T3["hp_tc"]
        add("Plate thermocouple, 1/16 in. type K (MON6)", cyl(0.79, (cx + a, cy + b, hp_z0 + 0.5), "z", P["heater_l"]),
            C["mon"], "MON6", "monitoring", "piston")
        add("Well-block thermocouple, 1/16 in. type K (MON6)", cyl(0.79, (cx - bw_ / 2 - 6, cy, zbed - 8.0), "x", 14),
            C["mon"], "MON6", "monitoring")
    ox0, ox1 = T3["ovf_x"]
    oy = T3["ovf_y"]
    om = (ox0 + ox1) / 2                                                       # fab's MK-30: 10.4 x 61 outside,
    cup = box(om - 5.2, om + 5.2, cy - 30.5, cy + 30.5, L["floor_top"], zb0 - 1.0)     # 7.4 x 58 inside (6061)
    cup = cup.cut(box(om - 3.7, om + 3.7, cy - 29.0, cy + 29.0, L["floor_top"] + 1.5, zb0))
    add("Overflow cup, T3 (MK-30)", cup, C["ss"], "MK-30", "cassette")
    # gas: slot nozzle (front) and exhaust collector (back), both with manifolds (t3_gas: one source with the CFD)
    g = t3_gas()
    n = g["noz"]
    sl, pl_, ho, fd = n["slot"], n["plenum"], n["holes"], n["feed"]
    zs_ = T3["base_t"]                                                 # MK-27's split: PEEK base plate z 0..2
    nz = box(*n["x"], *n["y"], zbed + zs_, zbed + n["z"][1])
    nz = nz.fuse(box(fd["x"] - 7.0, fd["x"] + 7.0, fd["y"][0] - 8.0, fd["y"][0] + 0.01, zbed + zs_, zbed + n["z"][1]))
    pn, st = n["pin"], n["strip"]
    cuts = [box(*sl["x"], sl["y"][0], sl["y"][1] + 0.5, zbed + sl["z"][0], zbed + sl["z"][1]),  # the feed's boss: a tab
            box(*pl_["x"], pl_["y"] - pl_["w"] / 2, pl_["y"] + pl_["w"] / 2, zbed + zs_ - 0.5,
                zbed + pl_["z"] + pl_["h"] / 2),                       # the plenum, milled from below (10 x 10)
            cyl(fd["r"], (fd["x"], fd["y"][0] - 9.0, zbed + fd["z"]), "y", fd["y"][1] - fd["y"][0] + 9.0),
            cyl(pn["r"], (pn["x"], pn["y"], zbed + pn["z"][0]), "z", pn["z"][1] - pn["z"][0] + 0.5)]   # pin's hole
    cuts += [cyl(ho["r"], (x_, ho["y"][0], zbed + ho["z"]), "y", ho["y"][1] - ho["y"][0]) for x_ in ho["x"]]
    gy0, gy1 = st["y"][0] - 0.05, st["y"][1] + 0.05                    # the screen pack's grooves, 3.1 wide
    cuts.append(box(*st["x"], gy0, gy1, zbed + sl["z"][1] - 0.1, zbed + st["z"][1]))   # in the roof
    for c__ in cuts:                                                   # one at a time: a compound of overlapping tools
        nz = nz.cut(c__)                                               # left faces inside the solid (CFD worker)
    nz = nz.cut(GV.t3_feed_socket(zbed))                              # #351: the 3/8 in. feed tube's socket
    add(f"Slot nozzle {g['slot'][0]:g} x {g['slot'][1]:g} mm: plenum, {len(ho['x'])}-hole distributor (MK-27)", nz,
        C["alu"], "MK-27", "gas")
    add("PEEK base plate under the slot nozzle, 2 mm (MK-27)", box(*n["x"], *n["y"], zbed, zbed + zs_).cut(
        box(*st["x"], gy0, gy1, zbed + st["z"][0], zbed + zs_ + 0.1)), C["peek"], "MK-27", "gas")   # and its groove
    add(f"Deflector pin Ø{2 * pn['r']:g} x {pn['z'][1] - pn['z'][0]:g}, in the plenum on the feed's axis (MK-27f)",
        cyl(pn["r"], (pn["x"], pn["y"], zbed + pn["z"][0]), "z", pn["z"][1] - pn["z"][0]), C["ss"], "MK-27", "gas")
    ns_, mesh_, wire_ = st["screens"]
    add(f"Porous strip {st['x'][1] - st['x'][0]:g} x {st['y'][1] - st['y'][0]:g} x {st['z'][1] - st['z'][0]:g}: "
        f"{ns_} screens {mesh_:g} mesh, {wire_:g} mm 304 wire, 12 mesh spacers, across the slot channel (MK-27e)",
        box(*st["x"], *st["y"], zbed + st["z"][0], zbed + st["z"][1]), C["ss_dark"], "MK-27", "gas")
    c_ = g["col"]
    op, mf, ch = c_["opening"], c_["manifold"], c_["holes"]
    ex = box(*c_["x"], *c_["y"], zbed + zs_, zbed + c_["z"][1])
    cuts = [box(*op["x"], op["y"][0] - 0.5, op["y"][1], zbed + op["z"][0], zbed + op["z"][1]),
            box(*mf["x"], *mf["y"], zbed + mf["z"][0], zbed + mf["z"][1])]
    cuts += [cyl(ch["r"], (x_, ch["y"][0], zbed + ch["z"]), "y", ch["y"][1] - ch["y"][0]) for x_ in ch["x"]]
    for pt in c_["ports"]:
        sgn = 1 if pt["x"][1] > 0 else -1
        ax_ = "x" if sgn > 0 else "-x"
        bx0, bx1 = sorted((sgn * T3["col_x"], pt["x"][1]))                 # the port's boss: a flat-sided tab from the
        ex = ex.fuse(box(bx0, bx1, pt["y"] - pt["boss_r"], c_["y"][1], zbed + 2.0, zbed + c_["z"][1]))   # split (z 2) up
                                                                           # (fab MK-27c; a Ø16 boss hung below z 0)
        cuts.append(cyl(pt["r"], (pt["x"][0] - sgn * 0.5, pt["y"], zbed + pt["z"]), ax_, abs(pt["x"][1] - pt["x"][0]) + 1.5))
    for c__ in cuts:
        ex = ex.cut(c__)
    add(f"Exhaust collector {g['col_open'][0]:g} x {g['col_open'][1]:g} mm: baffle, rear manifold, two end ports (MK-27)",
        ex, C["alu"], "MK-27", "gas")
    add("PEEK base plate under the exhaust collector, 2 mm (MK-27)", box(*c_["x"], *c_["y"], zbed, zbed + zs_), C["peek"],
        "MK-27", "gas")
    # #351: the real lines (gv_model.t3_inside): the 3/8 in. feed bonded in MK-27a's socket to the left wall's
    # bulkhead; each collector port's 3/8 in. stub, an SS-810-6-6 and 1/2 in. tube to the right and back walls
    pt0 = c_["ports"][1]
    _, bf_, b1_, b2_ = GV.box_bulkheads(x_wall_in, x_wall_out, y_back + 2.0, P["box_t"])
    _gv_add(add, GV.t3_inside(zbed, bf_, b1_, b2_, col_x=T3["col_x"] + T3["col_port"][2], col_y=pt0["y"],
                              col_z=pt0["z"]))
    # the block's heater and TC leads: the +x pair runs forward round the block and under the nozzle, then the bundle
    # runs back along x -95, outside the carriage bracket's sweep, to the back wall
    yF, yB = cy + T3["blk_heaters"][0][1], cy + T3["blk_heaters"][2][1]
    xL, xR = cx - bw_ / 2 - 2.0, cx + bw_ / 2 + 2.0
    yfr = cy - bd_ / 2 - 6.0
    xl = P["lead_x"]
    wl = [polyline_pipe([(xR, yB, zh), (xR + 6, yB, zh), (xR + 6, yfr, zh), (xl, yfr, zh), (xl, 150.0, zbed - 10),
                         (xl, y_back, z_back)], 3.0, smooth=False),
          polyline_pipe([(xR, yF, zh), (xR + 6, yF, zh)], 2.0, smooth=False),
          polyline_pipe([(xL, yF, zh), (xl, yF, zh)], 2.0, smooth=False),
          polyline_pipe([(xL, yB, zh), (xl, yB, zh)], 2.0, smooth=False)]
    add("Well-block heater and TC leads (T3)", comp(wl), C["cable"], "H3", "cassette")
    return notch_a


def _plate_d25(add, L, zbed, zb0, zt, hp_z0, tc_on):
    """The Ø25 sleeve in the Ø40 well (bed 'd25', PR 339 §10.6), held by a bottom flange under the block, and its own
    Ø24.8 substrate and heater plate: one Ø6 x 20 cartridge on the axis, up from the rod socket's floor, so its leads go
    straight down the rod."""
    so, si, sh = D25["sleeve"]
    fr, ft = D25["flange"]
    fl = tube(fr / 2, si / 2, (0, 0, zb0 - ft), "z", ft).cut(box(D25["flange_flat"], fr, -fr, fr, zb0 - ft - 1, zb0 + 1))
    slv = tube(so / 2, si / 2, (0, 0, zb0), "z", sh).fuse(fl)
    rs = D25["flange_screws_r"]
    for k in range(3):
        a = math.radians(90 + 90 * k)
        slv = slv.cut(cyl(1.7, (rs * math.cos(a), rs * math.sin(a), zb0 - ft - 1), "z", ft + 2))
    add("Ø25 sleeve in the Ø40 well, flanged under the block, 3 x M3 (MK-29)", slv, C["hot"], "MK-29", "cassette")
    pd = D25["plate_d"]
    sub = cyl(pd / 2, (0, 0, zt - P["sub_t"]), "z", P["sub_t"])
    for k in range(2):
        a = math.radians(90 + 180 * k)
        p_ = (D25["screws_r"] * math.cos(a), D25["screws_r"] * math.sin(a))
        sub = sub.cut(cyl(1.1, (p_[0], p_[1], zt - P["sub_t"] - 1), "z", P["sub_t"] + 2))
        sub = sub.cut(cq.Solid.makeCone(1.1, 2.0, 0.9, V(p_[0], p_[1], zt - 0.9), V(0, 0, 1)))
    add("Substrate disc Ø24.8 x 6 (MK-29)", sub, C["sub"], "MK-29", "cassette", "piston")
    hpl = cyl(pd / 2, (0, 0, hp_z0), "z", P["hp_t"])
    hpl = hpl.cut(tube(pd / 2 + 1, pd / 2 - P["rope"], (0, 0, zt - P["sub_t"] - 7), "z", P["rope"]))
    hpl = hpl.cut(cyl(P["rod_od"] / 2 + 0.05, (0, 0, hp_z0 - 1), "z", P["socket"] + 1))
    hpl = hpl.cut(cyl(P["heater_hole"][0] / 2, (0, 0, hp_z0 + P["socket"] - 0.5), "z", 14.5))
    hpl = hpl.cut(cyl(0.85, (4.5, 0, hp_z0 + P["socket"] - 0.5), "z", 12.0))
    add(f"Heater plate Ø24.8 x {P['hp_t']:g} (MK-29)", hpl, C["hot"], "MK-29", "cassette", "piston")
    rope = tube(pd / 2 + 0.08, pd / 2 - P["rope"], (0, 0, zt - P["sub_t"] - 7), "z", P["rope"])
    add("Fiberglass rope wiper, Ø25", rope, C["white"], "H4", "cassette", "piston")
    add("Plate heater, 1 x Ø6 x 20, 50 W, on the axis (Ø25)", cyl(P["heater_d"] / 2, (0, 0, hp_z0 + 2.0), "z",
                                                                    P["heater_l"]), C["copper"], "H1", "cassette", "piston")
    if tc_on:
        add("Plate thermocouple, 1/16 in. type K (MON6)", cyl(0.79, (4.6, 0, hp_z0 + 2.0), "z", 17.0), C["mon"], "MON6",
            "monitoring", "piston")


def _gv_add(add, lay):
    """#351: add a gv_model Layout's rows (name, shape, color, pid, sub); gv_checks.py reads GV.LAST."""
    GV.LAST.append(lay)
    for nm, sh, col, pid, sub in lay.rows:
        add(nm, sh, col, pid, sub)


def _cube_kf_x(xc):
    """#351: x of the cube's right-plate KF25 flange faces (the stubs drawn in the cube section, 30 mm proud)."""
    return xc + P["cube_frame"] / 2 + (P["cube_plate_t"] - P["cube_boss"]) + EFP.KF_STUB   # #363: on #350's port stubs


def build(state="FT-1", pz=0.0, hx=None, lid_open=False, piston="zaber", monitoring=True, bed=None, doser=False,
          shutter=False, gas_loop=False):
    """Parts for a state. pz: substrate top (0 = start of a build); hx: hopper centre x (None = parked at the right:
    T3['park'][1] for the T3 plate, P['hx_default'] for the Ø40). piston: 'zaber' (X-VSR20A) or 'thorlabs' (MTS50/M-Z8
    on end). monitoring: draw the MON parts. bed (FT-1 only): 't3' (default), 'd40' or 'd25' (bed_of). doser (FT-1
    with the T3 plate only): FT-1's planned upgrade, #354's doser line on its bridge in place of MK-28's hopper
    (ft_doser.py; #363). shutter (the Ø40 hopper, FT-1 and FT-1V): its backup outlet shutter, parts.csv M3s, closed
    (True) or lifted as while the vibrator runs ('open') (ft_shutter.py; #413). gas_loop (FT-1 with the T3 plate only):
    the recirculating argon loop on the exhaust, an option for steady use after the first print (#426;
    vendor/gas-vacuum/gv_loop.py)."""
    assert state in STATES, state
    assert piston in ("zaber", "thorlabs"), piston
    bed = bed_of(state, bed)
    if gas_loop and not (state == "FT-1" and bed == "t3"):
        raise ValueError("gas_loop: the recirculating loop (#426) is drawn for FT-1 with the T3 bed only")
    GV.LAST.clear()                                  # #351: this build's gas and vacuum layouts (gv_checks.py)
    L = levels(state)
    dz = L["dz"]
    i_state = STATES.index(state)
    has_box = state in ("S2", "FT-0", "FT-1")
    has_cassette = i_state >= STATES.index("FT-0")
    has_stages = state in ("FT-1", "FT-1V")
    cube = state == "FT-1V"
    if not has_stages:
        pz = 0.0
    if hx is None:
        hx = T3["park"][1] if bed == "t3" else P["hx_default"]
    parts: list[Part] = []

    def add(name, shape, color, pid="", sub="", group="", opacity=1.0):
        if shape is not None:
            parts.append(Part(name, shape, color, pid, sub, group, opacity))

    def mon(i):
        return monitoring and i_state >= STATES.index(MON[i]["first"])

    xc, yc = P["deck_c"]
    zb = P["bench_z"]
    h = 15.0                                          # half T-slot
    zbed = dz                                         # powder plane (world)
    wx, wy = window_centre(state)                     # window stack centred on the beam footprint at its height

    # ---------------- bench and frame (S1 on) ----------------
    # #409: a real bench, 72 x 36 in. with a 1-3/4 in. maple top (ef_fixture.BENCH; was a 1500 x 790 x 40 slab)
    for n_, s_, c_, pid_, g_ in FIX.bench(zb) + FIX.bench_floor_anchors(zb):   # anchored: ASCE 7 ch. 13 (#409)
        add(n_, s_, C[c_], pid_, g_, opacity=1.0)
    ry = (yc - P["rail_dy"], yc + P["rail_dy"])       # rails along X, under the box's mounting holes
    ux = (xc - 260.0, xc + 260.0)                     # gantry upright centres
    z_rail_top = L["under"]                           # support rails carry the enclosure (same height for both)
    frame = []
    for y in ry:
        frame.append(tslot30((xc - 290, y, zb + h), "x", 580))              # base rails
        frame.append(tslot30((xc - 290, y, z_rail_top - h), "x", 580))      # support rails
    for x in (xc - 275, xc + 275):
        frame.append(tslot30((x, ry[0] + h, zb + h), "y", ry[1] - ry[0] - 2 * h))
        for y in ry:
            frame.append(tslot30((x, y, zb + 2 * h), "z", z_rail_top - zb - 4 * h))
    add("T-slot base and support rails", comp(frame), C["tslot"], "E4", "frame")
    hb = L["head_bot"]
    z_beam = hb + 90.0                                # cross-beams' centre: the head flange plate bolts to their faces
    z_beam_max = P["lens_ffl"] + P["dz_cube"] + 90.0
    z_up_top = z_beam_max + h + 30.0                 # #350: the cross-beams' top 30-4302s need 30 of post above
                                                      # FT-1V's beam (10 before: their legs stood 20 proud)
    four = P["gantry"].startswith("four_post")
    g4s = ("four_post_braced_front_g4", "four_post_braced_front_g4b")   # g3 + portal diagonals (round 3 joint FEA)
    g5s = tuple(f"four_post_braced_front_g5{v}" for v in ("", "m", "b", "c"))   # decision 18: portal diagonals
    front_braced = P["gantry"] in ("four_post_braced_front", "four_post_braced_front_g2", "four_post_braced_front_g3",
                                   *g4s, *g5s)
    g2 = P["gantry"] in ("four_post_braced_front_g2", "four_post_braced_front_g3", *g4s, *g5s)
    g3 = P["gantry"] in ("four_post_braced_front_g3", *g4s, *g5s)   # g2 + a support plate on the head's far face (FEA on g2)
    ksup = P["knee_back_support"].get(P["gantry"], (None, None))   # decision 18: back knees as 45 degree supports
    n_kp = sum(k is None for k in ksup)                             # the back knees still pivoted (120 mm)
    hp = P["post"] / 2 if four else h                 # post half-width
    y_f = ry[0] - h - P["front_post_gap"] - hp        # front posts: in front of the front rail, on foot brackets
    if four:
        ups = [tslot45((x, ry[1], z_rail_top), "z", z_up_top - z_rail_top) for x in ux]
        ups += [tslot45((x, y_f, zb + FIX.FOOT["t"]), "z", z_up_top - zb - FIX.FOOT["t"]) for x in ux]   # #409
    else:
        ups = [tslot30((x, ry[1], z_rail_top), "z", z_up_top - z_rail_top) for x in ux]
    add("Gantry uprights", comp(ups), C["tslot"], "E4", "frame")
    add("Gantry cross-beam (clamped at the head height)", tslot30((ux[0] + hp, ry[1], z_beam), "x", ux[1] - ux[0] - 2 * hp),
        C["tslot"], "E4", "frame")
    if four:
        add("Gantry cross-beam, front (under the head plate's front end)",
            tslot30((ux[0] + hp, y_f, z_beam), "x", ux[1] - ux[0] - 2 * hp), C["tslot"], "E4", "frame")
        br, pv = [], ([], [], [])                     # #350: the braces' ends on 80/20 14014 pivots, cut square

        def pivoted(qa, na, la, sa, qb, nb, lb, sb, up):   # q: where the centre line meets a face; n: its normal;
            da = (V(*qb) - V(*qa)).normalized()           # l: the member's axis; s: its series (the T-nut)
            ends = []
            for q_, n_, l_, s_, d_ in ((qa, na, la, sa, da), (qb, nb, lb, sb, -da)):
                pj, sc_, nt_, e_ = EFT.pivot_14014(q_, n_, d_, l_, s_)
                pv[0].append(pj)
                pv[1].extend(sc_)
                pv[2].extend(nt_)
                ends.append(e_)
            return EFT.profile_between(30, ends[0], ends[1], up=up)

        for x, dd_ in zip(ux, P["diag_top_drop"]):     # a diagonal per side: front post's top to back post's base;
            br.append(pivoted((x, y_f + hp, z_up_top - 30.0 - dd_), (0, 1, 0), (0, 0, 1), 45,   # #364: the left one lower
                              (x, ry[1] - hp, z_rail_top + 30.0), (0, -1, 0), (0, 0, 1), 45, (1, 0, 0)))
        kb = P["knee"]                                # knee braces at the back, in the back frame's plane: 30-3030
        for (x, s_), k_ in zip(((ux[0] + hp, 1), (ux[1] - hp, -1)), ksup):
            if k_ is None:                            # (g5b, g5c: 30-2570s instead, drawn with the front ones)
                br.append(pivoted((x, ry[1], z_beam - h - kb), (s_, 0, 0), (0, 0, 1), 45,
                                  (x + s_ * kb, ry[1], z_beam - h), (0, 0, -1), (1, 0, 0), 30, (0, 1, 0)))
        add("Gantry braces: a diagonal per side" + {2: ", two knee braces at the back", 1: ", a knee brace at the back"
                                                     + (" left" if ksup[0] is None else " right"), 0: ""}[n_kp],
            comp(br), C["tslot"], "E4", "frame")
        n_sd = len(pv[0])                             # pivots so far: the side diagonals' and the back knees'
        pd5 = []                                      # decision 18: the portal diagonals on 14014 pivots
        if P["gantry"] in g5s:
            for side, zl, zr in P["portal_diag"][P["gantry"]]:     # z on the post axes; the pivots on the posts' inner
                yd = y_f if side == "front" else ry[1]             # faces (13129 T-nuts), ends cut square, pin axis y
                zx = lambda x: zl + (x - ux[0]) / (ux[1] - ux[0]) * (zr - zl)
                pd5.append(pivoted((ux[0] + hp, yd, zx(ux[0] + hp)), (1, 0, 0), (0, 0, 1), 45,
                                   (ux[1] - hp, yd, zx(ux[1] - hp)), (-1, 0, 0), (0, 0, 1), 45, (0, 1, 0)))
        n_pv = len(pv[0])
        n_beam = n_kp                                 # the back knees' beam ends: 13117 T-nuts in the 30 back beam
        add(f"Brace pivots: 80/20 14014 ({n_pv}), both ends of the side diagonals"
            + {2: " and the back knee braces", 1: " and the back knee brace", 0: ""}[n_kp]
            + (" and the portal diagonals" if pd5 else ""), comp(pv[0]),
            C["alu_dark"], "E4", "frame")
        add(f"Brace pivot screws: M8 x 25 SHCS into the braces' end taps ({n_pv}), M6 SHCS into the faces' T-nuts ({n_pv})",
            comp(pv[1]), C["ss_dark"], "E4", "frame")
        add(f"Brace pivot T-nuts: 13129 in the 45 posts ({n_pv - n_beam}), 13117 in the back beam ({n_beam})",
            comp(pv[2]), C["ss_dark"], "E4", "frame")
        if pd5:
            nf = sum(s == "front" for s, _, _ in P["portal_diag"][P["gantry"]])
            add(f"Gantry portal diagonals (decision 18, {P['gantry'][-3:].lstrip('_')}): {nf} in the front portal"
                + (", 1 in the back" if len(pd5) > nf else "") + ", 30-3030 cut square, on 14014 pivots", comp(pd5),
                C["tslot"], "E4", "frame")
        assert n_pv == n_sd + 2 * len(pd5)
        if front_braced:                              # FEA 4c addendum: the front portal racked in x (43 Hz)
            # #350: 80/20's 45 degree support 30-2565 (160 mm long edge, screwed square into both members' slots),
            # not an 80 mm mitred brace with no fastening (too short for two 14014s). Its centreline ends 91.9 mm from
            # the inside corner (80 before); at the beam it stops at x -152.4, clear of the collimator (from -152.3)
            kf = EFT.SUP45["kf"]
            fk, fs, fn = [], [], []
            for x0_, s_ in ((ux[0] + hp, 1), (ux[1] - hp, -1)):
                b_, s2_, w2_, n2_ = EFT.support_45((x0_, y_f, z_beam - h - kf), (s_, 0, 0), (0, 0, 1),
                                                   (x0_ + s_ * kf, y_f, z_beam - h), (0, 0, -1), (1, 0, 0), (0, 1, 0))
                fk.append(b_)
                fs.extend(s2_ + w2_)
                fn.extend(n2_)
            if n_kp < 2:                              # decision 18, the stiffer layouts: back knees as 80/20 30-2570s
                bk, bs, bn = [], [], []               # (320 mm long edge), the same end detail as the front ones
                for (x0_, s_), k_ in zip(((ux[0] + hp, 1), (ux[1] - hp, -1)), ksup):
                    if k_ is None:
                        continue
                    kf2 = (k_ - 30.0) / math.sqrt(2)
                    b_, s2_, w2_, n2_ = EFT.support_45((x0_, ry[1], z_beam - h - kf2), (s_, 0, 0), (0, 0, 1),
                                                       (x0_ + s_ * kf2, ry[1], z_beam - h), (0, 0, -1), (1, 0, 0),
                                                       (0, 1, 0))
                    bk.append(b_)
                    bs.extend(s2_ + w2_)
                    bn.extend(n2_)
                nk, g5_ = len(bk), P["gantry"][-3:]
                add(f"Gantry knee braces, back ({g5_}): 80/20 30-2570 45 degree supports, 320 mm ({nk})", comp(bk),
                    C["tslot"], "E4", "frame")
                add(f"Back knee brace screws ({g5_}): M8 x 16 SHCS and 8.51 mm washers ({2 * nk})", comp(bs),
                    C["ss_dark"], "E4", "frame")
                add(f"Back knee brace T-nuts ({g5_}): 13049 in the posts ({nk}), 13025 in the beam ({nk})", comp(bn),
                    C["ss_dark"], "E4", "frame")
            add("Gantry knee braces, front: 80/20 30-2565 45 degree supports (2)", comp(fk), C["tslot"], "E4", "frame")
            add("Front knee brace screws: M8 x 16 SHCS and 8.51 mm washers (4)", comp(fs), C["ss_dark"], "E4", "frame")
            add("Front knee brace T-nuts: 13049 in the posts (2), 13025 in the beam (2)", comp(fn), C["ss_dark"], "E4",
                "frame")
        if P["gantry"] in g4s:  # round 3 joint FEA (bolted joints, stiffened brace ends): g4 72.8 Hz (feet fixed),
            pd = []             # 64.4 Hz (thick foot plate); g4b 70.7 / 62.0 Hz
            for side, zl, zr in P["portal_diag"][P["gantry"]]:   # z on the post axes; drawn between the posts' inner
                yd = y_f if side == "front" else ry[1]             # faces, like the side diagonals
                zx = lambda x: zl + (x - ux[0]) / (ux[1] - ux[0]) * (zr - zl)
                pd.append(EFT.profile_between(30, (ux[0] + hp, yd, zx(ux[0] + hp)), (ux[1] - hp, yd, zx(ux[1] - hp)),
                                              up=(0, 1, 0), miter=((1, 0, 0), (1, 0, 0))))
            nf = sum(s == "front" for s, _, _ in P["portal_diag"][P["gantry"]])
            add(f"Gantry portal diagonals ({P['gantry'][-3:].lstrip('_')}): {nf} in the front portal, 1 in the back",
                comp(pd), C["tslot"], "E4", "frame")
        # #409: 5/8 in. foot plates through-bolted to the bench (were round 3's 3/8 in. L feet on #10 wood screws)
        for n_, s_, c_, pid_, g_ in FIX.front_foot_plates(ux, hp, y_f, ry[0], h, zb):
            add(n_, s_, C[c_], pid_, g_)
    for n_, s_, c_, pid_, g_ in FIX.base_rail_bolts(xc, ry, h, zb):              # #409: the base rails held down
        add(n_, s_, C[c_], pid_, g_)
    for n_, s_, c_, pid_, g_ in FIX.base_knee_supports(xc, ry, h, zb)[0]:       # #409 FEA: the support posts braced
        add(n_, s_, C[c_], pid_, g_)
    for n_, s_, c_, pid_, g_ in EFP.frame_brackets(xc, zb, h, ry, z_rail_top, ux, hp, y_f, z_beam, four):
        add(n_, s_, C[c_], pid_, g_)

    # ---------------- optics (S1 on): hurrySCAN hung by its entrance face, LINOS lens, coax cube, collimator, laser ----
    lax, lay = P["axis_off"]                          # lens axis (x, y)
    AX = V(lax, lay, hb)
    # #348: the head as delivered (SN 28805): housing to SCANLAB's drawing; sockets and push-ins where the drawing and
    # the seller's photos put them (vendor/laser-optics/lo_parts.py, FIDELITY.md)
    h25 = LO.hurryscan25()
    # #407: as built, not one dark block: three bare aluminum plates (entrance, bottom with the objective, far end; every
    # hole SCANLAB drew is in them) and a satin stainless cover over the top and both sides (calibrated listing photos)
    add("SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos)", h25["frame"].translate(AX), C["alu"], "L3",
        "optics")
    add("SCANLAB hurrySCAN 25 cover: satin stainless over the top and both sides (listing photos)",
        h25["cover"].translate(AX), C["satin"], "L3", "optics")
    add("hurrySCAN sockets on the entrance face: DIGITAL_IN (DB-25), POWER IN (DE-9)", h25["connectors"].translate(AX),
        C["ss"], "L3", "optics")
    add("hurrySCAN push-ins: WATER in and out, brass bodies", h25["fittings_brass"].translate(AX), C["brass"], "L3",
        "optics")
    add("hurrySCAN push-ins: WATER in and out, push-in elbows", h25["fittings_elbows"].translate(AX), C["black"], "L3",
        "optics")
    add("hurrySCAN push-ins: AIR, nickel hex and straight push-in", h25["fittings_air"].translate(AX), C["ss"], "L3",
        "optics")
    add("hurrySCAN labels: type plate, socket names (black)", h25["labels_black"].translate(AX), C["black"], "L3",
        "optics")
    add("hurrySCAN labels: SCAN check sticker", h25["label_check"].translate(AX), C["ss"], "L3", "optics")
    add("Keep-out: the head's mating plugs and its Ø6 tubes (the cables are #352's)", h25["keepout"].translate(AX),
        C["cable"], "", "keepout", opacity=0.35)
    lens_, lens_lbl, lens_pg = LO.linos_4401_288(glass=True)
    # #407: black anodized, as the datasheet's photo shows (was drawn mid-gray), with its protective glass in the ring
    add("LINOS F-Theta-Ronar f = 254 mm (datasheet drawing)", lens_.translate(AX), C["anodized"], "L4", "optics")
    add("LINOS F-Theta-Ronar protective glass 4401-288-005-01, in the knurled ring", lens_pg.translate(AX), C["glass"],
        "L4", "optics", opacity=0.55)
    add("LINOS label", lens_lbl.translate(AX), C["white"], "L4", "optics")
    xe = lax - P["head_obj_x"]                        # entrance face
    y_in, z_in = lay - P["head_disp"], hb + P["head_in_z"]   # input beam axis (SCANLAB's drawing)
    fl_x0, fl_x1 = xe - 12.0, xe
    fl = box(fl_x0, fl_x1, (y_f + h) if four else (lay - P["head_side"][0]), ry[1] - h, hb + 5, hb + 125)
    fl = fl.cut(cyl(26.0, (fl_x0 - 1, y_in, z_in), "x", 14))                  # the input turret passes through
    # #348: a window for the head's DIGITAL_IN and POWER IN and their plugs (SCANLAB's own flange leaves that corner
    # open); MK-09 is #350's, so fab MK-09a still needs it
    yk = lay + P["head_side"][1] + LO.HS25["conn_y"]
    fl = fl.cut(box(fl_x0 - 1, fl_x1 + 1, yk - 13.0, yk + 16.0, hb + 76.0, hb + 126.0))  # + the socket names (+y)
    add("Scan-head flange plate (MK-09)", fl, C["alu"], "MK-09", "optics")
    ang = [box(fl_x0 - 40, fl_x0, ry[1] - h - 40, ry[1] - h, z_beam - 15, z_beam - 11),
           box(fl_x0 - 4, fl_x0, ry[1] - h - 40, ry[1] - h, z_beam - 15, z_beam + 15),
           box(fl_x0 - 40, fl_x0 - 36, ry[1] - h - 4, ry[1] - h, z_beam - 15, z_beam + 15)]
    if four:                                          # the same at the front cross-beam's back face
        yf1 = y_f + h
        ang += [box(fl_x0 - 40, fl_x0, yf1, yf1 + 30, z_beam - 15, z_beam - 11),     # 30 deep: clear of the mirror block
                box(fl_x0 - 4, fl_x0, yf1, yf1 + 30, z_beam - 15, z_beam + 15),
                box(fl_x0 - 40, fl_x0 - 36, yf1, yf1 + 4, z_beam - 15, z_beam + 15)]
    add("Flange-to-beam angle brackets (MK-09)", comp(ang), C["alu_dark"], "MK-09", "optics")
    if four and front_braced:                         # FEA 4c addendum: the head nodded on the 12 mm plate (67 Hz)
        zt_ = z_beam + h                              # top faces of both cross-beams
        tf = box(fl_x0 - P["head_flange"], fl_x1, y_f - h, ry[1] + h, zt_, zt_ + 12.0)
        # #348: the head's POWER IN socket sits under this flange and the collimator's adapter (vertical, over the input
        # plate) passes its -x edge: a slot over the sockets' plugs (a 9 mm bridge left at the -x edge) and a notch for
        # the adapter's sleeve (#350 to re-check)
        yk_ = lay + P["head_side"][1] + LO.HS25["conn_y"]
        tf = tf.cut(box(fl_x0 - P["head_flange"] + 9.0, fl_x1 + 1, yk_ - 12.0, yk_ + 13.0, zt_ - 1, zt_ + 13.0))  # #364: +1 on +y, the POWER IN label
        # #364 (resume): the flange is 23 mm deeper (head_flange 60 -> 83) so the +-15 V plug on POWER IN comes 30 mm
        # straight off before the bridge (it had 7.6); it then reaches over MK-22b on the input plate, so the sleeve's
        # notch became one that clears the adapter's 84 mm flange by 1.5 mm (and the collimator standing in it)
        st0_ = LO.input_stack()
        sx0_ = AX + V(-(fl_x1 - fl_x0), 0, 0)
        s0_ = st0_["axes"][0]
        pp0_, pd0_ = st0_["port"]
        a22 = LO.place(LO.collimator_adapter(), (V(*pp0_) + sx0_).toTuple(), s0_, V(*pd0_).cross(s0_)).BoundingBox()
        tf = tf.cut(box(fl_x0 - P["head_flange"] - 1, a22.xmax + 1.5, a22.ymin - 1.5, a22.ymax + 1.5, zt_ - 1, zt_ + 13.0))
        add("Head-plate top flange on both cross-beams (MK-09)", tf, C["alu"], "MK-09", "optics")
        gs = []
        # g2 (FEA on e5e894a: the head swung on the plate's free lower part): gussets under the head's footprint, run
        # down to the plate's bottom edge, 8 mm thick; y -100.6 sits between the front bracket and the mirror block,
        # and -55 is taken by the input turret; #348: 22 clears the POWER IN plug (was 15)
        gy, gt, zb_g = ((P["head_gussets_y_g2"], 4.0, hb + 5.0) if g2 else (P["head_gussets_y"], 5.0, zt_ - 55.0))
        # #364 (integration of #363's fidelity wave 2): the input stack, fitted to three calibrated photos, fills y -106.4
        # to 5.6 on MK-09's face, so the gussets at y -100.6 and -15 crossed its rail, input plate and turret. They now
        # stop head_gusset_stop above the input plate (a trapezoid: the triangle's tip below that height cut off); the
        # far-side plate (g3) holds the head's lower part, and the one at y 22 runs full length (MK-09's FEA to re-run)
        st_ = LO.input_stack()
        sx_ = AX + V(-(fl_x1 - fl_x0), 0, 0)
        sbb = comp([st_[k] for k in ("plate", "rail", "turret", "base", "block", "mount")]).translate(sx_).BoundingBox()
        z_cut = sbb.zmax + P["head_gusset_stop"]
        wg = P["head_gusset_w"]                       # #364: not tied to the flange's depth any more
        for yg in gy:                                 # clear of the input turret and mirror block (y -95..-25)
            over = g2 and sbb.ymin - gt < yg < sbb.ymax + gt
            if over:
                xc_ = fl_x0 - wg * (z_cut - zb_g) / (zt_ - zb_g)
                pts = [(fl_x0, zt_), (fl_x0 - wg, zt_), (xc_, z_cut), (fl_x0, z_cut)]
            else:
                pts = [(fl_x0, zt_), (fl_x0 - wg, zt_), (fl_x0, zb_g)]
            tri = cq.Workplane("XZ").polyline(pts).close().extrude(gt, both=True).val()
            gs.append(tri.translate(V(0, yg, 0)))
        add("Head-plate gussets, 3 (MK-09; the two over the input stack stop above it)", comp(gs), C["alu"], "MK-09",
            "optics")
        if g3:     # FEA on g2: the head yawed on a plate held near its top; hold its far face too, from both beams
            xf0 = xe + P["head"][0]                   # the head's far face (x 149.6)
            fp = box(xf0, xf0 + 10.0, y_f + h, ry[1] - h, hb + 5, hb + 125)
            add("Head far-side support plate, between both cross-beams (MK-09)", fp, C["alu"], "MK-09", "optics")
            fb = []
            for ya, yb_ in ((ry[1] - h - 30, ry[1] - h), (y_f + h, y_f + h + 30)):
                fb += [box(xf0 + 10, xf0 + 50, ya, yb_, z_beam - 15, z_beam - 11),
                       box(xf0 + 10, xf0 + 14, ya, yb_, z_beam - 15, z_beam + 15)]
            add("Far-side support angle brackets (MK-09)", comp(fb), C["alu_dark"], "MK-09", "optics")
    # #348, #363: the unit's input stack (lo_parts.input_stack, fitted to three calibrated listing photos): base plate,
    # focusing turret, a 45 deg mirror block square to the housing with the mirror's kinematic mount on its chamfer, an
    # input plate on the block's top face whose Ø48.7 port faces up (clock 90 deg), so the beam comes down into the
    # block, and the rail the plate bolts to. Moved 12 mm out from the head's face onto MK-09's outer face (MK-09
    # covers the face where the base plate and rail sat). With a short-pass dichroic in place of the input mirror, the
    # melt-pool light passes straight through it and out through the mount's oval window (MON4).
    st = LO.input_stack()
    SX = AX + V(-(fl_x1 - fl_x0), 0, 0)               # the stack's frame: the head's, 12 mm out (-x)
    add("hurrySCAN input turret (focusing lens) and its base plate (fitted to listing photos)",
        comp([st["base"], st["turret"]]).translate(SX), C["alu"], "L3", "optics")
    add("hurrySCAN turret's lens cell", st["cell"].translate(SX), C["black"], "L3", "optics")
    add("hurrySCAN 45 deg input-mirror block (fitted to listing photos)", st["block"].translate(SX), C["alu"], "L3",
        "optics")
    add("hurrySCAN input mirror (in the block)", st["mirror_glass"].translate(SX), C["lens"], "L3", "optics")
    add("hurrySCAN input-mirror mount: kinematic plate, 2 thumbscrews, 4 spring screws", st["mount"].translate(SX),
        C["ss"], "L3", "optics")
    add("hurrySCAN input plate (Ø48.7 port, facing up)", st["plate"].translate(SX), C["alu"], "L3", "optics")
    add("hurrySCAN input plate's rail (on the head's 2 x M6)", st["rail"].translate(SX), C["alu"], "L3", "optics")
    s_, u_, v_ = st["axes"]
    a0_, a1_, _, _, c0_, _ = LO.STACK["block"]                               # the block, in the stack's (a, b, c)
    xb1 = xe - (fl_x1 - fl_x0) - a0_                                         # its face toward the head
    xbm = st["mirror"][0] + SX.x                                             # the mirror's x
    xb0 = xe - (fl_x1 - fl_x0) - a1_                                         # its back face (-x)
    yb0 = y_in + c0_
    pp, pd_ = st["port"]                                                     # the port on the plate's outer face
    port = V(*pp) + SX
    dB = V(*pd_)                                                             # the beam's way in (-u)
    eyc = dB.cross(s_)
    add("Collimator adapter on the input plate's port (MK-22b)", LO.place(LO.collimator_adapter(), port.toTuple(), s_,
                                                                          eyc), C["alu_dark"], "MK-22b", "optics")
    add("Clamp collar on MK-22b's sleeve (Climax GM2C-35-B, bought)", LO.place(LO.collimator_collar(), port.toTuple(),
                                                                                 s_, eyc), C["black"], "MK-22b", "optics")
    cbody, cboot, ctail = LO.ipg_collimator()
    co = port + dB * -3.0                                                    # its output face on the adapter's lip
    add("Collimator (IPG, affixed to the process fiber; Ø27, 27.4 measured from a photo: measure on arrival)",
        LO.place(cbody, co.toTuple(), s_, eyc), C["ss"], "L1", "optics")
    add("Collimator strain relief (fiber boot)", LO.place(cboot, co.toTuple(), s_, eyc), C["black"], "L1", "optics")
    tail = co + dB * ctail[2]                                                # where the fiber leaves the boot
    # IPG YLR-400-SM-EOS (#348): IPG's 6U water-cooled 19 in. chassis (the seller's photos, IPG's cabinet table), 647 mm
    # deep with its rear block and handles, so it stands at the bench's left end turned to face the operator (-y);
    # its process fiber, mains, signals and water leave the back (+y), the fiber from the strip at the chassis' +x side
    yl = LO.ylr_sm_6u(P["laser"])
    lpid = yl["spec"]["pid"]
    lx, ly = P["laser_at"]
    lzx, lzy = (0, 1, 0), (-1, 0, 0)                                         # chassis x -> +y, chassis y -> -x
    add(f"IPG {yl['spec']['model']}, 6U 19 in. water-cooled chassis (listing photos, IPG cabinet table)",
        LO.place(yl["body"], (lx, ly, zb), lzx, lzy), C["laser"], lpid, "optics")
    for n_, s_, c_, pid_, g_ in FIX.laser_chocks(lx, ly, zb, yl["spec"]["body_w"], yl["spec"]["depth"],
                                                 (yl["spec"]["block_d"], yl["spec"]["block_w"]), yl["spec"]["panel_t"]):
        add(n_, s_, C[c_], pid_, g_)                                          # #409: the laser held on the bench
    add("Fiber bend restrictor (Lapp SKINTOP BS-M 16 gland, on the chassis' rear strip)",
        LO.place(yl["restrictor"], (lx, ly, zb), lzx, lzy),
        C["black"], lpid, "optics")
    add("IPG labels: warnings, model, type plate", LO.place(yl["labels"], (lx, ly, zb), lzx, lzy), C["yellow"], lpid,
        "optics")
    add("Keep-out: the laser's mating plugs and water hose ends", LO.place(yl["keepout"], (lx, ly, zb), lzx, lzy),
        C["cable"], "", "keepout", opacity=0.35)
    fe, _ = yl["fiber_exit"]
    p0 = V(lx - fe[1], ly + fe[0], zb + fe[2])                               # the restrictor's end, the fiber going +y
    Rf = P["fiber_R"]
    p5 = tail + (dB * -1.0) * (P["fiber_lead"] + Rf)                         # the last bend's corner, over the boot (+u)
    # out of the strip rearward, up, forward over the laser, across to the head and down into the collimator: four
    # 90 deg bends at fiber_R, fiber_lead straight out of the boot
    fpts = [p0.toTuple(), (p0.x, p0.y + Rf + 5.0, p0.z), (p0.x, p0.y + Rf + 5.0, p5.z), (p0.x, p5.y, p5.z),
            p5.toTuple(), tail.toTuple()]
    if abs(p5.x - p0.x) < 2 * Rf + 5.0:   # #363: the fitted input stack puts the port 35 mm nearer the laser, too short
        del fpts[3]                       # a leg across for two bends: forward and across in one diagonal (3 bends)
    fib, FIB_INFO = LO.filleted_path(fpts, [Rf] * (len(fpts) - 2), yl["spec"]["cable_d"] / 2)
    add("Process fiber", fib, C["fiber"], lpid, "optics")
    # #348: the spare fiber. IPG's single-mode fibers come 5, 10, 15 or 20 m long and L1's listing doesn't say which:
    # at 5 m, 3.1 m is spare (a longer fiber adds turns, not width). #363 integration (child 1's hand-off 4): what holds
    # the riser, the high run and the spare (lo_parts.fiber_supports): an 80/20 30-3030 mast on the bench top right of
    # the laser, a boom on it along the run and a drop from the boom beside the riser, cushioned loop clamps on their
    # slots (3 on the riser, 2 on the run), and the spare wound slack (3 turns, a bundle about Ø20) on a reel on the
    # mast's side, its inside at R 162 (IPG: >= 100 laid slack). The route is unchanged.
    c2 = V(*fpts[2])                                                         # the riser's top corner
    run_u = V(fpts[3][0] - c2.x, fpts[3][1] - c2.y, 0.0)
    # #409: the mast stands on a 1/2 in. base plate through-bolted to the bench (it was two brackets on #10 wood screws),
    # the boom's back end is tied to the wall, the drop's foot is tied to the mast and the reel's disc is 1/4 in.
    fs, FS_INFO = LO.fiber_supports((c2.x, c2.y), run_u.toTuple(), zb + FIX.MAST_PLATE["t"], c2.z, yl["spec"]["cable_d"])
    add("Fiber supports: 80/20 30-3030 mast, boom, drop and the drop's tie (L12)", fs["frame"], C["alu"], "L12", "optics")
    add("Fiber supports: 80/20 30-4302 brackets (7) (L12)", fs["brackets"], C["alu_dark"], "L12", "optics")
    add("Fiber supports: M6 button heads (14), the disc's four among them (L12)", fs["screws"], C["ss"], "L12", "optics")
    add("Fiber supports: 13117 T-nuts (10) (L12)", fs["nuts"], C["ss"], "L12", "optics")
    mx_, my_ = FS_INFO["mast_at"][:2]
    uu_ = run_u.normalized()
    for n_, s_, c_, pid_, g_ in FIX.mast_base(mx_, my_, zb, (uu_.x, uu_.y)):
        add(n_, s_, C[c_], pid_, g_)
    zbt_ = c2.z + LO.FSUP["e"] - 15.0 + 30.0                                 # the boom's top face
    by_ = mx_, my_ - uu_.y * (LO.FSUP["s_mast"] - (LO.FSUP["e"] - 15.0))    # the boom's back end (u is -y)
    for n_, s_, c_, pid_, g_ in FIX.boom_wall_tie(mx_, by_[1], zbt_, zb):
        add(n_, s_, C[c_], pid_, g_)
    add("Fiber supports: cushioned loop clamps, 1/4 in. (5), M5 button heads (L12)", fs["clamps"], C["black"], "L12",
        "optics")
    add("Fiber supports: the spare's reel, 12 in. PVC ring on a 1/4 in. 5052 disc (L12)", fs["reel"], C["white"], "L12",
        "optics")
    rc = FS_INFO["coil"]["R"]
    add(f"Keep-out: the process fiber's spare coil (a 5 m fiber: {(5000.0 - FIB_INFO['length_mm']) / 1000:.1f} m, "
        f"R {rc:g}), wound on its reel on the support mast", fs["coil"], C["fiber"], "", "keepout", opacity=0.35)
    FIBER[state] = dict(FIB_INFO, start=[round(v, 1) for v in p0.toTuple()], end=[round(v, 1) for v in tail.toTuple()],
                        spare_at_5m_mm=round(5000.0 - FIB_INFO["length_mm"], 1),
                        coil=dict(FS_INFO["coil"], plane="normal to the axis", on="the support mast's reel"),
                        supports={k: v for k, v in FS_INFO.items() if k != "coil"},
                        high_run_above_bench_mm=round(p5.z - zb, 1))
    add("PC with the RTC4 (or RTC5) (tower, est.)", box(420, 590, -20, 400, zb, zb + 380), C["black"], "C1", "bench")
    ysu = (ry[1] + hp + 5, ry[1] + hp + 35) if g3 else (ry[1] - hp - 30, ry[1] - hp)   # g3: behind the back post
    add("+-15 V supply for the head (DIN, est.)", box(ux[1] - hp - 60, ux[1] - hp, ysu[0], ysu[1],
                                                     hb + 10, hb + 100), C["alu_dark"], "L6", "optics")
    yk = lay + P["head_side"][1] + LO.HS25["conn_y"]   # #348: from the sockets' plugs on the entrance face (route #352's)
    hcab = polyline_pipe([(xe - 57.0, yk, hb + 140), (xe - 75.0, yk, hb + 200), (xe - 75.0, yk + 60, hb + 240)], 4.0)
    add("Head cables and hoses (DB-9, DB-25, water, air)", hcab, C["cable"], "L7", "optics")
    if monitoring and mon("MON4"):                     # the real branch (vendor/monitoring/mon_parts.py, issue 353)
        # #348's note: the input mirror's kinematic mount sits on the block's chamfer, so the branch starts past it (the
        # mount's -x end is 11 mm out). Straight out along -x from there the detector reached #362's left diagonal
        # brace, so (#363's merge) MK-22a stands 17 mm off the block's back face on two standoffs in its upper M4
        # holes, a 30 mm cage cube on its -x face turns the light up with a 45 deg mirror, and the branch (tube,
        # filters, lens, cage, ST1XY-S, PDA36A2) stands on the cube's top
        g4, c4 = 17.0, MOP.CCM1["a"]               # #407: the CCM1-P01 is a 38.1 cube (Thorlabs' STEP); was 41 est.
        xp4 = xb0 - g4
        r4 = MOP.photodiode_parts((xp4, y_in, z_in))[0]
        nm, sh, ck, pid, op = r4[0]
        add(nm.replace(" on the mirror block", ", 17 mm off the mirror block"), sh, C[ck], pid, "monitoring", opacity=op)
        add("Photodiode branch standoffs: 2 x Ø6 x 17, M4, MK-22a to the mirror block's back face (est.; MON4)",
            comp([cyl(3.0, (xb0 - g4, y_in + s4 * 22.0, z_in + 22.0), "x", g4) for s4 in (-1.0, 1.0)]), C["ss"],
            "MK-22", "monitoring")
        xc4 = xp4 - 8.0 - c4 / 2
        cb4, mr4 = MOP.ccm1_p01()                         # its ports face +x (in) and +z (out), as the branch runs
        add("Photodiode branch fold: Thorlabs CCM1-P01 30 mm cage cube, its SM1 ports to MK-22a and up (MON4)",
            cb4.translate(V(xc4, y_in, z_in)), C["thor"], "MON4", "monitoring")
        add("Photodiode branch fold mirror: Thorlabs MRA25-P01, protected silver, in the CCM1-P01 (MON4)",
            mr4.translate(V(xc4, y_in, z_in)), C["silver"], "MON4", "monitoring")
        # #407: the branch is built to stand on MK-22a: the SM1L15's body on the plate's 8 mm face with its male end in
        # the plate's bore, the ER2s 4 mm into the plate's holes. On the cube the tube's male end goes into the top port
        # and its body sits on the cube's face, so the branch stands 8 lower than it was (it floated 8 above the cube),
        # and the rods end on the cube's face (their 4-40 studs in its cage holes): 4 shorter than on MK-22a, 41
        zc4 = z_in + c4 / 2                                       # the cube's top face
        for nm, sh, ck, pid, op in MOP.photodiode_parts((xc4, y_in, zc4 - MOP.MK22["t"]), axis=(0.0, 0.0, 1.0),
                                                        up=(-1.0, 0.0, 0.0))[0][1:]:
            if nm.startswith("Photodiode branch cage"):
                sh = sh.cut(box(xc4 - c4, xc4 + c4, y_in - c4, y_in + c4, zc4 - 20.0, zc4))
                nm = nm.replace("cut to 45 (4)", "cut to 41 (4), on the cube")
            add(nm, sh, C[ck], pid, "monitoring", opacity=op)

    # ---------------- S1: target on the deck plate, the deck on the support rails ----------------
    # the box's deck (S1 on) is 306 mm long: it carries the whole X-LSM150B and reaches the box's four panel studs;
    # FT-1V's cassette keeps a 245 mm deck (the cube's pocket) with the X-LSM100B
    if cube:
        deck_x0, deck_x1 = xc - P["deck"][0] / 2, xc + P["deck"][0] / 2
    else:
        deck_x0, deck_x1 = P["deck_box"]
    deck_y0, deck_y1 = yc - P["deck"][1] / 2, yc + P["deck"][1] / 2
    deck_z0 = L["floor_top"] if (has_box or cube) else z_rail_top
    deck_z1 = deck_z0 + P["deck_t"]
    deck = box(deck_x0, deck_x1, deck_y0, deck_y1, deck_z0, deck_z1)
    deck = deck.cut(cyl(10.0, (0, 0, deck_z0 - 1), "z", P["deck_t"] + 2))
    for gx in (-P["gland_screw"], P["gland_screw"]):                           # M5 taps for the gland screws (box)
        for gy in (-P["gland_screw"], P["gland_screw"]):
            deck = deck.cut(cyl(2.1, (gx, gy, deck_z0 - 1), "z", 9.0))
    deck = deck.cut(box(P["ovf_x"][0] - 2, 62, -26, 26, deck_z0 - 1, deck_z1 + 1))      # the Ø40's overflow cup
    if cube:
        for sx in (-1, 1):                                                     # M6 clearance for the cube's deck screws
            for sy in (-1, 1):
                deck = deck.cut(cyl(3.3, (xc + sx * 112.0, yc + sy * 92.1, deck_z0 - 1), "z", P["deck_t"] + 2))
        add("Deck plate for the cube, 245 x 245 (MK-01)", deck, C["alu"], "MK-01", "cassette")
    else:
        cx3, cy3 = T3["c"]
        om3 = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
        deck = deck.cut(box(om3 - 5.5, om3 + 5.5, cy3 - 31.0, cy3 + 31.0, deck_z0 - 1, deck_z1 + 1))   # the T3 cup: 11 x 62
        sx_, sy_ = EFS.S["studs"][1] / 2, EFS.S["studs"][0] / 2
        for a in (-1, 1):                                                      # the box's front panel studs (#350:
            for b_ in (-1,):                                                   # 3/8-16, Ø13.1 collar 12.7 tall):
                xs_, ys_ = xc + a * sx_, yc + b_ * sy_                         # Ø18 through (the collar is Ø15.87);
                deck = deck.cut(cyl(9.0, (xs_, ys_, deck_z0 - 1), "z", P["deck_t"] + 2))   # a clamp cup and nut on top
        add(f"Deck plate, {deck_x1 - deck_x0:g} x {deck_y1 - deck_y0:g} (MK-01)", deck, C["alu"], "MK-01", "cassette")
    if state == "S1":
        st = box(-30, 30, -30, 30, deck_z0 + P["deck_t"], -3.0)
        add("Guide-laser target stand (MK-18)", st, C["alu_dark"], "MK-18", "cassette")
        add("Anodised target, 80 x 80 x 3 mm", box(-40, 40, -40, 40, -3.0, 0.0), C["target"], "MK-18", "cassette")
    if state == "S2":
        # #348: EKSMA 990-0820 (Standa's 10BDWC01-2) from the maker's CAD (Ø80 x 140, Ø66 aperture up; lo_vendor_cad.py),
        # a banjo in each of its M8 x 1.25 ports under its back (Parker 34982-8-4 on a 3 mm spacer and an M8 x 1.25 x 20
        # bolt: 20 mm deep, the barbs 9 under the back so the 1/4 in. Push-Lok hose, Ø12.7, clears it), on a 28 mm stand
        # (MK-31) so its top stays under the cover-slide holder; the calorimetric check (L9): a thermocouple
        # tee in each line and the flowmeter in the return, outside the box on the bench in front of the PC, both lines
        # leaving toward the bench's front edge for the water (#493: the building-water loop L10w, or the chiller L10 if
        # Facilities refuses it). The lines at their OD, each bend at Parker's
        # minimum radius: 1/4 in. Push-Lok (Ø12.7, R 65) to a 1/4 x 3/8 reducer in the box, 3/8 in. (Ø15.9, R 75) on;
        # the reducer (its barbs in the hoses, its collar within the 3/8 in. OD) isn't drawn
        E = LO.EKS
        zd = L["deck_top"] + E["stand"][1] + E["stand"][2]                    # the dump's back face
        dm = LO.eksma_990_0820()
        add("Water-cooled beam dump, 1 kW (EKSMA 990-0820 = Standa 10BDWC01-2, from the maker's CAD)",
            dm["body"].translate(V(0, 0, zd)), C["black"], "L9", "cassette")
        add("Dump banjos, Parker 34982-8-4 on 3 mm spacers and M8 x 1.25 x 20 banjo bolts (Stafford M8x1.25-SBBP), "
            "in its ports", dm["barbs"].translate(V(0, 0, zd)), C["ss"], "L9", "cassette")
        add("Dump stand (MK-31)", LO.dump_stand().translate(V(0, 0, zd)), C["alu"], "MK-31", "cassette")
        xw = xc + P["box_out"][0] / 2                                         # the box's right wall (outside)
        (_, od4, R4), (_, od6, R6) = LO.PUSHLOK["-4"], LO.PUSHLOK["-6"]       # 1/4 and 3/8 in. Push-Lok: OD, min bend R
        zh = zd + LO._banjo_z()[1]                                            # the barbs' level
        zs, zr = zb + 40.0, zb + 75.0                                         # the supply and return runs on the bench
        xs_, xr_ = xw + 95.0, xw + 145.0                                       # their drops (x)
        xq, yr = 100.0, 115.0                       # the 1/4 x 3/8 reducers (x, in the box) and the return's run (y)
        t0, t1 = (V(*LO.banjo_tip(bx)) + V(0, 0, zd) for bx in E["barb"])     # the banjos' barb ends (axis, +30)
        runs = [LO.filleted_path([t1.toTuple(), (xq, 0, zh)], [], od4 / 2),                          # supply, 1/4 in.
                LO.filleted_path([(xq, 0, zh), (xs_, 0, zh), (xs_, 0, zs), (xs_, -280, zs)], [R6, R6], od6 / 2),
                LO.filleted_path([t0.toTuple(), (0, yr, zh), (xq, yr, zh)], [R4], od4 / 2),          # return, 1/4 in.
                LO.filleted_path([(xq, yr, zh), (xr_, yr, zh), (xr_, yr, zr), (xr_, -280, zr)], [R6, R6], od6 / 2)]
        yts, ytr, yfm = -135.0, -20.0, -150.0                 # the supply's tee, the return's tee and flowmeter (y)
        w = comp([h.translate(V(0, 0, zd)) for h in LO.banjo_hoses()] + [r[0] for r in runs])   # the hoses' ends too
        w = w.cut(*[box(x - 20, x + 20, y - h, y + h, z - 20, z + 20)                # each hose ends on its barb
                    for x, y, z, h in ((xs_, yts, zs, LO.inline_bare("tee")), (xr_, ytr, zr, LO.inline_bare("tee")),
                                       (xr_, yfm, zr, LO.inline_bare("flow")))])
        add("Dump water lines", w, C["water"], "L9", "cassette")
        fm = LO.place(LO.flowmeter(), (xr_, yfm, zr), (0, -1, 0), (1, 0, 0))  # 121 long with its barbs
        add("Flowmeter, 0.5-5 L/min, Gems FT-110 173931 on two Parker 126HBL-6-6 barbs, in the dump's return line", fm,
            C["blue"], "L9", "cassette")
        tees = comp([LO.place(LO.tc_tee(), (xs_, yts, zs), (0, -1, 0), (1, 0, 0)),         # in (supply)
                     LO.place(LO.tc_tee(), (xr_, ytr, zr), (0, -1, 0), (1, 0, 0))])         # out (return)
        add("Thermocouple tees, Parker 2203P-4 on two 125HBL-6-4 barbs, an Omega TC-T-NPT-U-72 probe in each, in and out",
            tees, C["ss"], "L9", "cassette")
        if monitoring:        # L9b: the laser's step response off the dump's scatter (mon_parts.py, issue 353)
            rows, _ = MOP.step_fixture_parts((0.0, 0.0, L["deck_top"] + 50.0 - MOP.STEPFIX["below"]), L["deck_top"])
            for nm, sh, ck, pid, op in rows:
                add(nm, sh, C[ck], pid, "monitoring", opacity=op)

    # ---------------- enclosure: the box (S2, FT-0, FT-1): Saginaw SCE-16EL1208SSLP lid-up ----------------
    bx, by, bz = P["box_in"]
    t = P["box_t"]
    x0, x1, y0, y1 = xc - bx / 2, xc + bx / 2, yc - by / 2, yc + by / 2
    cam = camera_geometry(state, bed) if (monitoring and mon("MON1")) else None
    lights = light_geometry(state) if (monitoring and mon("MON2")) else {}
    if has_box:
        z0 = L["floor_top"]
        sag = EFS.saginaw_16el1208sslp(EFS.LATCHES, EFS.KEEP_STUDS)   # #350: Saginaw's STEP, vendor/enclosure-frame
        T = V(xc, yc, z0)
        body = sag["body"].translate(T)
        body = body.cut(cyl(10.0, (0, 0, z0 - t - 1), "z", t + 2))                      # rod hole
        g_ = P["gland_screw"]
        for gx in (-g_, g_):
            for gy in (-g_, g_):
                body = body.cut(cyl(2.75, (gx, gy, z0 - t - 1), "z", t + 2))            # gland screws (M5), inside its face seal
        for c__ in GV.box_hole_cuts(x0, x1, y1, t):     # #351: bulkheads, 3/8 in. feed (left), 1/2 in. exhaust (right,
            body = body.cut(c__)                         # back), at Brennan's hole sizes
        for gx, gz in (MP.M8_GLAND_XZ, (P["lead_x"], -10.0)):
            body = body.cut(cyl(8.0, (gx, y1 - 1, gz), "y", t + 2))                      # M16 cable glands
        body = body.cut(cyl(MOP.SWG["hole"] / 2, (110.0, y1 - 1, 30.0), "y", t + 2))      # air TC's union, 13/64 in.
        zdg_ = L["deck_top"] + 19.0                      # #363 (#357's note): the S2 dump's two 3/8 in. water lines
        for gy_ in DUMP_GLAND_Y:                          # leave through the right wall in M25 glands (Ø25.5 holes)
            body = body.cut(cyl(12.75, (x1 - 1, gy_, zdg_), "x", t + 2))
        # (x 110, not 40: #352's fan bracket is at x 40, and there a 6 in. probe would cross the fan; #363's merge)
        for k, lg in lights.items():                                                     # light ports
            body = body.cut(cyl(14.0, lg["port_in"], lg["n"], t + 2))
        add("Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. (body)", body, C["ss"], "E1", "enclosure", opacity=0.35)
        dg_ = []                                     # #363: the dump's water-line glands, right wall (E8)
        for gy_ in DUMP_GLAND_Y:
            g1_ = comp([cyl(16.5, (x1 + t, gy_, zdg_), "x", 22.0), cyl(12.5, (x1 - 8.0, gy_, zdg_), "x", t + 8.0),
                        cyl(18.0, (x1 - 6.0, gy_, zdg_), "x", 6.0)])
            dg_.append(g1_.cut(cyl(8.1, (x1 - 9.0, gy_, zdg_), "x", t + 32.0)) if state == "S2" else g1_)
        add("Dump water-line glands, 2 x M25 x 1.5 IP68 (13-18 mm), right wall: " + (
            "the 3/8 in. lines through them" if state == "S2" else "closed with M25 blanking plugs (FT-0 on)"),
            comp(dg_), C["black"], "E8", "enclosure")
        add("Poured-in-place door gasket", sag["gasket"].translate(T), C["rubber"], "E1", "enclosure")
        door = sag["door"].translate(T).cut(cyl(P["win_t3"]["door_bore_r"], (wx, wy, L["roof_in"] - 12), "z", 30))
        if cam:
            door = door.cut(cyl(14.0, (cam["W"][0], cam["W"][1], L["roof_in"] - 12), "z", 30))
        add("Box door (the lid): window bore, camera port", door, C["ss"], "E1", "enclosure", opacity=0.35)
        # #350: Saginaw's latch would sit under the window stack; two of it, moved to the door's front corners
        add("Quarter-turn latches SCE-DLSBB (2, moved to the door's corners): bezel, insert, nut, spring",
            sag["latch_body"].translate(T), C["ss_dark"], "E1", "enclosure")
        add("Quarter-turn latch cams (2, under the flange)", sag["latch_cam"].translate(T), C["ss_dark"], "E1",
            "enclosure")
        add("Concealed hinges SCE-3918SS (2)", sag["hinges"].translate(T), C["ss_dark"], "E1", "enclosure")
        add("Concealed hinges' L-pins (2)", sag["hinge_pins"].translate(T), C["ss"], "E1", "enclosure")
        add("Concealed hinges' screws (4)", sag["hinge_screws"].translate(T), C["ss_dark"], "E1", "enclosure")
        add("Panel studs: 3/8-16 collar studs, the front 2 (the back 2 cut off flush: under the stage's ends)",
            sag["studs"].translate(T), C["ss_dark"], "E1", "enclosure")
        add("Saginaw ground stud on the hinge wall, 1/4 in.", sag["ground_stud_wall"].translate(T), C["ss_dark"], "E1",
            "enclosure")
        add("Box door ground stud, 1/4 in.", sag["ground_stud_door"].translate(T), C["ss_dark"], "E1", "enclosure")
        add("Box door label, 2 x 3 in. (inside)", sag["label"].translate(T), C["white"], "E1", "enclosure")
        for n_, s_, c_, pid_, g_ in EFP.box_mounting(xc, yc, z0, L["under"]):     # #350: the box held on the rails
            add(n_, s_, C[c_], pid_, g_)
        # the deck on the panel studs (#350: 3/8-16 collar studs, the collar's top 12.7 off the floor, so 2.7 over the
        # 10 mm deck): the deck is cleared Ø18 over the front two (the collar is Ø15.87) and held by a stepped clamp cup
        # and a nut on each
        sx_, sy_ = EFS.S["studs"][1] / 2, EFS.S["studs"][0] / 2
        zc_ = z0 + EFS.S["stud"][1] + EFS.S["stud"][3]                                   # the collar's top
        cups, nuts = [], []
        for a in (-1, 1):
            for b_ in (-1,):
                p_ = (xc + a * sx_, yc + b_ * sy_)
                cups.append(cyl(15.0, (*p_, L["deck_top"]), "z", zc_ + 3.0 - L["deck_top"]).cut(
                    cyl(9.0, (*p_, L["deck_top"] - 1), "z", zc_ - L["deck_top"] + 1.1)).cut(
                    cyl(5.0, (*p_, zc_), "z", 4.0)))
                nuts.append(cq.Workplane("XY").polygon(6, 16.5).extrude(8.4).val().translate(V(*p_, zc_ + 3.0)).cut(
                    cyl(4.76, (*p_, zc_ + 2.9), "z", 8.6)))
        add("Deck clamp cups on the front panel studs (2, our turned 6061)", comp(cups), C["alu_dark"], "MK-01",
            "cassette")
        add("Stud nuts, 3/8-16 (2)", comp(nuts), C["ss_dark"], "MK-01", "cassette")
        # window stack on the thin door: inner clamp ring under it
        W3 = P["win_t3"]
        add(f"Inner clamp ring, Ø{2 * W3['ring_or']:g} (MK-02)",
            tube(W3["ring_or"], W3["ring_ir"], (wx, wy, L["roof_in"] - 6), "z", 6), C["alu"], "MK-02", "enclosure")
        win_ring_z = L["roof_out"]
    else:
        win_ring_z = L["roof_out"] if cube else None

    # ---------------- enclosure: the cube (FT-1V) ----------------
    if cube:
        # #350: Ideal Vacuum's STEP files (vendor/enclosure-frame/ef_cube.py, ef_parts.py): the frame P107540, six
        # plates P108171 (a 7.62 flange, a 7.62 boss inside, grips and corner bosses 7.62 proud outside), the O-rings
        # and screws, the door's two hinges P106868 on its left edge and four quick knobs P107936, KF-25 U-clamps P108102
        F, pt, bs = P["cube_frame"], P["cube_plate_t"], P["cube_boss"]
        cz = L["cube_c"]
        holes = dict(top=[(wx - xc, wy - yc, 26.5)], bottom=[(-xc, yc, 10.0)])
        tilted = dict(top=[(cam["W"], cam["u"], 13.0)] if cam else [],
                      front=[(lights["MON3"]["port_in"], lights["MON3"]["u"], 12.0)] if "MON3" in lights else [],
                      left=[(lights["MON2"]["port_in"], lights["MON2"]["u"], 12.0)] if "MON2" in lights else [])
        # KF-25 ports in each plate's own (u, v) (ef_parts.cube_parts; left: (z, y), right: (-z, y), back: (x, -z) from
        # the cube's centre), where #351's lines need them (#363's merge): left = the pump (y -5) and the PVG-500 (y -85)
        # at z -103, below the left brace and MON2's light (gv_model.cube_left_ports); right = argon in and exhaust on
        # the lines' own axes (gv_model.cube_right_ports); back = the two electrical feedthroughs at x -+60, z -60
        kf = dict(left=[(z_ - cz, y_ - yc) for (y_, z_) in GV.cube_left_ports(yc, cz)],
                  right=[(-(z_ - cz), y_ - yc) for (y_, z_) in GV.cube_right_ports(zbed)],
                  back=[(-60.0, 60.0), (60.0, 60.0)])
        for n_, s_, c_, pid_, g_, op_ in EFP.cube_parts((xc, yc, cz), holes, kf, P["cube_mills"], tilted, _place_axis,
                                                         flat=("top",)):
            add(n_, s_, C[c_], pid_, g_, opacity=op_)
        # #351: the pump, its valve and bellows, the gauge and the feedthroughs: gv_model.cube_outside (below)
        # deck screws into the bottom plate (blind tapped)
        dsc = [cyl(5.0, (xc + a * 112.0, yc + b_ * 92.1, L["deck_top"]), "z", 6.0) for a in (-1, 1) for b_ in (-1, 1)]
        add("Deck screws into the bottom plate, M6 (4)", comp(dsc), C["ss_dark"], "MK-14", "cassette")

    # ---------------- window stack (S2 on) ----------------
    # box: the Ø100 stack for the T3 plate (Edmund #29-606 window, Ø92 cover-slide holder, Ø88 beam tube); cube (FT-1V):
    # the Ø50.8 stack. Each is centred on the beam footprint at its height (window_centre, cs_centre, tube_centre).
    if win_ring_z is not None:
        z = win_ring_z
        tx, ty = tube_centre(state)
        csx, csy = cs_centre(state)
        if cube:
            ro, ri, sp_r, sp_h = 50.0, 22.0, P["tube_spigot"][0], P["tube_spigot"][1]
            ring = tube(ro, ri, (wx, wy, z), "z", 10).cut(cyl(P["window_d"] / 2 + 0.25, (wx, wy, z + 2), "z", 9))
            add("Window ring (MK-02)", ring, C["alu"], "MK-02", "enclosure")
            add("Window, Ø50.8 x 9.53 fused silica, 1064 V-coat", cyl(P["window_d"] / 2, (wx, wy, z + 2), "z",
                                                                       P["window_t"]), C["glass"], "L8", "enclosure",
                opacity=0.5)
            zf = z + 10                                                          # flange bottom
            fl_ = tube(ro, ri, (wx, wy, zf), "z", 6).cut(cyl(P["window_d"] / 2 + 0.25, (wx, wy, zf - 0.1), "z", 1.8))
            r_scr, n_scr = 40.0, 6
            tube_ro, tube_ri = 30.0, 27.0
            cs_ri, cs_ro, sl_r, sl_t = P["cs_id"] / 2, 35.0, 25.0, 1.0
            cs_name, sl_name = "Cover-slide holder, Ø44 opening (MK-02)", "Cover slide, Ø50 x 1 mm"
        else:
            W3 = P["win_t3"]
            wd, wt = W3["window"]
            ro, ri = W3["ring_or"], W3["ring_ir"]
            sp_r, sp_h = W3["spigot"]
            hr = wt + 2.5                                                        # ring height: 2 mm seat + window + 0.5
            ring = tube(ro, ri, (wx, wy, z), "z", hr).cut(cyl(wd / 2 + 0.25, (wx, wy, z + 2), "z", hr))
            add("Window ring, Ø100 seat (MK-02)", ring, C["alu"], "MK-02", "enclosure")
            add("Window, Ø100 x 5 fused silica, broadband NIR II (Edmund #29-606)", cyl(wd / 2, (wx, wy, z + 2), "z", wt),
                C["glass"], "L8b", "enclosure", opacity=0.5)
            zf = z + hr
            fl_ = cyl(ro, (wx, wy, zf), "z", 6).cut(cyl(W3["flange_ir"], (tx, ty, zf - 0.1), "z", 6.2))  # Ø88 about the tube
            r_scr, n_scr = W3["screws"][0], W3["screws"][1]
            tube_ro, tube_ri = W3["tube_or"], W3["tube_ir"]
            sl_d, sl_t = W3["slide"]
            cs_ri, cs_ro, sl_r = W3["cs_id"] / 2, W3["cs_or"], sl_d / 2
            cs_name = f"Cover-slide holder, Ø{W3['cs_id']:g} opening (MK-02)"
            sl_name = f"Cover slide, Ø{sl_d:g} x {sl_t:g} mm (Ø4 in.)"
        sp_lo = P["tube_spigot"] if cube else P["win_t3"]["spigot_lo"]
        fl_ = fl_.fuse(tube(sp_lo[0], sp_lo[0] - 1.5, (tx, ty, zf + 6), "z", sp_lo[1]))   # spigot inside the tube's lower end
        add("Window retaining flange (MK-02)", fl_, C["alu"], "MK-02", "enclosure")
        # flat-head screws countersunk flush in the flange, so the beam tube's half-shells slide off over them
        (c0, c1, chh), msz = ((2.2, 4.1, 2.3), "M4") if cube else (P["win_t3"]["screws"][2], P["win_t3"]["screws"][3])
        scr = [cq.Solid.makeCone(c0, c1, chh, V(wx + r_scr * math.cos(2 * math.pi * k / n_scr),
                                                wy + r_scr * math.sin(2 * math.pi * k / n_scr), zf + 6 - chh), V(0, 0, 1))
               for k in range(n_scr)]
        add(f"Window-stack screws, {msz} x 12 flat head, flush ({n_scr})", comp(scr), C["ss_dark"], "MK-02", "enclosure")
        # cover slide ~130 mm above the bed in both enclosures (process worker: a sooted slide defocuses ~4x less there
        # than under the cube's top plate), held in a ring centred on the beam footprint at that height
        zs = L["dz"] + P["cs_z"]                                                # slide's lower face
        cs_top = L["roof_in"] - 6.0 if has_box else zs + 10.0
        if cube:
            dtx, dty = P["cs_drop_c"]
            drop = tube(32, 27, (dtx, dty, cs_top), "z", L["roof_in"] - cs_top).fuse(
                tube(45, 27, (dtx, dty, L["roof_in"] - 5), "z", 5))
            add("Cover-slide drop tube from the top plate (MK-02)", drop, C["alu"], "MK-02", "enclosure")
        holder = tube(cs_ro, cs_ri, (csx, csy, zs - 4.5), "z", cs_top - (zs - 4.5)).cut(
            cyl(sl_r + 0.3, (csx, csy, zs - 0.1), "z", sl_t + 0.2))
        holder = holder.cut(box(csx, csx + cs_ro + 5, csy - sl_r - 0.3, csy + sl_r + 0.3, zs - 0.1,
                                zs + sl_t + 0.1))                               # slide goes in from +x
        add(cs_name, holder, C["alu"], "MK-02", "enclosure")
        add(sl_name, cyl(sl_r, (csx, csy, zs), "z", sl_t), C["glass"], "L8" if cube else "L8b", "enclosure", opacity=0.5)
        # beam tube in two parts (fixes round 1's captive tube): a collar clamped on the lens body with a floor ring,
        # and a centre section split lengthwise (in the y-z plane) in two half-shells held by 2 toggle clamps. The
        # section butts on the window flange below and the collar's floor ring above, and both ends overlap a 3 mm
        # spigot INSIDE its bore (light-tight, and nothing outside it), so each half-shell comes off sideways (+-x)
        # with no lift; then the door opens (ft_checks: tube_removal, door_swing)
        t0 = zf + 6
        lb = L["lens_bot"]
        col_ir = tube_ri if cube else P["win_t3"]["collar_ir"]
        col = tube(68, P["lens_d"] / 2 + 0.7, (lax, lay, lb - 4), "z", 34).fuse(
            cyl(68, (lax, lay, lb - 10), "z", 6).cut(cyl(col_ir, (tx, ty, lb - 11), "z", 8)))
        col = col.fuse(tube(sp_r, min(sp_r - 1.5, col_ir), (tx, ty, lb - 10 - sp_h), "z", sp_h))   # spigot inside the upper end
        add("Beam-tube lens collar, clamped on the lens (MK-10)", col, C["alu_dark"], "MK-10", "enclosure", opacity=0.7)
        cs_len = (lb - 10) - t0
        ctr = tube(tube_ro, tube_ri, (tx, ty, t0), "z", cs_len)
        if not cube:                                                     # the counterbore over the flange's Ø91 spigot
            cbr, cbd = P["win_t3"]["tube_cb"]
            ctr = ctr.cut(cyl(cbr, (tx, ty, t0 - 0.1), "z", cbd + 0.1))
        add("Beam tube centre section, split, long (MK-10)" if not cube else "Beam tube centre section, split, short (MK-10)",
            ctr, C["alu_dark"], "MK-10", "enclosure", opacity=0.7)
        add("Beam-tube interlock switch: Omron D4NS-2CF tongue switch on the collar (S5, envelope est.)",
            box(lax + 68, lax + 92, lay - 10, lay + 10, lb - 2, lb + 16), C["yellow"], "S5", "safety")
        if monitoring and mon("MON6"):                  # Labfacility XE-3450-001 patches (mon_parts.py, issue 353)
            tcs = [MOP.patch_on((tx, ty, t0 + cs_len / 2), (0, 0, 1), (1, 0, 0), tube_ro),    # wrapped: 40 round, 13 along
                   MOP.patch_on((wx, wy, z + 0.5 + MOP.PATCH["W"] / 2), (0, 0, 1), (0, -1, 0), ro)]
            add("Surface thermocouples: beam tube, window ring (MON6)", comp([t[0] for t in tcs]), C["silicone"], "MON6",
                "monitoring")
            leads, plugs, _ = MOP.patch_leads((wx, wy, z, ro), zf + 6, (tx, ty, t0 + cs_len / 2, tube_ro), tcs)
            add("Surface thermocouples' leads, PFA twin-twist Ø1.0 (MON6)", comp(leads), C["green"], "MON6", "monitoring")
            add("Surface thermocouples' miniature plugs, Labfacility IM-K-M (MON6)", comp(plugs), C["green"], "MON6",
                "monitoring")

    # ---------------- cassette (FT-0 on) ----------------
    if has_cassette:
        z0 = L["floor_top"] + P["deck_t"]                                  # deck top
        zb0 = z0 + P["so_l"]                                               # well block bottom
        zt = zbed + pz                                                     # substrate top (moves with pz)
        hp_z0 = zt - P["sub_t"] - P["hp_t"]
        gw_, gd_ = P["lead_groove"]
        x_wall_in = x0 if has_box else (xc - P["cube_in"] / 2)
        x_wall_out = x1 if has_box else (xc + P["cube_in"] / 2)
        y_back = (y1 - 2) if has_box else (yc + P["cube_in"] / 2 - 4)
        z_back = -10.0 if has_box else (L["cube_c"] - 60)
        tc_on = monitoring and mon("MON6")
        if bed == "t3":
            notch_a = _cassette_t3(add, L, zbed, z0, zb0, zt, hp_z0, x_wall_in, x_wall_out, y_back, z_back, tc_on)
        else:
            bw_, bd_, bh_ = P["well"]
            sos = [cyl(P["so_d"] / 2, (sx_, sy_, z0), "z", P["so_l"]) for sx_ in (-P["so_xy"], P["so_xy"])
                   for sy_ in (-P["so_xy"], P["so_xy"])]
            add("Macor standoffs under the well block (4)", comp(sos), C["macor"], "H4", "cassette")
            blk = box(-bw_ / 2, bw_ / 2, -bd_ / 2, bd_ / 2, zb0, zbed).cut(cyl(P["bore"] / 2, (0, 0, zb0 - 1), "z", bh_ + 2))
            blk = blk.cut(box(P["ovf_x"][0], P["ovf_x"][1], -P["ovf_y"], P["ovf_y"], zb0 - 1, zbed + 1))
            hd_, hdep = P["heater_hole"]
            for sy_ in P["blk_heaters"]:
                blk = blk.cut(cyl(hd_ / 2, (-bw_ / 2 - 1, sy_, zb0 + bh_ / 2), "x", hdep + 1))
            blk = blk.cut(cyl(0.8, (-bw_ / 2 - 1, 0.0, zbed - 8.0), "x", 16))          # TC hole from -x, with the heaters
            add("Well block, Ø40.00 bore (MK-03)", blk, C["hot"], "MK-03", "cassette")
            if has_stages:
                hs = [cyl(P["heater_d"] / 2, (-bw_ / 2 - 0.5, sy_, zb0 + bh_ / 2), "x", P["heater_l"])
                      for sy_ in P["blk_heaters"]]
                add("Well-block heaters, 4 x Ø6 x 20, 50 W", comp(hs), C["copper"], "H1", "cassette")
            if bed == "d40":
                # plate stack: substrate on the heater plate on the rod (moves with pz)
                sub = cyl(P["plate_d"] / 2, (0, 0, zt - P["sub_t"]), "z", P["sub_t"])
                for k in range(3):
                    a = math.radians(90 + 120 * k)
                    p_ = (17.1 * math.cos(a), 17.1 * math.sin(a))
                    sub = sub.cut(cyl(1.1, (p_[0], p_[1], zt - P["sub_t"] - 1), "z", P["sub_t"] + 2))
                    sub = sub.cut(cq.Solid.makeCone(1.1, 2.1, 1.0, V(p_[0], p_[1], zt - 1.0), V(0, 0, 1)))
                add("Substrate disc Ø39.8 x 6 (MK-05)", sub, C["sub"], "MK-05", "cassette", "piston")
                hpl = cyl(P["plate_d"] / 2, (0, 0, hp_z0), "z", P["hp_t"])
                hpl = hpl.cut(tube(P["plate_d"] / 2 + 1, P["plate_d"] / 2 - P["rope"], (0, 0, zt - P["sub_t"] - 7), "z",
                                   P["rope"]))
                hpl = hpl.cut(cyl(P["rod_od"] / 2 + 0.05, (0, 0, hp_z0 - 1), "z", P["socket"] + 1))
                for k in range(3):
                    a = math.radians(30 + 120 * k)
                    p_ = (P["heater_r"] * math.cos(a), P["heater_r"] * math.sin(a))
                    r_, dep_ = (P["heater_hole"][0] / 2, P["heater_hole"][1]) if k < 2 else (0.8, P["heater_hole"][1])
                    hpl = hpl.cut(cyl(r_, (p_[0], p_[1], hp_z0 - 1), "z", dep_ + 1))
                    # lead groove from the hole to the socket along the radius, in the underside
                    g = box(0, P["heater_r"], -gw_ / 2, gw_ / 2, hp_z0 - 1, hp_z0 + gd_).rotate(V(0, 0, 0), V(0, 0, 1),
                                                                                             30 + 120 * k)
                    hpl = hpl.cut(g)
                add(f"Heater plate Ø39.8 x {P['hp_t']:g} (MK-04)", hpl, C["hot"], "MK-04", "cassette", "piston")
                rope = tube(P["plate_d"] / 2 + 0.08, P["plate_d"] / 2 - P["rope"], (0, 0, zt - P["sub_t"] - 7), "z",
                            P["rope"])
                add("Fibreglass rope wiper", rope, C["white"], "H4", "cassette", "piston")
                ph = []
                for k in range(2):
                    a = math.radians(30 + 120 * k)
                    ph.append(cyl(P["heater_d"] / 2, (P["heater_r"] * math.cos(a), P["heater_r"] * math.sin(a),
                                                      hp_z0 + 0.5), "z", P["heater_l"]))
                add("Plate heaters, 2 x Ø6 x 20, 50 W", comp(ph), C["copper"], "H1", "cassette", "piston")
                if tc_on:
                    a = math.radians(270.0)
                    tc = cyl(0.79, (P["heater_r"] * math.cos(a), P["heater_r"] * math.sin(a), hp_z0 + 0.5), "z",
                             P["heater_l"])
                    add("Plate thermocouple, 1/16 in. type K (MON6)", tc, C["mon"], "MON6", "monitoring", "piston")
                notch_a = [30.0 + 120.0 * k for k in range(3)]
            else:                                                              # 'd25': the Ø25 sleeve in the Ø40 well
                _plate_d25(add, L, zbed, zb0, zt, hp_z0, tc_on)
                notch_a = []
            if tc_on:
                tcb = cyl(0.79, (-bw_ / 2 - 6, 0.0, zbed - 8.0), "x", 21)                 # from the -x face, 15 deep
                add("Well-block thermocouple, 1/16 in. type K (MON6)", tcb, C["mon"], "MON6", "monitoring")
            # overflow cup (in the deck pocket, on the floor)
            cup = box(P["ovf_x"][0] - 0.5, P["ovf_x"][1] + 0.5, -24, 24, L["floor_top"], zb0 - 1.0)
            cup = cup.cut(box(P["ovf_x"][0], P["ovf_x"][1], -23.5, 23.5, L["floor_top"] + 1, zb0))
            add("Overflow cup (MK-16)", cup, C["ss"], "MK-16", "cassette")
            # gas: slot nozzle (front) and exhaust collector (back) on the block top
            sw, sh_ = P["nozzle_slot"]
            nz = box(-27.5, 27.5, -46, -27, zbed, zbed + 8).cut(box(-sw / 2, sw / 2, -28, -26.5, zbed + 2, zbed + 2 + sh_))
            nz = nz.fuse(cyl(5, (0, -46, zbed + 4), "-y", 6))
            nz = nz.cut(cyl(3.2, (0, -53, zbed + 4), "y", 7))                # #351: the 1/4 in. feed tube's socket
            add("Slot nozzle 45 x 4 mm (MK-11)", nz, C["ss"], "MK-11", "gas")
            ex = box(-30, 30, 27, 40, zbed, zbed + 10).cut(box(-25, 25, 26.5, 28, zbed + 2, zbed + 8))
            add("Exhaust collector (MK-11)", ex, C["ss"], "MK-11", "gas")
            if has_box:                                    # #351: gv_model.d40_inside / cube_inside
                _, bf_, b1_, b2_ = GV.box_bulkheads(x_wall_in, x_wall_out, y_back + 2.0, P["box_t"])
                _gv_add(add, GV.d40_inside(zbed, bf_, b1_, b2_))
            else:
                _gv_add(add, GV.cube_inside(zbed, _cube_kf_x(xc))[0])
            if state == "FT-0":
                # a straight ground bar that rides on the block top between the nozzle and the collector (54 mm apart);
                # the layer depth is set by the plate's recess under the block top (shims under the FT-0 collar)
                sw2, st2, sh2 = P["spreader"]
                xa = P["spreader_x"]                                       # parked at +x, out of MON2's light from -x
                app = box(xa, xa + st2, -sw2 / 2, sw2 / 2, zbed, zbed + sh2 - 8).fuse(
                    box(xa + 2, xa + st2 - 2, -sw2 / 2 + 4, sw2 / 2 - 4, zbed + sh2 - 8, zbed + sh2))
                add("FT-0 spreader bar, 48 mm, ground edge, parked (M4)", app, C["ss_dark"], "M4", "cassette")
            # well-block heater and TC leads: out along -x, over the stage's motor end, to the back wall / feedthrough
            xl = P["lead_x"] if has_box else -85.0
            wl = polyline_pipe([(-bw_ / 2 - 2, 0, zb0 + bh_ / 2), (xl, 0, zb0 + bh_ / 2), (xl, 30, zbed - 10),
                                (xl, 150, zbed - 10), (xl, y_back, z_back)], 3.0)
            add("Well-block heater and TC leads", wl, C["cable"], "H3", "cassette")
        # rod: thin-wall tube from the socket down through the deck, floor and gland; leads run inside it to a potted plug
        rod_vis = L["rod_vis"]
        rod_top = hp_z0 + P["socket"]
        rod_bot = hp_z0 - rod_vis
        rod = tube(P["rod_od"] / 2, P["rod_od"] / 2 - P["rod_wall"], (0, 0, rod_bot), "z", rod_top - rod_bot)
        for a_ in notch_a:                                                    # lead notches at the rod's top
            rod = rod.cut(box(P["rod_od"] / 2 - 2, P["rod_od"] / 2 + 1, -gw_ / 2, gw_ / 2, hp_z0 - 1, hp_z0 + gd_).rotate(
                V(0, 0, 0), V(0, 0, 1), a_))
        add("Piston rod, long, for the cube (MK-06)" if cube else "Piston rod (MK-06)", rod, C["ss"], "MK-06", "drive",
            "piston")
        plug = cyl(P["rod_od"] / 2 - P["rod_wall"], (0, 0, rod_bot), "z", P["plug_l"])
        add("Potted lead plug, vacuum epoxy (MK-06)", plug, C["epoxy"], "MK-06", "drive", "piston")
        gl = box(-30, 30, -30, 30, L["gland_bot"], L["under"]).cut(cyl(P["rod_od"] / 2 + 0.1, (0, 0, L["gland_bot"] - 1),
                                                                         "z", P["gland_t"] + 2))
        add("Rod gland plate, 2 O-rings (MK-07)", gl, C["ss_dark"], "MK-07", "drive")
        g_ = P["gland_screw"]
        gsc = [cyl(4.25, (gx, gy, L["gland_bot"]), "z", 5) for gx in (-g_, g_) for gy in (-g_, g_)]   # counterbored
        add("Gland screws M5 x 25 with bonded seals (4)", comp(gsc), C["ss_dark"], "MK-07", "drive")
        if state == "FT-0":
            coll = tube(15, P["rod_od"] / 2, (0, 0, z0), "z", 10).cut(box(-0.75, 0.75, 4, 16, z0 - 1, z0 + 11))
            add("FT-0 rod collar (MK-17)", coll, C["black"], "MK-17", "cassette")
            brk = box(-20, 20, -34, -30, rod_bot - 30, L["gland_bot"]).fuse(box(-20, 20, -54, -34, rod_bot - 30, rod_bot - 26))
            brk = brk.cut(box(-6, 6, -35, -29, rod_bot - 20, rod_bot - 6))                  # pigtail passes through
            add("FT-0 lead terminal bracket (MK-17)", brk, C["alu_dark"], "MK-17", "drive")
            add("Lead terminal block, 6-way pluggable", box(-15, 15, -52, -36, rod_bot - 26, rod_bot - 8), C["green"], "H2",
                "drive")
            pig = polyline_pipe([(0, 0, rod_bot), (0, 0, rod_bot - 8), (0, -20, rod_bot - 12), (0, -38, rod_bot - 14)], 2.5)
            add("Lead pigtail, 4 heater + 2 TC wires", pig, C["cable"], "H3", "drive")
        if has_box:
            gland = [cyl(11.0, (gx, y1 + t, gz), "y", 10)
                     for gx, gz in (MP.M8_GLAND_XZ, (P["lead_x"], -10.0))]
            add("IP68 cable glands M16 (2, back wall)", comp(gland), C["black"], "H3", "enclosure")
        if monitoring and mon("MON6") and has_box:      # Swagelok SS-100-61BT through the wall (mon_parts.py, issue 353)
            for nm, sh, ck, pid, op in MOP.box_air_parts((110.0, y1, 30.0), (0.0, -1.0, 0.0), t):   # x 110: #352
                add(nm, sh, C[ck], pid, "monitoring", opacity=op)

    # ---------------- recoater (FT-1: Zaber X-LSM150B; FT-1V: X-LSM100B) ----------------
    if has_stages:
        rc = rc_of(state)
        D = VEN.LSM_MODELS[rc["stage"]]
        z0 = L["deck_top"]
        yr, x0r, half = rc["y"], rc["x0"], rc["travel"] / 2
        fixed, car = VEN.zaber_x_lsm(rc["stage"], hx - x0r, parts=True)
        Tr = V(x0r, yr, z0)
        m1 = "M1d" if rc["stage"].startswith("X-LSM150") else "M1c"      # parts.csv: M1d X-LSM150B, M1c X-LSM100B
        add(f"Zaber {rc['stage']} recoater stage", fixed.translate(Tr), C["zaber"], m1, "recoater")
        add("X-LSM carriage", car.translate(Tr), C["zaber_top"], m1, "recoater", "recoater")
        car_top = z0 + P["rc_h"]
        if bed == "t3":                       # FT-1T3's hopper: 57 mm blade (the plate's 51 + 3 a side), ~120 cm3
            (hl, hw_, hh_), hy, vz, mk = T3["hopper"], T3["c"][1], T3["hopper_v"], "MK-28"
        else:                                 # the Ø40's hopper, swapped in with its block (46 mm blade)
            (hl, hw_, hh_), hy, vz, mk = P["hopper"], 0.0, P["hopper_v"], "MK-08"
        arm_z0 = zbed + hh_ - 8
        foot = box(hx - 20, hx + 20, yr - 22, yr + 18, car_top, car_top + 6)
        upr = box(hx - 20, hx + 20, yr - 22, yr - 14, car_top + 6, arm_z0 + 8)
        arm = box(hx - 8, hx + 8, hy + hw_ / 2, yr - 14, arm_z0, arm_z0 + 8)
        add(f"Carriage bracket and arm ({mk})", comp([foot, upr, arm]), C["alu"], mk, "recoater", "recoater")
        ext = half - P["rc_travel"] / 2                                     # 25.4 mm more each way on the X-LSM150B
        x_a, x_b = x0r - 78.0 - ext, x0r + 88.0 + ext
        sz = car_top + 8
        sh = box(x_a, x_b, yr - 25, yr + 25, sz, sz + 1)
        sh = sh.cut(box(x0r - half - 22, x0r + half + 22, yr - 24, yr - 12, sz - 1, sz + 2))
        sh = sh.fuse(box(x_a, x_b, yr - 26, yr - 25, z0, sz + 1))
        add("Stage shield (MK-12)", sh, C["ss"], "MK-12", "recoater", opacity=0.55)
        hop = (cq.Workplane("XZ").polyline([(-hl / 2, vz), (hl / 2, vz), (hl / 2, hh_), (-hl / 2, hh_)]).close()
               .extrude(hw_).val())
        xl, zl = (1.5, 2.0) if bed == "t3" else (P["hopper_slit"] / 2 + 0.8, P["hopper_lip_z"])   # #413: the Ø40's
        hop = hop.fuse(cq.Workplane("XZ").polyline([(-hl / 2, vz), (hl / 2, vz), (xl, zl), (-xl, zl)]).close()
                       .extrude(hw_).val())
        # a hollow V; its outlet a 1.5 mm slit (T3, and the Ø40's since #413: it was a 3.0 mm slot at z 2)
        xs_, zs_ = (0.75, 1.0) if bed == "t3" else (P["hopper_slit"] / 2, P["hopper_lip_z"])
        vin = [(-hl / 2 + 0.9, vz - 0.5), (hl / 2 - 0.9, vz - 0.5), (xs_, zs_), (-xs_, zs_)]
        hop = hop.cut(cq.Workplane("XZ").polyline(vin).close().extrude(hw_ - 1.6).val().translate(V(0, -0.8, 0)))
        hop = hop.cut(box(-hl / 2 + 0.8, hl / 2 - 0.8, -hw_ + 0.8, -0.8, vz - 1.0, hh_ + 1))
        hop = hop.translate(V(hx, hy + hw_ / 2, zbed))
        add(f"Hopper, {hl:g} x {hw_:g}, ~{'125' if bed == 't3' else '30'} cm3 ({mk})", hop, C["ss"], mk, "recoater",
            "recoater")
        cord = cyl(P["cord_d"] / 2, (hx - hl / 2 - 2.0, hy - hw_ / 2, zbed + P["cord_d"] / 2), "y", hw_)
        add(f"Silicone-cord blade, 3 mm, {hw_:g} long", cord, C["silicone"], "M3", "recoater", "recoater")
        zc1 = vz + 12.0 if bed == "t3" else 12.0         # MK-28c runs up wall A to z 42, screwed through it at z 36 (fab)
        clamp = box(hx - hl / 2 - 4, hx - hl / 2, hy - hw_ / 2, hy + hw_ / 2, zbed + P["cord_d"], zbed + zc1)
        add(f"Cord clamp ({mk})", clamp, C["ss_dark"], mk, "recoater", "recoater")
        if bed == "d25":                    # blocks the hopper's ends so it doses only the middle 30 mm (PR 339 §10.6)
            iw = D25["insert_w"]
            ins = [box(hx - hl / 2 + 1.0, hx + hl / 2 - 1.0, hy - hw_ / 2 + 0.8, hy - iw / 2, zbed + 7.0, zbed + 14.0),
                   box(hx - hl / 2 + 1.0, hx + hl / 2 - 1.0, hy + iw / 2, hy + hw_ / 2 - 0.8, zbed + 7.0, zbed + 14.0)]
            add(f"Hopper outlet insert, {iw:g} mm (MK-29)", comp(ins), C["ss_dark"], "MK-29", "recoater", "recoater")
        vib = cyl(5, (hx, hy + hw_ / 2 + 4, arm_z0 + 13), "y", 22)                  # on the arm's top face
        add("Vibration motor", vib, C["black"], "M3", "recoater", "recoater")
        # the stage's M8 cable from its side connector: to a gland in the back wall (box) or a KF feedthrough (cube)
        cx_ = x0r + D["conn_side"][0][0]
        cy_ = yr + D["conn_side"][0][2]
        if has_box:
            m8 = polyline_pipe([(cx_, cy_, z0 + 12.2), (cx_, cy_ + 12, z0 + 12.2), (-120.0, y1 - 8, z0 + 20.0),
                                (-120.0, y1 + t + 10, z0 + 20.0)], 2.5)
        else:
            m8 = polyline_pipe([(cx_, cy_, z0 + 12.2), (cx_, cy_ + 20, z0 + 12.2), (-88.0, yc + P["cube_in"] / 2 - 20,
                                L["cube_c"] - 60), (-88.0, yc + P["cube_in"] / 2 - 4, L["cube_c"] - 60)], 2.5)
        add("Recoater M8 data and power cable", m8, C["cable"], m1, "recoater")

    # ---------------- piston drive (FT-1, FT-1V) ----------------
    if has_stages:
        s = pz - P["pz_bot"]                                         # stage stroke 0..20
        zt = zbed + pz
        rod_bot = zt - P["sub_t"] - P["hp_t"] - L["rod_vis"]
        plat_top = rod_bot - P["rod_end_z"]
        # rod-end block (MK-15): clamp on the rod, a pocket where the potted plug's leads leave the rod, AE face at +x
        bh = P["blk_h"]
        blk = box(-32, 32, -20, 20, plat_top, plat_top + bh)
        blk = blk.cut(cyl(P["rod_od"] / 2 + 0.05, (0, 0, plat_top + 16), "z", bh))
        blk = blk.cut(box(-8, 8, -21, 8, plat_top + 4, plat_top + 16))               # lead pocket, open to -y
        blk = blk.cut(box(-0.75, 0.75, 0, 21, plat_top + 20, plat_top + bh + 1))     # clamp slit toward +y
        for a in (-1, 1):
            for b_ in (-1, 1):
                blk = blk.cut(cyl(3.3, (a * 25, b_ * 12.5, plat_top - 1), "z", bh + 2))
                blk = blk.cut(cyl(5.5, (a * 25, b_ * 12.5, plat_top + bh - 6.5), "z", 7))
        add("Rod-end block: clamp, lead pocket, AE face (MK-15)", blk, C["alu_dark"], "MK-15", "drive", "piston")
        add("Rod clamp screw M4", cyl(3.5, (32, 12, plat_top + 30), "x", 4), C["ss_dark"], "MK-15", "drive", "piston")
        tb = box(10, 30, -36, -20, plat_top + 2, plat_top + 26)
        nway = {"t3": 10, "d40": 6, "d25": 4}[bed]
        add(f"Lead terminal block, {nway}-way pluggable, on the rod-end block", tb, C["green"], "H2", "drive", "piston")
        pig = polyline_pipe([(0, 0, rod_bot), (0, 0, plat_top + 10), (0, -14, plat_top + 10), (6, -24, plat_top + 12),
                             (12, -28, plat_top + 14)], 2.5)
        nh = {"t3": 8, "d40": 4, "d25": 2}[bed]
        add(f"Lead pigtail, {nh} heater + 2 TC wires", pig, C["cable"], "H3", "drive", "piston")
        if monitoring and mon("MON5"):                 # R15I-AST and its hold-down (mon_parts.py, issue 353)
            rows, pe = MOP.ae_parts(32.0, -2.0, plat_top + 14.4, plat_top + bh)
            for nm, sh, ck, pid, op in rows:
                add(nm, sh, C[ck], pid, "monitoring", "piston", opacity=op)
            aec = polyline_pipe([(pe[0], pe[1] + 2.0, pe[2]), (pe[0], pe[1] - 12.0, pe[2] - 4.0),
                                 (80, -70, plat_top - 20), (95, -70, plat_top - 50)], MOP.RG58["od"] / 2)
            add("AE cable to the decoupler, RG58C/U (MON5)", aec, C["cable"], "MON5", "monitoring")
        hcab = polyline_pipe([(20, -36, plat_top + 14), (20, -60, plat_top + 6), (40, -85, plat_top - 30),
                              (60, -85, plat_top - 70)], 3.0)
        add("Heater and TC cable to the controller (H2)", hcab, C["cable"], "H2", "drive")
        if piston == "zaber":
            fixed, moving = VEN.zaber_x_vsr20a(s, parts=True)
            base = plat_top - P["vs_h"] - s
            rot = lambda sh_: sh_.rotate(V(0, 0, 0), V(0, 0, 1), 180).translate(V(0, 0, base))  # noqa: E731  housing to +y
            add("Zaber X-VSR20A-E01 piston stage", rot(fixed), C["zaber"], "M2", "drive")
            add("X-VSR20A platform", rot(moving), C["zaber_top"], "M2", "drive", "piston")
            bp = box(-90, 90, ry[0] - h, ry[1] + h, zb + 2 * h, zb + 2 * h + 10)
            riser = box(-32, 32, -32, 32, zb + 2 * h + 10, base)
            add("Piston-stage bracket plate and riser (MK-15)", comp([bp, riser]), C["alu"], "MK-15", "drive")
            bsc = [cyl(5.0, (a * 70, y_, zb + 2 * h + 10), "z", 6) for a in (-1, 1) for y_ in ry]
            add("Bracket-plate screws to the base rails, M6 (4)", comp(bsc), C["ss_dark"], "MK-15", "drive")
            vc = VEN.VSR["conn"]
            cxv, cyv = -(vc[0] + vc[1]) / 2, -(vc[2] + vc[3]) / 2               # after the 180 deg turn
            vcab = polyline_pipe([(cxv - 8, cyv, base + 13), (-90, cyv, base + 13), (-130, cyv - 30, base - 10),
                                  (-150, cyv - 60, zb + 2 * h + 12)], 2.5)
            add("X-VSR20A M8 cable", vcab, C["cable"], "M2", "drive")
        else:
            # Thorlabs MTS50/M-Z8 on end beside the rod: carriage faces -y, front end up; an L-arm carries the block
            fixed, car = VEN.thorlabs_mts50_z8(s, parts=True)
            y_cf = 32.0                                                       # carriage face
            oz = L["under"] - 2.0 - VEN.MTS["front"]                          # front end 2 mm under the enclosure
            pl = cq.Plane(origin=V(0, y_cf + VEN.MTS["h"], oz), xDir=V(0, 0, 1), normal=V(0, -1, 0))
            loc = cq.Location(pl)
            add("Thorlabs MTS50/M-Z8 piston stage, on end", fixed.moved(loc), C["thor"], "M2b", "drive")
            add("MTS50 carriage", car.moved(loc), C["alu_dark"], "M2b", "drive", "piston")
            zc_car = oz + VEN.MTS["car_home"] + s
            arm_v = box(-21.5, 21.5, y_cf - 8, y_cf, plat_top - 10, zc_car + 21.5)
            arm_h = box(-32, 32, -20, y_cf - 8, plat_top - 10, plat_top)
            add("MTS50 L-arm to the rod-end block (MK-15)", comp([arm_v, arm_h]), C["alu"], "MK-15", "drive", "piston")
            yb0 = y_cf + VEN.MTS["h"]
            twr = box(-30, 30, yb0, yb0 + 10, zb + 2 * h + 10, oz)
            bp = box(-90, 90, ry[0] - h, ry[1] + h, zb + 2 * h, zb + 2 * h + 10).cut(
                box(-24, 24, y_cf - 2, yb0 + 1, zb + 2 * h - 1, zb + 2 * h + 11))
            add("MTS50 tower plate and bracket plate (MK-15)", comp([twr, bp]), C["alu"], "MK-15", "drive")

    # ---------------- monitoring outside the enclosure (MON1-MON3, MON8) ----------------
    if cam:
        _add_camera(add, state, cam, has_box, L)
    for k, lg in lights.items():
        _add_light(add, k, lg, has_box)
    if monitoring and mon("MON8"):                     # PicoScope, closed-loop box, LED drivers (mon_parts.py)
        for nm, sh, ck, pid, op in MOP.bench_parts(zb):
            if (pid == "MON10" and not mon("MON10")) or (nm.startswith("LED drivers") and not mon("MON2")):
                continue
            add(nm, sh, C[ck], pid, "monitoring", opacity=op)

    # ---------------- gas, O2 and safety outside (FT-0 on for gas; S2 on for safety) ----------------
    if i_state >= STATES.index("S2"):
        add("Safety relay box: E-stop, key switch (S1)", box(330, 470, -330, -230, zb, zb + 70), C["yellow"], "S1",
            "safety")
        add("E-stop", cyl(18, (360, -280, zb + 70), "z", 22), C["red"], "S1", "safety")
        add("Key switch", cyl(10, (420, -280, zb + 70), "z", 14), C["black"], "S1", "safety")
        add("Emission lamp", cyl(14, (ux[1], ry[1], z_up_top), "z", 40), C["red"], "S1", "safety")
    if has_box:
        # one direct-opening switch per guard, its key on the door (#350: Omron's drawings, vendor/enclosure-frame)
        for n_, s_, c_, pid_, g_ in EFP.box_interlock(xc + 160, y0 - t, L["roof_out"]):
            add(n_, s_, C[c_], pid_, g_)
    if cube:
        for n_, s_, c_, pid_, g_ in EFP.cube_interlock((xc, yc, L["cube_c"])):
            add(n_, s_, C[c_], pid_, g_)
    if has_cassette:                                  # #351: the supply, panel, lines, exhaust train and vacuum train
        if has_box:
            _gv_add(add, GV.outside(state, zb, zbed, box_=(x0, x1, y1, t), loop=gas_loop))
        else:
            F_, pb_ = P["cube_frame"], P["cube_plate_t"] - P["cube_boss"]
            _gv_add(add, GV.outside(state, zb, zbed, cube_=dict(
                xs_r=_cube_kf_x(xc), xs_l=xc - F_ / 2 - pb_ - EFP.KF_STUB, ys_b=yc + F_ / 2 + pb_ + EFP.KF_STUB,
                kf_left=GV.cube_left_ports(yc, L["cube_c"]),
                kf_back=[(xc - 60, L["cube_c"] - 60), (xc + 60, L["cube_c"] - 60)])))
    if state == "FT-1":
        fx_ = x0 - t
        add("120 mm fan blowing on the enclosure", box(fx_ - 30, fx_ - 5, yc + 30, yc + 150, -50, 70), C["black"], "E4",
            "enclosure")
    if cube:
        fy_ = yc + P["cube_frame"] / 2 + P["cube_plate_t"] - P["cube_boss"]
        cz_ = L["cube_c"]
        add("120 mm fan blowing on the enclosure", box(xc - 60, xc + 60, fy_ + 5, fy_ + 30, cz_ - 5, cz_ + 115), C["black"],
            "E4", "enclosure")
    parts = MP.upgrade(parts, state, pz, hx, piston, monitoring, bed)      # #349: real parts for this subsystem
    import ft_electrical as FE                        # noqa: PLC0415  #352: the electrical parts as they are
    parts = FE.apply(parts, state, bed=bed, piston=piston, monitoring=monitoring)
    if doser and state == "FT-1" and bed == "t3":   # #363: FT-1's planned upgrade, the doser line (#354)
        import ft_doser as FD                          # noqa: PLC0415
        parts = FD.apply(parts, hx=hx, zbed=zbed, deck_top=L["deck_top"], yc3=T3["c"][1])
    if shutter and has_stages:                      # #413: the Ø40 hopper's backup outlet shutter (parts.csv M3s)
        import ft_shutter as FS                        # noqa: PLC0415
        parts = FS.apply(parts, hx=hx, zbed=zbed, bed=bed, open_=shutter == "open")
    if lid_open and has_box:
        parts = open_door(parts, state)
    return parts


# The box door (lid) and everything that rides on it; it turns about the concealed hinges (axis est.: the door's back
# top edge). Before it opens, the beam tube's centre section comes off (two half-shells, sideways).
DOOR_GROUP = ("Box door", "Window ring", "Window, ", "Window retaining flange", "Window-stack screws", "Inner clamp ring",
              "Cover-slide holder", "Cover slide", "Camera port", "Layer camera", "Camera post", "Quarter-turn latch",
              "Poured-in-place door gasket", "Lid interlock key")


def door_hinge(state="FT-1"):
    """(y, z) of the box door's hinge axis (along x): the concealed hinges' L-pins (#350: Saginaw's STEP)."""
    return P["deck_c"][1] + EFS.HINGE_PIN[0], levels(state)["floor_top"] + EFS.HINGE_PIN[1]


def open_door(parts, state="FT-1", deg=None):
    """The parts with the box door opened by deg (default P['door_open_deg'], the free angle from ft_checks) and the
    beam tube's centre section (and its surface thermocouple) taken off."""
    deg = P["door_open_deg"] if deg is None else deg
    yh, zh = door_hinge(state)
    out = []
    for p in parts:
        if p.name.startswith(("Beam tube centre section", "Surface thermocouples")):
            continue
        if p.name.startswith(DOOR_GROUP):
            sh = p.shape
            if p.name.startswith("Quarter-turn latch cam"):          # a quarter turn first: the cams off the flange
                ly = P["deck_c"][1] - EFS.S["latch"][0]
                cams = []
                for so in sh.Solids():
                    lx = min((P["deck_c"][0] + a for a in EFS.LATCHES), key=lambda x_: abs(x_ - so.Center().x))
                    cams.append(so.rotate(V(lx, ly, 0), V(lx, ly, 1), 90))
                sh = cq.Compound.makeCompound(cams)
            p = Part(p.name, sh.rotate(V(0, yh, zh), V(1, yh, zh), -deg), p.color, p.pid, p.sub, p.group, p.opacity)
        out.append(p)
    return out


def light_geometry(state):
    """The two raking lights: port centre on the wall's inner face, unit axis from the plate centre to the light, and
    the wall normal (box) for the port bore."""
    L = levels(state)
    zbed = L["dz"]
    xc, yc = P["deck_c"]
    out = {}
    if state == "FT-1V":
        xin = xc - P["cube_in"] / 2
        yin = yc - P["cube_in"] / 2
    else:
        xin = xc - P["box_in"][0] / 2
        yin = yc - P["box_in"][1] / 2
    el2, el3 = (math.radians(a) for a in P["light_el"])
    p2 = (xin, 0.0, zbed + abs(xin) * math.tan(el2))
    out["MON2"] = dict(port_in=p2, u=_unit((p2[0], p2[1], p2[2] - zbed)), n="-x", el=P["light_el"][0], azimuth="-x")
    p3 = (0.0, yin, zbed + abs(yin) * math.tan(el3))
    out["MON3"] = dict(port_in=p3, u=_unit((p3[0], p3[1], p3[2] - zbed)), n="-y", el=P["light_el"][1], azimuth="-y")
    for lg in out.values():                                     # the bore is cut from just inside the wall outward
        nvec = (-1.0, 0.0, 0.0) if lg["n"] == "-x" else (0.0, -1.0, 0.0)
        lg["port_in"] = tuple(c + 1.0 * nc for c, nc in zip(lg["port_in"], (-nvec[0], -nvec[1], 0.0)))
        lg["port_out"] = lg["port_in"]
        wall_t = P["cube_plate_t"] if state == "FT-1V" else P["box_t"]
        lg["src"] = MOP.light_emitter(lg, wall_t)                # the MCWHL7's emitter (issue 353)
    return out


def _add_light(add, key, lg, has_box):
    """The MK-21a light-port block on the wall (box) or plate (cube), its window, and the light screwed into it: an
    SM1L10 with the ACL2520U condenser, an SM1T2 and the MCWHL7 (vendor/monitoring/mon_parts.py, issue 353)."""
    rows, _ = MOP.light_parts(key, lg, P["box_t"] if has_box else P["cube_plate_t"])
    for nm, sh, ck, pid, op in rows:
        add(nm, sh, C[ck], pid, "monitoring", opacity=op)


def _add_camera(add, state, cam, has_box, L):
    """Camera port (MK-19b block with its window and FESH1000) on the box door or the cube top plate, the camera along
    its line of sight (lens, MK-20c wedge, HQ camera) and its post (MK-20a foot, TR post, SWC/M swivel clamp, TR30/M
    arm, AP25E6M): vendor/monitoring/mon_parts.py (issue 353)."""
    rows, _ = MOP.camera_parts(cam)
    for nm, sh, ck, pid, op in rows:
        add(nm, sh, C[ck], pid, "monitoring", opacity=op)


def bom_by_state():
    """{state: {part name: pid}} for the progression tables."""
    out = {}
    for s in STATES:
        out[s] = {p.name: p.pid for p in build(s)}
    return out


def diff_states(a, b, tol=0.5):
    """Parts added, moved and removed going from state a to state b (by name; moved = bounding box shifted)."""
    def bbs(parts):
        out = {}
        for p in parts:
            bb = p.shape.BoundingBox()
            out[p.name] = (p.pid, (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
        return out
    pa, pb = bbs(build(a)), bbs(build(b))
    added = [(n, pb[n][0]) for n in pb if n not in pa]
    removed = [(n, pa[n][0]) for n in pa if n not in pb]
    moved = [(n, pb[n][0]) for n in pb if n in pa and max(abs(x - y) for x, y in zip(pa[n][1], pb[n][1])) > tol]
    return dict(added=added, moved=moved, removed=removed, kept=len(pb) - len(added) - len(moved))


def to_assembly(parts, name):
    a = cq.Assembly(name=name)
    for i, p in enumerate(parts):
        r, g, b = (int(p.color[k:k + 2], 16) / 255 for k in (1, 3, 5))
        nm = "".join(ch if ch.isalnum() else "_" for ch in p.name)[:60] + f"_{i:03d}"
        a.add(p.shape, name=nm, color=cq.Color(r, g, b, p.opacity))
    return a


if __name__ == "__main__":
    import time
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    for s in STATES:
        t0 = time.time()
        parts = build(s)
        print(f"{s}: {len(parts)} parts in {time.time() - t0:.1f} s")
        if "--no-export" not in sys.argv and s in ("FT-0", "FT-1", "FT-1V"):
            to_assembly(parts, s.replace("-", "_")).export(str(out / f"{s.lower()}.step"))
    if "--no-export" not in sys.argv:
        t0 = time.time()
        to_assembly(build("FT-1", piston="thorlabs"), "FT_1_thorlabs").export(str(out / "ft-1-thorlabs.step"))
        print(f"FT-1 (thorlabs piston) in {time.time() - t0:.1f} s")
