"""Scene list for the video "FT-1's scan controller board: the layout, the simulations and the enclosure" (issue 551).
One entry a scene: its chapter, its on-screen headline (one message), its visual (a function in slides.py, or a clip
built by clips.py from a frame sequence), the assets it shows (repo paths under scan-controller/, globs allowed;
the first match is used, and a scene whose asset is missing gets a placeholder panel), the narration (spoken by
Kokoro af_heart through narrate.py) and its sources.

Nothing on the board has been built or measured. Every number is simulated (ngspice, the field and thermal models),
from a model, an estimate, or a data-sheet or quoted value, and the narration and the slides' tags say which.
Numbers are written as digits here and spoken as words by narrate.spoken(); captions show them as written.
TODO marks a result that the simulations or JLC's quote haven't produced yet (phase 2 fills them in).

    python scenes.py        # writes script.md (the script, one paragraph a scene, with its visual and sources)
"""
from __future__ import annotations

import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SPEC = "design/spec.md"
README = "README.md"
SPICE, FIELDS, THERMAL, SI = "sim/spice", "sim/fields", "sim/thermal", "sim/si"
REN = "kicad/renders"
ENC = "enclosure"

SCENES = [
    # ---------------------------------------------------------------- 1. What the board does
    dict(id="intro", chapter="What the board does", title="FT-1's scan controller board",
         visual="hero", assets=[f"{REN}/*hero*.png", f"{REN}/*iso*top*.png", f"{REN}/*top*.png"],
         tag="KiCad 3D render · not built yet",
         narration=(
             "This is FT-1's scan controller board, for the team building the printer. It replaces SCANLAB's RTC4 "
             "card and the Windows PC that card needs. A Raspberry Pi Pico 2 streams positions to the hurrySCAN 25 "
             "scan head, switches the laser on and off, and sets its power. Nothing here has been built or measured "
             "yet. Every number is simulated, from a model, or an estimate, and each slide says which."),
         sources=[SPEC, "issue 549"]),
    dict(id="role", chapter="What the board does", title="Where it sits in FT-1",
         visual="role", assets=[], tag="XY2-100 timing: SCANLAB's pin-out sheet (issue 549) · design: spec.md",
         narration=(
             "The Pi 5 sends each layer's vectors over USB. The board turns them into XY2-100, the head's "
             "2 megahertz serial link: 100,000 positions a second for each mirror, 16 bits each. It switches the "
             "laser's gate in step with the mirrors, sets its 0 to 10 volt power input, and reads four status lines "
             "from the cabinet. It is never part of the safety chain. The interlocks and the safety relay stay "
             "hardware, and they cut the laser without it."),
         sources=[SPEC + " §2, §5", "control/README.md §2, §5"]),
    # ---------------------------------------------------------------- 2. Four isolated islands
    dict(id="domains", chapter="Four isolated islands", title="Four islands that share no copper",
         visual="domains", assets=[], tag="Design: spec.md, blocks and isolation domains",
         narration=(
             "The board is split into four islands. Logic holds the Pico 2, the watchdog and the 24 volt input. Head "
             "drives the cable to the scan head. Laser holds the analog output and the gate driver. Field reads the "
             "cabinet's status lines. Only isolators, optocouplers and two small isolated power modules cross "
             "between them. The laser, the head and the cabinet each have their own ground; join them through one "
             "board, and noise from the heater supply, the motors and the laser has a loop to flow around."),
         sources=[SPEC + " (domains)"]),
    dict(id="failsafe", chapter="Four isolated islands", title="A lit LED is the permission",
         visual="failsafe", assets=[], tag="Design: spec.md §3, the fail-safe rule",
         narration=(
             "One rule runs through the design: the laser may fire only while an optocoupler's LED is lit. If the "
             "logic side loses power, resets, hangs or stops streaming, those LEDs go dark. The gate output drops, "
             "and the analog output is clamped to 0 volts. Firmware can't override it: it's in the wiring."),
         sources=[SPEC + " §3, §4"]),
    # ---------------------------------------------------------------- 3. The layout, part by part
    dict(id="edge", chapter="The layout, part by part", title="Every cable comes in on one edge",
         visual="board:edge", assets=[f"{REN}/*top*.png"], tag="KiCad layout · 4 layers, 170 × 100 mm",
         narration=(
             "Here's the layout: 4 layers, 170 by 100 millimeters. Every connector sits on one edge. From the left: "
             "the DB-25 to the scan head, the laser's terminal block, the status inputs, 24 volts in, and the Pico's "
             "USB. With every cable on one side, noise picked up on a cable meets the enclosure wall where it "
             "enters, instead of crossing the board on its way to ground."),
         sources=[SPEC + " §8", "kicad/"]),
    dict(id="barrier", chapter="The layout, part by part", title="Gaps on every layer",
         visual="board:domains", assets=[f"{REN}/*domain*.png", f"{REN}/*gnd*.png", f"{REN}/*In1*.png"],
         tag="KiCad layout · layer 2 ground planes, one per island",
         narration=(
             "Each island has its own ground plane on layer 2, and a gap of at least 3.5 millimeters on all four "
             "layers separates them. The isolators and the power modules straddle the gaps. Nothing else crosses."),
         sources=[SPEC + " §8"]),
    dict(id="head", chapter="The layout, part by part", title="Head: isolated RS-422 to the DB-25",
         visual="board:HEAD", assets=[f"{REN}/*head*.png", f"{REN}/*top*.png"],
         tag="KiCad layout · XY2-100 pin-out: SCANLAB (issue 549)",
         narration=(
             "Behind the DB-25 is the head block. Two isolators carry the clock, sync and position lines across the "
             "gap, and bring the head's status line back. Six SP3485 transceivers drive the differential pairs: five "
             "as drivers, one as the status receiver. Each pair gets a surge diode at the connector and runs as a "
             "matched pair to SCANLAB's pins: clock on 1 and 14, sync on 2 and 15. A small isolated module and a "
             "3.3 volt regulator power the block, so the drivers' supply stays fixed."),
         sources=[SPEC + " §5"]),
    dict(id="laser", chapter="The layout, part by part", title="Laser: 0-10 V, and a gate that needs two yeses",
         visual="board:LASER", assets=[f"{REN}/*laser*.png", f"{REN}/*top*.png"], tag="KiCad layout · design: spec.md §4",
         narration=(
             "The laser block. A 16-bit DAC with a 2.5 volt reference feeds an op-amp with a gain of 4, for the "
             "laser's 0 to 10 volt power input. A small MOSFET holds the op-amp's input at 0 unless the board is "
             "armed. Two optocouplers bring the gate request and the arm signal across, and a gate driver puts out "
             "12 volts only when both are on. The DAC starts at 0 on power-up, and a pull-down holds the output at 0 "
             "when the block has no power."),
         sources=[SPEC + " §4"]),
    dict(id="field", chapter="The layout, part by part", title="Field: four status inputs, read only",
         visual="board:FIELD", assets=[f"{REN}/*field*.png", f"{REN}/*top*.png"], tag="KiCad layout · design: spec.md §6",
         narration=(
             "The field block reads four 24 volt status lines from the cabinet, such as the safety relay's output "
             "and the lid switch, through four optocouplers, each with its own LED. The board only reads them. The "
             "hardware chain acts on its own."),
         sources=[SPEC + " §6"]),
    dict(id="logic", chapter="The layout, part by part", title="Logic: the Pico 2 and the watchdog",
         visual="board:LOGIC", assets=[f"{REN}/*logic*.png", f"{REN}/*pico*.png", f"{REN}/*top*.png"],
         tag="KiCad layout · design: spec.md §2, §3",
         narration=(
             "The logic block holds the Pico 2, soldered flat by its edge pads, with its USB at the board's edge. "
             "Beside it is the watchdog: a one-shot timer that the firmware's stream has to restart every 100 "
             "microseconds. If the restarts stop for half a millisecond, its output drops, and an AND gate takes the "
             "gate request away."),
         sources=[SPEC + " §2, §3"]),
    dict(id="power", chapter="The layout, part by part", title="24 V in: fuse, diode, clamp, 100 V buck",
         visual="board:POWER", assets=[f"{REN}/*power*.png", f"{REN}/*top*.png"],
         tag="KiCad layout · ratings: data sheets (spec.md §1)",
         narration=(
             "24 volts comes in through a 1 amp fuse and a Schottky diode that blocks reverse polarity. A surge "
             "diode that starts to conduct at 64 volts clamps fast spikes, and a buck converter rated to 100 volts "
             "makes the 5 volt rail. So a 58 volt load-dump-style surge passes without touching the clamp."),
         sources=[SPEC + " §1"]),
    dict(id="tps", chapter="The layout, part by part", title="Test points and LEDs on everything",
         visual="board:TP", assets=[f"{REN}/*top*.png"], tag="KiCad layout · design: spec.md §7",
         narration=(
             "Test points sit on every rail and every key signal, each one labeled, with a ground point in each "
             "island. LEDs show each island's power, armed, the gate, and each status input, so you can read the "
             "board's state without a scope."),
         sources=[SPEC + " §7"]),
    # ---------------------------------------------------------------- 4. What the simulations show
    dict(id="eye", chapter="What the simulations show", title="RS-422 over 5 m: the eye stays open",
         visual="plot", assets=[f"{SPICE}/img/video/*eye*.png"], tag="Simulated · ngspice · TODO",
         narration=(
             "First, the link to the head, simulated in ngspice: the SP3485 drivers, 5 meters of twisted pair and "
             "the head's termination, at the 2 megahertz clock. At the far end the eye stays open: TODO volts high "
             "against the receiver's 0.2 volt threshold, and TODO nanoseconds wide out of 500."),
         sources=[f"{SPICE}/"]),
    dict(id="aout", chapter="What the simulations show", title="0-10 V settles well inside the laser's 100 µs",
         visual="plot", assets=[f"{SPICE}/img/video/*aout*step*.png", f"{SPICE}/img/video/*settl*.png"],
         tag="Simulated · ngspice · TODO",
         narration=(
             "The 0 to 10 volt output settles to within one 16-bit step in TODO microseconds, simulated. The laser "
             "itself takes about 100 microseconds to follow, by IPG's guide."),
         sources=[f"{SPICE}/", "control/README.md §5"]),
    dict(id="reset", chapter="What the simulations show", title="On a reset or power loss, the output goes to 0",
         visual="plot", assets=[f"{SPICE}/img/video/*reset*.png", f"{SPICE}/img/video/*power*.png"],
         tag="Simulated · ngspice · TODO",
         narration=(
             "What matters more is what happens when something goes wrong. When the Pico resets, the DAC on the "
             "isolated side would hold its last value. The clamp pulls the output to 0 in TODO microseconds. On "
             "power-up and power loss, it never rises above TODO millivolts."),
         sources=[f"{SPICE}/"]),
    dict(id="watchdog", chapter="What the simulations show", title="Lost stream to gate off: TODO ms, worst case",
         visual="plot", assets=[f"{SPICE}/img/video/*watchdog*.png", f"{SPICE}/img/video/*gate*.png"],
         tag="Simulated · ngspice, parts at tolerance limits · TODO",
         narration=(
             "The watchdog's worst case, with every part at its tolerance limit: from the last heartbeat to the gate "
             "output going low takes TODO milliseconds, simulated. The laser's own gate input adds about 20 "
             "microseconds."),
         sources=[f"{SPICE}/"]),
    dict(id="surge", chapter="What the simulations show", title="The 24 V input rides through a 58 V surge",
         visual="plot", assets=[f"{SPICE}/img/video/*surge*.png", f"{SPICE}/img/video/*dump*.png",
                                f"{SPICE}/img/video/*24v*.png"],
         tag="Simulated · ngspice · TODO",
         narration=(
             "The 24 volt input. In a 58 volt load-dump-style surge, the buck's input peaks at TODO volts, under its "
             "100 volt rating. Reverse polarity is blocked. Plugging in a live cable rings to TODO volts, simulated."),
         sources=[f"{SPICE}/"]),
    dict(id="iso", chapter="What the simulations show", title="The isolated supplies hold, empty or loaded",
         visual="plot", assets=[f"{SPICE}/img/video/*iso*.png", f"{SPICE}/img/video/*suppl*.png"],
         tag="Simulated · ngspice · TODO",
         narration=(
             "The two isolated supplies, from no load to full load: the head's 3.3 volts stays regulated, and the "
             "laser side's 12 volts stays between TODO and TODO volts, inside every part's rating."),
         sources=[f"{SPICE}/"]),
    dict(id="si", chapter="What the simulations show", title="On the board: short traces, small crosstalk",
         visual="plot", assets=[f"{SI}/img/video/*.png"], tag="Simulated · 2D field solver · TODO",
         narration=(
             "On the board, a 2D field solver puts the RS-422 pairs at TODO ohms. At 2 megahertz, traces this short "
             "barely act as transmission lines, so that matters little. Crosstalk from the clock onto the analog "
             "line is TODO millivolts, simulated."),
         sources=[f"{SI}/"]),
    dict(id="thermal", chapter="What the simulations show", title="In 44 °C cabinet air, every part stays in rating",
         visual="plot", assets=[f"{THERMAL}/img/video/*.png"], tag="Model · 1.5 W, an estimate · TODO",
         narration=(
             "And heat. The board dissipates about 1.5 watts, an estimate. In its enclosure, in cabinet air at 44 "
             "degrees, an upper bound from the back-reflection study, the hottest part reaches TODO degrees, inside "
             "its rating."),
         sources=[f"{THERMAL}/", SPEC + " §9"]),
    # ---------------------------------------------------------------- 5. The enclosure
    dict(id="enc_options", chapter="The enclosure", title="Three enclosures, compared",
         visual="image", assets=[f"{ENC}/img/video/*option*.png", f"{ENC}/img/*option*.png"], tag="CadQuery models",
         narration=(
             "Three enclosures were compared: a die-cast aluminum box, a plastic DIN-rail housing with a steel "
             "shield can over the board, and a box 3D printed from conductive filament. Their shielding was "
             "calculated from mains at 60 hertz, through the supplies' switching near 100 kilohertz, to our own "
             "2 megahertz clock."),
         sources=[f"{ENC}/", f"{FIELDS}/"]),
    dict(id="enc_se", chapter="The enclosure", title="Conductive filament barely shields",
         visual="plot", assets=[f"{FIELDS}/img/video/*shield*.png", f"{FIELDS}/img/video/*SE*.png"],
         tag="Model · shielding effectiveness · TODO",
         narration=(
             "The aluminum box gives TODO decibels at 2 megahertz. Conductive filament is about TODO ohm-centimeters, "
             "millions of times more resistive than aluminum, and gives TODO decibels. At 60 hertz, no thin box "
             "shields a magnetic field well, so distance does that job."),
         sources=[f"{FIELDS}/"]),
    dict(id="enc_build", chapter="The enclosure", title="TODO: the chosen box, assembled",
         visual="clip:enc_build", assets=[f"{ENC}/img/video/assembly/*.png", f"{ENC}/img/video/*assembl*.png",
                                          f"{ENC}/img/*assembl*.png"],
         tag="CadQuery model",
         narration=(
             "The choice: TODO. The board sits on four standoffs. The DB-25's flange screws to the wall, which bonds "
             "the cable's shield to the box all the way around. A cable gland takes the laser and status wiring, "
             "and a ground stud bonds the box to the cabinet."),
         sources=[f"{ENC}/"]),
    dict(id="enc_cab", chapter="The enclosure", title="In FT-1's cabinet",
         visual="clip:enc_cab", assets=[f"{ENC}/img/video/cabinet/*.png", f"{ENC}/img/video/*cabinet*.png",
                                        f"{ENC}/img/*cabinet*.png"],
         tag="CadQuery model · FT-1 CAD",
         narration=(
             "Here it is in FT-1's cabinet model, TODO. The model shows no clashes with anything around it."),
         sources=[f"{ENC}/", "cad/ft_electrical.py"]),
    # ---------------------------------------------------------------- 6. Interference in the cabinet
    dict(id="emi_map", chapter="Interference in the cabinet", title="Which neighbors couple in",
         visual="plot", assets=[f"{FIELDS}/img/video/*field*map*.png", f"{FIELDS}/img/video/*bfield*.png",
                                f"{FIELDS}/img/video/*map*.png"],
         tag="Model · from FT-1's CAD · TODO",
         narration=(
             "Which neighbors matter? A field model of the cabinet, built from FT-1's CAD, puts the heater supply, "
             "the heater cables, the solid-state relays, the motor leads and the mains wiring where they actually "
             "are. The biggest coupling onto the board comes from TODO."),
         sources=[f"{FIELDS}/", "cad/ft_electrical.py"]),
    dict(id="emi_cable", chapter="Interference in the cabinet", title="Noise on the scan head cable",
         visual="plot", assets=[f"{FIELDS}/img/video/*induced*.png", f"{FIELDS}/img/video/*cable*.png"],
         tag="Simulated · TODO",
         narration=(
             "On the DB-25 cable, the induced noise is TODO with an unshielded cable, and TODO with a shielded one "
             "bonded to the box, simulated. The RS-422 receivers tolerate TODO, so the margin is TODO."),
         sources=[f"{FIELDS}/"]),
    dict(id="emi_reco", chapter="Interference in the cabinet", title="Where to put it, and how to wire it",
         visual="bullets", assets=[], tag="From the field model · TODO",
         bullets=["Position: TODO", "Scan head cable: away from heater and motor cables", "Cross other cables at 90°",
                  "One ground stud to the cabinet"],
         narration=(
             "So: TODO. Keep the scan head cable away from the heater and motor cables, and cross them at right "
             "angles where they must meet. Bond the box to the cabinet at one stud, and the cable shield to the box "
             "at the connector."),
         sources=[f"{FIELDS}/"]),
    # ---------------------------------------------------------------- 7. Cost and next steps
    dict(id="cost", chapter="Cost and next steps", title="5 assembled boards: TODO from JLC",
         visual="cost", assets=[], tag="Quoted live on JLC's site, TODO date",
         numbers=[("5 assembled", "TODO"), ("5 bare", "TODO"), ("Arrive in", "TODO")],
         narration=(
             "From JLC's site, read live: 5 assembled boards cost TODO dollars, and 5 bare boards TODO. With JLC's "
             "build time, shipping and BYU's ordering, they arrive in about TODO."),
         sources=["README.md (JLC quote)"]),
    dict(id="next", chapter="Cost and next steps", title="Next: firmware, then the bench",
         visual="bullets", assets=[], tag="Firmware plan: issue 549 · files: issue 551",
         bullets=["Firmware: PIO frames, DMA, second core streams (issue 549)",
                  "Bench test: guide beam only, scope on every test point",
                  "Then the laser"],
         narration=(
             "Next is the firmware from issue 549: the Pico's PIO for the frames, DMA to feed it, and the second core "
             "for streaming. Then a bench test with the guide beam only and a scope on every test point, before the "
             "laser fires. The KiCad files, the simulations and the code behind this video are in issue 551. "
             "Questions go there too."),
         sources=["issue 549", "issue 551"]),
]


