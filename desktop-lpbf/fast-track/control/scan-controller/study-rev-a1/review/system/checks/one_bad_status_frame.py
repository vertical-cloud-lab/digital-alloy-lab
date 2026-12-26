"""What one bad status frame from the scan head does to a build, on the firmware's own C core.

    python one_bad_status_frame.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Since PR 556's c201c71d (the fix for finding S2) the firmware checks the head's status frame on every 1 ms poll
while it is armed, whatever the mask is: the fixed bits must be right and the word's two bytes equal. The frame it
looks at is the last one the PIO received (firmware/pico/main.c: `ctl.head_raw = pio_sm_get(...)`), with no parity
check on it and no count of bad frames in a row. This asks what follows when the head is healthy and one frame
arrives wrong, for one poll only:

- during a list: one bit of the 16-bit word flipped for one poll, then the good frame again;
- the same in the pause between two lists, with the controller still armed;
- the frame's bits outside the word (its three header bits and its parity bit) wrong instead;
- for comparison, the same single bad poll on PR 556 as the review found it (efac29e0), if that is the path given.

It runs PR 556's C core built for the host by that branch's own harness, with its host driver. Nothing here says
how often a real frame is wrong: that depends on the cable, the head and what switches near it, and has to be
counted on the bench. Nothing here is measured.
"""
import json
import pathlib
import shutil
import sys
import tempfile

src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="badframe_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl")
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware", ignore=shutil.ignore_patterns("build"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

prog = synthetic(80)


def name(code):
    return xy2.FAULT_NAMES.get(code, code)


def make():
    dev = xy2core.CoreDevice(ticks_per_status=200)          # 2 ms of frames per status request
    cfg = Config()
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
    card.open()
    return dev, card, cfg


def one_poll(dev, bad):
    """The bad frame is the one in the register for exactly one 1 ms poll; the next poll sees the good one again."""
    good = dev.head_raw
    dev.set_inputs(head_raw=bad)
    dev.set_inputs(head_raw=good)


def gate_frames(dev):
    fr = dev.list_frames()
    return int((fr["gate"] > 0).sum()), int(len(fr))


def during_a_list(flip):
    dev, card, cfg = make()
    good = dev.head_raw
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    for _ in range(10):                                     # 20 ms into the list
        card.busy()
    on0, n0 = gate_frames(dev)
    one_poll(dev, good ^ flip)
    st = card.status()
    for _ in range(200000):
        if not card.busy():
            break
    on1, n1 = gate_frames(dev)
    rep = card.layer_report() if hasattr(card, "layer_report") else {}
    return dict(good_frame=hex(good), bad_frame=hex(good ^ flip), fault_right_after=name(st["fault"]) or "none",
                still_busy_right_after=bool(st["flags"] & xy2.FL_BUSY), armed_after=bool(st["flags"] & xy2.FL_ARMED),
                list_frames_after_the_bad_frame=n1 - n0, gate_on_frames_after_the_bad_frame=on1 - on0,
                list_end=rep.get("end"), frames_run=rep.get("frames"), frames_planned=rep.get("planned"),
                fault_at_the_end=name(card.status()["fault"]) or "none")


def in_the_pause(flip):
    dev, card, cfg = make()
    good = dev.head_raw
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    for _ in range(200000):
        if not card.busy():
            break
    first = name(card.status()["fault"]) or "none"
    armed_before = bool(card.status()["flags"] & xy2.FL_ARMED)
    one_poll(dev, good ^ flip)                               # between two lists: recoating, steppers and relays at work
    st = card.status()
    try:
        card.load_layer(prog.layer(1), cfg.laser)
        card.start()
        nxt = "accepted"
    except (xy2.Nak, xy2.Xy2Error) as e:
        nxt = "refused: " + str(e)
    return dict(bad_frame=hex(good ^ flip), fault_after_the_first_list=first, armed_before_the_bad_frame=armed_before,
                fault_after_the_bad_frame=name(st["fault"]) or "none", armed_after=bool(st["flags"] & xy2.FL_ARMED),
                next_list=nxt)


shift = getattr(xy2, "STATUS_SHIFT", 1)
res = {
    "firmware_version": hex(getattr(xy2core.lib(), "t_fw_version", lambda: 0)()) if hasattr(xy2core.lib(), "t_fw_version") else None,
    "one bit of the status word wrong for one poll, during a list": [
        during_a_list(1 << (shift + b)) for b in (3, 6, 12)],
    "the same in the pause between two lists, controller armed": [in_the_pause(1 << (shift + b)) for b in (3, 12)],
    "a bit outside the 16-bit word wrong for one poll, during a list (bit 0 of the frame; its top bit)": [
        during_a_list(1), during_a_list(1 << 19)],
}
text = json.dumps(res, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
