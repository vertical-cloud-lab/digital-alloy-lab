# The atomizer's open port (#668): how much it matters, and the restart check

The cone's KF-50 outlet, where the collection cup hangs, has been open to room air since the cracked stock cup came
off (#269): Nov 17 by the issue, but the records show the cup off the machine on Nov 13 and Nov 16 (section 4).
**It matters little.** Close the port, clean out the bronze and powder that are probably still inside, and run
[`before-next-run.md`](before-next-run.md), a one-page check, before the first melt.

- **The air was dry:** RH 13–35 % and a dew point of at most 8 °C, measured inside the atomizer's enclosure.
  Steel doesn't rust in that, and water condenses only on a surface colder than 8 °C.
- **The open port exposed only the parts that hold the least water.** Bare steel holds a few milligrams. It comes to
  equilibrium with room air within minutes, and the machine is vented to room air after every run anyway, so six weeks
  did to the steel about what an afternoon of cleaning does. The furnace's insulation and graphite can hold up to
  grams. They sit behind the furnace lid, where the open port reaches them only through the 0.5–0.7 mm nozzle and the
  graphite seals around it, and they see room air at every turnaround anyway.
- **Dust is negligible:** micrograms. The port faces the floor, and the enclosure's air held a median of 0.1 µg/m³ of
  PM2.5. Lint, hair or an insect could still get in, so look before closing.
- **Water won't show as slower pump-down** on this gauge. It shows as a 5-minute pressure rise that slows down, and
  as washes that take longer to bring the O₂ down. The machine reads O₂, not water, so don't shorten the 250 °C and
  500 °C washes on the first run back.
- **The leftover metal matters more than the air.** No record says the chamber was cleaned after the Nov 13 run
  sprayed shot over its walls, or that it got a full clean between the October aluminum runs and the bronze runs.
  That's a fire and cross-contamination problem the open port didn't cause, and dry air only adds static to it.
  See section 4.

## 1. The room air, recomputed

From byu-vcl's [AirGradient archive](https://github.com/vertical-cloud-lab/byu-vcl/tree/airgradient-archive/data/airgradient/CB-154)
(pinned at `8b5e4f6`, readings to 2026-12-28 09:32 UTC), Nov 17 00:00 MST onward, with
[`airgradient_check.py`](airgradient_check.py) → [`out/airgradient_summary.md`](out/airgradient_summary.md). Starting
on Nov 13 instead changes nothing that matters: RH 13 / 21 / 34 % and a dew point of at most 7.8 °C.

| | 5-minute buckets: lowest / median / highest | 1-minute readings (from Nov 18): lowest / median / highest |
|---|---|---|
| Relative humidity | 13 / 21 / 34 % | 13 / 21 / 35 % |
| Temperature | 24.2 / 25.1 / 27.6 °C | 24.0 / 25.1 / 27.7 °C |
| Dew point (calculated) | −5.7 / 1.2 / 7.8 °C | −5.7 / 1.2 / 8.0 °C |

- **The issue's table is right.** It matches the 5-minute data, except that the median dew point comes out 1.2 °C,
  not 1.1 (a rounding or formula difference; this uses the Magnus form with Alduchov and Eskridge's constants). The
  1-minute readings peak slightly higher: 35 % and 8.0 °C.
- **The peak was a 10-minute blip** at about 16:00 MST on Nov 19, when the temperature also dipped 1.5 °C. RH was
  30 % or more for only 3.5 h in six weeks. 95 % of the dew points were at or below 4.7 °C.
- **The monitor didn't drop out.** The 5-minute record has no gaps, and the longest gap in the 1-minute record is
  13 min (Dec 10).
- **Nothing in the data says it moved.** The archive records it inside the atomizer enclosure since Sep 29.
  Temperature, humidity and CO₂ run on with no step. The WiFi signal dropped 17–27 dB three times, each at night
  or on a weekend (Sat Nov 21 05:06, Thu Dec 10 23:07 and Wed Dec 23 01:55 MST, the last right after a short network
  dropout). The first two recovered within about two days; since Dec 23 it has sat about 6 dB weaker than before. No
  reading changed at any of those minutes, so it looks like the monitor switching access points, not being carried
  somewhere. Only a look can confirm it's still there.
- **The daily temperature swing halved,** from a median of 1.2 °C (Oct 1–Nov 13) to 0.7 °C (from Nov 21): nothing
  has run since Nov 13.
- **It was drier than usual.** The window's median RH, 21 %, is below every monthly median since the monitor went in
  last February (December alone: 19 %, dew point −0.2 °C; July in the room: 48 %, dew point 10.9 °C). Anything porous
  inside holds less water now than it would after a summer turnaround.
- **Rust: no.** ISO 9223 counts "time of wetness" only while RH is above 80 % and the temperature above 0 °C,
  and steel barely corrodes below a critical RH of about 60 % (Vernon, Trans. Faraday Soc. 31, 1668, 1935). Here RH
  never passed 35 %.
- **Condensation: only on chilled surfaces.** Room-temperature steel (24–28 °C) was at least 16 °C above the highest
  dew point. Only something cooled by the chilled water could get below 8 °C, so keep it off while the chamber is
  open.

## 2. How much water, and where

[`water_budget.py`](water_budget.py) → [`out/water_budget.md`](out/water_budget.md). **Every mass and area is an
estimate**, because nothing on the machine has been weighed or measured for this. One monolayer of water is about
10¹⁵ molecules/cm², or 0.30 mg/m².

| Where | Estimate | Water | Does six weeks open change it? |
|---|---|---|---|
| Furnace insulation (fiber or silica, around the crucible) | 50–200 g at 0.02–1 wt% | 10 mg to 2 g | Little, if the lid stayed shut. It is opened to room air at every turnaround: at 400 °C to cool (SOP section 7), then to rebuild (section 8) |
| O-rings and seals | 20–100 g at 0.05–0.3 wt% | 10–300 mg | No. One face of each seal sees room air all the time |
| Graphite (crucible, nozzle holder, seal, nut) | 200–500 g at 0.002–0.02 wt% | 4–100 mg | As for the insulation |
| BN coat on the crucible | 1–3 g at 1–3 wt% | 10–90 mg | No, if the next run uses a freshly coated, cured crucible, as the SOP asks |
| Leftover powder | 0–10 g at 0.03–0.3 mg/g | 0–3 mg | No. Its problems are fire and cross-contamination |
| Steel: chamber, cone, door, sonotrode, plate, catch bowl | 0.5–1 m² at 1–10 monolayers | 0.2–3 mg | No: see below |

**What matters most, in order:**

1. **The furnace's insulation and graphite** hold the most water, and how much is the least certain. The
   uncertainty is in the insulation's type: bare ceramic fiber holds hundredths of a percent, while a binder-rich board
   or microporous silica holds up to about 1 %. Water still in the graphite at 700 °C and up reacts with it
   (C + H₂O → CO + H₂). The 250 °C and 500 °C washes are there to drive it off first. Whether the open port changed
   this depends on whether the furnace lid was also open. If it was, these parts are fully soaked, but by the driest
   air on the monitor's record.
2. **The O-rings** hold a fair amount, but give it up over weeks: a fresh Viton O-ring takes "weeks or months" for
   its water to diffuse out ([Normandale](https://www.normandale.edu/academics/degrees-certificates/vacuum-and-thin-film-technology/articles/the-effects-of-humidity-on-vacuum-systems.html)).
   So they are a steady background in every run, and their outer faces see room air all the time. What can matter
   is grit or a fiber on the KF face or the door seal, which makes a leak.
3. **The BN coat** is sprayed fresh and cured before each run, so its history doesn't matter.
4. **Steel** holds a few milligrams: about 1–2 monolayers on a flat oxide at this humidity, times a factor for
   roughness. It doesn't take weeks to get there: at room humidity a monolayer's worth of water molecules hits the
   surface in under a microsecond, so the steel is at equilibrium within minutes of any opening. For scale, the 15 L
   of room air filling the chamber carries about 70 mg of vapor, which the first pump-down removes.
5. **Leftover powder** holds almost no water: 0.1–0.5 m²/g with a monolayer or two is about 0.03–0.3 mg per gram.
   Fire and cross-contamination are why it matters.

**Sources and estimates.** Water dominates what unbaked stainless steel and aluminum outgas, and it falls about as
1/t (exponent 0.94–1.27; Dylla, Manos and LaMarche,
[J. Vac. Sci. Technol. A 11, 2623 (1993)](https://www.osti.gov/biblio/6293405)). Pfeiffer's
[venting guide](https://know-how-book.pfeiffer-vacuum.com/en/introduction-to-vacuum-technology/influences-in-real-vacuum-systems/venting/index.html)
recommends dry gas over room air for the same reason. Monolayer counts against RH follow the usual
atmospheric-corrosion picture (Leygraf and Graedel, *Atmospheric Corrosion*), in which an oxidized metal carries
about one monolayer at 20 % RH and several only above 60–80 %. The insulation's, graphite's, coat's and seals' masses
and uptakes are my estimates.

## 3. Where the water would show

- **Not in the pump-down.** The chamber's time constant is about 9 s (the Nov 13 analysis, video 3), so it gets from
  the room's ~860 mbar to its floor (about −850 mbar on the gauge, roughly 10–16 mbar absolute) in under a minute.
  Unbaked steel outgasses of order 10⁻⁸–10⁻⁷ mbar·L/(s·cm²) after an hour of pumping (a rule of thumb, estimate), and
  about 60 times that after one minute. Over 0.5–1 m² that is
  0.003–0.06 mbar·L/s, against a pump that moves about 1.7 L/s (15 L / 9 s): it holds the floor up by a few
  hundredths of a mbar at most, which the gauge can't show.
- **In the 5-minute rise.** The same outgassing raises a sealed 15 L chamber by about 0.01–0.24 mbar/min in the first
  minute, falling about as 1/t. That is near Edison's 0.04 mbar/min target, so water shows as a rise that slows down,
  and a leak as a rise that doesn't. Any water from the furnace's insulation comes on top, but it falls the same way.
  [`before-next-run.md`](before-next-run.md) step 4 reads the test that way.
- **In the washes.** The machine reads O₂, not water. Water left in the furnace can still oxidize the melt
  (2 Al + 3 H₂O → Al₂O₃ + 3 H₂) and put hydrogen into aluminum without moving the O₂ reading. Trapped air and leaks
  do move it. So run the full 250 °C and 500 °C washes on the first run back, and expect it may need more 500 °C
  washes than usual. O₂ that comes down a little with each wash means trapped gas is still coming out; O₂ that comes
  back to the same value is a leak (the Nov 13 analysis).

## 4. Leftover powder

**What the records say.** The run list is `atomizer-runs/runs.csv` on PR #286's branch, the run logs are in #219,
and the Nov 13 analysis is `atomizer-runs/2026-11-13/README.md` on the #269 branches.
- **Runs:** aluminum on Oct 2 (4047 packed in a 6063 cup), Oct 6 (6063), Oct 8 (Al rods), and Oct 21 and 22 (4047).
  Then C63000 nickel-aluminum bronze on Oct 27, Oct 28, Nov 5, Nov 10 and Nov 13. Nothing has run since.
- **Nov 13** made mostly shot and "barely any powder". The operator's log (#219, Nov 14) says molten bronze "was
  piling on the back of the atomizer chamber and blackened the steel", and that a thick white crust about 3/4 in tall
  sat under piled-up bronze at the cup's entrance. The Nov 13 analysis has shot going onto the walls, the cone and the
  cup, and shot and a fused mat of beads bagged from the cone. Where all 816 g ended up was never answered.
- **After Nov 13** the cup was cleaned on the bench (Nov 16 and 17 photos; "I just cleaned it out", Nov 17), and its
  O-rings and centering ring were cleaned. **No record says the chamber, its back wall, the catch bowl, the view port,
  the plate or the furnace were cleaned after Nov 13,** or that the explosion-proof vacuum (#139) was ever used on the
  chamber. The Nov 17 cleaning videos have little speech and no transcript in the repo, and nobody watched them frame
  by frame for this.
- **Aluminum to bronze:** the chamber was "cleaned out" on Oct 21, and a light coat of powder was still visible on the
  cone wall. A full Kimwipe-and-IPA clean was planned for Oct 27, but no record says it was done. Between bronze runs
  the chamber was brushed.
- **Door and furnace lid:** no record of whether they were left closed.

**What that means (inferred, not recorded):**
- Expect bronze inside: fused, blackened bronze on the back wall, shot and beads in the cone, catch bowl and crevices,
  and the white crust's residue around the cone's outlet. The Nov 13 analysis treats the crust as burnt seal; wipe it
  damp and wear the P3 respirator, as it says.
- October's aluminum fines could survive in crevices (door seal, view port, cone seams, catch bowl) under five bronze
  runs. Aluminum alone won't identify them, because C63000 is about 10 % Al, but silicon will: 4047 is about 12 % Si,
  and C63000 at most 0.25 %. An EDS look at a swab would settle it: Si-rich particles are 4047, Cu-Ni-Fe-Al is bronze.
- Aluminum and copper oxide are a thermite pair (SOP section 9). If the next run is aluminum, do the SOP's full clean.

**Does six weeks of dry air change how to clean it?** Not the method, but it adds one caution.
- **The powder is no safer and no worse.** At 13–35 % RH there was too little water to hydrate aluminum fines or to
  tarnish bronze much in six weeks (estimate). Fines that were there in November are about as reactive now, and dried
  shot vacuums up as easily as it would have then. Nothing needs re-wetting or baking first.
- **Static is the caution.** Dry air lets charge build up on insulating things: synthetic brushes, plastic scoops,
  gloves. A spark in a cloud of metal fines can ignite it. Keep the ground wire on and use the anti-static brushes and
  conductive scoops. The Aluminum Association's
  [guidelines for aluminum fines](https://www.aluminum.org/sites/default/files/2021-11/Safe_Handling-Aluminum_Fine_Particles.pdf)
  say synthetic-bristle brushes and plastic scoops "must not be used, since they tend to accumulate strong static
  charges", and that ordinary industrial vacuums must not be used either, only ones designed and certified for
  combustible metal dust (NFPA 484). Brush gently, so you don't raise a cloud.
- **Same as the SOP otherwise:** use the ATEX vacuum, then wipes damp with IPA, and never compressed air. Don't
  wash aluminum fines with water, which "will react with the aluminum fines to form flammable hydrogen gas" (the same
  guidelines).

## Files

| File | What |
|---|---|
| [`before-next-run.md`](before-next-run.md) | The one-page check: inspect, clean, close, 5-minute rise, washes, with go and stop |
| [`airgradient_check.py`](airgradient_check.py) | Recomputes the table from the pinned AirGradient archive; dropouts, WiFi steps, monthly medians |
| [`water_budget.py`](water_budget.py) | The water estimate, with every assumption in the code |
| `out/` | Their outputs |
