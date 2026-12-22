# Atomizer SOP

**AMAZEMET rePowder ultrasonic atomizer, 154 CB** · Revision 2026-12-22 ·
Printable copy: [`atomizer-sop.pdf`](atomizer-sop.pdf)

## Contents

- [How to use this SOP](#how-to-use-this-sop)
- [1. Safety (every run)](#1-safety-every-run)
- [2. The controls](#2-the-controls)
- [3. Start Up](#3-start-up)
- [4. Load the Furnace](#4-load-the-furnace)
- [5. Configure the Ultrasonic Tower](#5-configure-the-ultrasonic-tower):
  [Take the tower apart](#take-the-tower-apart) ·
  [Build the tower](#build-the-tower) ·
  [Put the tower in the door](#put-the-tower-in-the-door) ·
  [The tower in place](#the-tower-in-place)
- [6. Atomizer Trial](#6-atomizer-trial):
  [Cold purge](#cold-purge) · [250 °C wash](#250-c-wash) · [500 °C wash](#500-c-wash) ·
  [Melt](#melt) · [Atomize](#atomize) · [End of run](#end-of-run)
- [7. Cool Down and Shut Down](#7-cool-down-and-shut-down)
- [8. Powder Collection and Cleaning](#8-powder-collection-and-cleaning):
  [Brush the chamber down](#brush-the-chamber-down-top-to-bottom) ·
  [Label and weigh](#label-and-weigh) ·
  [Get the tower ready](#get-the-tower-ready-for-the-next-run) ·
  [Rebuild the furnace](#take-apart-and-rebuild-the-furnace) · [Finish](#finish)
- [9. Copper Alloys (NAB, 630 bronze)](#9-copper-alloys-nab-630-bronze)
- [10. Run Log](#10-run-log)
- [11. Troubleshooting](#11-troubleshooting)
- [12. Maintenance](#12-maintenance)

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
- The ultrasonic tower has a video of taking it apart and building it back: scan the QR code in
  [Section 5](#5-configure-the-ultrasonic-tower) or open <https://youtu.be/yGVLBjf8XTs>.
- If the machine does something this SOP doesn't cover and it isn't in
  [Troubleshooting](#11-troubleshooting), stop heating (`KEYPAD` **Generator Stop**) and contact a
  trained operator before you go on.

## 1. Safety (every run)

1. Only trained operators run the atomizer or handle the transducer, the ultrasonic tower and
   parts inside the machine.
2. Check that the ground wire is attached before every start.
3. Wear gloves whenever you touch the machine or the powder. Mainly for your own safety: the
   powders can be toxic. Gloves also keep skin oils off the parts and the powder.
4. Wear hearing protection while the ultrasonics or the induction generator run.
5. Wear the full-face P3 respirator whenever the chamber is open or you handle powder.
6. Never open the chamber above room pressure. Vent it first.
7. Never clean with compressed air once powder has been in the machine: fine powder can ignite.
   Keep the Class D extinguisher at hand.
8. The transducer is very sensitive to knocks: a bump that makes it ring can be enough to damage
   it. Never knock it or drop it, and never wet or overheat it. Carry the tower by its protective
   cup, keep the cup on, and keep the ultrasonic cable (about 1000 V) off the floor.

## 2. The controls

![Figure 1. Furnace cabinet: main switch, red rocker switch and the green light.](img/fig1-furnace-cabinet.jpg)

*Figure 1. Furnace cabinet.*

![Figure 2. Furnace keypad (KEYPAD).](img/fig2-furnace-keypad.jpg)

*Figure 2. Furnace keypad (`KEYPAD`). The five blank keys under the screen do what the screen
shows above them: Temp −, Temp +, Prog −, Prog +, Prog. Setup.*

![Figure 3. Touchscreen main page (SCREEN), with close-ups of its left half (A) and right half (B).](img/fig3-touchscreen-main.png)

*Figure 3. Touchscreen, main page (`SCREEN`). A: chamber buttons. B: ultrasonics and readings.*

![Figure 4. Touchscreen, Advanced Ultrasonics page.](img/fig4-touchscreen-ultrasonics.png)

*Figure 4. Touchscreen, Advanced Ultrasonics page. Use it to check the scan. Set the amplitude with the
slider under the status lights.*

## 3. Start Up

1. Free up phone storage, then turn on the recording cameras.
2. Put on gloves and the lab coat.
3. Turn the **main switch** ON (Figure 1). Log in on the `SCREEN`, open the program, and wait
   about 10 s for the furnace to connect.
4. Check the ground wire. Look the machine over: no leaks or damaged wires, clean inside and out.
5. Check the oil in the vacuum pump: between min and max in the sight glass.
6. Check the water level in the heat exchanger, and look at its pressure gauge (Figure 6).
7. Argon (Figure 5): open the cylinder valve and write down the cylinder pressure for the run log.
   The delivery pressure should read **8 bar (116 psi)**. The adjusting handle is set when the argon
   tank is installed and only needs to be turned if the delivery pressure gauge does not read ~8 bar.
8. Open the compressed-air valve all the way. The ultrasonics can't run without it.

The heat exchanger and the chilled water stay off until the cold purge is done
([trial step 11](#cold-purge)).

![Figure 5. Argon cylinder and regulator.](img/fig5-argon-regulator.jpg)

*Figure 5. Argon cylinder and regulator.*

![Figure 6. Heat exchanger.](img/fig6-heat-exchanger.jpg)

*Figure 6. Heat exchanger.*

## 4. Load the Furnace

The furnace should already be clean and rebuilt from the last run
([Section 8](#take-apart-and-rebuild-the-furnace)). If it isn't, do that first.

1. Open the furnace lid. Check that everything is in place and clean (Figure 7): nozzle, crucible,
   insulation cylinder and top insulation plate, thermocouple, and the sealing rod standing on the
   nozzle with its safety pin in.
2. Weigh the charge, and write down the material and its mass for the run log. Use at least
   **250 g** of an aluminum alloy (250–300 g is the usual charge) or about **550 g** of 630 bronze
   (two of its cut slugs, about 270 g each).
3. Put the charge in carefully, so it doesn't scratch the crucible wall or drag the top insulation
   plate in with it.
4. The top insulation plate must sit pushed slightly back, toward the blue cabinet. Otherwise its
   edge catches when the lid closes.
5. Wipe the furnace seal, and the face of the lid it touches, with an IPA cloth. Close the lid and
   check that it seals.

![Figure 7. Furnace with the lid open.](img/fig7-furnace-top.jpg)

*Figure 7. Furnace with the lid open.*

## 5. Configure the Ultrasonic Tower

<table class="video"><tr>
<td><img src="img/qr-tower-tutorial.png" width="120" alt="QR code for the tower tutorial video"></td>
<td><strong>Video: taking the ultrasonic tower apart and building it back</strong><br>
Scan the code or open <a href="https://youtu.be/yGVLBjf8XTs">https://youtu.be/yGVLBjf8XTs</a><br>
Watch it before you work on the tower the first time, or whenever a step below isn't clear.</td>
</tr></table>

The tower, from the outside in: the **transducer** and the **booster** in its **booster housing**,
inside the **protective cup**, outside the door (Figure 9); then the **lower sonotrode**, the
**plate** and the **upper sonotrode** inside the chamber (Figure 8). The **tower clamp** holds it
all on the ultrasonic tower door, the chamber door on the left side of the atomizer. Figures 8 and 9,
at the end of this section, show the tower in place.

Pick the booster to suit the plate:

| Booster | Plate | Powder | Scan reads |
| --- | --- | --- | --- |
| 1:1.5 (amplifying) | Carbon fiber. Carbon fiber works only on this booster, and this booster cracks metal plates | Coarsest, easiest | about 40,100 Hz |
| 1:1 | Metal (Mo) | Middle | 40,000–40,200 Hz |
| 1.5:1 (reverse) | Mo only (carbon fiber drips and doesn't atomize) | Finest | about 39,600 Hz |

### Take the tower apart

**Turn off the ultrasonic system before configuring the tower.** Clean the chamber first
([Section 8](#8-powder-collection-and-cleaning)), and wear the respirator. Figure 10 shows each
step.

1. Unplug the two blue air tubes and the cable from the transducer, and hang them on their holder.
2. Open the ultrasonic tower door slowly, turning it as it opens so neither the tower nor the
   plate knocks the chamber.
3. Using #17 wrenches, unscrew the upper sonotrode counterclockwise. Take the plate off.
4. The tower is heavy: be ready for its weight once released. Hold the tower by the transducer's
   protective cup, open the tower clamp (Figure 9), and lower the tower out the port. Be careful
   not to bump it into anything.
5. Moving to the table, take out the protective cup's 4 screws and pull the transducer out the
   top, being careful not to bump the transducer. Wipe off any powder with IPA wipes.
6. Clamp the booster in the vise's soft jaws. With the #18 and #17 wrenches, unscrew the
   transducer counterclockwise. Put it down where it can't roll or be knocked.
7. Take out the booster housing's 4 hex screws and lift the housing off.
8. To change the booster: unscrew the lower sonotrode from the booster and turn the booster around
   (1:1.5 one way, 1.5:1 the other). A spare lower sonotrode already carries the 1:1 booster.

![Figure 10. Taking the ultrasonic tower apart, from the tutorial video.](img/fig10-tower-take-apart.jpg)

*Figure 10. Taking the tower apart (stills from the tutorial video).*

### Build the tower

Figure 11 shows the steps.

1. Check that every seal is clean and in its groove: the booster housing's sealing ring and the
   tower seal. Clean anything dirty with IPA. A missing seal leaks.
2. Booster housing: sealing ring in, housing over the booster so its wide flange matches the seal and then
   the connection point on the atomizer, holes lined up. Tighten its 4 hex screws until snug, no
   extra force.
3. With the double-threaded connectors, hand-twist the transducer onto the outer end of the
   booster and the lower sonotrode onto the inner end. The transducer is very expensive: don't
   drop it or bump it on anything.
4. Torque, holding the other part with a second wrench on its flats: transducer to booster
   **65 N·m**, booster to lower sonotrode **60 N·m**. Every joint tightens clockwise: flip the
   torque wrench's head so it works clockwise, set the value, and pull until it clicks.
5. Slide the protective cup back on, line up its screw holes, and tighten its 4 screws until snug.
   Everything must be tight: anything loose upsets the vibration and the plate may not atomize.
6. Plug in and lock the cable and the two air tubes, and hang the cable on its holder.
7. **TEST THE TOWER.** `SCREEN`: turn on **Transducer Cooling**, then press **Ultrasonic Scan**.
   **A correct scan shows one peak and one trough across the whole scan, with Scanned Freq.
   between 39,500 and 40,500 Hz** (table above). If not, take the tower apart, clean it and torque
   it again.

### Put the tower in the door

8. Hang the guard plate (protective plate) on the inside of the door (Figure 8), if it isn't
   already there.
9. Put the tower seal over the lower sonotrode and onto the housing flange. Bring the tower up into
   the door gently and hold it while you fit the tower clamp: until the clamp is tight it doesn't
   hold the tower. Tighten the clamp as tight as you can by hand.
10. Hand-twist the double-threaded connector all the way into the lower sonotrode.
11. Slide the plate onto the connector, seated flat on the lower sonotrode with no gap. A plate that
    isn't seated can crack when the sonotrodes are tightened, and won't atomize well.
12. Hand-twist on the upper sonotrode. Leave the plate turned a little past square: tightening
    swings it over.
13. Torque the upper sonotrode to the lower one at **50 N·m** (#17 wrench on the lower
    sonotrode's flats).
14. Turn the plate perpendicular to the door with the handles on the protective cup (Figure 9).
15. Set the height of the tower with the gauge plate (the short Mo strip). Using your finger, press
    the gauge plate flat in the back view port's window seal (Figure 8) and against the back
    glass. Its front end must come between the two Sharpie lines on the upper sonotrode. If it
    doesn't, slide the tower up or down with the protective cup handles and measure again. Doing
    this roughly positions the plate in the right place for atomizing.
16. Check that the plate is still perpendicular to the door.
17. **TEST THE PLATE.** Scan again (`SCREEN` **Ultrasonic Scan**). Turn on `SCREEN` **Ultrasonic Start**. Wet-test by squirting
    some IPA on the plate. **The whole plate should atomize evenly.** If there is a crack in the
    plate it should be visible in the atomizing lines. **Replace the plate if it is cracked.** If
    the plate doesn't atomize at all, adjust the ultrasonic settings or rebuild the tower. Turn off
    **Ultrasonic Start**.
18. `SCREEN`: turn off **Transducer Cooling**. Wipe the door seal and the face it closes on with
    IPA, and close the door. Check that the air tubes and the cable are still plugged in.

![Figure 11. Building the ultrasonic tower and putting it back, from the tutorial video.](img/fig11-tower-rebuild.jpg)

*Figure 11. Building the tower and putting it back (stills from the tutorial video).*

### The tower in place

![Figure 8. Atomizing chamber, ultrasonic tower door open.](img/fig8-atomizing-chamber.jpg)

*Figure 8. Atomizing chamber with the ultrasonic tower door open.*

![Figure 9. Ultrasonic tower door from outside.](img/fig9-tower-door.jpg)

*Figure 9. The ultrasonic tower door from outside.*

## 6. Atomizer Trial

Start with the material loaded, the ultrasonic tower in, and the chamber and furnace closed.

**Seals.** Every seal must be clean and close fully: the furnace lid seal, the ultrasonic tower
door seal, the collection cone's seal at the base of the chamber, and the seal between the
collection cup and the cone. A leak shows up as oxygen that stays high after the purges, or as
pressure that won't hold or won't reach its set value. Check these seals first when that happens.

**Pressures.** `KEYPAD` **Prog. Setup** (fifth blank key) shows the pressure settings. What we
normally use, as an example, not a rule (other values may work better): Melting Pressure just
below 0.15 bar (the chamber's 150 mbar), Graining Pressure 0.19 bar, Turbo 1.5 bar.

### Cold purge

1. `KEYPAD`: check that the green light on the bottom-right key (the one with no label) is on
   (Figure 1). If it isn't, flip the red rocker switch down, then up.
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
11. Heat exchanger: turn the red switch ON (Figure 6) and open the chilled-water valves about
    **30°**. Wait until the `KEYPAD` warning "Cooling water flow low" goes away. Without chilled
    water the furnace heats only until heat builds up, then shuts itself down.
12. Put on hearing protection.

### 250 °C wash

13. `KEYPAD`: bring the setpoint to **250 °C** with **Temp −** or **Temp +** (Figure 2) before you
    press Generator Start.
14. `KEYPAD`: press **Generator Start**. Heating begins. Wait for 250 °C.
15. `KEYPAD`: turn off **Melting Pressure**. Turn on **Vacuum Pump**, then press **Gas Wash**.
    Leave the chamber's Pressure Control on.
16. When the Gas Wash finishes: `KEYPAD` turn on **Melting Pressure**.
17. `SCREEN`: turn off **Pressure Control**. Turn on **Vacuum Pump** and **Vacuum Valve**. Wait
    for about −850 mbar.
18. `SCREEN`: turn off **Vacuum Valve** and **Vacuum Pump**. Turn on **Pressure Control** and wait
    for 150 mbar.

### 500 °C wash

19. `KEYPAD`: set **500 °C** with **Temp +**. Wait for it.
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

25. `KEYPAD`: raise the setpoint with **Temp +** to melt the charge:
    - Aluminum alloys: **1000 °C**.
    - Copper alloys (630 bronze, NAB): **1300 °C**, the hard maximum (Section 9).
26. Watch for melting: the temperature reading dips, the generator beeps faster, and the rods
    start to sink.
27. Aluminum only: once the rods start to sink, lower the setpoint to **800 °C**. The reading
    settles at about 810 °C.
28. When everything is molten, hold for **2 minutes** so the melt mixes. Don't hold longer: a
    longer hold only oxidizes the melt.

### Atomize

Read steps 29–37 before you start: once the sealing rod lifts, things happen fast.

29. `SCREEN`: turn on **Transducer Cooling**. Without it the scan stops with "no air pressure".
30. `SCREEN`: press **Ultrasonic Scan**. Scanned Freq. should read 39,500–40,500 Hz, close to
    40 kHz (about 39,600 Hz with the 1.5:1 booster).
31. `SCREEN`: set the amplitude to **90 %** with the amplitude slider under the status lights
    (Figure 3B).
32. `SCREEN`: turn on **Ultrasonic Start**. Frequency must read in the scan's range,
    39,500–40,500 Hz. Power may read 0: that's fine.
33. `KEYPAD`: turn on **Graining Pressure**, then press **Sealing Rod** (lifts the rod). The melt
    pours and starts to atomize.
34. Watch the plate to ensure it is catching the molten stream. Use `KEYPAD` **Turbo Press.**
    (1.5 bar while held):
    1. To help start atomizing. The plate, carbon fiber or any other, has to wet before it
       atomizes. Holding Turbo Press. for a second or two pushes more metal onto the plate and
       helps it start.
    2. When metal builds up on the plate and it stops atomizing. Holding Turbo Press. can knock
       the build-up off.
    3. To correct the stream's direction.
    4. To clear the nozzle if it clogs, especially near the end.
35. If the plate isn't in the stream, or sits too high or too low, move it with the handles on the
    protective cup (Figure 9).
36. Raise the amplitude (`SCREEN` slider) only if it isn't atomizing. Write down any change.
37. **Watch the `KEYPAD` display the whole time.** If the generator trips, the heating will stop,
    causing the nozzle to freeze.

### End of run

38. When the crucible is empty, give one last `KEYPAD` **Turbo Press.** to clear the nozzle. Then quickly:
    `KEYPAD` press **Sealing Rod** (lowers the rod), turn on **Melting Pressure** (back from
    graining to melting pressure), press **Generator Stop**; `SCREEN` turn off
    **Ultrasonic Start**.
39. `SCREEN`: once the vibration has stopped, turn off **Transducer Cooling**.
40. `KEYPAD`: set the setpoint to **250 °C**, ready for the next run. Heating is already off.
41. Start the [run log](#10-run-log) now: the machine keeps none. Add the weights, the powder's code
    and the video links as you get them.

## 7. Cool Down and Shut Down

1. Wait until the furnace is at about **400 °C**. Above 500 °C graphite degrades fast in air.
2. `KEYPAD`: turn off **Melting Pressure**.
3. Put on the respirator.
4. `SCREEN`: turn off **Pressure Control**, then press **Vent Valve**. Open the ultrasonic tower door
   slowly, turning it so the tower and plate don't knock the chamber, with the laminated paper held
   under it ([Section 8](#8-powder-collection-and-cleaning), step 1). Open the furnace lid for faster
   cooling. Remember the furnace is still about
   400 °C.
5. Write down the argon cylinder pressure and close the cylinder valve (Figure 5). A cylinder left
   open leaks empty.
6. At about **100 °C**: heat exchanger OFF (Figure 6), close the chilled water and the compressed
   air.
7. Once all the steps above are done, turn the main switch (the big red switch) OFF (Figure 1).
8. Close the furnace lid against dust.

## 8. Powder Collection and Cleaning

Wear the respirator, gloves and lab coat.

### Brush the chamber down, top to bottom

The order matters: work from the top down so nothing falls on a part you've already cleaned, and
get into every crevice. Use the anti-static brushes.

1. Hold the laminated paper under the ultrasonic tower door when you open it, to catch powder that
   falls out.
2. The graphite through-hole pieces under the nozzle, in the roof of the chamber. Powder collects
   there: take care to clean them.
3. The main view port.
4. The ceiling, then the walls.
5. The ultrasonic tower door: its back view port, the tower, the plate, and every flat or sloping
   surface of the tower. Powder builds up behind the guard plate on the door: clean there too.
6. Clean off the material caught in the catch bowl, and keep it for weighing (step 13).
7. The catch bowl: brush off as much powder and as many drips as you can, and clean it. Then the
   stand that holds it.
8. The lower walls and the slope under the catch-bowl stand, all the way down into the collection
   cone.
9. With everything out of the upper chamber, open the collection cone's seal and brush the rest
   down into the collection cup. Brush the very bottom of the cone and the top of the cup, where
   they join, into the cup too.
10. Close the cup's valve and take the cup off. It is heavier than it looks: support it while you
    open its clamp. Pour the powder into a jar and clean the cup.
11. Wipe the cup's seal and the face it closes on with IPA, and reattach the cup with its valve
    open.

### Label and weigh

12. Label the jar with a new 6-character code and add a row to the Excel sheet.
13. Collect, bag and label the splashes from the splash plate. Weigh the powder, splashes and
    catch-bowl metal separately. Keep and label everything.

### Get the tower ready for the next run

14. Take the plate off if it is cracked or the metal won't lift off ([Section 5](#take-the-tower-apart),
    step 3).
    Log its condition. A plate usually lasts one run, sometimes two.
15. If the next trial is a different alloy, wipe down the whole interior with IPA.

### Take apart and rebuild the furnace

Once the furnace can be touched, open its lid (Figure 7):

16. Pull the safety pin, then lift out the sealing rod with its holder.
17. Sealing rod: take it to the trash can and scrape off all slag and metal with pliers or a
    scraper. Its tip must be a clean, smooth half circle with no slag, cracks or chips: the tip is
    what seals the bottom of the crucible. If it isn't, use a new rod.
18. Pull the thermocouple up by its base until it unclicks. With your other hand, hold the white
    ceramic sleeve around its tip: it slides off and shatters if it drops. Set them down on top of
    the atomizer.
19. Lift off the top insulation plate, then the insulation cylinder around the crucible.
20. Unscrew the crucible counterclockwise and take it out. Take out any slag and leftover metal;
    weigh the leftovers and keep them, labeled.
21. Nozzle, under the crucible: replace it with a new one if necessary.
22. Make sure the crucible is clean (or use a new one) and screw it back in on top of the nozzle,
    with the nozzle seated in its holder.
23. Put back the insulation cylinder, then the top insulation plate, pushed slightly back toward
    the blue cabinet. Then the thermocouple, then the sealing rod and its safety pin.

### Finish

24. Wipe every seal and the surface it touches with IPA before closing: tower door, collection
    cone, furnace lid.
25. Wipe the screens and handles with IPA.
26. Sweep the floor of the whole room. Sweepings go in the Solid Material Waste bucket and full
    vacuum liners in the labeled metal bucket. Request a Risk Management pickup when one is full.
27. Store the jar and the leftover metal in the closet.
28. Upload the day's videos to YouTube as "M/D/YYYY Atomizer Run Video #" in the Atomizer Runs
    playlist, and post the links in
    [#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159).

## 9. Copper Alloys (NAB, 630 bronze)

What changes from the aluminum procedure:

1. Use the copper set: its own crucible, nozzle and sealing rod. These are coated with boron
   nitride (white) or are ceramic. Keep copper and aluminum residues apart (aluminum with copper
   oxide is a thermite pair).
2. Fit a new hBN 0.5 mm nozzle and a new W-coated carbon-fiber plate for every run; 1:1.5
   booster, amplitude 90 %.
3. Boron-nitride coat: the old coat can come off in big flakes, so brush or scrape the flakes off
   first. Then coat the crucible in light passes in the fume hood, dry it overnight, and cure it
   empty under argon before the run. A fresh coat smokes at 500 °C the first time; that's normal.
4. Melt at **1300 °C**, the hard maximum. Hold 2 minutes after the reading is back at 1300 °C.

## 10. Run Log

Post one entry per run in
[#159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159):

1. Date, run number and operator.
2. Alloy, form and weighed mass of the feedstock.
3. Plate (material, size, ID, use count), booster, nozzle, gauge-plate setting.
4. Scan frequency; amplitude at the start and any change.
5. O₂ after each wash, before the pour and after it.
6. Melt and hold temperatures; hold time.
7. Graining and turbo pressures, set and displayed.
8. Argon cylinder pressure at the start and the end.
9. What happened; weights of powder, splashes and leftovers; the powder's 6-character code; video
   links.

<p class="example"><strong>Example: a real aluminum run, as logged on Oct 21, 2026.</strong>
"Not logged" marks what was missed that day.</p>

| Item | Oct 21, 2026 |
| --- | --- |
| 1 | 2026-10-21; the operator's name |
| 2 | Al 4047, 169 g |
| 3 | Small Mo plate; 1.5:1 booster; nozzle and gauge-plate setting not logged |
| 4 | Scan frequency not logged; amplitude 100 % |
| 5 | O₂ 14, then 11 ppm after the 500 °C wash; 13–15 ppm through the melt; 15 ppm at the pour |
| 6 | Setpoint 1000 °C, lowered to 800 °C when the rods sank; read 810–812 °C; held 2 min |
| 7 | Graining 0.19 bar; turbo not logged |
| 8 | Delivery 116 psi (8 bar); cylinder pressure not logged |
| 9 | Poured at 14:02, generator off by 14:06; very little powder; weights and code not logged; video posted in #159 |

## 11. Troubleshooting

| What you see | What to do |
| --- | --- |
| Vacuum stops near −850 mbar | Normal: at our altitude the gauge bottoms out near −0.85 bar. |
| "Pressure crucible" warning | Normal (sensor calibration). If the furnace can't reach −0.85 bar or the lid hisses, check the sealing rod, the seals and the lid. |
| Chamber won't pump down | A leak: check all the seals ([Section 6](#6-atomizer-trial)). |
| "Cooling water flow low" | Heat exchanger on; chilled-water valves open. Check that every chilled-water hose around the atomizer is plugged in: an unplugged coupling closes itself and stops the flow. One at the base, by the collection cone's seal, has come loose before. |
| Lots of condensation dripping | Close the chilled-water valves a little. |
| Ultrasonics won't start; "no air pressure" | Compressed-air valve open; `SCREEN` **Transducer Cooling** on; both air tubes properly plugged into the transducer. |
| Scan off range or with two peaks | Run a short burst of vibration (`SCREEN` **Ultrasonic Start** on, then off), then scan again. If it is still off, take the tower apart, clean the threads and torque it again. |
| Melt shoots out too fast or misses the plate | Lower the graining pressure: too much metal at once piles up faster than the plate can atomize it. Move the plate closer and higher. |
| Thin stream gathers on the plate | The plate needs to wet: hold **Turbo Press.** for a second or two. |
| Nozzle clogs: sealing rod up, but no metal comes out | Try **Turbo Press.** If nothing comes out, nothing else can be done in this trial: do the [end-of-run steps](#end-of-run) and try again in a new run. |
| Temperature falls mid-pour, nozzle freezes | The generator tripped. Watch its display through the pour. |
| Oxygen won't come down far enough | More 500 °C washes; check the seals. |
| Furnace lid hisses | Possibly a leak: clean the seal and close the lid again. |
| Smoke at 500 °C | Normal the first time a fresh boron-nitride coat is heated. |

## 12. Maintenance

1. Every run: the start-up checks in [Section 3](#3-start-up).
2. Every run day: look over the furnace cabinet and its seals for leaks or other problems.
3. Weekly: dust off the whole outside of the machine. Check the vacuum pump's oil level (between
   min and max), that the ISO-KF clamps are tight, and the control cabinet.
4. Every few weeks: drain the vacuum pump's oil-mist filter (the blue canister): take out its black
   screw and pour the oil out.
5. Monthly: look at the heat exchanger's water filter through its clear housing (Figure 6).
   Replace the cartridge when it is brown or clogged, and at least every 6 months.
6. Every 20 h of running: check the safety filter, the flapper-valve seals and the vacuum-pump
   filter. Replace them if needed.
7. Every 1–2 months: check the filters between the chamber and the vacuum pump, and the HEPA
   filter. Before you replace the HEPA filter, run the filter cleaning on the `SCREEN`, and empty
   the old filter into a grounded metal container with sand: its fine dust can ignite.
8. Furnace filters (the brass prefilter and the back filter): clean them in the ultrasonic bath,
   or replace them, when they are dirty or the furnace won't release pressure.
9. Quarterly: lubricate the chamber hinges.
10. Yearly: clean the fans, replace the coolant and change the vacuum pump's oil.
