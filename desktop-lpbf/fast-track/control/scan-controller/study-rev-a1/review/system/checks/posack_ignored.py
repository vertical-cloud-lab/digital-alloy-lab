"""Finding B2 a second way: does anything act when the head says a mirror is not where it was told to be?

    python posack_ignored.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

SCANLAB's status word has two position-acknowledge bits (PosAck X and Y: bits 3 and 4 in the driver's
`status_bits`, each sent twice, in bits 15-8 and 7-0). A jammed galvo or a failed axis driver with the head's supply
still good shows there and nowhere else. This check puts a well-formed status frame on the firmware's C core with
one of those bits low in both copies, for the whole of a list, and looks at what the controller and the driver do:

- with the driver's default mask (since PR 556's c201c71d: PowerOK and TempOK, both copies);
- with the two PosAck bits added to the mask by hand, which is what B2's bench step would end in;
- and, for comparison, with TempOK low in both copies, which the default mask does cover.

No hardware is involved. A real head drops PosAck for a moment on every long jump, which this check does not model:
it only shows which bits the code as written acts on.
"""
import json
import pathlib
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True
src = pathlib.Path(sys.argv[1]).resolve()
work = pathlib.Path(tempfile.mkdtemp(prefix="posack_")) / "control"
shutil.copytree(src / "ftctl", work / "ftctl", ignore=shutil.ignore_patterns("__pycache__"))
shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                ignore=shutil.ignore_patterns("build", "__pycache__"))
sys.path.insert(0, str(work))
sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))

import xy2core  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.hw import xy2  # noqa: E402
from ftctl.scanprog import synthetic  # noqa: E402

prog = synthetic(80)


def name(code):
    return xy2.FAULT_NAMES.get(code, code)


def run(bit_low, mask=None):
    """One list with the status word's bit `bit_low` reading 0 in both copies from 20 ms into the list to its end."""
    dev = xy2core.CoreDevice(ticks_per_status=200)          # 2 ms of frames per status request
    cfg = Config()
    card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02, status_mask=mask)
    card.open()
    shift = getattr(card.limits, "status_shift", 1) if card.limits is not None else 1
    good = dev.head_raw
    bad = good & ~(((1 << bit_low) | (1 << (bit_low + 8))) << shift)
    card.load_layer(prog.layer(0), cfg.laser)
    card.start()
    for _ in range(10):                                     # 20 ms into the list
        card.busy()
    n0 = len(dev.list_frames())
    dev.set_inputs(head_raw=bad)
    st = card.status()
    seen = card.head_status() if hasattr(card, "head_status") else None
    for _ in range(200000):
        if not card.busy():
            break
    fr = dev.list_frames()
    rep = card.layer_report() if hasattr(card, "layer_report") else {}
    end = card.status()
    return dict(mask_sent_to_the_controller=hex(card.status_mask), good_frame=hex(good), frame_with_the_bit_low=hex(bad),
                what_the_driver_reads=seen, fault_right_after=name(st["fault"]) or "none",
                list_end=rep.get("end"), frames_run=rep.get("frames"), frames_planned=rep.get("planned"),
                frames_run_with_the_bit_low=int(len(fr) - n0),
                gate_on_frames_with_the_bit_low=int((fr["gate"][n0:] > 0).sum()),
                fault_at_the_end=name(end["fault"]) or "none", still_armed=bool(end["flags"] & xy2.FL_ARMED))


probe = xy2.Xy2Scan(Config(), prog.timing(), link=xy2core.CoreDevice(ticks_per_status=200), heartbeat_hz=0,
                    reply_timeout_s=0.02)
probe.open()
bits = probe.status_bits
shift = getattr(probe.limits, "status_shift", 1) if probe.limits is not None else 1
default_mask = probe.status_mask
with_posack = default_mask
for b in (bits["pos_x"], bits["pos_y"]):
    with_posack |= ((1 << b) | (1 << (b + 8))) << shift

res = {
    "status_bits_in_the_driver": bits,
    "default_mask": hex(default_mask),
    "mask_with_both_posack_bits_added": hex(with_posack),
    "PosAck X low for the rest of the list, default mask": run(bits["pos_x"]),
    "PosAck Y low for the rest of the list, default mask": run(bits["pos_y"]),
    "PosAck X low, the two PosAck bits added to the mask": run(bits["pos_x"], with_posack),
    "TempOK low for the rest of the list, default mask (for comparison)": run(bits["temp"]),
}
text = json.dumps(res, indent=1, ensure_ascii=False)
print(text)
if len(sys.argv) > 2:
    pathlib.Path(sys.argv[2]).write_text(text + "\n")
