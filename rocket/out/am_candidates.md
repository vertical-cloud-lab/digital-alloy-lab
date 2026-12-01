# Metal-AM candidates

Score = 100/3 × (0.30 G + 0.25 C + 0.30 B + 0.15 M) − 5 X, criteria 0–3 (see `am/assess.py`). ≥ 60 strong, ≥ 30 trade study, else conventional. Build envelopes: MINI = AconityMINI (U of Utah, Ø140 plate), MIDI = AconityMIDI (U of Utah, Ø170 plate), M2 = Concept Laser M2 (BYU), M290 = EOS M 290 class, M400 = EOS M 400 class, DED = Large-format DED (blown powder / wire).

| Part | Verdict | Score | Process | Alloy | Mass (kg) | Min. bounding box (mm) | Fits | Why |
|---|---|---|---|---|---|---|---|---|
| Regen-cooled chamber + nozzle (48 channels, integral inlet manifold and elbow) | strong | 85 | LPBF (or LPBF liner + DED jacket) | GRCop-42; alt. CuCrZr, IN718 | 3.86 | 136 × 136 × 302 | M290 M400 DED | 48 internal coolant channels that narrow through the throat, the inlet manifold and the fuel elbow print as one part. With these channels GRCop-42 runs the hot wall at 511 K, IN718 at 770 K (both under 1000 K; copper sees ~10x less thermal strain), the lab's AlSi10Mg goes past its ~500 K limit (analysis/regen.py) |
| Injector (LOX dome, fuel manifold, faceplate, bolting flange) | strong | 80 | LPBF | Inconel 718; alt. 316L | 3.00 | 68 × 136 × 136 | MIDI M2 M290 M400 DED | LOX dome, fuel ring manifold, faceplate and bolting flange in one body; print orifices undersize, then drill/EDM and water-flow to final |
| Pressurant manifold: regulator, check valves, fill, relief, transducer ports | strong | 80 | LPBF | 316L; alt. Ti-6Al-4V | 2.31 | 64 × 70 × 80 | MINI MIDI M2 M290 M400 DED | internal passages replace a fitting tree: fewer leak paths and less volume; oxygen-service cleaning of internal passages needs a plan. (The CAD block is an envelope; a printed body would be a fraction of its 2.3 kg) |
| Thrust structure (six-strut truss + coupler ring) | strong | 77 | LPBF | AlSi10Mg; alt. Scalmalloy, Ti-6Al-4V | 0.74 | 110 × 203 × 203 | M2 M290 M400 DED | truss nodes and coupler ring in one part; at 5.1 kN the FEA gives 27 MPa peak, so the lab's own AlSi10Mg is enough (MS +5.8 on yield) and the struts can be slimmed further |
| Torch igniter body | strong | 67 | LPBF | Inconel 718 | 0.25 | 26 × 34 × 141 | MINI MIDI M2 M290 M400 DED | small part with internal mixing passages and spark-plug port; cheap to print several |
| Main oxidizer valve body + actuator | possible | 52 | LPBF | 316L | 1.44 | 50 × 82 × 105 | MINI MIDI M2 M290 M400 DED | printed body with integral actuator mount and line bosses; ball and seats stay conventional |
| Main fuel valve body + actuator | possible | 52 | LPBF | 316L | 1.40 | 50 × 80 × 137 | MINI MIDI M2 M290 M400 DED | as the MOV |
| Fin root brackets, 8x | possible | 52 | LPBF | AlSi10Mg | 1.45 | 190 × 190 × 280 | M2 M290 M400 DED | 4 printed root fittings would replace 8 brackets |
| Valve bracket ring (MOV and MFV arms) | possible | 43 | LPBF | AlSi10Mg | 0.16 | 10 × 197 × 197 | M2 M290 M400 DED | topology-optimised arms |
| COPV cradles, 2x (spoked rings) | possible | 43 | LPBF | AlSi10Mg | 0.69 | 197 × 197 × 314 | M290 M400 DED | lattice spokes |
| Avionics bulkheads, 2x | possible | 43 | LPBF (or polymer) | AlSi10Mg | 1.39 | 191 × 191 × 300 | M290 M400 DED | polymer AM usually wins here |
| Fuel tank aft bulkhead (outlet, tunnel socket) | possible | 38 | LPBF | AlSi10Mg; alt. Scalmalloy | 2.30 | 63 × 197 × 197 | M2 M290 M400 DED | rib-stiffened web and integral port bosses could save ~30-40 % mass; O-ring lands must be machined after printing |
| Fuel tank forward bulkhead (press port, tunnel socket) | possible | 38 | LPBF | AlSi10Mg; alt. Scalmalloy | 2.28 | 63 × 197 × 197 | M2 M290 M400 DED | as the aft bulkhead |
| LOX tank aft bulkhead (outlet, anti-vortex baffle) | possible | 38 | LPBF | AlSi10Mg; alt. Scalmalloy | 2.26 | 96 × 197 × 197 | M2 M290 M400 DED | anti-vortex baffle prints integral; needs cryogenic tensile and LOX-compatibility (impact) testing of the printed alloy first (see #254) |
| LOX tank forward bulkhead (press inlet, vent port) | possible | 38 | LPBF | AlSi10Mg; alt. Scalmalloy | 2.24 | 63 × 197 × 197 | M2 M290 M400 DED | as the LOX aft bulkhead |
| Nose tip (hollow, bonded into the shell) | possible | 35 | LPBF | Ti-6Al-4V | 0.15 | 37 × 37 × 91 | MINI MIDI M2 M290 M400 DED | small, heat-tolerant; low value |

Conventional parts (score < 30):

- Fuel tank wall (8 in x 0.125 in tube): tube stock; printing an 8 in tube is slower and heavier than buying it
- LOX tunnel through the fuel tank (O-ring sealed at both bulkheads): tube stock; printing an 8 in tube is slower and heavier than buying it
- Fuel tank radial bolts, 40x M8: catalogue fasteners
- Intertank (press-line pass-through): tube or plate stock, or composite layup, is cheaper and lighter
- Intertank radial bolts to the fuel tank, 8x M6: catalogue fasteners
- LOX tank wall (8 in x 0.125 in tube): tube stock; printing an 8 in tube is slower and heavier than buying it
- LOX tank radial bolts, 40x M8: catalogue fasteners
- Intertank radial bolts to the LOX tank, 8x M6: catalogue fasteners
- LOX vent/relief valve (bought): bought (COPV, vent valve) or tube
- LOX downcomer through the tunnel, with flange: tube, bellows and fittings are catalogue parts
- LOX line bellows (takes up chill-down contraction): tube, bellows and fittings are catalogue parts
- Fuel outlet nipple: tube, bellows and fittings are catalogue parts
- LOX feed line, MOV to injector: tube, bellows and fittings are catalogue parts
- Fuel feed line, MFV to regen inlet: tube, bellows and fittings are catalogue parts
- Engine bay tube (2 access hatches): tube or plate stock, or composite layup, is cheaper and lighter
- Engine-bay radial bolts to the fuel tank, 8x M6: catalogue fasteners
- Chamber/injector/thrust-ring through-bolts, 12x M6: catalogue fasteners
- Engine-bay radial bolts to the thrust ring, 8x M6: catalogue fasteners
- Fin can / aft airframe tube: tube or plate stock, or composite layup, is cheaper and lighter
- Fin-can radial bolts, 8x M6: catalogue fasteners
- Fins, 4x (CFRP plate): tube or plate stock, or composite layup, is cheaper and lighter
- Pressurant bay tube: tube or plate stock, or composite layup, is cheaper and lighter
- Press-bay radial bolts, 8x M6: catalogue fasteners
- Helium COPV, 9 L / 31 MPa (bought): bought (COPV, vent valve) or tube
- Pressurant line to LOX tank (1/4 in): bought (COPV, vent valve) or tube
- Raceway fairing over the fuel-tank press line: tube or plate stock, or composite layup, is cheaper and lighter
- Pressurant line to fuel tank (1/4 in, in the raceway): bought (COPV, vent valve) or tube
- Avionics coupler + switch band: electronics and composite
- Avionics sled: flight computers, GPS, radio, batteries: electronics and composite
- Avionics coupler bolts to the pressurant bay, 6x M6: catalogue fasteners
- Recovery U-bolt: soft goods and catalogue hardware
- Recovery bay tube: soft goods and catalogue hardware
- Recovery-bay coupler bolts, 6x M6: catalogue fasteners
- Drogue + main parachutes, shock cord: soft goods and catalogue hardware
- Nose cone shell (von Karman, 4.5:1) with shoulder and bulkhead: composite shell
- Rail buttons, 2x: tube or plate stock, or composite layup, is cheaper and lighter
