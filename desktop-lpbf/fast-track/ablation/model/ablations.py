"""FT-1 ablation candidates (issue 558): what each removes from bom-full and which methods score it.

Each candidate lists the bom-full rows it removes (bom_id -> share of the row's FT-1 quantity), any parts
it adds in their place, the I/O channels it frees, and the commissioning hours it saves (an estimate).
`stream` names the simulation stream that scores its performance side (results/<stream>/).
`status`: candidate (removable or simplifiable), deferred (already `later` in budget-35k: the question
is whether to ever buy it), absent (not in FT-1's BOM: the question is whether to add it), safety
(required by the LSO or EHS: never ablated, only checked for redundancy beyond the requirement).
"""

A = []


def ab(id, key, subsystem, title, change, remove=None, add=None, io=0, commission_h=0.0, stream='',
       methods='', status='candidate', note=''):
    A.append(dict(id=id, key=key, subsystem=subsystem, title=title, change=change, remove=remove or {},
                  add=add or [], io=io, commission_h=commission_h, stream=stream, methods=methods,
                  status=status, note=note))


# ---------------------------------------------------------------- Gas
ab('G1', 'no_door_vent', 'Gas', 'No door-top purge vent',
   'Drop the vent through the top of the door (ball valve, one 3/8 in. bulkhead, its tube): the purge leaves only through the collector, HEPA and check valve.',
   {'B0299': 1, 'B0271': 1 / 3, 'B0296': 0.2}, commission_h=0.5, stream='gas',
   methods='OpenFOAM purge (2^3 factorial); ftctl --no-vent')
ab('G2', 'bare_inlet', 'Gas', 'Bare inlet port instead of the sintered diffuser',
   'Replace the sintered 316 purge diffuser low on the box wall with the bare bulkhead port (a jet).',
   {'B0267': 1}, stream='gas', methods='OpenFOAM purge (2^3 factorial)')
ab('Gq', 'half_flow', 'Gas', 'Purge at 10 L/min instead of 20 L/min',
   'Operating point, no parts: halve the purge flow to save argon.', stream='gas',
   methods='OpenFOAM purge (2^3 factorial)', note='setting, not a part')
ab('G3', 'no_check_valve', 'Gas', 'No exhaust check valve',
   'Drop the CB75 check valve and its two adapters: the box sits at the building exhaust\'s pressure instead of +5 to +10 mbar.',
   {'B0300': 1, 'B0273': 1, 'B0268': 1}, commission_h=0.5, stream='gas', methods='leak / O2-floor model')
ab('G4', 'no_rotameter', 'Gas', 'No argon rotameter',
   'Set the flow with the regulator and needle valve only; no flow reading.', {'B0250': 1}, commission_h=0.5,
   stream='recoat_control', methods='ftctl I/O and decision check')
ab('G5', 'manual_vent_valves', 'Gas', 'Manual vent and purge-stage valves',
   'Replace two of the three 24 V solenoids (vent G-03 and the purge stage) with manual ball valves; keep the argon shutoff solenoid.',
   {'B0261': 2 / 3}, add=[dict(desc='manual 1/4 NPT ball valve', qty=2, unit_usd=40.0, phase='now', cat='valve')],
   io=2, commission_h=1.0, stream='recoat_control', methods='ftctl --no-vent; decision check')
ab('G6', 'never_recirculate', 'Gas', 'Never add the recirculation loop',
   'The loop is already deferred; once-through argon stays.', stream='recoat_control',
   methods='ftctl --loop vs once-through (argon per build)', status='deferred', note='no FT-1 rows; ftctl Config.with_loop()')

