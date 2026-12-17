# Video: back reflection on the desktop LPBF (issue 451)

A narrated video for the students building FT-1. It covers why aluminum's reflection of the 1,070 nm beam matters,
where the light that comes back goes, which setup mistakes make it dangerous, and what the design and the procedures
do about it. It explains the design choices rather than listing results.

Every number comes from issue 451's two studies in
[`../../analysis/optics/back-reflection/`](../../analysis/optics/back-reflection/README.md) (README §1–§10, `sim/`,
`out/`). Our own numbers are **simulated or estimated; none is measured**. A few are published values the studies
cite (reflectances, coating damage thresholds, the O-rings' service limit). Each slide's tag line says which, and
names the README section. Where the first study and the full trace (§10) differ, the video uses §10. For example, the
tilted ladder plate puts up to 225 W into the core in §10.3, not the ~330 W the first study and
`img/tilted_ladder_plate.png` show.

**On YouTube:** [youtu.be/0rxzestNtsI](https://youtu.be/0rxzestNtsI) (unlisted, 9:35, uploaded 2026-12-17; record
in [`out/upload.json`](out/upload.json)). The cut itself is [`out/back-reflection.mp4`](out/back-reflection.mp4)
(33.1 MB). It replaces a first upload, [youtu.be/L8-5Vb9OiUE](https://youtu.be/L8-5Vb9OiUE) (9:23), which left out
the isolator. That one is still unlisted, because deleting a video needs the channel's full-control token. Chapters are in [`chapters.txt`](chapters.txt) and captions in [`captions.en.srt`](captions.en.srt). A
plain run's YouTube token is upload-only, so the captions go up from a session with the channel's full token, or by
hand in YouTube Studio.

0:00 Why aluminum is the problem · 1:35 Geometry is everything · 2:52 The melt pool and the keyhole · 4:13 The
traps · 5:46 Stray light · 7:08 What we do about it · 8:56 Checklist

**Checked before upload.** An independent pass checked every number on screen and in the narration against the
README and `out/*.json`, and the draft was fixed before the upload:
- 341 W is the simple model (R 0.90 × T 0.95), and 276 W the full trace through the window and slide.
- The lens axis sits 30 mm toward the front, 13 mm clear of the plate's edge.
- A light blast with a sheen bursts to about 10 W, not the machined plate's 22 W.
- The "already done" scene separates what ftctl and the drawings do, what is procedure (ladder plates) and what is
  planned (the V-coated slide), and names what is worst after each change.
- The sign check marks the guide beam with the head level and then tilted.
- The O-ring line gives the clamp ring's absorbed watts and the rubber's limit (the ring's temperature wasn't
  computed), and the 44 °C box air is an upper bound.
- Added in the second upload: don't count on an isolator. None of the five makers' sheets mentions one, a
  free-space one would cost an estimated $5,000–15,000, and with the other measures in place it isn't needed
  (README §2, §3).

## What is simulated and what is an estimate

- **Simulated** (the study's ray tracer, `sim/beamline.py`, and its tables in `out/*.json`): the watts into the fiber
  core and cladding, onto the collimator housing and inside the head; the bed maps; the melt-pool, keyhole, ladder,
  head-tilt and pivot cases; the stray light on each part and the ghost intensities.
- **Estimates** (labeled on screen): the surface models (machined, blasted, powder, sheen), the rippled pools, the
  temperature rises, the box air's 44 °C (an upper bound), the 100 mm/s speed floor, the costs of the proposed
  parts, the collimator's Ø10 clear aperture, and the melt pool's 88 % and the blasted plate's 70 % reflectance.
- **Published** (cited in the study, labeled on screen): the polished, machined and powder reflectances (the
  model's inputs), the mirror coatings' 10 MW/cm² CW test, the FKM O-rings' 204 °C service limit and the camera
  filter's blocking band.
- **Traced for this video:** the tilt scene's curves (`out/tilt_sweep.json`) come from the study's own
  `specular_case`, with the same call and seed as `run_returns.py`'s checks, on a 0.025° step. Its 0, 0.25, 0.5 and
  1° rows match the README's 341, 156, 15 and 0.001 W.
- **Schematic:** the melt-pool, keyhole, ladder and pivot pictures. Their rays reflect exactly off the drawn shapes,
  but the angles are exaggerated, and each frame says so.

## How it is made

Python 3.12 with numpy, scipy, matplotlib, pyvista, kokoro-onnx, faster-whisper, soundfile and cadquery-ocp, plus
ffmpeg and the Inter font. Scratch files (narration, slides, clips, the MP4) go to `$BRV_SCRATCH` (default
`/tmp/brv`). The scripts, the small outputs below, and the final cut (`out/back-reflection.mp4`, under the
50 MB limit set for this video) are committed. The branch's history also holds the first cut, so a squash merge
keeps only the second.

| Step | Script | Writes |
|---|---|---|
| Scene list: 24 scenes in 7 chapters, each with its narration and sources | [`scenes.py`](scenes.py) | [`script.md`](script.md) |
| Narration: Kokoro TTS, voice af_heart, speed 1.05, leveled. Cached by text | [`narrate.py`](narrate.py) | `out/narration.json`, WAVs in scratch |
| Word times: Whisper base.en hears each passage back | [`timing.py`](timing.py) | `out/words.json` |
| Static slides: 1920 × 1080, no text under 24 pt (enforced) | [`slides.py`](slides.py), [`look.py`](look.py) | PNGs in scratch |
| Tilt, melt-pool, keyhole, ladder and pivot animations, cued to the narration's words | [`anims.py`](anims.py) | MP4s in scratch, `out/tilt_sweep.json` |
| CAD meshes from `fast-track/cad/out/ft-1.step` (OCP) | [`cad_meshes.py`](cad_meshes.py) | meshes in scratch |
| 3D renders: the traced beam path in the FT-1 CAD, stray light on the box's parts | [`render3d.py`](render3d.py) | PNGs and MP4s in scratch |
| The cut: lead-in, narration, tail per scene, −16 LUFS; a headline and tag burned onto the 3D clips | [`compose.py`](compose.py) | the MP4, `out/timeline.json`, [`chapters.txt`](chapters.txt) |
| Captions from the written script, timed by the word times | [`captions.py`](captions.py) | [`captions.en.srt`](captions.en.srt) |
| YouTube title and description, links pinned to the pushed commit | [`describe.py`](describe.py) | `description.md` |

```bash
export BRV_SCRATCH=/tmp/brv
python cad_meshes.py && python scenes.py && python narrate.py tts && python timing.py
python slides.py && python anims.py && xvfb-run -a -s "-screen 0 1920x1080x24" python render3d.py all
python compose.py && python captions.py && python describe.py
```

The 3D renders follow the tracer's geometry where it and the CAD differ: the CAD's collimator lies flat, while the
tracer's sits upright, 20 mm above the port (an estimate). The renders show a see-through stand-in there. Other
differences turned up while rendering. None was checked for its effect on the study's numbers:
- The tracer's fold mirror is at x −167.6, the −x end of the CAD's mirror block; the CAD's own fold is probably
  near x −132.
- The tracer's input axis is at z 381.26, the CAD turret's at z 390.
- `stray.json` parks the hopper at (−64, 76.5); the CAD has it on the recoater, at x 62–92.
- In the CAD, the window stack (clamp ring, window, slide holder) is centered near y −6 and the tube near y −10.
  Only the lens collar sits on the lens axis (y −30).
- The CAD has no O-rings. The parts slide marks the window's seat.

Text uses US spelling, and narration spells names out for the
voice ("F T one", "F T control"). The captions show the written form.
