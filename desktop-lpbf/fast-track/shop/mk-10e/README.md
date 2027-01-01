# MK-10e to MK-10k: the slow-release knob for the beam tube's halves (decision 4)

Decision 4 (Sterling, Dec 31, PR 294): each half of the beam tube (MK-10a) is held on by a knob that takes many turns
to undo, and the first thing that moves opens the half's interlock switch, so the half can't come off until the laser
has long stopped. The laser safety officer (LSO) still has to accept this; until then `S5-GUARDLOCK` stays ONLY IF.

![both sets closed](img/knob_sets.png)

## How it works (per half; the -x set is the mirror image)

| Part | What | Made from |
|---|---|---|
| MK-10e bracket (+x and -x, mirror images) | screwed to the half by two M4 x 16 button heads into two blind M4 holes in MK-10a; carries the knob in its collar and the slide on its rail; comes off with the half | 6061 bar, 2 x 4 in. |
| MK-10k knob (2) | a stock 10-32 x 2 in. 18-8 knurled-head thumb screw with a Ø3.2 undercut turned in it; hangs in the bracket's collar, kept there by a Ø2.5 x 6 spring pin | McMaster 91746A380 |
| MK-10h nut block (2) | screwed to the lid from inside; holds a stock 10-32 coupling nut (McMaster 90264A430) in a pocket from below, under a 2 mm lip | 6061 bar, 1 in. square |
| MK-10f key slide (2, one part) | 2-1/2 x 2-1/2 x 1/4 in. angle: its upright carries the half's D4DS-K1 key (list line L248), its top leg rides on the bracket's rail between two shoulder screws (McMaster 90265A210) | 6061 angle |
| MK-10g switch fin (1) | screwed to the lid from inside; both D4NS-4CF switches (`S5-SHELL-SW`) back to back on it, where MK-10c's README proposed them | 6061 bar, 1/2 x 1-1/4 in. |

To take a half off:

