# FT-1 scan controller board (issue 551)

**Work in progress (2026-12-17).** A Pico 2-based board that drives the hurrySCAN 25 over isolated RS-422
(XY2-100), gates the laser through an optocoupler and a hardware watchdog, and sets its power with an isolated
0-10 V output. This folder will hold the KiCad files, Gerbers, BOM and pick-and-place, JLC's prices, the simulation
decks and results, the enclosure CAD and the video's render scripts. The README will open with the answer once they
are done.

- [`design/spec.md`](design/spec.md): the circuit, block by block, with part numbers and values.
- [`design/board_spec.json`](design/board_spec.json): the board's outline and connector edge, for the enclosure.

The MCU choice and the case for a custom board are issue 549's (branch `claude/xy2-100-linux-20261217`).
