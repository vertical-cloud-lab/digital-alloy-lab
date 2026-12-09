# Changes for PR 294 (FT-1), from Sterling's answers of 2026-12-09

**Status: a list for a later ping on [PR 294](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/294). Not
applied.** PR 294's files live on its own branch (`claude/desktop-lpbf-fast-track`), not on this PR's, and this run
pushes only to this PR's branch. So each change is written out here with the file it belongs in, ready for a run on PR
294 to apply. Read against PR 294's head `555a01d` (2026-11-28).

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
