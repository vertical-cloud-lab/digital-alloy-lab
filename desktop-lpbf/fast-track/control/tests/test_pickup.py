"""A layer whose list a hold cut short is picked up where its melting stopped (Sterling's Dec 31 request on PR 683,
part 3: "After a hold, check that the layer picks up without a gap and without melting anything twice").

Before, a held layer was redone from its spread and marked whole, so everything its list had melted before the cut
was melted a second time. Now the supervisor asks the scan card where the beam stopped (Xy2Scan.cut_point: the
controller's report of the frames it sent, the beam a timelag behind the commands), spreads the layer again at the
same height, and marks only the rest (scanprog.remainder). The checks here run the coupons (PR 682) on the XY2-100
driver and the controller's fake, and add up what each of a layer's lists melted (tests/drawn.py coverage): every
vector from end to end, once.
"""
from __future__ import annotations

import dataclasses
import json
import pathlib
import sys
import tempfile

import numpy as np
import pytest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import drawn  # noqa: E402
import xy2rig  # noqa: E402
from ftctl.config import Config  # noqa: E402
from ftctl.scanprog import (FLOOR_MM, layer_digest, layer_time, load_npz, locate, remainder,  # noqa: E402
                            synthetic, whole_cut)

COUPONS = HERE.parents[1] / "process" / "out" / "build_first_coupons_15mm.npz"
TOL_MM = 0.001


@pytest.fixture(scope="module")
def coupons():
    return load_npz(COUPONS)


def lengths(layer):
    return np.hypot(*(layer.segs[:, 2:] - layer.segs[:, :2]).T)


# ---------------------------------------------------------------------------------------------- the pieces, alone
def test_the_remainder_starts_at_the_cut_and_keeps_every_vector_after_it(coupons):
    layer = coupons.layer(1)
    n = len(layer)
    m = n // 2
    L = lengths(layer)[m]
    f = 0.25
    rest, dropped = remainder(layer, m, f)
    assert dropped == 0.0
    assert len(rest) == n - m
    assert list(rest.src) == list(range(m, n)) and rest.f0 == f
    start = layer.segs[m, :2] + f * (layer.segs[m, 2:] - layer.segs[m, :2])
    assert np.allclose(rest.segs[0, :2], start) and np.allclose(rest.segs[0, 2:], layer.segs[m, 2:])
    assert np.array_equal(rest.segs[1:], layer.segs[m + 1:])
    assert np.array_equal(rest.power_W, layer.power_W[m:]) and np.array_equal(rest.speed_mm_s, layer.speed_mm_s[m:])
    assert np.isclose(lengths(rest)[0], (1 - f) * L)
    whole, nothing = remainder(layer, 0, 0.0)
    assert len(whole) == n and nothing == 0.0
    done, _ = remainder(layer, n, 0.0)
    assert len(done) == 0


def test_a_piece_under_the_controllers_floor_is_left_to_the_melt_pool(coupons):
    layer = coupons.layer(1)
    L = lengths(layer)
    m = int(np.argmax(L > 1.0))
    f = 1.0 - 0.5 * FLOOR_MM / L[m]                 # 30 um of vector m left: under the 60 um floor
    rest, dropped = remainder(layer, m, f)
    assert np.isclose(dropped, 0.5 * FLOOR_MM)
    assert rest.src[0] == m + 1 and rest.f0 == 0.0
    assert np.array_equal(rest.segs, layer.segs[m + 1:])


def test_a_second_cut_is_told_as_a_cut_of_the_whole_layer(coupons):
    layer = coupons.layer(1)
    n = len(layer)
    rest, _ = remainder(layer, 10, 0.5)
    assert whole_cut(layer, 10, 0.5) == (10, 0.5)
    assert whole_cut(rest, 0, 0.5) == (10, 0.75)     # half of what was left of vector 10
    assert whole_cut(rest, 3, 0.2) == (13, 0.2)
    assert whole_cut(rest, len(rest), 0.0) == (n, 0.0)
    again, _ = remainder(layer, *whole_cut(rest, 0, 0.5))
    assert np.allclose(again.segs[0, :2], layer.segs[10, :2] + 0.75 * (layer.segs[10, 2:] - layer.segs[10, :2]))


