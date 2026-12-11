# Electrical checks (#352)

Written by `python desktop-lpbf/fast-track/cad/ft_electrical.py check`. Currents at 115 VAC. The mains branch adds the PC's maximum input and the Zaber supply's; the laser has its own cord and is not counted. Cabinet temperature rise: its heat over 5.5 W/m2K on its six faces (IEC 60890's usual figure for painted steel, with no fan).

## S1

Mains: **6.2 A** at 115 VAC (HDR-150-15 3.2 A, PC (180 W supply, max input) 3.0 A). Cabinet: 27 W, **+4.0 K** over the room with every supply at the loads below.

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2048 | 2450 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1728 | 2115 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1560 | 1937 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1520 | 1896 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1564 | 1942 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |

+-15 V at 6 A over 2.12 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 5 of 6.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## S2

Mains: **6.3 A** at 115 VAC (SDR-240-24 0.06 A, HDR-150-15 3.2 A, PC (180 W supply, max input) 3.0 A). Cabinet: 28 W, **+4.1 K** over the room with every supply at the loads below.

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 0.27 A | 10.0 A | 3% | 0.6 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2048 | 2450 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1728 | 2115 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1560 | 1937 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1520 | 1896 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1564 | 1942 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Type K extension cable, window ring patch to the MCC 134 ch0 (C7) | 438 | 760 | 5000 | 20.0 | 20.0 | 16.0 |
| Type K extension cable, beam tube patch to the MCC 134 ch1 (C7) | 438 | 760 | 5000 | 20.0 | 20.0 | 16.0 |

+-15 V at 6 A over 2.12 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 8 of 9.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## FT-0

Mains: **12.3 A** at 115 VAC (SDR-240-24 0.34 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, LRS-350-24 5.39 A, PC (180 W supply, max input) 3.0 A), 8.0 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 100 W, **+14.7 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 64 W, **+9.4 K** with the heaters at their held load (analysis/out/fea/thermal.md: 56.8 W total, steady).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 1.46 A | 10.0 A | 15% | 3.5 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| LRS-350-24 | 1 | 12.5 A | 14.6 A | 86% | 40.9 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2048 | 2450 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1728 | 2115 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1560 | 1937 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1520 | 1896 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1564 | 1942 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1195 | 1555 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |
| Type K extension cable, window ring patch to the MCC 134 ch0 (C7) | 438 | 1276 | 5000 | 20.0 | 20.0 | 16.0 |
| Type K extension cable, beam tube patch to the MCC 134 ch1 (C7) | 438 | 1250 | 5000 | 20.0 | 20.0 | 16.0 |

- Type K extension cable, window ring patch to the MCC 134 ch0 (C7): 491 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).
- Type K extension cable, beam tube patch to the MCC 134 ch1 (C7): 466 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).

+-15 V at 6 A over 2.12 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 9 of 10.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## FT-1

Mains: **14.0 A** at 115 VAC (SDR-240-24 0.76 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, HRP-600-24 4.13 A, PC (180 W supply, max input) 3.0 A, Zaber PS14S-48V37 2.5 A), 10.8 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 139 W, **+20.4 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 79 W, **+11.6 K** with the heaters at their held load (analysis/out/fea/thermal_t3.md: 24.1 + 62.7 W at the end of the first hour, as drawn).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 3.27 A | 10.0 A | 33% | 7.7 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| DDR-30G-12 | 1 | 1.0 A | 2.5 A | 40% | 2.0 W |
| HRP-600-24 | 1 | 16.67 A | 27.0 A | 62% | 70.6 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2048 | 2450 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1728 | 2115 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1560 | 1937 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1520 | 1896 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1564 | 1942 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 599 | 928 | 2000 | 23.0 | 23.0 | 18.0 |
| Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC  | 1191 | 1514 | 1800 | 25.0 | 25.0 | 20.0 |
| Zaber AC cord, IEC C13 to NEMA 5-15P (C5) | 210 | 221 | 1800 | 38.0 | 38.0 | 30.4 |
| Type K extension cable, window ring patch to the MCC 134 ch0 (C7) | 438 | 1276 | 5000 | 20.0 | 20.0 | 16.0 |
| Type K extension cable, beam tube patch to the MCC 134 ch1 (C7) | 438 | 1250 | 5000 | 20.0 | 20.0 | 16.0 |

- Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC : 250 mm more counted (motion-powder's first 250 mm, from the terminal block), a made-up cord: 5 % slack, no ends to terminate.
- Zaber AC cord, IEC C13 to NEMA 5-15P (C5): a made-up cord: 5 % slack, no ends to terminate.
- Type K extension cable, window ring patch to the MCC 134 ch0 (C7): 491 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).
- Type K extension cable, beam tube patch to the MCC 134 ch1 (C7): 466 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).

+-15 V at 6 A over 2.12 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 9 of 10.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## FT-1V

Mains: **13.0 A** at 115 VAC (SDR-240-24 0.76 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, HRP-600-24 3.1 A, PC (180 W supply, max input) 3.0 A, Zaber PS14S-48V37 2.5 A), 10.5 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 121 W, **+17.8 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 73 W, **+10.8 K** with the heaters at their held load (analysis/out/fea/thermal.md: 56.8 W total, steady).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 3.27 A | 10.0 A | 33% | 7.7 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| DDR-30G-12 | 1 | 1.0 A | 2.5 A | 40% | 2.0 W |
| HRP-600-24 | 1 | 12.5 A | 27.0 A | 46% | 52.9 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2062 | 2466 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1743 | 2130 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1574 | 1953 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1535 | 1911 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1579 | 1958 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 618 | 949 | 2000 | 23.0 | 23.0 | 18.0 |
| Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC  | 1191 | 1514 | 1800 | 25.0 | 25.0 | 20.0 |
| Zaber AC cord, IEC C13 to NEMA 5-15P (C5) | 210 | 221 | 1800 | 38.0 | 38.0 | 30.4 |
| Type K extension cable, window ring patch to the MCC 134 ch0 (C7) | 539 | 1381 | 5000 | 20.0 | 20.0 | 16.0 |
| Type K extension cable, beam tube patch to the MCC 134 ch1 (C7) | 539 | 1355 | 5000 | 20.0 | 20.0 | 16.0 |

- Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC : 250 mm more counted (motion-powder's first 250 mm, from the terminal block), a made-up cord: 5 % slack, no ends to terminate.
- Zaber AC cord, IEC C13 to NEMA 5-15P (C5): a made-up cord: 5 % slack, no ends to terminate.
- Type K extension cable, window ring patch to the MCC 134 ch0 (C7): 491 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).
- Type K extension cable, beam tube patch to the MCC 134 ch1 (C7): 466 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).

+-15 V at 6 A over 2.13 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 9 of 10.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## FT-1 (bed d40)

Mains: **13.0 A** at 115 VAC (SDR-240-24 0.76 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, HRP-600-24 3.1 A, PC (180 W supply, max input) 3.0 A, Zaber PS14S-48V37 2.5 A), 10.5 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 121 W, **+17.8 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 73 W, **+10.8 K** with the heaters at their held load (analysis/out/fea/thermal.md: 56.8 W total, steady).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 3.27 A | 10.0 A | 33% | 7.7 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| DDR-30G-12 | 1 | 1.0 A | 2.5 A | 40% | 2.0 W |
| HRP-600-24 | 1 | 12.5 A | 27.0 A | 46% | 52.9 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2048 | 2450 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1728 | 2115 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1560 | 1937 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1520 | 1896 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1564 | 1942 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1120 | 1476 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 599 | 928 | 2000 | 23.0 | 23.0 | 18.0 |
| Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC  | 1191 | 1514 | 1800 | 25.0 | 25.0 | 20.0 |
| Zaber AC cord, IEC C13 to NEMA 5-15P (C5) | 210 | 221 | 1800 | 38.0 | 38.0 | 30.4 |
| Type K extension cable, window ring patch to the MCC 134 ch0 (C7) | 438 | 1276 | 5000 | 20.0 | 20.0 | 16.0 |
| Type K extension cable, beam tube patch to the MCC 134 ch1 (C7) | 438 | 1250 | 5000 | 20.0 | 20.0 | 16.0 |

