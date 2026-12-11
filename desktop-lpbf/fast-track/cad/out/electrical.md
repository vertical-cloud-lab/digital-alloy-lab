# Electrical checks (#352)

Written by `python desktop-lpbf/fast-track/cad/ft_electrical.py check`. Currents at 115 VAC. The mains branch adds the PC's maximum input and the Zaber supply's; the laser has its own cord and is not counted. Cabinet temperature rise: its heat over 5.5 W/m2K on its six faces (IEC 60890's usual figure for painted steel, with no fan).

## S1

Mains: **6.2 A** at 115 VAC (HDR-150-15 3.2 A, PC (180 W supply, max input) 3.0 A). Cabinet: 27 W, **+4.0 K** over the room with every supply at the loads below.

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2181 | 2590 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1855 | 2248 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1255 | 1618 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1248 | 1611 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1241 | 1603 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |

+-15 V at 6 A over 2.25 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 6 of 6.

## S2

Mains: **6.3 A** at 115 VAC (SDR-240-24 0.06 A, HDR-150-15 3.2 A, PC (180 W supply, max input) 3.0 A). Cabinet: 28 W, **+4.1 K** over the room with every supply at the loads below.

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 0.27 A | 10.0 A | 3% | 0.6 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2181 | 2590 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1855 | 2248 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1255 | 1618 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1248 | 1611 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1241 | 1603 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |

+-15 V at 6 A over 2.25 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 7 of 7.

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
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2181 | 2590 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1855 | 2248 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1255 | 1618 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1248 | 1611 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1241 | 1603 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1195 | 1555 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |

+-15 V at 6 A over 2.25 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 8 of 8.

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
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2181 | 2590 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1855 | 2248 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1255 | 1618 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1248 | 1611 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1241 | 1603 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 599 | 928 | 2000 | 23.0 | 23.0 | 18.0 |

+-15 V at 6 A over 2.25 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 8 of 8.

## FT-1V

Mains: **15.3 A** at 115 VAC (SDR-240-24 0.76 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, LRS-350-24 5.39 A, PC (180 W supply, max input) 3.0 A, Zaber PS14S-48V37 2.5 A), 10.9 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 109 W, **+16.1 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 71 W, **+10.4 K** with the heaters at their held load (analysis/out/fea/thermal.md: 56.8 W total, steady).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 3.27 A | 10.0 A | 33% | 7.7 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| DDR-30G-12 | 1 | 1.0 A | 2.5 A | 40% | 2.0 W |
| LRS-350-24 | 1 | 12.5 A | 14.6 A | 86% | 40.9 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2196 | 2605 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1870 | 2263 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1270 | 1633 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1263 | 1626 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1256 | 1619 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 618 | 949 | 2000 | 23.0 | 23.0 | 18.0 |

+-15 V at 6 A over 2.26 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 8 of 8.

## FT-1 (bed d40)

Mains: **15.3 A** at 115 VAC (SDR-240-24 0.76 A, HDR-150-15 3.2 A, HDR-60-5 0.42 A, LRS-350-24 5.39 A, PC (180 W supply, max input) 3.0 A, Zaber PS14S-48V37 2.5 A), 10.9 A with the heaters held (over 12 A, the 80 % continuous limit of a 15 A branch: see the note at the end). Cabinet: 109 W, **+16.1 K** over the room with every supply at the loads below (every heater on, as in the warm-up); 71 W, **+10.4 K** with the heaters at their held load (analysis/out/fea/thermal.md: 56.8 W total, steady).

| Supply | Units | Load | Rated | Use | Loss in the cabinet |
|---|---|---|---|---|---|
| SDR-240-24 | 1 | 3.27 A | 10.0 A | 33% | 7.7 W |
| HDR-150-15 | 2 | 6.0 A | 9.5 A | 63% | 22.2 W |
| HDR-60-5 | 1 | 4.23 A | 6.5 A | 65% | 3.2 W |
| DDR-30G-12 | 1 | 1.0 A | 2.5 A | 40% | 2.0 W |
| LRS-350-24 | 1 | 12.5 A | 14.6 A | 86% | 40.9 W |

| Cable | Route | Needed (+5 %, +2 x 150) | Stock | Min bend drawn | Design radius | Maker's rule |
|---|---|---|---|---|---|---|
| XY2-100 cable, RTC4 SCAN HEAD (DB-25) to the head's DIGITAL IN (DB-25) | 2181 | 2590 | 3000 | 64.0 | 64.0 | 51.0 |
| +-15 V cable, the cabinet's HDR-150-15 pair to the head's POWER IN (DB | 1855 | 2248 | 3000 | 60.0 | 60.0 | 48.0 |
| Head cooling water in hose, Ø6 PU (L7) | 1255 | 1618 | 3000 | 30.0 | 30.0 | 24.0 |
| Head cooling water out hose, Ø6 PU (L7) | 1248 | 1611 | 3000 | 30.0 | 30.0 | 24.0 |
| Head purge air hose, Ø6 PU (L7) | 1241 | 1603 | 3000 | 30.0 | 30.0 | 24.0 |
| Laser control cable, RTC4 LASER (DE-9) to the laser's control socket ( | 1112 | 1468 | 2000 | 56.0 | 56.0 | 45.0 |
| Mains cord to the PC (IEC C13, 18 AWG) | 258 | 571 | 1800 | 38.0 | 38.0 | 30.4 |
| Mains cord into the cabinet (14 AWG SJOOW, 3 conductors) | 537 | 864 | 3000 | 53.0 | 53.0 | 42.0 |
| Ethernet, the PC to the Pi node (Cat 6 S/FTP patch cable) | 234 | 545 | 2000 | 24.0 | 24.0 | 24.0 |
| Interlock-station cable: E-stop (2 x NC + 1 NC to K1), key switch, RES | 1140 | 1497 | 2000 | 45.0 | 45.0 | 36.0 |
| Stack-light cable, 5 x 0.5 mm2 (red, amber, green, buzzer, 0 V) | 1047 | 1399 | 2000 | 30.0 | 30.0 | 24.0 |
| Laser interlock cable, the G9SE's outputs (13-14, 23-24) to the laser' | 1176 | 1535 | 3000 | 45.0 | 45.0 | 36.0 |
| Heater and thermocouple harness: 4 x 1.5 mm2 heater pairs + 2 type K p | 1194 | 1553 | 3000 | 66.0 | 66.0 | 66.0 |
| Well-block heater and TC cable, back-wall gland to the cabinet (H2) | 677 | 1011 | 3000 | 66.0 | 66.0 | 66.0 |
| Fan cable, 2 x 0.5 mm2 | 599 | 928 | 2000 | 23.0 | 23.0 | 18.0 |

+-15 V at 6 A over 2.25 m of 1.5 mm2: **0.33 V** drop each way (set the HDR-150-15s up by that much; they adjust 13.5 to 18 V).

Plugs with 30 mm free to pull them: 8 of 8.

## Mains: the 15 A branch

FT-0, FT-1, FT-1V, FT-1 (bed d40) peak at up to **15.3 A**, with every heater on in the warm-up and the PC and the Zaber supply at their nameplate maximum input. A load that runs 3 h or more may take only 80 % of its breaker (NEC 210.20(A)): 12 A on a 15 A branch. The warm-up lasts 10-15 min, and with the heaters held the branch carries at most 10.9 A, so this is a peak, not a continuous load. It still goes past the 15 A breaker's limit, so either:

- run the cabinet from a 20 A branch (NEMA 5-20), or
- give the Ø40 bed the HRP-600-24 as well. Its power factor is 0.99, against the LRS-350-24's 0.55 (it has no PFC), so it draws 2.3 A less for the same 300 W.
