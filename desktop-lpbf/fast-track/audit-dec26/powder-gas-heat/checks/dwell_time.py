#!/usr/bin/env python3
"""T3 three-bar build time with the supervisor's dwell rule as it is configured.

Written for the comparison with the earlier reviews: the assumptions audit's recompute R14 gives 18.5 h (7.3-62 h)
for "block at set point, +5 K band"; the thermal FE gives 5.5-11.0 h for a +10 K band on the blanks' mean; the
ablation's run of the supervisor's simulator gives 8.35 h at absorptivity 0.45. This is my own two-mass model. It
imports nothing from the repo.

Inputs and where they were read (PR 294 499a3a4 unless noted):
- plate stack 404 J/K, block 616 J/K, plate-to-block 2.0 W/K, plate loss 31.3 W and block loss 77.2 W at 200 C over
  165 K to 35 C box air, heaters 200 W + 200 W: PR 510 bda5bdc control/ftctl/config.py:121-133 (from the thermal FE).
  My own flat-plate estimate of the top face's loss is 20-23 W (heat_checks.py section 6: 17.5 W by the sheet and 3-5 W
  of radiation; the FE has 23.1 W for the top and edges), so 31 W with the rod and the rest is plausible.
- 8,321 J delivered per layer, scan 34.3 s: analysis/out/fea/thermal_t3.md:95.
- recoat 11.8 s on the bought X-LSM150A (26 mm/s), 5.6 s on the X-LSM150B: PR 562 85ab455 build-modules/README.md.
- the rule: "next layer starts only when the plate is <= setpoint + this", dwell_band_K 5.0, block_offset_K 0.0,
  dwell_max_s 600, absorptivity 0.45 (0.3-0.6): PR 510 bda5bdc control/ftctl/config.py:99-106.
- 367 layers (11 mm at 30 um).
"""

SET_C = 200.0
AIR_C = 35.0
C_PLATE = 404.0      # J/K
C_BLOCK = 616.0      # J/K
G_PB = 2.0           # W/K plate to block
K_PLATE = 31.3 / 165.0   # W/K plate to box air
K_BLOCK = 77.2 / 165.0   # W/K block to box air
HEATER_W = 200.0
E_LAYER_J = 8321.0
SCAN_S = 34.3
LAYERS = 367
DT = 0.1


def heater(set_c, t_c):
    """A tight proportional controller: full power 1 K below the set point, off at or above it."""
    return max(0.0, min(HEATER_W, (set_c - t_c) * HEATER_W))


def build(absorb, band_K, recoat_s, block_offset_K=0.0, g_pb=G_PB, plate_loss=True, layers=LAYERS,
          dwell_loss=1.0):
    """Returns (hours, mean layer s, mean dwell s, longest dwell s, peak plate C, peak block C).
    dwell_loss scales the plate's loss to the gas while the flow is low (in dwells)."""
    tp = SET_C
    tb = SET_C + block_offset_K
    kp = K_PLATE if plate_loss else 0.0
    t = 0.0
    dwell_total = 0.0
    dwell_max = 0.0
    peak_p = tp
    peak_b = tb
    p_laser = absorb * E_LAYER_J / SCAN_S

    def step(laser_w, kfac=1.0):
        nonlocal tp, tb, t, peak_p, peak_b
        q_pb = g_pb * (tp - tb)
        hp = heater(SET_C, tp) if plate_loss else heater(SET_C, tp) * 0.0
        hb = heater(SET_C + block_offset_K, tb)
        dtp = (laser_w + hp - q_pb - kfac * kp * (tp - AIR_C)) / C_PLATE
        dtb = (hb + q_pb - K_BLOCK * (tb - AIR_C)) / C_BLOCK
        tp += dtp * DT
        tb += dtb * DT
        t += DT
        peak_p = max(peak_p, tp)
        peak_b = max(peak_b, tb)

    for _ in range(layers):
        # the supervisor's rule: wait until the plate is at or under set point + band, then spread and scan
        d = 0.0
        while tp > SET_C + band_K and d < 3600.0:
            step(0.0, dwell_loss)
            d += DT
        dwell_total += d
        dwell_max = max(dwell_max, d)
        for _ in range(int(round(recoat_s / DT))):
            step(0.0)
        for _ in range(int(round(SCAN_S / DT))):
            step(p_laser)
    return t / 3600.0, t / layers, dwell_total / layers, dwell_max, peak_p, peak_b


