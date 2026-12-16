# The laser guard's door: hinge, or a rail that stays on the guard? (work in progress)

A student asked on the CB 154 installation animation ([youtu.be/OL2TOwaDejM at 1:00](https://youtu.be/OL2TOwaDejM?t=60),
byu-vcl issue 444):

> With this design, either we'd have long rails sticking out past the enclosure (which could be difficult to move), or
> we'd have to manually attach and reattach them every time. Could we do a hinge instead of rail?

This folder answers it. It is being written; the sections below fill in as each check lands.

## What the animation shows

- **The machine is PR 266's full machine** (`cad/lpbf_low.py`), not the fast track's FT-1. FT-1 has no guard door: its
  stainless box and beam tube are the Class 1 enclosure (`fast-track/README.md`, the table of what FT-1 leaves out).
- **The door** is DLP-182, the sliding guard door: 520 × 646 mm, a 4 mm envelope for 0.063 in. 5052 sheet with the OD 7+
  window, on the front of the Class 1 guard (`lpbf_low.py` section 12). It slides 515 mm to the right, the gas module's
  side, so that its left edge clears the chamber door's right draw latch (`MOTION["gdoor"]`).
- **The rail** runs top and bottom from x -340 to 720 mm, 1,060 mm long. The guard ends at x 310, so the rail reaches
  410 mm past the process module, across the front of the gas-and-vacuum module. That is why byu-vcl's video script puts
  the rail and the door on only after both modules stand on the bench (`lpbf-videos/video2_install.py`, its assumptions).
- **Why it slides** (`low-profile.md`, the process module's notes): "A UR10e on the aisle side has nothing swinging at it,
  and the guard-lock switch stays locked while lasing or off atmosphere."

## The CB 154 bench (byu-vcl `lpbfvid/stage.py`, layout "enclosure")

- The bench is 2,700 × 940 mm, top at 857 mm, 30 mm off the enclosure wall that faces the atomizer.
- The printer stands on its centre line with its front to the aisle. The guard's front face is 275 mm behind the bench's
  front edge.
- The gas module is at the bench's west end; the room's west wall is 250 mm past the bench.
- The mobile arm docks in the aisle 178 mm off the bench edge, in front of the rack (`PRINTER_DOCK`).
