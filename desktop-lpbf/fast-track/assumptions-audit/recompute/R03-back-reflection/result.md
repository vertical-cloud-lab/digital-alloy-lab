# R03 result: back reflection into the fiber

All numbers come from `recompute.py` (run it to reproduce). Model: paraxial Gaussian-mode overlap between the
returning beam and the fiber mode (reciprocity: a flat, tilted or ghost return is a Gaussian beam with the same
waist, shifted and tilted, so the overlap is evaluated in the focal plane). Focal waist radius w0 = 37.5 um
(34.7 to 40 um from lambda*F*M2/(pi*w_in) and the stated 75 um spot), far-field half angle theta0 = 9.1 mrad (8.5 to
9.8), Rayleigh range 4.1 mm. Peak intensity at 400 W is about 1.8e7 W/cm2.

## Short answer (low / expected / high, watts at 400 W output)

| Case | Low | Expected | High |
|---|---|---|---|
| Q1: IPG's allowed back-reflected power | not found | not found | not found (see below) |
| 2a Flat specular plate, 16-61 mm from the axis (R = 0.7 / 0.85 / 0.92) | 0 (below 1e-20 W) | 0 | 0 |
| 2a Same, on the axis or within about 4-6 mm of it (excluded by the 15 mm keep-off) | 280 | 340 | 370 |
| 2b Rippled or depressed pool (Gaussian slopes, sigma 0.05 to 0.2 rad, r = 15 to 80 mm) | 0.003 | 0.1 to 0.3 | 1.4 (sigma 0.05, r = 15) |
| 2b Pool tilted by exactly the beam angle (window plus or minus 4.5 mrad = 0.26 deg) | not a statistic: R*P | 340 | 370 |
| 2b Depression envelope over all bowl curvatures (theta0^2/(2e u^2) times R*P) | 0.1 (r = 61) | 0.5 (r = 30) | 4.4 (r = 15) |
| 2c Bead-blasted plate or powder (diffuse) | 0.01 | 0.03 | 0.1 |
| 2c Keyhole (absorptivity 0.5 to 0.9) | 0.007 | 0.05 | 2 (wall slopes aligned) |
| 2d Window, two AR faces (R 0.1 / 0.25 / 0.5 percent each) | 0.0006 | 0.0014 | 0.003 |
| 2d Cover slide, uncoated, 1 mm thick, if its height is 1 / 20 / 100 mm above the plate, on axis only | 0.05 (100 mm) | 1.1 (20 mm) | 24 (1 mm) |
| 2d Same slide, anywhere 15 mm or more off axis | 0 | 0 | 0 |
| 2d Lens surfaces, per surface concentric with the focus (R 0.1 / 0.25 / 0.5 percent) | 0.4 | 1.0 | 2.0 |

Bottom line: for flat or ghost-producing surfaces normal to the lens axis, the return is rejected by the angular
mismatch 2u (u = chief ray angle at the plate), and that is already complete at about 6 mm from the axis, so the 15 mm
keep-off is a large margin for those. What the keep-off does not remove is a locally tilted surface. A melt pool
whose slope equals the beam's chief ray angle (3 to 16 degrees across the field) retro-reflects up to R*P (about 340 W)
for a surface held within 0.26 degrees of that tilt. A statistical slope spread puts that near 1e-4 to 1e-2 of the
reflected power (0.03 to 4 W). I could not establish whether IPG's limit sits above or below those numbers.

## Q1: IPG's limit and protection

What I verified: IPG's YLR series user manual (ManualsLib copy, https://www.manualslib.com/manual/1315720/Ipg-Ylr-Series.html,
page 63 of 102, printed page 49) lists a status bit in the "Read device status" (STA) table: "0 = Back Reflection OK,
1 = High Back Reflection Level". Page 18 has the general warning about invisible specular reflections. So the YLR series
has a back-reflection monitor that raises a status bit (and I would expect a shutdown or alarm, but I did not see the
text). I did not find a figure in watts or percent for allowed back-reflected power, by wavelength band, in anything I
could read; the page text I could reach did not include it. Treat the limit as unknown. Do not assume a number. How I
bounded it: I report the coupled power against three thresholds, 0.1 percent (0.4 W), 1 percent (4 W) and 10 W of
output, and say where each case lands. The YLR-SM-EOS is an OEM variant (a used EOS unit), so its manual or data sheet
may differ from the standard YLR; the serial-number-specific trip level should be asked of IPG. Also verify whether the
monitor reads the 1070 nm return on the delivery fiber only (that is how most fiber laser monitors work, which matches
what the model computes).

