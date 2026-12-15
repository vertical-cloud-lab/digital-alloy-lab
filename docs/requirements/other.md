# Everything else: Sterling's requirements

As of 2026-12-12, compiled for [issue 401](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/401). Sources and format: [README](README.md).

## Hard constraints

- **Unnamed partner:** keep the metal-DLP company unnamed in the repo, as the call transcript's manifest asks. ([PR 229, 2026-11-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/229#issuecomment-6642218467))

## Objectives

- **Project page content:** "focus on all things DAL": FLAIME and YIP proposals, atomization videos, periodic-table heatmaps, proposal figures, vertical lab, desktop LPBF, BOFN and pKGFN, a full SOP run, a powder-doser link. ([issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313#issuecomment-7351052547))
- ~~**Page scope:** robot-arm content (teleoperation clip, auger insertion, AprilTags, enclosure build, gripper camera prototyping).~~ ([issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313)) Superseded by "Ignore the robot-arms specific instructions here and instead focus on all things DAL" ([issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313#issuecomment-7351052547)).
- **Future work:** a section of follow-up ideas drawn from DAL and byu-vcl threads, e.g. vertical-lab automation of the atomizer with UR arms and MiR bases. ([issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313))
- **TMS abstracts:** the page lists the group's relevant TMS abstracts. ([PR 322, 2026-12-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/322#issuecomment-7431874746))
- **QR stamp (idea):** a metal 3D-printed QR-code stamp made from our own atomizer powder, for conferences: "a fun, non-obnoxious thing". ([issue 145, 2026-07-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/145))

## Process rules

### Project pages

- **Author line:** "name the students", ordered by contribution, not alphabetically; with Xavier and Gage as co-first authors ("Xavier first first-author") ([PR 316, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7361402496), [PR 316, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388332315), [PR 322, 2026-12-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/322#issuecomment-7432532058))
- **Left-align:** "there should be more left-alignment": body text, captions and lists left-aligned; center only where it helps, such as the title block. ([PR 316, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388332315))
- **Two lines, not three:** big standalone messages fit two lines at desktop width, per Jean-luc Doumont: shorter wording first, then layout. ([PR 316, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388332315))
- **Videos must play:** one press must play embedded videos, on the preview and on Pages. ([PR 316, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388332315))
- **Cut weak items:** drop items that don't add much (as with the MRS Fall 2025 talk). ([PR 316, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316#issuecomment-7388332315))
- **Page runs:** review every issue and PR comment first; plan to use the full 6 hours; commit periodically for review; check for his comments hourly; use Edison and cite SDL papers. ([issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313), [issue 313, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/313#issuecomment-7351052547))

### Visualizations and research runs

- **Real animation:** "animated visualization doesn't mean just draw a trace..". ([issue 323, 2026-12-08](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323#issuecomment-7529468969))
- **Narrated summary:** a short 1-minute narrated summary with conclusions, "cringe-filter optimized". ([issue 323, 2026-12-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323))
- **Surveys:** "you can do better": add an animated visualization and a narrated YouTube video; approximate costs may use used and second-hand sellers, found through the Pi. ([PR 321, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/321#issuecomment-7367807544))
- **Assembly visuals:** animate the assembly, check for interference, use simulation tools as needed. ([issue 308, 2026-12-01](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/308))
- **Field-test tools:** download, install and field-test the simulation methods; analyze the datasets, ML models and equations. ([issue 323, 2026-12-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323#issuecomment-7420317160))
- **Research sources:** Edison plus manual literature search with the Pi's headed Chromium; key companies and published specs. ([issue 319, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/319), [issue 323, 2026-12-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/323))
- **Technology vetting:** commercializability, markets, sophistication, comparisons, underpinnings, government funders, PMs and PIs; "specifically this kind of application, not just generic". ([PR 229, 2026-10-29](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/229#issuecomment-6488305248))
- **Class visuals:** "The custom desktop one": our desktop LPBF machine only, 3 slides per simulation method, 1920×1080 clips. ([issue 324, 2026-12-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/324#issuecomment-7420949923))
- **Deadline runs:** up to 4 sub-agents in parallel, push partial work about every 10 minutes, start no new long simulation. ([issue 324, 2026-12-04](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/324))

## Open questions

- **Unlisted videos:** keep the page's unlisted videos unlisted, or make them public before the page goes live? Asked by Claude ([PR 316, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316)); unanswered.
- **Pages deploy:** `pages.yml` from PR 316's description is still not on main; needed before 15 Dec for the robot-arm poster's QR code. Asked by Claude ([PR 322, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/322)); unanswered.
- **Safari second press:** leave it, or load YouTube's player on scroll for Safari and iOS? Asked by Claude ([PR 322, 2026-12-03](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/322)); unanswered.
- **Which TMS abstracts:** which count as this work, and Seth still named as the camera poster's presenter? Asked by Claude ([PR 322, 2026-12-05](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/322#issuecomment-7431881894)); unanswered.
- **27 Oct video title:** titled Cu70/Ni30, but the run log says 630 bronze; which is fixed? Asked by Claude ([PR 316, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/316)); unanswered.
- **Mg LPBF:** does Utah allow Mg on the MIDI, does Mg pass BYU's hazard review, and which alloy framing? Asked by Claude ([issue 319, 2026-12-02](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/319#issuecomment-7352943200)); unanswered.