def test_the_simulated_cards_cut_point_follows_the_list_times_rules():
    prog = synthetic(n_layers=2)
    layer, tm = prog.layer(0), prog.timing()
    t_list = layer_time(layer, tm)["t_list"]
    assert locate(layer, tm, 0.0) == (0, 0.0)
    assert locate(layer, tm, t_list + 1.0) == (len(layer), 0.0)
    ms = [locate(layer, tm, t)[0] for t in np.linspace(0, t_list, 50)]
    assert ms == sorted(ms) and 0 < ms[25] < len(layer)


def test_the_digest_tells_a_changed_layer(coupons):
    layer = coupons.layer(1)
    hot = dataclasses.replace(layer, power_W=layer.power_W * 1.01)
    assert layer_digest(layer) == layer_digest(coupons.layer(1)) != layer_digest(hot)


# ---------------------------------------------------------------------------------------------- holds, on the XY2-100
def rig(prog, cfg=None):
    cfg = cfg or Config()
    cfg.hold.enabled = True
    r = xy2rig.XyRig(prog, pathlib.Path(tempfile.mkdtemp(prefix="pickup_")), cfg=cfg)
    r.w.auto_resume_s = 200.0
    return r


def lid(rig_, for_s=60.0):
    rig_.w.lid_closed = False
    rig_.w.at(rig_.clock.now() + for_s, lambda w: setattr(w, "lid_closed", True))


class Lists:
    """The layer each list the controller ran was made from (a remainder carries its place in the whole layer)."""

    def __init__(self, r):
        self.r, self.made = r, []
        scan = r.scan
        load = scan.load_layer

        def recording(layer, laser_cfg=None):
            lt = load(layer, laser_cfg)
            self.made.append((bytes(scan.last_records), layer))
            return lt
        scan.load_layer = recording

    def of(self, k):
        """[(executed entry, layer)] for every list of layer k the controller ran."""
        made = {blob: layer for blob, layer in self.made}
        out = []
        for e in self.r.dev.executed:
            layer = made.get(bytes(e["blob"]))
            if layer is not None and layer.index == k:
                out.append((e, layer))
        return out


def held_build(prog, layers, hooks, cfg=None, patch=None):
    r = rig(prog, cfg)
    for k, dt, fn in hooks:
        r.in_layer(k, dt, fn)
    sup = r.supervisor()
    r.w.resume_hooks[:] = [sup.request_resume]
    lists = Lists(r)
    if patch:
        patch(r, sup)
    r.summary = sup.run(list(layers), finish=False)
    return r, sup, lists


def melted(r, lists, k, whole):
    cov = {}
    for e, layer in lists.of(k):
        for v, iv in drawn.coverage(r.scan, layer, e).items():
            cov.setdefault(v, []).extend(iv)
    return drawn.gaps_and_overlaps(cov, lengths(whole), tol_mm=TOL_MM, floor_mm=FLOOR_MM)


@pytest.mark.parametrize("t_cut", [0.45, 1.3])
def test_a_held_layer_picks_up_where_its_list_was_cut(coupons, t_cut):
    r, sup, lists = held_build(coupons, [0, 1, 2], [(1, t_cut, lid)])
    assert r.summary["result"] == "complete", r.summary.get("fault")
    cut = r.events("hold", "CUT")
    pick = r.events("hold", "PICKUP")
    assert len(cut) == 1 and len(pick) == 1 and not r.events("warning", "PICKUP")
    whole = coupons.layer(1)
    runs = lists.of(1)
    assert len(runs) == 2                             # the cut list, and the rest of the layer
    first, rest = runs
    assert first[0]["end"] != "END" and rest[0]["end"] == "END"
    assert rest[1].src is not None and len(rest[1]) < len(whole)
    assert rest[1].src[-1] == len(whole) - 1
    g = melted(r, lists, 1, whole)
    assert not g["gaps"], g["gaps"][:5]
    assert not g["overlaps"], g["overlaps"][:5]
    d = drawn.compare(r.scan, rest[1], rest[0], keepout_mm=30.0)
    assert not d["problems"], d["problems"][:5]
    for k in (0, 2):                                  # the layers either side, whole and once
        g = melted(r, lists, k, coupons.layer(k))
        assert not g["gaps"] and not g["overlaps"] and not g["small_gaps"]
    rows = [x for x in r.log.layers if x["layer"] == 1] if hasattr(r.log, "layers") else []
    if rows:
        assert rows[-1]["complete"] == 1.0


