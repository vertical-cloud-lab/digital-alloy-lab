# Dec 30 fit check: do the parts ordered together fit together?

Scope: the BUY, HOLD, PICK and ONLY IF lines of `shop/out/jan4-final.csv` (513 lines), checked against the design
sources and the makers' pages, never against this PR's own summaries. The design sources were `cad/`, `fab/parts.py`,
`control/`, `cooling/`, PR 506 (`claude/ft1-wiring-gas-20261217`: `wiring/GAS.md`, `wiring/out/*.csv`,
`wiring/README.md`, `wiring/make_drawings.py`), PR 562, and the audit branches. Line ids (L###, A8-..., R6-...) are the
list's `id` column. Proposed changes are in [`ops-fit.csv`](ops-fit.csv). The judgment calls are below, marked
**(J)**, and are not in the ops file.

Severity: **W** means the wrong part would arrive (it won't fit or won't work), **M** means a piece is missing, and
**C** means cosmetic (the text is wrong, the part is right).

Changes already proposed by the other Dec 30 re-checks, which this check agrees with and does not repeat:
- L107, L109, L110, L059 DROP (MK-15a/b/c), in `ops-audits-1-2.csv`;
- L195 to 3 packs, and L185's text to 12/3, in `ops-audits-5-6.csv`;
- L025 to 40 ft, in `ops-audits-5-6.csv`. Field-cables.csv needs 2.53 m for the ±15 V run plus 8.47 m for A41's four
  runs, 11.0 m (36 ft) in all, so 40 ft does it.

## 1. Threads and ports (gas, cooling, exhaust)

| Lines | What doesn't fit | Source | Fix | Sev |
|---|---|---|---|---|
| L236 (SS-600-1-8, qty 1) | In the re-plumbed line, the RMC-104 sits after tee B, so both of its 1/2 NPT back ports go to 3/8 in. tube. That takes two 3/8 tube × 1/2 MNPT connectors, and the list buys one. The one bought was for the outlet; the old inlet went hose → 79215A713 → 50785K66 bushing. | PR 506 `wiring/GAS.md:25-36` (chain); `cad/vendor/gas-vacuum/gv_model.py` (old chain); Dwyer RMC: 1/2 NPT back connections (L230 text) | L236 qty 2 (ops). L296 (50785K66) then has no place: drop it, or keep it as a spare **(J)** | M |
| none | The diffuser 8360T12 (1/4 MNPT) screws into "a 3/8 in. tube × 1/4 FNPT adapter on the inside of a 3/8 in. bulkhead union". No line buys that adapter. | `GAS.md:180`; GAS.md itself says the panel's tube fittings were "not counted against the re-plumbed line" (`GAS.md:264`) | New line R-FIT-SS6074: Swagelok SS-600-7-4 (3/8 tube × 1/4 FNPT female connector; identity read on Swagelok's page Dec 30) | M |
| A8-A50-PR-506 (orifice E-81-SS), L297 (79215A713), L298 (hose), L231 (25GX) | The orifice is a 1/4 NPT male nipple on both ends. The parts on either side of it are male too: the 79215A713 is CGA 022 male × 3/8 MNPT, and the 25GX outlet is 9/16-18 (B-size, male by convention). Every placement needs female adapters, and none is on the list. The placement isn't settled either: GAS.md puts the orifice after the hose, at the panel (`GAS.md:29`, and drawing B1 holds it, `make_drawings.py:248`); A50's text and audit 5 (safety `README.md:864-866` on the audit-5 branch) put it "right after the regulator". | O'Keefe E type: 1/4 NPT male both ends; Harris catalog (25GX-145-580: 9/16-18 RH outlet, 5/8-18 adaptor included) | New PICK line R-FIT-REG-END, which lists the halves for both placements. Pick one placement (audit 5's, at the regulator, also caps flow into the hose) **(J)** | M |
| A8-A51-PR-506 (relief, 1/4 NPT male), G-PSW (PICK) | GAS.md has the 40 psig relief on a tee after the regulator, and G-PSW reads the regulator's outlet. The 25GX has one outlet and no spare port, and no line buys the tee. | `GAS.md:25-29`; Harris catalog (only the two gauges) | In R-FIT-REG-END: a 1/4 NPT female tee or cross on the regulator-end block | M |
| none | The decay test plugs the HEPA housing's outlet "with a pipe plug". 5169K72 is 1/2 NPSC female, which takes a 1/2 NPT male plug, and no line buys one. The Magnehelic's surface mount takes three #6-32 screws, which Dwyer doesn't supply. | `GAS.md:245`, `GAS.md:207`; Dwyer A-27 bulletin (`assets.dwyeromega.com/spec/2000_1.pdf`) | New PICK line R-FIT-GAS-SMALL | M |
| L307 (Fastenal 922205827 vent valve) | The ends aren't readable (Fastenal returns 403, and the number isn't indexed). GAS.md runs it 3/8 bulkhead → valve → 50 mm stub. If its ends are 3/8 FNPT, it needs one SS-600-1-6 (3/8 tube × 3/8 MNPT, identity read on Swagelok's page) and a 3/8 NPT nipple for the stub. | `GAS.md:163` | Read the ends on arrival, or in the cart. If FNPT, add 1 × SS-600-1-6 and a nipple **(J)** | M? |
| A8-A54-PR-506 (purge tee and ball valve) | It's a brass compression tee and a brass ball valve on 304 stainless tube, between the 316 tees. Brass ferrules on stainless tube don't grip reliably, and the makers don't rate mixed materials. The ball valve's ends are unspecified. | the line's text; L357 (304 tube) | Buy a fourth SS-600-3 for tee P, and a 3/8 ball valve with 3/8 tube-fitting ends (or FNPT plus 2 × SS-600-1-6) **(J)** | W? |
| L234 (PTFE 1/4 in. tube) in L239 and L232 | PTFE tube in stainless two-ferrule fittings cold-flows. Swagelok wants a tube insert for soft plastic tube. | Swagelok tube-fitter's manual (inserts for plastic tube) | Add 2-4 SS-405-2 class inserts, or run the trace line in the 1/4 316 tube from L299 **(J)** | W? |
| L264 (dump tap-water kit, PICK) | The kit ends in hose thread. The dump line is 3/8 in. barbed hose. No GHT × 3/8 barb is named. | L264 text; the dump chain below | Put a GHT female swivel × 3/8 barb into L264's pick **(J)** | M |
| L226 (801-6 Push-Lok, 19 ft) vs the dump hose | The dump's barbs (L268-L270) are Parker HBL Push-Lok barbs, which need no clamps on 801 hose. If the dump uses 3/8 × 1/2 vinyl hose instead, it needs clamps, and its 12.7 mm OD is under L276's M25 13-18 mm gland. L226's text counts the loop only. | L226, L268-L270, L276 texts | Run the dump on 801-6 (15.9 mm OD fits the gland), and add its length (about 2 × 3 m) to L226 **(J)** | M? |
| L154 (HOLD, BSPP adapters for the laser), L126 (PICK) | Loop R's joint table: about 24 joining parts and 24 clamps sit inside L126 ($375) with no part numbers. Audit 6's table J1-J20 and D1-D9 still stands. Checked here: every NPT size on a named part has its mate on L126's scope. | audit 6 `cooling-joints.md` (origin/claude/audit-ft1-dec26-electrical-cooling) | Pick L126's parts from audit 6's table before Jan 4; L154 waits on the laser's threads **(J)** | M |
| L201 (2 × gauge, 1/4 MNPT back), L180, L145, L202, L147, C1-RELIEF2 | Each has a named port (1/4 MNPT, 3/8 MNPT, 3/8 FNPT, 3/8 MNPT × 1/2 FNPT), and all their mates are inside L126. Nothing on the BUY lines mates with them directly. | each line's text | as above | - |

### The chains drawn

Every joint is listed as two halves, with the line that buys each. **missing** means no line or bought row has it.

**A. Argon supply, re-plumbed (GAS.md §1).** The stretch from the cylinder to the hose is described with the
orifice at the regulator, audit 5's placement:

```
cylinder CGA 580 ── L231 25GX inlet nut (CGA 580)                                  ok
25GX outlet 9/16-18 M ── [B-size F swivel x 1/4 MNPT]                              missing (R-FIT-REG-END)
  ── [1/4 FNPT tee/cross] ── A51 relief 1/4 MNPT; G-PSW (PICK, port to match)      tee missing (R-FIT-REG-END)
  ── A50 orifice E-81-SS 1/4 MNPT x 1/4 MNPT
  ── [1/4 FNPT x B-size 9/16-18 M]                                                 missing (R-FIT-REG-END)
  ── L298 hose 9/16-18 F nuts both ends ── L297 79215A713 CGA 022 M x 3/8 MNPT
  ── [3/8 tube x 3/8 FNPT, SS-600-7-6] ── 3/8 tube (L357)                          missing (R-FIT-REG-END)
  ── tee A (L235 SS-600-3)
       run:    tube ── L233 N2404-06-04 ── L334 G-01 (8077K237, 1/4 FNPT) ── A66 hex nipple 1/4 MxM
               ── L302 main needle 7833K76 (1/4 FxF) ── L233 N2404-06-04 ── tube ── tee B
       branch: tube ── L233 ── L302 low-flow needle ── L233 ── tube ── L233 ── L293 G-02 ── L233 ── tube ── tee B
  tee B (L235) ── tube ── L236 SS-600-1-8 ── L230 RMC-104 inlet 1/2 FNPT            2nd SS-600-1-8 missing (L236 qty 2)
  RMC-104 outlet 1/2 FNPT ── L236 SS-600-1-8 ── tube ── tee 3 (L235)
       branch: tube ── L233 ── L293 G-03 1/4 FNPT ── L284 EM25 breather 1/4 MNPT
       run:    tube ── tee P (A54: brass, see above)
            run:    3/8 feed ── L241 N2700-LN-06-06 (bulkhead) ── L237 SS-400-R-6 ── 1/4 tube (L299) ── MK-11a
            branch: A54 ball valve ── tube ── L241 bulkhead (left wall, low) ── [SS-600-7-4] ── L321 8360T12
                                                                                    SS-600-7-4 missing (R-FIT-SS6074)
```

If the orifice instead stays at the panel (GAS.md:29), the 25GX outlet goes straight to the hose, the relief tee
still needs B-size halves, and after the 79215A713 the chain goes [3/8 × 1/4 FNPT reducing coupling] → orifice →
[SS-600-7-4] → tee A.

Count check: N2404-06-04-SS appears at 7 places (G-01 in, main needle out, low needle in and out, G-02 in and out,
G-03), and L233 buys 7. SS-600-3 appears at 3 places plus A54's tee P, and L235 buys 3. N2700-LN-06-06 is needed for
feed, purge and vent, and L241 buys 3.

**B. Box exhaust and trace sample (gv_model.py).**

```
T3 bed: MK-27c stubs ── 2 x L336 SS-810-6-6 ── 1/2 tube (L358) ── L326 bulkheads 1, 2
Ø40 bed: MK-11b ── 3/8 tube ── L336 SS-810-6-6 ── bulkhead 1; bulkhead 2 capped L238 SS-810-C
outside: 2 x L324 N2406-08-12 ── L325 N2603 3/4 tee ── 3/4 stub (L359) ── L323 N2404-12-12 (3/4 MNPT)
  ── L328 CB75 (3/4 FNPT both) ── L286 216P-12-8 (3/4 M x 1/2 M) ── L301 5169K72 (1/2 NPSC F) + L300 HEPA
  ── outlet: G-DUCT (HOLD) / G-VENT (PICK); decay-test plug missing (R-FIT-GAS-SMALL)
trace: CB75 1/8 tap ── L239 SS-400-1-2 ── L234 PTFE 1/4 (insert?) ── L232 N2404-04-04 ── G-04 (L293)
  ── L232 ── 1/4 316 tube (L299) ── AO3000 sample inlet: 1/4 in. stainless compression, fittings and isolation
     valves included (Process Insights Series 3000 datasheet)                                    ok
```

Every joint has both halves. L336 qty 3 = 2 (T3) + 1 (Ø40) checks.

**C. Box pressure tap.** A53 (1/8 NPT bulkhead with a 3/16 barb, 3/16 ID tube) runs to the A52 Magnehelic. Its two
1/8 NPT-to-tube adapters ship with it (Dwyer). Only the three #6-32 screws are missing.

**D. Beam-dump water (tap water, single pass).**

```
tap ── L264 kit (vacuum breaker, regulator, ball valve; GHT out) ── [GHT x 3/8 barb] missing (J)
  ── 3/8 hose ── L210 flow switch (PICK) ── hose ── L276 M25 gland (box wall) ── hose ── L268 126HBL-6-4
  ── L266 MS10M-14N-B (1/4 MNPT x 10 mm push-in) ── Kentek ABD-2CNP 10 mm tube (bought) ... out the same way:
  ── L268 ── hose ── L269 125HBL-6-4 ── L225 tee (1/4 FNPT) + L224 TC-T-NPT probe ── L269 ── hose
  ── L270 126HBL-6-6 ── L223 FT-110 (3/8 MNPT) ── L270 ── hose ── drain
```

The second tee and probe sit on the inlet leg, at L225 qty 2 and L224 qty 2. Counts: L269 4 = 2 tees × 2, L268 2,
L270 2, L266 one pack of 5 for 2 ports. All halves are present except the GHT barb.

## 2. Voltages and currents

| Lines | Check | Source | Result | Sev |
|---|---|---|---|---|
| L281 KT-CP0013 × 8 on HRP-600-24 (bought), A494-3 F1 FAZ-B20-1, E4-FUSE + E4-FUSE-LINK 5 A, L319 D1D20 | The heater is 24 V 50 W (2.1 A). 8 × 50 W = 400 W, 16.7 A, under the 20 A F1, the 25 A supply and the 20 A SSR. The 5 A fuse per heater is right, and F1 is rated 48 VDC. | LulzBot page (24 V 50 W); AutomationDirect API (FAZ-B20 240 VAC / 48 VDC) | ok | - |
| L162 MOS 5VTTL × 8 driven by the Pi's 3.3 V GPIO | The module switches on at about 2 V, off at about 1 V, so 3.3 V works. It needs +5 V on its own terminal, which PR 506 feeds from G4 (X2:15). Its output (100 mA, sourcing) drives the PLC-RSC coils (9 mA), never a valve. | Weidmüller datasheet (Conrad copy); PR 506 `wiring/out/terminals.csv:28`, `wire-list.csv:110-113` | ok. `control/io-list.csv` P-03 still says "ULN2803A", which is stale | C |
| L163 PLC-RSC-24DC/21 contacts → valves L334 (0.54 A, about 13 W), L293 (10 W) | The contacts are rated DC13 2 A at 24 V, and S2-SUPPRESS diodes sit across each coil. | Phoenix datasheet (TTI copy); McMaster 8077K237; GC S30 spec | ok | - |
| L384 Teensy 4.1 (3.3 V) ← L381, L382 PNP 24 V prox | C18-HOST-BITS carries 22 k / 3.3 k dividers: 24 V → 3.1 V. | C18-HOST-BITS text | ok | - |
| L179 DLI IoT relay (12 A) ← L167 booster (5.0 A) + chiller | The CW-5200 (L014, up to 5.4 A) plus the booster draw 10.4 A, under 12 A. The CW-6000 (L156, up to 10.2 A) plus the booster draw 15.2 A, over the relay's 12 A breaker. | L014, L156, L167 texts | If L156 is the chiller taken, the booster and chiller can't share the DLI relay **(J)** | W (if L156) |
| L103 DDR-30G-12 → L402 QFF-130 (12 V) | ok | | ok | - |
| L150 HDR-60-5 (6.5 A) → Pi 5 + MOS 5 V side + LED trigger | ok. The USB hub (A8-C2-new) has its own supply. | | ok | - |
| L317 CWBS18 coil 24 VDC, L260 stack light 24 V, L253 pilot 24 V, L247 G9SE 24 V, L387 fan 24 V, L316 SOLO 24 VDC with voltage-pulse output into D1D20 (3.5-32 V in) | ok | AutomationDirect API | ok | - |
| L183 Q1 FAZ-C15-2 on L185 12/3 SJOOW (20 A cord) with L158 5-15P | The breaker and cord are fine. L158 is sold "for a 14/3 cord", and 12/3 SJOOW is 10.5-12.1 mm OD (Helukabel). Fastenal's page (0701958) can't be read, so the plug's cord-grip range is unknown. | Helukabel M11131802 datasheet | Read the 5-15P's grip range before ordering; most industrial 5-15Ps take 0.25-0.65 in. **(J)** | W? |

## 3. Connectors and cables

| Lines | What doesn't fit | Source | Fix | Sev |
|---|---|---|---|---|
| L207 HARTING 09670090344 (DE-9 hood) × 2 on L025 A3092012-1 | The hood's cable entry is 3-9.5 mm, and the ±15 V cable is 11.4 mm OD. It won't pass the strain relief. | HARTING product page 09670090344 (cable diameter 3-9.5 mm); PR 506 `wiring/out/field-cables.csv` (A3092012-1 11.4 mm) | Pick a DE-9 hood with an entry of at least 12 mm, or run the 1 m at the head end in a thinner shielded cable spliced in a box. Note added on L207 (ops). | W |
| L195 BMSPX-21-W (M16, 5-10 mm) on the small cables | Seven M16 holes carry cables under 5 mm: tc_ch0 to tc_ch3 (4.0), vibrator (4.0, and L401 says about 3), k3_stop (4.1), fan (4.5). L195's own text counts on the HUMMEL's reducing insert, but the Bimed substitute has no insert (cut sheet: nut and washer only). | `field-cables.csv`, `holes-cabinet-body.csv` (18 M16); AutomationDirect BMSPX-21-W cut sheet; WIR-Cable-Glands catalog | New line R-FIT-GLAND16S: BM-ENX-21-W (M16, 4-8 mm, $3.25 per 5, in stock) × 2 packs. Build the vibrator's 3 mm cable up with one layer of heat shrink (L294). That leaves 11 M16 holes for BMSPX-21-W, so L195 at 3 packs (15) is right. | W |
| L189 Weidmüller 9025770000 (0.34 mm², 22 AWG); no 0.5 mm² or 1.5 mm² ferrule on the list | The core maps land 134 field-cable cores of 0.5 mm² (20 AWG) at the cabinet (L602018-1, A3092012-1, A3092004-1, H62023-1). A 0.34 mm² ferrule won't take 0.5 mm², and L190's 18 AWG one is loose on it. The 16 AWG wires have no ferrule either: the Pi's 5 V feed and the four valve cords' 12 cores. AutomationDirect's 20 AWG ferrule (V30AE000006) is out of stock. | PR 506 `wiring/out/core-maps.csv` (134 cores), `wiring/README.md:92-98` (ferrule table, no 0.5 mm² row); Weidmüller 9025770000 = 0.34 mm²; AutomationDirect API Dec 30 | New BUY line R-FIT-FER16 (V30AE000049, 16 AWG, 500, $16.50, in stock); new PICK line R-FIT-FER20 (0.5 mm², about 300) | M |
| none | Twin ferrules: PR 506 calls for 2 × 1.0 mm² at X4:19, 20, 22 and the X2 bridges, and 2 × 2.5 mm² at X1:4, 5, 7, 8. No line buys them. | `wiring/README.md:118-128` | New PICK line R-FIT-TWIN | M |
| L295 V70SV004001 | The row asks for Panduit BS18-C (22-18 AWG, non-insulated, under heat shrink). The substitute is 20-18 AWG, PVC-insulated, 100 per pack. The splices join the heaters' leads and the probes' TT-K-24 leads (22-24 AWG) to the 18 AWG PTFE extensions (L292) next to the hot block. A 20-18 barrel won't crimp a 22-24 AWG lead, and PVC is the wrong jacket by a 200 °C block. | AutomationDirect API ("20-18AWG PVC INSUL"); LulzBot page (22-24 AWG leads) | Buy the row's BS18-C (or another 26-18 non-insulated splice) instead. Note added on L295 (ops). | W |
| L023, L261, L262 (Phoenix MSTB/MC plugs) into the board's KEFA KF2EDGR-5.08-2P / -3.81-4P / -5P headers | Cross-brand. The KF2EDGR is built to the Phoenix MSTBA/MCV profile, and they usually mate, but the lock tab can differ. | `control/scan-controller/kicad/out/jlc/scan-controller-bom.csv` | Try one plug on the round 6 board when it lands; KEFA's own 2EDGK plugs are the fallback **(J)** | W? |
| E4-FUSE (8 × UT 4-HESI) | No end cover for the eight-block strip. R6-FUSE-END (3047028) is for the single R6 fuse. | E4-FUSE, R6-FUSE-END texts | Add one more end cover of the UT 4-HESI's type (check Phoenix's accessory list for 3046032) **(J)** | M |
| R6 lines vs `control/scan-controller/enclosure/out/enclosure_bom.csv` | The box screws listed there appear on no R6 line: 4 × M3 × 6 flat head (ISO 10642 A2), 7 × M3 × 6 pan head (ISO 7045 A2), 7 × M3 external-tooth washers, 4 × M4 × 12 pan head with washers. | enclosure_bom.csv | New PICK line R-FIT-R6-SCREWS | M |
| L221 (HOLD, M12 mates for the laser's INTERLOCK and RESET) vs L256 (BUY, the G9SE-to-INTERLOCK cable) | The BUY cable has no connector at the laser end until L221 is released. L221 waits on the laser's connector codes, and the laser landed Dec 29. | L221, L256 texts | Read the receptacles' coding off the laser and release L221 with the Jan 4 order **(J)** | M |
| L383 CD08-0A-020-A1 × 2 (M8 3-pole F) ↔ L381, L382 (3-pin M8) | ok. P1-PARK (PICK), if it is an M8 prox, needs a third cordset. | AutomationDirect API | Add a cordset to P1-PARK's pick if it's a prox **(J)** | M? |
| L373 JB1 glands (3-6.5 mm) ↔ L400 Murrelektronik M8 PUR cordset, PS14S lead | The cordset's OD isn't read. Murrelektronik's 4-pole M8 PUR is about 4.4 mm, which is inside the range. | L373 text | ok if about 4.4 mm **(J)** | - |
| L193 BM-ENX-12-W (M20, 6-12 mm, 10 glands) | Only pm15, mains, block and maybe the spare hole need 6-12 mm. The other M20s take A43's 10-14 mm. The part is light gray, and its text says black. | AutomationDirect API | One pack would do **(J)**. The text is wrong. | C |
| L254 | The text says XW1E-BV403M-R, 3 NC. The part number is BV404M-R, 4 NC. | Digi-Key URL on the line | Item text fixed (ops) | C |
| R6-GLAND-24V (LAPP 53111010, M16, 4-10 mm), R6-GLAND-EMC (4.5-9 mm) ↔ R6-STATUS-CABLE (9 mm or less), H62023-1 scan_24v (8.1 mm) | ok | | ok | - |
| L208 25-pos hood (3-12.5 mm) ↔ L026 5-pair cable | ok | HARTING page 09670250344 | ok | - |

## 4. Sizes (screws, holes, shafts, extrusion)

| Lines | What doesn't fit | Source | Fix | Sev |
|---|---|---|---|---|
| L376 "coupler 8 x 8 mm" (2-pack) | The L244 kit's motor is the 17HS19-2004D-E1K, with a 5 mm × 24 mm shaft and no gearbox. The SFU1204's BK10 motor journal is 8 mm. The coupler must be 5 × 8. The "8 x 8" comes from `pareto/byu-built/research/stage_parts.csv:39` ("the PG5 output shaft is 8 mm"), a geared motor that isn't bought; line 19 of the same file has the 5 × 8. L374's kit also ships with a coupler, and L374 is HOLD. | StepperOnline 1-CL42T-S05-V41 page (search-index copy, medium confidence); Sorotec SFU datasheet (BK10 journal 8 h6 × 15) | L376: HOLD with L374, part "coupler 5 x 8 mm". Check the kit's own coupler first (ops) | W |
| MK-10c holes A (`fab/parts.py:1960-1961`) | Two M3 taps at 12 mm pitch "for D4NS-2CF (est.)". The D4NS mounts on 2 × M4 at about 22 mm (audit 2 F-05). MK-10c is machined Jan 6, and the switches (S5-SHELL-SW) are HOLD, so the holes would be wrong when they're released. | `fab/parts.py:1960`; Omron D4NS drawing via audit 2 | Redraw holes A to the D4NS before Jan 6 (fab, not the list) | W |
| L217 M4 × 35 → MK-02e into MK-02c | MK-02e is now about 26.6 tall, and parts.py still says "M4 x 25 into MK-02c", marked NOT RESOLVED. A 35 leaves about 2.8 mm in MK-02c's 6 mm tap. MK-02e (L118) is HOLD. | `fab/parts.py:838, 845` | Size the screw when MK-02e is redrawn. A 40 (L219) gives about 7.8 mm, more than MK-02c's 6 mm tap **(J)** | W? |
| L280 M3 × 25 (PICK), up through the deck into the Macor block | About 2.8 mm of thread engagement (audit 2 F-03b). | audit 2 fasteners/findings.md | Re-derive the length when the pick is made **(J)** | W? |
| L075 13129 (M6, 45 series) × 22, L087 13049 (M8, 45 series) × 4 | They're 45-series nuts in a mostly 30-series frame, but the design puts them in the 45-4545 posts (E4: "10 × 13129 and M6 × 16 in the 45 posts", "2 × 13049 for the 45 posts"; B2: 4 × 30-4302 on the posts). | `parts.csv:61, 166`; 80/20 and RS datasheets (45-series) | ok | - |
| L074 30-2565 × 10 | It includes 2 × M8 × 16, 2 washers and 2 × 13025 30-series T-nuts each. | 80/20 30-2565 page (search-index copy) | ok | - |
| L077 30-4302 × 58 / L078 13117 × 138 | 58 = E4 26 + B2 4 + L12 7 + B5 2 + B9 7 + tie 4 + C6b 8 checks. | `bom-full/` | ok | - |
| L151 Winford DINP07-PI01M ↔ L144 Pi 5 | "Mount Pi 1, 2, 3, 4, & 5". The M version has M2.5 standoffs. | Winford page | ok | - |
| L063 M3 × 14 (MK-11a), L064 M3 × 16 (MK-11b), L057 M3 × 20 (window stack), L217/L387 fan M4 × 35 | Re-derived from the part thicknesses; ok. | `fab/parts.py` | ok | - |
| make_drawings.py B1 hole c 14.5 mm | It passes the 79215A713's 9/16-18 end (14.29 mm major diameter), with 0.2 mm of clearance. | `wiring/make_drawings.py:296` | Open it to 15.0 mm **(J)** | C |

## 5. Quantities

| Lines | Count | Source | Result |
|---|---|---|---|
| L233 N2404-06-04 × 7, L235 SS-600-3 × 3 (+A54), L241 × 3, L336 × 3, L324 × 2, L326 × 2, L269 × 4, L268 × 2, L270 × 2 | from the chains above | chains A, B, D | ok |
| L236 SS-600-1-8 × 1 | needs 2 | chain A | qty 2 (ops) |
| L195 + R-FIT-GLAND16S | 18 M16 holes = 11 (5-10 mm) + 7 (4-8 mm) | `holes-cabinet-body.csv` | L195 3 packs (other re-check), plus 2 packs of BM-ENX-21-W |
| A43 BMSPX-23-W × 2 packs | 7 cables of 11.4-12.4 mm, plus mains 10.9 mm | `field-cables.csv` | ok |
| L025 | 11.0 m | `field-cables.csv` | 40 ft (other re-check) |
| L248 keys × 3 | 1 for L249 (BUY), 2 for the HOLD half-shell switches | L248, S5-SHELL-SW | 1 now would do; the other 2 could wait with S5-SHELL-SW **(J)** |
| L215 qty 2 | packs (B0015 needs 127) | `bom-full/` | ok |

## 6. Duplicates

| Lines | Finding | Result |
|---|---|---|
| L089 + L242, two 10 ft Unistrut P1000 | L089 uses 300 mm. L242 cuts two wall rails, about 1.2 m. One 10 ft (3.05 m) stick covers both. The A05 wall rails have no channel nuts, bolts or anchors on any line beyond L090's 4 P1010. | Drop L242 and add the rails' nuts and anchors to L089's pick **(J)** |
| L376 vs L374 | The kit already includes a coupler. | under §4 |
| L305, L306 (chain and hooks) vs L320 (H-10677 wall brackets with straps) | The chain was for the stand. The brackets carry their own straps. | Drop both if the brackets' straps are kept **(J)** |
| L011 HDR-150-15 vs bought.csv L6 "pending" | Sterling's Dec 26 note: not bought. | no duplicate |
| L194 + L276 (both BMSPX-25-W) | The heater harness (cabinet) and the dump (box), two uses. | ok |
| L290 + L303 (KMTSS-062U-6) | The plate probe and the well-block probes. | ok |

## 7. Stranded parts

| Lines | Why | Fix | Sev |
|---|---|---|---|
| L050 M5 × 10, L051 M5 × 16, L053 FHSC M5 × 20 | MK-09's only screws (MK-09c A, MK-09d B/C, MK-09a C, `bom-full/`). All six MK-09 plates are HOLD for the redraw (ops 009-014), and L052 is already HOLD for the same reason. | HOLD, waiting on the MK-09 redraw (ops) | M→hold |
| L304 THD37400H box | Four anchors "through the argon stand's base". The stand is gone: the wall rails and L320's wall brackets replaced it. L149's box of 50 covers any other anchor. | DROP (ops) | - |
| L376 | Its partner L374 is HOLD. | HOLD (ops) | - |
| L296 50785K66 | It was the RMC's old inlet bushing, and has no place in the re-plumbed chain. | Drop **(J)**, $ small | C |
| L107, L109, L110, L059 | MK-15a/b/c have gone. | DROP (in `ops-audits-1-2.csv`) | - |
| L329-L333, L322 (Harris header, HOLD) | The pigtails and header are held together, and nothing on a BUY line depends on them (L231 goes straight on the cylinder). | ok | - |
| L209 PU6 tube (HOLD) | The head's water and purge air. O-AIR (PICK) needs tube to the head. | Release L209 with O-AIR **(J)** | M? |
| control/io-list.csv | It has no DAQ channel for L224's two type T probes (the MCC 134's four channels are all type K, P-02), and no input for L223's FT-110 pulse. No PR 506 wire lands either. | Give them inputs (the MCC 128 for a T transmitter, or the opto board for the pulse) or drop L223/L224 **(J)** | M |
