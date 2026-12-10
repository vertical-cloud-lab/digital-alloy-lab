"""The closed-loop envelope and the proposals it bounds (README §12; PR 266's closed-loop.md §4.1-4.2).

A person sets the envelope before the build and signs it: per region (a part of the scan program, hatch or contour)
a power band in watts and a speed band in mm/s, the most re-melts per layer, the longest extra dwell, the actions a
planner may propose, and the sensors each action depends on. It is saved with its sha256 and the signer's name. During
the build it can be narrowed (`narrow`), or the build dropped to open-loop, but never widened.

The supervisor (a different computer from the planner that proposes) checks every proposal against it before it
releases the next layer's list, and checks the list itself, recipe and changes together, against the bands. Proposals
are plain records, so a planner on the scan PC can send them as JSON.

Regions are keyed "part/kind": the part's name in the scan program's meta ("*" for any part) and "hatch", "contour"
or "*". The most specific key wins: "part/kind", "part/*", "*/kind", "*/*". A vector in no region is outside the
envelope.

Every number is checked to be finite: NaN compares False with everything, so a NaN power would otherwise pass a band
check (and `Laser.analog_V` would turn it into full power).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import math
import pathlib
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

from .scanprog import Layer, ScanProgram

ACTIONS = ("power", "speed", "remelt", "dwell", "respread", "skip_part")
KINDS = ("hatch", "contour")                      # Layer.kind 0 and 1
MAX_MODE = 3


class EnvelopeError(ValueError):
    """An envelope that cannot be used: a bad file, a wrong hash, or a change that widens it."""


def _finite(x) -> Optional[float]:
    """x as a float if it is a real, finite number (not a bool, a string or NaN), else None."""
    if isinstance(x, (bool, np.bool_)) or not isinstance(x, (int, float, np.integer, np.floating)):
        return None
    try:
        x = float(x)
    except OverflowError:                         # an int too large for a float
        return None
    return x if math.isfinite(x) else None


def _text(x) -> str:
    return x if type(x) is str else ""


def _r(x, n: int = 40) -> str:
    """A short repr for a message, whatever x is (an int of 5000 digits has no repr)."""
    try:
        t = repr(x)
    except Exception:                              # noqa: BLE001
        t = f"<{type(x).__name__}>"
    return t if len(t) <= n else t[:n - 3] + "..."


def _plain(x) -> str:
    """Text for a log field: a plain str as it is, anything else as its short repr."""
    return x if type(x) is str else ("" if x is None else _r(x, 200))


def _count(x) -> bool:
    """x is a whole number >= 0 (an int, not a bool)."""
    return isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_)) and x >= 0


@dataclass(frozen=True)
class Region:
    P_W: Tuple[float, float]                      # absolute power band, W
    v_mm_s: Tuple[float, float]                   # speed band, mm/s
    max_remelts: int = 0                          # re-melt passes of this region per layer

    def __post_init__(self):
        for name, band in (("P_W", self.P_W), ("v_mm_s", self.v_mm_s)):
            lo, hi = (_finite(b) for b in band) if len(band) == 2 else (None, None)
            if lo is None or hi is None or not 0.0 <= lo <= hi:
                raise EnvelopeError(f"{name} band {band} is not a band of finite numbers >= 0")
        if not _count(self.max_remelts):
            raise EnvelopeError(f"max_remelts {self.max_remelts!r} is not a whole number >= 0")


@dataclass(frozen=True)
class Envelope:
    regions: Dict[str, Region]
    max_remelts_per_layer: int = 0
    max_extra_dwell_s: float = 0.0
    actions: Tuple[str, ...] = ()
    sensors: Dict[str, Tuple[str, ...]] = field(default_factory=dict)   # action -> sensors it needs
    max_mode: int = 2                             # the highest mode this envelope allows (3 also needs the key)
    signer: str = ""
    signed_utc: str = ""
    parent: str = ""                              # the sha256 of the envelope this one narrows

    def __post_init__(self):
        bad = [a for a in self.actions if a not in ACTIONS]
        if bad:
            raise EnvelopeError(f"unknown actions {bad}; known: {ACTIONS}")
        if not _count(self.max_mode) or self.max_mode > MAX_MODE:
            raise EnvelopeError(f"max_mode {self.max_mode!r} not in 0..{MAX_MODE}")
        if not _count(self.max_remelts_per_layer):
            raise EnvelopeError(f"max_remelts_per_layer {self.max_remelts_per_layer!r} is not a whole number >= 0")
        d = _finite(self.max_extra_dwell_s)
        if d is None or d < 0:
            raise EnvelopeError(f"max_extra_dwell_s {self.max_extra_dwell_s!r} is not a finite time >= 0")
        if not self.regions:
            raise EnvelopeError("no regions")
        for k in self.regions:
            part, _, kind = k.partition("/")
            if not part or kind not in KINDS + ("*",):
                raise EnvelopeError(f"region key {k!r}: use 'part/hatch', 'part/contour' or 'part/*'")

    # ---------------------------------------------------------------- identity
    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["regions"] = {k: dict(P_W=[float(x) for x in r.P_W], v_mm_s=[float(x) for x in r.v_mm_s],
                                max_remelts=int(r.max_remelts)) for k, r in sorted(self.regions.items())}
        d.update(max_remelts_per_layer=int(self.max_remelts_per_layer), max_mode=int(self.max_mode),
                 max_extra_dwell_s=float(self.max_extra_dwell_s))      # the same hash for 30 and 30.0
        d["actions"] = sorted(self.actions)
        d["sensors"] = {k: sorted(v) for k, v in sorted(self.sensors.items())}
        return d

    def canonical(self) -> str:
        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))

    def digest(self) -> str:
        return hashlib.sha256(self.canonical().encode()).hexdigest()

    @classmethod
    def from_dict(cls, d: dict) -> "Envelope":
        try:
            regions = {k: Region(tuple(v["P_W"]), tuple(v["v_mm_s"]), int(v.get("max_remelts", 0)))
                       for k, v in d["regions"].items()}
            return cls(regions=regions, max_remelts_per_layer=int(d.get("max_remelts_per_layer", 0)),
                       max_extra_dwell_s=float(d.get("max_extra_dwell_s", 0.0)),
                       actions=tuple(d.get("actions", ())),
                       sensors={k: tuple(v) for k, v in d.get("sensors", {}).items()},
                       max_mode=int(d.get("max_mode", 2)), signer=_text(d.get("signer")),
                       signed_utc=_text(d.get("signed_utc")), parent=_text(d.get("parent")))
        except (KeyError, TypeError, ValueError) as e:
            raise EnvelopeError(f"bad envelope: {e!r}") from e

    def save(self, path) -> str:
        """Writes the envelope and its sha256 (the hash of the envelope without the hash). Returns the hash."""
        h = self.digest()
        pathlib.Path(path).write_text(json.dumps(dict(self.to_dict(), sha256=h), indent=1, sort_keys=True))
        return h

    @classmethod
    def load(cls, path, expect_sha256: Optional[str] = None) -> "Envelope":
        """The envelope in `path`, refused if its stored sha256 is missing or doesn't match its content. That hash
        only catches an accidental edit: anyone who can write the file can recompute it. Against a deliberate one,
        pass `expect_sha256`, the hash the signer recorded somewhere else (the CLI's --envelope-sha256)."""
        d = json.loads(pathlib.Path(path).read_text())
        if not isinstance(d, dict):
            raise EnvelopeError(f"{path}: not an envelope")
        stored = d.pop("sha256", None)
        if not isinstance(stored, str) or len(stored) != 64:
            raise EnvelopeError(f"{path}: no sha256 (`save` writes the hash of the content; a file without one is "
                                "refused)")
        env = cls.from_dict(d)
        h = env.digest()
        if stored != h:
            raise EnvelopeError(f"{path}: its sha256 {stored[:12]} does not match its content ({h[:12]})")
        if expect_sha256 is not None and expect_sha256.strip().lower() != h:
            raise EnvelopeError(f"{path}: sha256 {h[:12]}, expected {expect_sha256[:12]}")
        if not env.signer:
            raise EnvelopeError(f"{path}: not signed")
        return env

    # ---------------------------------------------------------------- narrowing
    def widenings(self, new: "Envelope") -> List[str]:
        """What `new` allows that this envelope does not (empty: `new` is the same or narrower).

        Compared per (part, kind) as the checks look them up, not per key: a part either envelope names, and any other
        part (which only the "*" keys reach), each as hatch and as contour. A wildcard key in `new` can otherwise
        cover a part that this envelope bounds more tightly with its own key."""
        out = []
        parts = sorted({k.partition("/")[0] for k in (*self.regions, *new.regions)} - {"*"})
        for part in parts + [""]:                        # "" matches no part's own key: any other part
            for kd in KINDS:
                r, old = new._lookup(part, kd), self._lookup(part, kd)
                k = f"{part or 'any other part'}/{kd}"
                if r is None:
                    continue                             # in no region now: nothing of it is allowed
                if old is None:
                    out.append(f"{k}: in a region now, in none before")
                    continue
                if r.P_W[0] < old.P_W[0] or r.P_W[1] > old.P_W[1]:
                    out.append(f"{k}: power {r.P_W[0]:g}-{r.P_W[1]:g} W outside {old.P_W[0]:g}-{old.P_W[1]:g}")
                if r.v_mm_s[0] < old.v_mm_s[0] or r.v_mm_s[1] > old.v_mm_s[1]:
                    out.append(f"{k}: speed {r.v_mm_s[0]:g}-{r.v_mm_s[1]:g} mm/s outside "
                               f"{old.v_mm_s[0]:g}-{old.v_mm_s[1]:g}")
                if r.max_remelts > old.max_remelts:
                    out.append(f"{k}: {r.max_remelts} re-melts > {old.max_remelts}")
        if new.max_remelts_per_layer > self.max_remelts_per_layer:
            out.append(f"re-melts per layer {new.max_remelts_per_layer} > {self.max_remelts_per_layer}")
        if not new.max_extra_dwell_s <= self.max_extra_dwell_s:         # NaN is refused in __post_init__ too
            out.append(f"extra dwell {new.max_extra_dwell_s:g} s > {self.max_extra_dwell_s:g} s")
        extra = sorted(set(new.actions) - set(self.actions))
        if extra:
            out.append(f"actions added: {extra}")
        for a in new.actions:
            if set(self.sensors.get(a, ())) - set(new.sensors.get(a, ())):
                out.append(f"{a}: depends on fewer sensors than before")
        if new.max_mode > self.max_mode:
            out.append(f"mode {new.max_mode} > {self.max_mode}")
        return out

    def narrow(self, new: "Envelope", signer: str, signed_utc: str = "") -> "Envelope":
        """The narrowed envelope, signed by `signer` and chained to this one; EnvelopeError if it widens anything."""
        w = self.widenings(new)
        if w:
            raise EnvelopeError("an envelope can be narrowed, never widened: " + "; ".join(w))
        if not signer:
            raise EnvelopeError("a narrowed envelope needs a signer")
        return dataclasses.replace(new, signer=signer, signed_utc=signed_utc, parent=self.digest())

    # ---------------------------------------------------------------- checks
    def _lookup(self, part: str, kind: str) -> Optional[Region]:
        for key in (f"{part}/{kind}", f"{part}/*", f"*/{kind}", "*/*"):
            if key in self.regions:
                return self.regions[key]
        return None

    def region(self, part: str, kind: str) -> Optional[Region]:
        return self._lookup(part, kind)

    def check_layer(self, layer: Layer, part_names: Sequence[str], p_floor: float = 0.0) -> List[str]:
        """Every vector of the list as it would be released (the recipe and any changes) inside its region's bands.
        A vector that is neither hatch nor contour, belongs to no part, or has a power or speed that is not a finite
        number is outside the envelope. p_floor: the least power the laser gives with its gate on; a power between 0
        and p_floor is checked as p_floor, since that is what the laser does with it."""
        out = []
        odd = sorted(float(x) for x in np.unique(layer.kind) if x not in (0, 1))
        if odd:
            out.append(f"layer {layer.index}: vector kinds [{', '.join(f'{x:g}' for x in odd)}] are neither hatch (0) "
                       "nor contour (1)")
        for pi in np.unique(layer.part):
            if not 0 <= int(pi) < len(part_names):
                out.append(f"layer {layer.index}: part index {int(pi)} is not in the program")
                continue
            name = part_names[int(pi)]
            for kd in (0, 1):
                m = (layer.part == pi) & (layer.kind == kd)
                if not m.any():
                    continue
                r = self._lookup(name, KINDS[kd])
                where = f"layer {layer.index}, {name}/{KINDS[kd]}"
                if r is None:
                    out.append(f"{where}: no region in the envelope")
                    continue
                P = np.asarray(layer.power_W[m], dtype=float)
                raised = (P > 0) & (P < p_floor)
                for what, x, (lo, hi), unit in (("power", np.where(raised, p_floor, P), r.P_W, "W"),
                                                ("speed", np.asarray(layer.speed_mm_s[m], dtype=float), r.v_mm_s,
                                                 "mm/s")):
                    nan = ~np.isfinite(x)
                    if (nan | (x < lo - 1e-9) | (x > hi + 1e-9)).any():
                        ok = x[~nan]
                        got = f"{ok.min():g}-{ok.max():g} {unit}" if ok.size else "no number"
                        out.append(f"{where}: {what} {got}" + (f" and {int(nan.sum())} not a number" if nan.any()
                                                                else "") + f" outside {lo:g}-{hi:g}"
                                   + (f" (below {p_floor:g} W the laser gives {p_floor:g})"
                                      if what == "power" and raised.any() else ""))
        return out

    def check_program(self, prog: ScanProgram, layers: Optional[Iterable[int]] = None,
                      p_floor: float = 0.0) -> List[str]:
        """The recipe itself, every layer: an envelope that does not contain the recipe is a mistake in one of them."""
        names = part_names(prog)
        out = []
        for k in (range(prog.n_layers) if layers is None else layers):
            out += self.check_layer(prog.layer(k), names, p_floor)
            if len(out) > 20:
                break
        return out

    def check_proposals(self, props: Sequence["Proposal"], layer: Layer, part_names: Sequence[str],
                        sensors_ok: Dict[str, bool], p_floor: float = 0.0) -> Dict[int, List[str]]:
        """Each proposal's reasons to refuse it (index -> reasons; an empty list passes). Totals per layer count the
        proposals in order, so the first ones within a total pass and the later ones do not."""
        out: Dict[int, List[str]] = {}
        remelts_total, dwell_total = 0, 0.0
        remelts_part: Dict[str, int] = {}
        present = {part_names[int(i)] for i in np.unique(layer.part) if 0 <= int(i) < len(part_names)}
        for i, p in enumerate(props):
            if not (type(p.action) is str and all(x is None or type(x) is str for x in (p.part, p.kind))):
                out[i] = [f"action, part and kind must be plain text: {_r(p.action)}, {_r(p.part)}, {_r(p.kind)}"]
                continue
            why = []
            if not _count(p.layer) or int(p.layer) != int(layer.index):
                why.append(f"proposed for layer {_r(p.layer)}, not layer {layer.index}")
            if p.kind not in (None, "*") + KINDS:
                why.append(f"kind {p.kind!r}: use 'hatch', 'contour' or none for both")
            if p.action not in self.actions:
                why.append(f"action '{p.action}' not allowed")
            missing = [s for s in self.sensors.get(p.action, ()) if not sensors_ok.get(s, False)]
            if missing:
                why.append(f"needs {', '.join(missing)}, which {'is' if len(missing) == 1 else 'are'} not reporting")
            if p.action in ("power", "speed", "remelt", "skip_part"):
                if p.part is None or p.part not in present:
                    why.append(f"part {p.part!r} is not in layer {layer.index}")
            if p.action in ("power", "speed"):
                x = _finite(p.value)
                if p.action == "power" and x is not None and 0 < x < p_floor:
                    x = p_floor                          # what the laser gives for it
                kinds = KINDS if p.kind in (None, "*") else tuple(k for k in KINDS if k == p.kind)
                for kd in kinds:
                    r = self._lookup(p.part or "*", kd)
                    if r is None:
                        why.append(f"{p.part}/{kd}: no region")
                        continue
                    lo, hi = r.P_W if p.action == "power" else r.v_mm_s
                    if x is None or not (lo <= x <= hi):
                        unit = "W" if p.action == "power" else "mm/s"
                        why.append(f"{p.part}/{kd}: {_r(p.value)} {unit} outside {lo:g}-{hi:g}")
            if p.action == "remelt":
                x = _finite(p.value)
                n = int(x) if x is not None and x == int(x) and x >= 1 else 0
                r = self._lookup(p.part or "*", "hatch")
                if n < 1:
                    why.append(f"a re-melt needs a whole number of passes >= 1, not {_r(p.value)}")
                if r is None or remelts_part.get(p.part, 0) + n > r.max_remelts:
                    why.append(f"{p.part}: {remelts_part.get(p.part, 0) + n} re-melts > "
                               f"{0 if r is None else r.max_remelts}")
                if remelts_total + n > self.max_remelts_per_layer:
                    why.append(f"{remelts_total + n} re-melts in the layer > {self.max_remelts_per_layer}")
                if not why:
                    remelts_total += n
                    remelts_part[p.part] = remelts_part.get(p.part, 0) + n
            if p.action == "dwell":
                d = _finite(p.value)
                if d is None or d <= 0:
                    why.append(f"extra dwell {_r(p.value)} is not a number of seconds > 0")
                elif dwell_total + d > self.max_extra_dwell_s:
                    why.append(f"extra dwell {dwell_total + d:g} s > {self.max_extra_dwell_s:g} s")
                if not why:
                    dwell_total += d
            out[i] = why
        return out


@dataclass(frozen=True)
class Proposal:
    """A planner's proposal for the next layer. action: power | speed (value: W or mm/s, for `part`'s `kind` vectors,
    kind None for both) | remelt (value: passes over `part`'s hatch) | dwell (value: extra seconds) | respread |
    skip_part. Frozen: what was checked is what is applied (a `decide` callback cannot change it in between)."""
    layer: int
    action: str
    part: Optional[str] = None
    kind: Optional[str] = None
    value: Optional[float] = None
    source: str = "planner"
    note: str = ""

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)

    @classmethod
    def of(cls, x) -> "Proposal":
        """The supervisor's own copy of what a planner sent: a Proposal, or its dict (as sent over JSON). A value that
        is a finite number becomes a plain float, so the number checked is the number applied (a float subclass could
        convert differently in each)."""
        if isinstance(x, dict):
            x = cls(**{f.name: x[f.name] for f in dataclasses.fields(cls) if f.name in x})
        if not isinstance(x, Proposal):
            raise TypeError(f"a planner sent {type(x).__name__}, not a Proposal")
        d = {f.name: getattr(x, f.name) for f in dataclasses.fields(cls)}
        v = _finite(d["value"])
        d["value"] = v if v is not None else d["value"]
        d["layer"] = int(d["layer"]) if _count(d["layer"]) else d["layer"]
        d["source"], d["note"] = _plain(d["source"]), _plain(d["note"])   # log fields; action, part and kind are
        return cls(**d)                                                    # checked as plain text

    @property
    def target(self) -> str:
        """The part, and the kind if it names one, as the envelope's keys write them ("S/hatch")."""
        return f"{self.part or ''}/{self.kind}" if self.kind else (self.part or "")


