# Scan controller rev A: inspection and bench list (5 JLC boards, before any laser)

Do A, B and C on every board, in order, **with no laser connected**. If a step fails: switch off, note the step and
what you saw, set the board aside and tell Sterling; it never drives a laser. After a repair, redo A, B and C from the
start. The board prints only part numbers (TP44, SW2), not the names used here: find everything on the
[board map](board_map.png) and its [zoom](board_map_zoom.png). Why: 291 vias sit in SMD pads, so solder can drain
away or bridge ([`FAULTS.md`](../sim/spice/FAULTS.md)). (E) = estimate, (S) = simulated.

**You need:** 10× loupe; multimeter with beeper; 2-channel scope; 24 V bench supply with a current limit; 3 toggle
switches; a 2.0 kΩ ¼ W resistor; plugs for J1 (2-pin, 5.08 mm), J3 (4-pin, 3.81 mm) and J4 (5-pin, 3.81 mm); a
laptop with [`bringup.py`](README.md) and a micro-USB cable; a second Pico with `host_beat.py`; a marker (number the
boards 1-5).

**A. Look, at 10×.** "4-5" = a bridge between neighboring pins 4 and 5 (pin numbers: zoom).

| Where | Look for |
|---|---|
| U57 4-5 (the worst), U57 5-6, U56 4-5-6, U55 4-5, U50 1-2-3, U41 3-4, U42 3-4, U20 5-6, U13 1-2 | a bridge |
| U51 and U52 pins 5-8, U10 and U12 pins 6-8; C60, C61, the C61-C71 gap; Pico pins 28-29, 31-32, 10-11-12 | a bridge |
| U50 1, 2, 4; U55 1, 3, 4; U56 4, 6; U57 6; U51 5, 7; U52 5, 7; U13 1; both ends of R51, R52, R60, R61 | no shiny fillet; a lead not down on its pad |
| U10 1, 5; U12 1, 4, 5; U51 1; U52 8; U53 1, 4, 5, 8 | no solder at the lead's outer end |
| **J1, J3, J4** (green terminal headers) | **flush and not tilted**; underneath, solder fills each hole **all around each pin** |

Their holes are under KEFA's size (data sheets C441204, C441184, p. 1): J1 1.4 mm for 1.0 mm pins (KEFA: 1.6 mm),
J3 and J4 1.2 mm for 0.8 mm (KEFA: 1.4 mm). A header that stands off or tilts, or a pin not soldered all round:
reheat the pin, hold the header flat with a wooden stick, add solder until the hole is full. **If J1 comes loose in
the box:** don't force it, and never drill or ream the holes (their copper lining is the connection). Clear solder
from them with wick; if the pins then go in by hand and it sits flat, solder it (the 0 V pin needs a hot iron). If
not, solder the supply's leads into the holes for the bench (+24 V in pin 1, the square pad under F1), tape them down,
and ask Sterling for the header the holes were drawn for, Phoenix Contact MSTBA 2,5/2-G-5,08.

**B. Unpowered, multimeter, nothing plugged in.** A bridge reads under 1 Ω. Good readings are (E).

| Probe between | Good |
|---|---|
| TP19-TP18; TP20-TP18; U56 pin 6-TP18; R67 left end-TP18 | beeper silent, over 1 kΩ |
| Pico pin 29-TP3; Pico pin 31-TP3 | over 5 kΩ |
| Pico pins 29-31; Pico pins 31-32 | about 20 kΩ |
| across C60; across C61; C61 lower end-TP3 | starts low, climbs past 1 kΩ |
| TP16-TP15; U20 pin 6 (lower edge, second from left)-TP45 | over 50 kΩ; about 1 kΩ or more |
| across R51; across R52 | 10 kΩ or a little less |

**C. Powered: run `python bringup.py`.** It drives the Pico, says what to do and records your answers; you judge each
step. **Set up once:** J2 unplugged; no jumper caps on JP1, JP2, J9. The 2.0 kΩ across J3 pins 1-2 (pin 1 at the
triangle); scope CH1 on its pin 1 lead, ground clip on its pin 2 lead (= TP44 and TP45; TP43 is not the gate). Each
switch from supply + to J4 pin 1 (S1, O₂), 2 (S2, valve) or 3 (S3, safety); supply − to J4 pin 5; all open. **J4 pin
4: the host beat only, never 24 V.** Supply 24 V, 0.3 A limit, off: + to J1 pin 1, − to pin 2; plug J1 only when off.
CH2 on TP19, clip on TP3 (the clips join inside the scope; fine here). Solder wire loops on TP3, TP11, TP14, TP16, TP19.

1. USB unplugged. Hold the Pico's BOOTSEL button, switch on, let go. Pass: D4, D8 on, D7 dim; D5, D6, D9, D60-D62
   off; CH1 < 0.1 V, TP19 < 0.3 V; TP2 5.0 V, TP18 3.3 V (to TP3); TP41 5.0 V, TP40 12-13.5 V (to TP45, S); TP30
   3.3 V (to TP31). Record the current: about 40-80 mA (E), boards within 10 mA. D5 lit or 0.3 A: switch off at once.
2. Off, plug the USB into the laptop, on. Close S1-S3, start the host beat. Pass: D41-D43 on; D60, D61 dimly on
   (shade them, or TP22 and R67's left end read 3.3 V); D62 off.
3. Frames and heartbeat on, GATE_REQ low. Pass: D6 steady; CH1 0 V; D9 off.
4. Press RESET (SW2). Pass: D62 on; CH1 0 V for 10 s (scope NORMAL, rising, 1 V: never triggers).
5. GATE_REQ pulses at 1 kHz; CH2 on TP16. Pass: CH1 is a 0 to 11-13 V square following TP16, every pulse 0.5 ms.
6. While pulsing, open S1; then, after RESET, S2; then both. Pass each time: CH1 stops at once (CH2 on that J4 pin:
   within 0.25 ms, S); D60, D62 off; closing the switch doesn't restart it, RESET does.
7. While pulsing, stop the host beat held high, then (after RESET) held low; CH2 on J4 pin 4. Pass: CH1 stops
   162-333 ms (S) after the beat's last rising edge; D61, D62 off; the beat coming back doesn't restart it, RESET does.
8. RESET, GATE_REQ high for 0.5 s. Pass: CH1 drops after 75-134 ms (S; 324-574 ms = JP2 shorted); D62 off. Then
   pulses without RESET: CH1 stays 0 V. Record the time.
9. GATE_REQ high, and 20 ms later the frames stop (CH2 on TP11); then, after RESET, the heartbeat (CH2 on TP14).
   Pass: CH1 falls within 40 µs of the last SYNC pulse (S: 27-38 µs), then within 7 ms of the last heartbeat
   (S: 3.3-6.1 ms).
10. Frames off (D6 off), RESET, frames on with GATE_REQ low. Pass: CH1 stays 0 V.
11. While pulsing, hold the Pico in reset: a wire from TP3 to Pico pin 30 (RUN), clear of pin 29. Pass: CH1 stops at
    once and stays 0 V; D5, D6 off.

**D. No step finds** a fault that only removes a backup path (chiefly U27's ARM input: Q2, U21 pins 5-6, R33), open
decoupling capacitors and ground pins, or an open input that drifts later; only A screens for them. Commit
`results/board-<N>.csv`. A failed step's likely joints: [README.md](README.md#when-a-step-fails).