# ---------------------------------------------------------------- Heat
ab('H1', 'no_bed_heater', 'Heat', 'No bed heater (plate at room temperature)',
   'Drop the 15 cartridge heaters and their chain: two SOLO controllers, the CN708 limit controller, two SSRs and heat sinks, the 24 V 600 W supply, its breaker, the Macor and rope insulation and the PTFE leads.',
   {'B0149': 1, 'B0365': 1, 'B0366': 1, 'B0399': 1, 'B0388': 1, 'B0393': 1, 'B0353': 1, 'B0181': 1, 'B0198': 1,
    'B0206': 1}, io=3, commission_h=4.0, stream='optics_melt+structure+recoat_control',
   methods='laserbeamFoam at 25 C; Eagar-Tsai window; CalculiX distortion (503); ftctl build hours; reliability',
   note='the CN708 is a safety limit for the heater: it goes only because the hazard goes')
ab('H2', 'no_bed_insulation', 'Heat', 'No Macor thermal break under the heated bed',
   'Plain aluminum standoffs instead of the Macor standoffs (MK-03s, MK-24s). The fiberglass rope in H4 stays: it is the '
   'plate-edge powder wiper, not insulation.',
   {'B0181': 1}, add=[dict(desc='aluminum standoff', qty=8, unit_usd=1.5, phase='now', cat='standoff')],
   stream='structure', methods='CalculiX thermal (ft_thermal.py)')
ab('H3', 'never_chilled_loop', 'Heat', 'Keep the chiller; never build the chilled-water loop',
   'The L10w loop is already `later`; the TEYU chiller bought now stays.',
   remove='__later_cooling__', status='deferred', stream='structure',
   methods='coupled model Q4 (issue 424): head drift chiller vs loop')

# ---------------------------------------------------------------- Recoating
ab('R1', 'no_hopper_vibration', 'Recoating', 'No hopper vibration motor',
   'Drop the 12 V vibration motor, its DC-DC converter, M8 cable and ties.',
   {'B0228': 1, 'B0391': 1, 'B0211': 1, 'B0212': 1, 'B0233': 1}, io=1, commission_h=1.0, stream='recoat_control',
   methods='DEM hopper (502; 501 posterior v1)')
ab('R2', 'rigid_blade', 'Recoating', 'Rigid steel blade instead of the silicone cord',
   'Swap the compliant cord for a 1 mm steel blade.', {'B0232': 1},
   add=[dict(desc='1 mm stainless blade, laser cut', qty=1, unit_usd=15.0, phase='now', cat='made part')],
   stream='recoat_control', methods='DEM spreading (502; 501 posterior v1)')
ab('R3', 'two_sided_recoat', 'Recoating', 'Two-sided recoat (not in FT-1)',
   'Feed powder from both ends so the return stroke also spreads.', status='absent', stream='recoat_control',
   methods='DEM spreading (502); MuJoCo recoat timing')
ab('R4', 'doser_line', 'Recoating', 'Doser line instead of the hopper (not in FT-1)',
   'The older PR 266 design\'s doser line.', status='absent', stream='recoat_control', methods='DEM (502)')

# ---------------------------------------------------------------- Optics
ab('O1', 'no_cover_slide', 'Optics', 'No cover slides',
   'Drop the two Ø101.6 mm cover slides: the Ø100 mm window faces the fume directly.', {'B0096': 1},
   commission_h=0.25, stream='optics_melt', methods='back-reflection trace (2^5); Eagar-Tsai power; reliability')
ab('O2', 'no_head_tilt', 'Optics', 'No 1° scan-head tilt (shim not yet in the BOM)',
   'Mount the head square to the plate, as the BOM has it today.', status='absent', stream='optics_melt',
   methods='back-reflection trace (2^5); reliability')
ab('O3', 'small_window', 'Optics', 'Ø50.8 mm window instead of Ø100 mm',
   'A Ø50.8 x 5 mm fused-silica window and Ø50.8 mm cover slides.', {'B0095': 1, 'B0096': 1},
   add=[dict(desc='Ø50.8 x 5 mm fused silica window, NIR AR (estimate)', qty=1, unit_usd=260.0, phase='now', cat='optic'),
        dict(desc='Ø50.8 x 1 mm fused silica cover slide (estimate)', qty=2, unit_usd=45.0, phase='now', cat='optic')],
   stream='optics_melt', methods='scan-cone geometry; fluence')
