# Changes for PR 294 (FT-1), from Sterling's answers of 2026-12-09

**Status: a list for a later ping on [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294). Not
applied.** PR 294's files live on its own branch (`claude/desktop-lpbf-fast-track`), not on this PR's, and this run
pushes only to this PR's branch. So each change is written out here with the file it belongs in, ready for a run on PR
294 to apply. Read against PR 294's head `555a01d` (2026-11-28).

**Which of this PR's 2026-12-09 decisions apply to FT-1:** all six below.

| Decision | For FT-1 | Section |
|---|---|---|
| Item 5: EHS has approved the aluminum work; BYU's laser safety office found | the day-0 requests get an addressee | §1 |
| Item 3: used purchases are fine; no PRC-made laser | a label check on the used laser; the engraver option dropped | §2 |
| Item 2: the used IPG, tested inside its return window | it is FT-1's laser; two checks added to the acceptance test | §3 |
| Item 6: no go/no-go point | option F and the fallback wording go | §4 |
| Item 18: one powder specification | FT-1's first lots set its provisional numbers | §5 |
| Item 14, reversed: closed-loop capable | modes and interlocks, the controller box, the laser's step response, export control | §6 |

## 1. The laser safety office and its public route (decisions.md item 5)

**File:** `desktop-lpbf/fast-track/day0/README.md` §1, "BYU's laser safety program (the LSO's office)", and the
"Status" and "Who sends them" paragraphs above it.

**Why:** the day-0 laser request had no addressee. Sterling doesn't know who the laser safety officer is, and asked for
the office and its public contact route from BYU's public pages. Contact nobody.

**Add under the §1 heading:**

> **To:** BYU Risk Management and Safety (RMS), which runs BYU's Laser Safety program
> ([risk.byu.edu/ehs/shp/laser-safety](https://risk.byu.edu/ehs/shp/laser-safety); the program page asks for a BYU
> sign-in). RMS's public [Who should I contact?](https://risk.byu.edu/training-matrix/who-should-i-contact) page lists
> a program manager for laser safety, with laboratory, radiation and reproductive-health safety, in RMS's Academic and
> Laboratory Safety office. RMS's public route: its [contact page](https://risk.byu.edu/about/contact-us), the main
> line 801-422-4468 and risk_mgmt@byu.edu; after hours, campus dispatch relays questions to RMS. Read on 2026-12-09
> from BYU's network. Nobody has been contacted.

**Change "Status"** to say the forms are still behind the sign-in, but the office and its route are known (above).

**Change "Who sends them"** to: whoever Sterling names, from a BYU account, to the office above.

**§2 (EHS and the Fire Marshal):** EHS has already approved the lab's aluminum work (Sterling, 2026-12-09; the person
is not named in the repo). Reword §2's opening so the request asks EHS to confirm that the approval covers FT-1's
powder steps and the dust hazard analysis, rather than asking for a first review.

## 2. No PRC-made laser, new or used; used purchases are fine (decisions.md item 3)

- **`desktop-lpbf/fast-track/README.md`, `parts.csv`:** FT-1's laser is already a used IPG, so nothing is swapped. Add
  one line where the used laser is bought (the "Buy the used laser chain now?" question in §7 and the buying checklist):
  read the unit's country of manufacture off its rating label before paying. The listing says neither the country nor,
  for the 2015 unit, which IPG plant built it.
- **The engraver row of the alternatives table** (option E): it is out on two counts now, pulsed-only and PRC-made
  sources. Mark it dropped (decisions.md items 22 and 3).
- **README §7 question 3** ("Buy the used laser chain now?") is answered: yes. Used purchases are allowed on the funds
  (item 3) and the used IPG is FT-1's (item 2). The purchase's mechanics (P-card or PO, the return) are in this PR's
  [`purchasing-used-laser.md`](purchasing-used-laser.md), optional.

## 3. Test the used IPG inside its return window (decisions.md item 2)

FT-1's README already has the acceptance test (the beam into the dump at 10–100 % on a power meter, the status bits, the
fiber end, IPG's answer on back-reflection protection and stand-alone use). Add two checks to it:

- the country of manufacture on the label (item 3);
- the analog power input's step response: whether the unit has the input at all (`control/README.md` §5 already lists
  "whether this unit has an analog input at all, or takes its power only over RS-232"), and how fast its output follows
  a 10–90 % step. In-layer closed-loop control needs it (section 5 below).

This machine (PR 266) budgets a new single-mode laser later; FT-1 keeps the used one.

## 4. No go/no-go point (decisions.md item 6)

- **`desktop-lpbf/fast-track/README.md`:** the alternatives table (§2) calls option F, "Buy a commercial desktop unit (AO
  Metal A30, Xact XM200C, ...)", "the go/no-go fallback". Change that, and any text that makes FT-1's first coupons a
  go/no-go for PR 266: Sterling decided there is
  no go/no-go point and no commercial-unit fallback; the lab builds its own machines. Keep the commercial units only as a
  cost comparison, and say FT-1's coupons feed PR 266's open questions rather than decide whether it is built.

## 5. The powder specification (decisions.md item 18; this PR's `powder-spec.md`)

FT-1 is the first machine to melt our powder, so its first lots are the ones that set the specification's provisional
numbers.

