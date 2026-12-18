# The powder station's UR3e: reach, clearance and torque at every grasp (`analysis/robot/station_reach.py`)

A first layout of the argon glovebox of [`modules.md`](../../../modules.md) §3.1 (decisions.md item 17): inside 1200 x 760 x 900 mm, the UR3e's base on a 300 mm pedestal at (100, 150). Each grasp is solved with the UR3e's closed-form IK (all eight branches), and the branch kept is the one that is clear by at least 5 mm (the arm's links from everything; the gripper from everything but what it holds) and within 80 % of each joint's torque maximum (54, 54, 28, 9, 9, 9 N m, Universal Robots) with the part, the gripper and its camera (1.3 kg). The approach pose 60 mm back along the tool's axis is solved on the same branch. Poses, not paths: the motions between them are not planned.

**26 of 26 poses pass.**

| Step | Grasp | Grasp used | Payload (kg) | Result | Arm clearance (mm), pair | Gripper clearance (mm), pair | Peak torque | Approach clear (arm / gripper, mm) |
|---|---|---|---|---|---|---|---|---|
| 4 | wing nut on the pot's clamp (turned two turns by wrist 3 about the bolt's axis) | as drawn | 0.03 | **pass** | 53.6, forearm / wall back | 84.3, right_finger / F2 cradle frame | 14.7 % wrist 1 | 19.9 / 89.4 |
| 4 | clamp half, lifted off sideways | as drawn | 0.3 | **pass** | 75.1, upper_arm / F2 pot | 66.7, camera / F4 doser | 19.3 % wrist 1 | 76.6 / 66.7 |
| 4 | the pot's cap (B27) by its rim | as drawn | 0.3 | **pass** | 94.8, shoulder / pedestal | 81.9, left_finger_tip / F2 V-clamp | 27.3 % shoulder | 94.8 / 127.2 |
| 4 | cap and clamp onto the rack | as drawn | 0.6 | **pass** | 54.0, upper_arm / wall back | 36.4, left_finger / F8 screwdriver dock | 40.7 % shoulder | 53.6 / 24.9 |
| 6 | liner off the grate (across its Ø72 outside) | turned +75 deg about the vertical | 0.3 | **pass** | 22.4, wrist3 / F2 pot | 9.5, left_finger_tip / F2 cradle frame | 24.8 % wrist 1 | 47.4 / 16.5 |
| 6 | puck off the grate (across its Ø70) | turned +90 deg about the vertical | 0.25 | **pass** | 22.3, wrist3 / F2 pot | 12.5, camera / F2 pot | 24.3 % wrist 1 | 26.5 / 12.6 |
| 6 | liner back into the pot (pot upright again) | as drawn | 0.3 | **pass** | 94.8, shoulder / pedestal | 115.9, left_finger_tip / F2 V-clamp | 31.5 % shoulder | 72.3 / 156.4 |
| 7 | transfer cup from under the grate (Ø80, from the side) | as drawn | 0.6 | **pass** | 74.1, forearm / F8 rack shelf | 49.0, camera / F6 balance | 28.2 % wrist 1 | 43.4 / 49.0 |
| 7 | cup tipped into the doser's hopper | turned -30 deg about the vertical | 0.6 | **pass** | 64.7, wrist2 / F2 pot | 44.1, camera / F2 pot | 24.1 % elbow | 64.3 / 27.4 |
| 8 | the No. 60 screen (on top) by its tab, on the stack's left side, to tip into the oversize jar | turned -30 deg about the vertical | 0.35 | **pass** | 47.7, forearm / pedestal | 44.9, left_finger_tip / F4 doser | 36.6 % shoulder | 63.3 / 24.7 |
| 8 | the No. 230 screen by its tab, under the No. 60's on the stack's left side | turned -30 deg about the vertical | 0.35 | **pass** | 20.8, wrist3 / F7 reservoir | 11.9, camera / F7 reservoir | 36.3 % shoulder | 27.5 / 8.1 |
| 8 | the screen tipped over the oversize jar | as drawn | 0.35 | **pass** | 94.8, shoulder / pedestal | 105.7, camera / F8 screwdriver dock | 36.5 % elbow | 94.8 / 110.9 |
| 9 | lot jar off the balance, from the side (Ø80 can) | turned +30 deg about the vertical | 0.8 | **pass** | 54.7, wrist1 / pedestal | 30.0, camera / floor | 22.7 % shoulder | 44.7 / 30.0 |
| 9 | lot jar into the cradle to blend (end over end) | as drawn | 0.8 | **pass** | 56.7, wrist3 / F2 pot | 60.9, left_finger_tip / F2 cradle frame | 34.2 % shoulder | 87.6 / 118.2 |
| 10 | sample vial by its cap, into the antechamber's tray | as drawn | 0.05 | **pass** | 83.2, wrist2 / F1 port rim top | 62.6, left_finger / wall right | 30.3 % elbow | 69.7 / 53.8 |
| 11 | empty reservoir off the tray by its tab | as drawn | 0.35 | **pass** | 38.2, wrist2 / F1 port rim top | 58.5, camera / wall right | 38.2 % elbow | 38.2 / 58.5 |
| 11 | reservoir onto the nest F7, by its tab | as drawn | 0.35 | **pass** | 79.9, forearm / F4 doser | 115.2, right_finger / wall front (glove ports) | 40.0 % shoulder | 89.1 / 103.8 |
| 11 | electric screwdriver from its dock (Ø40 grip) | turned -45 deg about the vertical | 0.55 | **pass** | 19.8, upper_arm / F8 screwdriver dock | 12.2, camera / wall back | 33.0 % shoulder | 45.9 / 12.2 |
| 11 | lid screw, driven from above with the screwdriver (its bit 195 mm below the grip) | as drawn | 0.55 | **pass** | 94.8, shoulder / pedestal | 163.5, camera / wall front (glove ports) | 41.2 % elbow | 94.8 / 163.5 |
| 11 | lid off and onto the rack | as drawn | 0.05 | **pass** | 77.3, forearm / F4 doser | 95.9, left_finger_tip / F7 nest | 37.8 % shoulder | 88.3 / 103.8 |
| 11 | reservoir onto the fill nest under the doser's funnel, by its tab (the nest turned to suit) | turned +60 deg about the vertical | 0.35 | **pass** | 23.7, wrist1 / floor | 20.1, left_finger / F3 grate | 19.3 % shoulder | 23.7 / 22.7 |
| 11 | filled reservoir (L, 251 g) back to the tray | as drawn | 0.85 | **pass** | 38.2, wrist2 / F1 port rim top | 58.5, camera / wall right | 43.2 % elbow | 38.2 / 58.5 |
| 14 | overflow bin by its grip block, off the tray | as drawn | 1.0 | **pass** | 38.1, wrist2 / F1 port rim top | 32.0, left_finger / wall right | 45.3 % elbow | 38.9 / 23.8 |
| 14 | bin held upside down over the drying pan on its rest, to empty it | turned +45 deg about the vertical | 1.0 | **pass** | 23.1, wrist2 / F2 V-clamp | 51.3, camera / F1 tray | 20.6 % shoulder | 7.1 / 30.4 |
| 14 | drying pan by its handle, off its rest and into the antechamber | as drawn | 1.0 | **pass** | 79.8, upper_arm / F2 pot | 18.3, right_finger / F1 tray | 35.5 % shoulder | 80.5 / 17.8 |
| 15 | pan tipped over the grate | as drawn | 1.0 | **pass** | 50.3, wrist3 / pedestal | 9.0, camera / pedestal | 21.5 % shoulder | 54.0 / 9.0 |