ab('O4', 'return_ring', 'Optics', 'Return ring (not in FT-1)', 'Add the return ring the tracer studied.',
   status='absent', stream='optics_melt', methods='back-reflection trace (2^5)')
ab('O5', 'window_wedge', 'Optics', '2° wedge on the window (not in FT-1)',
   'Replace the plane Ø100 mm window with one wedged 2°, thick edge toward +y, as the tracer studied.',
   status='absent', stream='optics_melt', methods='back-reflection trace (2^5)')

# ---------------------------------------------------------------- Structure
ab('S1', 'no_base_braces', 'Structure', 'No 45° base-frame supports (the front two knee braces stay)',
   'Drop eight of the ten 80/20 30-2565 45° supports (kits with their screws and T-nuts): the base frame\'s eight. '
   'The structure stream found the front two knee braces hold the frame (without them: 24 Hz, 79 um).', {'B0002': 0.8},
   stream='structure', methods='CalculiX modal -> spot error')
ab('S2', 'no_foot_plates', 'Structure', 'No foot plates and fender washers', 'Drop the fender washers under the frame and cabinet.',
   {'B0021': 1, 'B0412': 1}, stream='structure', methods='CalculiX modal -> spot error')
ab('S4', 'relax_60Hz', 'Structure', 'Drop the 60 Hz rule', 'Keep the as-drawn gantry (33.7 Hz) and stop stiffening.',
   stream='structure', methods='CalculiX modal -> spot error', note='a requirement, no parts by itself')
ab('S6', 'own_bench', 'Structure', 'An existing lab bench instead of the new maple bench',
   'Use a bench the lab already has.', {'B0004': 1}, stream='structure', methods='CalculiX modal (softer support)')

# ---------------------------------------------------------------- Fasteners
ab('F1', 'fewer_screws', 'Fasteners', 'Half the screws on low-load joints',
   'Two screws instead of four (and their washers and nuts) where a joint carries no structural or sealing load: DIN rail, covers, brackets, mounts in the cabinet, monitoring and safety chain.',
   '__fewer_screws__', stream='structure', methods='CalculiX joint-stiffness class; part count')
ab('F2', 'welded_frame', 'Fasteners', 'Welded steel scan-head frame instead of 80/20',
   'Replace the 80/20 scan-head frame (profiles, corner brackets, pivots, T-nuts, screws) with a welded steel frame.',
   '__frame_8020__', add=[dict(desc='steel tube and plate for a welded frame (estimate)', qty=1, unit_usd=220.0, phase='now', cat='raw stock'),
                          dict(desc='welding and finishing, outside shop (estimate)', qty=1, unit_usd=900.0, phase='now', cat='service')],
   stream='structure', methods='CalculiX modal (fixturing.md welded variant)')

# ---------------------------------------------------------------- Monitoring (all `later` except the trace analyzer)
ab('M1', 'no_camera', 'Monitoring', 'No layer camera and lights',
   'Drop the HQ camera, its lenses, cable, LEDs, LED drivers and their supplies.',
   {'B0443': 1, 'B0442': 1, 'B0463': 1, 'B0464': 1, 'B0470': 1, 'B0446': 1, 'B0483': 1}, io=1, commission_h=6.0,
   status='deferred', stream='recoat_control', methods='ftctl decision check; reliability (detection)')
ab('M2', 'no_photodiode', 'Monitoring', 'No melt-pool photodiode and its optics',
   'Drop the PDA36A2 detector, dichroic, filters, doublet, pinhole and cage optics.',
   {'B0494': 1, 'B0467': 1, 'B0468': 1, 'B0469': 1, 'B0466': 1, 'B0471': 1, 'B0474': 1, 'B0475': 1, 'B0476': 1,
    'B0477': 1, 'B0478': 1, 'B0479': 1, 'B0480': 1, 'B0481': 1, 'B0482': 1, 'B0462': 1, 'B0472': 1}, io=1,
   commission_h=12.0, status='deferred', stream='recoat_control', methods='ftctl decision check')
