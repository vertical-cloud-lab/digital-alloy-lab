#!/usr/bin/env python3
"""Fail a board when a part that must be close to another is not.

    python3 placement_check.py BOARD.kicad_pcb RULES.json [--md report.md] [--json report.json] [--fail-on must,should]
                               [--unrouted] [--fill-zones] [--baseline old.json [--ratchet 2] [--ratchet-level should]]

DRC checks spacing and connection; a circuit simulation checks the netlist. Neither knows that a capacitor on the
right net is on the wrong side of the board. This check reads where the parts are and how the copper runs between
them, and compares that with a short rules file.

It needs KiCad's Python module (pcbnew, KiCad 7 or later) and nothing else. It works on any board; everything that is
specific to one board is in its rules file.

Exit code: 0 = nothing failed at the levels in --fail-on; 1 = something failed; 2 = a rule could not be evaluated
(a part or pad named in the rules is not on the board), which also counts as a failure.

BASELINE (a ratchet for the next revision). Levels say how much each miss matters as it stands, so a miss rated
"later" never fails the gate, however far the part moves in a later revision. With --baseline (a --json report of an
earlier board, made the same way: routed against routed, --unrouted against --unrouted), a check at a level the gate
doesn't fail on is raised to --ratchet-level (default should) when it fails and is more than --ratchet times (default
2) worse, measured over limit, than in the baseline, or when it is a new miss over --ratchet times its limit. A rule
that was measured on the baseline board and is skipped now because a part it names is no longer fitted is raised too
(a regulator dropped from the BOM, say). Its text says so. Rules that pass, and info rules, are never raised.

RULES FILE (JSON)

    {
      "ground_nets": ["GND", "GND_H"],            optional; default: names like GND, AGND, PGND, VSS, 0V, CHASSIS
      "planes": ["In1.Cu"],                       optional; layers that carry return planes (default: > 40 % poured)
      "generic": { ... },                         rules that need no knowledge of the circuit, see GENERIC below
      "coverage": {"prefixes": ["C", "R", "D", "L"], "level": "should"},
                                                  optional; every fitted part with these prefixes must be named in
                                                  the "for" list of at least one rule, so a new part can't arrive
                                                  without someone saying what it is for
      "rules": [ {rule}, ... ]
    }

A pad is written "U1.5" (pad number), "C4@+5V" (the part's pad or pads on that net) or "C4" (any pad of the part).

Every rule has "id", "type", and may have "level" (must | should | later | info; default should), "for" (the parts
whose placement this rule judges, for the coverage check and the per-part table), "why" and "source". A rule with
level "info" is measured and listed but never fails.

    near      "a", "b": pads. Limits: "max_gap_mm" (pad edge to pad edge, straight line) and "max_path_mm"
              (length of the copper between them; both pads must be on one net).
    decouple  "pin": a supply pin, "return": its ground pin (optional), "cap": one capacitor or a list (the best one
              counts; omit it to accept any fitted capacitor between the two nets, optionally of at least
              "min_uF"). Limits: "max_gap_mm" and
              "max_path_mm" from the pin to the capacitor's pad on the pin's net, and "max_loop_mm" = that path +
              the capacitor's length + the copper from its other pad back to the return pin.
    inline    "part": a pad of a protection or termination part, "from": the pad the disturbance comes in at (a
              connector pin), "to": the pad being protected. Limits: "max_from_mm" (copper from "from" to the part)
              and "max_stub_mm" (how far the part hangs off the copper that joins "from" and "to").
    path      "from", "to": pads on one net. Limits: "max_length_mm", "max_r_mohm", "max_l_nh", "min_width_mm",
              "max_vias".
    vias      "pad": a pad; "min": the least number of vias of its net inside it (thermal pads).
    vias_near "pad": a pad; "min": the least number of vias of its net inside it or within "within_mm" (default 1)
              of its edge. For "two vias at each end of a bypass capacitor" and "a via right at the TVS ground pin".
    clear_under "part": a part with two pad rows (an isolator, an optocoupler), or "between": two of its pads.
              Measures the widest band between the rows that is free of copper (tracks, vias, pours, foreign
              pads) on every layer, or on "layers", along the whole length of the part: "min_band_mm". Also lists
              what lies under the package; "max" limits how many such pieces are allowed. "margin_mm" (default 0.2)
              keeps the pads' own escape copper out of it.
    apart     "a", "b": a net or a list of nets each. Measures how long a's tracks run within "gap_mm" (default
              0.6) of b's, on the same layer or on layers with no plane between them, and the closest approach on
              one layer. Limits: "max_parallel_mm", "min_gap_mm". For "keep the feedback trace away from the switch
              node" and "keep the output away from the inputs".
    pair      "p", "n": each a [from, to] pair of pads. Limits: "max_mismatch_mm", "max_vias", "max_length_mm".
near also takes "max_vias": the most layer changes allowed along the copper between the two pads.

GENERIC (each is off unless present; an empty object {} takes the defaults shown)

    "capacitor_serves_something": {"max_gap_mm": 20, "bulk_uF": 47, "bulk_gap_mm": 40, "level": "must"}
        Every fitted capacitor from a supply net to ground must have, within reach, a pad of a fitted part that uses
        or makes that supply (an IC, module, regulator, inductor, transistor or connector; not another capacitor, a
        resistor, an LED or a test point). A capacitor placed beside a part that is not fitted fails here. Bulk
        capacitors (bulk_uF and up) get the longer reach. A capacitor within "placed_for_mm" (2) of an unfitted IC
        whose nearest fitted user is more than three times as far, and at least "placed_for_min_mm" (5) away, also
        fails, at "placed_for_level" (default: the rule's level): it was placed for the unfitted IC, so it is either
        meant to be left off with it, or misplaced.
    "inductor_has_capacitor": {"max_gap_mm": 6, "max_path_mm": 15, "level": "must"}
        For every fitted inductor of a switching converter (one pad on a switch node: a net with an IC, transistor
        or diode on it and no capacitor to ground): the other pad's net must have a capacitor to ground within
        reach of that pad. A converter's output capacitor far from its inductor fails. Ferrite beads are left out
        (by value: BLM..., "600R@100MHz", "ferrite"); "only_switching": false also checks filter chokes.
    "supply_pin_decoupling": {"max_gap_mm": 5, "max_path_mm": 12, "level": "should", "prefixes": ["U", "IC"]}
        Every fitted IC must have, for each supply net it is on, a fitted capacitor to ground within reach of one of
        its pads on that net. With pin types in the board (boards updated from a schematic), every power-input pad is
        checked on its own. ESD clamp arrays (value or footprint matching "protection_regex", with no output pin),
        transistors with U references and an IC's own VSS return pins are left out. The path limit catches a
        capacitor that is near but joined by a long detour. Without pin
        types, a supply net is one named like a supply (+5V, VCC, VDD_IO ...), or with two or more capacitors to
        ground, or with 0.5 uF or more to ground; an RC-filtered signal is left alone. A pin that an explicit
        decouple rule names as its "pin" is judged by that rule instead (its limits, its level) and listed here
        as info.
    "crystal": {"max_gap_mm": 10, "max_path_mm": 20, "level": "should", "prefixes": ["Y", "X"]}
        Each crystal pin must reach an IC pad and, if its net has a capacitor to ground, that capacitor within reach.
        A part with reference X counts only if its value or footprint says crystal, MHz or kHz.
    "protection_at_connector": {"value_regex": "...", "max_path_mm": 20, "level": "should", "connector_prefixes": [...]}
        Each fitted diode whose value matches (TVS and ESD parts) must be within that much copper of a connector pin
        on the net it protects, or, if farther, still nearer the connector than every IC pin on that net. A clamp on
        a supply rail is listed, not judged, unless "rails": "judge".

A rules file may also set "unfitted_value_regex" (for example "^NA[(/]"): parts whose value matches count as not
fitted, for libraries that mark unfitted parts in the value rather than with KiCad's DNP flag.

Tested on boards it was not written for: see ../oss/README.md.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kicad_board import Board, Stackup, poly_gap, pt_in_poly, pt_poly_gap, pt_seg  # noqa: E402

LEVELS = ("must", "should", "later", "info")
GROUND_RE = re.compile(r"^/?(.*/)?([A-Z]{0,3}GND[A-Z0-9_\-.]*|VSS\w*|0V([_\-.]\w*)?|EARTH\w*|CHASSIS\w*|SHIELD\w*|PE)$", re.I)
FERRITE_RE = re.compile(r"(?i)BLM|MPZ|MMZ|BK\d{4}|HZ\d{4}|ferrite|bead|ohm|Ω|\d+R(@|$)|@\s*\d+\s*MHz|^FB")
XTAL_RE = re.compile(r"(?i)xtal|crystal|cryst|\d\s*[MK]Hz|resonator|HC-?49|TCXO")
TVS_RE = r"(?i)(TVS|ESD|SM712|SMAJ|SMBJ|SMCJ|P6KE|PESD|USBLC|TPD\d|SP05|PRTR|NUP|CDSOT|SRV05|RCLAMP|D_TVS)"


class RuleError(Exception):
    pass


def cap_farads(value):
    """'22uF', '100n', '4.7 uF 25V', '1nF C0G', '2u2' -> farads, or None."""
    v = value.replace("µ", "u").replace("μ", "u")
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*([pnum])F?(\d*)", v, re.I)
    if not m:
        m = re.match(r"^\s*(\d+)([pnu])(\d+)", v, re.I)      # 2u2
        if not m:
            return None
    num = float(m.group(1) + ("." + m.group(3) if m.group(3) and "." not in m.group(1) and not re.search(r"\dF", v[:m.end()]) and m.group(3) else ""))
    return num * {"p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3}[m.group(2).lower()]


class Checker:
    def __init__(self, board, rules, unrouted=False):
        self.b, self.rules, self.unrouted = board, rules, unrouted
        self.results = []
        gl = rules.get("ground_nets")
        allnets = board.nets()
        self.netpads = allnets
        self.grounds = set(gl) if gl else {n for n in allnets if GROUND_RE.match(n)}
        self._class = {}
        rx = rules.get("unfitted_value_regex")          # e.g. "^NA[(/]": parts whose value says not fitted
        if rx:
            for part in board.parts.values():
                if re.search(rx, part.value):
                    part.dnp = True
                    for q in part.pads:
                        q.dnp = True

    # ------------------------------------------------------------------ helpers
    def pads(self, spec):
        """'U1.5', 'C4@+5V' or 'C4' -> (part, [pads])."""
        if "@" in spec:
            ref, net = spec.split("@", 1)
            part = self._part(ref)
            ps = [q for q in part.pads if q.net == net]
            if not ps:
                raise RuleError(f"{ref} has no pad on net {net}")
        elif "." in spec and spec.split(".", 1)[0] in self.b.parts:
            ref, num = spec.split(".", 1)
            part = self._part(ref)
            ps = [q for q in part.pads if q.num == num]
            if not ps:
                raise RuleError(f"{ref} has no pad {num}")
        else:
            part = self._part(spec)
            ps = [q for q in part.pads if q.net]
        return part, ps

    def _part(self, ref):
        if ref not in self.b.parts:
            raise RuleError(f"no part {ref} on the board")
        return self.b.parts[ref]

    @staticmethod
    def gap(pa, pb):
        best = (float("inf"), None, None)
        for a in pa:
            for b in pb:
                g = poly_gap(a.poly, b.poly)
                if g < best[0]:
                    best = (g, a, b)
        return best

    def path(self, pa, pb):
        """Shortest copper path between any pad of pa and any pad of pb on a common net (None if there is none)."""
        best = None
        seen = set()
        if self.unrouted:
            # a placement that is not routed yet: the copper will be at least the straight line; allow a quarter more
            same = [(a, b) for a in pa for b in pb if a.net == b.net and a.net]
            if not same:
                return None
            g, a, b = min(((poly_gap(a.poly, b.poly), a, b) for a, b in same), key=lambda t: t[0])
            return dict(length_mm=1.25 * g, r_mohm=None, l_nH=None, min_width_mm=None, vias=0, plane_mm=0.0, layers=[],
                        nodes=[], a=a.name, b=b.name, estimated=True)
        for a in pa:
            for b in pb:
                if a.net != b.net or not a.net:
                    continue
                k = (a.net, a.ref, a.num, b.ref, b.num)
                if k in seen:
                    continue
                seen.add(k)
                p = self.b.net(a.net).path((a.ref, a.num), (b.ref, b.num))
                if p and (best is None or p["length_mm"] < best["length_mm"]):
                    best = p
                    best["a"], best["b"] = a.name, b.name
        return best

    def is_cap(self, part):
        return part.prefix in ("C", "CP") and len({q.num for q in part.pads}) == 2

    def rail_caps(self, net, any_return=False):
        """Fitted two-pad capacitors from `net` to a ground net: [(part, pad on net, pad on ground)]. With
        any_return, capacitors to any other net count too (a charge pump's or a bootstrap's capacitor)."""
        out = []
        for q in self.netpads.get(net, ()):
            part = self.b.parts[q.ref]
            if part.dnp or not self.is_cap(part):
                continue
            other = [o for o in part.pads if o.num != q.num]
            if other and (other[0].net in self.grounds or (any_return and other[0].net and other[0].net != net)):
                out.append((part, q, other[0]))
        return out

    def is_switch_node(self, net):
        """A converter's switch node: an inductor and an IC, transistor or diode on it, and no capacitor to ground."""
        if not net or net in self.grounds or self.rail_caps(net):
            return False
        pre = {self.b.parts[q.ref].prefix for q in self.netpads.get(net, ()) if not self.b.parts[q.ref].dnp}
        return "L" in pre and bool(pre & {"U", "IC", "Q", "D", "T"}) and len(self.netpads.get(net, ())) <= 12

    RAIL_NAME = re.compile(r"(?i)^/?(.*/)?([+-]?\d+V\d*|V(CC|DD|EE|SS|BUS|SYS|BAT|IN|OUT|REF|IO|A|D|M)\w*|[AD]?VDD\w*|\d+V\d+\w*|.*_(VCC|VDD|PWR))")

    # an enable or reset input: an RC on it is a delay, not a supply's capacitor
    CONTROL_PIN = re.compile(r"(?i)^[~!/]?\{?(N_?|X)?(EN|ENABLE|CE|RST|RESET|MR|CHIP_?PU|SHDN|RUN|PWR_?ON|POR)\}?$")

    def is_rail(self, net):
        """A supply net, told from a filtered signal: named like a supply, or carrying two or more capacitors to
        ground, or at least 0.5 uF to ground."""
        if net not in self._class:
            caps = self.rail_caps(net)
            total = sum(cap_farads(c.value) or 0.0 for (c, _, _) in caps)
            pins = [q for q in self.netpads.get(net, ()) if q.pinfunc and q.pintype not in ("", "passive", "unspecified")]
            control = bool(pins) and all(self.CONTROL_PIN.match(t) for q in pins for t in q.pinfunc.split("/"))
            self._class[net] = bool(caps) and (bool(self.RAIL_NAME.match(net)) or
                                               (not control and (len(caps) >= 2 or total >= 0.5e-6)))
        return self._class[net]

    def add(self, rid, typ, level, status, meas, text, for_=(), why="", source=""):
        ratio = max([(m[2] / max(m[1], 1e-9) if m[3:] == ("min",) else m[1] / m[2])
                     for m in meas if m[2] and m[1] is not None and m[1] != float("inf")] +
                    [99.0 for m in meas if m[1] is None or m[1] == float("inf")] + [0.0])
        self.results.append(dict(id=rid, type=typ, level=level, status=status,
                                 measures=[dict(what=m[0], value=None if m[1] is None or m[1] == float("inf") else round(m[1], 2),
                                                limit=m[2]) for m in meas],
                                 ratio=round(ratio, 2), text=text, parts=list(for_), why=why, source=source))

    @staticmethod
    def judge(meas):
        """meas: [(name, value, limit, kind)] with kind 'max' or 'min'. -> (ok, measures as (name, value, limit))."""
        ok = True
        out = []
        for name, value, limit, kind in meas:
            if limit is None:
                out.append((name, value, None))
                continue
            if value is None or value == float("inf"):
                ok = False
                out.append((name, None, limit))
            elif kind == "max":
                ok = ok and value <= limit + 1e-9
                out.append((name, value, limit))
            else:
                ok = ok and value >= limit - 1e-9
                out.append((name, value, limit, "min"))                   # add() turns this into limit / value
        return ok, out

    # ------------------------------------------------------------------ explicit rules
    def run_rule(self, r):
        typ, level = r["type"], r.get("level", "should")
        if level not in LEVELS:
            raise RuleError(f"unknown level {level}")
        f = getattr(self, "rule_" + typ, None)
        if f is None:
            raise RuleError(f"unknown rule type {typ}")
        status, meas, text = f(r)
        if status in ("PASS", "FAIL") and level == "info":
            status = "INFO"
        self.add(r["id"], typ, level, status, meas, text, r.get("for", ()), r.get("why", ""), r.get("source", ""))

    def _dnp(self, *parts):
        d = [p.ref for p in parts if p.dnp]
        return ("SKIP", [], "not fitted: " + ", ".join(d)) if d else None

    def rule_near(self, r):
        pa, a = self.pads(r["a"])
        pb, b = self.pads(r["b"])
        skip = self._dnp(pa, pb)
        if skip and not r.get("check_unfitted"):
            return skip
        g, qa, qb = self.gap(a, b)
        meas = [("gap mm", g, r.get("max_gap_mm"), "max")]
        text = f"{qa.name} to {qb.name}: {g:.1f} mm apart"
        if "max_path_mm" in r or r.get("report_path"):
            p = self.path(a, b)
            meas.append(("copper mm", p["length_mm"] if p else None, r.get("max_path_mm"), "max"))
            text += f", {p['length_mm']:.1f} mm of copper" if p else ", no copper path on one net"
            if p and "max_vias" in r and not self.unrouted:
                meas.append(("layer changes", float(p["vias"]), r["max_vias"], "max"))
                text += f", {p['vias']} layer changes"
        ok, m = self.judge(meas)
        return ("PASS" if ok else "FAIL"), m, text

    def rule_decouple(self, r):
        pp, pin = self.pads(r["pin"])
        skip = self._dnp(pp)
        if skip:
            return skip
        net = pin[0].net
        ret = self.pads(r["return"])[1] if r.get("return") else None
        gnd = ret[0].net if ret else None
        caps = r.get("cap")
        if caps is None or r.get("any_cap"):
            cands = [(c, q, o) for (c, q, o) in self.rail_caps(net) if gnd is None or o.net == gnd]
            if r.get("min_uF"):
                cands = [t for t in cands if (cap_farads(t[0].value) or 0.0) >= r["min_uF"] * 1e-6 * 0.999]
        else:
            cands = []
            for ref in ([caps] if isinstance(caps, str) else caps):
                c = self._part(ref)
                if c.dnp:
                    continue
                q = [x for x in c.pads if x.net == net]
                if not q:
                    raise RuleError(f"{ref} has no pad on {net}, the net of {r['pin']}")
                o = [x for x in c.pads if x.num != q[0].num]
                cands.append((c, q[0], o[0]))
        if not cands:
            return "FAIL", [("gap mm", None, r.get("max_gap_mm", 1.0))], f"no fitted capacitor on {net} for {r['pin']}"
        best = None
        for (c, q, o) in cands:
            g = self.gap(pin, [q])[0]
            p = self.path(pin, [q])
            pl = p["length_mm"] if p else float("inf")
            loop = None
            if ret is not None:
                pr = self.path([o], ret)
                loop = (pl + math.hypot(q.x - o.x, q.y - o.y) + pr["length_mm"]) if pr and p else float("inf")
            # the capacitor that comes closest to meeting every limit is the one that counts
            key = max(g / r.get("max_gap_mm", 1e9), pl / r.get("max_path_mm", 1e9), (loop or 0.0) / r.get("max_loop_mm", 1e9), 0.0)
            if "max_gap_mm" not in r and "max_path_mm" not in r and "max_loop_mm" not in r:
                key = g
            if best is None or (key, g) < best[0]:
                best = ((key, g), c, g, pl, loop)
        _, c, g, pl, loop = best
        meas = [("gap mm", g, r.get("max_gap_mm"), "max"), ("copper mm", pl, r.get("max_path_mm"), "max")]
        text = f"{c.ref} ({c.value}) to {r['pin']}: {g:.1f} mm apart, " + (f"{pl:.1f} mm of copper" if pl != float("inf") else "no copper path")
        if loop is not None:
            meas.append(("loop mm", loop, r.get("max_loop_mm"), "max"))
            text += f", loop {loop:.1f} mm" if loop != float("inf") else ", loop not closed"
        ok, m = self.judge(meas)
        return ("PASS" if ok else "FAIL"), m, text

    def rule_inline(self, r):
        pp, part = self.pads(r["part"])
        pf, frm = self.pads(r["from"])
        pt, to = self.pads(r["to"])
        skip = self._dnp(pp, pf, pt)
        if skip:
            return skip
        d1, d2, d3 = self.path(frm, part), self.path(part, to), self.path(frm, to)
        if not (d1 and d2 and d3):
            return "FAIL", [("copper mm", None, r.get("max_from_mm", 1.0))], f"{r['part']}, {r['from']} and {r['to']} are not on one net's copper"
        stub = max(0.0, (d1["length_mm"] + d2["length_mm"] - d3["length_mm"]) / 2)
        meas = [("from mm", d1["length_mm"], r.get("max_from_mm"), "max"), ("stub mm", stub, r.get("max_stub_mm"), "max")]
        ok, m = self.judge(meas)
        text = (f"{r['part']}: {d1['length_mm']:.1f} mm of copper from {r['from']}, on a {stub:.1f} mm stub off the "
                f"{d3['length_mm']:.1f} mm run to {r['to']}")
        return ("PASS" if ok else "FAIL"), m, text

    def rule_path(self, r):
        pf, frm = self.pads(r["from"])
        pt, to = self.pads(r["to"])
        skip = self._dnp(pf, pt)
        if skip:
            return skip
        if self.unrouted:
            return "SKIP", [], "needs routed copper"
        p = self.path(frm, to)
        if not p:
            return "FAIL", [("copper mm", None, r.get("max_length_mm", 1.0))], f"no copper path from {r['from']} to {r['to']}"
        meas = [("copper mm", p["length_mm"], r.get("max_length_mm"), "max"), ("mohm", p["r_mohm"], r.get("max_r_mohm"), "max"),
                ("nH", p["l_nH"], r.get("max_l_nh"), "max"), ("vias", float(p["vias"]), r.get("max_vias"), "max")]
        if p["min_width_mm"] is not None:
            meas.append(("width mm", p["min_width_mm"], r.get("min_width_mm"), "min"))
        ok, m = self.judge(meas)
        w = f", narrowest {p['min_width_mm']:.2f} mm" if p["min_width_mm"] is not None else ""
        text = (f"{r['from']} to {r['to']}: {p['length_mm']:.1f} mm of copper, {p['r_mohm']:.0f} mohm, {p['l_nH']:.1f} nH, "
                f"{p['vias']} layer changes{w}")
        return ("PASS" if ok else "FAIL"), m, text

    def rule_vias(self, r):
        pp, pad = self.pads(r["pad"])
        n = 0
        for q in pad:
            for v in self.b.vias:
                if v["net"] == q.net and q.bbox[0] <= v["x"] <= q.bbox[2] and q.bbox[1] <= v["y"] <= q.bbox[3]:
                    n += 1
        smd = [q for q in pad if q.drill == 0]
        own = [q for q in pad if q.drill > 0 and any(s.bbox[0] <= q.x <= s.bbox[2] and s.bbox[1] <= q.y <= s.bbox[3] for s in smd)]
        n += len(own)
        ok, m = self.judge([("vias", float(n), r.get("min"), "min")])
        return ("PASS" if ok else "FAIL"), m, (f"{r['pad']}: {n} vias in the pad"
                                              + (f" ({len(own)} of them the footprint's own, drill {min(q.drill for q in own):.2f} mm)" if own else ""))

    def rule_vias_near(self, r):
        pp, pad = self.pads(r["pad"])
        skip = self._dnp(pp)
        if skip:
            return skip
        if self.unrouted:
            return "SKIP", [], "needs routed copper"
        within = r.get("within_mm", 1.0)
        n = 0
        for q in pad:
            for v in self.b.vias:
                if v["net"] == q.net and abs(v["x"] - q.x) < 10 and abs(v["y"] - q.y) < 10 \
                        and pt_poly_gap((v["x"], v["y"]), q.poly) - v["dia"] / 2 <= within:
                    n += 1
        ok, m = self.judge([("vias", float(n), r.get("min"), "min")])
        return ("PASS" if ok else "FAIL"), m, f"{r['pad']}: {n} vias of {pad[0].net} within {within:g} mm of the pad"

    def _gap_region(self, r):
        """The strip between a part's two pad rows (or between two named pads), as a rectangle."""
        part = self._part(r["part"])
        m = r.get("margin_mm", 0.2)
        if r.get("between"):
            a, b = self.pads(r["between"][0])[1][0], self.pads(r["between"][1])[1][0]
            cb = part.bbox
            if abs(a.x - b.x) >= abs(a.y - b.y):
                lo, hi = (a, b) if a.x < b.x else (b, a)
                return (lo.bbox[2] + m, cb[1], hi.bbox[0] - m, cb[3])
            lo, hi = (a, b) if a.y < b.y else (b, a)
            return (cb[0], lo.bbox[3] + m, cb[2], hi.bbox[1] - m)
        pads = [q for q in part.pads if q.num]
        xs = sorted({round(q.x, 1) for q in pads})
        ys = sorted({round(q.y, 1) for q in pads})
        x0, y0 = min(q.bbox[0] for q in pads), min(q.bbox[1] for q in pads)
        x1, y1 = max(q.bbox[2] for q in pads), max(q.bbox[3] for q in pads)
        if len(xs) == 2:
            left = max(q.bbox[2] for q in pads if round(q.x, 1) == xs[0])
            right = min(q.bbox[0] for q in pads if round(q.x, 1) == xs[1])
            return (left + m, y0, right - m, y1)
        if len(ys) == 2:
            top = max(q.bbox[3] for q in pads if round(q.y, 1) == ys[0])
            bot = min(q.bbox[1] for q in pads if round(q.y, 1) == ys[1])
            return (x0, top + m, x1, bot - m)
        raise RuleError(f"{part.ref}: pads are not in two rows; name two pads with \"between\"")

    def rule_clear_under(self, r):
        part = self._part(r["part"])
        x0, y0, x1, y1 = self._gap_region(r)
        if x1 <= x0 or y1 <= y0:
            raise RuleError(f"{part.ref}: no gap between its pad rows")
        rect = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        layers = r.get("layers") or self.b.layers
        hits = {}
        tr = [t for t in self.b.tracks if t["layer"] in layers and poly_gap(rect, [t["a"], t["b"]]) <= t["w"] / 2]
        for t in tr:
            hits.setdefault((t["net"], t["layer"], "track"), 0)
        vs = [v for v in self.b.vias if x0 - v["dia"] / 2 <= v["x"] <= x1 + v["dia"] / 2 and y0 - v["dia"] / 2 <= v["y"] <= y1 + v["dia"] / 2]
        for v in vs:
            hits.setdefault((v["net"], "all", "via"), 0)
        zs = [z for z in self.b.zones if z["layer"] in layers and not (z["bbox"][0] > x1 or z["bbox"][2] < x0 or z["bbox"][1] > y1 or z["bbox"][3] < y0)]
        ps = [q for o in self.b.parts.values() if o.ref != part.ref for q in o.pads
              if q.bbox[0] < x1 and q.bbox[2] > x0 and q.bbox[1] < y1 and q.bbox[3] > y0 and poly_gap(rect, q.poly) == 0.0]
        for q in ps:
            hits.setdefault((q.net or q.name, "pad", q.ref), 0)

        def copper(pt):
            for z in zs:
                if pt_in_poly(pt, z["outer"]) and not any(pt_in_poly(pt, h) for h in z["holes"]):
                    hits.setdefault((z["net"], z["layer"], "pour"), 0)
                    return True
            return any(pt_seg(pt, t["a"], t["b"]) <= t["w"] / 2 for t in tr) or \
                any(math.hypot(pt[0] - v["x"], pt[1] - v["y"]) <= v["dia"] / 2 for v in vs) or \
                any(pt_in_poly(pt, q.poly) for q in ps)
        # the widest band, across the gap, that is free of copper along the whole length of the part
        across_x = (x1 - x0) < (y1 - y0) if r.get("between") is None else None
        pads = [q for q in part.pads if q.num]
        if r.get("between"):
            qa, qb = self.pads(r["between"][0])[1][0], self.pads(r["between"][1])[1][0]
            across_x = abs(qa.x - qb.x) >= abs(qa.y - qb.y)
        else:
            across_x = len({round(q.x, 1) for q in pads}) == 2
        ds, dl = 0.1, 0.25
        n_across = max(1, int(((x1 - x0) if across_x else (y1 - y0)) / ds))
        n_along = max(2, int(((y1 - y0) if across_x else (x1 - x0)) / dl) + 1)
        best = run = 0
        for i in range(n_across + 1):
            c = (x0 if across_x else y0) + i * ds
            free = True
            for j in range(n_along):
                a_ = (y0 if across_x else x0) + ((y1 - y0) if across_x else (x1 - x0)) * j / (n_along - 1)
                if copper((c, a_) if across_x else (a_, c)):
                    free = False
                    break
            run = run + 1 if free else 0
            best = max(best, run)
        band = max(0.0, (best - 1) * ds) if best else 0.0
        meas = [("clear band mm", band, r.get("min_band_mm"), "min")]
        if "max" in r:
            meas.append(("copper items", float(len(hits)), r["max"], "max"))
        ok, m = self.judge(meas)
        what = "; ".join(f"{k[2]} of {k[0] or 'no net'} on {k[1]}" for k in sorted(hits) if k[2] != "pour")
        pours = sorted({f"{k[0]} on {k[1]}" for k in hits if k[2] == "pour"})
        text = (f"{part.ref}: between its pad rows ({(x1 - x0) if across_x else (y1 - y0):.1f} mm) the copper-free band is {band:.1f} mm wide"
                + (f"; under the package: {what}" if what else "") + (f"; pours: {', '.join(pours)}" if pours else ""))
        return ("PASS" if ok else "FAIL"), m, text

    def rule_apart(self, r):
        if self.unrouted:
            return "SKIP", [], "needs routed copper"
        A = [r["a"]] if isinstance(r["a"], str) else r["a"]
        B = [r["b"]] if isinstance(r["b"], str) else r["b"]
        reach = r.get("gap_mm", 0.6)
        planes = set(self.b.stackup.planes)
        order = self.b.layers

        def coupled(la, lb):
            if la == lb:
                return True
            if not r.get("through_layers", True):
                return False
            i, j = sorted((order.index(la), order.index(lb)))
            return not any(order[k] in planes for k in range(i, j + 1) if order[k] not in (la, lb)) and \
                la not in planes and lb not in planes
        ta = [t for t in self.b.tracks if t["net"] in A]
        tb = [t for t in self.b.tracks if t["net"] in B]
        for z in self.b.zones:                  # b's pours: their outline edges, as tracks of no width
            if z["net"] in B:
                ring = z["outer"]
                tb += [dict(net=z["net"], layer=z["layer"], a=ring[i], b=ring[(i + 1) % len(ring)], w=0.0,
                            len=math.hypot(ring[(i + 1) % len(ring)][0] - ring[i][0], ring[(i + 1) % len(ring)][1] - ring[i][1]))
                       for i in range(len(ring))]
        if not ta or not tb:
            return "PASS", [], f"{'/'.join(A)} or {'/'.join(B)} has no track or pour"
        step, par, same_min, where = 0.2, 0.0, float("inf"), None
        for t in ta:
            n = max(1, int(t["len"] / step))
            for k in range(n + 1):
                f = k / n
                pt = (t["a"][0] + f * (t["b"][0] - t["a"][0]), t["a"][1] + f * (t["b"][1] - t["a"][1]))
                best = float("inf")
                for u in tb:
                    if not coupled(t["layer"], u["layer"]):
                        continue
                    d = pt_seg(pt, u["a"], u["b"])
                    d = max(0.0, d - (t["w"] + u["w"]) / 2) if u["layer"] == t["layer"] else d
                    if u["layer"] == t["layer"] and d < same_min:
                        same_min, where = d, (round(pt[0], 1), round(pt[1], 1), t["layer"])
                    best = min(best, d)
                if best <= reach:
                    par += t["len"] / (n + 1)
        meas = [("side by side mm", par, r.get("max_parallel_mm"), "max")]
        if same_min != float("inf"):
            meas.append(("gap mm", same_min, r.get("min_gap_mm"), "min"))
        ok, m = self.judge(meas)
        text = (f"{'/'.join(A)} runs {par:.1f} mm within {reach:g} mm of {'/'.join(B)}"
                + (f"; closest on one layer {same_min:.2f} mm at {where}" if where else "; never on the same layer"))
        return ("PASS" if ok else "FAIL"), m, text

    def rule_pair(self, r):
        if self.unrouted:
            return "SKIP", [], "needs routed copper"
        out = []
        for key in ("p", "n"):
            pa, a = self.pads(r[key][0])
            pb, b = self.pads(r[key][1])
            skip = self._dnp(pa, pb)
            if skip:
                return skip
            pth = self.path(a, b)
            if not pth:
                return "FAIL", [("copper mm", None, r.get("max_length_mm", 1.0))], f"no copper path from {r[key][0]} to {r[key][1]}"
            out.append(pth)
        lp, ln = out[0]["length_mm"], out[1]["length_mm"]
        meas = [("mismatch mm", abs(lp - ln), r.get("max_mismatch_mm"), "max"),
                ("layer changes", float(max(out[0]["vias"], out[1]["vias"])), r.get("max_vias"), "max"),
                ("copper mm", max(lp, ln), r.get("max_length_mm"), "max")]
        ok, m = self.judge(meas)
        return ("PASS" if ok else "FAIL"), m, (f"{r['p'][0]} to {r['p'][1]}: {lp:.1f} mm, {out[0]['vias']} layer changes; "
                                              f"{r['n'][0]} to {r['n'][1]}: {ln:.1f} mm, {out[1]['vias']} layer changes")

    # ------------------------------------------------------------------ generic rules
    def users_of(self, net, exclude=()):
        """Pads on `net` of fitted parts that use or make the supply: not capacitors, resistors, LEDs, test points."""
        out = []
        for q in self.netpads.get(net, ()):
            part = self.b.parts[q.ref]
            if part.dnp or part.ref in exclude or part.prefix in ("C", "CP", "R", "RN", "TP", "LED", "H", "MH", "FID", "JP", "SW"):
                continue
            if part.prefix == "D" and re.search(r"(?i)LED", part.value + part.fpid):
                continue
            out.append(q)
        return out

    def generic_capacitor_serves_something(self, o):
        lim0, level = o.get("max_gap_mm", 20.0), o.get("level", "must")
        bulk, bulk_lim = o.get("bulk_uF", 47.0) * 1e-6, o.get("bulk_gap_mm", 40.0)
        for part in self.b.parts.values():
            if part.dnp or not self.is_cap(part) or self.skip_generic(part.ref, o):
                continue
            lim = bulk_lim if (cap_farads(part.value) or 0.0) >= bulk else lim0
            nets = [q.net for q in part.pads]
            rails = [n for n in nets if n and n not in self.grounds]
            if len(rails) != 1 or not any(n in self.grounds for n in nets):
                continue
            net = rails[0]
            if o.get("rails_only", True) and not self.is_rail(net):
                continue                        # a filter or timing capacitor: its place is a matter for a named rule
            mine = [q for q in part.pads if q.net == net]
            users = self.users_of(net)
            unfit = [q for q in self.netpads.get(net, ()) if self.b.parts[q.ref].dnp and not self.is_cap(self.b.parts[q.ref])]
            if not users:
                if not unfit:
                    continue                    # a net of passives only (a filter node): nothing to serve
                g, _, qb = self.gap(mine, unfit)
                self.add(f"auto:serves:{part.ref}", "capacitor_serves_something", level, "FAIL", [("gap mm", None, lim)],
                         f"{part.ref} ({part.value}) on {net}: every part on this net is unfitted (nearest: {qb.name}, {g:.1f} mm)",
                         [part.ref])
                continue
            g, _, qb = self.gap(mine, users)
            text = f"{part.ref} ({part.value}) on {net}: nearest fitted user is {qb.name} at {g:.1f} mm"
            unfit_ic = [q for q in unfit if self.b.parts[q.ref].prefix in o.get("placed_for_prefixes", ["U", "IC"])]
            if unfit_ic and g <= lim:           # placed for an IC that is not fitted, with another user merely in reach
                gu, _, qu = self.gap(mine, unfit_ic)            # (farther than lim, the plain check below fails it)
                near_lim = max(3.0 * gu, o.get("placed_for_min_mm", 5.0))
                if gu <= o.get("placed_for_mm", 2.0) and g > near_lim:
                    self.add(f"auto:serves:{part.ref}", "capacitor_serves_something", o.get("placed_for_level", level),
                             "FAIL", [("mm to the nearest fitted user", g, round(near_lim, 2))],
                             f"{part.ref} ({part.value}) on {net}: placed {gu:.1f} mm from {qu.name}, which is not fitted; "
                             f"the nearest fitted user is {qb.name} at {g:.1f} mm", [part.ref])
                    continue
            if g > lim and unfit:
                gu, _, qu = self.gap(mine, unfit)
                if gu < g:
                    text += f"; it sits {gu:.1f} mm from {qu.name}, which is not fitted"
            ok, m = self.judge([("gap mm", g, lim, "max")])
            self.add(f"auto:serves:{part.ref}", "capacitor_serves_something", level, "PASS" if ok else "FAIL", m, text, [part.ref])

    def generic_inductor_has_capacitor(self, o):
        lim, plim, level = o.get("max_gap_mm", 6.0), o.get("max_path_mm", 15.0), o.get("level", "must")
        for part in self.b.parts.values():
            if part.dnp or part.prefix not in o.get("prefixes", ["L"]) or len({q.num for q in part.pads}) != 2:
                continue
            if self.skip_generic(part.ref, o) or FERRITE_RE.search(part.value) or FERRITE_RE.search(part.fpid.split(":")[-1]):
                continue
            if o.get("only_switching", True) and not any(self.is_switch_node(q.net) for q in part.pads):
                continue                        # a filter choke: a named rule can say where its capacitors go
            for q in part.pads:
                net = q.net
                if not net or net in self.grounds:
                    continue
                caps = self.rail_caps(net)
                if not caps:
                    continue                    # a switch node or a signal: no capacitor belongs here
                best = None
                for (c, cq, _) in caps:
                    g = poly_gap(q.poly, cq.poly)
                    if best is None or g < best[0]:
                        best = (g, c, cq)
                g, c, cq = best
                p = self.path([q], [cq])
                pl = p["length_mm"] if p else None
                ok, m = self.judge([("gap mm", g, lim, "max"), ("copper mm", pl, plim, "max")])
                self.add(f"auto:inductor:{part.ref}:{net}", "inductor_has_capacitor", level, "PASS" if ok else "FAIL", m,
                         f"{part.ref}.{q.num} ({part.value}) on {net}: nearest capacitor to ground is {c.ref} ({c.value}) at "
                         f"{g:.1f} mm" + (f", {pl:.1f} mm of copper" if pl is not None else ", no copper path"), [part.ref, c.ref])

    def explicit_decouple_pins(self):
        """(ref, pad number) -> id of the explicit decouple rule that names that pad as its "pin"."""
        out = {}
        for r in self.rules.get("rules", []):
            if r.get("type") != "decouple" or "pin" not in r:
                continue
            try:
                part, ps = self.pads(r["pin"])
            except (RuleError, KeyError):
                continue
            for q in ps:
                out.setdefault((part.ref, q.num), r.get("id", "?"))
        return out

    def generic_supply_pin_decoupling(self, o):
        lim, plim, level = o.get("max_gap_mm", 5.0), o.get("max_path_mm", 12.0), o.get("level", "should")
        prefixes = o.get("prefixes", ["U", "IC"])
        min_pads = o.get("min_pads", 3)
        explicit = self.explicit_decouple_pins()
        for part in self.b.parts.values():
            if part.dnp or part.prefix not in prefixes or len(part.pads) < min_pads or self.skip_generic(part.ref, o):
                continue
            if re.search(o.get("protection_regex", TVS_RE), part.value + " " + part.fpid) and \
                    not any(q.pintype in ("output", "power_out", "tri_state") or re.match(r"(?i)^(V?OUT\d*|EN|ENABLE)$", q.pinfunc)
                            for q in part.pads):
                continue                        # a pure ESD clamp array (no switch, no output): its supply pin only biases the diodes
            funcs = {q.pinfunc.upper() for q in part.pads if q.pinfunc}
            if funcs and funcs <= {"G", "D", "S", "B", "C", "E"}:
                continue                        # a transistor with a U reference
            returns = {q.net for q in part.pads if q.net and GROUND_RE.match(q.pinfunc or "")} - self.grounds
            typed = [q for q in part.pads if q.pintype in ("power_in",) and q.net and q.net not in self.grounds
                     and q.net not in returns]
            groups = {}
            if typed:
                for q in typed:
                    groups[(q.net, q.num)] = [q]
            else:
                for q in part.pads:
                    if q.net and q.net not in self.grounds and q.net not in returns and self.is_rail(q.net):
                        groups.setdefault((q.net, ""), []).append(q)
            for (net, num), pins in groups.items():
                if self.is_switch_node(net):
                    continue                    # a switch pin typed as a supply input
                rid = next((explicit[(part.ref, q.num)] for q in pins if (part.ref, q.num) in explicit), None)
                if rid:                         # the rules file judges this pin itself, with its own limits and level
                    self.add(f"auto:decoupling:{part.ref}:{net}{':' + num if num else ''}", "supply_pin_decoupling",
                             "info", "INFO", [], f"{part.ref} on {net}: judged by the explicit rule {rid}", [part.ref])
                    continue
                caps = self.rail_caps(net) + [t for t in self.rail_caps(net, any_return=True) if t[2].net in returns]
                caps = caps or self.rail_caps(net, any_return=True)
                if not caps:
                    if typed:
                        named = bool(self.RAIL_NAME.match(net))
                        self.add(f"auto:decoupling:{part.ref}:{net}{':' + num if num else ''}", "supply_pin_decoupling",
                                 level if named else "info", "FAIL" if named else "INFO", [("gap mm", None, lim)] if named else [],
                                 f"{part.ref} supply pin {num} on {net}: no capacitor on this net"
                                 + ("" if named else " (the pin is typed as a supply input but the net is not named like a supply: not judged)"),
                                 [part.ref])
                    continue
                best = None
                for (c, cq, _) in caps:
                    g, qa, _ = self.gap(pins, [cq])
                    if best is None or g < best[0]:
                        best = (g, c, cq, qa)
                g, c, cq, qa = best
                p = self.path([qa], [cq])
                # the nearest capacitor may be badly routed while a slightly farther one is fine: take the better path
                pl = p["length_mm"] if p else None
                for (c2, cq2, _) in caps:
                    g2, qa2, _ = self.gap(pins, [cq2])
                    if g2 <= lim and c2 is not c:
                        p2 = self.path([qa2], [cq2])
                        if p2 and (pl is None or p2["length_mm"] < pl):
                            g, c, cq, qa, pl = g2, c2, cq2, qa2, p2["length_mm"]
                ok, m = self.judge([("gap mm", g, lim, "max"), ("copper mm", pl, plim, "max")])
                self.add(f"auto:decoupling:{part.ref}:{net}{':' + num if num else ''}", "supply_pin_decoupling", level,
                         "PASS" if ok else "FAIL", m,
                         f"{part.ref} ({part.value}) pin {qa.num} on {net}: nearest capacitor {c.ref} ({c.value}) at {g:.1f} mm"
                         + (f", {pl:.1f} mm of copper" if pl is not None else ", no copper path"), [part.ref, c.ref])

    def generic_crystal(self, o):
        lim, plim, level = o.get("max_gap_mm", 10.0), o.get("max_path_mm", 20.0), o.get("level", "should")
        ics = o.get("ic_prefixes", ["U", "IC", "A"])
        for part in self.b.parts.values():
            if part.dnp or part.prefix not in o.get("prefixes", ["Y", "X", "XTAL"]) or self.skip_generic(part.ref, o):
                continue
            if part.prefix != "Y" and not XTAL_RE.search(part.value + " " + part.fpid):
                continue                        # X is also used for connectors and test points
            for q in part.pads:
                if not q.net or q.net in self.grounds:
                    continue
                users = [u for u in self.netpads[q.net] if self.b.parts[u.ref].prefix in ics and not self.b.parts[u.ref].dnp]
                if not users:
                    continue
                g, _, qu = self.gap([q], users)
                p = self.path([q], [qu])
                meas = [("gap mm", g, lim, "max"), ("copper mm", p["length_mm"] if p else None, plim, "max")]
                text = f"{part.ref}.{q.num} to {qu.name}: {g:.1f} mm apart" + (f", {p['length_mm']:.1f} mm of copper" if p else "")
                caps = self.rail_caps(q.net)
                if caps:
                    gc, cc = min(((poly_gap(q.poly, cq.poly), c) for (c, cq, _) in caps), key=lambda t: t[0])
                    meas.append(("load cap mm", gc, lim, "max"))
                    text += f"; load capacitor {cc.ref} at {gc:.1f} mm"
                ok, m = self.judge(meas)
                self.add(f"auto:crystal:{part.ref}:{q.num}", "crystal", level, "PASS" if ok else "FAIL", m, text, [part.ref])

    def generic_protection_at_connector(self, o):
        rx = re.compile(o.get("value_regex", TVS_RE))
        plim, level = o.get("max_path_mm", 20.0), o.get("level", "should")
        conns = o.get("connector_prefixes", ["J", "P", "CN", "X", "USB", "CON"])
        for part in self.b.parts.values():
            if part.dnp or part.prefix not in ("D", "TVS", "U", "Z") or not rx.search(part.value + " " + part.fpid):
                continue
            if self.skip_generic(part.ref, o):
                continue
            for q in part.pads:
                if not q.net or q.net in self.grounds:
                    continue
                cp = [u for u in self.netpads[q.net] if self.b.parts[u.ref].prefix in conns and not self.b.parts[u.ref].dnp]
                if not cp:
                    continue                    # this line does not reach a connector directly (a supply rail, say)
                if o.get("rails", "info") != "judge" and self.is_rail(q.net):
                    g, _, qc = self.gap([q], cp)
                    self.add(f"auto:protection:{part.ref}:{q.net}", "protection_at_connector", "info", "INFO", [],
                             f"{part.ref}.{q.num} ({part.value}) on {q.net}: a clamp on a supply rail, {g:.1f} mm in a "
                             f"straight line from {qc.name} (not judged; set \"rails\": \"judge\" or write a named rule)",
                             [part.ref])
                    continue
                p = self.path([q], cp)
                if p is None:
                    g, _, qc = self.gap([q], cp)
                    self.add(f"auto:protection:{part.ref}:{q.net}", "protection_at_connector", "info", "INFO", [],
                             f"{part.ref}.{q.num} ({part.value}) on {q.net}: {g:.1f} mm in a straight line from {qc.name}; "
                             f"the copper between them is not one the path model follows (not judged)", [part.ref])
                    continue
                pl = p["length_mm"]
                ok, m = self.judge([("copper mm", pl, plim, "max")])
                text = f"{part.ref}.{q.num} ({part.value}) on {q.net}: {pl:.1f} mm of copper from {p['b']}"
                if not ok:
                    # farther than the limit: still in order if the strike reaches it before it reaches any IC
                    cref = p["b"].split(".")[0]
                    cq = [u for u in cp if u.name == p["b"]]
                    ahead = []
                    for u in self.netpads[q.net]:
                        up = self.b.parts[u.ref]
                        if up.dnp or up.ref == part.ref or up.prefix not in ("U", "IC", "Q", "A"):
                            continue
                        pu = self.path(cq, [u])
                        if pu and pu["length_mm"] < pl:
                            ahead.append((pu["length_mm"], u.name))
                    if ahead:
                        d, nm = min(ahead)
                        text += f"; {nm} is nearer the connector ({d:.1f} mm)"
                    else:
                        ok = True
                        text += "; no IC pin is nearer the connector"
                self.add(f"auto:protection:{part.ref}:{q.net}", "protection_at_connector", level, "PASS" if ok else "FAIL", m, text,
                         [part.ref])

    def skip_generic(self, ref, o):
        return any(fnmatch.fnmatch(ref, pat) for pat in o.get("skip", []))

    # ------------------------------------------------------------------ run
    def run(self):
        for r in self.rules.get("rules", []):
            try:
                self.run_rule(r)
            except (RuleError, KeyError) as e:
                self.add(r.get("id", "?"), r.get("type", "?"), r.get("level", "should"), "ERROR", [], f"rule error: {e}",
                         r.get("for", ()), r.get("why", ""), r.get("source", ""))
        for name, o in (self.rules.get("generic") or {}).items():
            f = getattr(self, "generic_" + name, None)
            if f is None:
                self.add(f"auto:{name}", name, "must", "ERROR", [], f"unknown generic rule {name}")
                continue
            f(o or {})
        cov = self.rules.get("coverage")
        if cov:
            named = {p for r in self.results if not r["id"].startswith("auto:") for p in r["parts"]}
            for part in sorted(self.b.parts.values(), key=lambda p: _natural(p.ref)):
                if part.dnp and not cov.get("include_unfitted"):
                    continue
                if part.prefix in cov.get("prefixes", ["C", "R", "D", "L"]) and part.ref not in named \
                        and not any(fnmatch.fnmatch(part.ref, pat) for pat in cov.get("skip", [])):
                    self.add(f"coverage:{part.ref}", "coverage", cov.get("level", "should"), "FAIL", [],
                             f"{part.ref} ({part.value}) is on the board but no rule says what it must be near", [part.ref])
        return self.results