def copy_layer(layer: Layer) -> Layer:
    """A copy a planner can be handed: changing it changes nothing the supervisor releases."""
    return Layer(layer.index, layer.z_mm, layer.segs.copy(), layer.power_W.copy(), layer.speed_mm_s.copy(),
                 layer.kind.copy(), layer.part.copy())


def part_names(prog: ScanProgram) -> List[str]:
    return [p["name"] for p in prog.meta["parts"]]


def apply(layer: Layer, props: Sequence[Proposal], names: Sequence[str]) -> Tuple[Layer, dict]:
    """The layer with the accepted proposals applied, and what the supervisor does outside the list: extra dwell (s)
    and a second spread."""
    segs, P, v = layer.segs.copy(), layer.power_W.copy(), layer.speed_mm_s.copy()
    kind, part = layer.kind.copy(), layer.part.copy()
    extras = dict(dwell_s=0.0, respread=False)
    idx = {n: i for i, n in enumerate(names)}
    for p in props:
        if p.action in ("power", "speed"):
            m = part == idx[p.part]
            if p.kind in KINDS:
                m &= kind == KINDS.index(p.kind)
            (P if p.action == "power" else v)[m] = float(p.value)
        elif p.action == "skip_part":
            keep = part != idx[p.part]
            segs, P, v, kind, part = segs[keep], P[keep], v[keep], kind[keep], part[keep]
        elif p.action == "remelt":
            m = (part == idx[p.part]) & (kind == 0)
            for _ in range(int(p.value)):
                segs = np.vstack([segs, segs[m]])
                P, v = np.r_[P, P[m]], np.r_[v, v[m]]
                kind, part = np.r_[kind, kind[m]], np.r_[part, part[m]]
                m = np.r_[m, np.zeros(int(m.sum()), bool)]
        elif p.action == "dwell":
            extras["dwell_s"] += float(p.value)
        elif p.action == "respread":
            extras["respread"] = True
    return Layer(layer.index, layer.z_mm, segs, P, v, kind, part), extras


def from_program(prog: ScanProgram, margin: float = 0.10, actions: Sequence[str] = ("power", "speed", "dwell"),
                 max_extra_dwell_s: float = 30.0, sensors: Optional[Dict[str, Sequence[str]]] = None,
                 max_mode: int = 2, signer: str = "", signed_utc: str = "") -> Envelope:
    """A starting envelope: each part's recipe power and speed +- margin, per kind (a person edits and signs it)."""
    regions = {}
    for p in prog.meta["parts"]:
        ps = prog.meta["psets"][p["pset"]]
        for kd, (Pk, vk) in (("hatch", ("P_hatch", "v_hatch")), ("contour", ("P_contour", "v_contour"))):
            P0, v0 = float(ps[Pk]), float(ps[vk])
            regions[f"{p['name']}/{kd}"] = Region((round(P0 * (1 - margin), 3), round(P0 * (1 + margin), 3)),
                                                  (round(v0 * (1 - margin), 3), round(v0 * (1 + margin), 3)))
    return Envelope(regions=regions, max_extra_dwell_s=max_extra_dwell_s, actions=tuple(actions),
                    sensors={k: tuple(v) for k, v in (sensors or {}).items()}, max_mode=max_mode, signer=signer,
                    signed_utc=signed_utc)
