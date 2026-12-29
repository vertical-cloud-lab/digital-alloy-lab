"""A full simulated build, power-up to shutdown, on the joined rig (rig.py). Writes out/<name>.json.

    python run_build.py <program.npz> <name> [--layers N] [--timers nom|fast|slow] [--jp2] [--flash new|written]
                        [--control <control folder>] [--bed d40|...] [--latency-ms 1.0] [--accepted]

--accepted runs every layer of the coupon program that the controller's rules accept, at its own height (the
refused layers are skipped), so the build covers the program's whole height.
"""
import argparse
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rig  # noqa: E402


def summarize(r, s):
    b = r.board
    out = dict(result=s.get("result"), fault=s.get("fault"), layers_requested=s.get("layers_requested"),
               layers_done=s.get("layers_done"), states=s.get("states"), times_s=s.get("times_s"),
               warnings=s.get("warnings"), sim=s.get("sim"), sim_time_s=round(r.clock.now(), 3),
               prompts=r.prompts, presses=[round(t, 3) for t in r.presses], board=b.measures(),
               board_events=[(round(t, 4), k, a) for t, k, a in b.log if k != "input"][:400],
               board_events_lost=b.lost, packets=r.port.packets if r.port else 0,
               beat=r.beat.stats() if r.beat else None, pico=dict(boots=r.pico.boots, falling_edges=r.pico.falls),
               timers=b.timers, driver_retries=r.scan.retried if r.scan else None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("program")
    ap.add_argument("name")
    ap.add_argument("--layers", type=int, default=0)
    ap.add_argument("--timers", default="nom")
    ap.add_argument("--jp2", action="store_true")
    ap.add_argument("--flash", default="written")
    ap.add_argument("--control", default=None)
    ap.add_argument("--bed", default=None)
    ap.add_argument("--latency-ms", type=float, default=1.0)
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--accepted", action="store_true")
    ap.add_argument("--now-set", action="store_true", help="FT-1 as bought (PR 510's Config.now_set())")
    a = ap.parse_args()
    if a.now_set:
        import os
        os.environ["AUDIT_NOW_SET"] = "1"
    rig.use_control(a.control)
    from ftctl.config import Config
    prog = rig.load_program(a.program)
    cfg = Config().for_state("FT-1", a.bed) if a.bed else Config()
    n = prog.n_layers if not a.layers else min(a.layers, prog.n_layers)
    wall = time.time()
    r = rig.Rig(prog, f"/tmp/rigout/{a.name}", cfg=cfg, timers=a.timers, jp2=a.jp2, flash=a.flash,
                latency_s=a.latency_ms / 1000.0)
    layers = range(n)
    if a.accepted:
        import faults
        layers = faults.passing_layers(a.control, 10 ** 6)
    s = r.run(layers)
    out = summarize(r, s)
    if a.accepted:
        out["layers_run"] = dict(count=len(layers), first=layers[0], last=layers[-1])
        out["end"] = dict(piston_mm=round(r.piston_mm(), 3), argon_used_L=round(r.w.argon_used_L, 1),
                          lists_started=r.lists_started, o2_max_while_scanning_ppm=round(r.o2_max_scanning, 1),
                          recoater_moved_with_part_proud=r.proud[:5])
    out.update(program=pathlib.Path(a.program).name, control=str(rig.CONTROL), wall_s=round(time.time() - wall, 1),
               args=dict(layers=n, timers=a.timers, jp2=a.jp2, flash=a.flash, bed=a.bed, latency_ms=a.latency_ms))
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(a.out) / f"{a.name}.json").write_text(json.dumps(out, indent=1, default=str) + "\n")
    print(json.dumps({k: out.get(k) for k in ("result", "fault", "layers_done", "layers_run", "end", "sim_time_s", "wall_s",
                                              "board", "prompts")},
                     indent=1, default=str)[:2500])


if __name__ == "__main__":
    main()
