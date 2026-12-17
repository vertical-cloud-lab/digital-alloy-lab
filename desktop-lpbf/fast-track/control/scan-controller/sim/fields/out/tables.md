### Candidate positions (simulated)

|  | position | B 60-180 Hz, µT | B 1-20 kHz edges, µT | B ≥ 20 kHz, µT | worst board margin, dB (no enclosure) | XY2-100 pair margin, dB | XY2-100 CM margin, dB | laser AOUT pickup | XY2-100 cable, m | laser cable, m |
|---|---|---|---|---|---|---|---|---|---|---|
| P1 | in the cabinet, rail B's free right end (beside the Pi node) | 31 | 7.8 | 0.87 | 72.6 (0-10 V output) | 79.7 | 62.7 | 101 uV | 2.44 | 1.7 |
| P2 | in the cabinet, back panel low right (by the mains terminals, rail D) | 7.7 | 24 | 0.25 | 74.7 (0-10 V output) | 81.4 | 64.4 | 53.1 uV | 2.26 | 1.53 |
| P3 | on the bench where the PC tower stood (under the cabinet, outside it) | 0.24 | 0.93 | 0.0053 | 104.6 (0-10 V output) | 83.2 | 66.1 | 16.9 uV | 2.42 | 1.35 |
| P4 | on the gantry's back cross-beam, by the scan head (shortest DB-25) | 0.15 | 0.3 | 0.0069 | 109.6 (0-10 V output) | 114.3 | 97.2 | 15.8 uV | 0.43 | 0.83 |

### Board nets (loop areas from the routed board, model)

