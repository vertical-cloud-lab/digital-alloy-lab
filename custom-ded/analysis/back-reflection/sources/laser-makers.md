# What the laser makers publish about back-reflection protection (CuDED-1 candidates)

Research helper for [issue 514](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/514), 2026-12-17.
CuDED-1's laser is a 1 kW multimode CW fiber laser at 1,080 nm with a 50 µm core QBH fiber
([`design/architecture.md`](../../../design/architecture.md) §2). This note collects what Raycus, MAX, IPG, JPT and
nLIGHT publish about returned light, from their own data sheets, manuals and product pages. Copies hosted by
distributors or public portals are marked *copy*. Every read time is UTC on 2026-12-17. Anything inferred is
marked *estimate*. It builds on the aluminum LPBF's study (`desktop-lpbf/analysis/optics/back-reflection/` on PR
294's branch: README §2, §3 and §10.7, and its Edison answers `protection-mitigations` and `sim-damage`), cited
here as **LPBF §n**, and does not repeat what that study established.

## Short answer

- **No maker publishes a returned-power limit for any of these lasers**: not for the core, the cladding or the
  total, in watts, percent or time. That holds for Raycus, MAX, IPG, JPT and nLIGHT, as it did in LPBF §3.
  - The only maker number is for another product: IPG's 10 W single-frequency amplifier has a "Permissible Back
    Reflection Level" of 200 mW [I5].
  - The nearest numbers come from QBH cable makers. Coherent's water-cooled QBH takes "0.5 (continuously)" kW of
    lost light, and its air-cooled RQB 0.01 kW [Q1]. Lightel's cable strips "< 500 W" of cladding and
    back-reflected light water-cooled, and "< 10 W" air-cooled [Q3].
- **Protection on the 1 kW, 50 µm units the BOM names:**
  - **nLIGHT:** standard hardware protection on every laser, including the 50 µm CFL-1000-MM [N2].
  - **IPG:** a sensor that switches emission off at an unstated "preinstalled maximal applicable level" (LPBF §3).
  - **Raycus and MAX:** their 1 kW manuals describe no return sensor and no reflection alarm. Their
    anti-reflection claims are on other models: the 14 µm RFL-C1000AM for Raycus; the 2–4 kW, welding/cladding
    and 40–50 kW lasers for MAX.
  - **JPT:** the AOB series claims it. The YDFLC-1000 is a 14 µm laser, not 50 µm.
- **No interface gives a back-reflection trip signal with a stated threshold.** An external interlock can read:
  - the generic fault output: Raycus DB25 pin 22 (pin 24 in the 2019 guide); MAX's dry contact, DB25 pins 14/1 on
    the G4.0 (closed on fault; an older generation with a HARTING connector opens on fault); IPG pin 19 (low on
    error); JPT DB25 pin 17;
  - on IPG, status bit 3 "High Back Reflection" over RS-232 (LPBF §3);
  - on a JPT 1 kW rack (*estimate*: the protocol names no maker), the return-photodiode voltage over RS-232, with
    no scale to watts [J4];
  - an analog back-reflection monitor, but only on MAX's 2–4 kW Elite [M4].

  Patented monitors act in 100 ns to 20 ms (one fiber-fuse patent allows up to 100 ms) and give no threshold
  [P1–P5]. A trip at a known level therefore needs CuDED-1's own return photodiode
  ([`safety/README.md`](../../../safety/README.md) §1.6, item 4).
- **Fiber numbers for the model:**
  - Core 50 µm. Raycus states NA 0.2 [R1]; `head.py` uses 0.22.
  - No laser maker gives the cladding. A QBH maker's 50 µm fiber is 50/70/360 µm, NA 0.22/0.46 [Q5], so 360 µm is
    likelier than `head.py`'s 400 µm (*estimate*).
  - 5–30 m long (Raycus 10 or 20 m, MAX 10 or 15 m). Minimum bend radius 200 mm (MAX, JPT), 300 mm working
    (Raycus), 80 mm (IPG YLR-1000-K).
- **Copper and reflective metals:**
  - nLIGHT: "even the most reflective metals" with no damage [N1, N2]. JPT's AOB lists "Copper Welding" [J2].
  - MAX's 1.5 kW handheld welder: "please do not weld high-reflection plates" [M8].
  - IPG: after a trip, check the focus and look for reflective surfaces [I3]; cool the termination when
    back reflection is expected (LPBF §2).
  - Raycus's manuals are silent. Raycus, MAX and JPT exclude the fiber connector or fiber from the warranty
    [R1, M1, J3].

