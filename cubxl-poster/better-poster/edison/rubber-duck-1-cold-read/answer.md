## 1. Five seconds — glance only
Automating corrosion screening could help get 3D-printed copper alloys onto Navy ships sooner. My eye landed on “Automated corrosion screening,” then dropped to “30 days” versus “By morning.”

## 2. Thirty seconds — full poster
I read **top left → top right → bottom left → bottom right**. Yes, it tells a story: **why** (ship diagram showing copper-alloy parts and a possible repair) → **problem** (timing bars showing immersion as the bottleneck) → **solution** (four renderings of the proposed robot cycle) → **progress** (a resistor plot, a seal-pouring photo and a robot photo with a 4-of-4 stop-test caption). “By morning” made me expect alloy data. Up close, I found component checks, not a comparison of the two corrosion tests.

## 3. Claims and limits
| Claim | What the poster lets me conclude |
|---|---|
| Screening could get printed copper alloys onto Navy ships sooner; printing could replace castings and repair worn parts in place. | **Potential benefits**, not results. No repair, qualification or deployment evidence. “Could” belongs here. |
| Navy ships run seawater through copper; seawater pipes are copper–nickel; the propeller is cast nickel–aluminum bronze; a laser melts blown powder onto a blade. | **Illustrated background**, not measurements. “Through copper” sounds like pure copper until I see the pipe label. |
| Each new alloy needs seawater tests. The “standard” soak-and-weigh test takes a month (30 days); phase calculations take minutes, making powder takes a day, and printing takes days. The soak takes longer than everything else combined. | **Stated procedure and timings**, not labeled as measurements or estimates. No standard is named, and “every other step” extends beyond what the three other bars establish. |
| The electrochemical test is fast but manual, about 1 hour per spot. The CubXL would fill with seawater, cap and measure for 1 hour, save the liquid, photograph it, and repeat on its own overnight: 8 spots a night, “By morning.” | **Approximate manual test time; planned robot cycle.** No timed full cycle or unattended run is shown. “8 a night” sounds achieved, and “Days until we know how an alloy holds up” makes the two tests sound equivalent. |
| The CubXL is “ready”: a borrowed potentiostat read a nominal 10 kΩ resistor as 10.0 kΩ; silicone seals were poured for magnetic vial caps “the robot lifts”; the emergency stop halted the robot in 4 of 4 runs. | **Reported bench measurements** for the resistor and stop; **fabrication** for the seals. No seal or repeatable cap-lifting test is shown. The resistor check isn’t corrosion validation, and four stops don’t establish unattended safety. “Ready” implies more integration than is shown. |
| Footer: the QR code links to an animation; BYU’s High Impact BYU Experiential Research program hosted the work; Dr. Jason Porter loaned the instrument; Ursa Laboratories provided the robot and software. | **Credits and link description**, not results. I didn’t follow the link. |

The hedge I’d change is the faint “next, does the hour predict the month?” It makes the main limitation easy to miss. I’d state it directly.

## 4. Confusions
- **DED / alloy phases:** I guessed *directed energy deposition* from the laser-and-powder drawing, and *phases* meant the different structures or constituents expected to form in the alloy.
- **Screen / spot / measure:** I guessed an electrical test on one patch of metal. I couldn’t tell what’s measured, what counts as a pass, whether eight spots means eight alloys, or what “photograph it” refers to.
- **CubXL / potentiostat / E-stop:** I inferred the robot, the instrument running the electrical test, and the emergency stop. On the plot I guessed the circles were readings and the line was a fit. I read the moon as one overnight run and the orange outlines as planned tool motions.

## 5. Questions I’d ask, most wanted first
1. What does the one-hour test measure, and what agreement with 30-day immersion would make it useful for screening alloys?
2. Has the robot run one complete cycle on an alloy? Has it run eight spots unattended, including handling time?
3. Which 30-day procedure are you using, and is the short test meant to triage candidates or replace any required testing?

## 6. VERDICT — change before printing
1. In the left panel, replace the comparison heading with **“Two test times, not yet equivalent”** and the CubXL/“By morning” copy with **“Proposed overnight screen: target 8 spots per night, about 1 hour of measurement per spot.”** Keep the 30-day immersion label.
2. Replace the workflow heading with **“Planned CubXL workflow: one corrosion spot at a time.”** In frame 2, use **“Cap the spot and run the electrochemical test (about 1 h).”**
3. Replace the progress heading with **“Bench progress: resistor checked, cap seals poured, emergency stop tested. Not yet shown: whether the one-hour screen predicts 30-day immersion results.”**

[Reader review](poster_review/passerby_review.md)

- I judged only what the poster shows; “not shown” doesn’t mean “not done.” I prioritized the distinction between a faster test and a validated screen over smaller labeling fixes.
