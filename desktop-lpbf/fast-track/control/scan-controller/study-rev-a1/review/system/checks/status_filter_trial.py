"""A trial of the filter that finding F23 asks for, on a temporary copy of the firmware's C core.

    python status_filter_trial.py <path to PR 556's desktop-lpbf/fast-track/control> [out.json]

Since the fix for S2 the firmware ends a list, and disarms, at the first poll that finds the head's status frame
wrong (checks/one_bad_status_frame.py). F23 asks for a count of failed frames and "a fault on three bad polls
running". PR 556 put F23 off because the per-frame count belongs in firmware/pico/main.c, which the runner cannot
build. The other half, the filter, is in xy2_poll() in firmware/core/xy2_core.c, which the branch's own harness
builds for the host. This script tries that half, to see what form it should take.

It reads two things from the firmware first: xy2_poll() is called from the 1 ms tick and again from
xy2_handle_frame() for every USB packet (main.c, tick() and the main loop), so "polls" are not milliseconds: a
layer's upload is a train of packets, and each one polls.

Three builds, each in its own temporary folder. Nothing in PR 556's files is changed:

- as PR 556 is;
- trial 1: a fault when three polls running find the frame bad;
- trial 2: a fault when every poll for 2 ms has found the frame bad (three 1 ms ticks).

Cases, each on a fresh controller with a healthy head, 20 ms into the test program's first layer unless said:

- the frame wrong at one tick, at two ticks running, at three;
- the head dies (the status line reads all ones) and stays dead: how many frames still go out with the gate on;
- the frame wrong while three packets arrive inside one millisecond, as in a layer's upload, then good again;
- the frame wrong at every other tick for the whole list (a noisy line);
- the frame wrong at one tick in the pause between two lists, with the controller armed;
- the frame wrong at the moment ARM is asked for.

From PR 556's 578a8650 (firmware 2.0.4) the firmware counts the status frames it reads and the ones that fail, and
each case records both counts as STATUS reports them, so the noisy-line case shows whether anything now reports it.

Time here is counted in whole milliseconds by this script: 100 frames, then one poll, as the firmware's tick does.
Packets are handled at the millisecond they arrive in. Simulated; nothing here says how often a real frame is wrong.
"""
import ctypes as C
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

RULES = [
    ("as PR 556 is: a fault at the first poll that finds the frame bad", None),
    ("trial 1: a fault when three polls running find the frame bad",
     "((void)trial_bad_since_ms, trial_bad_polls >= 3u)"),
    ("trial 2: a fault when every poll for 2 ms has found the frame bad (three 1 ms ticks)",
     "((int32_t)(now_ms - trial_bad_since_ms) >= 2)"),
]

PATCH = [
    ("static uint32_t aborts; /* LIST_END validates a list only if no abort happened during its walk */\n",
     "static uint32_t aborts; /* LIST_END validates a list only if no abort happened during its walk */\n"
     "/* TRIAL, written by review/system/checks/status_filter_trial.py into a temporary copy. Not PR 556's code. */\n"
     "static uint32_t trial_bad_polls, trial_bad_since_ms;\n"
     "static bool trial_head_bad(const xy2_t *c, uint32_t now_ms) {\n"
     "    if (head_ok(c)) {\n"
     "        trial_bad_polls = 0;\n"
     "        return false;\n"
     "    }\n"
     "    if (trial_bad_polls++ == 0) trial_bad_since_ms = now_ms;\n"
     "    return TRIAL_RULE;\n"
     "}\n"),
    ("    if (!c->armed && !c->run_list) return;\n    if (!c->in.safety_ok) {",
     "    if (!c->armed && !c->run_list) {\n        trial_bad_polls = 0;\n        return;\n    }\n"
     "    if (!c->in.safety_ok) {"),
    ("    } else if (!head_ok(c)) {\n        xy2_abort(c, XY2_F_HEAD_STATUS);",
     "    } else if (trial_head_bad(c, now_ms)) {\n        xy2_abort(c, XY2_F_HEAD_STATUS);"),
]


