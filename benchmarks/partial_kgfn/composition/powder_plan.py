"""Starting powders, stock and prices for the next benchmark (a prototype; see ``PLAN.md``).

Everything here is synthetic, like ``lpbf_composition``: the compositions, the powders and the
prices are stand-ins chosen to have the right order of magnitude. ``PLAN.md`` gives the sources.

**Starting set.** Sterling's plan has four kinds of starting powder. In the synthetic problem,
composition reaches the rest of the network only through CALPHAD's phase fraction, which is 1 at
the CALPHAD center (0.7, 0.2, 0.1) and falls as ``exp(-8 d**2)`` with the distance ``d`` from it.
So each kind is a rule for where its compositions sit:

- **OEM alloys, bought** (``oem_bought``). Fixed compositions ``OEM``, the same on every seed, at
  distances 0.18 to 0.30 from the center (phase fraction 0.77 to 0.49): printable and good, not
  the best. The vendor's powder is as good as the best powder the lab's atomizer could make of
  that alloy (``bought_powder``: its best atomization, found by search), so it stays inside what
  the problem can make and the optimum stays the optimum. The methods see it without atomization
  inputs: the lab knows its measured size and density, not the vendor's settings.
- **OEM alloys, made in-house** (``oem_inhouse``). The same compositions, atomized here at the
  design's atomization settings, so each pair shows how close the lab's powder comes to the
  vendor's.
- **Literature alloys** (``literature``). Compositions published for AM were designed to print, so
  they are random compositions with a phase fraction of at least ``LIT_MIN_PF``. Made in-house;
  their published properties are not used.
- **AI-suggested** (``ai``). Compositions near the center, off by ``AI_SIGMA`` in each weight:
  an AI with some skill, and an unknown amount of it.
- **Exploration** (``explore``). Before any data, the model is most uncertain far from every
  composition already chosen, so these are picked one at a time to maximize the smallest distance
  to the others (greedy maximin over 1024 random compositions).

Each starting powder gets one full evaluation. Its atomization inputs (in-house powders) and its 8
process inputs are those of the stored runs' 16-point Sobol design for the seed, so only the
compositions, and the bought powders, differ from the stored runs' start.

**Stock and prices.** ``Ledger`` keeps each powder's grams and the money spent. An experiment
needs a load of powder on hand (``LOADS``) and uses up part of it; if the powder has less than
the load, the ledger restocks first (another atomizer run for an in-house powder, another
container for a bought one) and charges for it. Every method books every action through the same
ledger and prices, so equal spend means equal work.
"""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass, field

import numpy as np
import torch

from benchmarks.partial_kgfn.composition import lpbf_composition as C

# ---------------------------------------------------------------------------
# Starting set
# ---------------------------------------------------------------------------

_C0 = np.array(C.CENTER)
# OEM compositions (normalized): each at a set distance from the CALPHAD center, toward corner
# 1, corner 2, corner 3 and the middle of the simplex
_DIRS = [np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0]), np.full(3, 1 / 3)]
_DISTS = [0.18, 0.22, 0.26, 0.30]
OEM = {f"oem_{i + 1}": _C0 + d * (v - _C0) / np.linalg.norm(v - _C0) for i, (v, d) in enumerate(zip(_DIRS, _DISTS))}
LIT_MIN_PF = 0.3
AI_SIGMA = 0.2
PLANS = {  # counts of each kind; every plan has 16 powders, as the stored runs' design
    "balanced": {"oem": 3, "literature": 4, "ai": 3, "explore": 3},  # 3 bought + 3 in-house + 10
    "baseline": {"oem": 4, "literature": 4, "ai": 2, "explore": 2},  # 4 bought + 4 in-house + 8
    "discovery": {"oem": 2, "literature": 3, "ai": 4, "explore": 5},  # 2 bought + 2 in-house + 12
}
KINDS = ["oem_bought", "oem_inhouse", "literature", "ai", "explore", "sobol"]


def weights(c: np.ndarray) -> np.ndarray:
    """Composition inputs (0-2) whose normalized composition is ``c`` (undoes ``COMP_EPS``)."""
    return np.clip(np.asarray(c) * (1 + 3 * C.COMP_EPS) - C.COMP_EPS, 0.0, 1.0)


def phase_fraction(c: np.ndarray) -> np.ndarray:
    """CALPHAD's phase fraction of normalized compositions ``c`` (``... x 3``)."""
    return np.exp(-8.0 * ((np.asarray(c) - _C0) ** 2).sum(-1))


@dataclass
class StartPowder:
    kind: str  # one of KINDS
    weights: np.ndarray  # the 3 composition inputs
    atomization: np.ndarray | None  # the 2 atomization inputs; None for a bought powder
    process: np.ndarray  # the 8 process inputs of its full evaluation
    key: str = ""