## The lasers

| Laser | Protection fitted | Numeric limit | Detection and alarm output | Delivery fiber | Copper statement | Sources |
|---|---|---|---|---|---|---|
| **Raycus RFL-C1000** (the BOM's pick); Global-version RFL-C1000H-CE / C1000S-CE | **None described** in Raycus's own 1 kW guides: no return sensor and no reflection alarm. The only "reflection" is a caution about AR-coated lenses [R1–R3]. A machine builder describes a Raycus "four-stage anti-reflective laser protection design" for its cutting lasers in general. It describes a stripper in the output cable, two stripping stages in the combiner, and monitoring of cable temperature and return light, "not only the cladding laser but also the core laser". "Once the return laser power exceeds the range that the laser can withstand, the laser source will be shut down" (secondary, no model or number) [R6] | None | Alarm list: System Timer, InterLock, Current Driver, Laser Out, Laser Power, ACDC1/2, T1/T2, Hum. Nothing for reflection. Any alarm stops emission and locks the laser [R1]. DB25: pin 24 "Alarm Output … Fault 24V" (older guide) [R1]. Global guide: pin 22 "LaserError … Laser fault output signal 24V", pin 19 Ready, pin 21 fault reset, pin 13 power monitor 0–8 V. The QBH's "two copper contacts (Interlock pins)" must be shorted [R2] | "Self-made QBH output cable" (QCS optional) [R1, R2]. RFL-C1000: **50 µm** (25/100/200 optional), **NA 0.2**, 20 m, BPP < 2.3 mm·mrad [R1]. C1000H-CE: 50 µm, 10 m, BPP < 1.5, half-angle ≤ 0.06 rad. C1000S-CE: 25 µm by default, 20 m [R2]. Bend radius ≥ 20 cm stored, ≥ 30 cm working [R1]. Cladding and stripper: not stated | None in the guides. Warranty: "Accessories and fiber connectors are excluded from this warranty" [R1]. Machine builder: "Don't use the max cutting capacity for cutting the high reflectivity material like brass, purple copper…" [R6] | R1–R3, R6 |
| **Raycus anti-reflection version**: RFL-C1000AM | "Anti-reflection" is a listed feature on the distributor's sheet, with no description. "Field for application 3D printing" [R5]. Raycus's own AM pages now return 404 [R4]. No 50 µm multimode anti-reflection 1 kW model found | None | Not stated. "Control mode Ethernet, RS-232, AD" [R5] | **Single-mode, 14 µm core**, M² < 1.1, QCS or QBH, 5 m [R5]: not CuDED-1's 50 µm | None | R4, R5; LPBF §3 (C500AM, same wording) |
| **MAX MFSC-1000** (1000X G4.0; MAX's 700–1500 W page; the 1500X G6.1 manual it links) | **None described** for the 1–1.5 kW units: no return sensor or reflection alarm in either manual. "X" is a series code [M1, M3] | None | Alarm lists: "Front lamp warning" (cause: "Laser internal light path testing fault", G4.0) or 前向光报警, forward-light alarm (G6.1); water, temperature, over-current, "QBH installation alarm", encryption. No return-light alarm [M1, M3]. G4.0 DB25 pins 14/1: "Fault output 1/2 … Dry contact output, ON- fault, OFF- normal" (≤ 30 VDC, ≤ 100 mA); interlock 19/6 [M1]. G6.1 DB44 pins 40/39 ERROR/ALARM_A/B, the same dry contact [M3]. The older 700–1500 W manual (HARTING connector) has the opposite sense: "Fault output 1 and 2 off when alarm on" [M2]. So check which generation a unit is before wiring an interlock | "Standard QBH (LOC)", **50 µm** (30/100 optional; a 20 µm version at M² 1.3). G4.0 manual: 10 m (5/15 optional); product page: 15 m. Bend radius 200 mm. BPP 1.5 mm·mrad (1500X), M² 2.8 (1 kW page) [M1, M3]. QBH water-cooled in series with the head, ≥ 2 L/min [M1]. Cladding and stripper: not stated. The "Elite MFSC 1000" on MAX's EU site is a 14 µm laser (M² ≤ 1.2) [M7] | None for 1 kW. "The fittings and the fiber connectors are not included in the warranty scope" [M1]. X1-MFSC-1500W handheld welder: "Laser lock alarm, please do not weld high-reflection plates" [M8] | M1–M3, M7, M8 |
| **MAX anti-reflection versions** | **No 1 kW model found.** The 2–4 kW Elite (G4) has a return-light alarm and monitor [M4]. Welding/cladding series, 1–6 kW on 100–600 µm fibers: "Stronger anti-reflective ability with LOE output" [M6]. MFSC 2000: 高反材料切割能力显著提升, "cutting of high-reflective materials significantly improved". MFMC 40–50 kW: 硬件级抗高反射保护技术, "hardware-level anti-high-reflection protection", "can process all kinds of high-reflective materials" [M5] | None | Elite: alarm "Super-strong backlight alarm". Cause: "The beam combining module detects that the return light is too strong". Action: "Stop supplying power to the main power and turned off the laser". DB44 pin 12 `AN_BACK_PWR_5V` (output): "Monitoring of Back Reflected Power … Monitor and feedback the reflectivity status", with no scale. Pin 21 LASER_READY is 24 V when there is no error [M4] | Welding/cladding series: QBH (LOC), 100–600 µm, 15/20 m, 200 mm [M6] | Elite trip: "Check if the material is ultra high-reflective material"; "Turn off the laser, pause for 3-5 minutes, restart the laser" [M4] | M4–M6 |
| **IPG YLR-1000-MM(-WC)** | **Fitted** (user guides): a back-reflection sensor that switches emission off (LPBF §3). IPG lists "back reflection protection" for its high-power YLS/YLR range, without detail [I4]. The data sheet says nothing [I1]. No back-reflection option or suffix found for this model | None. It trips at "the preinstalled maximal applicable level" [I3; LPBF §3] | Error: "The back reflected power exceeded the preinstalled maximal applicable level". Then "Laser emission is switched off"; reset with RERR or the touch screen [I3]. Status bit 3 "High Back Reflection" over RS-232/Ethernet (LPBF §3). 24-pin connector: pin 19 "Error/Ready": "Low indicates a laser error"; pin 21 error reset; pin 24 Emission ON; two-channel interlock on pins 1–4 [I3]. The pin numbers come from ManualsLib's garbled text, so check them on the unit. No trip time published | 50, 100 or 200 µm; BPP < 2 mm·mrad at 50 µm [I1]. YLR-1000-K spec: 50 µm, BPP 2.1 typ. (2.7 max), 5 m fiber, 80 mm bend radius, "QBH-compatible connector" [I2]. Cladding and stripper: not stated. LPBF's Edison answer: returned cladding light is stripped "at a coupler or beam switch" (proprietary) | Not in the data sheet. Guide, after a trip: "Please check if the focus position is correctly adjusted and that there are no … surfaces, which can lead to the high level of back reflection" [I3]. YLR-200-AC: "If the back reflection is expected, please, provide optical output termination … with sufficient cooling" (LPBF §2). IPG recommends 7° off normal for welding (LPBF Edison protection answer) | I1–I4; LPBF §2–3 |
| **JPT YDFLC-1000** (-L2-W); older 1 kW rack CW-R-B-W-1000C; anti-reflection AOB-1000 | YDFLC-1000-L2-W: **none stated**. "High-reflection Material Cutting" is listed as an application [J1]. JPT's anti-high-reflection line is the AOB series: "High-Reflective Material Resistance … Effectively suppresses back-reflected light damage for processing various highly reflective materials" [J2] | None | Older rack: "Sensor 1 alarm" and "Sensor 5 alarm" give "Laser emission stop, alarm buzzer ringing, fault led lit" [J3]. Its RS-232 protocol has command 61, "Read reflective laser DA value. V=DA*3.3/4096(V)" (读取回光电压值, return-light voltage), and status bit 0x00020000, "Sensor1 warning, laser get locked" [J4]. So Sensor 1 is the return photodiode (*estimate*). DB25 pin 17: "Alarm Output … High voltage when laser fault" (return on pin 5). Interlocks on 8/21 and 9/22; reset on 11/24 [J3] | YDFLC-1000-L2-W: "≤ 0.45 @ 14 μm", 8 m, so **not a 50 µm laser**. 50 µm starts at the YDFLC-2000-L2-W ("< 2 @ 50 μm") [J1]. Older rack: "Universal QBH", "BPP <2@50um", 15 m, 20 cm bend radius [J3]. AOB-1000: core ≤ 2.2 @ 50 µm, ring ≤ 7 @ 150 µm, 10 m [J2]. Cladding and stripper: not stated | AOB lists "Copper Welding" among its applications [J2]. The older rack's warranty excludes the "Output head (including bare fiber, optical fiber, optical fiber terminal, external coupler and collimator)": "Optical fiber is not warranted" [J3] | J1–J4 |
| **nLIGHT AFX-1000**; the 50 µm multimode CFL-1000-MM | **Standard, in hardware.** "Hardware-based back-reflection protection allows processing of even the most reflective metals with no build interruptions or damage to the laser" [N1]. "Like all nLIGHT fiber lasers, the rackmount series includes hardware-based back-reflection protection" [N2]. "nLIGHT's hardware isolation converts the back-reflected power to heat" [N3] | None published. Demonstrated: 1 kW for 112 h with 100 % returned (an nLIGHT paper, 2018; LPBF §3) | Not described. nLIGHT contrasts it with "software isolation which shuts off the laser when back-reflection is detected" [N3]. Interfaces: "External hardware control / RS-232 / Ethernet" (AFX) [N1]; "External hardware control, analog power control, GUI, RS-232/Ethernet" (CFL) [N2]. No pinout read | AFX: 5 or 10 m with QBH. Programmable single-mode-plus-ring output, 15–45 µm near-field diameter, > 90 % of the power inside 0.10 NA. **Not a 50 µm step-index fiber** [N1]. CFL-1000-MM: 50 µm (≤ 2.0 mm·mrad), 100 or 200 µm; 5–30 m; QBH [N2] | "even the most reflective metals with no material restrictions, process modifications, or damage to the laser" [N2] | N1–N3; LPBF §3 |

**What this changes elsewhere in the repo:**

- `design/architecture.md` §2 lists the JPT YDFLC-1000-L2-W, but JPT gives it as "≤ 0.45 @ 14 μm" [J1]. JPT's
  50 µm options are the 2 kW YDFLC-2000-L2-W and the AOB-1000 (a 50 µm core plus a 150 µm ring) [J1, J2].
- §2 says "Raycus, JPT, RECI and BWT pages claim nothing". In fact JPT (AOB), MAX (2–4 kW, welding/cladding,
  40–50 kW) and Raycus (the AM sheet) claim protection [J2, M4–M6, R5]. None of these is a standard 50 µm, 1 kW
  laser, and none gives a limit.
- nLIGHT's closer match is the 50 µm CFL-1000-MM [N2]. The AFX-1000 that §2 names emits from a 15–45 µm
  single-mode-plus-ring fiber [N1], so `head.py` would need another fiber model for it.

## QBH connectors: published ratings for returned and cladding light

**The five makers rate none of their own QBH plugs for returned light.** Their names for them: Raycus, "self-made
QBH output cable" [R1]; MAX, "Standard QBH (LOC)" [M1]; IPG, "QBH-compatible connector" [I2]; nLIGHT, "QBH
connector" [N1, N2]. They give only the plug's cooling:

- **Raycus** (100–750 W guide): an "independent water circuit"; "The cooling capability should be higher than 400W,
  minimum flow should be 0.5L/min … the maximum pressure is 2bar, and de-ionized water must be used" [R7]. What
  the 400 W covers is not stated.
- **MAX:** at least 2 L/min at 28–30 °C, "QBH is connected in series with the cutting head" [M1].
  **JPT:** "1-2L/min" at "28-30℃" [J3].

**Makers of QBH-type cables do publish ratings**, for their own cables rather than those supplied with the lasers:

| Connector | Rated lost or returned light | Sensing | Source |
|---|---|---|---|
| Coherent (formerly Optoskand) QBH, water-cooled | "Power Loss Capability (kW)": "2.0 (10 s)", "1.0 (10 min.)", "0.5 (continuously)", "Within specified fiber NA". "An integrated mode stripper removes residual cladding light". Fiber NA 0.05–0.20 | Interlock loop "3.3 kΩ ±5% +2 Ω/m cable length". Thermoswitch: "No" | Q1 |
| Coherent RQB (air-cooled QBH) | "0.1 (10 s)", "0.05 (1 min.)", **"0.01 (continuously)"**, i.e. 10 W | Thermoswitch "70°C ±5°C" | Q1 |
| Coherent QD, SmartQD (not QBH-compatible) | 0.5 kW continuously | QD: "integrated photodiode that enables detection of coupling losses on the input side as well as back reflections from the workpiece on the output side". SmartQD: a "Laser back-reflection" sensor at "3 x 800" kHz. 70 °C thermoswitch. No trip level | Q2 |
| Lightel QBH-style cable with a cladding power stripper (CPS) | "Cladding and Back Reflection Power (with CPS) Air-cooled: < 10 W, Water-cooled: < 500 W" | "safety interlock" | Q3 |
| AFR Dragon 3 kW and 6 kW, QBH-compatible | "Max. Stripping Cladding Power" 500 W; core 20–400 µm, NA ≤ 0.22. The 6 kW cable claims "High Backward Power Handling" | Safety interlock | Q4 |
| Qualfiber QBH output head | "Stripping power" 200 / 500 / 1000 W (min / typ / max). Its 50 µm fiber is "50/70/360, NA:0.22/0.46" | Not listed | Q5 |

What this means for CuDED-1 (*estimate*):

- A water-cooled plug of this class takes about 500 W of stripped light continuously; an air-cooled one takes
  10 W. Keep the QBH on its own water branch (`design/cooling.md` already does), and never fit an air-cooled
  plug. The stripped total includes the laser's own forward cladding light.
- The QBH's interlock loop only shows that the plug is seated and the cable is whole. Some plugs add a thermoswitch
  (70 °C). Only Coherent's QD-type connectors carry photodiodes, and none publishes a trip level.
- For `head.py`: a QBH maker's 50 µm fiber is 50/70/360 µm with NA 0.22 (core) and 0.46 (cladding) [Q5].
  Coherent's QBH accepts fiber NA up to 0.20 [Q1]. That supports `na_clad` = 0.46 and points to a 360 µm cladding
  rather than 400 µm. It is still not the laser makers' own number.

## Published monitor thresholds and trip times

**None of the five makers publishes a trip level or a trip time.** Patents and papers give response times. None
gives a returned-power threshold for a named laser.

| Source | What is watched | Threshold | Time | Exact words |
|---|---|---|---|---|
| US 9,134,171 B2 (Optoskand, now Coherent), sensors inside the fiber connector [P1] | Photodiodes and temperature sensors in the connector | "higher than threshold levels" (none given) | Sampled about every 10 ms; interlock broken in under 20 ms; relay about 3 ms | "measures the parameters for instance every 10 ms"; "the time for the sensor to break the interlock circuit is less than 20 ms"; "The break time for the relay unit is approximately 3 ms" |
| US 10,637,205 B2 (Fanuc) [P2] | Two photodetectors: return in the cladding and return in the core | None given | 100 ns to 10 ms, detection to output change | "even if the quantity of the reflected beam propagating mainly through the core is small, the reflected beam propagating mainly through the cladding can burn the fiber, a protective coating for the fiber"; "at a time interval of 100 nsec to 10 msec" |
| US 10,310,201 B2 (nLIGHT) [P3] | A backward cladding-light stripper with "a thermistor, thermal switch, and photodiode" | "excessive" (none given). The stripper is sized for "100 W or more of continuous or transient backward-propagating cladding light" | None | "if the backward-propagating cladding light power or an associated temperature is excessive, the laser source 42 can be turned off, or a warning can be issued to the user" |
| nLIGHT alta (Laser Focus World, 2016-03-16) [P7] | Return dumped in the isolator, watched by a photodiode | None given | None | "The polymer-free isolator is designed to dump >500 W continuously"; "The back-reflected light that is dumped in the isolator is monitored using a photodiode" |
| US 8,811,434 B2 (Furukawa), fiber-fuse detection [P4] | A photodiode at a splice | None given | PD about 1 µs; decision about 10 ms; pump off about 1 ms; about 1 cm of fiber lost | "in the order of 1 μs"; "about 10 ms"; "the failure length of the optical fiber due to the fiber fuse will be approximately 1 cm" |
| US 12,107,379 B2 (Fujikura) [P5] | Backward visible and near-IR light, for fiber fuse | None given | ≤ 100 ms at ≥ 1 kW | "The power of the laser light may be 1 kW or more, and a time from when the determination unit determines that the fiber fuse has occurred until the control unit stops the power of the laser light may be 100 msec or less" |
| CAEP 2018, 2 kW anti-reflection oscillator-amplifier (a research laser, not a product) [P6] | Backward power inside the laser | None given | None | At 2,031 W output: 0.29 W returned with a power meter as the target, and 0.36 W at normal incidence on a water-cooled aluminum plate (Table 1) |
| Sichuang press release, a 1 kW AM laser, 2026-06-25 (vendor claim) [P8] | "3+1" anti-reflection design | None given | "微秒级响应", a microsecond-level response | "可隔离并消散99%以上有害反射光": isolates and dissipates over 99 % of harmful reflected light |

For CuDED-1's own return photodiode (*estimate*): published loops act in 0.1 µs to 20 ms, and Fujikura's
fiber-fuse claim allows up to 100 ms. The safety README's
draft trip, "twice the steady pool value for more than 1 ms" (§1.6), sits inside that range. Furukawa's 10 ms
cost about 1 cm of fiber in a fuse. A trip under 1 ms that opens the laser's enable and the interlock chain is
reasonable. The laser's own generic fault output is a back-up only, because nobody states its threshold.

## Sources

Read times are UTC, 2026-12-17. *Copy* means hosted by a distributor or a portal, not the maker.

- **R1** Raycus RFL-C100–C1000 user guide (2019), *copy*:
  <https://rustan.ru/sites/default/files/instructions/user-guide-raycus-rfl-c1000-1.pdf> (08:46).
- **R2** Raycus Global Version 1000–1500 W guide (C1000S-CE, C1000H-CE), *copy*:
  <https://rustan.ru/sites/default/files/instructions/raycus-rfl-c1500s-ce.pdf> (08:47).
  Its specification table, re-read 2026-12-18 (03:58Z) for README §5-6: "Output Power Tunability (%) 10~100" and
  "Modulation Frequency (Hz) 0~5,000".
- **R3** Raycus RFL-C3300 and RFL-C8000S-CE guides, *copies*:
  <https://cdn.shopify.com/s/files/1/0651/8158/1563/files/RFL-C3300.pdf>,
  <https://cdn.shopify.com/s/files/1/0651/8158/1563/files/User_Guide_of_RFL-C8000S-CE.pdf> (08:49).
- **R4** Raycus's English site: <https://en.raycuslaser.com/products/Global-Version-cw-fiber-lasers.html>,
  <https://en.raycuslaser.com/view/2057.html>, <https://en.raycuslaser.com/list/733.html> (08:48).
- **R5** Raycus RFL-C1000AM data sheet V1.0, from Innotech Laser, a German distributor:
  <https://www.innotech-laser.de/wp-content/uploads/2026/08/RFL-C1000AM.pdf> (08:56).
- **R6** GYC Laser (a machine builder; *secondary*), 2021-09-07:
  <https://gyclaser.com/2021/09/07/can-fiber-laser-cut-high-reflectivity-materials/> (08:49).
- **R7** Raycus 100–750 W guide, *copy*, cited by `design/cooling.md`:
  <https://lenlasers.ru/upload/iblock/044/100W_750W-CW-fiber-laser-User-Guide.pdf> (09:07).
- **M1** MAX MFSC 1000X–1500X (G4.0) user guide, *copy* on Moldova's MTender procurement portal:
  <https://storage.mtender.gov.md/get/c2dc8157-8eeb-4fa7-baa4-cb5333312508-1784636642961> (08:48, rechecked 09:02).
- **M2** MAX MFSC 700–1500 W user manual (an older generation, HARTING connector), *copy*, pages 29–30 and 37–38:
  <https://www.manualslib.com/manual/1744064/Maxphotonics-Mfsc-Cw-Fiber-Laser-Series.html?page=30> (09:08).
- **M3** MAX's MFSC 700–1500 W page and its linked MFSC 1500X (G6.1) manual. HTTP only, because HTTPS refuses the
  runner: <http://www.maxphotonics.com/Cnp/35.html>,
  <http://www.maxphotonics.com/vancheerfile/files/2024/9/20240919145743363.pdf> (08:59).
- **M4** MAX MFSC-3000W Elite (2–4 kW, G4) user manual, *copy*:
  <https://www.manualslib.com/manual/4358182/Maxphotonics-Mfsc-3000w-Elite-Series.html?page=29>, `?page=36` (09:01).
- **M5** MAX pages for the MFSC 2000 and the MFMC 40000–50000: <http://www.maxphotonics.com/Cnp/48.html>,
  <http://www.maxphotonics.com/Cnp/40.html> (09:00).
- **M6** MAX welding/cladding catalog on DirectIndustry, read through the Pi rig:
  <https://pdf.directindustry.com/pdf/maxphotonics-co-ltd/mfsc-1000w-6000w-cw-welding-cladding-fiber-laser-series/157735-947199.html>
  (09:03).
- **M7** MAX's EU site: <https://www.maxlasers.com/products/elite-mfsc-1000> (08:58).
- **M8** MAX X1-MFSC-1500W handheld welder manual V02, *copy*:
  <https://rustan.ru/sites/default/files/instructions/x1-mfsc-1500w-user-manual-v02.pdf> (08:47).
- **I1** IPG YLR data sheet:
  <https://cdn.ipgphotonics.com/6f98cba1-ae50-4feb-8635-b10901309bcd/IPG_YLR-Series_DS_EN_LTR.pdf> (08:51).
- **I2** IPG YLR-1000-K specification G22-29704 rev. 01, *copy*:
  <https://chelyabinsk.rustan.ru/sites/default/files/instructions/ylr-1000-k-specification-g22-29704-rev01.pdf>
  (08:50).
  Re-read 2026-12-18 (03:58Z) for README §5: "Switching ON/OFF Time, Output power: 1000 W", 30 µs typical and 50 µs
  maximum; "Power Modulation Rate" 50 kHz.
- **I3** IPG YLR Series user guide (mid-power), *copy*; viewer pages 44 and 84–85:
  <https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html> (08:52–09:10).
- **I4** IPG's high-power page ("Improved optical reliability and back reflection protection"):
  <https://www.ipgphotonics.com/products/lasers/industrial-cw-fiber-lasers/high-power-fiber-lasers> (08:51).
- **I5** IPG YAR-10-1064-LP-SF test data, P21-009000 rev. B, *copy* on Jefferson Lab's site:
  <https://hallaweb.jlab.org/tech/Detectors/public_html/manuals/data_sheets-manuals/G-I/I/ipg_photonics/Final%20Test%20Data%20YAR-10-1064-LP-SF%20(PA1910004).pdf>
  (08:54).
- **J1** JPT CW rack page: <https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/cw-rack-500-6000w> (09:04).
- **J2** JPT AOB page: <https://en.jptoe.com/products/lasers/cw-qcw-fiber-lasers/aob-adjustable-output-beam-laser>
  (09:04).
- **J3** JPT CW-R-B-W-1000C-XX manual V3.0.1-E (2020), *copy*:
  <https://5.imimg.com/data5/SELLER/Doc/2021/5/LK/GC/YF/38349202/metal-cutting-source.pdf> (09:10).
- **J4** RS-232 protocol "JPT_CW_1000C-V20191225", posted by a user on the LinuxCNC forum. It names no maker, so
  JPT is an *estimate*:
  <https://forum.linuxcnc.org/media/kunena/attachments/22451/JPT_CW_1000C-V20191225_2020-07-30.pdf> (09:02).
- **N1** nLIGHT AFX sheet: <https://www.nlight.net/s/nLIGHT_AFX_Series_Product_Sheet.pdf> (08:52).
- **N2** nLIGHT multimode rackmount sheet: <https://www.nlight.net/s/nLIGHT-Rackmount-Series-Multimode.pdf> (08:53).
- **N3** nLIGHT, Back-reflection Protection: <https://www.nlight.net/back-reflection-protection> (08:52).
- **Q1** Coherent QBH/RQB cable sheet:
  <https://www.coherent.com/resources/datasheet/components-and-accessories/qbh-fiber-optic-cable-1030-1090nm-ds.pdf>
  (09:16). **Q2** Coherent QD and SmartQD sheets, in the same folder:
  `qd-fiber-optic-cable-1030-1090nm-ds.pdf` and `smartqd-fiber-optic-cable-1030-1090nm-ds.pdf` (09:20).
- **Q3** Lightel QBH-style cable, rev. 03/23 V3, *copy* from Laser Components:
  <https://www.lasercomponents.com/fileadmin/user_upload/home/Datasheets/lightel/power-combiner/qbh-high-power-laser-delivery-cable.pdf>
  (09:16).
- **Q4** AFR Dragon 3 kW and 6 kW cables: <https://www.fiber-resources.com/Laser-Cable/172.html>,
  <https://www.fiber-resources.com/Laser-Cable/53.html> (09:19). **Q5** Qualfiber QBH output head:
  <https://www.qualfiber.com/high-power-cable-laser-output-caput-qbh-product> (09:19).
- **P1–P5** US 9,134,171 B2, US 10,637,205 B2, US 10,310,201 B2, US 8,811,434 B2 and US 12,107,379 B2, full text
  on Google Patents read through the Pi rig, since Google Patents gave the runner a 503 (09:16–09:17).
- **P6** CAEP Laser Fusion Research Center, *Chinese Journal of Lasers* 45(8):0801004 (2018),
  [doi:10.3788/CJL201845.0801004](https://doi.org/10.3788/CJL201845.0801004) (09:18). **P7** Laser Focus World,
  2016-03-16 (through the rig, 09:17):
  <https://www.laserfocusworld.com/industrial-laser-solutions/article/14216489/fiber-laser-allows-processing-of-highly-reflective-materials>.
  **P8** Sichuang press release: <https://m.tech.china.com/hea/articles/20260625/202606251902099.html> (09:19).

## URLs not read

Nothing here was worked around. A page with a bot check was left alone, and no form was filled in.

- The BOM's two listings, <https://www.ebay.com/itm/365783905821> (Raycus) and
  <https://www.ebay.com/itm/365806241736> (MAX): 403, directly and through the Pi rig (09:02–09:03). Which
  generation and fiber those units have is not checked.
- Raycus's Chinese site <https://www.raycuslaser.com/>: timed out, directly and through the rig (08:47, 09:00). It
  may hold the 抗高反 (anti-high-reflection) claims the English site lacks.
- Raycus AM pages <https://en.raycuslaser.com/view/2124.html>–`2126.html`: 404 (08:48).
- <https://en.maxphotonics.com/> and <https://www.maxphotonics.com/> over HTTPS: timed out or refused, directly and
  through the rig (08:47–08:57). The HTTP site was read instead (M3, M5).
- MAX's MFSC 500–1000 W manual: <https://manualmachine.com/max/mfsc1000w/22550715-user-manual/>, a "verify you are
  human" page through the rig (09:03). The manuals.online copies of MAX's MFSC manuals: 403. MAX on
  manualshive.com (`/en/manual/maxphotonics/mfsc/1745378`): bot check.
- A reseller page claiming an "anti-high reflection" MFSC-1000 (all-smt.com, `/smt-parts/moer-smt-parts/1124.html`):
  403, so the claim is unchecked.
- JPT's CW brochures (en.jptoe.com, `/service/download/product/lasers-downloads/cw-fiber-lasers-downloads`): behind
  a contact form.
- The IPG YLR guides on manualshive.com (bot check) and manualedistruzioni.it (text loaded by script). ManualsLib's
  copy was used instead (I3).
- <https://machinemfg.com/how-to-solve-the-problem-of-high-reflection-of-fiber-laser>, which describes Raycus's
  anti-reflection design: 403.
- Press items on nLIGHT's 2015 alta 1 kW ("fail-safe back-reflection isolation"):
  <https://www.photonics.com/pr58124/1-kW_Fiber_Laser> and
  <https://www.thefabricator.com/thewelder/product/lasercutting/1-kw-fiber-laser-cuts-welds-highly-reflective-materials>,
  both 403. nLIGHT's alta paper PDF on nlight.net: 404.
- SPI's *Enabling Cutting of Reflective Materials with Back Reflection Protection* (March 2018) on spilasers.com:
  404, and 429 on the Wayback Machine.
- SPIE Digital Library: a bot check from the runner, and an empty page through the rig (09:19).
  - 10.1117/12.2212049, a Fujikura 2 kW single-mode laser. Search snippets quote "The acceptable power of the back
    reflection light into the fiber core is estimated to be 500 W" (an authors' estimate). **Unverified**, and the
    DOI is matched only by title.
  - 10.1117/12.2036570 and 10.1117/12.2037749 (Optoskand QBH/QD power handling).
  - 10.1117/12.2647108 (a cable with built-in sensors).
- Google Patents gave the runner a bot check. A helper did not read US 12,438,332, US 10,985,522 or
  US 8,391,323. It reported that Fanuc's US 11,081,854, US 11,093,828 and US 2019/0366476, and Amada's
  US 10,478,923, give only a "predetermined" level; not re-checked here.
- Coherent's QBH receiver sheet (`COHR_QBH_FiberCableReceivers_DS_0920_3.pdf`) returned an index page. AFR's Dragon
  pages p651, p668 and p678 returned 404.
