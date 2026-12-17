"""Scene list for the video "Back reflection on FT-1: where the light comes back, and how we keep it out of the
laser" (issue 451, third request). One entry a scene: its chapter, its on-screen headline (one message), the visual
(a function in slides.py or anims.py, or a clip from render3d.py), the narration (spoken by Kokoro af_heart through
narrate.py) and its sources.

Every number comes from issue 451's two studies in desktop-lpbf/analysis/optics/back-reflection/ (README §1-§10,
sim/, out/), and all of them are simulated or estimated: none is measured. The narration says so at the start and
labels the estimates where they come up; each slide labels its numbers "simulated" or "estimate". Numbers are written
as digits here and spoken as words by narrate.spoken(); captions show them as written.

    python scenes.py        # writes script.md (the script, one paragraph a scene, with its visual and sources)
"""
from __future__ import annotations

import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BR = "desktop-lpbf/analysis/optics/back-reflection"
RM = f"{BR}/README.md"

SCENES = [
    # ---------------------------------------------------------------- 1. Why aluminum is the problem
    dict(id="intro", chapter="Why aluminum is the problem", title="Back reflection on FT-1",
         visual="hero",
         narration=(
             "This is for the team building FT-1. Aluminum reflects most of our laser's light, and some of it can "
             "come straight back into the laser. Here's why, which mistakes make it dangerous, and what we do about "
             "it. Every number is from the two studies in issue 451. Ours are simulated or estimated: none is "
             "measured yet."),
         sources=[RM]),
    dict(id="mirror", chapter="Why aluminum is the problem", title="At 1,070 nm, aluminum is a mirror",
         visual="reflectance",
         narration=(
             "At our 1,070 nanometers, a polished aluminum plate reflects 85 to 94 percent of the light, like a "
             "mirror. The melt pool reflects about 88 percent, an estimate. Powder reflects about half, but scatters "
             "it everywhere. So what matters is where the light goes."),
         sources=[f"{RM} §1.1"]),
    dict(id="catseye", chapter="Why aluminum is the problem", title="The lens sends a mirror's light straight back",
         visual="clip:flythrough",
         narration=(
             "Here's FT-1's beam path, traced in the study's model: the collimator, a fold mirror, two galvo "
             "mirrors, the f-theta lens, the window, the cover slide and the plate. A lens with a mirror at its "
             "focus is a cat's eye: light that comes back square to the beam is focused right back onto the fiber "
             "end. A polished plate square to the beam sends 309 to 357 of our 400 watts back into the lens."),
         sources=[f"{RM} §1.2, Short answer", f"{BR}/sim/beamline.py", "desktop-lpbf/fast-track/cad/out/ft-1.step"]),
    dict(id="fails", chapter="Why aluminum is the problem", title="What breaks is the laser, not the mirrors",
         visual="fiber_end",
         narration=(
             "Light in the core runs back into the laser. Light in the cladding must be stripped off as heat, which "
             "is how older lasers burned their polymer parts. Light that misses lands on the collimator housing. No "
             "maker publishes a limit, and none of their data sheets mentions an isolator, so don't count on one. A "
             "free-space one would cost an estimated 5 to 15 thousand dollars, and with the other measures in place "
             "we don't need one. The scan mirrors are fine: a full return is under a thousandth of what good "
             "coatings survive."),
         sources=[f"{RM} §1.3, §2, §3, §10.7"]),
    # ---------------------------------------------------------------- 2. Geometry is everything
    dict(id="tilt", chapter="Geometry is everything", title="A fraction of a degree decides it",
         visual="anim:tilt",
         narration=(
             "Geometry decides how much gets in. In the simple model, a level polished plate on the lens axis puts "
             "341 watts into the fiber core. Tilt it a quarter of a degree: 156. Half a degree: about 15. One "
             "degree: a milliwatt. The light doesn't vanish, though. It moves into the cladding, then onto the "
             "collimator housing, and only past about 2 degrees does it miss the scan mirrors."),
         sources=[f"{RM} §1.2, §10.2", f"{BR}/out/returns.json (checks)"]),
    dict(id="center", chapter="Geometry is everything", title="The center of the field is the worst place",
         visual="center",
         narration=(
             "Our lens isn't telecentric. Away from its axis, the beam lands leaning outward, so a flat mirror sends "
             "the light back beside the path. Only near the axis does it come straight down. So FT-1's lens axis "
             "sits 30 millimeters toward the front, 13 millimeters clear of the plate's edge, and ftctl scans "
             "nothing within 15 millimeters of it. Traced through the window and cover slide, a polished plate on "
             "the axis returns 276 watts into the core. Over the blanks, a quarter of a watt."),
         sources=[f"{RM} §1.2, §10.3", f"{BR}/out/core_maps.npz", f"{BR}/out/returns.json"]),
    dict(id="finish", chapter="Geometry is everything", title="Blasted beats polished, and machined is worst",
         visual="maps_finish",
         narration=(
             "Finish matters as much. A machined plate is the worst solid surface here. Its tool marks fan the light "
             "out like a grating, and part of the fan hits the fiber: 4 to 6 watts into the core, and 22 in one "
             "percent of spots. A glass-bead-blasted plate scatters it over the hemisphere: 5 hundredths of a watt. "
             "Powder: 2 hundredths."),
         sources=[f"{RM} §10.3", f"{BR}/out/design.json (plate_mean, plate_burst)"]),
    # ---------------------------------------------------------------- 3. The melt pool and the keyhole
    dict(id="pool", chapter="The melt pool and the keyhole", title="The melt pool is a mirror on any plate",
         visual="anim:pool",
         narration=(
             "Blasting leaves one mirror: the melt pool. The beam rides the pool's front wall, which leans, facing "
             "back against the direction of travel. Away from the axis, our beam arrives leaning outward. If the "
             "hatch runs outward, the wall's lean cancels the beam's, and the wall faces straight back up the beam "
             "path: up to 29 watts into the core. Hatched toward the axis, it's 4."),
         sources=[f"{RM} §10.4", f"{BR}/out/pool_direction.json"]),
    dict(id="hatch", chapter="The melt pool and the keyhole", title="Hatch toward the lens axis",
         visual="hatch",
         narration=(
             "So ftctl turns every hatch toward the lens axis by default. Anything at least 90 degrees from outward "
             "passes. What's left, about 4 watts at the front of the blanks and under 1 beyond 30 millimeters, comes "
             "from a round pool right under the beam, which no hatch direction can turn."),
         sources=[f"{RM} §10.4", f"{BR}/out/pool_direction.json"]),
    dict(id="ripple", chapter="The melt pool and the keyhole", title="Ripples don't change the rule",
         visual="ripple",
         narration=(
             "Real pools ripple, and no one has measured those ripples at this scale, so the study tried seven "
             "estimates. With the hatch rule, the core stayed within the noise of the smooth pool's 4 watts. The "
             "cladding may rise to about 20. The rule doesn't need a perfect mirror."),
         sources=[f"{RM} §10.4", f"{BR}/out/pool_ripple.json"]),
    dict(id="keyhole", chapter="The melt pool and the keyhole", title="Never park the beam",
         visual="anim:keyhole",
         narration=(
             "On a level plate, the worst thing you can do is park the beam. A parked beam digs a symmetric keyhole, "
             "and a smooth, symmetric keyhole is a perfect cat's eye: 150 watts into the core. Once the beam moves "
             "and the keyhole leans, it's about half a watt at most. So ftctl refuses marks slower than 100 "
             "millimeters per second, an estimated floor. No spot welds, no dwells."),
         sources=[f"{RM} §10.4, §10.8 rank 1", f"{BR}/out/pool.json"]),
    # ---------------------------------------------------------------- 4. The traps
    dict(id="ladder", chapter="The traps", title="Trap 1: a ladder plate leaning the wrong way",
         visual="anim:ladder",
         narration=(
             "Setup mistakes bring back the hundreds of watts. Trap one: the focus-ladder plate. Tilted 10 degrees "
             "with its normal toward the lens axis, it puts the retroreflection on the plate: up to 225 watts from a "
             "polished plate, and 165 from the pool, hatch rule or not. Sideways, the pool still gives 23. Only "
             "leaning away is safe: under half a watt. ftctl can't see the tilt, so that one's on you."),
         sources=[f"{RM} §10.3, §10.8 rank 5", f"{BR}/out/design.json (ladder)"]),
    dict(id="sign", chapter="The traps", title="Trap 2: a head tilted the wrong way",
         visual="sign",
         narration=(
             "Trap two: the head tilt. Tilted one degree the right way, every beam leans further outward, and the "
             "pool's core return drops from 4.1 watts to 1.1. Tilted the wrong way, it cancels the lean: 10 watts at "
             "one degree, but at three degrees, 166 from the pool and up to 276 from a polished plate. That's why "
             "the proposal is one degree, not three."),
         sources=[f"{RM} §10.3, §10.4, §10.8", f"{BR}/out/wedge.json", f"{BR}/out/design.json (head)"]),
    dict(id="pivot", chapter="The traps", title="Trap 3: turn the head about the bed, not its seat",
         visual="anim:pivot",
         narration=(
             "Trap three is subtler. The tilt numbers assume the head turns about the point where its axis meets the "
             "bed. A shim turns it about its seat, 347 millimeters up, near where the beams fan out from, so they "
             "hardly change their lean: 3 watts at one degree, not 1.1. So the head must also slide back 6 "
             "millimeters, away from the plate."),
         sources=[f"{RM} §10.4, §10.8", f"{BR}/out/pivot.json"]),
    dict(id="skim", chapter="The traps", title="Trap 4: a plate with a sheen",
         visual="skim",
         narration=(
             "Trap four: a plate skimmed and not blasted again, or blasted so lightly it keeps a sheen. A skimmed "
             "plate can send bursts of up to 22 watts into the core; a light blast with a sheen, up to about 10. The "
             "drawings ask for an even matte face, about 1.5 to 3 microns Ra, with no facing marks. If you can see a "
             "lamp in it, blast it again."),
         sources=[f"{RM} §10.3, §5.4", f"{BR}/out/sensitivity.json", f"{BR}/out/design.json (plate_burst)"]),
    # ---------------------------------------------------------------- 5. Stray light
    dict(id="stray", chapter="Stray light", title="The rest of the light lands in the box",
         visual="clip:stray",
         narration=(
             "Most of the reflected light never reaches the fiber. It lands in the box. A polished plate's mirror "
             "beam walks over the slide holder, the window's clamp ring, the beam tube and the lens nose, up to 320 "
             "watts on one part. A blasted plate spreads about 250 watts, nearly half of it onto the door, at no "
             "more than 6 watts per square centimeter."),
         sources=[f"{RM} §10.5", f"{BR}/out/stray.json"]),
    dict(id="ghost", chapter="Stray light", title="Ghosts: why the beam tube is bare inside",
         visual="ghost",
         narration=(
             "The glass makes ghosts. Each face of the window and cover slide reflects a little of the beam, which "
             "focuses again above the stack. An uncoated slide's ghost is 13 watts focused to about 76 microns on "
             "the beam tube or lens nose. Parked on black anodize, that's an estimated 690 kelvin rise; on bare "
             "aluminum, 120. So the tube is bare inside, and the slide's V-coat cuts the ghost thirteen times. "
             "Tilting the glass only moves it."),
         sources=[f"{RM} §10.6", f"{BR}/out/stray.json (ghosts)", f"{BR}/out/thermal.json"]),
    dict(id="parts", chapter="Stray light", title="Parts to keep an eye on",
         visual="parts",
         narration=(
             "The window's O-rings sit in a clamp ring that absorbs up to about 4 watts while lasing; their limit is "
             "204 degrees Celsius. Keep the camera's filter in: it blocks our wavelength. The oxygen sensor samples "
             "from outside the box. Keep printed parts out of the box. And it all ends up as heat: up to 95 watts "
             "more over a layer. As an upper bound, that brings the box air to 44 degrees Celsius, near ftctl's 45 "
             "degree hold."),
         sources=[f"{RM} §10.5, §10.7", f"{BR}/out/thermal.json"]),
    # ---------------------------------------------------------------- 6. What we do about it
    dict(id="made", chapter="What we do about it", title="Already in ftctl and the design",
         visual="made",
         narration=(
             "Already done: ftctl refuses slow marks, which removes the parked keyhole: 150 watts down to 29. It "
             "hatches toward the axis: the pool's 29 down to 4. It keeps 15 millimeters clear of the lens axis, and "
             "won't arm if the laser's back-reflection bit, status bit 3, is set. The substrates are drawn blasted, "
             "the tube is bare, the ladder rule is in the procedure, and the plan calls for a V-coated slide."),
         sources=[f"{RM} §10.8 ranks 1-8", f"{BR}/out/design.json (steps)"]),
    dict(id="tilt1", chapter="What we do about it", title="Proposed: tilt the head 1°, about the bed",
         visual="tilt1",
         narration=(
             "Proposed: a one-degree head tilt, turned about the bed: a shim, and the head moved back 6 millimeters. "
             "With the V-coated slide, the pool's worst drops from 4.65 watts into the core to 1.3, and the cladding "
             "from 18 to 9. Check the sign before any power: with one galvo command held over the plate, mark the "
             "guide beam on a card on the plate and 50 millimeters up, with the head level and then tilted. Tilted "
             "the right way, the offset between the marks grows by 0.87 millimeters. If it shrinks, the sign is "
             "wrong."),
         sources=[f"{RM} §10.8 rank 9, §10.9", f"{BR}/out/design.json"]),
    dict(id="watch", chapter="What we do about it", title="Proposed: catch what's left, and ask IPG",
         visual="watch",
         narration=(
             "Also proposed: a return ring under the collimator, with a 12 millimeter bore, would cut the worst "
             "light on IPG's collimator face from 65 watts to under 10. Thermocouples on the collimator and the head "
             "entrance, and a photodiode on the return, would catch what the models missed. And we should ask IPG, "
             "with the serial number, what its core and cladding can take."),
         sources=[f"{RM} §10.7, §10.8 ranks 10, 11, 13, 17", f"{BR}/out/ring.json"]),
    dict(id="worst", chapter="What we do about it", title="What's left: a few watts from the melt pool",
         visual="worst",
         narration=(
             "With everything done, including the V-coated slide, which lets 13.5 percent more light back, the worst "
             "left is the melt pool: 4.65 watts into the core and 18 into the cladding, up to 23 if it ripples. With "
             "the one-degree tilt, 1.3 and 9. A moving keyhole, a blasted plate and powder each put under a watt "
             "into the core. Are a few watts safe? No maker says. That's the question for IPG."),
         sources=[f"{RM} §10.9"]),
    # ---------------------------------------------------------------- 7. Checklist
    dict(id="checklist", chapter="Checklist", title="Checklist",
         visual="checklist",
         narration=(
             "The checklist. At startup: ask IPG, with the serial number. Read the laser's status word at every "
             "power-up, and never arm with bit 3 set. Measure the lens's telecentricity with 50 watt marks at two "
             "heights. Start with 50 watt lines on a blasted plate. Check any head tilt's sign and pivot with the "
             "guide beam. Every build: a matte, blasted plate, powder for first layers, every mark through ftctl, "
             "and ladder plates leaning away. If bit 3 trips, stop and find out why."),
         sources=[f"{RM} §5.5, §5.6, §10.8, §10.9"]),
    dict(id="outro", chapter="Checklist", title="Where it all comes from",
         visual="outro",
         narration=(
             "Every number here, and the scripts behind it, are in issue 451. Questions go there too."),
         sources=[RM, f"{BR}/sim/README.md"]),
]


def write_script():
    words = sum(len(s["narration"].split()) for s in SCENES)
    lines = ["# Script: back reflection on FT-1 (issue 451)", "",
             f"{len(SCENES)} scenes, {words} words. Written by [`scenes.py`](scenes.py); every number comes from "
             f"[`{BR}/`](../../analysis/optics/back-reflection/README.md) and is simulated or an estimate.", ""]
    chapter = None
    for i, s in enumerate(SCENES, 1):
        if s["chapter"] != chapter:
            chapter = s["chapter"]
            lines += [f"## {chapter}", ""]
        lines += [f"**{i}. {s['title']}** (`{s['id']}`, visual `{s['visual']}`)", "", s["narration"], "",
                  "Sources: " + "; ".join(f"`{x}`" for x in s["sources"]), ""]
    (HERE / "script.md").write_text("\n".join(lines))
    print(f"{len(SCENES)} scenes, {words} words")


if __name__ == "__main__":
    ids = [s["id"] for s in SCENES]
    assert len(ids) == len(set(ids)), "duplicate scene ids"
    write_script()