def child(src, k):
    rule = RULES[k][1]
    work = pathlib.Path(tempfile.mkdtemp(prefix="statfilter_")) / "control"
    shutil.copytree(src / "ftctl", work / "ftctl")
    shutil.copytree(src / "xy2-100" / "firmware", work / "xy2-100" / "firmware",
                    ignore=shutil.ignore_patterns("build"))
    if rule is not None:
        p = work / "xy2-100" / "firmware" / "core" / "xy2_core.c"
        t = p.read_text()
        for old, new in PATCH:
            if t.count(old) != 1:
                sys.exit(f"the firmware's xy2_poll() is not as this trial expects: {old[:60]!r}")
            t = t.replace(old, new.replace("TRIAL_RULE", rule))
        p.write_text(t)
    sys.path.insert(0, str(work))
    sys.path.insert(0, str(work / "xy2-100" / "firmware" / "test"))
    import xy2core
    from ftctl.config import Config
    from ftctl.hw import xy2
    from ftctl.scanprog import synthetic

    prog = synthetic(80)

    def name(code):
        return xy2.FAULT_NAMES.get(code, code) or "none"

    class Dev(xy2core.CoreDevice):
        """The C core with time counted in whole milliseconds by tick(): no frames run by the clock or by STATUS."""

        def __init__(self):
            super().__init__(clock=lambda: 0.0, ticks_per_status=0)
            self.ms = 0
            self.bad_polls_by_tick = 0

        def now_ms(self):
            return self.ms

    def tick(dev, n=1):
        """n milliseconds: 100 frames of core 1, then core 0's poll, as the firmware's tick()."""
        for _ in range(n):
            dev.run(100)
            dev.ms = dev.ms + 1
            dev.L.xy2_poll(dev.c, dev.ms, C.byref(dev.inp))

    def make():
        dev = Dev()
        cfg = Config()
        card = xy2.Xy2Scan(cfg, prog.timing(), link=dev, heartbeat_hz=0, reply_timeout_s=0.02)
        card.open()
        tick(dev, 50)                                          # the park move ends
        return dev, card, cfg

    def start(dev, card, cfg, layer=0):
        card.load_layer(prog.layer(layer), cfg.laser)
        card.start()
        assert dev.run_list, "the list did not start"

    def gate_frames(dev):
        fr = dev.list_frames()
        return int((fr["gate"] > 0).sum()), int(len(fr))

    def to_the_end(dev, card, each=None, limit=60000):
        """Ticks until no list runs; a STATUS request every 100 ms, as the host's check-in sends."""
        n = 0
        while dev.run_list and n < limit:
            if each:
                each(n)
            tick(dev)
            n += 1
            if n % 100 == 0 and each is None:
                card.status()
        return n

    def outcome(dev, card, on0, n0, extra=None):
        on1, n1 = gate_frames(dev)
        try:
            rep = card.layer_report()
        except Exception as e:                                 # noqa: BLE001
            rep = {"end": f"no report: {e}"}
        st = card.status()
        d = dict(fault=name(st["fault"]), armed_after=bool(st["flags"] & xy2.FL_ARMED),
                 list_end=rep.get("end"), frames_run=rep.get("frames"), frames_planned=rep.get("planned"),
                 frames_after=n1 - n0, gate_on_frames_after=on1 - on0,
                 status_frames_counted=st.get("head_frames"), status_frames_failed=st.get("head_bad_frames"))
        d.update(extra or {})
        return d

    def bad_ticks(k, flip):
        dev, card, cfg = make()
        good = dev.head_raw
        start(dev, card, cfg)
        tick(dev, 20)
        on0, n0 = gate_frames(dev)
        dev.head_raw = good ^ flip
        tick(dev, k)
        dev.head_raw = good
        right_after = name(dev.fault)
        to_the_end(dev, card)
        return outcome(dev, card, on0, n0, dict(bad_ticks_running=k, fault_right_after=right_after))

    def head_dies():
        dev, card, cfg = make()
        start(dev, card, cfg)
        tick(dev, 20)
        on0, n0 = gate_frames(dev)
        dev.head_raw = 0xFFFFF                                 # right after a poll: the longest wait for the next
        ms = to_the_end(dev, card, each=lambda n: None)
        return outcome(dev, card, on0, n0, dict(ms_until_the_list_stopped=ms))

    def three_packets_in_one_ms(flip):
        dev, card, cfg = make()
        good = dev.head_raw
        start(dev, card, cfg)
        tick(dev, 20)
        on0, n0 = gate_frames(dev)
        dev.head_raw = good ^ flip
        for _ in range(3):
            card.status()                                      # each packet polls; no tick between them
        dev.head_raw = good
        right_after = name(dev.fault)
        to_the_end(dev, card)
        return outcome(dev, card, on0, n0, dict(fault_right_after=right_after))

    def every_other_tick(flip):
        dev, card, cfg = make()
        good = dev.head_raw
        start(dev, card, cfg)
        tick(dev, 20)
        on0, n0 = gate_frames(dev)
        seen = [0]

        def each(n):
            bad = n % 2 == 0
            dev.head_raw = good ^ flip if bad else good
            seen[0] += bad
            if n % 100 == 99:                                  # a good-frame tick: the host's check-in
                card.status()

        ms = to_the_end(dev, card, each=each)
        dev.head_raw = good
        return outcome(dev, card, on0, n0, dict(ticks=ms, ticks_with_a_bad_frame=seen[0]))

    def in_the_pause(flip):
        dev, card, cfg = make()
        good = dev.head_raw
        start(dev, card, cfg)
        to_the_end(dev, card)
        armed_before = bool(card.status()["flags"] & xy2.FL_ARMED)
        tick(dev, 50)
        card.status()
        dev.head_raw = good ^ flip
        tick(dev, 1)
        dev.head_raw = good
        st = card.status()
        try:
            card.load_layer(prog.layer(1), cfg.laser)
            card.start()
            nxt = "accepted"
        except (xy2.Nak, xy2.Xy2Error) as e:
            nxt = "refused: " + str(e)
        return dict(armed_before=armed_before, fault_after_the_bad_tick=name(st["fault"]),
                    armed_after=bool(st["flags"] & xy2.FL_ARMED), next_list=nxt)

    def at_arm(flip):
        dev, card, cfg = make()
        good = dev.head_raw
        card.load_layer(prog.layer(0), cfg.laser)
        dev.head_raw = good ^ flip
        try:
            card.start()
            first = "accepted"
        except (xy2.Nak, xy2.Xy2Error) as e:
            first = "refused: " + str(e)
        dev.head_raw = good
        tick(dev, 1)
        try:
            card.start()
            second = "accepted"
        except (xy2.Nak, xy2.Xy2Error) as e:
            second = "refused: " + str(e)
        return dict(arm_with_the_frame_bad=first, asked_again_with_the_frame_good=second,
                    fault=name(card.status()["fault"]))

    shift = getattr(xy2, "STATUS_SHIFT", 1)
    flip = 1 << (shift + 3)
    res = {
        "the frame wrong at 1, 2 and 3 ticks running, 20 ms into a list": [bad_ticks(k, flip) for k in (1, 2, 3)],
        "the head dies and stays dead, 20 ms into a list": head_dies(),
        "the frame wrong while three packets arrive inside one millisecond": three_packets_in_one_ms(flip),
        "the frame wrong at every other tick for the whole list": every_other_tick(flip),
        "the frame wrong at one tick in the pause between two lists, armed": in_the_pause(flip),
        "the frame wrong at the moment ARM is asked for": at_arm(flip),
    }
    print(json.dumps(res))


