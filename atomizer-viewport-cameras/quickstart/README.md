# Atomizer viewport cameras, in pictures

A quick start for setting up the camera units at the rePowder's windows
([issue 147](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/147)). The design is in
[PR 189](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/189) and the screen software in
[PR 258](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/258).

**The plan:** one unit at each window. Each is a Raspberry Pi 5, one or two cameras, a small screen and
a printed mount.

![The three units on a model of the rePowder: front port, left door, top lid](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/c4827e9ea7172a46fbea8aa5755fc9af65d3eb87/atomizer-viewport-cameras/renders/overall.png?raw=true)

**What plugs in where.** The front unit was checked on its Pi on 21 Dec 2026.

![Plug-in map for the front unit and for the left and top units](plug_in_map.png)

**How far each camera is from operational,** as of 21 Dec 2026.

![Status grid: eight steps for each of four camera setups](status_2026-12-21.png)

`make_figures.py` draws both pictures (`python make_figures.py`, needs matplotlib). The board comes from
Raspberry Pi's [mechanical drawing of the Pi 5](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf).