def _simplex(rng, n):
    w = rng.random((n, 3)) + C.COMP_EPS
    return w / w.sum(1, keepdims=True)


def design(seed: int) -> np.ndarray:
    """The stored runs' 16-point Sobol design for ``seed`` (``16 x 13``)."""
    from botorch.utils.sampling import draw_sobol_samples

    bounds = torch.tensor([[0.0] * 13, [1.0] * 13], dtype=torch.double)
    return draw_sobol_samples(bounds=bounds, n=16, q=1, seed=seed).squeeze(-2).numpy()


def starting_set(plan: str, seed: int) -> list[StartPowder]:
    """The 16 starting powders of ``plan`` for ``seed``; ``plan="sobol"`` is the stored runs'
    design, 16 in-house powders of random compositions."""
    D = design(seed)
    if plan == "sobol":
        return [StartPowder("sobol", D[i, :3], D[i, 3:5], D[i, 5:], f"s{i}") for i in range(16)]
    n = PLANS[plan]
    rng = np.random.default_rng(1000 + seed)
    comps: list[tuple[str, np.ndarray, str]] = []
    for name in list(OEM)[: n["oem"]]:
        comps += [("oem_bought", OEM[name], name + "_bought"), ("oem_inhouse", OEM[name], name + "_inhouse")]
    lit = []
    while len(lit) < n["literature"]:
        c = _simplex(rng, 1)[0]
        if phase_fraction(c) >= LIT_MIN_PF:
            lit.append(c)
    comps += [("literature", c, f"lit{j}") for j, c in enumerate(lit)]
    for j in range(n["ai"]):
        c = np.clip(_C0 + AI_SIGMA * rng.standard_normal(3), C.COMP_EPS, None)
        comps.append(("ai", c / c.sum(), f"ai{j}"))
    pool = _simplex(rng, 1024)
    for j in range(n["explore"]):
        chosen = np.stack([c for _, c, _ in comps])
        dmin = np.linalg.norm(pool[:, None, :] - chosen[None], axis=-1).min(1)
        comps.append(("explore", pool[int(dmin.argmax())], f"exp{j}"))
    return [StartPowder(kind, weights(c), None if kind == "oem_bought" else D[i, 3:5], D[i, 5:], name)
            for i, (kind, c, name) in enumerate(comps)]


@functools.lru_cache(maxsize=None)
def vendor_atomization(packing: float, coupling: float, w: tuple) -> tuple:
    """The atomization inputs of the best powder of composition inputs ``w`` (best process value):
    an 11 x 11 grid, then Nelder-Mead."""
    from scipy.optimize import minimize

    prob = C.CompositionLPBFNetwork(packing=packing, coupling=coupling, noise_sd=[0.0] * 10)

    def val(a):
        return C.powder_value(prob, np.concatenate([w, np.clip(a, 0.0, 1.0)]))

    grid = [np.array([u, v]) for u in np.linspace(0, 1, 11) for v in np.linspace(0, 1, 11)]
    vals = [val(a) for a in grid]
    a0 = grid[int(np.argmax(vals))]
    r = minimize(lambda a: -val(a), a0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-10, "maxiter": 300})
    return tuple(np.clip(r.x, 0.0, 1.0)) if -r.fun >= max(vals) else tuple(a0)


def bought_powder(prob: C.CompositionLPBFNetwork, w: np.ndarray) -> tuple[float, float, float]:
    """Phase fraction, D50 and apparent density of the vendor's powder with composition inputs
    ``w``: the best powder the lab's atomizer could make of that alloy."""
    a = vendor_atomization(prob.packing, prob.coupling, tuple(float(v) for v in w))
    x5 = torch.tensor(np.concatenate([w, a]), dtype=torch.double).unsqueeze(0)
    pf, d50, ad = prob.powder(x5)
    return float(pf[0]), float(d50[0]), float(ad[0])


def powder_properties(prob: C.CompositionLPBFNetwork, p: StartPowder) -> tuple[float, float, float]:
    """Phase fraction, D50 and apparent density of a starting powder (noiseless)."""
    if p.atomization is None:
        return bought_powder(prob, p.weights)
    x5 = torch.tensor(np.concatenate([p.weights, p.atomization]), dtype=torch.double).unsqueeze(0)
    pf, d50, ad = prob.powder(x5)
    return float(pf[0]), float(d50[0]), float(ad[0])


# ---------------------------------------------------------------------------
# Stock and prices
# ---------------------------------------------------------------------------

# Benchmark dollars. The experiments' prices are bofn_expanded_demo.NODE_COSTS, as in the stored
# runs. A new lot is its first atomizer run (ATOMIZATION_COST, 200) and its powder measurements
# (size 50, flow 30, density 20); a restock run is checked for size only.
PRICES = {"calphad": 1.0, "first_run": 300.0, "restock_run": 250.0, "measure": 100.0,
          "energy": 100.0, "scan": 100.0, "thermal": 50.0, "density": 200.0, "mech": 300.0}