## Q2 assumptions

1. **Waist and NA.** w0 = lambda*F/(pi*w_in) = 34.7 um for a 5 mm (1/e2 diameter) beam, times about 1.05 for M2 1.1,
   consistent with the stated 75 um spot. Textbook Gaussian optics (Siegman, Lasers, ch. 17; Saleh and Teich,
   Fundamentals of Photonics, ch. 3).
2. **Overlap formulas.** Equal-waist Gaussian tilt overlap eta = exp(-(pi*w0*delta/lambda)^2) = exp(-(delta/theta0)^2) and
   axial separation d overlap 1/(1+(d/2zR)^2) (Siegman ch. 17; Saleh and Teich ch. 3). The script checks closed form against the
   angular-spectrum integral.
3. **Flat plate, off axis.** The chief ray is at u = k*r/F from the plate normal, k 0.58 to 0.86, so the specular return
   differs from retrace by delta = 2u. Coupled fraction exp(-(2u/theta0)^2). r = 16 mm gives 1e-28 (k 0.58). Drops
   below 1e-3 of the reflected power at r about 3.3 to 5.7 mm (depending on k and w0), below 1e-4 at 3.8 to 6.5 mm.
   Defocus of the plate (plus or minus 5 mm tried) only lowers it further. The exclusion radius grows as k falls. In this model the keep-off needs to be
   about 7 mm at most for flat parts (1e-4 level with k = 0.58 and the lowest-NA waist); 15 mm exceeds that by 2 times.
   Reflectivity R of Al 6061 at 1070 nm, 0.70 (as-machined, oxidized, bead-blasted) to 0.92 (polished or molten, close
   to pure Al's 0.93 to 0.95 reported for the near IR, Palik, Handbook of Optical Constants; molten Al at 1 um about 0.8 to 0.9 in
   LPBF absorptivity literature, e.g. Boley et al., Appl. Opt. 54, 2477 (2015), doi:10.1364/AO.54.002477). Not pinned down;
   bounded by that range, which moves the watts by plus or minus 15 percent.
4. **Tilted pool.** Pool slope phi gives delta = 2|phi - u| (vector), coupling exp(-(2|phi-u|/theta0)^2). With 2D
   Gaussian slope statistics of rms sigma, f = theta0^2/(8 sigma^2)*exp(-u^2/(2 sigma^2)). Sigma is not pinned down:
   conduction-mode LPBF depressions have slopes of several degrees to about 10 degrees (0.05 to 0.2 rad), Marangoni
   ripples smaller; I bound sigma 0.03 to 0.3. A paraboloidal depression of curvature radius Rc is also computed, and
   the envelope over all Rc. Note the keep-off does very little here: for sigma at or above 0.1 rad the coupled fraction is
   almost the same on the axis and at 15 mm, and for 61 to 80 mm it is lower only when sigma is small. A scan direction
   rule cannot be quantified from first principles; which wall of a depression faces the lens axis depends on the
   scan direction, but a bowl has walls on all sides, so the effect is at most a factor of order 2 to 3 here.
5. **Rough surface and keyhole.** Diffuse return fraction = 2*lambda^2/(pi*(pi*w0^2)) = 1.7e-4 (etendue of one spatial mode,
   2 polarizations, Lambertian emitter). Bead-blasted surfaces and powder: tens of mW. Keyhole: absorptivity 0.5 to 0.9
   (multiple reflections trap power; typical 0.7 to 0.9 in deep keyholes), the rest scattered; coupled fraction taken from
   1.6e-4 (diffuse) to 1e-2 (walls aligned, bounding guess, with no source: I have no basis for a tighter upper value).
   The intensity of 1.8e7 W/cm2 is in keyhole range for a stationary spot, but a moving spot at 400 W/75 um in AlSi10Mg
   is conduction to transition depending on speed, as the design states.
