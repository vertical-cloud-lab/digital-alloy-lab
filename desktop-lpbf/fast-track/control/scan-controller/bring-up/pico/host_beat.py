# Host beat for the scan controller's bench test (CHECKLIST.md steps 2 and 7), issue 551.
#
# Run this on a SECOND Pico (any Pico or Pico 2 with MicroPython), never on the board's own Pico: the point of the
# host-beat permit (P2) is that it doesn't depend on the board's Pico. A signal generator does the same job: a 0/3.3 V
# square wave at 20 Hz into J4-4, its ground on J4-5.
#
# Copy it to that Pico as main.py:   mpremote connect <port> cp host_beat.py :main.py   (then unplug and replug)
# Wire:  this Pico's GP15 (pin 20, the last pin on the BOOTSEL-button side) -> J4-4
#        this Pico's GND  (pin 18, two pins up from it)                    -> J4-5
# Power it from any USB port or charger.
#
# The BOOTSEL button steps through three modes, starting with BEAT:
#   BEAT       a 20 Hz square wave, 0/3.3 V           LED blinks twice a second
#   HELD HIGH  3.3 V, no edges (step 7a)              LED on
#   HELD LOW   0 V, no edges (step 7b)                LED off
# Into J4-4's 470 ohm input and opto LED, 3.3 V drives about 4 mA (spec.md section 6, IN4). Never wire J4-4 to 24 V.

import time
import rp2
from machine import Pin

out = Pin(15, Pin.OUT, value=0)
led = Pin("LED", Pin.OUT, value=0)
MODES = ("BEAT", "HELD HIGH", "HELD LOW")
mode = 0
level = 0
t_beat = time.ticks_ms()
print("host beat: BEAT (20 Hz on GP15); press BOOTSEL to step through", ", ".join(MODES))

while True:
    now = time.ticks_ms()
    if rp2.bootsel_button():
        mode = (mode + 1) % 3
        print("host beat:", MODES[mode])
        while rp2.bootsel_button():           # wait for the release
            time.sleep_ms(10)
        time.sleep_ms(50)
    if mode == 0:
        if time.ticks_diff(now, t_beat) >= 25:  # toggle every 25 ms: 20 Hz
            t_beat = time.ticks_add(t_beat, 25)
            level ^= 1
            out.value(level)
        led.value((now // 250) % 2 == 0 and (now // 125) % 2 == 0)
    elif mode == 1:
        out.value(1)
        led.value(1)
    else:
        out.value(0)
        led.value(0)
    time.sleep_ms(1)
