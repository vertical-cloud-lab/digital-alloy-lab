# Getting back to marking after each fault

The fault is put in while marking, the automatic reactions run, the cause is repaired, and `run.py` finds the shortest list of actions that marks again. The program has no resume: every fault ends the run, so each list includes a new program start with its purge and heat. "Restart the Pico" means USB unplugged and the cabinet's 24 V off and on, or the RUN pads inside the box.

## Host beat and a RESET prompt added, PR 556's fault handling as it is

| Starting from | Fewest operator actions that mark again, in order | Same, but pressing SAFETY RESET, LASER START and the board's RESET only when the program asks |
|---|---|---|
| An ordinary finished build (cooled and vented) | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |
| E-stop pressed, or a lid opened | lid closed, key on → SAFETY RESET → LASER START → start the program → board RESET | lid closed, key on → start the program → SAFETY RESET → start the program → LASER START → board RESET |
| O2 rises past the analyzer's set point | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |
| The sample valve's coil loses power | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |
| Cabinet 24 V lost; host, laser and head supply stay up | cabinet 24 V on → SAFETY RESET → LASER START → start the program → board RESET | cabinet 24 V on → start the program → SAFETY RESET → start the program → LASER START → board RESET |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | cabinet 24 V on → head +/-15 V on → SAFETY RESET → LASER START → start the program → board RESET | cabinet 24 V on → head +/-15 V on → start the program → SAFETY RESET → start the program → LASER START → board RESET |
| Host loses power | host on → start the program → board RESET | host on → start the program → board RESET |
| USB cable pulled | start the program → board RESET | start the program → board RESET |
| Supervisor process killed | start the program → board RESET | start the program → board RESET |
| Supervisor loop hangs, process alive | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |
| Host-beat source or its wire fails | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |
| Pico core 0 hangs | start the program → board RESET | start the program → board RESET |
| Pico core 1 hangs (frames stop) | start the program → board RESET | start the program → board RESET |
| Pico restarts | start the program → board RESET | start the program → board RESET |
| Head's +/-15 V lost | head +/-15 V on → start the program → board RESET | head +/-15 V on → start the program → board RESET |
| Head cable (J2) pulled | start the program → board RESET | start the program → board RESET |
| Head reports a fault in its status word | start the program → board RESET | start the program → board RESET |
| Frames no longer reach the mirrors, status word still good | (nothing stopped the run: the layers go on) | - |
| Laser fault | start the program → board RESET | start the program → board RESET |
| Laser cable (J3) pulled | (nothing stopped the run: the layers go on) | - |
| Field plug (J4) pulled | start the program → board RESET | start the program → board RESET |
| The list holds the gate on with the mirrors still | restart the Pico → start the program → board RESET | **never**: every run ends with controller fault PERMIT at start |

## With the fixes: host beat, RESET step and fault reset in the supervisor, head mask set, laser mode confirmed

| Starting from | Fewest operator actions that mark again, in order | Same, but pressing SAFETY RESET, LASER START and the board's RESET only when the program asks |
|---|---|---|
| An ordinary finished build (cooled and vented) | start the program → board RESET | start the program → board RESET |
| E-stop pressed, or a lid opened | lid closed, key on → SAFETY RESET → LASER START → start the program → board RESET | lid closed, key on → start the program → SAFETY RESET → LASER START → board RESET |
| O2 rises past the analyzer's set point | start the program → board RESET | start the program → board RESET |
| The sample valve's coil loses power | start the program → board RESET | start the program → board RESET |
| Cabinet 24 V lost; host, laser and head supply stay up | cabinet 24 V on → SAFETY RESET → LASER START → start the program → board RESET | cabinet 24 V on → start the program → SAFETY RESET → LASER START → board RESET |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | cabinet 24 V on → head +/-15 V on → SAFETY RESET → LASER START → start the program → board RESET | cabinet 24 V on → head +/-15 V on → start the program → SAFETY RESET → LASER START → board RESET |
| Host loses power | host on → start the program → board RESET | host on → start the program → board RESET |
| USB cable pulled | start the program → board RESET | start the program → board RESET |
| Supervisor process killed | start the program → board RESET | start the program → board RESET |
| Supervisor loop hangs, process alive | start the program → board RESET | start the program → board RESET |
| Host-beat source or its wire fails | start the program → board RESET | start the program → board RESET |
| Pico core 0 hangs | start the program → board RESET | start the program → board RESET |
| Pico core 1 hangs (frames stop) | start the program → board RESET | start the program → board RESET |
| Pico restarts | start the program → board RESET | start the program → board RESET |
| Head's +/-15 V lost | head +/-15 V on → start the program → board RESET | head +/-15 V on → start the program → board RESET |
| Head cable (J2) pulled | start the program → board RESET | start the program → board RESET |
| Head reports a fault in its status word | start the program → board RESET | start the program → board RESET |
| Frames no longer reach the mirrors, status word still good | (nothing stopped the run: the layers go on) | - |
| Laser fault | start the program → board RESET | start the program → board RESET |
| Laser cable (J3) pulled | (nothing stopped the run: the layers go on) | - |
| Field plug (J4) pulled | start the program → board RESET | start the program → board RESET |
| The list holds the gate on with the mirrors still | start the program → board RESET | start the program → board RESET |