6. **Ghosts.** A surface normal to the axis at height h above the focus gives a return with waist at 2h and tilt
   2u. On axis the overlap is 1/(1+(h/zR)^2) (table in the script output): window surfaces at 152 and 157 mm give
   7e-4 each, so about 1.4 mW at R = 0.25 percent per surface. Off axis it is zero for the same tilt reason as 3.
   The slide's coating is unspecified, so I use uncoated (R = 3.4 percent, Fresnel with n = 1.449) to AR (0.25
   percent). Its height above the plate is not given: the answer depends strongly on it (24 W if it sits 1 mm above the
   plate, 1 W at 20 mm, 0.05 W at 100 mm, all on axis only). Lens surfaces: no prescription, so I bound with R*P per
   surface that is concentric with the focus, 0.4 to 2 W. Off axis I could not prove the lens ghosts vanish, because
   curved surfaces change the angle argument; assume the bound applies. Multi-bounce (plate to slide to plate) not
   modeled; those are second order in R of the slide (3.4 percent times plate R) but retroreflect when the second bounce is
   on a tilted pool surface.
7. **Not modeled:** scan mirror coatings and clipping, polarization, fiber-end reflections, aberrations of the f-theta lens
   (it is not diffraction-limited for the returning beam at 2u), thermal lensing, and the time dependence of the pool.
   The ray-angle suppression is a paraxial estimate: it is robust at the 1e-20 level but not exact at large angles.

## Q3 rules and thresholds

- **Keep-off from the lens axis.** For flat or normal-to-axis ghost surfaces, 6 to 7 mm is enough (below 1e-4 of the
  reflected power, over k = 0.58 to 0.86 and the waist range). 15 mm is at least 2 times margin on that. It would only need to
  grow if the on-axis return exceeded IPG's limit by more than 1e-4 (about 40 mW) at 6 mm, which is false for any R.
  The decision would change if the lens had k near 0 (a telecentric lens), because then u is small everywhere
  and the flat plate returns fully at all positions. The model would support a keep-off of about 8 mm if more field is needed.
- **The keep-off does not control the pool-tilt return** (4). That depends on slope statistics and on tilts aligned to u, so no
  geometric rule I can state removes it. It is limited to 0.1 to 4 W for slopes of 0.05 to 0.2 rad and one of
  the tilted flat cases at up to 340 W only if a flat pool holds a tilt within 0.26 degrees of u, which I would not
  expect for a liquid pool changing over microseconds.
- **Scan directions.** No rule derived; the hatch direction changes where the pool's front wall faces, which is a
  factor of order 2 to 3 on the 0.1 to 4 W numbers. Not worth a rule if the numbers stay below IPG's limit.
- **Window tilt.** Tilting the window or slide by even 1 degree puts the ghost at delta = 35 mrad, which is
  4 theta0, so it removes the on-axis ghost (exp(-16) ) with no other downside; useful only if the keep-off is lowered
  below about 6 mm, or for the slide if it is near the plate. At 15 mm or more it is unnecessary.
- **Isolator.** Whether one is needed turns on IPG's limit, which I did not find. If the limit is a few watts or
  more (for example 1 percent of output, 4 W), the tilted-pool bound (up to 4.4 W at r = 15 mm, 0.1 to 0.3 W expected)
  and ghosts (about 1 W per concentric lens surface) are near the line only in the high column; a
  back-reflection monitor (the STA status bit, readable over the laser's interface) gives the data to decide
  and costs nothing. If the limit is of order 0.1 percent (0.4 W), the high column crosses it and an isolator
  or IPG's own option
  becomes the question. Recommended: do not buy an isolator before reading the STA bit during first marks.
  Thresholds: if IPG's limit is below about 1 W, an isolator or a lower-risk configuration is warranted; above about
  5 W, the monitor alone is enough.
- **Used laser, no warranty.** The dominant risk is the on-axis return, so keep the 15 mm keep-off enforced in the
  controller (it excludes the 340 W case entirely), confirm the slide's height and coating (a bare slide near the plate
  is the one 24 W on-axis case), and do the first marks at low power while reading the back-reflection bit.
