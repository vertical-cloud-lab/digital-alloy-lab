# Can the UR10e work a regular lever clamp?

Written by `robot/catalog/clamp_ur.py`. Fixed base: fixed_base_r's `front_left_out` (pedestal 400 mm, at x -450, y -1050). Clamp sizes are estimates (the makers don't publish the lever); the bench test measures them. Clearance: the closest link, gripper or finger to anything but the part it works on (mm). Plan views: `img/clamp_ur_plan.png`; the arm at its key frames: `img/clamp_ur_poses_*.png`; joint angles frame by frame (for an animation): `clamp_ur_path.json`.

## Verdict

- **Yes, with the Dixon toggle clamp on the upper joint, its fixed half held on a bracket, and the pot sliding out to the left (layout L2).** Every frame solves from the chosen base: opening the lever, unhooking the latch, swinging the free half clear, reaching in, gripping, sliding, lifting and carrying the pot to the stand. The tightest gap is 5.8 mm (a finger to the clamp's fixed half); the arm's links keep 23.8 mm or more. It uses at most 80.7 % of its reach and 43.1 % of its rated joint torque.
- **Force is not the problem.** At every lever frame the arm can push at least 171 N along the lever's travel (the joints at UR's rated torques, after holding themselves up). Closing the toggle takes an estimated 38 N at its tip on PTFE and 44 N on FKM: FKM needs less clamp force but more squeeze, so the toggle loads earlier in its stroke. The 2F-85 holds the lever by form, fingers either side, so its grip (20-235 N) is not what limits the push.
- **Without the bracket it doesn't work.** A tri-clamp opened on a vertical joint is held up by nothing: it drops onto the pot or the floor, and one arm can't hold it and the pot at once. The simplest change is a bracket on the support that holds the clamp's fixed half at the back right: an upright of 1 x 1/4 in flat bar and a tab, two screws through the band in slotted holes so the band still centers itself as it closes. It is in the obstacles above. The free half then swings on the clamp's own hinge. A two-piece collar on the adapter doesn't fit: there is about 12 mm of straight 3 in tube between the cone and the clamp, and the narrowest 3 in collar found is 19 mm wide (McMaster 60665K58).
- **Layout L1 (hinge right, pot out toward the operator) fails:** the wrist meets the chamber's underside (20 mm into it at the best approach), and the free half swings into the place where the couplings' hoses may hang.
- **The MKS clamp on the KF joint is possible but worse.** Its lever is short (about 45 mm, from MKS's open and closed heights) and sits about 8 mm off the band, so a finger can't get between them (they overlap by 7 mm), and the arm passes 6 mm into the base rail during the swing. Opening the KF joint also frees the centering ring and the over-pressure ring with the cup, it's the chamber's only seal, and its bracket would have to hang on the machine's cone.
- **Checking it's closed:** the arm's own pose says where the lever's tip ended up; its wrist force sensor feels the toggle snap over; an inductive sensor on a small stand at the front of the plate sees a ferritic (430) screw in the lever only when the lever lies closed (into a UR digital input; placed once the bench test has measured the lever); and the pump-down's leak-up rate confirms the seal.

## dixon_L1: Dixon 13MHLA300 (3 in tri-clamp, toggle lever), hinge right, pot out to the front

Tool on the lever: approach tilted 45° from straight down toward along the lever; fingers straddle its tip. The clamp's moving parts come within 28.7 mm of water couplings, 0.0 mm of where the hoses may hang.

| Step | Frames | All solve | Tightest (mm) | Between | Reach used (%) | Joint torque (% of rated) | Push the arm can make along the lever (N, least) |
|---|---:|---|---:|---|---:|---:|---:|
| open the lever | 9 | yes | -19.6 | wrist 1 to chamber (estimated) | 87.7 | 38.0 | 170 |
| unhook the latch | 3 | yes | -20.2 | wrist 1 to chamber (estimated) | 87.7 | 38.0 | 190 |
| swing the free half clear | 9 | yes | -20.2 | wrist 1 to chamber (estimated) | 87.6 | 38.0 | 170 |
| reach in to the pot | 2 | yes | 10.3 | finger 1 to clamp fixed half 1 | 71.6 | 31.8 |  |
| grip the pot, slide it out on the plate | 7 | yes | 5.8 | finger 1 to clamp fixed half 1 | 74.7 | 43.1 |  |
| lift it off the plate | 4 | yes | 5.0 | finger 2 to clamp lever | 62.4 | 37.6 |  |
| carry it to the stand and set it down | 23 | yes | 44.4 | wrist 3 to pot stand | 59.8 | 36.9 |  |
| refit: the same frames in reverse | | checked as above (same poses, the clean pot) | | | | | |

## dixon_L2: Dixon 13MHLA300 (3 in tri-clamp, toggle lever), hinge at the back, pot out to the left

Tool on the lever: approach tilted 45° from straight down toward along the lever; fingers straddle its tip. The clamp's moving parts come within 71.0 mm of water couplings, 55.0 mm of where the hoses may hang.

| Step | Frames | All solve | Tightest (mm) | Between | Reach used (%) | Joint torque (% of rated) | Push the arm can make along the lever (N, least) |
|---|---:|---|---:|---|---:|---:|---:|
| open the lever | 9 | yes | 12.0 | finger 2 to pot (spool, lower clamp, cap) | 75.7 | 33.9 | 171 |
| unhook the latch | 3 | yes | 55.7 | finger 1 to pot (spool, lower clamp, cap) | 70.3 | 32.1 | 205 |
| swing the free half clear | 9 | yes | 23.8 | wrist 2 to chamber (estimated) | 80.7 | 35.8 | 171 |
| reach in to the pot | 2 | yes | 5.8 | finger 2 to clamp fixed half 1 | 71.6 | 31.8 |  |
| grip the pot, slide it out on the plate | 7 | yes | 5.8 | finger 2 to clamp fixed half 1 | 74.7 | 43.1 |  |
| lift it off the plate | 4 | yes | 24.2 | finger 2 to machine's KF clamp wing | 69.7 | 41.0 |  |
| carry it to the stand and set it down | 23 | yes | 24.2 | finger 2 to machine's KF clamp wing | 67.3 | 40.4 |  |
| refit: the same frames in reverse | | checked as above (same poses, the clean pot) | | | | | |

## mks_L2: MKS 100318806 (KF-50 toggle clamp, aluminum), hinge at the back, pot out to the left

Tool on the lever: approach tilted 75° from straight down toward along the lever; fingers straddle its tip. The clamp's moving parts come within 63.0 mm of water couplings, 80.4 mm of where the hoses may hang.

| Step | Frames | All solve | Tightest (mm) | Between | Reach used (%) | Joint torque (% of rated) | Push the arm can make along the lever (N, least) |
|---|---:|---|---:|---|---:|---:|---:|
| open the lever | 9 | yes | -6.9 | finger 2 to clamp band 8 | 81.0 | 35.3 | 170 |
| unhook the latch | 3 | yes | 25.0 | finger 1 to clamp fixed half 1 | 72.3 | 32.2 | 221 |
| swing the free half clear | 9 | yes | -6.3 | wrist 1 to base rail x=-388 | 85.6 | 36.7 | 170 |
| reach in to the pot | 2 | yes | 2.0 | finger 1 to upper clamp | 71.4 | 31.8 |  |
| grip the pot, slide it out on the plate | 7 | yes | 12.8 | finger 2 to support post and V stop | 74.6 | 45.4 |  |
| lift it off the plate | 4 | yes | 51.9 | finger 1 to clamp lever | 69.5 | 43.2 |  |
| carry it to the stand and set it down | 23 | yes | 48.2 | wrist 3 to pot stand | 67.2 | 42.6 |  |
| refit: the same frames in reverse | | checked as above (same poses, the clean pot) | | | | | |

## What closing takes (estimates)

Tri-clamp wedge: axial force = 5.78 x band tension (20° taper, friction 0.15).

| Gasket | Axial force needed (N) | Band tension (N) | Link take-up (mm) | Lever tip, peak (N) | at ° before over-center |
|---|---:|---:|---:|---:|---:|
| PTFE | 5000 | 865 | 2.2 | 38 | 22 |
| FKM | 3912 | 677 | 5.21 | 44 | 33 |
| KF-50 O-ring (MKS clamp) | 715 | 99 | 11.72 | 14 | 51 |

Pressure on the 3 in joint (to the gasket's OD): run +0.15 bar 96 N, relief +0.8 bar 513 N, design +1.2 bar 770 N. Sliding the pot on UHMW: about 7.1 N.