ab('M3', 'no_acoustic', 'Monitoring', 'No acoustic-emission sensor and PicoScope',
   'Drop the AE sensor, its decoupler, the PicoScope and the BNC cables.',
   {'B0495': 1, 'B0449': 1, 'B0451': 1, 'B0440': 1, 'B0441': 1}, io=0, commission_h=8.0, status='deferred',
   stream='recoat_control', methods='ftctl decision check')
ab('M4', 'no_exhaust_o2', 'Monitoring', 'No exhaust percent-O2 transmitter',
   'Drop the Macurco OX-6 on the exhaust; the trace analyzer samples the vent and the room monitor stays.',
   {'B0493': 1}, io=1, commission_h=1.0, status='deferred', stream='recoat_control', methods='ftctl decision check')
ab('M5', 'fewer_thermocouples', 'Monitoring', 'Only the thermocouples that drive a decision: drop the stage thermocouple',
   'Drop the stage thermocouple (one patch thermocouple, its plug, socket and lead): the supervisor logs stage_C and never '
   'compares it; a stage overheat is caught by BOX_AIR_HOT at the same peak. Every other channel feeds a decision.',
   {'B0492': 0.5, 'B0444': 0.5, 'B0445': 0.5, 'B0498': 0.5}, io=1, commission_h=0.25, stream='recoat_control',
   methods='ftctl supervisor and fault injection')
ab('M6', 'no_sample_pump', 'Monitoring', 'No sample pump for the trace analyzer',
   'Let the box\'s +5 mbar push the sample through the analyzer.', {'B0450': 1}, io=1, commission_h=1.0,
   status='deferred', stream='gas', methods='leak model (box pressure)')

# ---------------------------------------------------------------- Control
ab('C1', 'trim_unused_io', 'Control', 'Trim unused I/O modules',
   'Buy only the relay and opto modules the I/O list uses (the stream counts them).', '__unused_io__',
   stream='recoat_control', methods='I/O list vs ftctl')

# ---------------------------------------------------------------- Build modules
ab('B1', 't3_only', 'Build modules', 'T3 bed only (skip the Ø40 bed)',
   'Make first coupons on the T3 bed and skip the Ø40 bed, its hopper and its heaters.', '__d40_bed__',
   commission_h=4.0, stream='', methods='cost (t3.md); powder per layer')

# ---------------------------------------------------------------- Safety (never ablated)
ab('X1', 'interlocks', 'Safety', 'Door switches, safety relay, contactors, E-stop',
   'LSO: Class 1 interlock chain.', {'B0433': 1, 'B0430': 1, 'B0396': 1, 'B0437': 1}, status='safety')
ab('X2', 'class1_enclosure', 'Safety', 'Class 1 enclosure (box, window, sign)', 'LSO.', {'B0093': 1, 'B0507': 1}, status='safety')
ab('X3', 'room_o2', 'Safety', 'Room O2-deficiency monitor and bump-test kit', 'EHS.', {'B0502': 1, 'B0503': 1}, status='safety')
ab('X4', 'class_d', 'Safety', 'Class D extinguisher (the lab\'s)', 'EHS.', {'B0518': 1}, status='safety')
ab('X5', 'relief', 'Safety', 'Box pressure relief', 'Over-pressure protection.', {'B0101': 1}, status='safety')
ab('X6', 'hepa', 'Safety', 'HEPA on the exhaust', 'EHS (metal condensate to the building exhaust).',
   {'B0288': 1, 'B0266': 1}, status='safety')
ab('X7', 'ppe_lockout', 'Safety', 'Laser glasses, lockout kit', 'LSO and EHS.', {'B0511': 1, 'B0521': 1}, status='safety')