1. **Pull the slide out (+x for the +x half).** The key leaves its switch: the NC contacts open at 3 to 9 mm and are
   forced open by 10 mm (Omron's pretravel and direct opening travel for key models). Until the slide is out 18.3 mm
   its top leg still lies 0.5 mm over the knob's head, so the knob can turn at most 1.45 turns; by then the key's
   blade is out of the switch's head (15.9 mm at worst).
2. **Unscrew the knob: 16 mm of 10-32 thread, 20.2 turns.** Then lift it 18.5 mm (it stops at 19.6 on its pin), so
   its tip clears the nut block.
3. **Slide the half off.** It needs 47.4 mm to clear its spigots; the +x half has 70 mm free, the -x half 50 mm (the
   camera port ring), the same as without the knob.

Putting it back is the reverse, and the order is forced: the half can't be slid home with the knob down (its screw
meets the nut block) and the knob can't be lifted with the slide in; the slide can't go back in until the knob is
screwed home (its head, or above it its shank, blocks the slide's top leg; the slide's slot is 24 mm off the knob's
axis, so the shank can't pass through it).

![the +x set opened](img/knob_open.png)

## The time (checks.json, `timing`)

Counted turns: 20.2 in the nut, less the 1.45 the slide allows before it is out, less the last turn (a last thread
might cam out under a pull): **17.7 turns**, all after the switch has opened.

| Turning rate | Time | x the laser's 515 ms stop | x a stop twice as slow (1.03 s) |
|---|---|---|---|
| 3 rev/s (a wrist at its measured peak speed) | 5.9 s | 11.5 | 5.7 |
| **5 rev/s (the design's fast person)** | **3.5 s** | **6.9** | **3.4** |
| 10 rev/s (past any measured hand speed) | 1.8 s | 3.4 | 1.7 |

Only 34 rev/s (2,060 rpm) would use the 515 ms up: a power tool, and the knob's knurled head has no drive. Not
counted: the rest of the slide's pull, lifting the knob, and the half's first 5.6 mm (the strips still cover the
seams). The rates: Marras and Schoenmarklin (1993), *Dynamic capabilities of the wrist joint in industrial workers*,
Int. J. Industrial Ergonomics 11(3), 207-224 ([CDC Stacks](https://stacks.cdc.gov/view/cdc/204524)), measured a mean
peak pronation/supination speed of 2,200 deg/s; the forearm turns about 180 deg at most, so a knob needs at least two
grips a turn, and even at peak speed a wrist gives about 3 rev/s. 5 rev/s allows for a finger spin. The rule used:
ISO 14119 accepts an interlock without guard locking where the time to reach the hazard is longer than the machine's
overall stopping time (ISO 13855 gives the approach speeds).

## What fails safe (checks.json)

- **The key can't go back in with the half off or loose.** With the half held in place but the knob not screwed in,
  the knob's tip rests on the nut's top thread with its head 16 mm up; loose by more than 1.45 turns, the head is more than
  1.15 mm up (0.5 gap + 0.65 of the slide's play on its shoulder screws). Either way the slide's top leg meets the
  head (or the shank) and the key stays out. Off the machine, the key is on the half.
- **The knob can't come off or get lost.** The spring pin in the collar stops the thread's top end 19.6 mm up; the
  head stops it going down. The slide is held by its two shoulder screws in its slot (the slot's ends are its
  stops).
- **A worn thread can't shorten the delay.** The turns are set by geometry: the head on the collar puts the tip 16 mm
  into the nut. The holding thread is steel in steel (18-8 screw, zinc-plated steel nut; no tapped aluminum). The half
  can't rise (the collar is 1.0 mm over its top end), so pulling the half loads the knob only sideways; the only pull
  along it is a hand on its 5/8 in. head, about 200 N, against 21.8 kN to strip the nut new and 5.5 kN with the threads
  three-quarters worn. The undercut breaks at 4.4 kN.
- **Lid swing:** with the fin, the switches, the nut blocks and the nuts riding on the lid (the halves and their sets
  off, as before the lid opens), the lid is free to 24.5 deg (21 needed), the same as without them; first contact at
  25 deg is still the Wiegmann's hasp against MK-10c.
- **Light:** MK-10a's holes are blind: Ø3.3 x 4.0 of full diameter, the drill's point stopping 1.36 mm off an 88.9
  bore and 0.71 off a 90.2 one (the largest MK-10a accepts). Each bracket's M4 x 16 reaches 2.3 into the wall, short
  of its 2.5 of full thread (the pad is 13.7 thick on its axis). The nut
  pockets open only onto the lid's unbroken top. The six M4 screws up through the lid each fill their hole under their
  head and bonded seal, as MK-10c's README proposed for the switch plate.
- **No swap:** the brackets are mirror images, and their holes are 20 mm apart on the +x half and 16 mm on the -x half
  (from MK-10a's foot: 35 and 55; 35 and 51), so a bracket on the wrong half meets only one hole. Each key can reach
  only its own switch (the other switch faces the other way across the fin). The knobs, nuts, nut blocks and slides
  are the same on both sides: swapping them changes nothing.
- **Access:** with the slide out, a Ø16 finger can come down beside the knob's head from 5 of 8 directions (the
  three toward the pulled-out slide are blocked); a thumb fits behind the slide's end to pull it. The bracket's
  button heads are reached with an L-key along the pad's axis.
- **Fits (closed):** no part meets the machine's model; closest: the +x bracket 1.4 mm from a surface thermocouple's
  flexible lead (route it clear), the key 1.0 mm over the lid, the slide 3.05 mm from its switch's head, 1.55 from
  the nut block, 0.5 over the knob's head.

## Stock parts (McMaster-Carr, category tables read 2027-01-01 07:05 to 07:12 UTC)

| Part | McMaster | Qty | Price |
|---|---|---|---|
| 18-8 knurled-head thumb screw, 10-32 x 2 in., head 5/8 x 3/16 in. (the knob, then turned) | 91746A380 | 2 (+1 spare) | $11.61 each |
| zinc-plated steel coupling nut, 10-32 x 3/4 in., 5/16 in. hex | 90264A430 | 2 | $0.58 each |
| 18-8 shoulder screw, 6 mm x 7 mm shoulder, M4 thread | 90265A210 | 4 | $13.24 each (1 to 4) |
| spring steel slotted spring pin, 2.5 x 6 mm (ISO 13337) | 97161A115 | 2 (pack of 100) | $15.66 a pack |
| 18-8 socket head screw M4 x 35 (switches to the fin) | 91292A131 | 8 (pack of 50) | $10.66 a pack |
| 18-8 socket head screw M4 x 10 (up through the lid) | 91292A116 | 6 (pack of 100) | $10.34 a pack |
| 18-8 socket head screw M4 x 8 (keys to the slides) | 91292A108 | 4 (pack of 100) | $9.69 a pack |
| 18-8 button head screw M4 x 16 (brackets to the halves) | (Bolt Depot 6625, read 08:15 UTC) | 4 | $0.11 each |

Also: the D4DS-K1 keys (`L248`, two of its three), the two D4NS-4CF (`S5-SHELL-SW`), and six sealing washers for the
M4 screws up through the lid: McMaster 91195A139, 18-8 bonded to silicone, 3.9 x 14 x 2 mm, $3.66 each (read 08:16
UTC); if 14 mm doesn't clear under the lid, 90443A110 (316 and EPDM, 9.7 mm across, $12.18) still covers a Ø5.5 hole.

**On the Jan 4 list** since Jan 1 ([PR 693](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/693), ops 486 to
500, $268.58): `D4-KNOB-SCREW`, `-NUT`, `-SHOULDER`, `-PIN`, `-M4X10` and `-SEAL` as above from McMaster; the M4 x 35,
M4 x 8 and M4 x 16 singly from Bolt Depot (`D4-KNOB-M4X35`, 6401; `-M4X8`, 6392; `-M4X16`, 6625), the first two $18.59
less than McMaster's packs; the stock below (`D4-KNOB-BAR-2X4`, `-ANGLE`, `-BAR-FIN`, `-BAR-SQ`); and `D4-KNOB-T21`, the long
end mill, only if 117 EB has none.

**Stock for the made parts** (6061; the last column is what the Jan 4 list buys):

| Part | Stock | Each | For both sets | On the list |
|---|---|---|---|---|
| MK-10e brackets (+x, -x) | 6061-T6511 bar 2 x 4 in. | 101.6 long, on its 4 in. face | 8.5 in. (two lengths and a saw cut) | Speedy Metals p-2366, 9 in., $78.39 |
| MK-10f key slides (2) | 6061-T6 angle 2-1/2 x 2-1/2 x 1/4 in. | sawn and filed to 67 | 6 in. | McMaster 8982K37, 1 ft, $38.13 |
| MK-10g switch fin (1) | 6061-T6511 bar 1/2 x 1-1/4 in. | sawn and filed to 96 | 4 in. | McMaster 8975K473, 1/2 ft, $7.06 |
| MK-10h nut blocks (2) | 6061-T6511 bar 1 in. square | sawn 24, faced to 22.05 | 2.5 in. | McMaster 9008K14, 1/4 ft, $5.89 |
| MK-10k knobs (2) | the thumb screws above | turned | | 91746A380 x 3 (one spare) |

**Tools beyond MK-10a's and MK-10c's:** a 1/2 in. end mill with 2 in. flutes (T21), a 1/4 in. end mill with 1 in.
flutes (T22), a 3/16 in. end mill (T23), 5.0, 2.5 and 4.2 mm drills (T24 to T26), an M4 spiral point tap (T17) and
an M4 bottoming tap (T18, also MK-10a's), and a 2 mm grooving insert for the lathe (MK-10k).

## Drawings, programs and simulated machining

| Part | Drawing | Setups and programs (`programs/`) | Simulated (`sim/<part>/out/sim.md`) |
|---|---|---|---|
| MK-10e bracket | [`drawings/MK-10e.pdf`](drawings/MK-10e.pdf) (+x; -x its mirror) | A top side in the vise, the bar's bottom 5 in the jaws: face, rough (levels 4 apart), finish, the bore and the rail's 2 x M4 (`MK-10e_A.nc`, O41050). B turned over in soft jaws on the plate's x faces: face the 7.5 skin off, the pin hole (`_B`, O41052). C the bottom face on an angle plate, the seat up: the 2 pad holes, drilled from the seat side (from the back face the collar is in the way) (`_C`, O41054). The -x programs (`*_minus_x.nc`, O41051/53/55) are the same with X mirrored | +x: **PASS**, 23.4 + 1.8 + 0.3 min; 469 cm3 removed (100.1%) |
| MK-10f key slide | [`drawings/MK-10f.pdf`](drawings/MK-10f.pdf) | A the top leg up, jaws on the upright's outer face and the leg's edge: the slot (O41080). B the upright flat: the key's 4 x M4 through (O41081) | **PASS**, 2.1 + 0.7 min |
| MK-10g switch fin | [`drawings/MK-10g.pdf`](drawings/MK-10g.pdf) | A on its side, on two bars across the bed clear of the holes: 4 x M4 through (O41070). B bottom up: the lid's 2 x M4 (O41071) | **PASS**, 0.9 + 0.5 min |
| MK-10h nut block | [`drawings/MK-10h.pdf`](drawings/MK-10h.pdf) | A bottom up: face, 2 x M4, the bore through between the parallels, the nut pocket 1.0 a level (O41060). B top up: face to 22.05, the 0.5 chamfer (O41061) | **PASS**, 1.6 + 0.2 min |
| MK-10k knob | [`drawings/MK-10k.pdf`](drawings/MK-10k.pdf) | the lathe: the head in a 5/8 in. collet, the tip on a live center; plunge-groove the undercut, then the chamfers and a finishing pass (`MK-10k.nc`, O21060) | not simulated |

Each PASS means no collisions, no rapids into stock, travel inside, nothing within 5 mm of the table; material left
0.23 mm at most and no gouge deeper than the 0.4 mm voxel. The "gouges" each sim lists (up to 0.35 mm) are the taps'
threads: the sim's tap is a Ø4.0 cylinder and the STEPs' tapped holes are their Ø3.3 tap drills (threads aren't
modeled), as in MK-10a's sim. The fin's and the slide's ends are sawn and filed (ISO 2768-m, ±0.3), not milled, so
their sims start from a blank already at length. The -x bracket isn't simulated: its programs are the +x code with
X negated (straight moves only, no arcs), its pad 4 lower and its top hole at 31 instead of 35.

## Open questions

For the LSO:
1. Is the time above (17.7 turns after the switch opens: 3.5 s at 5 rev/s, 6.9 x the 515 ms stop) enough to accept
   the halves' switches without guard locking (ISO 14119)? If not, `S5-GUARDLOCK` is the fallback.
2. A spare D4DS-K1 pushed into a switch by hand defeats it, as for any D4NS (the lid's too): where do the spares live?
3. Is "no power tools on the knobs" a rule to post?

For the shop:
1. MK-10k: turn the undercut (Ø3.2 from 18.0 to 44.5 mm from the tip) in a stock thumb screw held by its head and
   a live center in its tip. Would you rather grind it, or buy a 10-32 rod and make the knob outright?
4. MK-10e: is a 5 mm grip on the 2 x 4 in. bar enough for setup A's roughing (the part's bottom is 7.5 up so the moat
   can go 1 below it), or would you leave more skin and buy 2-1/2 in. bar? Setup C puts the bottom face on an angle
   plate and drills the pad holes from the seat side: OK?
5. The blind M4 holes in the nut blocks and the fin are tapped 10 deep with a bottoming tap (tap drill 3.3 x 12).
2. Drill the lid for the fin and the nut blocks with both halves on and their keys in, so the keys find the switches
   (Omron allows +-1 mm off center); the lid's holes are Ø5.5 for the M4 screws to give that adjustment.
3. Press each spring pin in from below with the knob in place and screwed home.
