#!/usr/bin/env python3
"""A small fixed-step circuit solver for switched linear networks (R, L, C, sources, switches).

Used for the buck converter with its routed copper, where the controller is a few lines of logic and everything else
is linear between switching instants. Each combination of switch states has its own matrices, worked out once, so
a time step is two matrix-vector products. Integration: BDF2 (second order, and it damps what the step can't
resolve). The trapezoidal rule is no good here: on a network of nanohenries and microfarads it turns every switching
edge into a ring at half the sampling rate that never dies, which reads as volts of ripple that are not there.
Charge and flux carry across a switching instant, so the two-step history stays valid through it.

    c = Circuit()
    c.R("vin", "sw", 0.725, switch="hs")       # a resistor that is `ron` when its switch is on, 1e9 ohm when off
    c.L("sw", "out", 33e-6, r=0.16)
    c.C("out", "0", 22e-6)
    c.V("vin", "0", 24.0)
    sim = c.build(dt=1e-9)
    x = xp = sim.dc({"hs": True})
    x, xp = sim.step(x, xp, {"hs": True}), x
    sim.v(x, "out")
"""
from __future__ import annotations

import itertools

import numpy as np


class Circuit:
    def __init__(self):
        self.nodes = {}
        self.res, self.caps, self.inds, self.vsrc, self.isrc = [], [], [], [], []
        self.switches = []

    def n(self, name):
        if name in ("0", "gnd", 0):
            return -1
        if name not in self.nodes:
            self.nodes[name] = len(self.nodes)
        return self.nodes[name]

    def R(self, a, b, r, switch=None, roff=1e9, i_on=0.0):
        """`switch`: name of a switch; the resistor is r when it is on and roff when off. `i_on`: a current source
        a -> b in parallel while on (a diode's forward drop as its Norton equivalent)."""
        self.res.append((self.n(a), self.n(b), float(r), switch, roff, i_on))
        if switch and switch not in self.switches:
            self.switches.append(switch)

    def C(self, a, b, c, esr=0.0, esl=0.0, name=None):
        """A capacitor; with esr or esl it becomes C in series with an R-L branch (an inner node is added)."""
        if esr > 0 or esl > 0:
            mid = f"_c{len(self.caps)}_{a}"
            self.L(a, mid, max(esl, 1e-12), r=esr, name=name)
            a = mid
        self.caps.append((self.n(a), self.n(b), float(c)))

    def L(self, a, b, l, r=0.0, name=None):
        self.inds.append((self.n(a), self.n(b), float(l), float(r), name))
        return len(self.inds) - 1

    def V(self, a, b, v, name=None):
        self.vsrc.append((self.n(a), self.n(b), float(v), name))

    def I(self, a, b, i, switch=None):
        """A current source drawing i out of node a into node b (a load on a when b is ground)."""
        self.isrc.append((self.n(a), self.n(b), float(i), switch))
        if switch and switch not in self.switches:
            self.switches.append(switch)

    def build(self, dt, method="bdf2"):
        return Sim(self, dt, method)


class Sim:
    def __init__(self, c, dt, method="bdf2"):
        """method: "bdf2", "be" (backward Euler) or "trap" (for showing why not)."""
        self.c, self.dt, self.method = c, dt, method
        self.N, self.NL, self.NV = len(c.nodes), len(c.inds), len(c.vsrc)
        self.size = self.N + self.NL + self.NV
        self.Cm = np.zeros((self.size, self.size))
        for a, b, cap in c.caps:
            for i, j, s in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
                if i >= 0 and j >= 0:
                    self.Cm[i, j] += s * cap
        for k, (a, b, l, r, _) in enumerate(c.inds):
            self.Cm[self.N + k, self.N + k] = -l
        self._cache = {}

    def _G(self, state, vscale=None):
        c = self.c
        G = np.zeros((self.size, self.size))
        bv = np.zeros(self.size)
        for a, b, r, sw, roff, i_on in c.res:
            on = True if sw is None else bool(state.get(sw, False))
            g = 1.0 / (r if on else roff)
            for i, j, s in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
                if i >= 0 and j >= 0:
                    G[i, j] += s * g
            if on and i_on:
                if a >= 0:
                    bv[a] -= i_on
                if b >= 0:
                    bv[b] += i_on
        for k, (a, b, l, r, _) in enumerate(c.inds):
            row = self.N + k
            if a >= 0:
                G[a, row] += 1
                G[row, a] += 1
            if b >= 0:
                G[b, row] -= 1
                G[row, b] -= 1
            G[row, row] -= r
        for k, (a, b, v, name) in enumerate(c.vsrc):
            row = self.N + self.NL + k
            if a >= 0:
                G[a, row] += 1
                G[row, a] += 1
            if b >= 0:
                G[b, row] -= 1
                G[row, b] -= 1
            bv[row] = v if not (vscale and name in vscale) else vscale[name]
        for a, b, i, sw in c.isrc:
            if sw is not None and not state.get(sw, False):
                continue
            if a >= 0:
                bv[a] -= i
            if b >= 0:
                bv[b] += i
        return G, bv

    def mats(self, state):
        key = tuple(sorted((k, bool(v)) for k, v in state.items()))
        if key not in self._cache:
            G, bv = self._G(state)
            Cd = self.Cm / self.dt
            Z = np.zeros_like(G)
            if self.method == "bdf2":      # (3 x1 - 4 x0 + x-1) / (2 dt)
                M = np.linalg.inv(1.5 * Cd + G)
                self._cache[key] = (M @ (2.0 * Cd), M @ (-0.5 * Cd), M @ bv)
            elif self.method == "be":
                M = np.linalg.inv(Cd + G)
                self._cache[key] = (M @ Cd, Z, M @ bv)
            else:
                M = np.linalg.inv(Cd + 0.5 * G)
                self._cache[key] = (M @ (Cd - 0.5 * G), Z, M @ bv)
        return self._cache[key]

    def step(self, x, xp, state):
        """One step from x (now) and xp (one step back) to the next state vector."""
        A1, A2, B = self.mats(state)
        return A1 @ x + A2 @ xp + B

    def dc(self, state, vscale=None):
        """Operating point with the capacitors open and the inductors shorted, in the given switch state."""
        G, bv = self._G(state, vscale)
        # tiny conductance to ground on every node so a node held only by capacitors still has a solution
        G = G.copy()
        for i in range(self.N):
            G[i, i] += 1e-12
        return np.linalg.solve(G, bv)

    def v(self, x, name):
        return 0.0 if name in ("0", "gnd") else x[self.c.nodes[name]]

    def idx(self, name):
        return self.c.nodes[name]

    def il(self, x, k):
        return x[self.N + k]
