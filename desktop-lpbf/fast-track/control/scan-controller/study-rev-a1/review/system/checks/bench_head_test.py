"""What the board will and will not do for the scan head's first test on the bench, on the firmware's C core.

    python bench_head_test.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

The scan head has to be accepted inside its return window, and only this board can drive it (no RTC card or PC was
bought). On the bench there is no oxygen analyzer, no sample valve and no safety relay, so none of J4's inputs is
true unless someone makes it true. This asks PR 556's driver and the firmware's C core (host build, as in
`c_core.py`) what still works:

- case A: nothing on J4, no RESET press, no head connected (the STATUS line reads all ones);
- case B: J4 made up (24 V on IN1 to IN3, a beat on IN4, RESET pressed) and a head with the documented status frame;
- case C: J4 made up, no head;
- case D: J4 made up, a head whose status word sits one bit over in the frame, which is one way a head built in
  2003 could differ from the manuals the firmware was written from. Nobody knows yet how this one answers.

It also reads back the two status flags that findings F16 and F17 lean on (`FL_VALVE_OPEN`, `FL_HOST_OK`).

The folder is copied to a temporary directory first. No hardware is involved: this shows what the C code does with
the inputs it is given.
"""
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="bench_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl")
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware", ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

prog = synthetic(80)
ALL_ONES = 0xFFFFF
J4_OFF = dict(safety_ok=False, permit=False, host_ok=False, o2_ok=False, valve_open=False)
J4_ON = dict(safety_ok=True, permit=True, host_ok=True, o2_ok=True, valve_open=True)


def said(e):
    code = getattr(e, "code", None)
    nak = xy2.NAK_NAMES.get(code, None) if code is not None else None
    return ("refused: NAK " + nak) if nak else f"refused: {type(e).__name__}: {str(e)[:120]}"


def attempt(fn):
    try:
        fn()
        return "accepted"
    except Exception as e:  # noqa: BLE001  (the point is to record what the driver says)
        return said(e)


def case(inputs, head):
    dev = xy2core.CoreDevice(ticks_per_status=200)
    good = int(dev.head_raw)                       # the harness's own healthy frame, whatever this branch uses
    word = {"documented": good, "none": ALL_ONES, "one bit over": (good << 1) & ALL_ONES}[head]
    dev.set_inputs(head_raw=word, **inputs)
    cfg = Config()
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    out = dict(head=head, status_frame=f"{word:#07x}")
    out["open"] = attempt(card.open)
    p0 = tuple(dev.pos)
    out["goto_2mm"] = attempt(lambda: card.goto((2.0, 0.0)))
    for _ in range(3):
        card.status()
    p1 = tuple(dev.pos)
    out["mirror_command_moved"] = bool(p1 != p0)
    out["goto_outside_the_bed_30_30_mm"] = attempt(lambda: card.goto((30.0, 30.0)))
    out["gate_allowed_after_goto"] = bool(dev.gate_allowed() if callable(dev.gate_allowed) else dev.gate_allowed)
    st = card.status()
    out["flags"] = dict(head_ok=bool(st["flags"] & xy2.FL_HEAD_OK), permit=bool(st["flags"] & xy2.FL_PERMIT),
                        host_ok=bool(st["flags"] & xy2.FL_HOST_OK), valve_open=bool(st["flags"] & xy2.FL_VALVE_OPEN),
                        armed=bool(st["flags"] & xy2.FL_ARMED))
    note = getattr(card, "head_note", None)
    if note is not None:
        out["driver_says_of_the_head"] = note()
    out["arm"] = attempt(card.arm)
    out["load_a_layer"] = attempt(lambda: card.load_layer(prog.layer(0), cfg.laser))
    out["start_the_list"] = attempt(card.start)
    ran = 0
    if out["start_the_list"] == "accepted":
        for _ in range(200000):
            if not card.busy():
                break
        fr = dev.list_frames()
        ran = int(len(fr))
        out["list_frames_with_gate_on"] = int((fr["gate"] > 0).sum())
    out["list_frames_run"] = ran
    out["fault_at_the_end"] = xy2.FAULT_NAMES.get(card.status()["fault"], card.status()["fault"])
    return out


res = {
    "A: nothing on J4, no head": case(J4_OFF, "none"),
    "A2: nothing on J4, a head with the documented frame": case(J4_OFF, "documented"),
    "B: J4 made up, a head with the documented frame": case(J4_ON, "documented"),
    "C: J4 made up, no head": case(J4_ON, "none"),
    "D: J4 made up, the status word one bit over": case(J4_ON, "one bit over"),
    "fw_version": getattr(xy2, "FW_VERSION", None) and hex(xy2.FW_VERSION),
}
text = json.dumps(res, indent=1, default=str)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
