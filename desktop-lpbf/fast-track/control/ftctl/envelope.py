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
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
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


@dataclass(frozen=True)
class Region:
    P_W: Tuple[float, float]                      # absolute power band, W
    v_mm_s: Tuple[float, float]                   # speed band, mm/s
    max_remelts: int = 0                          # re-melt passes of this region per layer

    def __post_init__(self):
        for name, (lo, hi) in (("P_W", self.P_W), ("v_mm_s", self.v_mm_s)):
            if not (0.0 <= lo <= hi):
                raise EnvelopeError(f"{name} band {lo}..{hi} is not a band")
        if self.max_remelts < 0:
            raise EnvelopeError("max_remelts < 0")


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
        if not 0 <= self.max_mode <= MAX_MODE:
            raise EnvelopeError(f"max_mode {self.max_mode} not in 0..{MAX_MODE}")
        if not self.regions:
            raise EnvelopeError("no regions")
        for k in self.regions:
            part, _, kind = k.partition("/")
            if not part or kind not in KINDS + ("*",):
                raise EnvelopeError(f"region key {k!r}: use 'part/hatch', 'part/contour' or 'part/*'")

    # ---------------------------------------------------------------- identity
    def to_dict(self) -> dict:
        d = dataclasses.asdict(self)
        d["regions"] = {k: dict(P_W=list(r.P_W), v_mm_s=list(r.v_mm_s), max_remelts=r.max_remelts)
                        for k, r in sorted(self.regions.items())}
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
                       max_mode=int(d.get("max_mode", 2)), signer=str(d.get("signer", "")),
                       signed_utc=str(d.get("signed_utc", "")), parent=str(d.get("parent", "")))
        except (KeyError, TypeError, ValueError) as e:
            raise EnvelopeError(f"bad envelope: {e!r}") from e

    def save(self, path) -> str:
        """Writes the envelope and its sha256 (the hash of the envelope without the hash). Returns the hash."""
        h = self.digest()
        pathlib.Path(path).write_text(json.dumps(dict(self.to_dict(), sha256=h), indent=1, sort_keys=True))
        return h

    @classmethod
    def load(cls, path, expect_sha256: Optional[str] = None) -> "Envelope":
        d = json.loads(pathlib.Path(path).read_text())
        stored = d.pop("sha256", None)
        env = cls.from_dict(d)
        h = env.digest()
        if stored is not None and stored != h:
            raise EnvelopeError(f"{path}: its sha256 {stored[:12]} does not match its content ({h[:12]})")
        if expect_sha256 is not None and expect_sha256 != h:
            raise EnvelopeError(f"{path}: sha256 {h[:12]}, expected {expect_sha256[:12]}")
        if not env.signer:
            raise EnvelopeError(f"{path}: not signed")
        return env

    # ---------------------------------------------------------------- narrowing
    def widenings(self, new: "Envelope") -> List[str]:
        """What `new` allows that this envelope does not (empty: `new` is the same or narrower)."""
        out = []
        for k, r in new.regions.items():
            old = self.regions.get(k) or self._lookup(*k.split("/"))
            if old is None:
                out.append(f"region {k} is new")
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
        if new.max_extra_dwell_s > self.max_extra_dwell_s:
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

    def check_layer(self, layer: Layer, part_names: Sequence[str]) -> List[str]:
        """Every vector of the list as it would be released (the recipe and any changes) inside its region's bands."""
        out = []
        for pi in np.unique(layer.part):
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
                P, v = layer.power_W[m], layer.speed_mm_s[m]
                if P.min() < r.P_W[0] - 1e-9 or P.max() > r.P_W[1] + 1e-9:
                    out.append(f"{where}: power {P.min():g}-{P.max():g} W outside {r.P_W[0]:g}-{r.P_W[1]:g}")
                if v.min() < r.v_mm_s[0] - 1e-9 or v.max() > r.v_mm_s[1] + 1e-9:
                    out.append(f"{where}: speed {v.min():g}-{v.max():g} mm/s outside "
                               f"{r.v_mm_s[0]:g}-{r.v_mm_s[1]:g}")
        return out

    def check_program(self, prog: ScanProgram, layers: Optional[Iterable[int]] = None) -> List[str]:
        """The recipe itself, every layer: an envelope that does not contain the recipe is a mistake in one of them."""
        names = part_names(prog)
        out = []
        for k in (range(prog.n_layers) if layers is None else layers):
            out += self.check_layer(prog.layer(k), names)
            if len(out) > 20:
                break
        return out

    def check_proposals(self, props: Sequence["Proposal"], layer: Layer, part_names: Sequence[str],
                        sensors_ok: Dict[str, bool]) -> Dict[int, List[str]]:
        """Each proposal's reasons to refuse it (index -> reasons; an empty list passes). Totals per layer count the
        proposals in order, so the first ones within a total pass and the later ones do not."""
        out: Dict[int, List[str]] = {}
        remelts_total, dwell_total = 0, 0.0
        remelts_part: Dict[str, int] = {}
        present = {part_names[int(i)] for i in np.unique(layer.part)}
        for i, p in enumerate(props):
            why = []
            if p.action not in self.actions:
                why.append(f"action '{p.action}' not allowed")
            missing = [s for s in self.sensors.get(p.action, ()) if not sensors_ok.get(s, False)]
            if missing:
                why.append(f"needs {', '.join(missing)}, which {'is' if len(missing) == 1 else 'are'} not reporting")
            if p.action in ("power", "speed", "remelt", "skip_part"):
                if p.part is None or p.part not in present:
                    why.append(f"part {p.part!r} is not in layer {layer.index}")
            if p.action in ("power", "speed"):
                kinds = KINDS if p.kind in (None, "*") else (p.kind,)
                for kd in kinds:
                    r = self._lookup(p.part or "*", kd)
                    if r is None:
                        why.append(f"{p.part}/{kd}: no region")
                        continue
                    lo, hi = r.P_W if p.action == "power" else r.v_mm_s
                    if p.value is None or not (lo <= p.value <= hi):
                        unit = "W" if p.action == "power" else "mm/s"
                        why.append(f"{p.part}/{kd}: {p.value} {unit} outside {lo:g}-{hi:g}")
            if p.action == "remelt":
                n = int(p.value or 0)
                r = self._lookup(p.part or "*", "hatch")
                if n < 1:
                    why.append("a re-melt needs value >= 1")
                if r is None or remelts_part.get(p.part, 0) + n > r.max_remelts:
                    why.append(f"{p.part}: {remelts_part.get(p.part, 0) + n} re-melts > "
                               f"{0 if r is None else r.max_remelts}")
                if remelts_total + n > self.max_remelts_per_layer:
                    why.append(f"{remelts_total + n} re-melts in the layer > {self.max_remelts_per_layer}")
                if not why:
                    remelts_total += n
                    remelts_part[p.part] = remelts_part.get(p.part, 0) + n
            if p.action == "dwell":
                d = float(p.value or 0.0)
                if d <= 0 or dwell_total + d > self.max_extra_dwell_s:
                    why.append(f"extra dwell {dwell_total + d:g} s > {self.max_extra_dwell_s:g} s")
                elif not why:
                    dwell_total += d
            out[i] = why
        return out


@dataclass
class Proposal:
    """A planner's proposal for the next layer. action: power | speed (value: W or mm/s, for `part`'s `kind` vectors,
    kind None for both) | remelt (value: passes over `part`'s hatch) | dwell (value: extra seconds) | respread |
    skip_part."""
    layer: int
    action: str
    part: Optional[str] = None
    kind: Optional[str] = None
    value: Optional[float] = None
    source: str = "planner"
    note: str = ""

    def to_dict(self) -> dict:
        return dataclasses.asdict(self)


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