- Zaber 48 V cord, on from motion-powder's part to the PS14S-48V37's DC : 250 mm more counted (motion-powder's first 250 mm, from the terminal block), a made-up cord: 5 % slack, no ends to terminate.
- Zaber AC cord, IEC C13 to NEMA 5-15P (C5): a made-up cord: 5 % slack, no ends to terminate.
- Type K extension cable, window ring patch to the MCC 134 ch0 (C7): 491 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).
- Type K extension cable, beam tube patch to the MCC 134 ch1 (C7): 466 mm more counted (inside the cabinet, gland to the MCC 134's terminals along the ducts).

+-15 V at 6 A over 2.12 m of 1.5 mm2: **0.31 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 9 of 10.
- +-15 V plug at the head (DB-9): Head-plate top flange on both cross-beams (MK-09) (1464 mm3)
  #364: POWER IN (DE-9) now faces -x at hb + 100.9, under MK-09's top flange (hb + 105 to 117). The plug (48.4 long) ends 7.6 mm short of the flange's 9 mm bridge (x = entrance face - 63 to - 72), and its hood (31.8 tall, to hb + 116.8) stands above the bridge's underside, so it comes 7.6 mm straight off: past its D's 6 mm engagement, so it unplugs, then lifts out up through the flange's slot. Clearing the full 30 mm is ft_model.py's (MK-09): the bridge 23 mm further -x (head_flange 60 -> 83), or POWER IN on a 90-degree hood with its cable up through the slot instead of under the bridge.

## Mains: the 15 A branch (#364: the HRP-600-24 for the Ø40 bed too)

With the LRS-350-24 on the Ø40 bed, FT-1V and FT-1 with the Ø40 bed peaked at 15.3 A in the warm-up (every heater on, the PC and the Zaber supply at their nameplate maximum input), past the 15 A breaker. The two ways out were a 20 A branch (NEMA 5-20) or the HRP-600-24 for the Ø40 bed as well. The HRP-600-24's power factor is 0.99 against the LRS-350-24's 0.55 (it has no PFC), so it draws 2.3 A less for the same 300 W. **Chosen: the HRP-600-24 in FT-1 (either bed) and FT-1V.** With it, every state's warm-up peak is under 15 A (at most 14.0 A) and its held load under 12 A (at most 10.8 A), 80 % of the breaker, NEC 210.20(A)'s limit for a continuous load (3 h or more; the warm-up lasts 10-15 min). So the machine stays on any standard 15 A, 120 V outlet (NEMA 5-15) with no facilities work at the bench, which a 20 A branch would need.

| State | Heater supply | Warm-up peak | Held |
|---|---|---|---|
| S1 | none | 6.2 A | 6.2 A |
| S2 | none | 6.3 A | 6.3 A |
| FT-0 | LRS-350-24 | 12.3 A | 8.0 A |
| FT-1 | HRP-600-24 | 14.0 A | 10.8 A |
| FT-1V | HRP-600-24 | 13.0 A | 10.5 A |
| FT-1 (bed d40) | HRP-600-24 | 13.0 A | 10.5 A |

FT-0 keeps the LRS-350-24: it has neither the Zaber supply nor the fan, and peaks at 12.3 A. The HRP-600-24 is the one FT-1's T3 bed already has, at the same place on the back panel (side-mounted under rail C), so the cabinet's layout doesn't change.