def test_a_layer_cut_twice_is_still_melted_once_from_end_to_end(coupons):
    def second(rig_):
        lid(rig_)
        rig_.in_layer(1, 0.3, lambda g: lid(g))       # and again, 0.3 s into the rest of the layer
    r, sup, lists = held_build(coupons, [0, 1, 2], [(1, 0.9, second)])
    assert r.summary["result"] == "complete", r.summary.get("fault")
    assert len(r.events("hold", "CUT")) == 2 and len(r.events("hold", "PICKUP")) == 2
    assert len(lists.of(1)) == 3
    g = melted(r, lists, 1, coupons.layer(1))
    assert not g["gaps"], g["gaps"][:5]
    assert not g["overlaps"], g["overlaps"][:5]


def test_the_state_file_carries_where_the_cut_layer_picks_up(coupons):
    seen = {}

    def peek(rig_):
        lid(rig_)
        # while the build is held, read the state file the take-up would read
        rig_.w.at(rig_.clock.now() + 100.0, lambda w: seen.update(json.loads(rig_.sup.state_path.read_text())))
    r, sup, lists = held_build(coupons, [0, 1, 2], [(1, 1.3, peek)])
    assert r.summary["result"] == "complete"
    p = seen.get("pickup")
    assert p and p["n"] == len(coupons.layer(1)) and p["digest"] == layer_digest(coupons.layer(1))
    assert seen["remaining"][0] == 1 if "remaining" in seen else True


def test_a_take_up_picks_the_layer_up_from_the_state_file(coupons):
    whole = coupons.layer(1)
    n = len(whole)
    m = n // 2
    r = rig(coupons)
    sup = r.supervisor()
    lists = Lists(r)
    r.summary = sup.run([1, 2], finish=False, resume_layer=1,
                        pickup=dict(m=m, f=0.5, n=n, digest=layer_digest(whole)))
    assert r.summary["result"] == "complete", r.summary.get("fault")
    (e, layer), = lists.of(1)
    assert layer.src[0] == m and layer.f0 == 0.5 and len(layer) == n - m
    cov = drawn.coverage(r.scan, layer, e)
    assert min(cov) == m and max(cov) == n - 1
    assert cov[m] and abs(min(a for a, _ in cov[m]) - 0.5) * lengths(whole)[m] <= TOL_MM
    assert r.events("hold", "PICKUP")


def test_a_layer_cut_after_its_last_mark_is_complete_without_a_spread(coupons):
    whole = coupons.layer(1)
    n = len(whole)
    r = rig(coupons)
    sup = r.supervisor()
    lists = Lists(r)
    r.summary = sup.run([1, 2], finish=False, resume_layer=1,
                        pickup=dict(m=n, f=0.0, n=n, digest=layer_digest(whole)))
    assert r.summary["result"] == "complete", r.summary.get("fault")
    assert not lists.of(1) and len(lists.of(2)) == 1
    assert any("marked every vector" in e["text"] for e in r.events("hold", "PICKUP"))


def test_a_layer_changed_while_held_is_marked_whole_and_the_log_says_so(coupons):
    def patch(r, sup):
        release = sup.release
        calls = []

        def changed(k, layer):
            layer, extras = release(k, layer)
            calls.append(k)
            if k == 1 and calls.count(1) == 2:          # a change accepted during the hold
                layer = dataclasses.replace(layer, power_W=layer.power_W * 0.98)
            return layer, extras
        sup.release = changed
    r, sup, lists = held_build(coupons, [0, 1, 2], [(1, 1.3, lid)], patch=patch)
    assert r.summary["result"] == "complete"
    w = r.events("warning", "PICKUP")
    assert len(w) == 1 and "marked whole" in w[0]["text"] and "melted twice" in w[0]["text"]
    assert not r.events("hold", "PICKUP")
    assert [len(layer) for _, layer in lists.of(1)][-1] == len(coupons.layer(1))


def test_a_card_that_cant_tell_where_it_stopped_marks_the_layer_whole_and_says_so(coupons):
    def patch(r, sup):
        r.scan.cut_point = lambda: None
    r, sup, lists = held_build(coupons, [0, 1, 2], [(1, 1.3, lid)], patch=patch)
    assert r.summary["result"] == "complete"
    w = r.events("warning", "PICKUP")
    assert len(w) == 1 and "isn't known" in w[0]["text"]
    assert not r.events("hold", "CUT") and not r.events("hold", "PICKUP")
    assert [len(layer) for _, layer in lists.of(1)][-1] == len(coupons.layer(1))
    g = melted(r, lists, 1, coupons.layer(1))
    assert not g["gaps"] and g["overlaps"]           # nothing missed, but the start of the layer melted twice
