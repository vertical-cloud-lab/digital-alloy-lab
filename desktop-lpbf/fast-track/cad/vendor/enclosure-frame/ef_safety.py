"""Omron D4NS-2CF safety door switch and its D4DS-K1 operation key, drawn from Omron's datasheet (grade B; #350).

Source: Omron datasheet CSM_D4NS_D4NS-SK_DS_E_9_9 (2024.11),
https://www.fa.omron.co.jp/data_pdf/cat/d4ns_d4ns-sk_ds_e_9_9_csm1235.pdf, read 2026-12-10 (fetch_vendor.py; sha256
a15b1e58...). Omron's STEP files need a login, and Omron's terms for its CAD data forbid disclosing it, so this is our
drawing of the datasheet's dimensions (+-0.4 unless noted):

  switch   31 W x 96 H x 30 deep (head 30.2 x 30.6, the top 32 mm); datum: the line through the lower lobes of the two
           mounting holes, 41 under the top and 55 over the bottom. Two figure-8 holes, R2.15, lower lobes 20 apart on
           the datum, upper lobes 22 apart 2.5 above it (M4). Front key slot 15.3 x 4.4, 33.5 above the datum; top key
           slot 8 in from the mounting face; one of them capped. G1/2 conduit ("-2") in the bottom, 14.2 off the
           mounting face. Direct opening: 10 mm of key travel; insertion 15 N, extraction 30 N.
  key      D4DS-K1: a 2 mm plate, 45.5 x 30: base 17.5 x 30 with two 4.3 mm slots (M4 at 15 pitch), blade 28 x 13.
           Inserted, the key's base stands 0.5-3 mm off the head (a separate stop must hold the door there); insertion
           radius at least 200 mm.

Local frame: the mounting face on y = 0 (the switch toward +y), x across, z up, the datum on z = 0.
"""
from __future__ import annotations

import cadquery as cq

V = cq.Vector
SW = dict(w=31.0, top=41.0, bot=55.0, depth=30.0, head=(30.2, 30.6, 32.0), slot_front=(15.3, 4.4, 33.5),
          slot_top=(15.3, 4.4, 8.0), holes=((-10.0, 0.0), (10.0, 0.0), (-11.0, 2.5), (11.0, 2.5)), hole_r=2.15,
          conduit=(14.2, 21.0, 9.0))
KEY = dict(L=45.5, w=30.0, t=2.0, base=17.5, blade=(28.0, 13.0), slot_w=4.3, slot_c=7.0, slot_pitch=15.0,
           slot_from_root=13.0, gap=1.75)


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def d4ns(slot="top"):
    """The switch: body, head with the key slot open on slot ('top' or 'front'), mounting holes, conduit hub."""
    w, top, bot, d = SW["w"], SW["top"], SW["bot"], SW["depth"]
    hw, hd, hh = SW["head"]
    body = _box(-w / 2, w / 2, 0, d, -bot, top - hh)
    body = cq.Workplane("XY").add(body).edges("|Y").fillet(1.5).val()
    head = cq.Workplane("XY").add(_box(-hw / 2, hw / 2, 0, hd, top - hh, top)).edges("|Y").fillet(2.0).val()
    sw = body.fuse(head)
    sl, st, zf = SW["slot_front"]
    if slot == "front":
        sw = sw.cut(_box(-sl / 2, sl / 2, hd - 18.0, hd + 1, zf - st / 2, zf + st / 2))
    else:
        yt = SW["slot_top"][2]
        sw = sw.cut(_box(-sl / 2, sl / 2, yt - st / 2, yt + st / 2, top - 20.0, top + 1))
    for (hx, hz) in SW["holes"]:
        sw = sw.cut(cq.Solid.makeCylinder(SW["hole_r"], d + 2, V(hx, -1, hz), V(0, 1, 0)))
    yc, dd, hl = SW["conduit"]
    sw = sw.fuse(cq.Solid.makeCylinder(dd / 2, hl, V(0, yc, -bot), V(0, 0, -1)))
    return sw


def d4ds_k1():
    """The key, local: in the x-z plane (2 mm along y, centred on y = 0), its blade's tip at z = 0 pointing -z (it
    enters a slot moving -z), the base on top."""
    L, w, t, base = KEY["L"], KEY["w"], KEY["t"], KEY["base"]
    bl, bw = KEY["blade"]
    k = _box(-w / 2, w / 2, -t / 2, t / 2, bl, L).fuse(_box(-bw / 2, bw / 2, -t / 2, t / 2, 0, bl + 0.01))
    zc = bl + KEY["slot_from_root"]
    for sx in (-1, 1):
        x0 = sx * KEY["slot_pitch"] / 2
        k = k.cut(cq.Workplane("XZ", origin=(0, t, 0)).center(x0, zc).slot2D(KEY["slot_c"] + KEY["slot_w"], KEY["slot_w"])
                  .extrude(2 * t).val())
    return k


def switch_and_key(slot="top"):
    """The switch and its key inserted (closed guard), in the switch's frame. The key's blade enters the top slot
    moving -z (slot 'top') or the front slot moving -y (slot 'front'); its base stands KEY['gap'] off the head."""
    sw = d4ns(slot)
    k = d4ds_k1()
    top, hd = SW["top"], SW["head"][1]
    ins = KEY["blade"][0] - KEY["gap"]                          # how far the blade is in
    if slot == "top":
        key = k.translate(V(0, SW["slot_top"][2], top - ins))
    else:
        key = k.rotate(V(0, 0, 0), V(1, 0, 0), -90).translate(V(0, hd - ins, SW["slot_front"][2]))
    return sw, key


def key_bracket(drop, reach, w=30.0, t=3.0):
    """Our own key bracket (an aluminium L): a leg the key is screwed to, its key face on y = -KEY t/2 and running
    'drop' up from z = 0, and a foot at its top running 'reach' toward -y, to be screwed to the guard. Local frame as
    the switch's (the key in its top slot)."""
    yk = -KEY["t"] / 2
    leg = _box(-w / 2, w / 2, yk - t, yk, 0, drop)
    foot = _box(-w / 2, w / 2, yk - reach, yk, drop - t, drop)
    return leg.fuse(foot)
