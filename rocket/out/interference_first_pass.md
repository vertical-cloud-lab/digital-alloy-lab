# Interference report

49 parts; 204 pairs whose bounding boxes come within 10 mm were intersected exactly with OpenCascade, and their gaps measured on the tessellated surfaces.

| Result | Pairs |
|---|---|
| interference | 8 |
| contact | 63 |
| tight | 4 |
| clear | 129 |
| boolean failed | 0 |

## Interferences (overlap > 0.5 mm³)

| Part A | Part B | Overlap (mm³) |
|---|---|---|
| Fuel tank aft bulkhead (outlet, tunnel socket) | Engine-bay radial bolts, 16x M6 | 2446.0 |
| Fuel tank forward bulkhead (press port, tunnel socket) | Intertank radial bolts, 16x M6 | 2445.9 |
| Intertank radial bolts, 16x M6 | LOX tank aft bulkhead (outlet, anti-vortex baffle) | 2446.0 |
| LOX tank forward bulkhead (press inlet, vent port) | Press-bay radial bolts, 8x M6 | 2445.8 |
| LOX tank forward bulkhead (press inlet, vent port) | LOX vent/relief valve (bought) | 2.0 |
| LOX line bellows (takes up chill-down contraction) | Main oxidizer valve body + actuator | 2.3 |
| Thrust structure (six-strut truss + coupler ring) | Fin can / aft airframe tube | 570.1 |
| Avionics sled: flight computers, GPS, radio, batteries | Avionics coupler bolts, 12x M6 | 123.6 |

## Tightest clearances (0.15 to 2 mm)

| Part A | Part B | Gap (mm) |
|---|---|---|
| LOX tank aft bulkhead (outlet, anti-vortex baffle) | LOX downcomer through the tunnel, with flange | 0.20 |
| Injector (LOX dome, fuel manifold, faceplate, bolting flange) | Chamber/injector/thrust-ring through-bolts, 12x M6 | 0.30 |
| Fuel tank forward bulkhead (press port, tunnel socket) | Pressurant line to fuel tank (1/4 in, in the raceway) | 0.82 |
| LOX tank forward bulkhead (press inlet, vent port) | Pressurant line to LOX tank (1/4 in) | 0.82 |

## Install-path sweep

| Step | Part | Moves | Travel (mm) | Positions | Result |
|---|---|---|---|---|---|
| 1 | Fuel tank aft bulkhead (outlet, tunnel socket) | up | 200 | 21 | clear |
| 1 | Fuel tank forward bulkhead (press port, tunnel socket) | down | 200 | 21 | clear |
| 1 | LOX tunnel through the fuel tank (O-ring sealed at both bulkheads) | down | 400 | 41 | clear |
| 2 | Intertank (press-line pass-through) | down | 250 | 26 | clear |
| 3 | LOX tank wall (8 in x 0.125 in tube) | down | 300 | 31 | clear |
| 3 | LOX tank aft bulkhead (outlet, anti-vortex baffle) | down | 300 | 31 | **blocked** by Intertank radial bolts, 16x M6 (2446 mm³) |
| 3 | LOX tank forward bulkhead (press inlet, vent port) | down | 200 | 21 | clear |
| 4 | LOX downcomer through the tunnel, with flange | up | 300 | 31 | clear |
| 4 | LOX line bellows (takes up chill-down contraction) | up | 150 | 16 | clear |
| 4 | Main oxidizer valve body + actuator | up | 200 | 21 | clear |
| 4 | Fuel outlet nipple | up | 120 | 13 | clear |
| 4 | Main fuel valve body + actuator | up | 200 | 21 | clear |
| 4 | Valve bracket ring (MOV and MFV arms) | up | 120 | 25 | clear |
| 4 | LOX feed line, MOV to injector | up | 150 | 16 | clear |
| 4 | Fuel feed line, MFV to regen inlet | up | 150 | 16 | clear |
| 5 | Engine bay tube (2 access hatches) | up | 250 | 26 | clear |
| 6 | Regen-cooled chamber + nozzle (48 channels, integral inlet manifold and elbow) | up | 350 | 36 | clear |
| 6 | Injector (LOX dome, fuel manifold, faceplate, bolting flange) | up | 350 | 36 | clear |
| 6 | Torch igniter body | up | 350 | 36 | clear |
| 6 | Chamber/injector/thrust-ring through-bolts, 12x M6 | up | 350 | 36 | clear |
| 6 | Thrust structure (six-strut truss + coupler ring) | up | 350 | 36 | **blocked** by Engine-bay radial bolts, 16x M6 (1088 mm³) |
| 7 | Fin can / aft airframe tube | up | 350 | 36 | **blocked** by Thrust structure (six-strut truss + coupler ring) (570 mm³) |
| 8 | Pressurant bay tube | down | 300 | 31 | clear |
| 8 | Helium COPV, 6.8 L / 31 MPa (bought) | down | 500 | 51 | clear |
| 8 | LOX vent/relief valve (bought) | down | 300 | 31 | **blocked** by Helium COPV, 6.8 L / 31 MPa (bought), COPV cradles, 2x (spoked rings) (9360 mm³) |
| 8 | Raceway fairing over the fuel-tank press line | +y | 120 | 16 | clear |
| 9 | Avionics coupler + switch band | down | 250 | 26 | clear |
| 9 | Avionics bulkheads, 2x | down | 250 | 26 | clear |
| 9 | Avionics sled: flight computers, GPS, radio, batteries | down | 250 | 26 | clear |
| 10 | Recovery bay tube | down | 300 | 31 | **blocked** by Avionics coupler bolts, 12x M6 (539 mm³) |
| 10 | Drogue + main parachutes, shock cord | down | 400 | 41 | clear |
| 10 | Nose cone shell (von Karman, 4.5:1) with shoulder and bulkhead | down | 400 | 41 | clear |
| 10 | Nose tip (hollow, bonded into the shell) | down | 150 | 16 | clear |
| 10 | Rail buttons, 2x | -y | 60 | 7 | clear |

## LOX-loaded (cold) state, 293 K to 90 K

- Downcomer: 975 mm of 316L shortens 2.6 mm. Restrained, it would see 521 MPa, so the bellows between its flange and the MOV takes the movement.
- LOX tank wall: 647 mm of 6061 shortens 2.5 mm. The raceway (ambient) needs slotted holes; the fuel-tank pressurant line keeps its bends as expansion loops.
- LOX bulkhead shoulders shrink 0.37 mm in radius inside the ambient intertank and pressurant-bay tubes; the radial bolts carry that joint (the O-rings sit between the bulkhead and the tank wall, which chill together).
