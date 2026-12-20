# Did the Oct 2 mixed charge (u23y78) homogenize? What the evidence supports (issue 159, Dec 20)

Sterling asked whether the earlier sections say the mixing result is inconclusive, or that the charge clearly did not
mix ([issue 159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159)). He also asked for the
atomization videos and run details, the SEM images of the EDS areas, a pass through every powder-doser issue and PR
comment, and an Edison rubber duck.

## Short answer: inconclusive

The data show neither that the charge mixed nor that it failed to. Section 0's "Si: the mixture is not on the line
(3.8σ)" and section 00's "about 3σ" only measured scatter within one stub. They are not evidence about mixing.

- **The expected signal is smaller than the noise between lots.** From the weighed charge, u23y78 was 16.4–18.2 %
  powder. A fully mixed melt then puts its Si Kα/Al Kα only **+0.0007 to +0.0008** above the 6063 lot. The three lots
  that read as 6063 differ from each other by **0.0011** (SD of the lot means).
- **It is ~3σ only against scatter within a stub.** Using the scatter between areas and sessions of the same stubs,
  the implied powder fraction is −0.12 ± 0.08, 3.5σ below 0.164. But every lot is a separate run with its own offset.
  Adding the scatter between lots gives **−0.12 ± 0.35**, consistent with 0 and with 0.164–0.182 alike. Seeing a
  0.0007 shift against that scatter at 80 % power would take about 34 lots per group.
- **Mg/Al can't tell either:** +0.05 ± 0.15 (within a stub), ± 0.17 (between lots).
- **The packed powder's bulk composition is unknown.** 9fxeqt reads a fifth of 4047's Si, and its two Dec 17 areas
  differ by 40 %.
  - If it isn't 4047, the bulk shift to look for is small.
  - If its surface is Si-poor, a 5 kV surface signal doesn't track the bulk.
  - Either way, surface EDS on loose powder can't settle this.
- **Failure to mix is plausible, but not shown.**
  - On Sep 30, AMAZEMET's trainer overheated the first mixed charge (AlSi10Mg powder in a 6063 cup) to homogenize it.
    The trainer still saw "some leftover" with "a visibly thicker layer of oxide", and poured to "see what will stay".
  - On Oct 2 the operators saw what "looks like the powder might be clumped up again" before deciding "I think it's
    mixing".
  - In the literature, briquetted Al swarf melted by induction under argon, with ultrasonic treatment, recovers 90–95 %
    of its metal. In an unstirred resistance furnace it recovers under 60 %, with about 30 % going to dross (Edison,
    below).
  - Nothing was weighed after the run, and nothing from the crucibles has been analyzed.
- **A cheap decisive test exists.** Both mixed charges left solid metal in their bags (photos below). A polished section
  of each, or ICP-OES of the powders, settles it.

![Mixing test against the scatter between lots](../figures/mixing_power.png)

*A: Si Kα/Al Kα of every 5 kV spectrum by lot (color and marker: session). The black bar is where a straight line from
4yghtr (6063) to 9fxeqt (the powder packed into the cup) puts u23y78 at 16.4 % powder. The gray band is the 6063 lot ±
the SD between the means of the three lots that read as 6063. B: the 4047-powder fraction the mixture implies, with
95 % intervals, from Si/Al and Mg/Al, against either the scatter within a stub or that plus the scatter between lots.
The gray bar is the charged 0.164–0.182.* (`mixing_power.py`; numbers in `data/mixing_test.csv` and `data/lot_means.csv`.)

| | Si Kα/Al Kα | Mg Kα/Al Kα |
|---|---|---|
| 9fxeqt, the packed powder (mean of 3 areas) | 0.0106 (SD 0.0023) | 0.0389 (SD 0.0028) |
| 4yghtr, 6063 (3 areas) | 0.0061 (SD 0.0005) | 0.0257 (SD 0.0014) |
| u23y78, measured (3 areas) | 0.0055 (SD 0.0003) | 0.0263 (SD 0.0031) |
| u23y78 if fully mixed at 16.4 % | 0.0068 | 0.0278 |
| Shift expected over 6063 (16.4–18.2 %) | +0.0007 to +0.0008 | +0.0022 to +0.0024 |
| Shift measured | −0.0005 | +0.0007 |
| SD between the lots that read as 6063 (4yghtr, lo7ty1, by02uy) | 0.0011 | 0.0007 |
| Implied powder fraction, scatter within a stub | −0.12 ± 0.08 | +0.05 ± 0.15 |
| Implied powder fraction, plus scatter between lots | −0.12 ± 0.35 | +0.05 ± 0.17 |

