# Atomizer SOP

**AMAZEMET rePowder ultrasonic atomizer, 154 CB** · Revision 2026-12-05 ·
Printable copy: [`atomizer-sop.pdf`](atomizer-sop.pdf)

## How to use this SOP

- Do the sections in order and tick each box as you go.
- Every button step says where the button is:
    - `KEYPAD` is the furnace keypad, the light-gray **GU 500 AMA** panel on the blue cabinet
      (Figures 1 and 2).
    - `SCREEN` is the touchscreen (Figures 3 and 4).
    - **Vacuum Pump** and **Gas Wash** are on both. Press the one the step names.
- Most buttons are on/off switches: press once for on, again for off. A keypad key's light is on
  while the key is on. **Turn on** and **turn off** mean: check the button first and press it only
  if it isn't already in that state. **Press** means press it once.
- Pressures are as the screens show them, relative to the room. About −850 mbar is as low as the
  chamber goes here; 150 mbar is the working over-pressure.
- If the machine does something this SOP doesn't cover and it isn't in
  [Troubleshooting](#11-troubleshooting), stop heating (`KEYPAD` **Generator Stop**) and contact a
  trained operator before you go on.

## 1. Safety (every run)

1. Only trained operators run the atomizer or handle the transducer, the ultrasonic stack and
   parts inside the machine.
2. Check that the ground wire is attached before every start.
3. Wear gloves whenever you touch the machine. Skin oils mark the parts and the powder.
4. Wear hearing protection while the ultrasonics or the induction generator run.
5. Wear the full-face P3 respirator to open the chamber or handle powder.
6. Never open the chamber above room pressure. Vent it first.
7. Never clean with compressed air once powder has been in the machine: fine powder can ignite.
   Keep the Class D extinguisher at hand.
8. Never drop, wet or overheat the transducer. Carry the stack by its housing, keep the
   protective cover on, and keep the ultrasonic cable (about 1000 V) off the floor.
9. Keep at most two argon or nitrogen cylinders in the booth, not manifolded, and no dewar.

## 2. The controls

![Figure 1. Furnace cabinet: main switch, red rocker switch and the green light.](img/fig1-furnace-cabinet.jpg)

*Figure 1. Furnace cabinet.*

![Figure 2. Furnace keypad (KEYPAD).](img/fig2-furnace-keypad.jpg)

*Figure 2. Furnace keypad (`KEYPAD`). The five blank keys under the screen do what the screen
shows above them: Temp −, Temp +, Prog −, Prog +, Prog. Setup.*

![Figure 3. Touchscreen main page (SCREEN), with close-ups of its left half (A) and right half (B).](img/fig3-touchscreen-main.png)

*Figure 3. Touchscreen, main page (`SCREEN`). A: chamber buttons. B: ultrasonics and readings.*

![Figure 4. Touchscreen, Advanced Ultrasonics page.](img/fig4-touchscreen-ultrasonics.png)

*Figure 4. Touchscreen, Advanced Ultrasonics page. Use it to check the amplitude and the scan.*

## 3. Start Up

1. Turn on the recording cameras. Free up phone storage.
2. Put on gloves and the lab coat.
3. Check the ground wire. Look the machine over: no leaks or damaged wires, clean inside and out.
4. Check the oil in the vacuum pump: between min and max in the sight glass.
5. Check the water level in the heat exchanger.
6. Argon (Figure 5): open the cylinder valve, write down the cylinder pressure, and set the
   delivery pressure to **8 bar (116 psi)**. An Al run uses about 100–160 psi of the cylinder, a
   copper run 300–350 psi.
7. Open the chilled-water valves about **20°**. Without chilled water the atomizer runs only until
   heat builds up, then shuts itself down.
8. Open the compressed-air valve: about 4 bar at the machine. The ultrasonics won't run without it.
9. Turn the **main switch** ON (Figure 1). Log in on the `SCREEN`, open the program, and wait
   about 10 s for the furnace to connect.

![Figure 5. Argon cylinder and regulator.](img/fig5-argon-regulator.jpg)

*Figure 5. Argon cylinder and regulator.*

![Figure 6. Heat exchanger.](img/fig6-heat-exchanger.jpg)

*Figure 6. Heat exchanger.*

## 4. Load the Furnace

Do this before the ultrasonic stack goes in: the graphite nut under the crucible is reached
through the chamber door.

1. Nozzle: look for light through the bore and lift any globs off the outlet with tweezers. If it
   is closed, drill it out by hand. Graphite 0.5 mm is standard; use 0.7 mm for Al-Si-Mg or alloys
   that clog.
2. Crucible: boron-nitride coated, a thin coat sprayed the night before, dry.
3. Rebuild: nozzle in its holder, white side up; crucible snug but never forced (graphite cracks);
   graphite seal, bottom insulation, crucible into the coil, graphite nut on from below. Line the
   crucible's thermocouple hole up with the thermocouple at the back right.
4. Line the side insulation's hole up with the thermocouple port, and bend the thermocouple close
   to the crucible (Figure 7). Push the top insulation ring in so its rim doesn't catch the silica
   insulation.
5. Sealing rod: the tip must be clean and smooth. Stand it on the nozzle, swing the arm down and
   put the safety pin in. If the rod is up, press `KEYPAD` **Sealing Rod** to lower it onto the
   nozzle.
6. Splash disc in the collection cup's top flange; cup clamped on with its valve open
   (Figure 9); catch bowl in the chamber (Figure 8).
7. Charge: clean it with IPA and weigh it. At most 20 mm across; 250–300 g for Al.
8. Clean the furnace seal and the surface it touches with IPA. Close the lid and adjust the latch
   until nothing hisses.

![Figure 7. Furnace with the lid open.](img/fig7-furnace-top.jpg)

*Figure 7. Furnace with the lid open.*

## 5. Configure the Ultrasonic Tower

Pick the booster to suit the plate:

| Booster | Plate | Powder | Scan reads |
| --- | --- | --- | --- |
| 1:1.5 (amplifying) | Carbon fibre. Carbon fibre works only on this booster, and this booster cracks metal plates | Coarsest, easiest | about 40,100 Hz |
| 1:1 | Metal (Mo) | Middle | 40,000–40,200 Hz |
| 1.5:1 (reverse) | Mo only (carbon fibre drips and doesn't atomize) | Finest | about 39,600 Hz |

1. Choose the booster. Orient it in the housing so the wide flange matches the seal and then the
   connection point on the atomizer.
2. Check that the housing's O-ring is in. Bolt on the housing with its 4 bolts until snug. No extra
   force.
3. Clean the threads and the two double-threaded connectors with IPA.
4. With the connectors, hand-twist the transducer onto the outer end of the booster (it is very
   expensive: don't drop it). Then hand-twist the long lower sonotrode onto the chamber end.
5. Torque in the soft-jaw vise, holding the other part with a second wrench: transducer to booster
   **65 N·m**, booster to lower sonotrode **60 N·m**. All joints tighten clockwise. The torque
   wrench clicks at the set torque; check its direction arrow.
6. Bolt the protective cover over the transducer. Plug in and lock the cable, connect the air line,
   and hang the cable on its holder.
7. `SCREEN`: turn on **Transducer Cooling**, then press **Ultrasonic Scan**. You need one peak
   between **39,500 and 40,500 Hz** (table above). If not, take the stack apart, clean it and
   re-torque.
8. Put the splash plate (protective plate) inside the atomizer.
9. Put the seal over the lower sonotrode and onto the housing flange. Insert the lower sonotrode
   into the atomizer and hand-tighten the seal clamp.
10. Hand-twist the double-threaded connector all the way into the lower sonotrode.
11. Slide the plate onto the connector. Check for flat, gap-free contact with the lower sonotrode.
12. Hand-twist on the upper sonotrode.
13. Torque the upper sonotrode to the lower one at **50 N·m** (two 17 mm wrenches).
14. Turn the plate perpendicular to the door it is mounted on (Figure 8).
15. Set the height with the Mo gauge plate so the plate sits between the Sharpie lines on the upper
    sonotrode. Write down the setting.
16. Scan again. Then wet-test: put a few drops of IPA on the plate, turn on `SCREEN`
    **Ultrasonic Start**, and watch. The whole plate should atomize; if only half of it does, the
    plate is cracked: replace it. Turn off **Ultrasonic Start**.
17. With the door open, check that the stream will land high on the plate and centred, clear of the
    upper sonotrode. For copper on a W-coated plate, aim at the tip.
18. `SCREEN`: turn off **Transducer Cooling**. Wipe the seals with IPA and close the door.

![Figure 8. Atomizing chamber, door open.](img/fig8-atomizing-chamber.jpg)

*Figure 8. Atomizing chamber with the door open.*

## 6. Atomizer Trial

Start with the material loaded, the ultrasonic tower in, and the chamber and furnace closed.
`KEYPAD` **Prog. Setup** (fifth blank key): check Melting Pressure is just below 0.15 bar (the
chamber's 150 mbar), Graining Pressure 0.19 bar and Turbo 1.5 bar.

### Cold purge

1. `KEYPAD`: check that the green light on **Generator Stop** is on. If it isn't, flip the red
   rocker switch down, then up (Figure 1).
2. `SCREEN`: turn on **Pressure Control**.
3. `KEYPAD`: turn on **Vacuum Pump**.
4. `KEYPAD`: press **Gas Wash**. The furnace runs 5 purge cycles. Wait for it to finish.
5. `KEYPAD`: turn on **Melting Pressure**.
6. `SCREEN`: turn off **Pressure Control**.
7. `SCREEN`: turn on **Vacuum Pump** and **Vacuum Valve**. Wait until Chamber Pressure stops
   falling, at about −850 mbar.
8. `SCREEN`: turn off **Vacuum Valve** and **Vacuum Pump**. Turn on **Protective Gas** to let
   argon in. At −100 mbar, turn it off.
9. `SCREEN`: turn on **Vacuum Pump** and **Vacuum Valve** again. Wait for about −850 mbar.
10. `SCREEN`: turn off **Vacuum Valve** and **Vacuum Pump**. Turn on **Pressure Control** and wait
    for 150 mbar.
11. Heat exchanger: turn the red switch ON (Figure 6). Open the chilled-water valves further, from
    20° to about **30°**. Wait until the `KEYPAD` warning "Cooling water flow low" goes away.
12. Put on hearing protection.

### 250 °C wash

13. `KEYPAD`: set the setpoint to **250 °C** with **Temp −** (Figure 2). Do this before Generator
    Start: the setpoint keeps the last run's value.
14. `KEYPAD`: press **Generator Start**. Heating begins. Wait for 250 °C.
15. `KEYPAD`: turn off **Melting Pressure**. Turn on **Vacuum Pump**, then press **Gas Wash**.
    Leave the chamber's Pressure Control on.
16. When the Gas Wash finishes: `KEYPAD` turn on **Melting Pressure**.
17. `SCREEN`: turn off **Pressure Control**. Turn on **Vacuum Pump** and **Vacuum Valve**. Wait
    for about −850 mbar.
18. `SCREEN`: turn off **Vacuum Valve** and **Vacuum Pump**. Turn on **Pressure Control** and wait
    for 150 mbar.

### 500 °C wash

19. `KEYPAD`: set **500 °C** (**Temp +**). Wait for it.
20. `KEYPAD`: turn off **Melting Pressure**. Turn on **Vacuum Pump**, then press **Gas Wash**.
    Leave the chamber's Pressure Control on.
21. When the Gas Wash finishes: `KEYPAD` turn on **Melting Pressure**.
22. `SCREEN`: turn off **Pressure Control**. Turn on **Vacuum Pump** and **Vacuum Valve**. Wait
    for about −850 mbar.
23. `SCREEN`: turn off **Vacuum Valve** and **Vacuum Pump**. Turn on **Pressure Control** and wait
    for 150 mbar.
24. `SCREEN`: read **Oxygen Accurate**. The low 20s (ppm) is ideal. Above **29 ppm**, repeat steps
    20–24.

### Melt

25. `KEYPAD`: set **840 °C**. (Copper: see [Copper Alloys](#9-copper-alloys-nab-630-bronze).)
26. When the rods start to sink, lower the setpoint to **800 °C** (Al only; copper stays at
    1300 °C). Signs of melting: the temperature dips and the generator beeps faster.
27. Once it is all molten, hold **2 minutes** to mix. No longer: the melt only oxidizes. Don't
    change the furnace pressures once the metal is liquid.

### Atomize

28. `SCREEN`: turn on **Transducer Cooling**. Without it the scan stops with "no air pressure".
29. `SCREEN`: press **Ultrasonic Scan**. Scanned Freq. should read 39,500–40,500 Hz (just above
    40 kHz; about 39,600 Hz with the 1.5:1 booster).
30. `SCREEN`: set the amplitude slider to **90 %**. Check the number on the Advanced Ultrasonics
    page (Figure 4; the waveform key on the right edge opens it, Figure 3B) and write it down.
31. `SCREEN`: turn on **Ultrasonic Start**. Frequency and Power must stop reading 0. The plate must be
    vibrating before any metal comes out.
32. `KEYPAD`: turn on **Graining Pressure**, then press **Sealing Rod** (lifts the rod). The melt
    pours and starts to atomize.
33. Watch the plate for the whole pour; check it is catching the stream. Use `KEYPAD`
    **Turbo Press.** in short presses (1.5 bar while held) to:
    1. push more metal onto the plate to start atomizing (on carbon fibre, hold it from the start
       until the plate is clearly atomizing);
    2. correct the stream's direction;
    3. clear the nozzle if it clogs, especially near the end.
34. Raise the amplitude only if it isn't atomizing. Write down any change.
35. Keep an eye on the `KEYPAD` display. If the generator trips, heating stops and the nozzle
    freezes.

### End of run

36. When the crucible is empty, give one last **Turbo Press.** to clear the nozzle. Then quickly:
    `KEYPAD` press **Sealing Rod** (lowers the rod), turn on **Melting Pressure** (back from
    graining to melting pressure), press **Generator Stop**; `SCREEN` turn off
    **Ultrasonic Start**.
37. `SCREEN`: once the vibration has stopped, turn off **Transducer Cooling**.
38. `KEYPAD`: set the setpoint to **250 °C**, ready for the next run. Heating is already off.
39. Write the [run log](#10-run-log) now. The machine keeps none.

## 7. Cool Down and Shut Down

1. Wait until the furnace is at about **400 °C**. Above 500 °C graphite degrades fast in air.
2. `KEYPAD`: turn off **Melting Pressure**, and **Graining Pressure** if its light is on.
3. Put on the respirator.
4. `SCREEN`: turn off **Pressure Control**, then press **Vent Valve**. Open the chamber, and the
   furnace lid for faster cooling. Don't touch the graphite nut under the furnace.
5. Write down the argon cylinder pressure and close the cylinder valve (Figure 5). A cylinder left
   open leaks empty.
6. At about **100 °C**: heat exchanger OFF (Figure 6), close the chilled water and the compressed
   air.
7. Below **80 °C** (the program won't close above that): close the program on the `SCREEN`, then
   turn the main switch OFF (Figure 1).
8. Close the furnace lid against dust.

## 8. Powder Collection and Cleaning

Wear the respirator, gloves and lab coat.

1. Lay the laminated paper under the chamber opening to catch powder.
2. Brush powder off the plate, cone, view port and catch bowl into the collection cup with the
   anti-static brushes. Let the dust settle.
3. Close the cup's valve and take off the cup (Figure 9). It is heavier than it looks: support it
   while you open the clamp. Pour the powder into a jar and clean the cup.
4. Label the jar with a new 6-character code and add a row to the Excel sheet.
5. Collect, bag and label the splashes from the splash plate. Weigh the powder, splashes,
   catch-bowl metal and crucible leftovers separately. Unatomized metal is feedstock, not waste.
6. Clean the chamber door, sonotrode and plate. Take the plate off if it is cracked or the metal
   won't lift off. Never grind a plate; keep each plate to one alloy and log its condition.
7. Clean the chamber, view port, crucible and crucible stand, and the splash plate and cone down to
   the cup. Vacuum with the ATEX vacuum, then wipe. Never use compressed air.
8. Once the furnace can be touched: take out the slag, check or drill the nozzle, rebuild the
   furnace.
9. Wipe every seal and the surface it touches with IPA before closing: chamber door, collection
   chamber, cup, furnace.
10. Reattach the cup with its valve open.
11. Wipe the screens and handles with IPA.
12. Sweep outside the yellow lines. Sweepings go in the Solid Material Waste bucket and full vacuum
    liners in the labelled metal bucket. Request a Risk Management pickup when one is full.
13. Store the jar and the leftover metal in the closet.
14. Upload the day's videos to YouTube as "M/D/YYYY Atomizer Run Video #" in the Atomizer Runs
    playlist, and post the links in
    [#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159).

![Figure 9. Collection cup under the chamber.](img/fig9-collection-cup.jpg)

*Figure 9. Collection cup under the chamber.*

## 9. Copper Alloys (NAB, 630 bronze)

What changes from the Al procedure:

1. Use the copper set: its own crucible, nozzle and sealing rod. Keep copper and Al residues apart
   (Al with copper oxide is a thermite pair).
2. Fit a new hBN 0.5 mm nozzle and a new W-coated carbon-fibre plate for every run; 1:1.5 booster,
   amplitude 90 %.
3. BN-coat the crucible in light passes in the fume hood, dry it overnight, and cure it empty under
   argon before the run. A fresh, uncured coat smokes at 500 °C.
4. Melt at **1300 °C**, the hard maximum. Hold 2 minutes after the reading is back at 1300 °C.
5. Aim the stream at the plate's tip. Hold **Turbo Press.** from the start of the pour until it is
   clearly atomizing. If metal piles up, move the stream to a fresh spot.
6. NAB powder contains Ni, a skin sensitizer: wear gloves for all powder handling.
7. Do the full clean (about 1 h) before the next Al run, and keep separate sieves for each alloy
   family.

## 10. Run Log

Post one entry per run in
[#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159):

1. Date, run number and operator.
2. Alloy (check the name), form and weighed mass of the charge.
3. Plate (material, size, ID, use count), booster, nozzle, gauge-plate setting.
4. Scan frequency; amplitude at the start and any change.
5. O₂ after each wash, before the pour and after it.
6. Melt and hold temperatures; hold time.
7. Graining and turbo pressures, set and displayed.
8. Argon cylinder pressure at the start and the end.
9. What happened; weights of powder, splashes and leftovers; the powder's 6-character code; video
   links.

## 11. Troubleshooting

| What you see | What to do |
| --- | --- |
| Vacuum stops near −850 mbar | Normal: at our altitude the gauge bottoms out near −0.85 bar. |
| "Pressure crucible" warning | Normal (sensor calibration). If the furnace can't reach −0.85 bar or the lid hisses, check the sealing rod, the seals and the latch. |
| Chamber won't pump down | Usually the collection cup's flange or valve: wipe with IPA and re-clamp. |
| "Cooling water flow low" | Heat exchanger on; chilled-water valves open. |
| "Water too cold" | Close the chilled-water valves a little. |
| Ultrasonics won't start; "no air pressure" | Compressed air on; `SCREEN` **Transducer Cooling** on. |
| Scan off range or with two peaks | Run a short burst of vibration (`SCREEN` **Ultrasonic Start** on, then off), then scan again. If it is still off, take the stack apart, clean the threads and re-torque. |
| Melt pours but nothing atomizes; Frequency and Power read 0 | **Ultrasonic Start** wasn't pressed. Vibration must be on before the sealing rod lifts. |
| Stream lands on the upper sonotrode | Pull the stack back. Next time, check where the stream lands with the door open. |
| Steady drips onto a carbon-fibre plate, no powder | The 1.5:1 booster doesn't work with carbon fibre: use a Mo plate or the 1:1.5 booster. |
| Melt shoots out too fast or misses the plate | Lower the graining pressure; move the plate closer and higher. |
| Thin stream gathers on the plate | The plate is too cold: **Turbo Press.** to push more metal on. |
| Copper won't start atomizing | Turbo from the start; new plate and nozzle; aim at the tip; full 2-minute hold. |
| Stream bends | Oxide at the nozzle: steer with the plate; purge better next time. |
| Nozzle clogs | Pulse **Turbo Press.** Once cool, drill it out by hand. |
| Temperature falls mid-pour, nozzle freezes | The generator tripped. Watch its display through the pour. |
| O₂ stays at 45–70 ppm | More 500 °C washes; check the seals. |
| O₂ climbs during the run | A leak: clean the seals again; add a 500 °C wash next time. |
| Argon cylinder empties early | Close the cylinder after every run; leak-check the regulator with soapy water. |
| Furnace lid hisses | Adjust the latch. |
| Smoke at 500 °C | A fresh, uncured BN coat: cure it before the run. |

## 12. Maintenance

1. Daily: coolant level; look for cooling leaks; look over the furnace, cabinet and seals.
2. Weekly: pump oil, ISO-KF clamps tight, the control cabinet. Every few weeks: drain the vacuum
   pump's oil-mist canister.
3. Every 20 h of running: safety filter, flapper-valve seals, vacuum-pump filter.
4. Monthly: dust, loose screws, the chamber mechanism.
5. About every 2 months: the HEPA filter, into a metal tray with sand (fine dust can self-ignite).
6. Quarterly: lubricate the chamber hinges.
7. Yearly: fans, coolant, pump oil, and a leak check of the whole system.
