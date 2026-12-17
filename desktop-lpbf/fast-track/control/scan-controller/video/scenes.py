"""Scene list for the video "FT-1's scan controller board: the layout, the simulations and the enclosure" (issue 551).
One entry a scene: its chapter, its on-screen headline (one message), its visual (a function in slides.py, or a clip
built by clips.py from a frame sequence), the assets it shows (repo paths under scan-controller/, globs allowed;
the first match is used, and a scene whose asset is missing gets a placeholder panel in a draft), the narration
(spoken by Kokoro af_heart through narrate.py) and its sources.

Nothing on the board has been built or measured. Every number is simulated (ngspice, the 2D field solver, the field
and thermal models), from a model, an estimate, a data sheet, or quoted, and the narration and the slides' tags say
which. The numbers are read from the results at build time (results.py), so a re-run of a simulation reaches the
script; a result that is missing reads TODO, and build.py refuses a final cut with a TODO left.
Numbers are written as digits here and spoken as words by narrate.spoken(); captions show them as written.

    python scenes.py        # writes script.md (the script, one paragraph a scene, with its visual and sources)
"""
from __future__ import annotations

import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import results as R  # noqa: E402

SPEC = "design/spec.md"
SPICE, FIELDS, THERMAL, SI = "sim/spice", "sim/fields", "sim/thermal", "sim/si"
REN = "kicad/renders"
ENC = "enclosure"


def n(x, nd=0, scale=1.0):
    """A result for the script: rounded to nd places, or TODO when it is missing."""
    if x is None:
        return "TODO"
    return f"{x * scale:,.{nd}f}"


def floor(x):
    """For "at least": round down, so the claim stays true."""
    return None if x is None else float(int(x))


X = {k: f() for k, f in R.ALL.items()}
rs, an, gt, pm, i24, iso, si, th, fl, en, jl = (X[k] for k in ("rs422", "analog", "gate", "permit", "input24", "iso",
                                                                "si", "thermal", "fields", "enclosure", "jlc"))

# ---------------------------------------------------------------- sentences that depend on a result
if an["held_worst_mV"] is not None and an["held_worst_mV"] > 100:
    HOT = (f"At the hot worst case it holds {n(an['held_worst_mV'])}, just over 1 percent; a 10 kilohm resistor in "
           f"place of 1 kilohm would bring that to {n(an['held_alt_worst_mV'])}.")
else:
    HOT = f"Even at the hot, worst-case corner it holds {n(an['held_worst_mV'])} millivolts."
if i24["surge_neg_d1_V"] is not None and i24["d1_rating_V"] and i24["surge_neg_d1_V"] > i24["d1_rating_V"]:
    NEG = (f"A negative surge is the weak spot: {n(i24['surge_neg_d1_V'])} volts across the "
           f"{n(i24['d1_rating_V'])} volt reverse diode, so the simulation suggests a two-way surge diode and a "
           "200 volt part.")
else:
    NEG = f"A negative surge stays inside the reverse diode's {n(i24['d1_rating_V'])} volt rating."
# the thermal model's hottest parts, by reference
PART = {"PS2": "the laser side's isolated supply", "PS1": "the head side's isolated supply",
        "U20": "the gate's optocoupler", "A1": "the Pico 2", "U22": "the laser side's 5 volt regulator"}
HOT_TYP = PART.get(th["typ44_part"], "TODO")
OVER44 = [r for r in th["over44"] if r != th["max44_part"]]      # other parts past their rating
if th["max44_T"] is not None and th["max44_limit"] is not None and th["max44_T"] > th["max44_limit"]:
    HEAT = (f"With the Ethernet option at full load {PART.get(th['max44_part'], 'TODO') if th['max44_part'] != th['typ44_part'] else 'it'} "
            f"reaches {n(th['max44_T'])}, about {n(th['max44_T'] - th['max44_limit'])} over"
            + (f"; so is {PART.get(OVER44[0], 'TODO')}." if len(OVER44) == 1 else
               f", with {len(OVER44)} more parts." if OVER44 else "."))
    HEAT_TITLE = "Heat: fine in room air, over at 44 °C full load"