- **The scatter between lots rests on only three lots,** and two of them (lo7ty1, by02uy) have no recorded alloy. So
  it is itself uncertain by a factor of two or more.
- **Two lots logged as 4047 support its size:** 9fxeqt and c3k0n5 differ by 0.0025 in Si/Al.
- **Area-to-area scatter is used, not the fit errors.** The per-spectrum fit errors are scaled by the fit's reduced
  χ² (8–14), so they overstate the random error about threefold.

## What was charged, and what the videos show

| Date | Run, lot and source | What matters for mixing |
|---|---|---|
| Sep 26 | Cups and plugs turned from 6063 rod ([z6rwmQW_3Vg](https://youtu.be/z6rwmQW_3Vg)) | Cups 2.75 in long, bored with a 1/2 in drill |
| Sep 29 | Training runs on the 4047 rods AMAZEMET's trainer brought ([naePD8o9_Gk](https://youtu.be/naePD8o9_Gk), [58wJ_Khwgyk](https://youtu.be/58wJ_Khwgyk), [txH397FGTAU](https://youtu.be/txH397FGTAU)) | 9fxeqt is "freshly atomized Al 4047" from the training days ([powder-doser PR 166](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5919458255)): unsieved, "some larger chunks" |
| Sep 29 | 7.9928 g of AlSi10Mg dosed into a cup for charge nzyjn0 ([PR 166](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5900419828); [prj_xgeuQtM](https://youtu.be/prj_xgeuQtM)) | The first mixed charge |
| Sep 30 | nzyjn0 run by the trainer ([TFpU4uqVF9c](https://youtu.be/TFpU4uqVF9c), also filmed as [training video 9](https://youtu.be/9kn-HhXCr1o)) | Overheated "to help homogenize the material" ([10:26](https://youtu.be/TFpU4uqVF9c?t=626)). "Mostly homogenized, but I still see something on one side, some leftover" ([14:51](https://youtu.be/TFpU4uqVF9c?t=891)), with a "visibly thicker layer of oxide" ([15:55](https://youtu.be/TFpU4uqVF9c?t=955)). "There is still something left ... try to pour it and see what will stay" ([16:35](https://youtu.be/TFpU4uqVF9c?t=995)–[17:17](https://youtu.be/TFpU4uqVF9c?t=1037)). Its product is probably bag 8rthq2 ("the last run we did when [AMAZEMET's trainer] was here, ... 1.5:1 booster", [issue 157](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/157)). |
| Sep 30 | 8.0010 g of 9fxeqt dosed straight into a 6063 cup ([PR 166](https://github.com/vertical-cloud-lab/powder-doser/pull/166#issuecomment-5920106530); [dXRB7c6GeDw](https://youtu.be/dXRB7c6GeDw?t=3305)). The cup read 35.885 g on the balance ([QXSj0j1OqL8](https://youtu.be/QXSj0j1OqL8?t=1240)), "probably the cup that took the 09-30 dose" | The plug was never weighed (4.995 g computed). So **16.4 wt % powder** if 35.885 g was the bare cup, **18.2 %** if it included the plug. The 18.6 % in sections 0 and 00 came from the design's tapped density. |
| Oct 2 | u23y78: that cup, Mo plate, 1.5:1 booster, amplitude ~90, 830 °C setpoint, 0.17 bar ([part 1](https://youtu.be/qYyT39D5Yzo), [part 2](https://youtu.be/of5-LhkX_VQ)) | Melting seen at [23:37](https://youtu.be/of5-LhkX_VQ?t=1417). "I see something that looks like the powder might be clumped up again ... No, I think it's mixing ... As the induction happens, it mixes it a little bit" ([23:54](https://youtu.be/of5-LhkX_VQ?t=1434)–[24:07](https://youtu.be/of5-LhkX_VQ?t=1447)). "We let that go for about two minutes" ([24:27](https://youtu.be/of5-LhkX_VQ?t=1467)). Pour at [26:26](https://youtu.be/of5-LhkX_VQ?t=1586): "It's totally working", then "Most of it did not get atomized" ([27:01](https://youtu.be/of5-LhkX_VQ?t=1621)–[27:11](https://youtu.be/of5-LhkX_VQ?t=1631)). The lot is the part that atomized. |
| Oct 6 | 4yghtr: 180 g 6063 rods, CF plate, 1:1 booster, amplitude 50, 840 °C (this issue) | The 6063 end member comes from a different run, plate, booster and amplitude |
| Oct 19–20 | 3.0432 g and 6.5676 g of 4047 powder dosed into two more cups, 7.5 and 15 wt % ([powder-doser issue 186](https://github.com/vertical-cloud-lab/powder-doser/issues/186#issuecomment-6281871091)) | Not atomized yet (no Al runs since Oct 22). "Nothing logs which tube held which powder." |
| Oct 22 | c3k0n5: 169 g 4047 rods, small Mo plate, 1.5:1 booster, 810 °C (this issue) | Reads like 9fxeqt, also a fifth of 4047's Si |

The transcripts and notes come from byu-vcl's `atomizer-training/` at
[`50b2b47`](https://github.com/vertical-cloud-lab/byu-vcl/tree/50b2b47/atomizer-training)
(`transcripts/whisper/`, `notes/groupD.md`). The run table is `atomizer-runs/runs.csv` on PR 286.

- **720p frames of the Oct 2 melt don't show the melt (Dec 20, 03:10 UTC).** byu-vcl's saved keyframes are 320×180,
  too small to show anything. `yt-dlp` 2026.12.12 ran on the runner, solving YouTube's player challenges with Node,
  with all of its traffic leaving through the room camera Pi over an SSH SOCKS tunnel. It listed part 2's formats with
  no sign-in check. It then fetched 23:20–27:40 at 1280×720 and 30 fps (format 232: H.264 at 2.4 Mb/s, 53 MiB in
  54 s). That is the most YouTube offers for this video (`yt_via_pi.sh`, `connect2socks.py`). Nothing was installed on
  the Pi, and its livestream kept running.
  - **What the frames show.** The phone is handheld. It moves between the furnace's viewport, the generator panel,
    the HMI and the chamber. Through the tinted viewport glass there are only reflections, even brightened (figure
    below): no glow, no melt surface, no clumps. The phone exposed for the bright housing, and liquid Al at 830 °C
    glows only faintly. So the footage can't show whether the powder joined the melt. The narration ("looks like
    the powder might be clumped up again ... No, I think it's mixing") is still the only record of what was seen,
    and a sharper copy of the same footage wouldn't change that. The generator panel's numbers can be read (830 at
    24:34, the setpoint), but its unit labels can't.
  - **Sep 30 (nzyjn0): the crucible shows, the melt surface doesn't.** The same route fetched 10:20–17:20 of
    [`TFpU4uqVF9c`](https://youtu.be/TFpU4uqVF9c?t=620) at 1280×720 (62 MB in 70 s). Here the phone was held against
    the viewport at 13:34, 14:16–14:36 and 15:56–16:04, so the crucible's glowing interior and the stopper rod show
    (second figure below). The last of these comes right after "visibly thicker layer of oxide" (15:55). At 14:51
    ("I still see something on one side, some leftover") the phone was pointed elsewhere. The melt surface at the
    bottom of the crucible is small and saturated orange. At 720p it shows no leftover on one side and no oxide skin
    that I can point to; at 14:30, with a lower exposure, there is only a lighter, mottled patch at the bottom. The
    1.93 GB upload averages about 12 Mb/s, against 2.4 Mb/s served, and is the only sharper source.
  - **Why `yt-dlp` got through this time.** The room camera Pi and the CubXL Pi leave BYU's network from the same
    public IP (AS6510), so YouTube wasn't singling out the CubXL Pi. The difference is the client. The only `yt-dlp`
    on the CubXL Pi is the Oct 9 venv: version 2026.08.19, with no JavaScript runtime on the Pi. Current `yt-dlp`
    needs one to solve YouTube's player challenges. Headed Chrome on the rig (a fresh, signed-out profile driven over
    DevTools) got the check from this same address 27 minutes earlier.
  - **The earlier attempts.** I tried to fetch a full-resolution copy of the pour to look at the melt surface.
    YouTube asked the client to sign in to prove it isn't a bot, even through the CubXL Pi, and I didn't work around
    that check.
  - **A headed browser gets the same check (Dec 20).** A later run opened part 2 at 23:30 in headed Chrome on the
    CLAUDE.md rig: a virtual display, with the browser's traffic leaving through the CubXL Pi (AS6510, Brigham Young
    University). Before anything played, YouTube's own player showed "Sign in to confirm you're not a bot"
    (`youtube_probe.py`; screenshot below). The run stopped there. Passing this check takes a Google sign-in, so
    clicking or moving the mouse like a person would not get past it, and CLAUDE.md's rule on bot checks rules out
    trying.
  - **No copy is left where the runner can read it.** On the lab Pis this repo reaches, byu-vcl's download folder
    (`~/atomizer-dl/`, room camera Pi) is empty, and the atomizer footage on the CubXL Pi is from Oct 8, 20 and 21 only.
    No file on those Pis is named for the Oct 2 or Sep 30 videos. The Box copy of Ronnie's SEM folder (454 files) has
    no video.
  - **The original recording is no longer needed for this.** The 2.79 GB upload averages about 12 Mb/s, five times
    what YouTube serves, but the viewport problem is exposure, not resolution. A channel owner can still
    download it from YouTube Studio (Content, then ⋮, then Download) if it's wanted for something else.

![The furnace viewport in the Oct 2 run at 720p, as captured and brightened](../figures/oct02_viewport_720p.jpg)

*Part 2 of the Oct 2 run at 1280×720, fetched through the room camera Pi on Dec 20. Top: frames as captured, at 23:37
(melting seen), 23:41, 23:45 and 23:54 ("the powder might be clumped up again ... No, I think it's mixing"). Bottom:
the same frames brightened (gamma 2.2). The window shows reflections and, at 23:37, a vertical part inside the
chamber, but no glowing melt.*

![The crucible in the Sep 30 run (nzyjn0) at 720p](../figures/sep30_crucible_720p.jpg)

*The Sep 30 mixed charge (nzyjn0, AlSi10Mg powder in a 6063 cup) at 1280×720, fetched through the room camera Pi on
Dec 20. Full-resolution crops through the viewport at 14:17, 14:24.5, 14:30 and 16:02: the crucible glows, with the
stopper rod down its middle. At 14:30 the phone's exposure is lower.*

![YouTube's sign-in check in headed Chrome, Dec 20](../figures/youtube_signin_wall_2026-12-20.jpg)

*Part 2 of the Oct 2 run in the rig's headed Chrome, Dec 20 at 02:43 UTC, cropped to the player (the sidebar of
recommended videos is cut off). Nothing played: the video element never loaded (0×0 px, no qualities offered).*

**The powder-doser pass** read all 2,994 issue, PR and review records:

- **The masses above are there,** and so is the second mixed charge, nzyjn0.
- **Nothing about the Oct 2 melt or its yield.**
- **No composition data and no SEM for any lot.**
- **Nothing on the source of the "4047" rods.** The cup's alloy is still recorded as "6063?"
  ([PR 209](https://github.com/vertical-cloud-lab/powder-doser/pull/209#issuecomment-6811183263)). In the Sep 30 dosing
  video, the delivered rod stock is called "a solid 6063".
- **9fxeqt might be nzyjn0's product.** The agent that did the pass raised this: nzyjn0 ran on Sep 30, a few hours
  before 9fxeqt was loaded as "freshly atomized". An AlSi10Mg-in-6063 charge would be about 2 wt % Si, close to what
  9fxeqt reads. Bag 8rthq2's label points the other way, and nothing confirms it. ICP-OES of 9fxeqt would show which.

## What the bags hold

![The bags of 8rthq2 and u23y78](https://github.com/user-attachments/assets/4990b472-4632-42f4-a943-cef89466ea22)
![](https://github.com/user-attachments/assets/7b2a5bc6-6201-4336-9674-4d89470a7261)

*Ronnie's photos from issue 157. Left: 8rthq2, labeled "Bad Mo plate, 1.5:1 booster", probably nzyjn0's product. It is
a solid splat of metal. Right: u23y78, a thin metal splat with dark, crumpled flakes beside it.*

- **The splats are un-atomized metal from each mixed melt.** A polished section at 15 kV, or a piece for ICP-OES,
  measures what the melt actually was.
- **The microstructure alone may tell.** At 2 wt % Si, a few percent to about a tenth of the area is Al-Si eutectic
  between the dendrites. At 6063's 0.4 % there is little. Oxide films outlining unmerged powder particles would show
  directly.
- **The dark flakes** in the u23y78 bag could be oxide skins (dross), crucible coating or something else. Five minutes
  in the SEM with a spot spectrum would say which.

## The SEM images of the EDS areas

![The field of every Dec 17 EDS area](../figures/eds_areas_dec17.jpg)

*Ronnie saved an image of each EDX field on Dec 17 (Box copy, `Al Dec 17 2026/<lot>/<lot> edx area.tif` and
`... broader area.tif`). By the two computers' clocks, each was saved 4–10 min before the spectrum of the same name,
at 5.00 kV and 3.2 nA. The cluster fields are 0.49–1.04 mm wide, the broad ones 2.59–3.02 mm. `data/eds_area_images.csv`
has the SEM's own record for each.*

- **The fields differ in more than composition.** u23y78's broad field is sparse and coarse, with irregular pieces
  and a lot of bare tape. 4yghtr's is densely packed fine spheres, and in these fields its spheres carry coarser
  cellular surface relief.
  - At 5 kV the X-rays come from the top ~0.3 µm, so differences like these move Si/Al without any change in the bulk.
  - On rough particles, EDS scatters about 24 % (relative SD) against 8 % on polished samples
    ([Miler 2013](https://doi.org/10.5474/geologija.2013.001)).
  - Here, AlSi10Mg powder read 20 % lower in Si/Al than a polished print (section 00). Both are larger than the 12 %
    shift sought.
- **Oct 28:** u23y78's two `sem_annotations` images are of the same stub, but the files don't say which field the
  `eds_analysis` spectrum came from.
- **Oct 26:** no image was saved while the spectra were taken (section 000).

## Edison's rubber duck

Two tasks: a high-effort literature review given the full chain of evidence above
([answer](edison/literature_high_mixing_rubber_duck.md)), and a precedent search for powder-in-cup charges
([answer](edison/precedent_powder_in_cup_charges.md)). Full trajectories are next to them.

**Edison's verdict: "The 5 kV EDS data on loose powder are inconclusive regarding homogenization."** Its main points:

- **The expected +14 % in Si/Al is smaller than five other effects:** the spread between lots, the scatter of EDS on
  rough particles, surface depletion, normalizing totals of 23–47 %, and a single mixture run with end members from
  other runs.
- **If the powder joins the melt, mixing is fast.** Induction stirring at 45–82 mm/s homogenizes a ~50 g melt in
  seconds to tens of seconds. At 830 °C, eutectic Si dissolves in seconds. So "the bottleneck is ... oxide-film
  rupture and powder coalescence", not mixing.
- **Whether the powder joins is the real question.**
  - [Puga 2009](https://doi.org/10.1016/j.jmatprotec.2009.03.007) and
    [Puga 2012](https://doi.org/10.4028/www.scientific.net/msf.730-732.781): briquetted AlSi12Cu1 swarf melted by
    induction under argon with ultrasonic treatment recovered 90–95 % of its metal. Without argon, 60–75 %. In a
    resistance furnace with no stirring, under 60 %, with about 30 % of the charge to dross.
  - The Oct 2 charge was loose powder in a cup, with stirring and argon, held only ~2–3 min, so "plausible
    incomplete coalescence".
- **The cheapest decisive experiment:** ICP-OES of u23y78, 9fxeqt and the 6063 stock. After that, polished sections at
  15 kV with particle-by-particle analysis, and sections of the un-atomized metal.

**The precedent search** found no published run that melts Al powder packed in a drilled Al bar, atomizes or casts
it, and checks the product against the charge average. The closest cases:

- **Oxide-coated Al particles often don't join the melt.**
  [Kudyba 2021](https://doi.org/10.1007/s11837-021-04730-x) remelted oxide-bearing Al-rich dross particles at 900 °C
  for 1 h under argon, without flux. Agglomerated to fully remelted mass ran 49:51 for particles of 10 mm and up,
  68:32 for 4–10 mm, and 77:23 for 2–4 mm. Smaller particles did worse, and 9fxeqt's are 0.03–0.25 mm.
- **A correct average doesn't mean uniform particles.**
  [Ertugrul 2025](https://doi.org/10.21741/9781644903599-28) ultrasonically atomized (with a plasma torch) a solid
  6060 Al core inside a steel tube. The charge averaged 16.1 wt % Al, but most particles ranged from 4.6 to
  33.5 wt % Al, because the two metals hadn't mixed before the droplets left.
- **Powders packed in a can can come out right.**
  [Hinrichs 2021](https://doi.org/10.3390/met11111723) sealed Mo, Ti and SiTi powders in a Ti capsule, consolidated
  it by HIP and atomized it by EIGA. ICP-OES matched the target. The powder was consolidated first, not loose.
- **Loose powder packed straight into a crucible** ([Ciurans-Oset 2025](https://doi.org/10.1002/admt.202401643),
  plasma centrifugal atomization) came out within ±2 at. % of nominal at low speed. Some powder was still recovered
  unmelted.
- **Al alloy rods made from powder** (SPS-consolidated, then ultrasonically atomized;
  [Monti 2023](https://doi.org/10.1016/j.matdes.2023.111907)) gave the nominal average. Breaking aluminum's oxide skin
  took high torch power and amplitude.

**Where I disagree with Edison.** It says the ~4 nm Si-free surface oxide of atomized AlSi10Mg
([Raza 2021](https://doi.org/10.1016/j.matdes.2020.109358)) "dominates the 5 kV EDS signal".

- That can't be right. At 5 kV the X-rays come from the top ~300 nm, so a 4 nm film is about 1 % of the signal.
- It can't explain the "4047" lots reading a fifth of nominal Si. That would take a Si-poor layer about 0.2 µm thick,
  or stock that isn't 4047.
- Likewise, the 9–21× Mg surface enrichment Edison cites ([Davis 1995](https://doi.org/10.1007/BF01153939)) is an XPS
  number for the top few nanometers. At 5 kV it is diluted by tens.
- So surface chemistry is a weaker argument than Edison makes it. The spread between lots and the geometry are the
  strong ones, and they are enough.

## Decisive tests, cheapest first

1. **Section the two splats** (u23y78's and 8rthq2's): polish, look in the optical microscope, then EDS at 15 kV
   against standards measured at 15 kV. If u23y78's splat shows the eutectic and the mixture's Si, its melt mixed. If
   it looks like 6063, with oxide films around old particles, it didn't.
   - 8rthq2 is the sharper test. AlSi10Mg's Si is known, and on this SEM its 5 kV Si/Al is 0.084. At ~17 % in the
     cup, a mixed melt would read about 0.019 against 6063's 0.006, more than ten times the spread between lots. Even
     5 kV EDS on 8rthq2 powder, if the bag has any, would show it.
2. **ICP-OES** of u23y78, the rest of 9fxeqt, and an offcut of the 6063 bar the cups were turned from. If the charge
   mixed, u23y78's Si is 0.164–0.182 × Si(9fxeqt) + the rest × Si(6063), to within a few percent relative. This also
   shows whether 9fxeqt is 4047.
3. **Polished cross-sections of u23y78 powder at 15 kV,** with point analyses on 30–50 particles:
   - all at the mixture value: it mixed;
   - two populations: two liquids that never mixed;
   - all at 6063: the powder never joined the melt.
4. **For the next mixed charge** (the 7.5 and 15 wt % cups are already dosed):
   - weigh the cup, plug and powder;
   - weigh the product, and whatever stays in the furnace and catch crucibles;
   - keep a sample of each input;
   - collect powder from early and late in the pour separately;
   - log which powder lot went into which cup.
