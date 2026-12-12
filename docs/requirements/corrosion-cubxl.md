# Corrosion and electrochemistry on the CubXL: Sterling's requirements

As of 2026-12-12, compiled for [issue 401](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/401). Sources and format: [README](README.md).

## Hard constraints

- **EZstat PC offline:** the EZstat-Pro's Windows 7 PC stays off the internet and runs no Tailscale; reach it by Remote Desktop through the CubXL Pi. ([byu-vcl issue 231, 2026-10-21](https://github.com/vertical-cloud-lab/byu-vcl/issues/231#issuecomment-6327249004), recorded in [issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557))
- **CI route to the PC:** runners carry the CubXL Pi's tag; the PC's subnet-route tag stays off CI; `drive.sh` goes in over SSH to the Pi and opens RDP from there. ([PR 242, 2026-11-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/242))
- **EZstat PC care:** restart the EZstat rather than unplug it; sleep and Windows Update stay off for good. ([byu-vcl issue 231, 2026-10-22](https://github.com/vertical-cloud-lab/byu-vcl/issues/231#issuecomment-6329656135), recorded in [issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557))
- **PC restarts:** check nothing is measuring or installing first; normal Windows restart, no force-kill, no updates; stop and report after about 15 min; no Avast repair, uninstall or update without asking. ([PR 239, 2026-11-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/239#issuecomment-6695640331))
- **PC secrets and screens:** report secrets as set or unset only; never paste tailnet names or IPs; pass the PC address over stdin; describe desktop screenshots instead of publishing them. ([PR 239, 2026-11-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/239#issuecomment-6692552891), [PR 239, 2026-11-06](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/239#issuecomment-6695640331))
- **Potentiostat specs:** more current than ±10 mA and a constant-current (galvanostat) mode; GUI-only control is fine, a knob-only analog unit is not. (Jarrett's notes of a talk with Sterling, [byu-vcl PR 57, 2026-09-23](https://github.com/vertical-cloud-lab/byu-vcl/pull/57#issuecomment-5801554956), recorded in [issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557))
- **EIS required:** the copper screen includes impedance, run on the requested impedance-capable potentiostat; the loaned EZstat-Pro has none. "include EIS in the context of this proposal". ([PR 180, 2026-10-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6464142493))
- ~~**EIS optional:** impedance would be a bonus on the CubXL's potentiostat.~~ (Jarrett's notes of a talk with Sterling, [byu-vcl PR 57, 2026-09-23](https://github.com/vertical-cloud-lab/byu-vcl/pull/57#issuecomment-5801554956)) Superseded by EIS in the copper screen ([PR 180, 2026-10-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6464142493)).
- **Dry-run pipette:** dry runs use a printed dummy in place of the P20 so a crash breaks a cheap part; Ben's Onshape dummy is the one in use ("best to ditch Claude's efforts"). ([issue 236, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/236))

## Objectives

### Priorities

- **Priority order:** "copper corrosion testing takes priority over automated dosing into multiple cups which takes priority over spectroscopy work, at least for now"; Porter spectroscopy on hold. ([byu-vcl issue 298, 2026-10-22](https://github.com/vertical-cloud-lab/byu-vcl/issues/298#issuecomment-6352253304), copied into [issue 207](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/207))
- **Atomization first:** "demonstrating atomization is the priority right now"; no rush to run a corrosion test before the ONR YIP goes in. ([byu-vcl PR 291, 2026-10-24](https://github.com/vertical-cloud-lab/byu-vcl/pull/291#issuecomment-6388624186), recorded in [PR 180, 2026-10-26](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6425563227))
- **Custom reference approved:** the custom leak-free reference electrode was ordered with his approval. ([PR 264, 2026-11-20](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7050279859))
- ~~**Reference electrodes:** don't rush-order them ("too tight of a timeline"); atomization first.~~ ([byu-vcl PR 291, 2026-10-24](https://github.com/vertical-cloud-lab/byu-vcl/pull/291#issuecomment-6388624186)) Superseded by the approved custom reference ([PR 264, 2026-11-20](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7050279859)).
- **Tie to the alloy work:** "connect our experiments here to the alloy work, especially in terms of chemistry or electrochemistry". ([issue 148, 2026-10-13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382385))
- ~~**Al alloy corrosion:** a focused PR on corrosion of our own AlSi10Mg and Al alloys.~~ ([issue 148, 2026-10-13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382385)) Superseded by copper first: Cu–Ni and NAB references and DED deposits, the Al plan as base ([byu-vcl issue 298, 2026-10-22](https://github.com/vertical-cloud-lab/byu-vcl/issues/298#issuecomment-6352253304)).
- ~~**First use-cases:** alloy-relevant if possible, open to catalysis, thin films and electrolysis; "most of all" build on Porter's experiments.~~ ([issue 148, 2026-10-10](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382181)) Superseded by the alloy-corrosion focus ([issue 148, 2026-10-13](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382385)).

### Copper screen and instruments

- **Copper screen:** per spot about 1 h: OCP, EIS, LPR, in ASTM D1141 substitute seawater; cyclic polarization (ASTM G59/G61) at the end or on selected spots only. ([PR 180, 2026-10-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6464142493))
- **Sensor kit:** Atlas Scientific's env-SDS kit "would be ideal" once funding arrives (conductivity, ORP, DO, pH, temperature); meanwhile dummy stand-ins demonstrate the workflow and robot moves. ([issue 148, 2026-10-10](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382004))
- **pH and conductivity probe:** ideally no storage in water, small enough for a standard 20 mL vial; would rather have conductivity, or conductivity + pH + temperature in one. ([issue 237, 2026-07-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/237#issuecomment-6645115568))
- **Idle probe parking:** when idle, park the pH probe in a vial capped by the capper/decapper. ([issue 237, 2026-07-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/237))
- **Dip probe:** about $1,000, a type that needn't be stored in liquid. ([issue 148, 2026-09-15](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353381361))
- **CubXL powder dosing:** one powder dispensed in various quantities to precise locations, powder changes manual; a smaller dosing module "might be worth exploring". ([issue 222](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/222), [issue 148, 2026-10-10](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353382181))
- **Doser tilt:** the miniature doser tilts back (outlet up) for gantry moves. ([byu-vcl PR 274, 2026-10-13](https://github.com/vertical-cloud-lab/byu-vcl/pull/274#issuecomment-6155345972), cited in [PR 240](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/240))
- **Livestream:** the CubXL streams its wide-angle camera, built on the newest files and framework found across DAL and byu-vcl. ([issue 314, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/314))

## Process rules

### Sourcing, CAD and figures

- **Verify Edison:** check Edison's references by reading the full articles through the Pi. ([issue 148, 2026-09-15](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353381568))
- **Real parts and prices:** get vendor parts and prices through the Pi, fasteners included; recreate CAD from official specs, images and videos. ([issue 148, 2026-10-10](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/148#issuecomment-6353381812))
- **Build animations:** animate the build from the order list, each part matched to its vendor page and datasheet "so we can catch more errors earlier on". ([PR 180, 2026-11-09](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6753391753))
- **Validate links:** product links must be live and carry real product-page information. ([issue 237, 2026-07-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/237#issuecomment-6645115568))
- **Print figures:** 6.5 in wide, 300 dpi, panels (i), (ii) in 8 pt Times New Roman; show only what the animation shows and mark steps not yet built. ([PR 180, 2026-10-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6461768945))
- **Simulated data:** keep simulated colors honest; never present simulated data as measured. ([PR 180, 2026-10-28](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6464142493))
- **Arrived parts:** post photos of parts that come in on the build PR. ([PR 264, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7389148972))
- **One branch:** ask Claude on a PR, not an issue, so the work stays on one branch. ([issue 236](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/236))
- **Survey first:** before building, review every related issue, PR and comment in DAL and byu-vcl so the newest files are used. ([issue 314, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/314))

### Poster and project page (issue 306, PR 365)

- **Layout:** #betterposter with the title on the left, a small simple image bottom left, a 2×2 grid on the right and a QR code. ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))
- **Small poster:** "keep in mind that this is a relatively small poster": watch image and font sizes, amount of text and number of visuals. ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797), [issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))
- **Story:** ONR YIP motivation (DED copper alloys replacing other forms), then traditional corrosion tests and their limits, then automation and the CubXL. ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))
- **Gap:** say that electrochemical corrosion screening isn't new; add one or two references in de-emphasized gray text. ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Real images:** a real DED image, real step photos with a single-experiment timeline (cropped intelligently), and a labeled CubXL photo with unbuilt parts as transparent overlays, potentiostat included. ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Explain results:** use simulated or synthetic data to show what a good and a bad corrosion dataset look like, with labels or color. ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Ship art:** a proper CAD ship render with a cutaway; keep the little ship bottom left ("That's fun"). ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Credit:** highlight Jarrett's contributions; acknowledge Ursa Laboratories' founder. ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592), [PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Title and delight:** offer several titles (e.g. "automated corrosion screening helps get novel metal alloys 3D printed onto Navy ships"), add a surprise-and-delight element, rubber-duck with Edison. ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))
- **Footer:** apply his robot-arms poster footer feedback. ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611336797))
- **Project page:** a CubXL corrosion page, or a section of the DAL project page linked from the repo homepage. ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))
- **Replies:** recap in the PR; the issue reply "Very brief Max 200 characters with the link". ([issue 306, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/306#issuecomment-7608584592))

## Open questions

- **Seawater vendor:** Government Scientific, Thomas Scientific or Zoro for the Ricca substitute seawater? Asked by Ben and Claude ([PR 264, 2026-12-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264#issuecomment-7444318947), [PR 264](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/264)); unanswered.
- **Cu–Ni stock:** does the lab have Cu–Ni stock, or order the bars; solutions and tubes from Chem Stores; lapping film from the Prototyping lab? Asked by Ben ([PR 180, 2026-11-09](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/180#issuecomment-6753209664)); unanswered.
- **CubXL potentiostat:** which tests it must run, so which to buy (EmStat Pico, Pico dev kit or MYSTAT)? Asked by Jarrett and Claude ([issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557)); unanswered beyond EIS.
- **Porter's probe:** keep it or give it back? Asked by Jarrett ([issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557)); unanswered.
- **Overnight and salt water:** are unattended overnight runs allowed, and may Porter's EZstat be used in salt water? Asked by Claude ([issue 221, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/221#issuecomment-6644794557)); unanswered.
- **Where to publish:** corrosion in the Advanced Materials article, or separately? Asked by Claude ([`alloy-corrosion/README.md` §9](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/corrosion-build-20261116/alloy-corrosion/README.md#9-questions-to-settle)); unanswered.
- **Livestream:** fix byu-vcl's camera-0 stills while streaming, and keep the stream public or make it unlisted? Asked by Claude ([issue 314, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/314#issuecomment-7348611906)); unanswered, no PR opened.
- **Poster choices:** does "good vs bad" mean alloys or measurements; founder by name or role only; Edison blind read of draft 4; TMS slot fit? Asked by Claude ([PR 365, 2026-12-11](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/365#issuecomment-7611347165)); unanswered.
