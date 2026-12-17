Our lab at BYU is building FT-1, a small laser powder-bed fusion (LPBF) printer for aluminum alloy test pieces. This video walks through the custom board that will drive its scan head: a Raspberry Pi Pico 2 that streams XY2-100 positions to a SCANLAB hurrySCAN 25 over isolated RS-422, gates the laser through optocouplers and a hardware watchdog, and sets its power with an isolated 0-10 V output. It replaces an RTC4 scan card and the Windows PC that card needs. The video covers the layout part by part, the simulations (ngspice, on-board signal integrity, interference from the cabinet's other equipment, and heat), the enclosure, and what the board costs.

Nothing here has been built or measured yet. Every number is simulated, from a model, or an estimate, and the slides say which; a few are data-sheet values or a quote. The board pictures are KiCad renders and the enclosure pictures are CAD.

Chapters
0:00 What the board does
0:55 Four isolated islands
1:49 The layout, part by part
4:47 What the simulations show
6:54 The enclosure
7:56 Interference in the cabinet
8:41 Cost and next steps

Sources, in our public repository:
The board, its simulations and the enclosure (README): https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/scan-controller-pcb-20261217/desktop-lpbf/fast-track/control/scan-controller/README.md
The circuit, block by block: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/scan-controller-pcb-20261217/desktop-lpbf/fast-track/control/scan-controller/design/spec.md
Script, scene list and the code that made this video: https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/scan-controller-pcb-20261217/desktop-lpbf/fast-track/control/scan-controller/video/README.md
Questions and discussion: https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/551

Narration: Kokoro TTS (voice af_heart). Slides: matplotlib. Board renders: KiCad. Enclosure: CadQuery.
