"""Starting powders, stock and prices for the CALPHAD-features problem (``lpbf_calphad``).

Everything here is synthetic, like the problem. ``PLAN.md`` gives the sources of the numbers.

**Starting set: the ``baseline`` plan** (Sterling's decision of 2027-01-02): 4 OEM alloys, each
bought and also made in-house (8 powders), 4 literature alloys, 2 AI-suggested and 2 exploration
compositions, 16 powders in all. How each kind sits in the synthetic problem:

- **OEM alloys** (``OEM``): four fixed compositions, the same on every seed, all printable by
  CALPHAD's freezing range and none the best: a near-eutectic alloy, a solute-strengthened one, one
  with some of the exotic component and one toward the middle. The bought powder is as good as the
  best powder the lab's atomizer could make of that alloy (``vendor_atomization``), so it stays
  inside what the problem can make, and the methods see its measured D50 and apparent density,
  not atomization inputs. The in-house powder of the same alloy is atomized at the seed's design
  settings.
- **Literature alloys**: random compositions that CALPHAD says print without cracking (freezing
  range at most ``LIT_MAX_FR``), because published AM alloys were designed that way, often with
  CALPHAD's help. Made in-house; their published properties are not used.
- **AI-suggested**: CALPHAD's own best composition (``lpbf_calphad.calphad_choice``) with an error of
  ``AI_SIGMA`` in each component: an AI that knows what CALPHAD knows, with some noise.
- **Exploration**: before any data the model is most uncertain far from every composition chosen
  so far, so these are picked one at a time to maximize the smallest distance to the others
  (greedy maximin over 1024 random compositions).

Each starting powder gets one full evaluation. Its atomization inputs (in-house powders) and its
8 process inputs are those of the stored runs' 16-point Sobol design for the seed.

**Stock and prices.** ``Ledger`` is ``powder_plan.Ledger`` at 25 g a run, without CALPHAD's $1: a
new lot costs its first atomizer run and powder measurements (300), each restock run 250, a bought
container 100 for 1 kg, and the experiments the demo's prices. At 25 g a run, a full evaluation of
a new composition costs 2,800, and a full evaluation on an in-house powder that has had one costs
1,250 (two restock runs for the tensile load); on a bought powder it costs 750.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass

import numpy as np
import torch

from benchmarks.partial_kgfn.composition import lpbf_calphad as L
from benchmarks.partial_kgfn.composition import powder_plan
from benchmarks.partial_kgfn.composition.powder_plan import DOWNSTREAM, LOADS, PRICES  # noqa: F401

GRAMS_PER_RUN = 25.0  # usable powder per atomizer run (Sterling's decision, 2027-01-02)
_C0 = np.array(L.CENTER)
# OEM compositions (normalized): each a set distance from CALPHAD's center, toward corner 1
# (near-eutectic), corner 2 (solute-strengthened), corner 3 (exotic addition) and the middle
_DIRS = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.full(3, 1 / 3)]
_DISTS = [0.10, 0.10, 0.10, 0.12]
OEM = {f"oem_{i + 1}": _C0 + d * (v - _C0) / np.linalg.norm(v - _C0) for i, (v, d) in enumerate(zip(_DIRS, _DISTS))}
LIT_MAX_FR = 0.5
AI_SIGMA = 0.05
PLANS = {  # counts of each kind; every plan has 16 powders, as the stored runs' design
    "baseline": {"oem": 4, "literature": 4, "ai": 2, "explore": 2},  # 4 bought + 4 in-house + 8
    "balanced": {"oem": 3, "literature": 4, "ai": 3, "explore": 3},  # 3 bought + 3 in-house + 10
    "discovery": {"oem": 2, "literature": 3, "ai": 4, "explore": 5},  # 2 bought + 2 in-house + 12
}
KINDS = ["oem_bought", "oem_inhouse", "literature", "ai", "explore"]


@dataclass
class StartPowder:
    kind: str  # one of KINDS
    key: str
    composition: np.ndarray  # normalized (sums to 1)
    atomization: np.ndarray | None  # None for a bought powder
    process: np.ndarray  # the 8 process inputs of its full evaluation

    @property
    def weights(self) -> np.ndarray:
        """The 3 composition inputs (undoing ``lpbf_problem.composition``'s offset)."""
        return np.clip(self.composition * (1 + 3 * L.COMP_EPS) - L.COMP_EPS, 0.0, 1.0)


def _simplex(rng, n):
    w = rng.random((n, 3)) + L.COMP_EPS
    return w / w.sum(1, keepdims=True)


@functools.lru_cache(maxsize=None)
def calphad_best(step: float = 0.025) -> tuple:
    """CALPHAD's own best composition (normalized), the AI's target."""
    prob = L.CalphadLPBFNetwork("none")
    return tuple(L.calphad_choice(prob, step=step)["composition"])


def starting_set(plan: str, seed: int) -> list[StartPowder]:
    """The 16 starting powders of ``plan`` for ``seed``."""
    D = powder_plan.design(seed)
    n = PLANS[plan]
    rng = np.random.default_rng(2000 + seed)
    comps: list[tuple[str, str, np.ndarray]] = []
    for name in list(OEM)[: n["oem"]]:
        comps += [("oem_bought", name + "_bought", OEM[name]), ("oem_inhouse", name + "_inhouse", OEM[name])]
    lit = []
    while len(lit) < n["literature"]:
        c = _simplex(rng, 1)[0]
        fr, _ = L.calphad(torch.tensor(c))
        if float(fr) <= LIT_MAX_FR:
            lit.append(c)
    comps += [("literature", f"lit{j}", c) for j, c in enumerate(lit)]
    target = np.array(calphad_best())
    for j in range(n["ai"]):
        c = np.clip(target + AI_SIGMA * rng.standard_normal(3), L.COMP_EPS, None)
        comps.append(("ai", f"ai{j}", c / c.sum()))
    pool = _simplex(rng, 1024)
    for j in range(n["explore"]):
        chosen = np.stack([c for _, _, c in comps])
        dmin = np.linalg.norm(pool[:, None, :] - chosen[None], axis=-1).min(1)
        comps.append(("explore", f"exp{j}", pool[int(dmin.argmax())]))
    return [StartPowder(kind, key, c, None if kind == "oem_bought" else D[i, 3:5], D[i, 5:])
            for i, (kind, key, c) in enumerate(comps)]


@functools.lru_cache(maxsize=None)
def vendor_atomization(accuracy: str, c: tuple) -> tuple:
    """Atomization inputs of the best powder of composition ``c`` under the truth: a vendor's
    powder is as good as the best the lab's atomizer could make of the alloy."""
    prob = L.CalphadLPBFNetwork(accuracy)
    _, x = L.composition_value(prob, torch.tensor(c, dtype=torch.double))
    return tuple(x[3:5].tolist())


def powder_truth(prob: L.CalphadLPBFNetwork, p: StartPowder) -> tuple[float, float]:
    """True D50 and apparent density of a starting powder."""
    a = p.atomization if p.atomization is not None else np.array(vendor_atomization(prob.accuracy, tuple(p.composition)))
    c = torch.tensor(p.composition, dtype=torch.double)
    fr, _ = prob.truth(c.unsqueeze(0))
    d50, ad = L.powder(torch.tensor(a).unsqueeze(0), fr.reshape(1, 1))
    return float(d50[0, 0]), float(ad[0, 0])


class Ledger(powder_plan.Ledger):
    """``powder_plan.Ledger`` at 25 g a run, with no CALPHAD charge (CALPHAD is free here)."""

    def __init__(self, grams_per_run: float = GRAMS_PER_RUN, **kw):
        super().__init__(grams_per_run=grams_per_run, **kw)

    def screen(self, key):  # CALPHAD costs nothing and is not an experiment
        pass

    def copy(self) -> "Ledger":
        new = Ledger(self.grams_per_run, prices=dict(self.prices), stock=dict(self.stock),
                     container_price=dict(self.container_price))
        new.spent = self.spent
        return new

    def full_pass_price(self, key) -> float:
        trial = self.copy()
        trial.spent = 0.0
        trial.full_pass(key)
        return trial.spent

    def new_lot_price(self) -> float:
        """A full evaluation of a new composition: its first run, the restocks and the five
        experiments."""
        trial = Ledger(self.grams_per_run, prices=dict(self.prices))
        trial.make("x")
        trial.full_pass("x")
        return trial.spent


def start(plan: str, seed: int, grams_per_run: float = GRAMS_PER_RUN) -> tuple[list[StartPowder], Ledger]:
    """The starting set and the ledger after its 16 full evaluations (the same for every method;
    not counted against the budget)."""
    powders = starting_set(plan, seed)
    led = Ledger(grams_per_run)
    for p in powders:
        if p.atomization is None:
            led.buy(p.key)
            led.measure(p.key)
        else:
            led.make(p.key)
        led.full_pass(p.key)
    return powders, led
