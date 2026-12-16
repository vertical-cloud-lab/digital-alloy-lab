# Video: back reflection on the desktop LPBF (issue 451)

A narrated video for the students building FT-1. It covers why aluminum's reflection of the 1,070 nm beam matters,
where the light that comes back goes, which setup mistakes make it dangerous, and what the design and the procedures
do about it. It explains the design choices rather than listing results.

Every number comes from issue 451's two studies in
[`../../analysis/optics/back-reflection/`](../../analysis/optics/back-reflection/README.md) (README §1–§10, `sim/`,
`out/`). All of them are **simulated or estimated; none is measured**. Each slide's tag line says which, and names
the README section. Where the first study and the full trace (§10) differ, the video uses §10. For example, the
tilted ladder plate puts up to 225 W into the core in §10.3, not the ~330 W the first study and
`img/tilted_ladder_plate.png` show.

**On YouTube:** VIDEO_LINK (unlisted). Chapters are in [`chapters.txt`](chapters.txt) and captions in
[`captions.en.srt`](captions.en.srt). A plain run's YouTube token is upload-only, so the captions go up from a
session with the channel's full token, or by hand in YouTube Studio.

## What is simulated and what is an estimate

- **Simulated** (the study's ray tracer, `sim/beamline.py`, and its tables in `out/*.json`): the watts into the fiber
  core and cladding, onto the collimator housing and inside the head; the bed maps; the melt-pool, keyhole, ladder,
  head-tilt and pivot cases; the stray light on each part and the ghost intensities.
- **Estimates** (labeled on screen): the surface models (machined, blasted, powder, sheen), the rippled pools, the
  temperature rises, the 100 mm/s speed floor, the costs of the proposed parts, the collimator's Ø10 clear aperture,
  and the reflectances taken from the literature (the model's inputs, not our measurements).
- **Traced for this video:** the tilt scene's curves (`out/tilt_sweep.json`) come from the study's own
  `specular_case`, with the same call and seed as `run_returns.py`'s checks, on a 0.025° step. Its 0, 0.25, 0.5 and
  1° rows match the README's 341, 156, 15 and 0.001 W.
- **Schematic:** the melt-pool, keyhole, ladder and pivot pictures. Their rays reflect exactly off the drawn shapes,
  but the angles are exaggerated, and each frame says so.

## How it is made

Python 3.12 with numpy, scipy, matplotlib, pyvista, kokoro-onnx, faster-whisper, soundfile and cadquery-ocp, plus
ffmpeg and the Inter font. Scratch files (narration, slides, clips, the MP4) go to `$BRV_SCRATCH` (default
`/tmp/brv`). Only the scripts and the small outputs below are committed.

| Step | Script | Writes |
|---|---|---|
| Scene list: 24 scenes in 7 chapters, each with its narration and sources | [`scenes.py`](scenes.py) | [`script.md`](script.md) |
| Narration: Kokoro TTS, voice af_heart, speed 1.05, leveled. Cached by text | [`narrate.py`](narrate.py) | `out/narration.json`, WAVs in scratch |
| Word times: Whisper base.en hears each passage back | [`timing.py`](timing.py) | `out/words.json` |
| Static slides: 1920 × 1080, no text under 24 pt (enforced) | [`slides.py`](slides.py), [`look.py`](look.py) | PNGs in scratch |
| Tilt, melt-pool, keyhole, ladder and pivot animations, cued to the narration's words | [`anims.py`](anims.py) | MP4s in scratch, `out/tilt_sweep.json` |
| CAD meshes from `fast-track/cad/out/ft-1.step` (OCP) | [`cad_meshes.py`](cad_meshes.py) | meshes in scratch |
| 3D renders: the traced beam path in the FT-1 CAD, stray light on the box's parts | [`render3d.py`](render3d.py) | PNGs and MP4s in scratch |
| The cut: lead-in, narration, tail per scene, −16 LUFS | [`compose.py`](compose.py) | the MP4, `out/timeline.json`, [`chapters.txt`](chapters.txt) |
| Captions from the written script, timed by the word times | [`captions.py`](captions.py) | [`captions.en.srt`](captions.en.srt) |
| YouTube title and description, links pinned to the pushed commit | [`describe.py`](describe.py) | `description.md` |

```bash
export BRV_SCRATCH=/tmp/brv
python cad_meshes.py && python scenes.py && python narrate.py tts && python timing.py
python slides.py && python anims.py && python render3d.py
python compose.py && python captions.py && python describe.py
```

The 3D renders follow the tracer's geometry where it and the CAD differ: the CAD's collimator lies flat, while the
tracer's sits upright, 20 mm above the port (an estimate). Text uses US spelling, and narration spells names out for
the voice ("F T one", "F T control"). The captions show the written form.
