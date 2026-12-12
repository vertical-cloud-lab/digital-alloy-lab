## What changes the decision

1. **The laser's rating hardly matters above 300 W; what it plugs into does.** At the design's 76 µm spot the scan
   head's speed limit and the keyhole margin stop the power at 258 W in AlSi10Mg, so every 300, 400 and 500 W laser
   gives the same 13.7 cm³/h (section 1). Then the plate's cooling takes over: to hold the plate within 10 K of
   200 °C, the three-bar build takes 5.5 to 6.2 h with any laser, the 200 W backup included (section 2). An
   air-cooled 300 W laser on 120 V gives that build time from two ordinary circuits with no chiller, where the
   planned 400 W laser needs a two-pole 208/240 V circuit and, since it is most likely water-cooled, a chiller on a
   third circuit (section 6). The costs of the smaller laser: it runs at 86 % of its rating, so it loses 6 to 7 % of the build rate if the powder absorbs
   20 % less than fitted, and it cannot use a larger spot and thicker layers the way a 400 or 500 W laser could
   (+89 % and +146 %).
2. **Build time is set by how fast the plate sheds heat, not by the scan.** The three-bar plate runs 10 K hot at
   45.5 W of absorbed laser heat, and the Ø40 plate at 14.5 W. With no dwell between layers the plates end 19 to
   61 K and 40 to 107 K over the set point. Holding 10 K makes the three-bar build 5.6 to 11.2 h and the Ø40 bed's
   first coupons 1.4 to 2.9 h, depending on how much of the laser's energy the plate absorbs (30 to 60 %). A better
   heat path out of the plate would buy more build time than any laser on the list: holding the block 20 K cooler
   than the plate, for one, about doubles the heat the plate can shed and roughly halves the dwell (section 2).
3. **The frame is under its 60 Hz minimum, and the flat redesign is not the reason.** The flat-stacked head mount is
   as stiff as the machined one (48.6 against 48.7 Hz), and PR 364's gusset fix costs nothing, so the flat route's
   saving of about 90 shop hours comes at no cost in stiffness. But with bolted joints the frame as drawn sits at 43.7
   to 54.7 Hz. Two more diagonals and stiff feet reach 62.0 Hz with the scan head and lens alone, and 55.4 Hz with
   everything the mount really carries (10.37 kg). With the full head, the one bolted frame over 60 Hz (61.5 Hz)
   is that stiffer frame with its feet held as if fixed to a rigid bench (section 4).
4. **Each bed has one open risk, and the cube adds one.** The Ø40 bed's hopper now doses AlSi10Mg: re-cut in issue
   413 to the three-bar hopper's 1.5 mm slit and dosed parked, it gives «AL_LAYERS» layers' worth a stroke in the DEM
   where its old 3.0 mm slot gave 120 (90 of a 40 µm layer). But 316L runs free through it, «NP_LAYERS» layers' worth
   a stroke with no pulse at all, so a 316L build there needs the backup shutter (section 5). The three-bar bed's gas flow is the one that may lift
   powder: its peak shear is 0.106 to 0.142 Pa, depending on the mesh, against 0.118 Pa at the top of the range
   where loose powder can start to lift, and it has not settled with the mesh (section 3).
   The vacuum cube's gas sheet is within 3 % of the box's, but its window sits about 100 mm higher, so window
   heating moves the focus 3.3 times as far (section 2), and its pump needs a fourth circuit (section 6).

Every number above is a model result or a hand calculation. Nothing has been built or measured. In the gas flow the
sheet speeds are good to about 2 % on the Ø40 bed and 5 % on the three-bar bed; the peak shear is good to about
10 % on the Ø40 bed and is not settled on the three-bar bed (section 3). 316L is an estimate throughout.