def main():
    print("T3 three-bar build, 367 layers, 8,321 J delivered per layer, scan 34.3 s")
    print("Two-mass model: plate 404 J/K, block 616 J/K, gap 2.0 W/K, plate loss 31.3 W, block loss 77.2 W at 200 C")
    print()
    print("1. The supervisor's rule as configured (PR 510: +5 K on the plate at layer start, block at set point)")
    print("   stage      A     build h  layer s  dwell s  longest dwell s  peak plate C  peak block C")
    for name, recoat in (("X-LSM150A (bought, 11.8 s recoat)", 11.8), ("X-LSM150B (5.6 s recoat)", 5.6)):
        for a in (0.30, 0.45, 0.60):
            h, lay, dw, dmax, pp, pb = build(a, 5.0, recoat)
            print(f"   {name[:9]}  {a:.2f}  {h:7.1f}  {lay:7.1f}  {dw:7.1f}  {dmax:15.0f}  {pp:12.0f}  {pb:12.0f}")
    print("   no dwell: 367 x (34.3 + 11.8) s = %.1f h on the bought stage" % (LAYERS * (SCAN_S + 11.8) / 3600.0))
    print()
    print("2. Other settings, bought stage")
    print("   band K  block offset K  A     build h  layer s  dwell s")
    for band, off in ((10.0, 0.0), (5.0, -20.0), (10.0, -20.0)):
        for a in (0.30, 0.45, 0.60):
            h, lay, dw, dmax, pp, pb = build(a, band, 11.8, block_offset_K=off)
            print(f"   {band:5.0f}  {off:14.0f}  {a:.2f}  {h:7.1f}  {lay:7.1f}  {dw:7.1f}")
    print()
    print("3. Why R14's 18.5 h is too long: the same rule with the plate's own loss to the gas left out")
    print("   (R14 lumps everything into one conductance against the block temperature, 2.5 W/K expected)")
    print("   plate loss  gap W/K  A     build h  layer s  dwell s")
    for a in (0.30, 0.45, 0.60):
        h, lay, dw, dmax, pp, pb = build(a, 5.0, 11.8, g_pb=2.5, plate_loss=False)
        print(f"   left out    2.5      {a:.2f}  {h:7.1f}  {lay:7.1f}  {dw:7.1f}")
    for a in (0.30, 0.45, 0.60):
        h, lay, dw, dmax, pp, pb = build(a, 5.0, 11.8, g_pb=2.5, plate_loss=True)
        print(f"   counted     2.5      {a:.2f}  {h:7.1f}  {lay:7.1f}  {dw:7.1f}")
    print("   R14 took the absorbed heat as f x 0.87 x 255 W x 34.6 s (2.3/3.5/4.6 kJ); this script uses")
    print("   A x 8,321 J (2.5/3.7/5.0 kJ), so its heat is a little higher, not lower.")
    print()
    print("4. Sensitivity: the plate loses less to the gas in a dwell, because the cross-flow drops to 5 L/min there")
    print("   (my estimate: about 21 W of the 31 W leaves by the top face, 17.5 W of it carried by the 3 m/s sheet;")
    print("   still gas and radiation leave roughly 11 W of that, so the dwell loss is about two thirds of the")
    print("   full-flow loss; heat_checks.py section 6)")
    print("   dwell loss x  A     build h  layer s  dwell s  longest dwell s")
    for fac in (0.67, 0.50):
        for a in (0.30, 0.45, 0.60):
            h, lay, dw, dmax, pp, pb = build(a, 5.0, 11.8, dwell_loss=fac)
            print(f"   {fac:10.2f}  {a:.2f}  {h:7.1f}  {lay:7.1f}  {dw:7.1f}  {dmax:15.0f}")
    print()
    print("5. Argon for the whole build at the configured rule (bought stage, main flow through recoat,")
    print("   5 L/min in dwells as argon_low_in_dwell = True)")
    std = 0.8436 * 295.0 / 295.0   # box L at 85.6 kPa to std L at 101.325 kPa, same temperature
    for a in (0.30, 0.45, 0.60):
        h, lay, dw, dmax, pp, pb = build(a, 5.0, 11.8)
        full_min = LAYERS * (SCAN_S + 11.8) / 60.0
        dwell_min = LAYERS * dw / 60.0
        box_m3 = (full_min * 86.0 + dwell_min * 5.0) / 1000.0
        print(f"   A {a:.2f}: {full_min/60:.1f} h at 86 L/min + {dwell_min/60:.1f} h of dwell at 5 L/min = "
              f"{box_m3:.1f} m3 in the box = {box_m3*std:.1f} std m3 (build only; purge, heat-up and cool-down are extra)")


if __name__ == "__main__":
    main()
