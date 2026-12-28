"""How much water the atomizer's inside could be holding after weeks open to room air (#668).

Order-of-magnitude estimates, not measurements: every mass and area below is a stated guess (the machine's parts
have not been weighed or measured for this). The point is the ranking, which survives factor-of-several errors.

    python atomizer-restart/water_budget.py   # writes out/water_budget.md

Room air from airgradient_check.py: 24-28 C, RH 13-35 % (median 21 %), dew point at most 8 C.
"""

from pathlib import Path

N_A = 6.022e23
M_H2O = 18.015                       # g/mol
ML_PER_M2 = 1.0e19                   # one monolayer of water, ~1e15 molecules/cm^2
MG_PER_M2_PER_ML = ML_PER_M2 * M_H2O / N_A * 1e3   # ~0.30 mg/m^2

# (name, basis, low_mg, high_mg, does six weeks open change it?, note)
def reservoirs():
    steel_area = (0.5, 1.0)          # m^2: a 10-20 L chamber (the volume the collection-cup analysis assumed),
                                     # the cone, door, sonotrode, plate, catch bowl, and the furnace vessel
    steel_ml = (1, 10)               # monolayer equivalents per geometric m^2: ~1-2 on a flat oxide at 13-35 % RH,
                                     # times a roughness/oxide factor of 1-5
    insul_g = (50, 200)              # g of fiber or silica insulation around the crucible (side, top ring, bottom)
    insul_wt = (0.0002, 0.01)        # 0.02 % (bare ~3 um fibers, ~0.5 m^2/g, 1-2 monolayers) to 1 % (binder-rich
                                     # board or microporous silica)
    graphite_g = (200, 500)          # crucible, nozzle holder, seal, nut
    graphite_wt = (0.00002, 0.0002)  # hydrophobic; ~1 m^2/g with well under a monolayer at ~20 % RH
    bn_g = (1, 3)                    # sprayed coat on the crucible
    bn_wt = (0.01, 0.03)             # binder and boron oxide take up some water
    elast_g = (20, 100)              # door, furnace lid, KF, sonotrode and view-port seals
    elast_wt = (0.0005, 0.003)       # FKM / EPDM / silicone at low RH
    powder_g = (0, 10)               # leftover fines, if any (see README, leftover powder)
    powder_mg_per_g = (0.03, 0.3)    # 0.1-0.5 m^2/g, 1-2 monolayers
    return [
        ("Steel surfaces (chamber, cone, door, sonotrode, plate, catch bowl)",
         f"{steel_area[0]}-{steel_area[1]} m² × {steel_ml[0]}-{steel_ml[1]} monolayers",
         steel_area[0] * steel_ml[0] * MG_PER_M2_PER_ML, steel_area[1] * steel_ml[1] * MG_PER_M2_PER_ML,
         "No: reaches equilibrium with the room in minutes, and is vented to room air after every run anyway",
         "Rust needs RH near 60-80 %; it never passed 35 %"),
        ("Furnace insulation (fiber or silica)", f"{insul_g[0]}-{insul_g[1]} g × {insul_wt[0]*100:.2f}-{insul_wt[1]*100:.0f} wt%",
         insul_g[0] * insul_wt[0] * 1e3, insul_g[1] * insul_wt[1] * 1e3,
         "Little, if the furnace lid stayed shut: the open port reaches it only through the nozzle. "
         "It is opened to room air at every turnaround (to cool, then to rebuild)",
         "The largest and least certain store. Driving it off is what the 250 °C and 500 °C washes are for"),
        ("Graphite (crucible, nozzle holder, seal, nut)", f"{graphite_g[0]}-{graphite_g[1]} g × {graphite_wt[0]*100:.3f}-{graphite_wt[1]*100:.2f} wt%",
         graphite_g[0] * graphite_wt[0] * 1e3, graphite_g[1] * graphite_wt[1] * 1e3,
         "Same as the insulation", "Water left in it at 700 °C and up reacts: C + H₂O → CO + H₂"),
        ("O-rings and seals", f"{elast_g[0]}-{elast_g[1]} g × {elast_wt[0]*100:.2f}-{elast_wt[1]*100:.1f} wt%",
         elast_g[0] * elast_wt[0] * 1e3, elast_g[1] * elast_wt[1] * 1e3,
         "No: one face of every seal sees room air all the time; the water leaves over weeks, a steady background",
         "What matters is dust or a fiber on the KF face and the door seal: a leak"),
        ("BN coat on the crucible", f"{bn_g[0]}-{bn_g[1]} g × {bn_wt[0]*100:.0f}-{bn_wt[1]*100:.0f} wt%",
         bn_g[0] * bn_wt[0] * 1e3, bn_g[1] * bn_wt[1] * 1e3,
         "No, if the next run uses a freshly coated, dried crucible, as the SOP asks", "An uncured coat smokes at 500 °C"),
        ("Leftover powder", f"{powder_g[0]}-{powder_g[1]} g × {powder_mg_per_g[0]}-{powder_mg_per_g[1]} mg/g",
         powder_g[0] * powder_mg_per_g[0], powder_g[1] * powder_mg_per_g[1],
         "No for water. Its problems are fire and cross-contamination, not moisture", "See README, leftover powder"),
    ]


def fmt(mg):
    """Two significant figures, plain digits."""
    if mg == 0:
        return "0 mg"
    if mg >= 1000:
        return f"{mg / 1000:.2g} g"
    v = float(f"{mg:.2g}")
    return f"{v:g} mg"


def main():
    rows = reservoirs()
    air_mg = 15e-3 * 23.07 * 0.21 * 1e3          # water vapor in 15 L of room air at 25 C, RH 21 %
    # Dust carried in through the open port: 1-100 chamber volumes of room air a day (a guess for a 49 mm port
    # facing the floor) for 41 days, at the enclosure's median PM2.5 of 0.1 ug/m3.
    dust_ug = [n * 15e-3 * 41 * 0.1 for n in (1, 100)]
    L = ["# Water the inside could hold (`water_budget.py`)", "",
         f"One monolayer of water is about 10¹⁵ molecules/cm², {MG_PER_M2_PER_ML:.2f} mg per m². "
         "Every mass, area and uptake below is an estimate, not a measurement.", "",
         "| Where | Basis (estimated) | Water | Does six weeks open change it? | Note |", "|---|---|---|---|---|"]
    for name, basis, lo, hi, changed, note in sorted(rows, key=lambda r: -r[3]):
        L.append(f"| {name} | {basis} | {fmt(lo)} to {fmt(hi)} | {changed} | {note} |")
    tot_lo, tot_hi = sum(r[2] for r in rows), sum(r[3] for r in rows)
    L += ["", f"Total: about {fmt(tot_lo)} to {fmt(tot_hi)}. For scale, the 15 L of room air filling the chamber carries "
          f"about {air_mg:.0f} mg of water vapor, and the first pump-down takes out 98 % of it.", "",
          f"Dust carried in through the port: {dust_ug[0]:.2g}–{dust_ug[1]:.2g} µg of fine dust (1–100 chamber volumes "
          "of air a day, a guess, for 41 days at the enclosure's median PM2.5 of 0.1 µg/m³). Lint, hair and insects "
          "aren't in that number: look for them."]
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    (out / "water_budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