Fixtures (center and size, mm):

| Fixture | Center (x, y, z) | Size (x, y, z) |
|---|---|---|
| pedestal | 100, 150, 150 | 160, 160, 300 |
| F1 port rim top | 585, 0, 640 | 30, 460, 40 |
| F1 port rim bottom | 585, 0, 200 | 30, 460, 40 |
| F1 tray | 500, 0, 240 | 180, 240, 20 |
| F2 cradle frame | 330, -60, 230 | 140, 140, 40 |
| F2 pot | 330, -60, 333 | 92, 92, 166 |
| F2 V-clamp | 330, -60, 300 | 110, 110, 30 |
| F3 grate | 230, -60, 210 | 100, 100, 20 |
| F3 cup stand | 230, -60, 35 | 100, 100, 70 |
| F3 transfer cup | 230, -60, 120 | 80, 80, 100 |
| F4 hopper | 135, -240, 400 | 110, 110, 80 |
| F4 doser | 135, -240, 320 | 150, 150, 80 |
| F4 outlet funnel | 215, -240, 235 | 60, 60, 90 |
| F5 screens | 55, -240, 235 | 110, 110, 90 |
| F6 balance | 135, -240, 30 | 300, 220, 60 |
| F6 lot jar | 55, -240, 115 | 80, 80, 110 |
| F6 reservoir | 215, -240, 115 | 70, 70, 110 |
| F7 nest | -180, -200, 30 | 140, 140, 60 |
| F7 reservoir | -180, -200, 115 | 70, 70, 110 |
| F8 rack shelf | -380, 220, 150 | 400, 280, 20 |
| F8 oversize jar | -260, 140, 215 | 80, 80, 110 |
| F8 screwdriver dock | -200, 290, 260 | 60, 60, 200 |
| F8 drying-pan rest | 470, 240, 190 | 160, 120, 20 |
