# Published evidence on back reflection from copper at 1 µm

Read 2026-12-18, 03:37-03:55 UTC, for README §11. The question: has anyone measured how much power copper sends
back into the fiber, the collimator or the laser's own sensor during near-infrared (1,030-1,080 nm) processing, and
how that depends on tilt, finish, defocus or the pool? A search of papers, theses, makers' application notes and
patents found **no such measurement for DED, cladding or metal deposition**, and none in watts or percent for
welding either. The two items below are the nearest, and both were read in their open-access full text. The German
originals are quoted, with a translation.

- **[H1] A. Heß (2012).** *Vorteile und Herausforderungen beim Laserstrahlschweißen mit Strahlquellen höchster
  Fokussierbarkeit.* Dissertation, Institut für Strahlwerkzeuge (IFSW), University of Stuttgart; Herbert Utz Verlag,
  ISBN 978-3-8316-4198-7.
  <https://www.ifsw.uni-stuttgart.de/dokumente/dissertationen_und_habilitationen/dissertationen/Hess_978-3-8316-4198-7.pdf>
  - §6.2, p. 115. An IPG YLR-1000-SM fiber laser (1,070 nm; 14 µm fiber, NA 0.05; 14 µm focus) welding copper:
    "Eine Anstellung der Optik um etwa 12° ist für reproduzierbare Schweißversuche eine wichtige Voraussetzung:
    Aufgrund der geringen Absorption der Laserleistung von Kupferwerkstoffen kommt es vor allem am Prozessbeginn, zu
    einem großen Anteil an zurückreflektierter Laserleistung, welche die Laserstrahlquelle bzw. das Faserende
    beschädigen. Ein Sensor im Lasersystem führt bei einem zu hohen Anteil an zurückreflektierter Laserstrahlung zum
    Abschalten. Aus diesem Grund konnten die Schweißnähte in Kupfer nicht mit der maximal möglichen Ausgangsleistung
    von P = 1000 W, sondern nur bis zu einer Laserleistung von etwa P = 900 W stabil und reproduzierbar durchgeführt
    werden."
    (Tilting the optic by about 12° is an important condition for reproducible welds: because copper absorbs so
    little, a large share of the power comes back, above all at the start of the process, and damages the laser or
    the fiber end. A sensor in the laser shuts it down when that share is too high. So copper could be welded stably
    and reproducibly only up to about 900 W, not at the laser's full 1,000 W.) The trip level is not given.
  - Extended abstract, p. 15: copper's absorptance at 1 µm is "about 5 %" at room temperature and shows "a large step
    in absorptivity at the phase transition from solid to liquid from about 8 % to about 13 %". "When the processing
    optics are not aligned and shielded correctly, the large amount of back reflected laser light causes severe
    damage somewhere in the optics chain. This happens especially at the process start."
- **[H2] A. Heider (2018).** *Erweitern der Prozessgrenzen beim Laserstrahlschweißen von Kupfer mit
  Einschweißtiefen zwischen 1 mm und 10 mm.* Dissertation, IFSW, University of Stuttgart; Herbert Utz Verlag,
  ISBN 978-3-8316-4738-5.
  <https://www.ifsw.uni-stuttgart.de/dokumente/dissertationen_und_habilitationen/dissertationen/Heider_978-3-8316-4738-5.pdf>
  - pp. 36-37. A TRUMPF TruDisk 5001 disk laser (1,030 nm; fibers of 100-600 µm) through a 1:1 optic with a 200 mm
    focal length, welding copper: "Die Bearbeitungsoptik wurde um einen Winkel von 10° in stechender Anordnung
    angestellt, um Rückreflexe des Laserlichts in die Bearbeitungsoptik zu vermeiden." (The optic was tilted 10°,
    leaning forward so that the beam points along the travel, to keep back reflections out of the optic.) The same
    10° forward lean is on every result in the thesis ("Anstellwinkel 10° stechend"). No returned power is reported.

Also seen; of these, only the Optomec quote is used in the README (§11):

- A US patent of SPI Lasers (now TRUMPF Laser UK), US 9,233,434 B2 (priority 2010-08-16),
  <https://patents.google.com/patent/US9233434B2/en>, watches the light that comes back into the delivery fiber's
  first cladding with a photodiode on a cladding-mode stripper: "When in focus, the back-reflected signal is
  practically zero", and it grows as the work moves out of focus. The patent puts that down to how fast the spot
  reaches boiling, not to the optics, so it doesn't test this study's model.
- A trade article on DED of pure copper ("Lasers initiate copper 3D printing take-off", *Electro Optics*, undated,
  <https://www.electrooptics.com/feature/lasers-initiate-copper-3d-printing-take>) quotes Optomec, a maker of
  coaxial DED heads: "Laser energy reflects directly back up through the optics train and fibre cable, and back to
  the laser, which can damage it"; "Most infrared lasers will just shut down, requiring field personnel to come and
  reset or restart the laser." It gives no numbers.
- Paywalled or blocked, possibly useful through a library: S. Ganser et al., "Detection of transient reflections
  during laser beam welding of copper", Proc. SPIE 9741, 97410J (2016), doi:10.1117/12.2218359 (where the reflected
  light goes over time, with a radiation analyzer above the process); and a NIST study of in-situ absorptance in
  laser powder bed fusion of copper alloys (2026, abstract only), which covers total reflection in every direction,
  not the share returned into the optics.