- **`desktop-lpbf/fast-track/README.md` §3.7, "Aluminium powder":** point to PR 266's [`powder-spec.md`](../powder-spec.md)
  for what FT-1's powder is held to: 20–63 µm, at most 5 wt% over 63 µm by sieve and 5 vol% under 20 µm by laser
  diffraction, O ≤ 0.10 %; size, O and H on every atomizer run before runs are blended; flow and density on every lot; a
  lot that fails the fines cap goes to development builds. FT-1's builds are development builds, so a failing lot is
  still usable there, but its record says so.
- **The lot record** (powder-spec.md §8) starts with FT-1's first lot. Weigh every sieve fraction of the first aluminum run:
  that one number replaces the yield estimate (17 % of a run in the cut, PR 175's interval 8–30 %).
- **NFPA 484 is now NFPA 660 Chapter 22** (2025). Change "NFPA 484" in §3.7 and in `day0/README.md` §2's asks to "NFPA 660
  (Chapter 7 for the dust hazard analysis, Chapter 22 for metals, 22.15 for AM)", and add the 5 lb notification (anyone
  storing or processing 5 lb or more of powder notifies the local emergency response agency and keeps a written
  emergency plan, 22.10.1.1), a vacuum listed for aluminum dust, and fines kept under argon in small, labeled, bonded
  containers until passivated (powder-spec.md §6; this PR's `safety.md` §7.4).
- **The spreading numbers** on 20–63 µm are in powder-spec.md §10. FT-1's hopper and blade run on the same cut, and our
  powder is expected to be coarser than the assumed distribution (D10 36–45 µm), so FT-1's first layers are the check.

## 6. Closed-loop capable (decisions.md item 14, reversed)

**Why:** Sterling reversed item 14 on 2026-12-09. Once the right sensors are installed, the machine's software is to be able
to change the laser power, the scan path or the settings during a build in response to them. This PR's
[`monitoring/closed-loop.md`](../monitoring/closed-loop.md) is the plan, and its §7 says which parts apply to FT-1. FT-1 is
where the modes are tried first: cheaper, and with the used laser.

- **`desktop-lpbf/fast-track/control/README.md`, a new section "Closed-loop capability":**
  - The three modes and the interlocks a person controls, as in closed-loop.md §1 and §4. The modes are supervised, then
    layer to layer, then within a layer, and open-loop stays the default. The interlocks are the laser safety chain
    unchanged, a closed-loop enable key switch whose relay sends the recipe straight to the laser when the key is out or the
    watchdog trips, a hardware power ceiling, and a limits envelope signed before the build.
  - Modes 1 and 2 need no new hardware. `ftctl` already writes each layer's list; it gains an envelope check before
    releasing the next layer, and a `/control` record of every proposal and change.
  - Mode 3 needs a small FPGA box between the scan card's ANALOG OUT1 and the laser's power input: a Red Pitaya-class board
    with a 0–10 V stage, about $1,000, plus about $500 of enable hardware (estimates; this PR's BOM line T6). The RTC4 can't
    do it alone: 10-bit outputs, no automatic laser control, no analog input. It can branch its list on digital inputs
    (`list_jump_cond`), which the box can use to skip or repeat a vector.
- **§5, "Arrival checks for the laser interface":** this unit is a 2015 EOS OEM laser whose panel shows INTERLOCK,
  MODULATION INPUT and RESET.
  - If it has no analog power input, the in-layer mode has to act on the gate instead, by duty-cycle modulation at up to the
    guide's 50 kHz, as Politecnico di Milano did per vector. Power over RS-232 states no latency and is too slow for in-layer
    control.
  - Add to the analog row: the 10–90 % step response, timed with a fast photodiode into the dump. NIST measured 50–60 µs on
    a YLR-1000-SM. The 2007 YLR-SM sheet lists the YLR-500-SM at only 0–5 kHz modulation.
  - Add to the gate row: the response to duty-cycle steps.
  - Both checks happen inside the return window (§3 above).
- **§4, the I/O list:**
  - Run ANALOG OUT1 (and the gate) through a terminal block, so the box and its relay go in without re-cabling.
  - Reserve 4 bits of the RTC4's 8-bit port for vector-class bits, and 1 digital input for a list branch.
  - Split the coaxial photodiode's output (MON4) through a buffer, to the box as well as the PicoScope 4824A.
- **`parts.csv`:** an option line at qty 0 for the box and the enable hardware ($1,500, estimate), like this PR's T6.
- **Monitoring (MON1–MON9):**
  - MON4's photodiode is mode 3's input, and the layer camera (MON1) serves mode 2.
  - A second photodiode band for two-color pyrometry needs a dichroic in MON4's SM1 tube. It's optional.
  - A thermal camera would need an IR window in the layer camera's Ø1 in. port (MK-19), or a port of its own. Nothing to
    cut now.
- **Export control (`fast-track/README.md`, under purchasing or the day-0 requests).**
  - FT-1 has a laser (2B910.a) and an argon purge (b: an inert gas atmosphere). Its coaxial photodiode may count under
    c.3 as a "radiometer"; the office decides. With closed-loop software (d), FT-1 would meet 2B910 too.
  - Point to this PR's closed-loop.md §6 and to [`export-control-closed-loop.md`](export-control-closed-loop.md), whose
    question 8 asks about FT-1. Send the question before FT-1's closed-loop hardware is ordered. Nobody has been contacted.
