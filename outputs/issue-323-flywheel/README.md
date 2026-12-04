# Flywheel energy storage: can metallurgy improve vibration and stability? (#323)

Question from [#323](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323): are there
metallurgical advantages to be gained that would improve the vibration and stability of a flywheel for
mechanical energy storage? Look at the key companies, their published specs, and the literature.

- **Video (64 s, narrated, captioned):** [`video/flywheel_metallurgy.mp4`](video/flywheel_metallurgy.mp4), with
  one still per scene in [`video/stills/`](video/stills/) and a silent 640 px preview,
  [`video/preview.gif`](video/preview.gif)
- **Edison Scientific reports:** [`edison-metallurgy/`](edison-metallurgy/) (`LITERATURE_HIGH`) and
  [`edison-companies-specs/`](edison-companies-specs/) (`LITERATURE`)
- **Numbers on screen:** [`video/flywheel_numbers.py`](video/flywheel_numbers.py) (writes `video/numbers.json`)
- **Video build:** [`video/make_video.py`](video/make_video.py), narration text in
  [`video/narration.json`](video/narration.json), sentence timings in `video/timings.json`

## Short answer

Yes, but the gains are second-order next to bearings, damper hardware and controls, and they show up in
five places. In rough order of how much they matter:

1. **Balance that stays put.** A steel rotor that is uniform in density, stiffness and residual stress
   keeps its balance as it stretches with speed, warms up in vacuum and ages. By our estimate (below), a
   one-sided 1% stiffness difference across the Texas A&M 4340 disk shifts its center of mass 9.4 µm at
   5,000 rpm, about twice the ISO G2.5 tolerance for turbine rotors at that speed (4.8 µm). Turbine
   forgings get a heat-stability test (ASTM A472) for the thermal version of the same problem.
2. **Fatigue strength and toughness set the speed window.** Resonances set the minimum operating speed
   (Amber Kinetics says so directly) and fatigue sets the maximum. On the 4340 fatigue fit Texas A&M used,
   raising the fatigue limit 12% (80 to 90 ksi) takes the cycle life at 85% depth of discharge from
   113k to 236k. Sandia derates steel to about 50% of its new strength for 10⁶ cycles.
3. **For composite rims, the hub alloy.** Beacon Power's 2010 DOE slides say its rim speed was "limited
   by hub strain and shaft dynamics." The figure of merit for the hub is elastic strain before yield
   (yield/modulus): about 0.7% for 7075, 4340 and Ti-6Al-4V, 1.05% for maraging 300, 1.1% for aged
   beta titanium, and about 2.5% for gum metal, against 0.4 to 0.7% hoop strain in a carbon-fiber rim
   at 600 to 800 m/s. Beacon's next design dropped the hub altogether, and so did Texas A&M's steel rotor.
4. **Damping goes in the stator, not the rotor.** Damping that rotates with the shaft destabilizes
   forward whirl above `(1 + c_stationary / c_rotating)` times the critical speed (Crandall 1980). High-
   damping alloys (Mn-Cu, Fe-Cr-Al, NiTi, Fe-Ga) belong in bearing supports and damper rings. A high-damping
   rotor alloy, or a rotor with frictional joints, works against stability.
5. **Specific stiffness, a small lever.** Steel, titanium and aluminum alloys all sit near
   26 GPa·cm³/g, so swapping among them does not move bending modes. Fe-TiB₂ high-modulus steels reach
   about 34 GPa·cm³/g (+25%), which raises bending frequencies about 12%, but the TiB₂ particles cost
   ductility and toughness (Wang et al. 2018), and fatigue and fracture govern flywheel design.

What metallurgy cannot do: replace good bearings, unbalance control, below-grade siting and containment.
Sandia's handbook chapter calls the idea that containment alone makes flywheels safe "uninformed"; rotor
failure has to be prevented, which comes back to item 2.

## Who builds flywheels, and what they publish

Steel has come back for stationary storage (cheap, isotropic, well-characterized fatigue and fracture
data, and magnetically permeable, so the rotor can be part of the motor and bearings). Composites stay
where specific energy and speed matter (frequency regulation, vehicles).

| Maker | Rotor | Published numbers | Sources |
|---|---|---|---|
| Amber Kinetics (US) | Solid steel, ~5,000 lb (2,270 kg) | M32: 32 kWh, 8 kW, 4 h at 9,000 rpm; hybrid mechanical and magnetic bearings; 10 to 50 mTorr. Main resonance ~2,500 rpm, below the operating range; 0.01 g housing vibration in range. Survived 11,800 rpm (72% overstress) with notched rotors; a burst needed 10-inch slots, and all fragments flew radially. 38,000+ operating hours and 880 full cycles on 12+ units with no capacity loss | [DOE final report](https://www.energy.gov/sites/default/files/2017/08/f35/Amber_Kinetics_Final_Technical_Report.pdf), [CEC-500-2019-012](https://www.energy.ca.gov/sites/default/files/2021-05/CEC-500-2019-012.pdf) |
| Active Power (Piller group) | Single-piece forged AISI 4340 | 10,000 rpm, 758 mph (339 m/s) tip, 6.2 MJ (1.7 kWh) stored; magnetic unloading plus a mechanical bearing cartridge; under 20 mTorr; ~1 kW to hold speed. UPS: 675 kW for ~15 s | [activepower.com](https://www.activepower.com/technology/flywheel-technology/), [Li & Palazzolo 2022](https://doi.org/10.1016/j.est.2021.103576) |
| Calnetix / VYCON (US) | Steel (4340 aerospace steel for one Calnetix model) | VDC-XXT: 1.74 kWh, 450 kW (6,300 kW·s); active magnetic bearings; 24,500 to 36,750 rpm. Older VDC: 0.52 kWh, 125 kW, 15 s | Kale & Secanell 2018 (via Edison); [automation.com](https://www.automation.com/article/vycon-announces-addition-of-vdc-xxt-flywheel-model); Li & Palazzolo 2022 |
| Beacon Power (US) | Carbon/glass composite rim, ~2,000 lb | 25 kWh extractable, 100 kW, 15 min; up to 600 m/s surface speed, 16,000 rpm; magnetic levitation in vacuum, below grade. Two 20 MW frequency-regulation plants (Stephentown NY, Hazle PA). One unit failed at Stephentown in July 2011; no root cause was published | Sandia Energy Storage Handbook ch. 7 (2022), [DOE ESS 2010 slides](https://www.energy.gov/sites/default/files/ESS%202010%20Update%20Conference%20-%20Development%20of%20a%20100kW%20Flywheel%20Energy%20Storage%20Module%20-%20Jim%20Arseneaux%2C%20Beacon%20Power.pdf), [Eastwick Press 2011](https://eastwickpress.com/news/2011/07/a-mishap-at-the-beacon-power-frequency-flywheel-plant) |
| Stornetic (DE) | Carbon-fiber composite | EnWheel: ~60 kg rotor, 45,000 rpm, 60 kW for 216 s (3.6 kWh); non-contact bearings in vacuum | [Deutsches Museum entry](https://artsandculture.google.com/asset/model-enwheel/swF8VDgnCqR5Lw), Li & Palazzolo 2022 |
| Piller (DE) | Not published | POWERBRIDGE: vertical flywheel with magnetic bearing; "up to 60 MJ+" per unit; 16 kWh, 3 MW in Li & Palazzolo's table | [piller.com](https://www.piller.com/en-GB/183/energy-storage-flywheels-and-battery-systems), Li & Palazzolo 2022 |
| Torus (South Salt Lake, UT) | Steel, per press reports; Torus's own page names only the steel vacuum enclosure | Torus Spin: 10C rating, 6-minute full discharge, 25,000 cycles, 2x safety factor, installed below ground | [torus.co](https://www.torus.co/torus-flywheel) (rendered through a lab Pi), [Interesting Engineering](https://interestingengineering.com/innovation/flywheel-energy-storage-power-ai-data-centers-grid) |
| Revterra (TX) | Recycled steel, 7 t (commercial scale) | 100 kWh system; passive high-temperature-superconductor bearing at ~77 K; 50 W idle loss targeted; "40,000+ lifetime cycles" | [IEEE Spectrum](https://spectrum.ieee.org/superconducting-flywheel-grid-energy-storage), [NSF SBIR](https://seedfund.nsf.gov/news/revterra) |
| Texas A&M (research) | Shaftless, hubless AISI 4340 disk, 2,133 mm x 203 mm, 5,443 kg | 100 kWh / 100 kW, 5,000 rpm, 558 m/s tip, 1,500 MPa tensile, relative permeability 200 (the rotor is part of the magnetic bearing). Shape factor ~0.6 vs ≤0.3 for a disk on a shaft; 18 to 21 Wh/kg; 100k cycles at 85% depth of discharge | [Li et al. 2018, IEEE TIE 65:6667](https://doi.org/10.1109/TIE.2017.2772205) ([PDF](https://vcef.engr.tamu.edu/wp-content/uploads/sites/231/2023/08/A-Utility-Scale-Flywheel-Energy-Storage-System-with-a-Shaft-Less-High-Strength-Steel-Rotor.pdf)) |
| Dinglun station, BC New Energy (CN) | Not disclosed | 30 MW from 120 magnetically levitated units, 110 kV, partly underground, grid-connected 2024; total MWh not disclosed | [energy-storage.news](https://www.energy-storage.news/worlds-largest-30mw-flywheel-energy-storage-project-connects-to-grid-in-china/), [pv magazine](https://www.pv-magazine.com/2024/09/13/china-connects-its-first-large-scale-flywheel-storage-project-to-grid/) |
| Chinese grid makers: Huachi Kinetic Energy, IET-CAS, Beijing Honghui, Candela (Shenzhen) | Steel | Huachi: 125 kWh, 500 or 630 kW, 5,200 rpm, active magnetic plus permanent-magnet bearings, used in a 22 MW array. IET-CAS: 50 kWh, 500 kW, 6,600 rpm. Honghui: 37.8 kWh, 1 MW, 10,500 rpm (2024). Candela: 33.3 kWh, 1 MW, 8,800 rpm | [Dai et al. 2024, Energies 17:5531](https://doi.org/10.3390/en17225531) (via Edison) |
| OXTO Energy (NL) | Steel | 7.5 kWh, 60 kW | Hutchinson & Gladwin 2023 (via Edison) |
| Rotonix, GKN Hybrid Power, Kinetic Traction Systems, LEVISYS, UT-CEM | Composite | Rotonix 12 kWh, 1.1 MW; GKN 0.44 kWh, 120 kW; KTSi 1.5 kWh, 333 kW, 36,000 rpm; LEVISYS 10 kWh, 10 to 40 kW; UT-CEM family up to 130 kWh, 2 MW | Li & Palazzolo 2022; Kale & Secanell 2018 (via Edison) |

Two numbers that frame material choice, both from Sandia: high-performance steel rotors run at 200 to 400 m/s
surface speed and carbon composites at 500 to 1,000 m/s; and no reported flywheel system has a rotor that
costs more than 20% of the system.

## The arguments in more detail

### 1. Balance stability

Our estimate, in `flywheel_numbers.py`: give a plane-stress disk a modulus that varies around the rim as
`E(θ) = E₀(1 + δ cos θ)`. To first order in δ, the soft side grows more under centrifugal load and the
center of mass moves by `0.074 δ ρ ω² R³ / E`, which is `0.074 δ R v² / (E/ρ)` with `v` the tip speed. For
the Texas A&M rotor (R = 1.067 m, 558 m/s) and δ = 1%, that is 9.4 µm at 5,000 rpm. ISO 21940-11 grade
G2.5 allows `2.5 mm/s / ω` = 4.8 µm at that speed. A balance done at low speed cannot remove it, because
it grows with speed squared while the tolerance shrinks as 1/speed. The same holds for density
asymmetry, for residual stress that relaxes in service, and for creep. Symmetric (two-fold) texture
ovalizes the disk without moving its center, so the property to control is one-sided variation:
off-center segregation, uneven quench, and asymmetric forging.

This is a model estimate. Active magnetic bearings can cancel much of the synchronous
response in software, so the practical payoff is less re-balancing and less control effort over the
rotor's life. We found no published measurement of unbalance drift in a flywheel rotor tied to its
microstructure; that is an open question.

### 2. Fatigue, toughness, and the speed window

- Stored energy scales with ω², so the usable fraction is `1 − (n_min/n_max)²`. Amber Kinetics: "the
  minimum operating speed is limited by system resonances" (DOE report, p. 6).
- Texas A&M quotes a 4340 fatigue fit, `log₁₀ N_f = 11.62 − 3.75 log₁₀(S − 80)`, `S = σ_max (1 − R)^0.44`
  in ksi, `R = σ_min/σ_max = 1 − DOD`. With σ_max = 1.01 GPa (146 ksi) at the disk center, N_f = 113k at
  85% DOD and 550k at 60% DOD (the paper says 100k and ~460k). Moving the 80 ksi asymptote to 90 ksi, a
  hypothetical cleaner or better heat-treated steel, gives 236k and 1.8M.
- Sandia's handbook allows for a 50% drop in steel strength at 10⁶ cycles, and notes that steels strong
  enough for surface speeds above 400 m/s "tend to be brittle and have poorer fatigue and fracture
  behavior." Toughness at strength is the metallurgical target, which points at cleanliness (VIM/VAR,
  ESR), grain refinement and through-hardenability in thick sections.
- Amber Kinetics' notched rotors cycled at 15% overstress and then ran to 11,800 rpm (72% overstress)
  without the cracks growing to failure.

### 3. Composite rims and the hub

A carbon-fiber rim grows radially far more than a solid metal hub at the same speed. Every structural
metal has nearly the same E/ρ, so changing the hub alloy barely changes how much the hub grows. What
changes is how much preload or compliance the hub can hold without yielding, which scales with
yield/modulus. Skinner and Mertiny (2021) add that viscoelastic relaxation in the rim shifts stress into
the hub and the hub-rim interface over the rotor's life, and that charge-discharge cycling loads the hub in
fatigue. When the interface opens, the rim can shift off-center, and that is an unbalance the
bearings see at once. Alloys with large elastic strain (maraging steels, aged beta titanium, gum metal,
superelastic NiTi) give the designer more room. Hubless designs (Beacon's 2010 "flying rim" concept,
Texas A&M's shaftless steel disk) remove the problem instead.

### 4. Where the damping goes

Viscous or hysteretic damping in parts that rotate with the shaft (material damping in a flexing rotor,
friction in shrink fits, bolted stub shafts, hub-rim interfaces) drives forward whirl unstable above
`(1 + c_s/c_r) ω_n` (Crandall 1980, after Kimball and Newkirk in 1924). The video's last model scene runs a
Jeffcott rotor at 1.6 ω_n both ways. So a "high-damping alloy" belongs in the bearing supports, squeeze-film
or elastomer damper housings, and touchdown-bearing mounts. Flywheels that run between their rigid-body
modes and their first bending mode are less exposed, because rigid-body motion does not flex the rotor;
the risk returns for any mode that bends the shaft or works a joint.

### 5. Specific stiffness, magnetics and heat

- Conventional structural metals sit at about 26 GPa·cm³/g (Springer et al. 2017). Cast Fe-TiB₂ steels
  reach about 34 (+25%), so bending frequencies rise √1.25 − 1 ≈ 12%. Wang et al. (2018) model the damage the
  TiB₂ particles cause; Feng et al. (2023) printed an ultrafine-grained Fe-TiB₂ steel by LPBF with high
  strength and isotropic properties, and Springer et al. (2020) made high-modulus steels by additive
  manufacturing as well; that is the route closest to this lab's tools.
- In shaftless and integrated designs the rotor steel carries bearing and motor flux (4340 at a relative
  permeability of 200 vs 1,000 for the 1010 stator in the Texas A&M design). Heat leaves a rotor in vacuum
  only by radiation (Sandia), so eddy-current loss in a solid steel rotor raises its temperature and any
  uneven heating bows it. An alloy with higher permeability and resistivity at the same strength and
  toughness would help both bearing force and heat; we found little published work on that trade.

## What this lab could do

- Screen compositions with CALPHAD and atomize small batches for two families: Fe-TiB₂ high-modulus
  steels (printable by LPBF, per Feng et al. 2023) and beta-titanium or gum-metal hub alloys. Print
  coupons and measure modulus, density and yield.
- Measure the property that drives item 1 directly: map modulus and density uniformity (resonant
  ultrasound or ultrasonic velocity) and residual stress across printed and wrought disks, then spin or
  heat-cycle them and track the center-of-mass drift.
- Leave high-cycle fatigue of large forgings to partners; it needs equipment the lab does not have.

## Edison Scientific reports

**Rotor metallurgy (`LITERATURE_HIGH`, [`edison-metallurgy/answer.md`](edison-metallurgy/answer.md)).** It agrees
with the conclusions above and adds:

- Bulk material damping in steels and titanium is tiny (loss factor about 10⁻⁴ to 10⁻³). The rotating damping
  that destabilizes built-up rotors comes from joints: Kimball found shrink fits raise the effective internal
  friction 2 to 5 times, and Walton et al. (1990, NASA) saw severe instability from a spline joint above the
  first flexible mode. A one-piece forging or a shaftless disk avoids most of it.
- Damping alloys in supports have test data: Fe-12Cr-3Al mounts cut vibration amplitude 30% and
  transmission 40% against Q235 steel in an aero-engine test (Lin et al. 2024), and Fe-17Mn housings lowered
  acceleration from 1.2 g to 0.8 g (Baik 2000). Nobody has tried them under a flywheel.
- Composite hubs: hub-rim separation leads to rapid imbalance, and one 3D-composite rotor's top speed was set
  by growing mass unbalance (Li, Mittelstedt & Binder 2022).
- Heat in vacuum: 25 W of eddy-current loss in a passive magnetic thrust bearing for a 45 kg rotor at
  30,000 rpm (Hedlund et al. 2017); 4.2 W gave about 0.02 mm of thermal bow in a modeled maglev rotor (Xu et
  al. 2025). No paper varies rotor-steel resistivity and measures the vibration that follows.
- Its ranking: (1) cleanliness and remelting route, (2) hub-alloy yield/modulus, (3) rotor resistivity and
  magnetic properties, (4) damping alloys in supports, (5) retained-austenite control, (6) Fe-TiB₂,
  (7) HIP, powder-metallurgy or printed rotors and hubs, (8) residual-stress management. Flywheel-specific
  evidence is thin for nearly all of them: no paper measures unbalance drift against inclusion content,
  segregation or retained austenite.
- One error to ignore: its table gives K ≈ 0.3 for a solid disk. That is the value for a disk mounted on a
  shaft; Sandia and Texas A&M give about 0.6 for a solid disk.

**Companies and specs (`LITERATURE`, [`edison-companies-specs/answer.md`](edison-companies-specs/answer.md)).** It
added the Chinese grid makers, all steel (table above), and two field failures: a 2011 Beacon crash of a
~1-ton, 30 kWh carbon/glass rotor and a 2015 Quantum Technologies failure of a 5-ton, 100 kWh steel rotor,
both as reported by Buchroithner et al. (2018). The same paper describes commissioning incidents on its own burst
rig: a critical-speed resonance broke a magnetic coupling and severe imbalance broke bearing balls. It found no
verifiable primary specs for Torus, Revterra, Teraloop, Energiestro, S4 Energy, Chakratec or Adaptive
Balancing Power; the Torus and Revterra entries above come from the company page and IEEE Spectrum. One
claim of its own did not hold up: it lists Piller's rotor as steel, but its source excerpts say the rotor
type is not given, so the table and video leave Piller's rotor as unpublished. Its conclusion: no single
rotor material has won. Seconds-scale UPS units use steel, minutes-scale grid units use both, and
weight-sensitive vehicles use carbon fiber.

Per this repo's rules, names of national-lab staff in both Edison records (authors of the Sandia, ORNL and
PNNL reports they cite) are replaced with their role, for example `[Sandia staff]`, and e-mail addresses are
removed.

## How the literature search was done

- **Edison Scientific:** the two jobs above, submitted 4 Dec 2026. Each folder holds the task ID and
  query (`_task_id.json`), the answer (`answer.md`) and the full task record.
- **Manual search:** OpenAlex for DOIs and citation counts; full text of the open-access sources linked in
  this file (DOE, CEC and Sandia reports, Beacon's DOE slides, Li & Palazzolo's arXiv copy, Li et al.
  2018, Crandall 1980, Skinner & Mertiny 2021); vendor pages for the specs table.
- **Through a lab Pi:** the run opened an SSH SOCKS tunnel through a lab Raspberry Pi, so requests left from
  the BYU network instead of a datacenter. That rendered Torus's JavaScript-only product page. IEEE
  Xplore answered a headless-browser request from the BYU address with "unusual traffic detected", so the
  run stopped automated publisher access through the campus network rather than risk a block on BYU's
  address range, and used open-access copies instead. No publisher PDFs are committed here.

## Sources

Peer-reviewed and reports (DOI where there is one):

- Li, X., Palazzolo, A. (2022). A review of flywheel energy storage systems: state of the art and
  opportunities. *J. Energy Storage* 46, 103576. https://doi.org/10.1016/j.est.2021.103576
  ([arXiv](https://arxiv.org/abs/2103.05224))
- Li, X., Anvari, B., Palazzolo, A., Wang, Z., Toliyat, H. (2018). A utility-scale flywheel energy storage
  system with a shaftless, hubless, high-strength steel rotor. *IEEE Trans. Ind. Electron.* 65(8),
  6667-6675. https://doi.org/10.1109/TIE.2017.2772205
- Sandia National Laboratories (2015). *Flywheels*. Report SAND2015-3976. https://doi.org/10.2172/1182678;
  and chapter 7 (Flywheels) of the DOE/Sandia Energy Storage Handbook (2022).
- Amber Kinetics (2017). Final technical report, DOE award (Flywheel Energy Storage Demonstration);
  California Energy Commission report CEC-500-2019-012 (2019).
- Crandall, S. H. (1980). Physical explanations of the destabilizing effect of damping in rotating parts.
  NASA CP-2133, 369-382. https://ntrs.nasa.gov/citations/19800021227
- Skinner, M., Mertiny, P. (2021). Effects of viscoelasticity on the stress evolution over the lifetime of
  filament-wound composite flywheel rotors for energy storage. *Appl. Sci.* 11, 9544.
  https://doi.org/10.3390/app11209544
- Kale, V., Secanell, M. (2018). A comparative study between optimal metal and composite rotors for
  flywheel energy storage systems. *Energy Reports* 4, 576-585. https://doi.org/10.1016/j.egyr.2018.09.003
- Amiryar, M. E., Pullen, K. R. (2017). A review of flywheel energy storage system technologies and their
  applications. *Appl. Sci.* 7(3), 286. https://doi.org/10.3390/app7030286
- Pullen, K. R. (2019). The status and future of flywheel energy storage. *Joule* 3, 1394-1399.
  https://doi.org/10.1016/j.joule.2019.04.006
- Springer, H., Baron, C., Szczepaniak, A., Uhlenwinkel, V., et al. (2017). Stiff, light, strong and
  ductile: nano-structured high modulus steel. *Sci. Rep.* 7, 2757. https://doi.org/10.1038/s41598-017-02861-3
- Wang, D., Shanthraj, P., Springer, H., Raabe, D. (2018). Particle-induced damage in Fe-TiB₂ high stiffness
  metal matrix composite steels. *Mater. Des.* 160, 557-571. https://doi.org/10.1016/j.matdes.2018.09.033
- Feng, S., et al. (2023). Ultrafine-grained Fe-TiB₂ high-modulus nanocomposite steel with high strength
  and isotropic mechanical properties by laser powder bed fusion. *Addit. Manuf.* 103569.
  https://doi.org/10.1016/j.addma.2023.103569
- Springer, H., et al. (2020). Additive manufacturing of high modulus steels: new possibilities for
  lightweight design. *Addit. Manuf.* 32, 101033. https://doi.org/10.1016/j.addma.2019.101033
- Dai, X., et al. (2024). An overview of the R&D of flywheel energy storage technologies in China.
  *Energies* 17, 5531. https://doi.org/10.3390/en17225531
- Li, X., Mittelstedt, C., Binder, A. (2022). A review of critical issues in the design of lightweight
  flywheel rotors with composite materials. *e & i* 139, 204-221. https://doi.org/10.1007/s00502-022-01005-4
- Lin et al. (2024). *Appl. Sci.* 14, 11056 (Fe-12Cr-3Al damping supports). https://doi.org/10.3390/app142311056
- Baik, S.-H. (2000). High damping Fe-Mn martensitic alloys for engineering applications. *Nucl. Eng. Des.*
  198, 241-252. https://doi.org/10.1016/S0029-5493(99)00268-X
- Hedlund, M., et al. (2017). Eddy currents in a passive magnetic axial thrust bearing for a flywheel energy
  storage system. *Int. J. Appl. Electromagn. Mech.* 54, 389-404. https://doi.org/10.3233/JAE-160151
- Xu et al. (2025). *Energies* 18, 2433 (thermally induced vibration of a magnetically suspended rotor).
  https://doi.org/10.3390/en18102433
- Buchroithner, A., et al. (2018). Design and experimental evaluation of a low-cost test rig for flywheel
  energy storage burst containment investigation. *Appl. Sci.* 8, 2622. https://doi.org/10.3390/app8122622
- Saito, T., et al. (2003). Multifunctional alloys obtained via a dislocation-free plastic deformation
  mechanism. *Science* 300, 464-467. https://doi.org/10.1126/science.1081957
- ASTM A472/A472M-23, Standard specification for heat stability of steam turbine shafts and rotor
  forgings. https://store.astm.org/a0472_a0472m-23.html

Vendor pages and news: linked in the table above.

## Video notes

Narration: Kokoro-82M (`af_heart` voice, speed 1.12) via `kokoro-onnx`, from the text in
`video/narration.json`. The narration and on-screen text were checked with
[`cringe-filter`](https://github.com/sgbaird/cringe-filter) (`lint -c linkedin`: no errors or warnings
beyond the company name "Beacon"; `score`: −8.9 log-odds, "reads like the writer"). Frames are drawn with
Matplotlib at 1280x720, 30 fps, and encoded with ffmpeg (libx264 + AAC). The palette is the dataviz
reference palette (steel blue, composite orange). Scenes 2, 3 and 5 contain model curves, labeled as such on
screen; the +12% fatigue limit and the 1% stiffness asymmetry are hypothetical inputs.