def _natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def report_md(results, board_path, rules_path, fail_on):
    n = {s: sum(1 for r in results if r["status"] == s) for s in ("PASS", "FAIL", "ERROR", "SKIP", "INFO")}
    gate = [r for r in results if r["status"] in ("FAIL", "ERROR") and (r["level"] in fail_on or r["status"] == "ERROR")]
    ids = {id(r) for r in gate}
    order = {"FAIL": 1, "ERROR": 1, "INFO": 2, "PASS": 2, "SKIP": 3}
    rows = sorted(results, key=lambda r: (0 if id(r) in ids else order[r["status"]], -r["ratio"]))
    out = [f"# Placement check: {os.path.basename(board_path)}", "",
           f"Rules: `{os.path.basename(rules_path)}`. {len(results)} checks: {n['PASS']} pass, {n['FAIL']} fail, "
           f"{n['INFO']} listed for information, {n['SKIP']} skipped (part not fitted, or needs routed copper), "
           f"{n['ERROR']} rule errors.", "",
           f"**Gate ({', '.join(fail_on)}): {'FAILED, ' + str(len(gate)) + ' findings' if gate else 'passed'}**", "",
           "The gate's findings come first, then the other misses (levels the gate does not fail on: a worklist), then "
           "the rest; each group is sorted by how far it is over its limit (measured / limit).", "",
           "| Result | Level | Rule | Measured | Limit | x limit | Why |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        lim = "; ".join(f"{m['what']} {m['limit']:g}" for m in r["measures"] if m["limit"] is not None) or ""
        why = r["why"] + (f" ({r['source']})" if r["source"] else "")
        out.append(f"| {r['status']} | {r['level']} | `{r['id']}` | {r['text']} | {lim} | {r['ratio']:.1f} | {why} |")
    return "\n".join(out) + "\n"


def ratchet(results, base, tol, level, fail_on):
    """Raise a failing, non-gating check to `level` when it is more than `tol` times worse than in `base`."""
    old = {r["id"]: r for r in base}
    for r in results:
        b = old.get(r["id"])
        if (r["status"] == "SKIP" and r["text"].startswith("not fitted") and r["level"] != "info"
                and b and b["status"] in ("PASS", "FAIL")):
            # measured on the baseline board, skipped now because a part it names is no longer fitted
            r["level_rated"], r["level"], r["baseline_ratio"] = r["level"], level, b["ratio"]
            r["status"], r["ratio"] = "FAIL", 99.0
            r["text"] += " [measured on the baseline board; a part it names is no longer fitted]"
            continue
        if r["status"] != "FAIL" or r["level"] in fail_on or r["level"] == "info":
            continue
        before = b["ratio"] if b and b["status"] in ("PASS", "FAIL") else None
        if r["ratio"] > tol * max(1.0, before or 0.0):
            r["level_rated"], r["level"], r["baseline_ratio"] = r["level"], level, before
            was = f"{before:.1f} x limit" if before is not None else "not measured there"
            r["text"] += f" [worse than the baseline: {was}, now {r['ratio']:.1f}]"
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("board")
    ap.add_argument("rules")
    ap.add_argument("--md")
    ap.add_argument("--json")
    ap.add_argument("--fail-on", default="must,should", help="levels that fail the gate (default: must,should)")
    ap.add_argument("--fill-zones", action="store_true", help="refill the zones in memory first (boards saved unfilled)")
    ap.add_argument("--unrouted", action="store_true",
                    help="judge a placement before it is routed: copper lengths are taken as 1.25 x the straight line "
                         "between the pads, and rules that need real copper (type path) are skipped")
    ap.add_argument("--baseline", help="a --json report of an earlier board: raise a non-gating miss that got more "
                                       "than --ratchet times worse (see BASELINE)")
    ap.add_argument("--ratchet", type=float, default=2.0)
    ap.add_argument("--ratchet-level", default="should")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    rules = json.load(open(a.rules))
    board = Board.load(a.board, planes=rules.get("planes"), fill_zones=a.fill_zones)
    res = Checker(board, rules, unrouted=a.unrouted).run()
    fail_on = [x.strip() for x in a.fail_on.split(",") if x.strip()]
    if a.baseline:
        res = ratchet(res, json.load(open(a.baseline))["results"], a.ratchet, a.ratchet_level, fail_on)
    gate = [r for r in res if (r["status"] == "FAIL" and r["level"] in fail_on) or r["status"] == "ERROR"]
    if a.json:
        json.dump(dict(board=a.board, rules=a.rules, fail_on=fail_on, baseline=a.baseline,
                       ratchet=a.ratchet if a.baseline else None, gate="failed" if gate else "passed", results=res),
                  open(a.json, "w"), indent=1)
    if a.md:
        open(a.md, "w").write(report_md(res, a.board, a.rules, fail_on))
    if not a.quiet:
        for r in sorted(gate, key=lambda r: -r["ratio"]):
            print(f"{r['status']:5s} {r['level']:6s} {r['id']}: {r['text']}")
        n = {s: sum(1 for r in res if r["status"] == s) for s in ("PASS", "FAIL", "ERROR", "SKIP", "INFO")}
        print(f"placement check: {len(res)} checks, {n['PASS']} pass, {n['FAIL']} fail, {n['INFO']} info, {n['SKIP']} skipped, "
              f"{n['ERROR']} errors -> gate ({','.join(fail_on)}) {'FAILED' if gate else 'passed'}")
    return 2 if any(r["status"] == "ERROR" for r in res) else (1 if gate else 0)


if __name__ == "__main__":
    sys.exit(main())
