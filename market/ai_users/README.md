# AI organizations as users of the lab's cloud facilities

Which AI organizations could use the Vertical Cloud Lab's cloud facilities, starting with the digital alloy
lab? The list covers pure-AI labs, AI science platforms and computational AI-for-science firms, especially
those advertising scientific results. For each, it gives what they could run here, the role to approach and
the sources. It follows up
[issue 573's comment of 19 Dec 2026](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/573#issuecomment-7874799506),
which found that nothing in the lab's GitHub framed AI organizations as users.

| File | What it holds |
|---|---|
| [`ai_users.csv`](ai_users.csv) | every target, ranked by likelihood x value: what they advertised, whether they have used outside labs, what they could run here, what they'd gain, the ask, the role to approach, a named speaker where a public source allows, both scores with reasons, an opening sentence for the e-mail, and sources |
| [`outreach.md`](outreach.md) | five first e-mails, one per kind of organization, each under 170 words with the target's opening sentence, and questions for the first call |
| `ai_users.yaml`, `build_ai_users.py` | the source and the build (`--check` fails on contact details, an over-long e-mail or a stale CSV) |

## Open now: programs the lab can enter

- **Anthropic's [Model Hardware Standard research preview](https://www.anthropic.com/news/model-hardware-standard-research-preview)**
  (waitlist form in the post). It is for "scientific research labs and advanced manufacturers". Universal
  Robots and Raspberry Pi, whose hardware the lab runs, are adding MHS support. No named partner works with
  metals. Draft 5 in `outreach.md` is the form answer.
- **Anthropic's [AI for Science credits](https://support.claude.com/en/articles/11199177-anthropic-s-ai-for-science-program)**:
  already applied (byu-vcl #325, 6 Nov 2026).
- **[Claude Conjectures](https://www.anthropic.com/conjectures)** grants (17 Dec 2026): $120,000 in cash plus
  $100,000 in Claude credits for each lab that tests one of several hundred biology conjectures. Reviews start
  in the first week of January. All the conjectures are biology, so this fits the VCL's wet lab, not the alloy
  lab. The same page reopens Anthropic's guest investigators program (8 to 12 weeks with its scientists).
- **The [Microsoft Discovery app](https://azure.microsoft.com/en-us/blog/announcing-microsoft-discovery-general-availability-and-microsoft-discovery-app-preview/)**
  (preview, on GitHub), aimed at academic labs: a way to build a working connector before asking for a listing.
- **The Genesis Mission Consortium**: DOE said on
  [22 Jul 2026](https://www.energy.gov/undersecretaryforscience/articles/us-department-energy-announces-more-800-million-partner)
  that it is expanding engagement to academic institutions. Most of the AI organizations below have signed
  Genesis agreements.

## Ranked list

Score is likelihood x value (both 1 to 5; see "How the scores work"). The CSV has every field.

<!-- BEGIN ai_users table (build_ai_users.py writes this) -->
| # | Organization | Program | Score (L x V) | Ask | Role to approach |
|---|---|---|---|---|---|
| 1 | Anthropic | Model Hardware Standard (MHS) research preview | 20 (5 x 4) | A place in the research preview, then a letter of collaboration naming the lab as an MHS pilot site for metal powder and printing. | MHS research preview team (Anthropic's Beneficial Deployments team) |
| 2 | Anthropic | AI for Science program, Claude Conjectures and guest investigators | 16 (4 x 4) | Credits through the AI for Science program (applied 6 Nov 2026), a guest-investigator stint for a lab member, and a call about extending Conjectures to materials with the lab as a test site. | AI for Science program; the science team that runs Claude Conjectures |
| 3 | Lila Sciences | AI Science Factories (autonomous labs) | 16 (4 x 4) | A pilot: two or three of its alloy leads made into powder and printed, with a letter of collaboration. | Materials science lead for its autonomous labs, or its partnerships team |
| 4 | Microsoft | Microsoft Discovery (agentic R&D platform) | 16 (4 x 4) | A pilot connector and a listing among Discovery's lab partners, Azure credits for the agents, and a letter of collaboration. | Microsoft Discovery & Quantum, product innovation and partner ecosystem |
| 5 | Amazon | Amazon Discovery Labs (with AWS) | 15 (3 x 5) | A call about a metals program, and AWS research credits for the lab's agents and data. | Amazon Discovery Labs program lead (Amazon Sustainability science) |
| 6 | OpenAI | OpenAI for Science | 15 (3 x 5) | API credits and a co-designed campaign, written up for its science blog; a letter of collaboration. | OpenAI for Science, research partnerships |
| 7 | NVIDIA | ALCHEMI (chemistry and materials), AI for science | 12 (3 x 4) | An academic hardware grant or credits, and a joint case study. | ALCHEMI product team, or higher-education and research developer relations |
| 8 | SandboxAQ | Large Quantitative Models (AQChemSim, ReAQT) | 12 (3 x 4) | A paid validation pilot under its CHIPS program, or a letter of collaboration. | Materials programs lead for the CHIPS award (lab partnerships) |
| 9 | Google DeepMind | Science unit and its UK automated materials lab | 12 (3 x 4) | A data collaboration on alloys and a letter; Google Cloud research credits. | Science unit (materials), or the UK lab's research lead |
| 10 | Edison Scientific | Kosmos (AI scientist) | 12 (4 x 3) | A joint case study (Kosmos proposes, the lab tests), credits for the lab, and a letter. | Kosmos product or partnerships lead |
| 11 | Meta | FAIR chemistry and the BoTorch/Ax team (an existing partner) | 12 (4 x 3) | Extend the existing letter to a data collaboration. | The BoTorch team (existing contact); staff are not named here because Meta is a partner |
| 12 | Project Prometheus | AI for physical engineering ("artificial general engineer") | 10 (2 x 5) | A data pilot. | Head of data or manufacturing partnerships |
| 13 | Citrine Informatics | AI platform for materials R&D (Catalyst, Apex) | 9 (3 x 3) | A referral pilot, platform access for the lab, and a letter of collaboration. | Academic and startup programs lead |
| 14 | Physical Superintelligence (PSI) | AI-native physics lab | 9 (3 x 3) | An introductory call and a small pilot if a prediction fits the lab's line. | Head of experimental validation, or the CEO |
| 15 | QuesTek Innovations | Computational alloy design (ICMD) | 9 (3 x 3) | A screening pilot and a letter of collaboration. | Additive-manufacturing alloy programs lead |
| 16 | CuspAI | AI Materials Foundry | 9 (3 x 3) | Research membership in the Foundry, or a pilot with one of its members. | AI Materials Foundry partnerships lead |
| 17 | Periodic Labs | Autonomous materials lab and the Neon model | 8 (2 x 4) | An introductory call; a letter if a fit appears. | Materials science lead |
| 18 | Radical AI | Self-driving lab for alloys | 6 (2 x 3) | A pilot on one alloy. | Alloy programs lead |
| 19 | Orbital Industries (formerly Orbital Materials) | AI-designed data-center cooling hardware (Orbital IT) | 6 (2 x 3) | An introductory call about printed metal parts for its direct-to-chip prototypes. | Direct-to-chip cooling team lead (San Francisco) |
| 20 | Discovered Materials | AI materials discovery for chips; $1M grand challenges | 4 (2 x 2) | A call about supplying measured data for the challenge. | Co-founders |
<!-- END ai_users table -->

## Findings

- **AI labs already rent cloud labs, but only for biology and chemistry.**
  - OpenAI ran GPT-5 on Ginkgo Bioworks' cloud lab: 36,000 reactions, with protein cost down 40%
    ([5 Feb 2026](https://openai.com/index/gpt-5-lowers-protein-synthesis-cost/)).
  - It ran GPT-5.4 on Molecule.one's lab: 10,080 reactions
    ([17 Jun 2026](https://openai.com/index/ai-chemist-improves-reaction/)).
  - Microsoft Discovery will send experiments to Ginkgo's cloud lab, "no in-house automation required"
    ([2 Jun 2026](https://azure.microsoft.com/en-us/blog/announcing-microsoft-discovery-general-availability-and-microsoft-discovery-app-preview/)).
  - Amazon is putting up to $100 million into Lila Sciences' autonomous labs
    ([1 Dec 2026](https://press.aboutamazon.com/2026/12/amazon-launches-discovery-labs-to-find-new-materials-faster)).
  - None of these connects to a metals or printing lab.
- **Computational-only results now arrive monthly, each with an outside check.** OpenAI released results in
  mathematics, computer science and physics and asked outside experts to form groups to check them
  ([26 Oct 2026](https://openai.com/index/building-scientific-understanding-with-academic-communities/)).
  Physical Superintelligence proved a quantum-computing conjecture with an Anthropic model, and its CEO says
  the company is working out how to validate computational results with experiments
  ([TechCrunch, 10 Nov 2026](https://techcrunch.com/2026/11/10/psi-is-trying-to-make-a-business-out-of-ai-driven-scientific-discovery/)).
  Math can be checked in Lean; a materials claim can only be checked by an experiment.
- **Anthropic now pays outside labs to check what its agents find.** Claude Conjectures offers up to
  $100 million for biology. Its Model Hardware Standard is the most concrete opening for this lab, because the
  preview asks for advanced manufacturers and runs on hardware the lab already uses.
- **Computational firms say they need lab partners.** SandboxAQ's $500 million CHIPS award screens millions of
  materials and then validates "with lab partners", including magnets free of rare earths. CuspAI's AI
  Materials Foundry (more than 45 founding members) runs "design through experimental validation".
- **The pitch is fidelity, not volume.** The lab plans up to three compositions a day, far fewer than a
  plate-based biology lab. What the lab adds is a printed part and its tensile data, a check that screens and
  simulations can't give. Amazon's rule that a material counts only "when it works in the real world" makes the
  same point.
- **AI labs hire for biology, not materials.** Anthropic's open roles in life sciences, healthcare and biosecurity
  rose from 10 in March to 37 on 3 Dec 2026, and OpenAI had 21
  ([Epoch AI](https://epoch.ai/data-insights/anthropic-life-sciences-hiring)). None of the posts found mentions
  metals, so a materials pitch competes with biology for these teams' attention. The MHS preview, which is
  about hardware rather than a field, is the exception.
- **Heat is a common thread.** Amazon's first Discovery Labs programs include data-center cooling. PSI earns its
  revenue so far by simulating heat and power in data centers. Periodic Labs is helping a chip maker with heat
  dissipation ([its site](https://periodic.com/)), and one of Discovered Materials' challenges maps grain
  structure to thermal properties. Orbital Industries, formerly Orbital Materials, now builds data-center cooling
  and has a direct-to-chip team
  ([tech.eu](https://tech.eu/2026/05/28/orbital-industries-secures-50m-to-scale-data-centre-infrastructure-systems/)).
  Printed aluminum heat exchangers would be the lab's nearest offer. The lab
  measures density and tensile properties, not thermal ones, so this needs a partner instrument (a proposal,
  not a capability yet).
- **Two warm leads already exist in the GitHub.** Lila Sciences expressed interest in self-driving-lab efforts
  (your note on the workshop's sponsor list), and the lab is already a customer of Edison Scientific. Meta is
  already a partner through the BoTorch letter, so it is listed only so that it isn't approached twice.

## Where the lab's GitHub already touches this

- byu-vcl #380, "The value of open science in the age of AI": dated quotes from Anthropic, OpenAI and DOE
  ([`key_quotes.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/db24bf3/outputs/issue-380-open-science-ai/language/key_quotes.md)),
  and the recommendation to expose each instrument as an MCP server and make the drivers MHS-compatible
  ([`RECOMMENDATIONS.md`](https://github.com/vertical-cloud-lab/byu-vcl/blob/db24bf3/outputs/issue-380-open-science-ai/RECOMMENDATIONS.md)).
- [byu-vcl #496](https://github.com/vertical-cloud-lab/byu-vcl/issues/496#issuecomment-7354112176): a question
  for a Lila co-founder's MRS keynote, "the verifier is the experiment".
- [Your workshop note](https://github.com/vertical-cloud-lab/structural-alloy-sdl-workshop/pull/2#issuecomment-4894418097)
  ("Google Deepmind, Lila (interest, no lab yet), Periodic Labs") and that PR's sponsor list.
- byu-vcl #155's [startup landscape](https://github.com/vertical-cloud-lab/byu-vcl/blob/claude/issue-155-20261009-0342/docs/startup-landscape/README.md):
  hiring and funding of about 20 AI-for-materials startups.
- [byu-vcl #325](https://github.com/vertical-cloud-lab/byu-vcl/issues/325) and
  [#326](https://github.com/vertical-cloud-lab/byu-vcl/issues/326): the AI for Science application and Claude
  Science.
- This repo: `company-landscape.md` (Citrine and QuesTek as possible partners), `genesis-mission-gotchas.md`
  (A-Lab with Google DeepMind as a peer) and `edison-trajectories/radical-ai-assessment.md`.

## What the lab can offer, and its limits

- **Now:** an AMAZEMET ultrasonic atomizer that melts a few hundred grams per run. Two of five bronze runs made
  powder, at high yield, but the five aluminum runs since training (October 2026) made too little to weigh
  ([200 W study](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/desktop-lpbf-fast-track/desktop-lpbf/200w-induction/README.md)).
  An outside academic group's Al-Si-Cu bar is due in Feb 2027 (issue 480). Also printing on a University of
  Utah laser powder bed fusion machine; density and tensile tests; CALPHAD and Bayesian optimization; and runs
  planned and logged on GitHub, where agents read the atomizer's panel through Raspberry Pi cameras.
- **In build:** the lab's own desktop laser powder bed fusion printer.
- **Limits:** the proposal plans up to three compositions a day, a rate not yet reached; aluminum powder is
  still being tuned; no open instrument drivers yet (byu-vcl #380 plans them); no thermal measurements; any
  pilot goes through BYU's agreements for outside users, as in issue 480.

## How the scores work

- **Likelihood** of a pilot run, a credit or grant award, or a signed letter of collaboration within about six
  months of a good ask. 5: an open application, waitlist or grant the lab can enter now, which fits what the lab
  does; 4: has run its AI on an outside or cloud lab, or invites outside experimental partners, and the lab has
  a link; 3: needs outside experiments, but there is no open call or link; 2: experiments in-house only, a field
  the lab doesn't serve, or so large that a small lab is unlikely to be heard; 1: a competitor, or no public
  interest in experiments.
- **Value** to the lab. 5: could fund sustained use (repeat campaigns, six-figure awards or more) and bring
  national visibility; 4: credits, tools or a platform listing from a major organization, or a strong letter;
  3: a credible pilot user or collaborator; 2: indirect (a network or data exchange); 1: minimal.
- Ties go to the higher value, then the higher likelihood, then US organizations, then alphabetical order.

## Rules this list follows

- **Names** only where a linked public source shows the person speaking on the program in question; otherwise a
  role. Never staff at the lab's partners (Meta is one) or at national labs.
- **No contact details:** no e-mail addresses, phone numbers or street addresses; the build fails on one.
- **Sources:** each row's facts come from its listed links, read on 19 Dec 2026, through the lab's browser route
  where a site refuses the runner (openai.com, anthropic.com, energy.gov). Ideas that are the lab's own are
  marked "Proposal" in the notes, and unanswered questions "Open".

## Checked and left out

- **Ginkgo Bioworks and Molecule.one** run the cloud labs that OpenAI and Microsoft used. They are peers that
  offer lab capacity, not users of it.
- **Mattiq** sells experimental materials data for AI (byu-vcl #155), the same thing the lab would offer.
- **xAI** signed a Genesis Mission agreement (Dec 2025). No 2026 science program or use of outside labs was
  found.
- **Sakana AI** (Tokyo): its AI Scientist ([Nature paper, Mar 2026](https://www.cs.ubc.ca/news/2026/03/ai-scientist))
  does computational research only. No experimental partners were found, and it is outside the US.
- **Ai2** (Seattle): Asta and [AutoDiscovery](https://allenai.org/blog/autodiscovery) (Feb 2026) analyze
  literature and datasets. No lab work was found.
- **FutureHouse**, Edison Scientific's nonprofit parent, works on biology, with its own wet lab. Edison has a
  row.
- **Oracle** is exploring the Model Hardware Standard for robots in data centers and automated labs
  ([16 Dec 2026](https://www.anthropic.com/news/model-hardware-standard-arm)). No science program was found.
- **IBM Research** signed a Genesis Mission agreement (Dec 2025), and its RoboRXN turns chemistry procedures into
  lab automation steps. No 2026 science program or use of outside labs was found.
- **Hugging Face** is adding MHS support to its LeRobot robotics library. It is a tool partner, not a user.
