# First e-mails to AI organizations

One short e-mail per kind of organization. Each target's row in [`ai_users.csv`](ai_users.csv) names its draft
(`email_draft`) and gives an opening sentence written for it (`email_hook`), which replaces
`[Opening sentence]`. With that sentence in place, every e-mail stays under 170 words; `build_ai_users.py`
checks this.

Before sending:

- Check that the opening sentence's facts are still current (each row's sources are dated).
- Check the lab's own facts too. As of 19 Dec 2026, bronze has atomized well but the five aluminum runs since
  training made too little powder to weigh; printing is on the University of Utah's machine until the lab's
  desktop printer is built; and up to three compositions a day is the proposal's plan, not a rate reached yet.
  Update the drafts as these change.
- Send it to the role the row names. Only use a person's name where the row names one with a public link.
- Attach nothing confidential. Send a short public one-pager or a link to this repo; don't send the proposal's
  private files.

## Draft 1: science teams at frontier AI labs (OpenAI, Google DeepMind, Anthropic)

**Subject:** A metals lab for testing your model's materials ideas

> Hello [Name or team],
>
> [Opening sentence]
>
> I run the Vertical Cloud Lab at BYU. We are building a digital alloy lab: an ultrasonic atomizer makes
> powder from a few hundred grams of metal, we print it by laser powder bed fusion, and we measure density and
> tensile strength. Bronze atomizes well; aluminum is still being tuned. AI agents already work alongside us on
> GitHub.
>
> Would you run a small campaign with us? Your model proposes compositions, we make and test them, and the data
> goes back after each round. We would publish the results, failed runs included, and write them up with you.
>
> We'd ask for API credits and a short letter of collaboration we can cite in proposals.
>
> Could we have 20 minutes in the next few weeks?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 2: science platforms (Microsoft Discovery, Amazon and AWS, NVIDIA)

**Subject:** A metals lab your platform's agents can run

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU is building a small digital alloy lab: an ultrasonic atomizer that makes powder
> from a few hundred grams of a new alloy, laser powder bed fusion printing, and density and tensile tests. Our
> agents already read the atomizer's panel through Raspberry Pi cameras. Next come open drivers for each
> instrument (MCP, and the Model Hardware Standard once it is open source), so an agent on your platform could
> send a composition and get measured results back.
>
> We'd like to build that link as a pilot: your platform plans the campaign, our lab runs it, and the results
> come back as data. In return we'd ask for credits for the agents and a letter of collaboration.
>
> Could we walk you through the lab and the plan in a 20-minute call?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 3: AI-for-science companies with their own labs (Lila Sciences, Periodic Labs, Radical AI)

**Subject:** Printing your best alloy leads

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU is building a line that turns a new alloy into printed test parts: an
> ultrasonic atomizer makes powder from a few hundred grams, we print it by laser powder bed fusion, and we
> measure density and tensile strength. Bronze atomizes well; aluminum is still being tuned. The line answers a
> question discovery labs often leave open: does a promising composition still work as a printed part?
>
> Would you send us two or three of your leads as a pilot? We would return the printed density and tensile
> results, failures included. If the results help your programs, a letter of collaboration would help ours.
>
> Could we talk for 20 minutes in the next few weeks?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 4: computational materials AI and AI scientists (SandboxAQ, CuspAI, QuesTek, Edison, Prometheus, Meta)

**Subject:** Testing your alloy predictions in printed metal

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU is building a line that tests alloy predictions in metal. An ultrasonic atomizer
> turns a few hundred grams of a new composition into powder, we print it by laser powder bed fusion, and we
> measure density and tensile strength. Bronze atomizes well; aluminum is still being tuned. CALPHAD and
> Bayesian optimization choose what to make next.
>
> We'd like to run a small validation pilot with you. You pick the compositions, we make and test them, and the
> data comes back in a form your models can train on. We publish our data openly and could discuss a delay
> before release.
>
> Could we have 20 minutes to see whether this fits your plans?
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Draft 5: the Model Hardware Standard research preview (Anthropic's interest form)

**Form answer or e-mail:** why the lab should join the preview

> Hello [Name or team],
>
> [Opening sentence]
>
> The Vertical Cloud Lab at BYU is building a metals line that AI agents can run: an ultrasonic atomizer whose
> panel our agents already read through Raspberry Pi cameras, and a desktop laser powder bed fusion printer now
> in build. Our plan calls for one open driver per instrument, compatible with MHS once it is open source,
> starting with instruments that already have interfaces (Universal Robots, MiR, an OT-2 and a CubXL).
>
> We'd like to join the research preview as a metals and additive-manufacturing site. Fine metal powder, inert
> gas, molten metal and a laser bring hazards worth building safety evaluations for, and we would share what we
> learn.
>
> We could start as soon as the preview allows, and would report back publicly.
>
> [Name], Vertical Cloud Lab, Brigham Young University

## Questions for the first call

- **What would you want to test?** A model's alloy proposals, a screen's top candidates, or an agent operating
  real instruments?
- **How many compositions, and how fast?** The lab plans up to three a day; is fidelity (printed parts,
  tensile data) worth more to you than volume?
- **What data format and access?** Raw instrument files, a summary table, or an API your agents can call?
- **Open or delayed?** The lab publishes its data, failed runs included; would a short delay before release
  matter?
- **What would you put in?** Credits, a grant, a paid pilot, or staff time, and what a letter of collaboration
  from you could say.
