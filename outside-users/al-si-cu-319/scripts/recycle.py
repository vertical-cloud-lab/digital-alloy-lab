#!/usr/bin/env python3
"""Re-atomizing the off-size: a recycle-loop yield model with an oxygen cap (PR 481, issue 480).

The one-pass estimates in analysis.py treat everything outside 15-63 um as lost. It isn't: the 63-250 um
oversize, the shot above 250 um, the metal left in the crucible or poured unatomized (the skull), and the
chips from boring cups can all be charged again. Each pass carries surface oxide back into the melt, so an
oxygen cap limits how often material can go round. This script models that loop.

    python recycle.py    # reads ../data/summary.json and the particle table; writes ../data/recycle_*.csv,
                         # ../data/oxygen_per_pass.csv, ../data/recycle_summary.json and the marked tables in
                         # ../README.md and ../recycling.md

Every number is labeled, as in analysis.py: measurement, calculation (from measurements), literature, or
estimate. Run analysis.py first.

The model, per run of CHARGE_G of metal:
- Each charged stream i (fresh bar, skull, shot, oversize, chips) enters the melt with recovery eta_i, which
  depends on how it is charged (the route). The rest is lost as dross, oxide sponge or residue.
- The melt splits into y (15-63 um), o (63-250 um), s (>250 um shot), f (<15 um fines), k (skull and
  unatomized metal) and L (lost: dross, crucible residue, splats, sieve and handling).
- Oxygen: the melt carries O_melt = sum(m_i eta_i phi O_i) / sum(m_i eta_i), where O_i is the oxygen the
  stream brings (its surface film, its in-flight pickup and the melt oxide it already holds) and phi is the
  share of that oxide which stays dispersed in the melt and reaches the powder (the rest floats or sticks to
  the crucible and stays behind when the melt drains from the bottom). Powder of size class c then holds
  O_c = O_film(c) + O_flight + O_melt.
- The campaign charges revert first (up to the route's limit), tops up with fresh bar, and when a charge would put
  its 15-63 um powder over the O cap, halves the revert share (diluting with bar) until it fits.
- It also writes the markdown tables between <!-- BEGIN name --> / <!-- END name --> markers in ../README.md and
  ../recycling.md, so the docs always show this script's numbers.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field, replace
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE.parent / "data"
S = json.loads((OUT / "summary.json").read_text())
PARTICLES = ROOT / "feedstock-mechanisms" / "data" / "particles_all_lots.csv"

CHARGE_G = 300.0          # plan per run (README §2)
BAR_G = 5000.0            # the group's bar
CUT_LOSS = 0.02           # saw kerf and facing, slugs (analysis.py)
TARGET_G = 3000.0         # requested 15-63 um powder
RHO_M = 2.76              # g/cm3, 319-type alloy (analysis.py, calculation)

# ------------------------------------------------------------------------------------------------
# 1. Oxygen sources (per unit mass of each stream)
# ------------------------------------------------------------------------------------------------
RHO_OX = 3.95             # g/cm3, Al2O3, as feedstock-mechanisms/scripts/droplet_model.py uses
WO_OX = 0.4707            # mass fraction of O in Al2O3
FILM_NM = {"thin": 3.0, "central": 4.0, "thick": 5.0}  # native film on Al powder after air exposure:
                          # 4 nm on virgin gas-atomized AlSi10Mg (Raza 2021, doi:10.1016/j.matdes.2020.109358),
                          # 5 nm on atomized Al5Mn2.5Cr (Olefjord 1988, doi:10.1002/sia.740120707), independent of
                          # size from 5 to 50 um (Nylund 1993 thesis) (measured, literature)

# Sauter (surface-weighted) diameters of each size class, from the SEM particle table (calculation): the
# NAB Oct 27 lot scaled by Lang's ratio to Al, and the Al lots. Film oxygen per gram goes as 1/d32.
D32_UM = {"fines_lt15": 12.0, "in_range_15_63": 50.0, "oversize_63_250": 110.0, "shot_gt250": 300.0}
CHIP_THICKNESS_UM = 150.0  # dry-turned chip thickness (estimate; a flat chip has surface/volume 2/h,
                           # the same as a sphere of d = 3h)
CHIP_FILM_NM = 5.0         # chips leave the tool hot, so their film is thicker than powder's (estimate)
O_BAR_PPM = 20.0           # fresh cast/extruded bar: surface film plus oxide inclusions (estimate, 10-40)
O_SKULL_EXTRA_PPM = 30.0   # skull pieces after the dross cap is cut off: one more sawn surface (estimate)

CHAMBER_L = 57.0          # atomization chamber volume (AMAZEMET's documents, atomizer-charge/repowder-reference §7)
ARGON_IN_L = 30.0         # argon flowing in during a ~2 min pour at ~15 L/min (same source, §8; estimate)
MOLAR_L = 24.06           # L/mol at 20 C and 1 bar
INFLIGHT_BOUND_PER_PPM_O2 = 1.8  # ppm O per ppm O2, gas-phase mass-transfer bound for Al droplets until solid
                                 # (simulation, feedstock-mechanisms/data/fig_c_predicted_oxygen.csv: 1.68-1.88)


def film_ppm(d_um: float, t_nm: float) -> float:
    """Oxygen in a uniform Al2O3 film of thickness t on a sphere of diameter d (calculation)."""
    return 1e6 * 6 * t_nm * 1e-9 * RHO_OX / (d_um * 1e-6 * RHO_M) * WO_OX


def chip_film_ppm(h_um: float = CHIP_THICKNESS_UM, t_nm: float = CHIP_FILM_NM) -> float:
    return film_ppm(3 * h_um, t_nm)


def inflight_ppm(o2_ppm: float, atomized_g: float, bound: bool = False) -> float:
    """In-flight pickup during the pour. Central: every O2 molecule in the chamber, plus the argon that flows in
    during the pour, ends up on the powder (an inventory bound). Upper: the gas-phase mass-transfer bound from
    feedstock-mechanisms, which applies if a leak keeps the O2 level up (calculation)."""
    if bound:
        return INFLIGHT_BOUND_PER_PPM_O2 * o2_ppm
    mol_o2 = (CHAMBER_L + ARGON_IN_L) / MOLAR_L * o2_ppm * 1e-6
    inv = 1e6 * mol_o2 * 32.0 / max(atomized_g, 1.0)
    return min(inv, INFLIGHT_BOUND_PER_PPM_O2 * o2_ppm)


# Water adsorbed on stored powder reacts with the melt: 2 Al + 3 H2O -> Al2O3 + 6 H. Each ppm of water adds
# 16/18 ppm O to the melt (the H mostly leaves as gas: liquid Al holds about 1 ppm H at 1 atm H2).
MOISTURE_PPM = {"dried": 10.0, "as stored": 100.0}  # estimates; lab practice is 80 C for >=10 h (SOP)


# ------------------------------------------------------------------------------------------------
# 2. What one pass does with the metal: shares of the melt by output stream
# ------------------------------------------------------------------------------------------------
@dataclass
class Split:
    name: str
    y: float        # 15-63 um powder (product)
    o: float        # 63-250 um oversize powder
    s: float        # shot and flakes above 250 um
    f: float        # fines below 15 um (never re-charged)
    k: float        # skull: crucible leftover and unatomized metal, solid
    L: float        # lost: dross, crucible residue, splats, sieve and handling
    basis: str = ""

    def check(self) -> "Split":
        tot = self.y + self.o + self.s + self.f + self.k + self.L
        assert abs(tot - 1) < 1e-6, (self.name, tot)
        return self


def nab_scaled_shares() -> dict:
    """NAB Oct 27, its SEM sizes scaled up by Lang's Al/NAB ratio: how much of the sub-250 um powder moves above
    250 um (calculation)."""
    ratio = S["mid_estimate_working"]["lang_ratio_al_over_nab"]
    d = pd.read_csv(PARTICLES)
    g = d[(d.included == True) & (d.lot == "k7m2q9")]  # noqa: E712
    x, w = g.ecd_um.to_numpy(), g.weight.to_numpy() * g.ecd_um.to_numpy() ** 3
    lt250 = w[x < 250].sum()
    moved = w[(x * ratio >= 250) & (x < 250)].sum() / lt250
    return {"lang_ratio": ratio, "share_of_sub250_moved_above_250": float(moved)}


TUNED_POWDER_SHARE = S["mid_estimate_working"]["tuned_powder_share"]  # 0.90 (analysis.py, estimate)


def splits() -> dict[str, Split]:
    sc = {r["estimate"]: r for r in S["yield_scenarios"]}
    sieve = S["nab_sieve"]
    ns = nab_scaled_shares()
    y_mid = S["mid_estimate_working"]["mid_unrounded_pct"] / 100
    lt250 = sieve["oct27_lt250_pct_of_charge"] / 100           # 0.912, measured (lab's split of pooled sieve)
    lt250_al = lt250 * (1 - ns["share_of_sub250_moved_above_250"])
    f_mid = 0.003
    shot_oct27 = 0.03                                           # estimate: Oct 27's own >250 um share is not separated
    s_mid = shot_oct27 + lt250 * ns["share_of_sub250_moved_above_250"]
    L_mid = 0.03
    k_mid = 1 - lt250_al - s_mid - L_mid
    out = {
        "low": Split("low", y=sc["low"]["yield_15_63_pct_of_bar_charged"] / 100, o=0.52, s=0.03, f=0.0, k=0.35, L=0.05,
                     basis="Al runs as run so far, with the restart fixes: about 60 % of the charge atomized (estimate), "
                           "8 % of that powder in range (SEM of the 4047 and 6063 lots, measurement), 5 % of it above "
                           "250 um (4047 SEM, measurement); the rest stays in the crucible or pours unatomized"),
        "mid": Split("mid", y=round(y_mid, 4), o=round(lt250_al - y_mid - f_mid, 4), s=round(s_mid, 4), f=f_mid,
                     k=round(k_mid, 4), L=L_mid,
                     basis="NAB Oct 27 by sieve (91.2 % of the charge below 250 um: sieve weights of Oct 27 and 28, split "
                           "between the runs by the lab's estimate), sizes scaled by Lang's ratio to Al (calculation); "
                           "shot, skull and loss split of the other 8.8 % estimated"),
        "high": Split("high", y=sc["high"]["yield_15_63_pct_of_bar_charged"] / 100, o=0.42, s=0.03, f=0.02, k=0.18,
                      L=0.05,
                      basis="Published rePOWDER results: 77 % of the charge to powder (Müller 2023), 40 % of it below "
                            "63 um (Dyal Ukabhai 2025) (literature); the 23 % not atomized split into skull and loss (estimate)"),
    }
    yt = sc["tuned"]["yield_15_63_pct_of_bar_charged"] / 100
    out["tuned"] = Split("tuned", y=round(yt, 4), o=round(TUNED_POWDER_SHARE - yt - 0.005 - 0.02, 4), s=0.02,
                         f=0.005, k=round(1 - TUNED_POWDER_SHARE - 0.05, 4), L=0.05,
                         basis="Recommended fine-Al setup (1.5:1 reducing booster, Mo plate, slow pour): 90 % atomized "
                               "(estimate from the trainer's best run and NAB Oct 27); the Oct 22 4047 lot's size spread "
                               "with its count median at Lang's 59 um puts 23.5 % of the powder in range (calculation); "
                               "0.90 x 23.5 % = 21.2 %, rounded to 20 %")
    # normalize rounding so each sums to 1 exactly (put the residue in L)
    for k_, sp in out.items():
        tot = sp.y + sp.o + sp.s + sp.f + sp.k + sp.L
        out[k_] = replace(sp, L=round(sp.L + 1 - tot, 6)).check()
    return out


# ------------------------------------------------------------------------------------------------
# 3. Charging routes: how off-size material goes back in
# ------------------------------------------------------------------------------------------------
@dataclass
class Route:
    key: str
    name: str
    streams: tuple            # which streams this route can carry
    eta: dict                 # recovery into the melt, by stream (estimate unless noted)
    max_share: float          # most of one charge it can make up (powder-like streams)
    bar_per_g: float = 0.0    # fresh bar machined away per g of carrier metal (cups only)
    moisture: str = "dried"
    now: str = ""
    notes: str = ""


# Thin cup (0.060 in wall) as in analysis.py: 65 g of bar per cup, 26.8 g (in 6063) of cup and plug, 15.9 g
# powder. In the 319 bar: 27.4 g of metal charged, 37.3 g of chips (calculation, analysis.cup_route()).
CUP = S["cup_route"]["thin (.060 in wall)"]
CUP_POWDER_SHARE = CUP["powder_g_per_cup"] / (CUP["powder_g_per_cup"] + CUP["metal_g_per_cup"])

ROUTES = {
    "solid": Route("solid", "Skull and >250 um shot re-charged (no special equipment)", ("k", "s"),
                   eta={"k": 0.92, "s": 0.85}, max_share=0.5,
                   now="yes: band saw, sieve, IPA, oven",
                   notes="Cut the skull below its dross cap into pieces under 20 mm; charge shot on top of the slugs"),
    "cups": Route("cups", "Oversize packed in thin cups bored from bar, chips re-charged loose", ("k", "s", "o", "c"),
                  eta={"k": 0.92, "s": 0.85, "o": 0.70, "c": 0.75}, max_share=CUP_POWDER_SHARE,
                  bar_per_g=CUP["bar_g_per_cup"] / CUP["metal_g_per_cup"],
                  now="yes: lathe (done Oct 2)",
                  notes="Each cup carries 15.9 g of powder and turns 37.3 g of bar into chips"),
    "foil": Route("foil", "Oversize sealed in vented Al-foil packets, shot and chips loose", ("k", "s", "o", "c"),
                  eta={"k": 0.92, "s": 0.85, "o": 0.60, "c": 0.75}, max_share=0.5,
                  now="yes: degreased 1xxx foil, oven",
                  notes="Packets go on top of the slugs and drop into the pool; loose powder couples poorly"),
    "pellets": Route("pellets", "Oversize and chips cold-pressed into pellets and pucks", ("k", "s", "o", "c"),
                     eta={"k": 0.92, "s": 0.85, "o": 0.80, "c": 0.85}, max_share=0.5,
                     now="needs a hydraulic press and a 16-19 mm die (not checked at BYU)",
                     notes="Pressed dry, no die lubricant; pellets dried before charging"),
}


# Hands-on time (estimates): an Al run takes about 1 h hands-on (README §2), sieving and weighing every cut about
# 0.75 h more; preparing revert depends on the route.
RUN_H = 1.0 + 0.75
PREP_MIN_PER_G = {"pellets": 1.5 / 12.0,   # one 12 g pellet a 1.5 min press cycle, die filled by hand
                  "cups": 40.0 / CUP["powder_g_per_cup"],  # about 40 min per cup-and-plug set (issue 250, never timed)
                  "foil": 3.0 / 50.0,       # a 50 g vented packet
                  "solid": 0.0}
SKULL_MIN_PER_RUN = 10.0  # cut below the dross cap, saw to <20 mm, IPA


# ------------------------------------------------------------------------------------------------
# 4. Campaign simulation
# ------------------------------------------------------------------------------------------------
@dataclass
class Lot:
    g: float = 0.0
    o_ppm: float = 0.0      # oxygen the stream carries, ppm by mass
    passes: float = 0.0     # mass-weighted mean number of melts it has been through

    def add(self, g: float, o_ppm: float, passes: float) -> None:
        if g <= 0:
            return
        self.o_ppm = (self.g * self.o_ppm + g * o_ppm) / (self.g + g)
        self.passes = (self.g * self.passes + g * passes) / (self.g + g)
        self.g += g

    def take(self, g: float) -> float:
        g = min(g, self.g)
        self.g -= g
        return g


@dataclass
class Params:
    film_nm: float = FILM_NM["central"]
    phi: float = 0.5          # share of charged oxide that reaches the powder (estimate; 0.25-1.0)
    o2_ppm: float = 50.0      # chamber O2 during the pour (AMAZEMET's trainer: best 40-50 ppm)
    flight_bound: bool = False
    o_cap_ppm: float = 1000.0  # 15-63 um powder: SAE AMS7018 class A (AlSi10Mg, 20-63 um) allows 0.10 wt % O
    max_runs: int = 400
    all_revert_tail: bool = False  # once the bar is used up, allow charges of revert alone (untested; test plan R3)
    moisture: str | None = None    # override the route's revert moisture ("dried" or "as stored")


def stream_surface_ppm(stream: str, p: Params, atomized_g: float) -> float:
    """Oxygen a stream picks up at its own surface when it is made (film plus in-flight), ppm."""
    fl = inflight_ppm(p.o2_ppm, atomized_g, p.flight_bound)
    if stream == "y":
        return film_ppm(D32_UM["in_range_15_63"], p.film_nm) + fl
    if stream == "o":
        return film_ppm(D32_UM["oversize_63_250"], p.film_nm) + fl
    if stream == "s":
        return film_ppm(D32_UM["shot_gt250"], p.film_nm) + fl
    if stream == "f":
        return film_ppm(D32_UM["fines_lt15"], p.film_nm) + fl
    if stream == "k":
        return O_SKULL_EXTRA_PPM
    raise KeyError(stream)


MIN_CHARGE_G = 90.0  # the last charge may be short (README §2 rounds 16.3 charges up to 17 runs)
FULL_CHARGE_G = 250.0  # SOP's lower bound for an Al charge; the "worst run" is taken over charges at least this big


def compose(inv: dict, fresh: float, route: Route | None, frac: float, tail_ok: bool = False) -> dict:
    """Plan one charge: revert first (scaled by frac, 0..1), then fresh bar.

    Solid metal (fresh bar slugs, skull pieces sawn under 20 mm, cup walls) couples to the 7 kHz field; loose or
    packed revert (shot, chips, oversize in packets or pellets) has to fall into a pool that the solid metal makes.
    So in every charge the loose revert is at most the route's share of the charge and at most the solid metal
    under it (recycling.md §2: "at least half a charge of solid slugs"). Shot and chips go in before the oversize:
    they carry less oxide and recover better. With tail_ok, once the bar is used up, revert may fill a charge on its
    own once the bar left can't make the solid half (untested; the test plan's R3 is such a charge). Cups are bored
    from bar, so they stop with the bar."""
    take = {"k": 0.0, "s": 0.0, "o": 0.0, "c": 0.0, "bar": 0.0, "cupmetal": 0.0, "cupbar": 0.0, "chips_made": 0.0}
    room = CHARGE_G
    tail = tail_ok and fresh < 0.5 * CHARGE_G  # the bar can no longer make the solid half of a charge
    if route is not None and frac > 0:
        if "k" in route.streams:
            take["k"] = min(inv["k"].g, frac * (1.0 if tail else 0.5) * CHARGE_G, room)
            room -= take["k"]
        powder_room = (1.0 if tail else route.max_share) * CHARGE_G * frac
        # cups (wall plus powder) have their own room, the powder share of a cup (2.5 cups, 40 g of oversize, per
        # charge); loose shot and chips then get the same half-charge room as in the other routes
        cup_room = route.max_share * CHARGE_G * frac if route.key == "cups" else 0.0
        if route.key == "cups":
            powder_room = (1.0 if tail else 0.5) * CHARGE_G * frac
        order = ("o", "s", "c") if route.key == "cups" else ("s", "c", "o")
        for st in order:
            is_cup = route.key == "cups" and st == "o"
            if st not in route.streams or inv[st].g <= 0 or room <= 0 or (cup_room if is_cup else powder_room) <= 0:
                continue
            g = min(inv[st].g, cup_room if is_cup else powder_room, room)
            if is_cup:
                # oversize rides in thin cups bored from fresh bar; the cup walls are solid metal, the chips go to
                # the chip stock
                per_cup = CUP["metal_g_per_cup"] + CUP["powder_g_per_cup"]
                cups = min(g / CUP["powder_g_per_cup"], (fresh - take["cupbar"]) / CUP["bar_g_per_cup"],
                           room / per_cup, cup_room / per_cup)
                if cups <= 0:
                    continue
                g = cups * CUP["powder_g_per_cup"]
                take["cupbar"] += cups * CUP["bar_g_per_cup"]
                take["cupmetal"] += cups * CUP["metal_g_per_cup"]
                take["chips_made"] += cups * CUP["chips_g_per_cup"]
                room -= cups * CUP["metal_g_per_cup"] + g
                take[st] = g
                continue
            else:
                if not tail:  # loose revert needs at least its own mass of solid metal under it
                    solid = max(0.0, fresh - take["cupbar"]) + take["k"] + take["cupmetal"]
                    loose = take["s"] + take["c"] + (take["o"] if route.key != "cups" else 0.0)
                    g = min(g, max(0.0, solid - loose))
                if g <= 0:
                    continue
            take[st] = g
            room -= g
            powder_room -= g
    take["bar"] = max(0.0, min(fresh - take["cupbar"], room))
    return take


def melt_of(take: dict, inv: dict, route: Route | None, p: Params) -> tuple[float, float, int, float]:
    """Melt mass, its oxygen (ppm), the mean number of melts its metal has seen, and the mass lost on charging."""
    moist = MOISTURE_PPM[p.moisture or route.moisture] if route else 0.0
    melt_g = melt_ox = lost = pass_sum = 0.0
    for st in ("bar", "cupmetal", "k", "s", "o", "c"):
        g = take[st]
        if g <= 0:
            continue
        if st in ("bar", "cupmetal"):
            eta, ph, o, n = 1.0, p.phi, O_BAR_PPM, 0
        else:
            eta, ph, o, n = route.eta[st], p.phi, inv[st].o_ppm, inv[st].passes
            o += moist * 16 / 18 if st in ("s", "o", "c") else 0.0
        melt_g += eta * g
        melt_ox += eta * g * ph * o
        lost += (1 - eta) * g
        pass_sum += eta * g * (n + 1)
    return melt_g, (melt_ox / melt_g if melt_g else 0.0), (pass_sum / melt_g if melt_g else 1.0), lost


def campaign(split: Split, route: Route | None, p: Params, bar_g: float = BAR_G) -> dict:
    """Run charges until the bar is used up and no revert can still be charged under the O cap. When a charge
    would put the 15-63 um powder over the cap, its revert share is halved (diluted with bar) until it fits."""
    fresh = bar_g * (1 - CUT_LOSS)
    inv = {s: Lot() for s in ("k", "s", "o", "c")}
    prod_g = prod_o = prod_pass = lost = 0.0
    prepared_g = 0.0  # oversize, shot and chips put into pellets, cups or packets
    skull_runs = 0
    per_run = []
    while len(per_run) < p.max_runs:
        chosen = None
        for frac in (1.0, 0.5, 0.25, 0.125, 0.0):
            take = compose(inv, fresh, route, frac, p.all_revert_tail)
            total = take["bar"] + take["cupmetal"] + sum(take[s] for s in ("k", "s", "o", "c"))
            if total < MIN_CHARGE_G:
                continue
            melt_g, o_melt, passes, lost_c = melt_of(take, inv, route, p)
            atomized = melt_g * (split.y + split.o + split.s + split.f)
            o_ir = stream_surface_ppm("y", p, atomized) + o_melt
            if o_ir <= p.o_cap_ppm or frac == 0.0:
                chosen = (take, total, melt_g, o_melt, passes, lost_c, atomized, o_ir)
                break
        if chosen is None:
            break
        take, total, melt_g, o_melt, passes, lost_c, atomized, o_ir = chosen
        if o_ir > p.o_cap_ppm:  # bar alone is over the cap: nothing more can be made
            break
        for st in ("k", "s", "o", "c"):
            inv[st].take(take[st])
        prepared_g += take["o"] + (take["c"] if route is not None and route.key == "pellets" else 0.0)
        skull_runs += 1 if take["k"] > 0 else 0
        fresh -= take["bar"] + take["cupbar"]
        if take["chips_made"]:
            inv["c"].add(take["chips_made"], chip_film_ppm() + O_BAR_PPM, 0)  # cut from fresh bar
        lost += lost_c
        y_g = split.y * melt_g
        prod_o = (prod_g * prod_o + y_g * o_ir) / (prod_g + y_g)
        prod_pass = (prod_g * prod_pass + y_g * passes) / (prod_g + y_g)
        prod_g += y_g
        lost += (split.L + split.f) * melt_g
        for st, share in (("o", split.o), ("s", split.s), ("k", split.k)):
            if route is not None and st in route.streams:
                inv[st].add(share * melt_g, stream_surface_ppm(st, p, atomized) + o_melt, passes)
            else:
                lost += share * melt_g
        per_run.append({"run": len(per_run) + 1, "charge_g": round(total, 1), "bar_g": round(take["bar"], 1),
                        "revert_g": round(sum(take[s] for s in ("k", "s", "o", "c")), 1),
                        "o_melt_ppm": round(o_melt, 1), "o_in_range_ppm": round(o_ir, 1), "mean_pass": round(passes, 2),
                        "in_range_g": round(y_g, 1)})
    left = {st: round(inv[st].g, 1) for st in inv}
    left["bar"] = round(fresh, 1)
    prep_min = prepared_g * (PREP_MIN_PER_G[route.key] if route is not None else 0.0) + skull_runs * SKULL_MIN_PER_RUN
    hands_on_h = len(per_run) * RUN_H + prep_min / 60
    return {"in_range_g": prod_g, "o_in_range_ppm": prod_o, "runs": len(per_run), "left_g": left,
            "hands_on_h": hands_on_h, "prepared_g": prepared_g,
            "lost_g": lost, "per_run": per_run,
            "mean_pass": prod_pass,
            "max_o_run_ppm": max([r["o_in_range_ppm"] for r in per_run if r["charge_g"] >= FULL_CHARGE_G]
                                 or [r["o_in_range_ppm"] for r in per_run] or [0]),
            "max_o_short_ppm": max([r["o_in_range_ppm"] for r in per_run if r["charge_g"] < FULL_CHARGE_G] or [0]),
            "no_bar_runs": sum(1 for r in per_run if r["bar_g"] <= 0.5),
            "no_bar_in_range_g": sum(r["in_range_g"] for r in per_run if r["bar_g"] <= 0.5)}


def bar_for_target(split: Split, route: Route | None, p: Params, target_g: float = TARGET_G) -> tuple[float, dict]:
    lo, hi = 500.0, 200000.0
    if campaign(split, route, p, hi)["in_range_g"] < target_g:
        return float("inf"), {}
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if campaign(split, route, p, mid)["in_range_g"] >= target_g:
            hi = mid
        else:
            lo = mid
    return hi, campaign(split, route, p, hi)


def unlimited_loop(split: Split, route: Route) -> float:
    """Closed-form upper bound with no O cap, no run limit and all-revert charges allowed: y / (1 - r), r = sum of
    recycled shares x eta."""
    r = sum(getattr(split, st) * route.eta[st] for st in ("o", "s", "k") if st in route.streams)
    return split.y / (1 - r)


# ------------------------------------------------------------------------------------------------
# 5. Oxygen after N passes, by stream and route, with no fresh-bar dilution (worst case) and at a 30 % blend
# ------------------------------------------------------------------------------------------------
def o_after_passes(stream: str, p: Params, n_max: int = 8, blend: float = 1.0, split: Split | None = None,
                   moisture: str = "dried") -> list[float]:
    """15-63 um powder oxygen at pass 1..n_max when a share `blend` of each charge is the stream recycled from the
    previous pass (the rest fresh bar). Pass 1 is fresh bar only."""
    atomized = CHARGE_G * 0.9
    o_ir_surf = stream_surface_ppm("y", p, atomized)
    if stream == "c":
        surf = chip_film_ppm()
    else:
        surf = stream_surface_ppm(stream, p, atomized)
    extra = MOISTURE_PPM[moisture] * 16 / 18 if stream in ("o", "s", "c", "f") else 0.0
    o_melt = p.phi * O_BAR_PPM
    out = [o_ir_surf + o_melt]
    for _ in range(1, n_max):
        feed = surf + o_melt + extra if stream != "c" else surf + O_BAR_PPM + extra  # chips are cut from fresh bar
        o_melt = p.phi * (blend * feed + (1 - blend) * O_BAR_PPM)
        out.append(o_ir_surf + o_melt)
    return out


def pass_limit(series: list[float], cap: float) -> int | str:
    n = 0
    for v in series:
        if v <= cap:
            n += 1
        else:
            break
    if n == 0:
        return "first pass over"
    return f">{len(series) - 1}" if n == len(series) else n - 1  # re-melts allowed after the first pass


O_CASES = {  # oxygen parameter sets (estimates bracketing the unknowns; README "Oxygen per pass")
    "optimistic": Params(film_nm=FILM_NM["thin"], phi=0.25, o2_ppm=20.0),
    "central": Params(),
    "conservative": Params(phi=1.0),
    "pessimistic": Params(film_nm=FILM_NM["thick"], phi=1.0, o2_ppm=240.0, flight_bound=True),
}
O_CAPS = (500.0, 1000.0)
STREAM_NAMES = {"o": "63-250 um oversize", "s": ">250 um shot", "k": "skull (dross cap cut off)",
                "c": "dry chips", "f": "<15 um fines"}


def o_pass_table(n_max: int = 6) -> pd.DataFrame:
    rows = []
    for case, p in O_CASES.items():
        moist = "as stored" if case == "pessimistic" else "dried"
        for st, label in STREAM_NAMES.items():
            for blend in (1.0, 0.5):
                if st == "k":
                    # skull is solid metal: its oxygen is the melt's, plus a sawn surface
                    series = []
                    o_melt = p.phi * O_BAR_PPM
                    surf_ir = stream_surface_ppm("y", p, CHARGE_G * 0.9)
                    series.append(surf_ir + o_melt)
                    for _ in range(1, n_max):
                        o_melt = p.phi * (blend * (O_SKULL_EXTRA_PPM + o_melt) + (1 - blend) * O_BAR_PPM)
                        series.append(surf_ir + o_melt)
                else:
                    series = o_after_passes(st, p, n_max, blend, moisture=moist)
                row = {"case": case, "stream": label, "share_of_charge": blend,
                       **{f"pass_{i + 1}_ppm": round(v) for i, v in enumerate(series)}}
                for cap in O_CAPS:
                    row[f"remelts_under_{int(cap)}"] = pass_limit(series, cap)
                rows.append(row)
    return pd.DataFrame(rows)


def sensitivity(split_names=("mid", "tuned"), route_key: str = "pellets") -> pd.DataFrame:
    sp = splits()
    rows = []
    base = Params()
    variants = [("central", base, None)]
    for e in (0.6, 0.9):
        variants.append((f"eta_oversize={e}", base, e))
    for ph in (0.25, 1.0):
        variants.append((f"phi={ph}", replace(base, phi=ph), None))
    variants.append(("O2=20 ppm", replace(base, o2_ppm=20.0), None))
    variants.append(("O2=240 ppm, leak-fed (bound)", replace(base, o2_ppm=240.0, flight_bound=True), None))
    variants.append(("O cap 500 ppm", replace(base, o_cap_ppm=500.0), None))
    variants.append(("pessimistic O (revert as stored), cap 1000", replace(O_CASES["pessimistic"], moisture="as stored"),
                     None))
    variants.append(("all-revert charges once the bar is gone (untested)", replace(base, all_revert_tail=True), None))
    for name in split_names:
        for vname, p, e in variants:
            r = ROUTES[route_key]
            if e is not None:
                r = replace(r, eta={**r.eta, "o": e})
            c = campaign(sp[name], r, p)
            b, cb = bar_for_target(sp[name], r, p)
            rows.append({"estimate": name, "variant": vname, "kg_from_5kg": round(c["in_range_g"] / 1000, 2),
                         "runs": c["runs"], "o_ppm": round(c["o_in_range_ppm"]),
                         "max_run_o_ppm": round(c["max_o_run_ppm"]),
                         "bar_kg_for_3kg": round(b / 1000, 1) if math.isfinite(b) else None,
                         "runs_for_3kg": cb.get("runs")})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------
# 6. Markdown tables for README.md and recycling.md, written between <!-- BEGIN name --> / <!-- END name --> markers
# ------------------------------------------------------------------------------------------------
NAMES = {"low": "Low", "mid": "Mid", "tuned": "Tuned setup", "high": "High"}
ORDER = ("low", "mid", "tuned", "high")


def md_tables(loop: pd.DataFrame, opt: pd.DataFrame, sens: pd.DataFrame, sp: dict) -> dict[str, str]:
    t = loop.set_index("estimate")
    out = {}
    rows = ["| Estimate | 15–63 µm per pass | From 5 kg of bar: one pass | Loop, foil packets (lab can do now) | "
            "Loop, pressed pellets (needs a press) | Pellets, plus all-revert charges once the bar is gone (untested) | "
            "Bar for 3 kg: one pass / foil / pellets / all-revert | O in the 15–63 µm powder: one pass / pellet loop |",
            "|---|---|---|---|---|---|---|---|"]
    for e in ORDER:
        r = t.loc[e]
        rows.append(f"| {NAMES[e]} | **{100 * r.y_15_63:.0f} %** | {r.one_pass_kg_from_5kg:.2f} kg, {r.one_pass_runs:.0f} runs | "
                    f"{r.foil_kg_from_5kg:.2f} kg, {r.foil_runs:.0f} runs | **{r.pellets_kg_from_5kg:.2f} kg**, "
                    f"{r.pellets_runs:.0f} runs | {r.pellets_tail_kg_from_5kg:.2f} kg, {r.pellets_tail_runs:.0f} runs | "
                    f"{r.one_pass_bar_kg_for_3kg:.0f} / {r.foil_bar_kg_for_3kg:.1f} / {r.pellets_bar_kg_for_3kg:.1f} / "
                    f"{r.pellets_tail_bar_kg_for_3kg:.1f} kg | {r.one_pass_o_ppm:.0f} / {r.pellets_o_ppm:.0f} ppm |")
    out["yield_side"] = "\n".join(rows)
    rows = ["| Estimate | 15–63 µm per pass | One pass | Skull and shot re-charged | + oversize in cups | "
            "+ oversize in foil packets | + oversize pressed into pellets | Pellets, plus all-revert charges (untested) |",
            "|---|---|---|---|---|---|---|---|"]
    for e in ORDER:
        r = t.loc[e]
        cell = lambda k: f"{r[k + '_kg_from_5kg']:.2f} kg, {r[k + '_runs']:.0f} runs"  # noqa: E731
        rows.append(f"| {NAMES[e]} | {100 * r.y_15_63:.0f} % | {r.one_pass_kg_from_5kg:.2f} kg, {r.one_pass_runs:.0f} runs | "
                    f"{cell('solid')} | {cell('cups')} | {cell('foil')} | **{r.pellets_kg_from_5kg:.2f} kg**, "
                    f"{r.pellets_runs:.0f} runs | {cell('pellets_tail')} |")
    out["loop_5kg"] = "\n".join(rows)
    rows = ["| Estimate | One pass | Skull and shot re-charged | + oversize in foil packets | + oversize pressed into pellets | "
            "Pellets, plus all-revert charges (untested) | O in the 3 kg: one pass / foil / pellets / all-revert (ppm) |",
            "|---|---|---|---|---|---|---|"]
    for e in ORDER:
        r = t.loc[e]
        cell = lambda k: (f"{r[k + '_bar_kg_for_3kg']:.1f} kg, {r[k + '_runs_for_3kg']:.0f} runs, "  # noqa: E731
                          f"{r[k + '_hands_on_h_for_3kg']:.0f} h")
        rows.append(f"| {NAMES[e]} | {r.one_pass_bar_kg_for_3kg:.0f} kg, {r.one_pass_runs_for_3kg:.0f} runs, "
                    f"{r.one_pass_hands_on_h_for_3kg:.0f} h | {cell('solid')} | {cell('foil')} | **{cell('pellets')}** | "
                    f"{cell('pellets_tail')} | {r.one_pass_o_ppm:.0f} / {r.foil_o_ppm_for_3kg:.0f} / "
                    f"{r.pellets_o_ppm_for_3kg:.0f} / {r.pellets_tail_o_ppm_for_3kg:.0f} |")
    out["loop_3kg"] = "\n".join(rows)
    rows = ["| Estimate | One pass | Pellet loop: average / worst full charge | Mean melts per gram | "
            "With all-revert charges: average / worst full charge | Mean melts per gram |", "|---|---|---|---|---|---|"]
    for e in ORDER:
        r = t.loc[e]
        rows.append(f"| {NAMES[e]} | {r.one_pass_o_ppm:.0f} | {r.pellets_o_ppm:.0f} / {r.pellets_max_run_o_ppm:.0f} | "
                    f"{r.pellets_mean_pass:.1f} | {r.pellets_tail_o_ppm:.0f} / {r.pellets_tail_max_run_o_ppm:.0f} | "
                    f"{r.pellets_tail_mean_pass:.1f} |")
    out["loop_oxygen"] = "\n".join(rows)
    rows = ["| Estimate | One pass | Skull and shot re-charged | + oversize in cups | + oversize in foil packets | "
            "+ oversize pressed into pellets | Pellets, plus all-revert charges (untested) |", "|---|---|---|---|---|---|---|"]
    for e in ORDER:
        r = t.loc[e]
        cell = lambda k: f"{r[k + '_o_ppm']:.0f} / {r[k + '_max_run_o_ppm']:.0f}, {r[k + '_mean_pass']:.1f} melts"  # noqa: E731
        rows.append(f"| {NAMES[e]} | {r.one_pass_o_ppm:.0f}, 1 melt | {cell('solid')} | {cell('cups')} | {cell('foil')} | "
                    f"{cell('pellets')} | {cell('pellets_tail')} |")
    out["loop_o_routes"] = "\n".join(rows)
    rows = ["| Estimate | y: 15–63 µm | o: 63–250 µm | s: >250 µm shot | f: <15 µm | k: skull | L: lost | Basis |",
            "|---|---|---|---|---|---|---|---|"]
    for e in ORDER:
        s = sp[e]
        rows.append(f"| {NAMES[e]} | {100 * s.y:.1f} % | {100 * s.o:.1f} % | {100 * s.s:.1f} % | {100 * s.f:.1f} % | "
                    f"{100 * s.k:.1f} % | {100 * s.L:.1f} % | {s.basis.replace(' um', ' µm')} |")
    out["splits"] = "\n".join(rows)
    short = {"63-250 um oversize": "63–250 µm oversize", ">250 um shot": ">250 µm shot",
             "skull (dross cap cut off)": "Skull, dross cap cut off", "dry chips": "Dry chips",
             "<15 um fines": "<15 µm fines"}
    rows = ["| Stream re-charged | Share of each charge | Central: melts 1 / 2 / 3 / 6 (ppm) | Re-melts under 500 / 1,000 | "
            "All oxide carried: melts 1 / 2 / 3 / 6 | Re-melts under 500 / 1,000 | Pessimistic: melts 1 / 2 | "
            "Re-melts under 1,000 |", "|---|---|---|---|---|---|---|---|"]
    for st in short:
        for share in (1.0, 0.5):
            g = {c: opt[(opt.case == c) & (opt.stream == st) & (opt.share_of_charge == share)].iloc[0]
                 for c in ("central", "conservative", "pessimistic")}
            seq = lambda r: f"{r.pass_1_ppm} / {r.pass_2_ppm} / {r.pass_3_ppm} / {r.pass_6_ppm}"  # noqa: E731
            rows.append(f"| {short[st]} | {100 * share:.0f} % | {seq(g['central'])} | "
                        f"{g['central'].remelts_under_500} / {g['central'].remelts_under_1000} | {seq(g['conservative'])} | "
                        f"{g['conservative'].remelts_under_500} / {g['conservative'].remelts_under_1000} | "
                        f"{g['pessimistic'].pass_1_ppm} / {g['pessimistic'].pass_2_ppm} | "
                        f"{g['pessimistic'].remelts_under_1000} |")
    out["o_passes"] = "\n".join(rows)
    rows = ["| Stream charged again (central case) | Share of each charge | O in the 15–63 µm powder, melts 1 / 2 / 3 / 6 (ppm) | "
            "Re-melts under 500 ppm | Under 1,000 ppm |", "|---|---|---|---|---|"]
    for st, share in (("63-250 um oversize", 1.0), ("63-250 um oversize", 0.5), (">250 um shot", 1.0),
                      ("skull (dross cap cut off)", 1.0), ("dry chips", 1.0), ("<15 um fines", 1.0), ("<15 um fines", 0.5)):
        r = opt[(opt.case == "central") & (opt.stream == st) & (opt.share_of_charge == share)].iloc[0]
        rows.append(f"| {short[st]} | {100 * share:.0f} % | {r.pass_1_ppm} / {r.pass_2_ppm} / {r.pass_3_ppm} / {r.pass_6_ppm} | "
                    f"{r.remelts_under_500} | {r.remelts_under_1000} |")
    out["o_short"] = "\n".join(rows)
    rows = ["| Estimate | Change from the central case | 15–63 µm from 5 kg | Runs | O, average / worst full charge (ppm) | "
            "Bar for 3 kg | Runs for 3 kg |", "|---|---|---|---|---|---|---|"]
    for _, r in sens.iterrows():
        b = f"{r.bar_kg_for_3kg:.1f} kg" if pd.notna(r.bar_kg_for_3kg) else "not reached"
        n3 = f"{r.runs_for_3kg:.0f}" if pd.notna(r.runs_for_3kg) else "–"
        rows.append(f"| {NAMES[r.estimate]} | {r.variant} | {r.kg_from_5kg:.2f} kg | {r.runs:.0f} | "
                    f"{r.o_ppm:.0f} / {r.max_run_o_ppm:.0f} | {b} | {n3} |")
    out["sensitivity"] = "\n".join(rows)
    return out


def write_md(tables: dict[str, str]) -> None:
    import re
    for doc in (HERE.parent / "README.md", HERE.parent / "recycling.md"):
        if not doc.exists():
            continue
        txt = doc.read_text()
        for name, body in tables.items():
            pat = re.compile(rf"(<!-- BEGIN {name} -->\n)(?:.*?\n)?(<!-- END {name} -->)", re.S)
            txt = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), txt)
        doc.write_text(txt)


def main() -> None:
    sp = splits()
    base = Params()
    rows = []
    for name in ("low", "mid", "high", "tuned"):
        s = sp[name]
        one = campaign(s, None, base)
        one_bar, one_c = bar_for_target(s, None, base)
        row = {"estimate": name, "y_15_63": s.y, "o_63_250": s.o, "s_gt250": s.s, "f_lt15": s.f, "k_skull": s.k,
               "L_lost": s.L,
               "one_pass_kg_from_5kg": round(one["in_range_g"] / 1000, 2),
               "one_pass_pct_of_bar": round(100 * one["in_range_g"] / BAR_G, 1), "one_pass_runs": one["runs"],
               "one_pass_bar_kg_for_3kg": round(one_bar / 1000, 1), "one_pass_runs_for_3kg": one_c.get("runs"),
               "one_pass_hands_on_h_for_3kg": round(one_c["hands_on_h"]),
               "one_pass_o_ppm": round(one["o_in_range_ppm"]),
               "one_pass_hands_on_h": round(one["hands_on_h"])}
        for rk in ("solid", "cups", "foil", "pellets", "pellets_tail"):
            r = ROUTES["pellets" if rk == "pellets_tail" else rk]
            pr = replace(base, all_revert_tail=True) if rk == "pellets_tail" else base
            c = campaign(s, r, pr)
            b, cb = bar_for_target(s, r, pr)
            row.update({
                f"{rk}_no_bar_runs": c["no_bar_runs"],
                f"{rk}_no_bar_kg": round(c["no_bar_in_range_g"] / 1000, 2),
                f"{rk}_max_short_run_o_ppm": round(c["max_o_short_ppm"]),
                f"{rk}_left_g": c["left_g"],
                f"{rk}_kg_from_5kg": round(c["in_range_g"] / 1000, 2),
                f"{rk}_pct_of_bar": round(100 * c["in_range_g"] / BAR_G, 1),
                f"{rk}_runs": c["runs"],
                f"{rk}_o_ppm": round(c["o_in_range_ppm"]),
                f"{rk}_mean_pass": round(c["mean_pass"], 2),
                f"{rk}_max_run_o_ppm": round(c["max_o_run_ppm"]),
                f"{rk}_bar_kg_for_3kg": round(b / 1000, 1) if math.isfinite(b) else None,
                f"{rk}_runs_for_3kg": cb.get("runs"),
                f"{rk}_o_ppm_for_3kg": round(cb["o_in_range_ppm"]) if cb else None,
                f"{rk}_hands_on_h": round(c["hands_on_h"]),
                f"{rk}_hands_on_h_for_3kg": round(cb["hands_on_h"]) if cb else None,
            })
        row["pellets_unlimited_pct_of_bar"] = round(100 * unlimited_loop(s, ROUTES["pellets"]) * (1 - CUT_LOSS), 1)
        rows.append(row)
    loop = pd.DataFrame(rows)
    loop.to_csv(OUT / "recycle_loop.csv", index=False)
    opt = o_pass_table()
    opt.to_csv(OUT / "oxygen_per_pass.csv", index=False)
    sens = sensitivity()
    sens.to_csv(OUT / "recycle_sensitivity.csv", index=False)
    summary = {
        "params_central": {k: getattr(base, k) for k in ("film_nm", "phi", "o2_ppm", "flight_bound", "o_cap_ppm")},
        "film_ppm_by_class_central": {k: round(film_ppm(v, FILM_NM["central"])) for k, v in D32_UM.items()},
        "chip_film_ppm": round(chip_film_ppm()),
        "o2_240_leak_only_oversize": {  # central case except the chamber: 240 ppm O2 held up by a leak
            f"share_{share}": [round(v) for v in o_after_passes("o", replace(base, o2_ppm=240.0, flight_bound=True), 6,
                                                                share)] for share in (1.0, 0.5)},
        "inflight_ppm_at_o2": {str(o2): {"inventory": round(inflight_ppm(o2, CHARGE_G * 0.9)),
                                         "bound": round(inflight_ppm(o2, CHARGE_G * 0.9, True))}
                               for o2 in (20, 50, 100, 240, 352)},
        "splits": {k: v.__dict__ for k, v in sp.items()},
        "routes": {k: {"name": r.name, "eta": r.eta, "max_share": r.max_share, "now": r.now, "notes": r.notes}
                   for k, r in ROUTES.items()},
        "cup_powder_share": round(CUP_POWDER_SHARE, 3),
        "nab_scaled": nab_scaled_shares(),
        "tuned_scaled_lots": S["mid_estimate_working"]["tuned_lots_scaled_to_lang"],
        "tuned_powder_share": TUNED_POWDER_SHARE,
        "loop": loop.to_dict(orient="records"),
        "sensitivity": sens.to_dict(orient="records"),
        "example_runs_mid_pellets": campaign(sp["mid"], ROUTES["pellets"], base)["per_run"][:12],
    }
    (OUT / "recycle_summary.json").write_text(json.dumps(summary, indent=2, default=float))
    write_md(md_tables(loop, opt, sens, sp))
    pd.set_option("display.width", 250, "display.max_columns", 60)
    print(loop.T.to_string())
    print(opt[opt.case.isin(["central", "pessimistic"])].to_string(index=False))
    print(sens.to_string(index=False))


if __name__ == "__main__":
    main()
