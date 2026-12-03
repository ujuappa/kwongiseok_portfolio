# Review Iteration History: The Town Is the Resume

This file records each review round of [the plan](../plan.md). The findings themselves are in [review-findings.md](review-findings.md).

## R1: Parallel specialist review of the first draft

- **Mode:** team
- **Spec-aware mode:** not engaged
- **Specialists engaged:** junior-developer, adversarial-validator, evidence-based-investigator, user-experience-designer
- **New input provided:** The first draft, CLAUDE.md, docs/PLAN.md, every file in `src/content/`, and the current village scene.
- **What was checked:** Facts against the content files, placement and panel prerequisites, phone and keyboard readability, privacy of the office art, the feed and chatbot assumptions, YAGNI on every idea, and conflicts with docs/PLAN.md.
- **Questions surfaced to user:** Is the character pick still required (F1)? Is the haptic cinema a village building (F15)? Do phones get the vertical street (F2)? Each has a recommended answer in the plan.
- **Findings raised:** F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12, F13, F14, F15, F16, F17, F18, F19, F20, F21, F22
- **Changed in plan:** Rules every place follows; How an entry finds its place; Ideas for each place; Places that aren't resume entries; Build order; Done when; Docs to update when this is built; Open questions for the owner; Deferred (YAGNI); Review History
- **Changed in tech-notes:** —
- **Stability assessment:** High structural change. Above 80% chance that a second round improves the plan, since most rules are new. Recommendation: continue after the owner answers.
- **Next-step recommendation:** Blocked pending user input on F1, F2, and F15. Then run round 2 with the user-experience-designer and adversarial-validator on the new rules.

## R2: Checking the new rules after the owner's decisions

- **Mode:** team
- **Spec-aware mode:** not engaged
- **Specialists engaged:** user-experience-designer, adversarial-validator
- **New input provided:** The revised plan, the owner's three decisions (optional pick, haptic cinema as its own building, vertical street on phones), and the R1 findings with their resolutions.
- **What was checked:** Whether the new rules contradict each other, the desktop fit with real label lengths, the optional pick's behavior against the current code, the placement rule against every entry, per-entry anchors on `/map/`, the degree wording, the contact link, and YAGNI on the new rules.
- **Questions surfaced to user:** —
- **Findings raised:** F23, F24, F25, F26, F27, F28, F29, F30, F31, F32, F33, F34, F35, F36, F37
- **Changed in plan:** Rules every place follows (all subsections, plus the new One list of places, three layouts); How an entry finds its place; Haptic Device; Degree and teaching; Missionary and army service; Skills and languages; Build order; Done when; Docs to update when this is built; Deferred (YAGNI); Review History
- **Changed in tech-notes:** —
- **Stability assessment:** Medium structural change: the rules were sharpened rather than replaced, and no Pick changed its main idea. The stop rule was not met (round 2 raised 9 major findings), but the medium-plan cap of two rounds is reached.
- **Next-step recommendation:** Stop: round cap reached. Run the 30-second skim test in build step 2 as the next check instead of a third review round.