else:
    HEAT = (f"With the Ethernet option at full load {PART.get(th['max44_part'], 'TODO') if th['max44_part'] != th['typ44_part'] else 'it'} "
            f"reaches {n(th['max44_T'])}, still inside its rating.")
    HEAT_TITLE = "Heat: only the 85 °C parts get close"
HEAD_SPREAD_MV = (iso["head_max"] - iso["head_min"]) * 1000 if iso["head_min"] is not None else None
_lead = re.search(r"(\d+)\s*-\s*(\d+)", jl["lead"] or "")
LEAD_DAYS = (_lead.group(1), _lead.group(2)) if _lead else ("TODO", "TODO")      # JLC to the door, an estimate
FIELD_RATIO = ((fl["B_p2"] / fl["B_p3"], fl["B_p1"] / fl["B_p3"]) if fl["B_p3"] and fl["B_p1"] and fl["B_p2"]
               else (None, None))

SCENES = [
    # ---------------------------------------------------------------- 1. What the board does
    dict(id="intro", chapter="What the board does", title="FT-1's scan controller board",
         subtitle="Pico 2 · XY2-100 to the hurrySCAN 25 · laser gate · 0-10 V power",
         visual="hero", assets=[f"{REN}/hero-iso.png", f"{REN}/top.png"],
         tag="KiCad 3D render of the routed board · not built yet",
         narration=(
             "This is FT-1's scan controller board. It replaces SCANLAB's RTC4 card and its Windows PC: a Pico 2 "
             "streams positions to the hurrySCAN 25 scan head, switches the laser and sets its power. Nothing here "
             "has been built yet; every number is simulated, a model, an estimate, a data-sheet value or a quote."),
         sources=[SPEC, "issue 549"]),
    dict(id="role", chapter="What the board does", title="Where it sits in FT-1",
         visual="role", assets=[], tag="XY2-100 timing: SCANLAB's pin-out sheet (issue 549) · design: spec.md",
         narration=(
             "The Pi 5 sends each layer's vectors over USB. The board turns them into XY2-100, the head's "
             "2 megahertz serial link, gates the laser in step with the mirrors, and sets its power. It's never part "
             "of the safety chain: the interlocks cut the laser without it."),
         sources=[SPEC + " §2, §5", "control/README.md §2, §5"]),
    # ---------------------------------------------------------------- 2. Four isolated islands
    dict(id="domains", chapter="Four isolated islands", title="Four islands that share no copper",
         visual="domains", assets=[], tag="Design: spec.md, blocks and isolation domains",
         narration=(
             "The board is four islands: Logic, with the Pico 2, the watchdogs, the gate permit and the 24 volt "
             "input; Head; Laser; and Field, which reads the status lines. Only isolators, optocouplers and two "
             "isolated power modules cross between them, so noise has no loop through the board."),
         sources=[SPEC + " (domains)"]),
    dict(id="failsafe", chapter="Four isolated islands", title="A lit LED is the permission",
         visual="failsafe", assets=[], tag="Design: spec.md §3, the fail-safe rule",
         narration=(
             "One rule runs through the design: the laser may fire only while an optocoupler's LED is lit. If the "
             "logic side loses power, resets, hangs or stops streaming, the LEDs go dark, the gate drops, and the "
             "analog output is clamped to 0 volts. It's in the wiring, not the firmware."),
         sources=[SPEC + " §3, §4"]),
    # ---------------------------------------------------------------- 3. The layout, part by part
    dict(id="edge", chapter="The layout, part by part", title="Every field cable comes in on one edge",
         visual="board:edge", assets=[f"{REN}/top.png"], tag="KiCad layout · 4 layers, 166 × 100 mm",
         narration=(
             "Here's the layout: 4 layers, 166 by 100 millimeters. Along the bottom edge, from the left: the DB-25 "
             "to the scan head, the laser's terminal block, the status inputs, and 24 volts in; the USB leaves on "
             "the right."),
         sources=[SPEC + " §8", "kicad/scan-controller.kicad_pcb"]),
    dict(id="barrier", chapter="The layout, part by part", title="A gap between the islands on every layer",
         visual="board:domains", assets=[f"{REN}/top.png"], tag="KiCad layout · each island's ground on all 4 layers",
         narration=(
             "Each island's ground is poured on all four layers, and a gap of 3.5 millimeters separates the islands "
             "on every layer. Only the two power modules' own pins sit closer, 0.95 millimeters apart, which is "
             "still enough at 24 volts."),
         sources=[SPEC + " §8", f"{SI}/out/summary.json (barrier)"]),
    dict(id="head", chapter="The layout, part by part", title="Head: isolated RS-422 to the DB-25",
         visual="board:HEAD", assets=[f"{REN}/top.png"], tag="KiCad layout · XY2-100 pin-out: SCANLAB (issue 549)",
         narration=(
             "Above the DB-25 is the head block. Two isolators carry the clock, sync and position lines across the "
             "gap. Five SP3485 transceivers are fitted: four drive the clock, sync and position pairs, and one "
             "receives the head's status, each pair with a surge diode at the connector. A sixth footprint, for a "
             "third axis, stays empty, because this head's Z pins must stay unconnected. An isolated module and a "
             "3.3 volt regulator power the block."),
         sources=[SPEC + " §5"]),
    dict(id="laser", chapter="The layout, part by part", title="Laser: 0-10 V, and a gate behind an opto",
         visual="board:LASER", assets=[f"{REN}/top.png"], tag="KiCad layout · design: spec.md §4",
         narration=(
             "The laser block. Two optocouplers bring the arm signal and the gate across, and an isolator carries "
             "the DAC's data. The gate driver puts out 12 volts only while the gate opto is lit. A DAC and an "
             "op-amp make the 0 to 10 volts, and a small MOSFET clamps it to 0 unless the board is armed."),
         sources=[SPEC + " §4"]),
    dict(id="field", chapter="The layout, part by part", title="Field: four status inputs, read only",
         visual="board:FIELD", assets=[f"{REN}/top.png"], tag="KiCad layout · design: spec.md §6",
         narration=(
             "The field block reads four lines through optocouplers: the oxygen analyzer's relay, the sample valve, "
             "the safety relay's OK, and the host program's heartbeat. Three of them also feed the gate permit; the "
             "safety chain itself acts on its own."),
         sources=[SPEC + " §6"]),
    dict(id="logic", chapter="The layout, part by part", title="Logic: the Pico 2 and two watchdogs",
         visual="board:LOGIC", assets=[f"{REN}/top.png"], tag="KiCad layout · design: spec.md §2, §3",
         narration=(
             "The logic block holds the Pico 2. To its left are two watchdogs: one "
             "drops 30 microseconds after the XY2-100 frames stop, the other 5 milliseconds after the firmware's "
             "heartbeat stops. Both must hold to arm the laser, and AND gates take the gate away when either drops."),
         sources=[SPEC + " §2, §3"]),
    dict(id="permit", chapter="The layout, part by part", title="The gate permit: logic only, no code",
         visual="board:PERMIT", assets=[f"{REN}/top.png"],
         tag="KiCad layout · design: spec.md §3a · protects the laser, not people",
         narration=(
             "Below the watchdogs is the gate-permit section: logic only, no code. P1 needs the oxygen analyzer's "
             "relay and an open sample valve; P2, the host program's heartbeat; P3, a dwell timer, drops the gate if "
             "it stays on past 100 milliseconds. A latch clears the moment any permit drops and sets only on RESET, "
             "and a final AND before the gate's optocoupler needs the gate request, the dwell window and the latch. "
             "The Pico can read the permit, never drive it. It protects the laser, the optics and the build; it isn't "
             "a safety function for people, and the safety relay and interlocks are separate. And the gate's "
             "polarity is fixed in hardware: no setting can invert it."),
         sources=[SPEC + " §3a", "issue 550"]),
    dict(id="power", chapter="The layout, part by part", title="24 V in: fuse, diode, clamp, 100 V buck",
         visual="board:POWER", assets=[f"{REN}/top.png"], tag="KiCad layout · ratings: data sheets (spec.md §1)",
         narration=(
             "24 volts comes in at the bottom right, through a 1 amp fuse and a Schottky diode against reverse "
             "polarity. A surge diode clamps fast spikes from 64 volts, and a buck rated to 100 volts, just below "
             "the Pico, makes 5 volts."),
         sources=[SPEC + " §1"]),
    dict(id="tps", chapter="The layout, part by part", title="Test points and LEDs everywhere",
         visual="board:TP", assets=[f"{REN}/top.png"], tag="KiCad layout · design: spec.md §7",
         narration=(
             "Test points sit on every rail and key signal, with a ground in each island, and LEDs show power, "
             "armed, the gate, the permits and the inputs, so you can read the board without a scope."),
         sources=[SPEC + " §7"]),
    # ---------------------------------------------------------------- 4. What the simulations show
    dict(id="eye", chapter="What the simulations show", title="RS-422 over 5 m: the eye stays open",
         visual="plot", assets=[f"{SPICE}/img/video/rs422_eyes.png"],
         tag="Simulated · ngspice · SP3485 drivers, 5 m of cable, the head's termination",
         narration=(
             "First, the link to the head over 5 meters of twisted pair, simulated in ngspice. At the far end the "
             f"eye stays open: {n(rs['level_V'], 1)} volts against a 0.2 volt threshold, {n(rs['eye_ns'])} "
             f"nanoseconds wide out of 500. At the worst case the data still settles {n(rs['margin_worst_ns'])} "
             "nanoseconds before it's sampled."),
         sources=[f"{SPICE}/out/rs422.json"]),
    dict(id="aout", chapter="What the simulations show", title="0-10 V settles long before the laser follows",
         visual="plot", assets=[f"{SPICE}/img/video/analog_steps.png"],
         tag="Simulated · ngspice · the laser's 100 µs: IPG's data",
         narration=(
             f"The 0 to 10 volt output settles to within one 16-bit step in {n(an['settle_lsb_us'], 1)} "
             "microseconds, simulated. The laser itself takes about 100 microseconds to follow, by IPG's data."),
         sources=[f"{SPICE}/out/analog.json", "control/README.md §5"]),
    dict(id="reset", chapter="What the simulations show", title=f"Disarmed, the output nears 0 V in {n(an['drop_us'], 1)} µs",
         visual="plot", assets=[f"{SPICE}/img/video/analog_arm_drop.png"],
         tag="Simulated · ngspice · 2N7002 clamp at typical and worst-case corners",
         narration=(
             "When the board disarms, the clamp pulls the output below 0.1 volts in "
             f"{n(an['drop_us'], 1)} microseconds and holds it near {n(an['held_typ_mV'])} millivolts, simulated. "
             f"{HOT}"),
         sources=[f"{SPICE}/out/analog.json"]),
    dict(id="watchdog", chapter="What the simulations show", title=f"Frames stop: gate low within {n(gt['frame_worst_us'])} µs",
         visual="plot", assets=[f"{SPICE}/img/video/gate_watchdog_summary.png",
                                f"{SPICE}/img/video/gate_frames_stop.png"],
         tag="Simulated · ngspice, parts at their tolerance limits · Monte Carlo",
         narration=(
             "The watchdogs, with every part at its tolerance limit: when the frames stop, the gate goes low within "
             f"{n(gt['frame_worst_us'])} microseconds; when the firmware hangs, within {n(gt['hb_worst_ms'], 1)} "
             "milliseconds, simulated. In a Monte Carlo run neither trips in normal running, with margins of "
             f"{n(gt['frame_margin_x'], 1)} and {n(gt['hb_margin_x'], 1)} times."),
         sources=[f"{SPICE}/out/gate.json"]),
    dict(id="permit_sim", chapter="What the simulations show", title="Gate permit: one bug found, and fixed",
         visual="plot", assets=[f"{SPICE}/img/video/permit_power_up_no_host.png"],
         tag=(f"Simulated · ngspice · {n(pm['hb_hz'])} Hz heartbeat stops: gate off in "
              f"{n(pm['hb_stop_min_ms'])}-{n(pm['hb_stop_max_ms'])} ms"),
         narration=(
             "The simulation found one bug: at power-up the heartbeat permit read true for a quarter second with no "
             "host. The board now triggers it on the heartbeat's falling edge, and the gate stays off."),
         sources=[f"{SPICE}/out/summary.json (gate_permit)", SPEC + " §3a"]),
    dict(id="surge", chapter="What the simulations show", title="24 V input: surges, and one weak spot",
         visual="plot", assets=[f"{SPICE}/img/video/input24_surge.png"],
         tag="Simulated · ngspice · IEC 61000-4-5 style surges, ISO 16750 load dump",
         narration=(
             "The 24 volt input. A 58 volt load dump passes without the surge diode conducting. A half-kilovolt "
             f"surge blows the fuse, and the buck's input stays at or under {n(i24['surge_peak_V'])} volts, its "
             f"rating. {NEG}"),
         sources=[f"{SPICE}/out/input24.json"]),
    dict(id="iso", chapter="What the simulations show", title="The isolated supplies hold, light or loaded",
         visual="plot", assets=[f"{SPICE}/img/video/isosupply.png"],
         tag="Simulated · ngspice · module model from the data sheet",
         narration=(
             "The isolated supplies hold from light to full load: the head's 3.3 volts within "
             f"{n(HEAD_SPREAD_MV)} millivolts, and the laser side's 12 volts between {n(iso['laser_min'], 1)} and "
             f"{n(iso['laser_max'], 1)}, simulated."),
         sources=[f"{SPICE}/out/isosupply.json"]),
    dict(id="si", chapter="What the simulations show", title="On the board: short traces, small crosstalk",
         visual="plot", assets=[f"{SI}/img/video/crosstalk_groups.png", f"{SI}/img/video/crosstalk_worst_pair.png"],
         tag=f"Simulated · 2D field solver on the routed board · {n(si['cases'])} crosstalk cases",
         narration=(
             f"On the board, the RS-422 pairs come out at {n(si['z_min'])} to {n(si['z_max'])} ohms, but their legs "
             f"are only {n(si['leg_min_mm'])} to {n(si['leg_max_mm'])} millimeters long, too short to matter. The "
             f"worst crosstalk, a reset line onto the host heartbeat input, is {n(si['xt'])} millivolts against an "
             f"{n(si['xt_limit'])} millivolt limit."),
         sources=[f"{SI}/out/summary.json"]),
    dict(id="thermal", chapter="What the simulations show", title=HEAT_TITLE,
         visual="plot", assets=[f"{THERMAL}/img/video/parts_vs_ratings_44C.png",
                                f"{THERMAL}/img/video/board_temperature_44C.png"],
         tag="Power: estimate · temperatures: simulated, 1590D at P3 · ratings: data sheets",
         narration=(
             f"And heat: about {n(th['P_typ'], 1)} watts, {n(th['P_max'], 1)} at most, estimates. In the closed "
             f"box in 44 degree air, a bounding case, the hottest part is {HOT_TYP}: "
             f"{n(th['typ44_T'])} degrees at typical load against an {n(th['typ44_limit'])} degree rating, "
             f"simulated. {HEAT} In 25 degree room air, even at full load, every part keeps "
             f"{n(floor(th['max_25C']['margin']))} degrees of margin."),
         sources=[f"{THERMAL}/out/summary.json", SPEC + " §9"]),
    # ---------------------------------------------------------------- 5. The enclosure
    dict(id="enc_options", chapter="The enclosure", title="Three enclosures, compared",
         visual="image", assets=[f"{ENC}/img/video/options.png"], tag="CadQuery models",
         crop=(0, 0.27, 1, 0.77),
         captions=[(1 / 6, "die-cast aluminum\nchosen"), (3 / 6, "plastic DIN + can\nthe board doesn't fit"),
                   (5 / 6, "conductive print\nabout 9 dB, model")],
         narration=(
             "Three enclosures were compared: die-cast aluminum, a plastic DIN-rail housing with a steel can, and a "
             "box printed from conductive filament, with their shielding calculated from 60 hertz to 2 megahertz."),
         sources=[f"{ENC}/README.md", f"{FIELDS}/out/summary.json"]),
    dict(id="enc_se", chapter="The enclosure", title="Conductive filament barely shields",
         visual="plot", assets=[f"{FIELDS}/img/video/shielding_se_vs_frequency.png"],
         tag="Model · shielding effectiveness, openings included · resistivity: published",
         narration=(
             f"The aluminum box, lid on its 6 screws, gives about {n(fl['se_screws_2MHz'])} decibels at 2 megahertz, "
             f"{n(fl['se_gasket_2MHz'])} with a gasket, a model. Conductive PLA is about "
             f"{n(fl['pla_over_al'], 0, 1e-6)} million times more resistive than aluminum, and gives about "
             f"{n(fl['se_pla_2MHz'])}. At 60 hertz no thin box shields a magnetic field, so distance does that job."),
         sources=[f"{FIELDS}/out/summary.json"]),
    dict(id="enc_build", chapter="The enclosure", title="The choice: a die-cast aluminum box",
         visual="clip:enc_build", assets=[f"{ENC}/img/video/assembly/*.png"],
         tag="CadQuery model · Hammond 1590D",
         narration=(
             "The choice: a Hammond 1590D, die-cast aluminum. The board sits on four brass standoffs with "
             f"{n(en['clear_mm'])} millimeters to spare. The DB-25's flange is clamped to the wall, bonding the "
             "cable's shield all the way around, and a stud bonds the box to the cabinet's earth."),
         sources=[f"{ENC}/README.md", f"{ENC}/out/enclosure.json"]),
    dict(id="enc_cab", chapter="The enclosure", title="At P3: on the bench, where the PC stood",
         visual="clip:enc_cab", assets=[f"{ENC}/img/video/cabinet/*.png"],
         tag="CadQuery model · FT-1 CAD",
         narration=(
             "It goes at P3, flat on the bench where the PC tower stood, connector side to the back. With the PC "
             "gone, the model shows no clashes with anything around it."),
         sources=[f"{ENC}/README.md", "cad/ft_electrical.py"]),
    # ---------------------------------------------------------------- 6. Interference in the cabinet
    dict(id="emi_map", chapter="Interference in the cabinet", title=f"Why P3: {n(FIELD_RATIO[0])} to {n(FIELD_RATIO[1])} times less mains field",
         visual="plot", assets=[f"{FIELDS}/img/video/field_map_x490.png"],
         tag="Simulated · field model from FT-1's CAD",
         narration=(
             "Why P3? A field model built from FT-1's CAD places the heaters, relays, motors and mains wiring. At P3 "
             f"the mains field is {n(fl['B_p3'], 2)} microtesla, simulated; in the cabinet, {n(fl['B_p2'], 1)} to "
             f"{n(fl['B_p1'])}. In the closed box every net keeps at least {n(floor(fl['margin_min_box_dB']))} "
             "decibels of margin."),
         sources=[f"{FIELDS}/out/summary.json"]),
    dict(id="emi_cable", chapter="Interference in the cabinet", title="The scan head cable needs its braid",
         visual="plot", assets=[f"{FIELDS}/img/video/transient_common_mode.png"],
         tag="Model · a 2 kV fast burst on the mains cord, along the CAD's route",
         narration=(
             "The scan head cable is the long antenna. A fast burst on the mains cord puts "
             f"{n(fl['cm360_V'], 0, 1000)} millivolts of common mode on it with the braid clamped all around at both "
             f"ends, and {n(fl['pigtail_V'], 1)} volts with a 50 millimeter pigtail, a model. With no braid, up to "
             f"{n(fl['bare_bound_V'])} volts: far past the receivers' {n(fl['cm_limit_V'])} volt limit."),
         sources=[f"{FIELDS}/out/summary.json"]),
    dict(id="emi_reco", chapter="Interference in the cabinet", title="Where to put it, and how to wire it",
         visual="bullets", assets=[], tag="From the field model (sim/fields)",
         bullets=["Box at P3; its M5 stud to the cabinet's earth, 0.5 m or less",
                  "Braided DB-25 cable, clamped 360° at both ends",
                  "Keep cables 100 mm from mains and heater wiring",
                  "Cross other cables at 90°"],
         narration=(
             "So: the box at P3, its stud bonded to the cabinet's earth; a braided cable, clamped all around at both "
             "ends; 100 millimeters from mains and heater wiring, crossing other cables at right angles."),
         sources=[f"{FIELDS}/README.md", f"{FIELDS}/out/summary.json"]),
    # ---------------------------------------------------------------- 7. Cost and next steps
    dict(id="cost", chapter="Cost and next steps", title=f"5 assembled boards, delivered: about ${n(jl['assembled_usd'])}",
         visual="cost", assets=[],
         tag=f"JLC, read live {jl['read'] or 'TODO'} · assembled: estimates from live reads",
         numbers=[("5 bare boards", f"${n(jl['bare_usd'], 2)}", "quoted live"),
                  ("5 assembled", f"${n(jl['pcba_usd'])}", "estimate"),
                  ("delivered", f"${n(jl['assembled_usd'])}", "estimate"),
                  ("days to arrive", f"{LEAD_DAYS[0]}-{LEAD_DAYS[1]}", "estimate")],
         notes=["Assembled: boards, parts and JLC's Standard assembly",
                f"Delivered: plus UPS shipping and the {n((jl['tariff'] or 0) * 100)} % tariff",
                "JLC's own assembled total needs a sign-in, so it wasn't read"],
         narration=(
             f"From JLC's site, read live: 5 bare boards cost ${n(jl['bare_usd'], 2)}. Five assembled boards with "
             f"parts come to about ${n(jl['pcba_usd'])}, or ${n(jl['assembled_usd'])} delivered with shipping and "
             f"the {n((jl['tariff'] or 0) * 100)} percent tariff, estimates from live reads. They arrive "
             f"{LEAD_DAYS[0]} to {LEAD_DAYS[1]} working days after a paid order, also an estimate."),
         sources=["kicad/out/jlc_assembled.json", "kicad/out/jlc_live.json"]),
    dict(id="next", chapter="Cost and next steps", title="Next: firmware, then the bench",
         visual="bullets", assets=[], tag="Firmware plan: issue 549 · files: issue 551",
         bullets=["Pins checked against data sheets: 5 faults fixed",
                  "Firmware (issue 549): PIO frames, DMA, streaming",
                  "Bench test: guide beam only, scope on every test point",
                  "Then the laser"],
         narration=(
             "Before ordering, a second check of every chip's pins against its data sheet found five wiring "
             "faults: three isolators with the wrong channel directions, three surge diodes the wrong way round, "
             "and the buck's timing resistor. All five are fixed on the board. "
             "Next is the firmware from issue 549, then a bench test with the guide beam only and a scope on every "
             "test point. The files and the code behind this video are in issue 551."),
         sources=["issue 549", "issue 551", "README.md (found by the pinout review)"]),
]


def todo_count() -> int:
    """Results still missing anywhere in the script: narration, headlines, tags, bullets and numbers."""
    return sum(" ".join([s["narration"], s["title"], s.get("tag", ""), *s.get("bullets", []),
                         *(" ".join(r) for r in s.get("numbers", []))]).count("TODO") for s in SCENES)


def write_script():
    words = sum(len(s["narration"].split()) for s in SCENES)
    todo = todo_count()
    lines = ["# Script: FT-1's scan controller board (issue 551)", "",
             f"{len(SCENES)} scenes, {words} words, {todo} numbers still marked TODO. Written by "
             "[`scenes.py`](scenes.py) from the results (`results.py`). Nothing has been built or measured: every "
             "number is simulated, a model, an estimate, a data-sheet value or a quote, and the slides say which.",
             ""]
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