| net | loop, mm2 | threshold, V | threshold basis | margin at P1, dB (no box) | margin at P3, dB (no box) | margin at P3, dB (in the 1590D) |
|---|---|---|---|---|---|---|
| RS-422 pair on the board (driver to DB-25) | 7.79 | 0.2 | RS-422 receiver threshold +-200 mV (TIA/EIA-422) | 94.1 | 126.1 | 149.1 |
| 0-10 V output (op-amp to J3) | 46.16 | 0.1 | 0.1 V = 1 % of the 0-10 V command (the laser reads 1-10 V as 10-100 %, spec.md) | 72.6 | 104.6 | 127.6 |
| Gate output (UCC27517 to J3) | 20.24 | 2.5 | the laser's gate is a 5-24 V CMOS input (spec.md); ~2.5 V threshold assumed (estimate) | 107.7 | 139.8 | 162.7 |
| Watchdog RC timing nodes (74LVC1G123: U10 frame, U12 firmware) | 2.26 | 0.013 | a 1 % shift of the trip time: ~13 mV on the RC ramp (tw 30 us and 5 ms, spec.md section 3; estimate) | 81.1 | 113.1 | 136.1 |
| Heartbeat line WD_HB (Pico to U12's B input) | 21.0 | 0.4 | Schmitt-input hysteresis, ~0.4 V at 3.3 V (estimate) | 91.5 | 123.5 | 146.5 |

### Sources (estimates unless the basis says otherwise)

| source | model | components (peak) | basis |
|---|---|---|---|
| Cabinet mains wiring, gland up the ducts to Q1 (inside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | 15.2 A, circuit B's peak load (control README), taken as rms; 3rd harmonic 50 % (estimate: the HDR-150s have no PFC); internal route estimated (not drawn in the CAD) |
| Cabinet mains cord, gland to the outlet (outside) | pair | 60 Hz 60 Hz, 21.496 A; 180 Hz (rectifier harmonics) 180 Hz, 10.748 A | as above; SJOOW 14 AWG cord, conductors ~4 mm apart (estimate) |
| Heater 24 V DC loop in the cabinet (HRP-600-24, K1/K2, SSRs) | pair | SSR edges (~100 us) 3200 Hz, 16.7 A; HRP-600 output ripple 100000 Hz, 0.05 A | 16.7 A, the T3 bed's 8 cartridges at 24 V (control README); SSR switching time ~100 us and ripple 0.1 A p-p (estimates) |
| Heater harness to the bed (2 runs, sleeved pairs) | pair | SSR edges (~100 us) 3200 Hz, 8.35 A; HRP-600 output ripple 100000 Hz, 0.025 A | 16.7 A split over the two runs (estimate); pairs not twisted, 5 mm apart in the sleeve (estimate) |
| +-15 V cable to the scan head (galvo current) | pair | galvo current steps (~100 us) 3200 Hz, 6 A | +-(15 + 1.5) V at up to 6 A peak (hurrySCAN 20/30 data sheet, ft_electrical.py); 100 us rise (estimate) |
| Zaber 48 V cord (stepper chopping ripple) | pair | chopper ripple 30000 Hz, 0.5 A | PS14S-48V37; 1 A p-p ripple at ~30 kHz on the supply cord (estimate; the drives are inside the stages) |
| Laser mains cord (240 V, 10 A label) | pair | 60 Hz 60 Hz, 14.1421 A; 180 Hz (rectifier harmonics) 180 Hz, 7.07107 A | IPG label 200-240 V 10 A (control README); cord route estimated |
| Chiller mains cord (17.4 A max) | pair | 60 Hz 60 Hz, 24.6073 A; 180 Hz (rectifier harmonics) 180 Hz, 4.92146 A | TEYU CW-6000DN on circuit C, 17.4 A max (control README); position assumed (the CAD has no chiller; its hoses end in front of the bench's right end) |
| HRP-600-24 heater supply (stray field) | dipole | switching 100000 Hz, 0.005 A m2 | dipole sized for ~1 uT at 0.1 m at 100 kHz (estimate) |
| SDR-240-24 control supply | dipole | switching 100000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (+15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-150-15 (-15 V) | dipole | switching 70000 Hz, 0.002 A m2 | estimate |
| HDR-60-5 (Pi supply) | dipole | switching 70000 Hz, 0.001 A m2 | estimate |
| K1/K2 contactor coils (switching) | dipole | coil turn-off (~5 ms) 30 Hz, 0.01 A m2 | leakage moment 0.01 A m^2 (estimate) |
| Laser's internal supply (outside its chassis) | dipole | switching 100000 Hz, 0.01 A m2; 60 Hz 60 Hz, 0.02 A m2 | ~1.4 kW in a steel 6U chassis; 0.01-0.02 A m^2 outside it (estimate) |
| Chiller compressor and fan (assumed position) | dipole | 60 Hz 60 Hz, 0.05 A m2 | 0.05 A m^2 (estimate); position assumed |
| Scan head's galvo motors and drivers | dipole | galvo steps 3200 Hz, 0.005 A m2 | estimate |

### Shielding effectiveness, magnetic near field, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 0.2 | 13.7 | 31.8 | 34.4 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 0.2 | 13.7 | 31.8 | 34.4 | 33.5 | 31.7 | 24.9 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 8.9 | 16.3 | 34.5 | 34.6 | 34.4 | 34.1 | 32 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 4.9 | 5.1 | 20.6 | 44.7 | 50 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 3b. Graphene PLA print, 3 mm | 0 | 0 | 0 | 0 | 0 | 1 | 8.2 | 11.2 | 5.3 |
| 3c. Electrifi print, 3 mm | 0 | 0 | 0 | 2.6 | 22.8 | 27.9 | 24.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Shielding effectiveness, electric near field, 0.1 m, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 139.8 | 115.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 148.3 | 123.9 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 142.2 | 117.7 | 91.7 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 135.4 | 111 | 85 | 71 | 45 | 35.5 | 21.6 | 11.3 | 2.4 |
| 3b. Graphene PLA print, 3 mm | 139.7 | 115.2 | 89.2 | 75.2 | 49.2 | 39.7 | 25.7 | 15.2 | 5.7 |
| 3c. Electrifi print, 3 mm | 139.8 | 115.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 24.1 | 5.6 | 0.4 | 0.1 | 0 | 0 | 0 | 0 | 0 |

### Shielding effectiveness, plane wave, dB (model, openings included)

| option | 60 Hz | 1 kHz | 20 kHz | 100 kHz | 2 MHz | 6 MHz | 30 MHz | 100 MHz | 300 MHz |
|---|---|---|---|---|---|---|---|---|---|
| 1a. Die-cast aluminum box (Hammond 1590), lid gasketed, grounded | 132.8 | 121.6 | 97.8 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 1a'. Same box, lid on its 4 screws only | 130.7 | 114.4 | 89.3 | 75.4 | 49.3 | 39.8 | 25.8 | 15.4 | 5.8 |
| 1b. Steel DIN-rail enclosure, 1 mm, grounded | 120.7 | 118 | 97.9 | 83.9 | 57.9 | 48.3 | 34.3 | 23.9 | 14.3 |
| 2. Plastic DIN housing + tin-plated steel can over the board | 108.8 | 106.3 | 91 | 77.7 | 51.7 | 42.2 | 28.2 | 17.7 | 8.2 |
| 3a. Conductive PLA print (Proto-pasta), 3 mm | 9.2 | 9.2 | 9.2 | 9.2 | 9.1 | 8.9 | 8 | 5.7 | 1.3 |
| 3b. Graphene PLA print, 3 mm | 39.6 | 39.6 | 39.5 | 39.4 | 37.1 | 33.7 | 24.2 | 14.8 | 5.7 |
| 3c. Electrifi print, 3 mm | 79.5 | 79.3 | 77.1 | 71.2 | 49.1 | 39.7 | 25.8 | 15.4 | 5.8 |
| 3d. ESD-safe PETG print, 3 mm | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Wall materials (published resistivity; SE is the wall alone, model)

| material | rho, ohm cm | R_s (3 mm or wall), ohm/sq | skin depth at 100 MHz, mm | plane wave at 100 MHz, dB | magnetic at 100 kHz, dB | magnetic at 60 Hz, dB | source |
|---|---|---|---|---|---|---|---|
| Conductive PLA (Proto-pasta), 3 mm print | 30 | 100 | 27.5664 | 9.2 | 0.0 | 0.0 | Proto-pasta: 15 ohm cm molded, 30 ohm cm printed along layers, 115 ohm cm across layers (vendor data, MatterHackers/Adafruit listings); 30 ohm cm used |
| Graphene PLA (Black Magic 3D), 3 mm print | 0.6 | 2 | 3.8985 | 39.6 | 0.0 | 0.0 | 0.6 ohm cm (company figure in press coverage; launch sheet 1 ohm cm); printed parts are usually worse than the filament (published studies) |
| Electrifi (copper-polyester), 3 mm print | 0.006 | 0.02 | 0.3898 | 119.6 | 2.8 | 0.0 | 0.006 ohm cm (retailer spec sheet); 0.001-0.1 ohm cm (Multi3D's own copy via Filament2Print), depending on print settings |
| ESD-safe PETG (3DXSTAT), 3 mm print | 3e+07 | 1e+08 | 27566.4448 | 0.0 | -0.0 | 0.0 | 3DXTech: 1e7-1e9 ohm surface resistance (vendor); 1e8 used. Static-dissipative, not a shield |
| Die-cast aluminum (Hammond 1590), 2.0 mm | 7.14e-06 | 3.57e-05 | 0.0135 | 300.0 | 72.6 | 0.41 | t: Hammond 1590 data sheet, wall ~0.08 in. (2 mm), 2.25-2.5 mm on some drawings (data sheet); sigma: 21-27 % IACS for A380/ADC12-type die-casting alloys (published range; Hammond names no grade), 25 % used (estimate) |

### GetDP check: 2D magnetodynamic FEM vs Kaden's cylinder formula

| section | wall | f, Hz | skin depth, mm | FEM, dB (simulated) | formula, dB (model) | FEM - formula, dB | elements |
|---|---|---|---|---|---|---|---|
| ring | al_diecast | 60 | 17.3652 | 0.82 | 0.86 | -0.03 | 21128 |
| ring | al_diecast | 1000 | 4.2536 | 17.72 | 17.89 | -0.18 | 21128 |
| ring | al_diecast | 20000 | 0.9511 | 46.4 | 46.63 | -0.23 | 22920 |
| ring | al_diecast | 100000 | 0.4254 | 75.77 | 76.07 | -0.3 | 27016 |
| ring | steel_din | 60 | 1.8757 | 7.75 | 7.83 | -0.08 | 21118 |
| ring | steel_din | 1000 | 0.4594 | 17.35 | 17.52 | -0.17 | 23166 |
| ring | steel_din | 20000 | 0.1027 | 88.22 | 88.59 | -0.37 | 286970 |
| ring | electrifi | 100000 | 12.3281 | 4.56 | 4.72 | -0.16 | 21380 |
| ring | electrifi | 2e+06 | 2.7566 | 28.96 | 29.21 | -0.26 | 21380 |
| rect (x) | al_diecast | 60 | 17.3652 | 0.35 | 0.57 | -0.22 | 15970 |
| rect (x) | al_diecast | 1000 | 4.2536 | 14.28 | 16.03 | -1.75 | 15970 |
| rect (x) | al_diecast | 20000 | 0.9511 | 42.91 | 44.71 | -1.81 | 18640 |
| rect (x) | al_diecast | 100000 | 0.4254 | 72.25 | 74.13 | -1.89 | 29926 |
| rect_y (y) | al_diecast | 60 | 17.3652 | 1.49 | 0.57 | 0.92 | 15970 |
| rect_y (y) | al_diecast | 1000 | 4.2536 | 25.08 | 16.03 | 9.05 | 15970 |
| rect_y (y) | al_diecast | 20000 | 0.9511 | 54.49 | 44.71 | 9.77 | 18640 |
| rect_y (y) | al_diecast | 100000 | 0.4254 | 83.99 | 74.13 | 9.86 | 29926 |

### Meep check: 1D FDTD plane wave through a 3 mm print

| material | f | FDTD, dB (simulated) | sheet formula, dB (model) |
|---|---|---|---|
| pla_protopasta | 100 MHz | 9.35 | 9.2 |
| pla_protopasta | 550 MHz | 9.39 | 9.2 |
| pla_protopasta | 1000 MHz | 9.39 | 9.21 |
| pla_graphene | 100 MHz | 39.82 | 39.64 |
| pla_graphene | 550 MHz | 41.85 | 41.36 |
| pla_graphene | 1000 MHz | 44.78 | 44.07 |

### Transient common mode on the XY2-100 cable, 1 m side by side (2D solve + lumped model)

| aggressor | cables | gap, mm | C to the live wire, pF/m | no braid, bound | no braid, short cable | braid, 50 mm pigtail | braid, 360 degrees | differential, 360 degrees (2 % imbalance) |
|---|---|---|---|---|---|---|---|---|
| EFT burst on a mains or relay line | on the frame | 0 | 21.181 | 483 V | 10.6 V | 149 V | 3.14 V | 62.9 mV |
| EFT burst on a mains or relay line | on the frame | 20 | 0.698 | 23.7 V | 439 mV | 4.91 V | 103 mV | 2.07 mV |
| EFT burst on a mains or relay line | on the frame | 50 | 0.051 | 1.82 V | 33.6 mV | 374 mV | 7.9 mV | 160 uV |
| EFT burst on a mains or relay line | on the frame | 100 | 0.001 | 35 mV | 600 uV | 7 mV | 200 uV | < 0.1 mV |
| EFT burst on a mains or relay line | 40 mm above | 0 | 26.934 | 1.38e+03 V | 14.7 V | 189 V | 3.98 V | 79.7 mV |
| EFT burst on a mains or relay line | 40 mm above | 20 | 3.232 | 413 V | 2.07 V | 21.5 V | 454 mV | 9.07 mV |
| EFT burst on a mains or relay line | 40 mm above | 50 | 0.869 | 119 V | 566 mV | 5.86 V | 123 mV | 2.47 mV |
| EFT burst on a mains or relay line | 40 mm above | 100 | 0.12 | 16.5 V | 78 mV | 808 mV | 17 mV | 340 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 0 | 21.181 | 99.3 V | 2.17 V | 316 mV | 10.7 mV | 210 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 20 | 0.698 | 3.89 V | 71.8 mV | 8 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | on the frame | 50 | 0.051 | 287 mV | 5.3 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | on the frame | 100 | 0.001 | 5 mV | 100 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 0 | 26.934 | 262 V | 2.79 V | 371 mV | 12.5 mV | 250 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 20 | 3.232 | 67.4 V | 337 mV | 36 mV | 1.2 mV | 20 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 50 | 0.869 | 19.1 V | 90.6 mV | 10 mV | 300 uV | 10 uV |
| Unsuppressed contactor or relay contact arc | 40 mm above | 100 | 0.12 | 2.65 V | 12.5 mV | 1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 0 | 21.181 | 9.53 V | 209 mV | 188 mV | 4.8 mV | 100 uV |
| Motor lead, PWM edge | on the frame | 20 | 0.698 | 373 mV | 6.9 mV | 5 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 50 | 0.051 | 28 mV | 500 uV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | on the frame | 100 | 0.001 | 1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 0 | 26.934 | 25.2 V | 268 mV | 221 mV | 5.6 mV | 110 uV |
| Motor lead, PWM edge | 40 mm above | 20 | 3.232 | 6.47 V | 32.4 mV | 21 mV | 500 uV | 10 uV |
| Motor lead, PWM edge | 40 mm above | 50 | 0.869 | 1.84 V | 8.7 mV | 6 mV | 100 uV | < 0.1 mV |
| Motor lead, PWM edge | 40 mm above | 100 | 0.12 | 254 mV | 1.2 mV | 1 mV | < 0.1 mV | < 0.1 mV |