def write_script():
    words = sum(len(s["narration"].split()) for s in SCENES)
    todo = sum(s["narration"].count("TODO") for s in SCENES)
    lines = ["# Script: FT-1's scan controller board (issue 551)", "",
             f"{len(SCENES)} scenes, {words} words, {todo} numbers still marked TODO. Written by "
             "[`scenes.py`](scenes.py). Nothing has been built or measured: every number is simulated, from a model, "
             "an estimate, or a data-sheet value, and the slides say which.", ""]
    chapter = None
    for i, s in enumerate(SCENES, 1):
        if s["chapter"] != chapter:
            chapter = s["chapter"]
            lines += [f"## {chapter}", ""]
        lines += [f"**{i}. {s['title']}** (`{s['id']}`, visual `{s['visual']}`)", "", s["narration"], "",
                  "Assets: " + ("; ".join(f"`{a}`" for a in s["assets"]) or "drawn in slides.py"), "",
                  "Sources: " + "; ".join(f"`{x}`" for x in s["sources"]), ""]
    (HERE / "script.md").write_text("\n".join(lines))
    print(f"{len(SCENES)} scenes, {words} words, {todo} TODO")


if __name__ == "__main__":
    ids = [s["id"] for s in SCENES]
    assert len(ids) == len(set(ids)), "duplicate scene ids"
    write_script()
