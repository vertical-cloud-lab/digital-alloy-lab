# Each fault: how long light can last, where the beam is, what ends it

Each fault is put in while a layer is being marked and again in the armed pause between layers. "Light lasts" is the worst case from the fault to dark. "Then" is what ends the light if the first thing fails, and so on down. "The list runs out" is not a protection: it only means the firmware reached the end of the layer (60 s here).

## PR 556 as it is, plus a host beat and a RESET press (without those nothing marks)

### While marking

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 17 ms | moving | firmware: SAFETY_OK low | supervisor: SAFETY_OK low (65 ms); chain: laser's interlock loops open (515 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 201 us | moving | board: O2 and valve permit | supervisor: O2 reading (50 ms); (the list runs out: not a protection) (60 s) | fault PERMIT / stopped O2_HIGH / emission off |
| The sample valve's coil loses power | 201 us | moving | board: O2 and valve permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| USB cable pulled | 252 ms | moving | firmware: host silent | supervisor: controller silent (1 s); (the list runs out: not a protection) (60 s) | fault HOST / stopped LINK_LOST / emission off |
| Supervisor process killed | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 333 ms | moving | board: host-beat permit | (the list runs out: not a protection) (60 s) | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 333 ms | moving | board: host-beat permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Pico core 0 hangs | 6.1 ms | moving | board: firmware watchdog | firmware: chip watchdog (100 ms); supervisor: controller silent (1 s); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico core 1 hangs (frames stop) | 38 us | still | board: frame watchdog | board: firmware watchdog (6.1 ms); firmware: chip watchdog (100 ms); board: dwell limit (134 ms); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped LINK_LOST / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 201 us | moving | board: O2 and valve permit | firmware: SAFETY_OK low (2 ms); board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped CONTROLLER_FAULT / emission off |
| The list holds the gate on with the mirrors still | 134 ms | still | board: dwell limit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |

### In the armed pause, then the next layer starts

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| The sample valve's coil loses power | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 0 | - | - | - | fault HOST / none / **still enabled** |
| USB cable pulled | 0 | - | - | - | fault HOST / stopped controller not answering at start / emission off |
| Supervisor process killed | 0 | - | - | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 0 | - | - | - | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Pico core 0 hangs | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico core 1 hangs (frames stop) | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped controller not answering at start / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 0 | - | - | - | fault INTERLOCK / stopped controller fault INTERLOCK at start / emission off |

## With the fixes: host beat, RESET step and fault reset in the supervisor, head mask set, laser mode confirmed

### While marking

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 17 ms | moving | firmware: SAFETY_OK low | supervisor: SAFETY_OK low (65 ms); chain: laser's interlock loops open (515 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 201 us | moving | board: O2 and valve permit | supervisor: O2 reading (50 ms); (the list runs out: not a protection) (60 s) | fault PERMIT / stopped O2_HIGH / emission off |
| The sample valve's coil loses power | 201 us | moving | board: O2 and valve permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| USB cable pulled | 252 ms | moving | firmware: host silent | supervisor: controller silent (1 s); (the list runs out: not a protection) (60 s) | fault HOST / stopped LINK_LOST / emission off |
| Supervisor process killed | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 333 ms | moving | board: host-beat permit | (the list runs out: not a protection) (60 s) | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 333 ms | moving | board: host-beat permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Pico core 0 hangs | 6.1 ms | moving | board: firmware watchdog | firmware: chip watchdog (100 ms); supervisor: controller silent (1 s); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico core 1 hangs (frames stop) | 38 us | still | board: frame watchdog | board: firmware watchdog (6.1 ms); firmware: chip watchdog (100 ms); board: dwell limit (134 ms); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped LINK_LOST / emission off |
| Head's +/-15 V lost | 2 ms | loose | firmware: head status | supervisor: head status (250 ms); (the list runs out: not a protection) (60 s) | fault HEAD / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 2 ms | loose | firmware: head status | supervisor: head status (250 ms); (the list runs out: not a protection) (60 s) | fault HEAD / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 2 ms | loose | firmware: head status | supervisor: head status (250 ms); (the list runs out: not a protection) (60 s) | fault HEAD / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 201 us | moving | board: O2 and valve permit | firmware: SAFETY_OK low (2 ms); board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped CONTROLLER_FAULT / emission off |
| The list holds the gate on with the mirrors still | 134 ms | still | board: dwell limit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |

### In the armed pause, then the next layer starts

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| The sample valve's coil loses power | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 0 | - | - | - | fault HOST / none / **still enabled** |
| USB cable pulled | 0 | - | - | - | fault HOST / stopped controller not answering at start / emission off |
| Supervisor process killed | 0 | - | - | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 0 | - | - | - | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Pico core 0 hangs | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico core 1 hangs (frames stop) | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped controller not answering at start / emission off |
| Head's +/-15 V lost | 0 | - | - | - | fault HEAD / stopped controller fault HEAD at start / emission off |
| Head cable (J2) pulled | 0 | - | - | - | fault HEAD / stopped controller fault HEAD at start / emission off |
| Head reports a fault in its status word | 0 | - | - | - | fault HEAD / stopped controller fault HEAD at start / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 0 | - | - | - | fault INTERLOCK / stopped controller fault INTERLOCK at start / emission off |

## As shipped, and the laser is not in modulation mode (S3): the gate input is ignored

### While marking

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 17 ms | moving | firmware: SAFETY_OK low | supervisor: SAFETY_OK low (65 ms); chain: laser's interlock loops open (515 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 2.2 ms | moving | firmware: permit low | supervisor: O2 reading (50 ms); (the list runs out: not a protection) (60 s) | fault PERMIT / stopped O2_HIGH / emission off |
| The sample valve's coil loses power | 2.2 ms | moving | firmware: permit low | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 252 ms | moving | firmware: host silent | firmware: permit low (335 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| USB cable pulled | 252 ms | moving | firmware: host silent | supervisor: controller silent (1 s); (the list runs out: not a protection) (60 s) | fault HOST / stopped LINK_LOST / emission off |
| Supervisor process killed | 252 ms | moving | firmware: host silent | firmware: permit low (335 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 335 ms | moving | firmware: permit low | (the list runs out: not a protection) (60 s) | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 335 ms | moving | firmware: permit low | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Pico core 0 hangs | 6.1 ms | moving | board: firmware watchdog | firmware: chip watchdog (100 ms); supervisor: controller silent (1 s); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico core 1 hangs (frames stop) | 38 us | still | board: frame watchdog | board: firmware watchdog (6.1 ms); firmware: chip watchdog (100 ms); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped LINK_LOST / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 2 ms | moving | firmware: SAFETY_OK low | firmware: permit low (2.2 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped CONTROLLER_FAULT / emission off |
| The list holds the gate on with the mirrors still | 136 ms | still | firmware: permit low | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |

### In the armed pause, then the next layer starts

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| The sample valve's coil loses power | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 0 | - | - | - | fault HOST / none / **still enabled** |
| USB cable pulled | 0 | - | - | - | fault HOST / stopped controller not answering at start / emission off |
| Supervisor process killed | 0 | - | - | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 0 | - | - | - | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Pico core 0 hangs | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico core 1 hangs (frames stop) | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped controller not answering at start / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 0 | - | - | - | fault INTERLOCK / stopped controller fault INTERLOCK at start / emission off |

## As shipped, and the laser follows neither the gate nor the 0-10 V input (S3, worst case)

### While marking

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 65 ms | moving | supervisor: SAFETY_OK low | chain: laser's interlock loops open (515 ms); supervisor: controller fault, found at the next layer's start (10 s); nothing: light stays on | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 50 ms | moving | supervisor: O2 reading | supervisor: controller fault, found at the next layer's start (10 s); nothing: light stays on | fault PERMIT / stopped O2_HIGH / emission off |
| The sample valve's coil loses power | 10 s | moving | supervisor: controller fault, found at the next layer's start | nothing: light stays on | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 65 ms | loose | supervisor: SAFETY_OK low | supervisor: head status (250 ms); chain: laser's interlock loops open (515 ms); supervisor: controller fault, found at the next layer's start (10 s); nothing: light stays on | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 65 ms | loose | supervisor: SAFETY_OK low | supervisor: head status (250 ms); chain: laser's interlock loops open (515 ms); supervisor: controller fault, found at the next layer's start (10 s); nothing: light stays on | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | no limit | moving | nothing | - | fault HOST / none / **still enabled** |
| USB cable pulled | 1 s | moving | supervisor: controller silent | nothing: light stays on | fault HOST / stopped LINK_LOST / emission off |
| Supervisor process killed | no limit | moving | nothing | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | no limit | moving | nothing | - | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 10 s | moving | supervisor: controller fault, found at the next layer's start | nothing: light stays on | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Pico core 0 hangs | 1 s | moving | supervisor: controller silent | nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico core 1 hangs (frames stop) | 1 s | still | supervisor: controller silent | nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico restarts | 1 s | still | firmware: started again | supervisor: controller silent (1 s); nothing: light stays on | idle / stopped LINK_LOST / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | no limit | still | nothing | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | no limit | moving | nothing | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 10 s | moving | supervisor: controller fault, found at the next layer's start | nothing: light stays on | fault INTERLOCK / stopped CONTROLLER_FAULT / emission off |
| The list holds the gate on with the mirrors still | 10 s | still | supervisor: controller fault, found at the next layer's start | nothing: light stays on | fault PERMIT / stopped CONTROLLER_FAULT / emission off |

### In the armed pause, then the next layer starts

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| The sample valve's coil loses power | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | no limit | still | nothing | - | fault HOST / none / **still enabled** |
| USB cable pulled | 0 | - | - | - | fault HOST / stopped controller not answering at start / emission off |
| Supervisor process killed | no limit | still | nothing | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | no limit | still | nothing | - | fault PERMIT / hung / **still enabled** |
| Host-beat source or its wire fails | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Pico core 0 hangs | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico core 1 hangs (frames stop) | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped controller not answering at start / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | nothing: light stays on | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | no limit | still | nothing | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | no limit | moving | nothing | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 0 | - | - | - | fault INTERLOCK / stopped controller fault INTERLOCK at start / emission off |

## As shipped, but the host beat comes from a free-running thread or PWM rather than the loop

### While marking

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 17 ms | moving | firmware: SAFETY_OK low | supervisor: SAFETY_OK low (65 ms); chain: laser's interlock loops open (515 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 201 us | moving | board: O2 and valve permit | supervisor: O2 reading (50 ms); (the list runs out: not a protection) (60 s) | fault PERMIT / stopped O2_HIGH / emission off |
| The sample valve's coil loses power | 201 us | moving | board: O2 and valve permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| USB cable pulled | 252 ms | moving | firmware: host silent | supervisor: controller silent (1 s); (the list runs out: not a protection) (60 s) | fault HOST / stopped LINK_LOST / emission off |
| Supervisor process killed | 252 ms | moving | firmware: host silent | board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 60 s | moving | (the list runs out: not a protection) | - | armed / hung / **still enabled** |
| Host-beat source or its wire fails | 333 ms | moving | board: host-beat permit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |
| Pico core 0 hangs | 6.1 ms | moving | board: firmware watchdog | firmware: chip watchdog (100 ms); supervisor: controller silent (1 s); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico core 1 hangs (frames stop) | 38 us | still | board: frame watchdog | board: firmware watchdog (6.1 ms); firmware: chip watchdog (100 ms); board: dwell limit (134 ms); nothing: light stays on | fault WDT / stopped LINK_LOST / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped LINK_LOST / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 201 us | moving | board: O2 and valve permit | firmware: SAFETY_OK low (2 ms); board: host-beat permit (333 ms); (the list runs out: not a protection) (60 s) | fault INTERLOCK / stopped CONTROLLER_FAULT / emission off |
| The list holds the gate on with the mirrors still | 134 ms | still | board: dwell limit | (the list runs out: not a protection) (60 s) | fault PERMIT / stopped CONTROLLER_FAULT / emission off |

### In the armed pause, then the next layer starts

| Fault | Light lasts | Beam meanwhile | Ended by | Then | End: firmware / supervisor / laser |
|---|---|---|---|---|---|
| E-stop pressed, or a lid opened | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| O2 rises past the analyzer's set point | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| The sample valve's coil loses power | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Cabinet 24 V lost; host, laser and head supply stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Mains dip: 24 V and the head's +/-15 V lost; host and laser stay up | 0 | - | - | - | fault INTERLOCK / stopped INTERLOCK_OPEN / emission off |
| Host loses power | 0 | - | - | - | fault HOST / none / **still enabled** |
| USB cable pulled | 0 | - | - | - | fault HOST / stopped controller not answering at start / emission off |
| Supervisor process killed | 0 | - | - | - | fault HOST / none / **still enabled** |
| Supervisor loop hangs, process alive | 0 | - | - | - | armed / hung / **still enabled** |
| Host-beat source or its wire fails | 0 | - | - | - | fault PERMIT / stopped controller fault PERMIT at start / emission off |
| Pico core 0 hangs | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico core 1 hangs (frames stop) | 0 | - | - | - | fault WDT / stopped controller not answering at start / emission off |
| Pico restarts | 0 | - | - | - | idle / stopped controller not answering at start / emission off |
| Head's +/-15 V lost | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head cable (J2) pulled | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Head reports a fault in its status word | 250 ms | loose | supervisor: head status | (the list runs out: not a protection) (60 s) | fault STOPPED / stopped SCANNER_FAULT / emission off |
| Frames no longer reach the mirrors, status word still good | 60 s | still | (the list runs out: not a protection) | - | armed / ready / **still enabled** |
| Laser fault | 0 | - | - | - | fault STOPPED / stopped LASER_FAULT / emission off |
| Laser cable (J3) pulled | 0 | - | - | - | armed / ready / **still enabled** |
| Field plug (J4) pulled | 0 | - | - | - | fault INTERLOCK / stopped controller fault INTERLOCK at start / emission off |