def main():
    src = pathlib.Path(sys.argv[1]).resolve()
    if "--variant" in sys.argv:
        return child(src, int(sys.argv[sys.argv.index("--variant") + 1]))
    out = {}
    for k, (label, _) in enumerate(RULES):
        r = subprocess.run([sys.executable, __file__, str(src), "--variant", str(k)], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit(f"{label}: failed\n{r.stdout[-2000:]}\n{r.stderr[-4000:]}")
        out[label] = json.loads(r.stdout.strip().splitlines()[-1])

    def row(v):
        t = v["the frame wrong at 1, 2 and 3 ticks running, 20 ms into a list"]
        d = v["the head dies and stays dead, 20 ms into a list"]
        return {
            "one bad tick": t[0]["fault"], "two running": t[1]["fault"], "three running": t[2]["fault"],
            "head dies: gate-on frames after": d["gate_on_frames_after"],
            "head dies: ms until the list stopped": d["ms_until_the_list_stopped"],
            "three packets inside one ms": v["the frame wrong while three packets arrive inside one millisecond"]["fault"],
            "every other tick bad, whole list": v["the frame wrong at every other tick for the whole list"]["fault"],
            "every other tick bad: status frames the firmware counted as failed (None before firmware 2.0.4)":
                v["the frame wrong at every other tick for the whole list"]["status_frames_failed"],
            "one bad tick in the pause: next list": v["the frame wrong at one tick in the pause between two lists, armed"]["next_list"],
            "ARM with the frame bad": v["the frame wrong at the moment ARM is asked for"]["arm_with_the_frame_bad"],
        }

    out["summary"] = {label: row(v) for label, v in out.items()}
    text = json.dumps(out, indent=1, ensure_ascii=False)
    print(text)
    if len(sys.argv) > 2 and not sys.argv[2].startswith("--"):
        pathlib.Path(sys.argv[2]).write_text(text + "\n")


if __name__ == "__main__":
    main()
