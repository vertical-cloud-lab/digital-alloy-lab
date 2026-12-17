"""Per-part power dissipation of the scan controller board (issue 551): a load model, not a measurement.

Every number here is an ESTIMATE built from data-sheet typical values (supply currents, module efficiencies,
regulator ground currents) and the board's loads in ../../design/spec.md. Two cases:

- typical: scanning, 24.0 V in, the three 24 V status inputs on and the 3.3 V heartbeat toggling, the gate on half the time, DAC at mid-scale,
  the head's RS-422 receivers terminated in 120 ohm, no Ethernet module;
- max: 28.8 V on the three 24 V status inputs (24 V + 20 %), a 5 V heartbeat, the gate on all the time, DAC at full scale, 100 ohm terminations,
  the W5500 module fitted, the modules at the low end of their efficiency;
- max_noeth: the same without the W5500 module (the default build: J6 not fitted).

    python3 power_model.py      # prints the table, writes out/power.json
"""
from __future__ import annotations

import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def module_vout(v_nom, i, i_rated, span=0.12):
    """Unregulated isolated module (B05xxS-1WR3 class): ~v_nom at full load, rising ~12 % toward light load
    (estimate from Mornsun's load-regulation figure: <= 10-15 % from 10 % to 100 % load)."""
    f = min(max(i / i_rated, 0.05), 1.0)
    return v_nom * (1 + span * (1 - f))