GRAMS_PER_RUN = 50.0  # usable 20-63 um powder per atomizer run, failed runs included (PLAN.md)
CONTAINER_G = 1000.0  # one bought container
CONTAINER_PRICE = 100.0  # benchmark dollars per container (PLAN.md gives the range)
# grams that must be on hand, and grams used up (fused, or lost in sieving), per experiment
LOADS = {"energy": (15.0, 2.0), "scan": (15.0, 3.0), "thermal": (30.0, 5.0), "density": (30.0, 5.0),
         "mech": (164.0, 45.0)}
DOWNSTREAM = ["energy", "scan", "thermal", "density", "mech"]


@dataclass
class Ledger:
    """Grams of each powder on hand, and money spent."""

    grams_per_run: float = GRAMS_PER_RUN
    prices: dict = field(default_factory=lambda: dict(PRICES))
    stock: dict = field(default_factory=dict)
    container_price: dict = field(default_factory=dict)  # bought powders only
    spent: float = 0.0
    log: list = field(default_factory=list)

    def _book(self, what, key, usd):
        self.spent += usd
        self.log.append((what, key, usd))

    def runs(self) -> int:
        """Atomizer runs so far."""
        return sum(what in ("first_run", "restock_run") for what, _, _ in self.log)

    def screen(self, key):
        """CALPHAD for a composition."""
        self._book("calphad", key, self.prices["calphad"])

    def make(self, key):
        """A new in-house lot: its first atomizer run and its powder measurements."""
        assert key not in self.stock, key
        self.stock[key] = self.grams_per_run
        self._book("first_run", key, self.prices["first_run"])

    def buy(self, key, usd_per_container=CONTAINER_PRICE):
        """A container of bought powder (the first one makes ``key`` a bought powder)."""
        self.container_price.setdefault(key, usd_per_container)
        self.stock[key] = self.stock.get(key, 0.0) + CONTAINER_G
        self._book("container", key, self.container_price[key])

    def measure(self, key):
        """Size, flow and density of a bought powder's first container (an in-house lot's are
        part of ``first_run``)."""
        self._book("measure", key, self.prices["measure"])

    def _restocks(self, key, group):
        need = LOADS[group][0] - self.stock[key]
        if need <= 0:
            return 0
        per = CONTAINER_G if key in self.container_price else self.grams_per_run
        return math.ceil(need / per - 1e-12)

    def restock_cost(self, key, group) -> float:
        """What it costs to have ``group``'s load of ``key`` on hand now."""
        n = self._restocks(key, group)
        if key in self.container_price:
            return n * self.container_price[key]
        return n * self.prices["restock_run"]

    def price(self, key, group) -> float:
        """The full price of running ``group`` on ``key`` now: what a cost-aware method divides by."""
        return self.prices[group] + self.restock_cost(key, group)

    def run(self, key, group):
        """Restock if needed, then run the experiment and use up its powder."""
        for _ in range(self._restocks(key, group)):
            if key in self.container_price:
                self.buy(key)
            else:
                self.stock[key] += self.grams_per_run
                self._book("restock_run", key, self.prices["restock_run"])
        self.stock[key] -= LOADS[group][1]
        self._book(group, key, self.prices[group])

    def full_pass(self, key):
        """Every downstream experiment on a powder on hand (EIFN's evaluation on a reused powder)."""
        for g in DOWNSTREAM:
            self.run(key, g)

    def full_pass_new(self, key):
        """A full evaluation of a new composition (EIFN with new powder, random search)."""
        self.screen(key)
        self.make(key)
        self.full_pass(key)

    def full_pass_price(self, key) -> float:
        """The price of ``full_pass`` on ``key`` now, without booking it."""
        trial = Ledger(self.grams_per_run, dict(self.prices), dict(self.stock), dict(self.container_price))
        trial.full_pass(key)
        return trial.spent


def full_pass_new_price(grams_per_run: float = GRAMS_PER_RUN) -> float:
    """What one full evaluation of a new composition costs with this yield per atomizer run."""
    led = Ledger(grams_per_run=grams_per_run)
    led.full_pass_new("x")
    return led.spent


def start(plan: str, seed: int, grams_per_run: float = GRAMS_PER_RUN) -> tuple[list[StartPowder], Ledger]:
    """The starting set and the ledger after its 16 full evaluations (the same for every method)."""
    powders = starting_set(plan, seed)
    led = Ledger(grams_per_run=grams_per_run)
    for p in powders:
        if p.atomization is None:
            led.screen(p.key)
            led.buy(p.key)
            led.measure(p.key)
            led.full_pass(p.key)
        else:
            led.full_pass_new(p.key)
    return powders, led
