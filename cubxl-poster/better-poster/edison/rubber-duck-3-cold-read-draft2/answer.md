## 1. Five seconds — glance only

The poster proposes automating corrosion screening to help get 3D-printed copper alloys onto Navy ships sooner. My eye landed first on “Automated corrosion screening,” then on the orange “onto Navy ships sooner.”

## 2. Thirty seconds — full poster

After the sidebar, I read **upper left → upper right → lower left → lower right**. Yes, that told a story:

- **Why:** Navy hardware uses copper alloys, and printing could be useful. The ship and propeller cutaway show where, not whether a printed part works.
- **Problem:** The soak is presented as the bottleneck, and the faster test is run by hand. The bars show the claimed timings, not timing data.
- **Solution:** The CubXL robot is meant to test spots overnight. Four animation frames show the planned sequence, not a working run.
- **Progress:** A resistor plot shows an instrument check; photos accompany the seal fabrication and emergency-stop check. I saw no alloy corrosion result or completed automated spot test.

## 3. Claims and limits

| Printed claim | How it reads |
|---|---|
| Navy ships carry seawater in copper alloys; pipes are copper–nickel; the propeller is cast nickel–aluminum bronze. | Background assertions illustrated by a schematic; scope not stated. |
| Printing could replace castings; a laser melts powder onto the part for repair; each printed alloy needs new tests. | Replacement is a possibility; the inset illustrates repair, not replacement or a demonstrated repair. “Each” sounds like a universal requirement without a named standard or scope. |
| Predict what forms: minutes. Make powder: a day. Print with laser and metal powder: days. | Workflow and apparent estimates; no timing basis shown. |
| The “standard” soak takes a month (30 days, one square per day), then comes weighing; it takes longer than all other steps. | Stated protocol duration, not a project measurement. No standard or soak conditions named. The chart suggests the longest *individual* step; the wording could mean longer than the rest combined. |
| The fast electrochemical test is run by hand and takes about one hour per spot. | Stated practice and approximate duration; no method, timing data, or scope for “run by hand.” |
| CubXL would fill with seawater, cap and measure for an hour, save the liquid, photograph the spot, and repeat unattended for about eight spots per night, “By morning.” | Plan and throughput target. Eight sequential measurements alone take eight hours before handling. “By morning” sounds achieved, and the side-by-side graphic can imply equivalent results. |
| Jarrett readied three pieces: a borrowed potentiostat read a nominal 10 kΩ resistor as 10.0 kΩ; silicone seals were poured for magnetic vial caps “the robot lifts”; the emergency stop stopped the robot in 4 of 4 runs. | Two reported checks and one fabrication step. The resistor result doesn’t establish instrument accuracy on alloys; the seal photo doesn’t show leak-tightness or lifting; four stops don’t establish safety for unattended operation. “The robot lifts” sounds demonstrated. |
| Next: a first spot on a known alloy. Automated screening “could help” get printed alloys onto ships sooner. | A plan and a hoped-for impact. No evidence yet that the short test predicts the soak or speeds qualification. The uncertainty is warranted; the vague “could help” does little to counter the prominent “ships sooner.” |
| Footer: QR code offers a one-spot animation; the work was done in BYU’s High Impact BYU Experiential Research program; the instrument is on loan from Dr. Jason Porter; CubXL and its software come from Ursa Laboratories. | Resource and credits, not experimental evidence. I didn’t follow the link. |

## 4. Confusions

- **“Spot,” “electrochemical,” “potentiostat”:** I guessed a small wetted patch on a metal sample, with a device controlling voltage and measuring current. I couldn’t tell what corrosion metric comes out, what the cap seals against, or why the liquid is saved.
- **Timing graphics:** I guessed the moon meant one overnight batch, not one hour or one day like the gray squares. I couldn’t tell if the timing bars were to scale or if the short test would supplement or replace the soak.
- **Resistor plot:** I read mV as millivolts and µA as microamps, circles as readings, and the orange line as a fit or expected response. The marks aren’t keyed.
- **Pictures and shorthand:** I read the inset as propeller repair, not a whole replacement, and the orange animation outlines as tool positions. I took “E-stop” to mean emergency stop and “predict what forms” to mean predicting which solid phases form in the alloy.

## 5. Questions I’d ask, most wanted first

1. What does the one-hour test measure, and what paired results would convince you it ranks alloys the same way as the 30-day soak? Could it miss localized attack?
2. Has the robot completed one automatic cycle on metal? If not, what still has to work before an overnight run?
3. Which alloy and application come first: piping, propeller repair, or a replacement casting? Which soak standard is the benchmark?

## 6. VERDICT — Change before printing

1. **Replace the headline:** “Can a one-hour corrosion test help screen 3D-printed copper alloys for Navy ships?”
2. **Replace the sidebar heading with** “30-day seawater soak vs. planned one-hour spot test.” Keep the 30-day grid and the question about whether the hour predicts the month. Replace the moon and “By morning” block with **“Target: about 8 spots per night (not yet demonstrated). Next: first spot test on a known alloy.”**
3. **Replace the upper-left heading:** “Navy ships use copper alloys in seawater service. This example shows a proposed 3D-printed propeller repair; printed alloys still need corrosion testing.”

**Review file:** `poster_review/poster_review.md`

- **Review choice:** I treated unlabeled timings as stated durations or estimates, not measured performance, and separated component checks from evidence that the full system works.
