# Worked example: an atomizer run that stopped working

**Contents:** [The case](#the-case) · [How the record was read](#how-the-record-was-read) · [What the answer concluded](#what-the-answer-concluded) · [What the next runs showed](#what-the-next-runs-showed) · [What the case teaches](#what-the-case-teaches)

## The case

An AMAZEMET rePOWDER ultrasonic atomizer induction-melts a charge in a graphite crucible coated with boron nitride
(BN). Argon over-pressure (the "graining" pressure) pushes the melt through a bottom nozzle onto a vibrating,
tungsten-dipped carbon-fiber plate; melt the plate doesn't atomize runs off into a catch crucible. Holding the
"turbo" control raises the pressure to about 1.5 bar. A student operator ran 630 nickel-aluminum bronze on two
consecutive days. Run 1 worked: "I had to press the turbo pressure almost the whole time to keep it going but it went
the whole time!!" ([notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6457884447)).
Run 2 failed: "We got some, but the majority of it is in the catch crucible"
([notes](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6483417674)), and its notes
listed what had changed, including a raised plate. Two problems predated the post-mortem: earlier answers had assumed
the wrong alloy until the PI corrected it, and the agent's own advice for run 2 (raise the graining pressure, pulse
the turbo only at start-up, keep the plate) had become part of what changed.

## How the record was read

- **Sources:** notes and photos; a 55-min video of run 2 from a phone on the operator's collar, opened with the time
  spoken for the agent ("Your time right now is 4.07"); a 12-min, mostly hand-held video of run 1; the room livestream
  (256×144 at 2 fps, clock burned in); the instrument displays in the videos; training material and earlier write-ups.
- **Transcripts:** `large-v3-turbo` throughout (55 min of video in roughly 20–25 min on a shared CPU), `large-v3` on
  quoted passages, which changed the meaning of the key post-pour remark: "I just kept everything the same because
  that worked really well" became "Maybe I should have just kept everything the same because that worked really well."
- **Displays:** five frames, each named after its reading. The notes said 0.23 bar, then 0.19; the display read
  0.30 bar at 0.8 min into the pour. The answer gave both.
- **Clock:** 125 of 137 OCR reads of the room clock were clean, and all gave one start. Run 2's video matched the
  room camera at r = 0.764 against a runner-up of 0.177, both halves at one offset, in line with the spoken "4.07"
  and the inset clocks. Run 1's video peaked at r ≈ 0.43–0.45 several times, its best match ending after the upload,
  so it stayed untimed; a month later its clock time was still unknown.

## What the answer concluded

From the [answer](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6485749381) and the
[run record](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/413e717e0a4ba7ea37b6a42df13e95e6af6a483d/atomizer-runs/2026-10-28/README.md):
- **Where it failed:** "the plate never got going". The crucible drained in about 3.7 min, but 20 s into the pour the
  operator says "for some reason it's not atomizing this time".
- **Lead difference:** run 1's turbo start (1.48 bar on the display) against run 2's graining pressure (0.30 bar),
  a stream 3–4× slower. AMAZEMET's trainer had written that carbon-fiber plates "require high initial flow to heat up".
- **Five confounders:** the same plate on its second use, raised; a hold of about 15 s against about 2 min; a reused
  nozzle whose pour fits a 0.7–0.9 mm bore (0.47 mm for run 1's, from a short flow and drain-time script good to
  ±30–50 %); graining pressure turned down mid-pour; amplitude raised to 100 %.
- **Probably not:** bare patches in the BN coat, or oxygen (11–33 ppm around the start of the pour, against 240 ppm
  in the middle of run 1's).
- **Its own advice, corrected:** keep the turbo start, and "keep the plate" should have said "same type, new plate".
- **Literature:** three Edison Scientific tasks (up to 29 min each), sent before anyone had watched the videos and
  discounted for it, for a generic plate-node argument and for cure temperatures marked as estimates; the moved
  landing point and the recoat steps were kept. Closest precedent: 316L runs stopped when metal built up on the
  sonotrode because the feed outran atomization (doi:10.3390/ma17225642).
- **Next run:** "Repeat [run 1] exactly, then change one thing per run": new plate and nozzle (gauge the old bore with
  No. 76 and No. 70 drill shanks), strip, recoat and cure the crucible, a 2 min hold, start on the turbo, log the
  displays every 30 s, weigh powder and puck. Two questions for the operator: was the plate moved during the pour,
  and was the turbo pressed at any point?

## What the next runs showed

Later runs are numbered 3 to 5 in the order the thread reports them; settings are in the
[run table](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/8320f13623c7961fcce12ee4d5d2033f4d8c9936/atomizer-runs/runs.csv).

| Post-mortem item | What happened | Status |
|---|---|---|
| Lead difference: start on the turbo | Run 4, on a new plate: "we didn't need to hold the turbo pump and it was doing very well", about 75 % by the operator's estimate. No run tested the turbo start alone. | Not needed with a new plate; not tested alone |
| Confounder: the reused plate | After run 2 the operator found the tungsten "has been "eaten" away from the carbon fiber [...] So these plates are 1 time use most likely" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6509252104)). Run 5, on a second-use plate flipped over, "didn't atomize nearly at all" ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6869334131)). New plates made powder in runs 1, 3 and 4; both second-use plates failed. | Supported |
| The moved landing point | "I think it atomizes best at the tip than near the middle, based on my experience." ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6670680314)) | Consistent |
| Confounder: the nozzle had opened up | "I believe the old nozzle is slightly larger than the new one." ([comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/219#issuecomment-6642248592)) It wasn't measured with the drill shanks. | Supported, not measured |
| Confounder: the short hold | Melt times of 1, 2 and 5 min in runs 3 to 5, with too much else changing to separate it. | Not tested |
| Crucible: strip, recoat thin, cure | A recoat sprayed over the old coat cracked. Stripped and recoated thinner: "Boron Nitride held up a lot better this run". No record of the cure. | Adopted after one failure; cure unrecorded |
| Questions for the operator | No reply. | Unanswered |
| Repeat run 1, then one change per run | Before run 3: "I'll keep all the parameters the same". Run 3: new plate, 1 min melt; the generator shut off mid-run and the nozzle froze, a new failure. Run 4: new plate, nozzle and sealing pin, thin coat, 2 min melt, about 75 %. Run 5: second-use plate, oxygen-sensor fault, graining changed mid-run "to salvage", failed. | Partly followed |
| Log more: argon before and after, displays every 30 s, weigh powder and puck | Argon was read before and after runs 3 and 5. The notes stayed one paragraph, and runs 3 and 4 were not weighed. | Argon adopted; the rest not |

## What the case teaches

- **The confounder list carried the result:** the best-supported item was a confounder, not the headline. Keep the
  confounders in the short answer and score every one.
- **An unanswered question can leave the headline untested:** "Was the turbo pressed at any point?" would have
  tested it directly.
- **The operator's own reading set the next runs:** single-use plates and a larger old nozzle.
- **Measure each run's output on its own, and check numbers before they travel.** Both runs' powder was sieved
  together, so run 1's yield had to be estimated (about 91 %), and the operator's visual 97 % reached a manuscript
  draft until a spot-check replaced it.
- **A hand-off needs an owner.** After run 4 the operator wrote "it feels like I am inputting the same variables and
  receiving different outputs". A follow-up analysis was set up for the students to start; three weeks later nobody had.
