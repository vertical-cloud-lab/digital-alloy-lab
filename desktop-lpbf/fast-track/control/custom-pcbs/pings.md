# Drafted follow-up pings (issue 552)

Drafted for Sterling to post as new issues, modeled on issue 551. The first is for the one board marked custom now:
post it soon enough for its run to finish before the JLC order goes in with 551's board (about Dec 22). The other
two are for the boards marked custom later: hold them until after first coupons.

---

## 1. Now: the piston and hopper board

**Title:** FT-1 piston and hopper board: KiCad layout, ngspice and interference simulations, firmware, and a narrated
layout video

@claude+opus **Take FT-1's piston and hopper board (issue 552's one custom-now board) from its draft schematic to a
JLC-ready KiCad design, with simulations, firmware and a narrated layout video. It goes in the same JLCPCB order as
issue 551's scan controller.**

**Start from issue 552's draft** in `desktop-lpbf/fast-track/control/custom-pcbs/` (PR 554, branch
`claude/custom-pcbs-survey-20261217`):
- the README's "The piston and hopper board": what it does, isolation, safe states, pin map, the review fixes (an
  independent check against the datasheets, all seven folded in) and the open design checks;
- `phb_netlist.py`: every part, pin and net, with a check that no net crosses the isolation barrier, and the sheets
  it draws in `img/`;
- `phb_parts.py` (the parts, read live from Digi-Key and JLCPCB), `cap_check.py` and `out/budget-adds.csv` (the
  budget rows).

**Coordinate with issue 551:**
- Check its branch (`claude/scan-controller-pcb-20261217`) at the start and every 30 minutes. Share blocks where
  they match (the Pico 2 socket, USB, the 24 V input protection, LEDs and test points), and say on 551 which sheets
  you took or gave.
- Build this board with 551's pipeline rather than a new one. As of 09:23 UTC on Dec 17 its `kicad/` folder had
  `design.py`, `gen_sch.py`, `gen_pcb.py`, `jlc_parts.py`, `export.py` and `check_netlist.py`, with Gerbers, DRC and
  ERC reports, and a JLC BOM and CPL in `kicad/out/`.
- Plan one JLCPCB order: two designs (or one panel), one DHL shipment, ordered by about Dec 22 so the boards land the
  first week of January. For this board, 5 PCBs with 2 assembled, the lean order 552's cap check prices, unless the
  cap has gained room by then.

**The board:**
- A KiCad 9 schematic from `phb_netlist.py`. Check every pin against KiCad's symbol and the datasheet, close the open
  design checks in 552's README, and keep the isolation check passing (update the netlist with the design).
- A 4-layer layout, about 100 x 72 mm, on a Phoenix UM 72 DIN carrier:
  - pluggable terminals along the edges, grouped by domain: 24 V, 12 V and the vibrator, 48 V in and out, the
    CL42T's signals, the AS5311, the prox switches;
  - the Pico 2's socket with its USB reachable;
  - a visible isolation gap with no copper under the barrier parts. Every domain is SELV (under 60 V), so this is
    functional isolation: keep at least 2 mm between domains;
  - the 48 V pass-through sized for 3.75 A, and the Hall sensors' primaries on short, wide copper.
- JLC's DRC, and each part's stock and price read live from JLC's parts library (the Pi rig if blocked). Gerbers,
  BOM and CPL in JLC's format.

**Nothing in the safety chain goes on this board:** the G9SE-201, the E-stop, the lid, tube and key switches, the
bimetal switches, K1-K7 and the CN708. If the layout seems to need a chain signal, it reads a spare contact through an
isolated input, as issue 490's monitor does.