def model(case="typical"):
    mx = case in ("max", "max_noeth")
    eth = case == "max"                            # the W5500 module on J6 (optional, not fitted by default)
    P, note = {}, {}

    def put(ref, w, why):
        P[ref] = P.get(ref, 0.0) + w
        note[ref] = (note.get(ref, "") + "; " if ref in note else "") + why

    # ---- HEAD domain: 4 active SP3485 drivers into the head's terminations -------------------------------------------
    RL = 100.0 if mx else 120.0
    vod = 2.3 if mx else 2.4                       # 3.3 V RS-485 driver into 100-120 ohm (data-sheet class)
    i_drv = vod / RL
    p_drv = 3.3 * i_drv - i_drv ** 2 * RL + 3.3 * 0.0005
    for r in ("U33", "U34", "U35", "U36"):
        put(r, p_drv, f"SP3485 driver, {i_drv * 1e3:.0f} mA into {RL:.0f} ohm (est.)")
    put("U37", 3.3 * 0.0005, "SP3485, Z driver unloaded (quiescent)")
    put("U38", 3.3 * 0.0005 + 3.3 * 0.00035, "SP3485 receiver + fail-safe bias")
    i_iso_h = 0.006 if mx else 0.005               # CA-IS3741 side 2 at 3.3 V, 4 ch at <= 4 Mbit/s (est.)
    put("U31", 3.3 * i_iso_h + 3.3 * 0.006, "CA-IS3741 both sides (est.)")
    put("U32", 3.3 * 0.002 * 2, "CA-IS3721 both sides (est.)")
    i_led_h = (3.3 - 2.0) / 1000
    i3v3h = 4 * i_drv + 0.0005 + 0.00085 + i_iso_h + 0.002 + i_led_h
    i_gnd_ams = 0.010 if mx else 0.005             # AMS1117 ground current: 5 mA typ, 10 mA max (data sheet)
    i_bleed = 5.2 / 1000
    i_ps1 = i3v3h + i_gnd_ams + i_bleed
    v5h = module_vout(5.0, i_ps1, 0.200)
    put("U30", (v5h - 3.3) * i3v3h + v5h * i_gnd_ams, f"AMS1117-3.3 from {v5h:.2f} V at {i3v3h * 1e3:.0f} mA")
    put("U30", 3.3 * i_led_h, "HEAD LED + resistor, lumped at U30 (nearby)")
    put("R18", v5h ** 2 / 1000, "1 k bleeder on +5V_H")
    eta1 = 0.68 if mx else 0.72                    # B0505S-1WR3 ~72-75 % at half load (data-sheet class)
    pout1 = v5h * i_ps1
    put("PS1", pout1 * (1 / eta1 - 1), f"B0505S-1WR3 loss at {pout1:.2f} W out, eta {eta1:.2f}")
    pin1 = pout1 / eta1

    # ---- LASER domain ------------------------------------------------------------------------------------------------
    i_6n = 0.013 if mx else 0.009                  # 6N137 output-side supply current (data sheet: 7-13 mA)
    i_pu_g = 0.005 * (1.0 if mx else 0.5)          # 1 k pull-up on U20's output, low while the gate is on
    i_pu_a = 0.005                                 # 1 k pull-up on U21's output, low while armed
    i_iso_l = 0.006 if mx else 0.005               # CA-IS3742 side 2 at 5 V (est.)
    i_dac = 0.0003 + 0.0001                        # DAC8551 + REF3025
    i_led_l = (5.0 - 2.0) / 2200
    i5vl = i_dac + i_iso_l + 2 * i_6n + i_pu_g + i_pu_a + i_led_l
    i_q78 = 0.006 if mx else 0.004                 # 78L05 quiescent (data sheet: 3.8 typ, 6 max)
    v_out_dac = 10.0 if mx else 5.0
    i_opa = 0.0012 + v_out_dac / 9090              # OPA197 Iq ~1.1 mA + 10 k || 100 k load
    duty = 1.0 if mx else 0.5
    i_gate = 0.0002 + duty * (12.0 / (100 + 2000))  # UCC27517 Iq + the laser's ~6 mA gate input (est. 2 k)
    i_led_g = duty * (12.0 - 2.0) / 4700
    i12 = i5vl + i_q78 + i_opa + i_gate + i_led_g
    v12 = module_vout(12.0, i12, 0.083)
    put("U22", (v12 - 5.0) * i5vl + v12 * i_q78, f"78L05 from {v12:.1f} V at {i5vl * 1e3:.0f} mA")
    p_led_opto = 3.3 * 0.010 - 150 * 0.010 ** 2            # LED + the driving gate's drop: 3.3 V x 10 mA less R12/R13
    put("U20", 5.0 * i_6n + duty * p_led_opto + 5.0 * i_pu_g, "6N137 (gate): output-side supply, its LED, its 1 k pull-up")
    put("U21", 5.0 * i_6n + p_led_opto + 5.0 * i_pu_a, "6N137 (arm): output-side supply, its LED, its 1 k pull-up")
    put("U23", 5.0 * i_iso_l + 3.3 * 0.004, "CA-IS3742 both sides (est.)")
    put("U24", 5.0 * 0.0003 + 5.0 * 0.0001, "DAC8551 + REF3025 (lumped)")
    put("U22", 5.0 * i_led_l, "LASER 5 V LED + resistor, lumped at U22 (nearby)")
    put("U26", v12 * 0.0012 + (v12 - v_out_dac) * (v_out_dac / 9090), "OPA197")
    put("U27", v12 * 0.0002 + 0.002 * duty, "UCC27517 (Iq + switching the gate cable, est.)")
    put("U27", v12 * i_led_g, "GATE_L LED + 4.7 k, lumped at U27 (nearby)")
    put("R34", duty * (12.0 / 2100) ** 2 * 100, "100 ohm gate series resistor")
    eta2 = 0.68 if mx else 0.72
    pout2 = v12 * i12
    put("PS2", pout2 * (1 / eta2 - 1), f"B0512S-1WR3 loss at {pout2:.2f} W out, eta {eta2:.2f}")
    pin2 = pout2 / eta2

    # ---- LOGIC: the Pico 2 and what hangs on its 3.3 V -----------------------------------------------------------------
    i_rp = 0.050 if mx else 0.035                  # RP2350 at 150 MHz, both cores, PIO + DMA (est.)
    i_side1 = 0.006 + 0.002 + 0.004                # isolators' side 1 (counted in their parts above)
    i_optoled = 0.010 * duty + 0.010               # gate and arm opto LEDs (counted in U20/U21; R12/R13 here)
    put("R12", 150 * 0.010 ** 2 * duty, "150 ohm, gate opto LED")
    put("R13", 150 * 0.010 ** 2, "150 ohm, arm opto LED")
    i_leds = 0.0013 * 2 + 0.0013 * duty
    i_pull = 4 * 0.00033
    i3v3 = i_rp + i_side1 + i_optoled + i_leds + i_pull
    eta_pico = 0.85                                # Pico 2's RT6150 buck-boost at ~70 mA (est.)
    p_vsys = 3.3 * i3v3 / eta_pico
    put("A1", 3.3 * i_rp + p_vsys * (1 - eta_pico), "Pico 2: RP2350 + its regulator's loss")
    put("D3", 0.3 * p_vsys / 5.0, "B5819W, +5V to VSYS")
    put("A1", 3.3 * (i_leds + i_pull), "LOGIC status LEDs and input pull-ups, lumped at A1 (est.)")
    p_eth = 0.0
    if eth:
        i_w = 0.132                                # W5500 module at 100 Mbit/s (data sheet ~132 mA)
        put("U2", (5.0 - 3.3) * i_w + 5.0 * 0.005, "AMS1117-3.3 for the W5500 module")
        put("J6", 3.3 * i_w, "W5500 module on its header (heats the box air)")
        p_eth = 5.0 * (i_w + 0.005)
    put("D4", 5.0 * (5.0 - 2.0) / 2200 * 0.6, "PWR LED + resistor")
    p5 = pin1 + pin2 + p_vsys + p_eth + 5.0 * (5.0 - 2.0) / 2200

    # ---- the buck and the 24 V entry ----------------------------------------------------------------------------------
    i5 = p5 / 5.0
    eta_b = 0.82 if mx else 0.84                   # LM5164 at 24 -> 5 V, 0.35-0.55 A, ~400 kHz (data-sheet curves, est.)
    loss_b = p5 * (1 / eta_b - 1)
    p_l = i5 ** 2 * 0.16 + 0.02                    # SWPA6045S330MT DCR ~0.16 ohm + core (est.)
    put("U1", loss_b - p_l, f"LM5164 at {i5:.2f} A out, eta {eta_b:.2f}")
    put("L1", p_l, "33 uH inductor")
    vin = 24.0
    i_in = (p5 + loss_b) / (vin - 0.4)
    put("D1", 0.40 * i_in, f"SS210 at {i_in * 1e3:.0f} mA")
    put("F1", 0.12 * i_in ** 2, "fuse")

    # ---- FIELD: the status inputs --------------------------------------------------------------------------------------
    # IN1-IN3: 24 V signals through 4.7 k + a green LED; IN4: the host's 3.3-5 V heartbeat through 470 ohm, no LED,
    # toggling (on half the time)
    vf = 28.8 if mx else 24.0
    i_f = (vf - 1.2 - 2.0) / 4700
    for k in (1, 2, 3):
        put(f"R4{k}", i_f ** 2 * 4700, f"4.7 k 1206 at {vf:.1f} V, {i_f * 1e3:.1f} mA")
        put(f"D4{k}", 2.0 * i_f, "input LED")
        put(f"U4{k}", 1.2 * i_f + 3.3 * 0.00033 * 0.2, "EL357N LED + transistor")
    vh = 5.0 if mx else 3.3
    i_h = (vh - 1.2) / 470
    put("R44", 0.5 * i_h ** 2 * 470, f"470 ohm 1206, heartbeat at {vh:.1f} V, {i_h * 1e3:.1f} mA half the time")
    put("U44", 0.5 * 1.2 * i_h + 3.3 * 0.00033 * 0.2, "EL357N LED + transistor (heartbeat)")
    total = sum(P.values())
    off_board = 4 * i_drv ** 2 * RL + duty * (12.0 / 2100) ** 2 * 2000 + v_out_dac ** 2 / 9090
    rails = dict(v5h=v5h, i_ps1=i_ps1, v12l=v12, i12=i12, i5vl=i5vl, i3v3h=i3v3h, i3v3=i3v3, p5_W=p5, i5_A=i5,
                 i_in_A=i_in, p_in_24V_J1_W=vin * i_in, p_off_board_W=off_board, buck_loss_W=loss_b,
                 balance_W=vin * i_in + sum(v for k, v in P.items() if k[:2] in ("R4", "D4", "U4") and len(k) == 3)
                 - off_board - total,
                 field_W=sum(v for k, v in P.items() if k[:2] in ("R4", "D4", "U4") and len(k) == 3))
    return dict(case=case, total_W=total, parts_W=P, notes=note, rails=rails,
                label="estimate (load model from data-sheet typical values)")


if __name__ == "__main__":
    out = {c: model(c) for c in ("typical", "max", "max_noeth")}
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "power.json").write_text(json.dumps(out, indent=1))
    for c, m in out.items():
        print(f"== {c}: total {m['total_W']:.2f} W (estimate)")
        for r, w in sorted(m["parts_W"].items(), key=lambda kv: -kv[1])[:14]:
            print(f"   {r:5s} {w * 1e3:7.1f} mW  {m['notes'][r]}")
        print("   rails:", {k: round(v, 3) for k, v in m["rails"].items()})
