"""The spread check on a layer picked up after a hold (PR 689, the final check of Dec 31).

A layer whose list was cut is spread again at the same height. What was melted before the cut lies about 25 um under
the blade (a 30 um layer at 55 % packing), less than a grain of the 20-63 um powder, so the blade leaves it bare, and
the layer camera sees smooth metal there. The spread check took that for a short dose: one more stroke, then
SPREAD_CHECK, a second hold, the same again, and the third fault on the layer ended the build. The simulation hid it:
its camera handed over a clean frame for every spread. Its frame now shows what the cut lists melted, and the check
leaves that part out."""
import numpy as np
import pytest

from ftctl import spread
from ftctl.config import Config
from ftctl.scanprog import synthetic


def cfg_cam():
    cfg = Config()
    cfg.hold.enabled = True
    assert cfg.camera and cfg.spread.enabled
    return cfg


def lid_mid_scan(r, k=2, after_s=0.4):
    def lid(w):
        w.lid_closed = False
        w.at(w.clock.now() + 60.0, lambda w2: setattr(w2, "lid_closed", True))
        w.at(w.clock.now() + 90.0, lambda w2: r.sup.request_resume())
    r.w.auto_resume_s = 200.0
    r.w.resume_hooks.append(lambda: r.sup.request_resume())
    r.w.on_layer(k, lambda w: w.at(w.clock.now() + after_s, lid))


def spreads(r, k):
    return [(e["code"], e["data"] if "data" in e else e) for e in r.log.events
            if e["kind"] == "spread" and e["text"].startswith(f"layer {k}:")]


def test_the_simulated_camera_shows_what_a_cut_list_melted_as_bare(rig):
    r = rig(cfg_cam(), prog=synthetic(30))
    lid_mid_scan(r)
    shots = []
    orig = r.m.camera.capture

    def capture(tag, layer):
        shot = orig(tag, layer)
        if tag == "powder":
            shots.append((layer, shot["image"]))
        return shot

    r.m.camera.capture = capture
    s = r.run(4, finish=False)
    assert s["result"] == "complete", s["fault"]
    frames = [img for k, img in shots if k == 2]
    assert len(frames) == 2
    area, sc = r.cfg.scan_field.area, r.cfg.spread
    first, again = (spread.check(f, sc, area) for f in frames)
    assert first["ok"] and first["bare_mm2"] == 0.0
    assert not again["ok"] and again["fails"] == ["bare"] and again["bare_mm2"] > 10.0   # as the camera will see it


def test_a_layer_picked_up_mid_scan_passes_its_spread_check_and_finishes(rig):
    r = rig(cfg_cam(), prog=synthetic(30))
    lid_mid_scan(r)
    s = r.run(5, finish=False)
    assert s["result"] == "complete" and s["layers_done"] == 5, s["fault"]
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN"]
    assert [c for c, _ in spreads(r, 2)] == ["OK", "OK"]
    rows = [x for x in r.log.layers if x["layer"] == 2]
    assert rows[-1]["complete"] == 1.0 and rows[-1].get("respreads", 0.0) == 0.0
    assert rows[-1]["n_vectors"] < rows[0]["n_vectors"]          # picked up, not marked whole


def test_without_the_mask_the_same_hold_ends_the_build(rig):
    """What the program did before: checked to fail the way the note above says."""
    r = rig(cfg_cam(), prog=synthetic(30))
    r.sup._melted_mask = lambda k, image: None
    lid_mid_scan(r)
    s = r.run(5, finish=False)
    assert s["result"] == "fault" and s["fault"]["code"] == "SPREAD_CHECK"
    assert [h["code"] for h in s["holds"]] == ["INTERLOCK_OPEN", "SPREAD_CHECK"]
    assert [c for c, _ in spreads(r, 2)][1:] == ["BARE"] * 4


def test_a_real_bare_patch_on_a_picked_up_layer_is_still_caught(rig):
    """The mask covers what was melted and 0.5 mm around it, no more: a short dose elsewhere on the bed still holds."""
    r = rig(cfg_cam(), prog=synthetic(30))
    lid_mid_scan(r)

    def after_hold(w):
        w.spread_defect = ("bare", 2)                 # the re-spread and its one retry both come up short

    r.w.on_layer(2, lambda w: w.at(w.clock.now() + 30.0, after_hold))
    s = r.run(5, finish=False)
    codes = [c for c, _ in spreads(r, 2)]
    assert codes[0] == "OK" and "BARE" in codes[1:3], codes


def test_segs_mask_covers_the_vectors_and_their_margin_only():
    area = ("circle", 40.0)
    sc = Config().spread
    shape = spread.frame_shape(area, sc.px_mm)
    segs = np.array([[-5.0, 0.0, 5.0, 0.0], [0.0, -3.0, 0.0, 3.0]])
    m = spread.segs_mask(shape, sc.px_mm, area, segs, margin_mm=0.5)
    h, w = shape
    r0, c0 = (h - 1) / 2.0, (w - 1) / 2.0

    def at(x, y):
        return bool(m[int(round(r0 - y / sc.px_mm)), int(round(c0 + x / sc.px_mm))])

    assert at(0, 0) and at(4.9, 0) and at(-4.9, 0.4) and at(0, 2.9) and at(0.4, -2.9)
    assert not at(6.0, 0) and not at(3.0, 1.0) and not at(1.0, 2.0) and not at(0, 4.0)
    # about a 10 x 1 mm strip and a 6 x 1 mm strip, less their 1 mm2 crossing, plus the square ends
    assert 15.0 < m.sum() * sc.px_mm ** 2 < 21.0
    assert not spread.segs_mask(shape, sc.px_mm, area, np.zeros((0, 4))).any()


def test_a_frame_whose_bed_is_all_melted_passes():
    area = ("circle", 40.0)
    sc = Config().spread
    img = spread.synthetic_frame(area, sc, seed=1)
    out = spread.check(img, sc, area, skip=np.ones(img.shape, bool))
    assert out["ok"] and out["skipped_mm2"] > 1000.0
    with pytest.raises(ValueError):
        spread.check(np.zeros((5, 5)), sc, area)                 # a frame that doesn't fit the bed still raises