**Simulations (each with the setup, results and a plain conclusion):**
1. **ngspice:**
   - the SSI link to the AS5311 over 2 m of shielded cable (5 V CMOS, 33 Ω series): edges, ringing and timing margin
     at 250 kHz and 1 MHz;
   - the SN74ACT126 into the CL42T's 5 V opto inputs (the input's LED and resistor from its manual, or a typical one)
     over 0.5-2 m, at the top step rate: the input current must stay within 7-16 mA;
   - the isolated 5 V: the URB2405S-6WR3 and C27 through a 24 V hot plug, and the Pico on USB alone with the 24 V
     off (what the 1 kΩ resistors and the input clamps let into the 5 V rail);
   - the DRV8876's pulse and brake with a motor model (12 V, 0.45 A running, its start current), the current trip
     (IPROPI) and F3's PTC;
   - each ACS724, divider, RC filter and ADC: bandwidth, noise, and the smallest load change it can see over one
     stroke, for the piston and for the recoater;
   - the 24, 12 and 48 V inputs: TVS, fuse and reverse polarity under a surge and a hot-plug;
   - the safe-state timing: the worst case from a hung firmware to the step outputs high-Z and the vibrator braked
     (the TPS3823, the RP2350's watchdog, the heartbeat).
2. **Interference:** near-field coupling from the CL42T's motor leads, the heater SSRs and their leads, and the 48 V
   pass-through into the SSI cable, the ADC nets and the switch inputs. Take placement from FT-1's CAD
   (`cad/ft_electrical.py`). Recommend the board's place on the rail, the cable routes and the shield grounding.
3. **Thermal:** the board at the cabinet's ambient air (up to about 44 °C, as in 551).

**Firmware and `ftctl`:**
- Pico 2 firmware in the same toolchain as 551's:
  - a PIO step generator (ramps, counts, and the over-travel check before each pulse);
  - a PIO SSI reader;
  - the three currents sampled in step with each stroke;
  - the USB CDC protocol and the heartbeat.
- Test the PIO programs in an emulator and the protocol on the host, in CI.
- Add an `ftctl` backend for the BYU piston with the Zaber piston's interface, and feed the stroke-current traces
  (piston and recoater) to issue 490's `stroke.py`.

**Housing:** the board sits on its DIN carrier inside the grounded cabinet.
- Show whether that is enough, or recommend a DIN housing.
- CAD it in CadQuery, as the rest of FT-1, on the rail in the cabinet model with its cable routes, and check for
  clashes.

**Video:** narrated, 6-10 minutes, Kokoro voice as in the lab's other videos. Show:
- the board in KiCad's 3D renders, walking through each part's placement and why:
  - the four domains and the isolation gap;
  - the connector edges;
  - the Hall sensors, the H-bridge and the watchdog;
- the simulation results as clean plots;
- the board on the rail in the cabinet, with its cables to the piston, the recoater and the hopper.

Use minimal on-screen text in large type (24-28 pt minimum), an SRT caption file, and chapters. Upload it under
CLAUDE.md's YouTube rule and give the link.

**Deliverables:** in `desktop-lpbf/fast-track/control/custom-pcbs/piston-hopper/`, with a README that opens with the
answer:
- the KiCad files, Gerbers, BOM and pick-and-place;
- JLC's price for 5 assembled and 5 bare boards, read live, beside 551's;
- the simulation decks and results;
- the firmware and its tests;
- the housing CAD;
- the video's render scripts.

**Budget:** hardware stays under the $35,000 `now` cap. Move 552's rows (`out/budget-adds.csv`) into
`budget-35k/adds.csv` at the live price, numbered after 551's, and keep `budget.py`'s check passing.

**Branch:**
- Create `claude/piston-hopper-pcb-<date>` from `claude/custom-pcbs-survey-20261217`, or from
  `claude/desktop-lpbf-fast-track` once PR 554 is merged.
- Open a stacked PR early.
- Push only with `git push origin HEAD:<that branch>`. Never push to `claude/desktop-lpbf-fast-track` or `main`.
- Rebase before each push, and push at least every 30 minutes.

**Time:** plan the full 6 hours, with a timed plan in your tracking comment:
- the schematic and layout by about hour 2;
- the simulations and firmware by hour 4;
- the video render by hour 5;
- a review pass, then the upload.

Run sub-agents in parallel for the simulations, the firmware and the video. Re-mint the token before minute 55 of
every hour.

**Style:** US spelling. Label every number as simulated, model or estimate.

**Slack:** post once to #lpbf-build with the video link and the board's cost, following the `lpbf-slack` skill.

**Follow-ups while you run:** at the start, launch a background sub-agent that polls this issue every 2 minutes for
new comments by `sgbaird` that start with "Follow-up for the running job", and passes each one to you. Fold each one
in, and check once more before your final push.

**End with:**
- the video link and chapters;
- the board's cost and lead time, beside 551's;
- each simulation's conclusion;
- the housing choice;
- two lists, done and not done.

---

## 2. After first coupons: the Pi I/O HAT

**Title:** FT-1 Pi I/O HAT: one isolated board in place of the MCC HATs, the opto board, the MOS modules and the
RS-485 adapter

@claude+opus **After FT-1's first coupons, design one Pi 5 I/O HAT that replaces the I/O node's bought boards, from
issue 552's row 3, with simulations and a narrated layout video, as issue 551 and the piston and hopper board's
issue did.**

- **Start from:**
  - 552's README: row 3 and "For later: the Pi I/O HAT" (its block diagram, `img/hat-block.png`, and its key parts,
    read live by `later_parts.py`: 16 isolated inputs, 8 outputs, 8 4-20 mA inputs, 6 thermocouples, RS-485 and a
    watchdog);
  - `control/io-list.csv` as it stands then, and re-size the channel counts to it;
  - the `ftctl` drivers (`pinode.py` uses MCC's `daqhats` today);
  - the piston and hopper board's KiCad blocks (isolated inputs, watchdog, power entry).
- **The board:**
  - isolated 24 V inputs for every opto-board channel and issue 490's monitor inputs;
  - isolated outputs for the PLC-RSC relay coils, off at boot (the MOS modules float today);
  - the 4-20 mA inputs and thermocouple channels the MCC HATs give now;
  - isolated RS-485;
  - a hardware watchdog that drops every output.
- **Nothing in the safety chain goes on it.** The listed relays stay at the loads; the HAT reads spare contacts only.
- **Simulations:** 4-20 mA accuracy and protection, thermocouple noise and cold-junction error next to 24 V
  switching, output timing at boot and on a watchdog trip, interference from the cabinet's SSRs and drives.
- **Software:** new `ftctl` drivers in place of `daqhats`, tested against the old ones on the bench.
- **Deliverables, budget, branch, time, video, Slack, follow-ups and the closing lists as in the piston and hopper
  board's issue.** Its cost goes in the `later` list, not the `now` cap.

---

## 3. After first coupons: the photodiode front end

**Title:** FT-1 photodiode front end: MON4's buffered split, issue 451's return ring and MON10's front end on one
board

@claude+opus **After FT-1's first coupons, and once MON4, MON8 or MON10 is back in the plan, design one photodiode
front end from issue 552's rows 4 and 11, with simulations and a narrated layout video, as issue 551 did.**

- **Start from:**
  - 552's README: rows 4 and 11 and "For later: the photodiode front end" (its block diagram, `img/pd-block.png`, and
    its key parts, read live by `later_parts.py`);
  - `pd_sim.py`, the ngspice check with TI's OPA380 model. Keep its two findings: the reference at 0.5 V, not 0.1 V,
    and a fourth gain of 3 MΩ, since 10 MΩ misses 100 kHz;
  - `cad/vendor/monitoring/extensions.md` (E6, the buffered split), issue 451 (the return ring) and
    `control/README.md` §12 (MON10).
- **The board:**
  - the buffered split of the PDA36A2's output for MON10;
  - transimpedance amplifiers for the return-ring photodiodes;
  - MON10's 0-10 V stage, reusing 551's isolated 0-10 V block, with its enable relay kept a bought, listed part.
- **Not safety:** a return-photodiode trip on the laser gate is machine protection, and it acts through 551's gate,
  never the chain.
- **Simulations:** TIA gain, bandwidth, noise and stability with each photodiode's capacitance, the split's
  crosstalk, and pickup from the laser's supply and the scan head's cables.
- **Calibration:** a plan to compare it with the PDA36A2's published gain and NEP on the bench, which papers will need.
- **Deliverables, budget, branch, time, video, Slack, follow-ups and the closing lists as in the piston and hopper
  board's issue.** Its cost goes in the `later` list.
