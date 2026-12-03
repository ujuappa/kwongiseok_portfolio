# Review Findings: The Town Is the Resume

This file records every finding raised while reviewing [the plan](../plan.md) and how each was resolved. Round-by-round history is in [review-iteration-history.md](review-iteration-history.md).

## Major findings

### F1: A required character pick blocks the "one view" promise

- **Agent:** user-experience-designer, junior-developer
- **Category:** assumption refuted
- **Finding:** A first-time visitor meets the character gate before the town. The town behind it is dimmed and unreachable by keyboard, so a recruiter's first seconds go to a choice unrelated to the resume.
- **Evidence considered:** docs/PLAN.md says the pick is "Still required before entering". `src/scenes/village/village.ts` `openGate` sets `ground.inert = true`, and `Village.astro` dims the ground under `.is-gated`.
- **Resolution:** The plan states that the town is visible and usable on first load. The owner made the pick optional on 2026-12-03, and docs/PLAN.md records the change.
- **Resolved by:** user input
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → One view, readable without a click; Decisions made
- **Changed in tech-notes:** —

### F2: No commitment for phones

- **Agent:** user-experience-designer, junior-developer, evidence-based-investigator
- **Category:** ambiguity
- **Finding:** About 14 labeled places can't be read at 375px wide. The current village already hides its one-line labels on narrow screens.
- **Evidence considered:** `Village.astro` hides `.holds` below 30rem. docs/PLAN.md calls the plain index the version "for phones".
- **Resolution:** The plan commits to a vertical street below about 40rem and a 1280×720 fit on desktop. The owner confirmed on 2026-12-03.
- **Resolved by:** user input
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → One view, readable without a click; Decisions made
- **Changed in tech-notes:** —

### F3: The plan never says what a skimmer sees first

- **Agent:** user-experience-designer
- **Category:** ambiguity
- **Finding:** The name, role, graduation date, and contact had no place, and the mailbox sat at the edge. The internship, the most relevant entry for a recruiter, had no position.
- **Evidence considered:** The plan's "Places that stay" section; `src/content/profile.yaml`.
- **Resolution:** Added a town sign above the map and a ranking of places that sets both the layout and the keyboard order.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → A sign above the town for the skimmer
- **Changed in tech-notes:** —

### F4: Several Picks don't say what their entry is at a glance

- **Agent:** user-experience-designer, adversarial-validator
- **Category:** assumption refuted
- **Finding:** A clock reads as "time", not "scheduling platform". Departure lines of place names hide the roles. The languages sign leaves out the programming skills recruiters search for. The theater depends on motion. Some details were invented: a bronze medal, a truck, and one color per emotion.
- **Evidence considered:** `src/content/projects/imprint-success-dna.md`, `src/content/experience/rok-army.md`, `src/content/projects/haptic-device-for-hearing-impaired.md`, `src/content/profile.yaml`.
- **Resolution:** Every place now has a label from content. The clock tower gets a calendar face and a third-place ribbon. Board lines read "years · role · place". Skills become a text signboard. The army place describes security and vehicles, and the color list is marked as decoration.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Ideas for each place (Imprint, train station and gate, skills, haptic cinema)
- **Changed in tech-notes:** —

### F5: Places holding several entries had no clear click target

- **Agent:** user-experience-designer, junior-developer
- **Category:** ambiguity
- **Finding:** Windows, rooms, and board lines as separate targets would be too small for touch, and a station line like "Idaho" stood for three entries.
- **Evidence considered:** WCAG 2.5.8 target size; the plan's office, schoolhouse, and station Picks.
- **Resolution:** One click target per place. Sub-parts are decoration, and a place with several entries opens a list.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → Clicks and panels; Missionary and army service
- **Changed in tech-notes:** —

### F6: The panel was undefined and doesn't exist yet

- **Agent:** evidence-based-investigator, junior-developer, user-experience-designer
- **Category:** missing prerequisite
- **Finding:** The plan relied on a panel that has no component, URL, Back-button behavior, or no-JavaScript fallback.
- **Evidence considered:** `src/components/` holds only `PlainIndex.astro`. Village buildings are plain links to `/map/#section`. `PlainIndex.astro` already renders each entry in full.
- **Resolution:** The first version links each place to its entry on `/map/`, which gains one anchor per entry. The panel comes later as a layer over the links, reuses the plain index's markup, and has its behavior spelled out.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → Clicks and panels; Build order
- **Changed in tech-notes:** —

### F7: No rule for which entry goes in which place

- **Agent:** evidence-based-investigator, junior-developer
- **Category:** missing prerequisite
- **Finding:** The only placement mechanism today is the `newsroom` internal tag, and nothing said what a new project gets.
- **Evidence considered:** `src/lib/content.ts` `INTERNAL_TAGS`; `src/content.config.ts` has no place field; CLAUDE.md's internal-tag rule and its rule to update the add-content skill with schema changes.
- **Resolution:** Place-tags join `INTERNAL_TAGS`. Featured projects with a place-tag get landmarks, which caps them at three. Other projects become signs in the forge, so new projects need no new art.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** How an entry finds its place; Places that aren't resume entries
- **Changed in tech-notes:** —

### F8: Several labels would be invented text outside the content files

- **Agent:** adversarial-validator, junior-developer
- **Category:** standards conflict
- **Finding:** "Now showing: feel the movie", "Class of Dec 2026", "presses paused", and the departures board exist in no content file. That breaks the one-source-of-truth rule. A paused digest can't be detected, because `status: active` also means "running fine".
- **Evidence considered:** CLAUDE.md content rules; `src/content.config.ts` status enum; the YAML comment in `ai-news-digest.md`.
- **Resolution:** Labels come from content. Painted text is decoration only and never the sole carrier of information. The banner and board are built from entry fields, and the pause sign is deferred.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → Labels come from the content files; Degree and teaching; Missionary and army service; Deferred (YAGNI)
- **Changed in tech-notes:** —

### F9: The build-time RSS front page would be stale and fragile

- **Agent:** adversarial-validator, junior-developer, user-experience-designer, evidence-based-investigator
- **Category:** YAGNI candidate
- **Finding:** No feed URL is in the content, and the digest's runs are paused. The site only rebuilds on a push, so "today's" headlines would be frozen. A failed fetch could break the build.
- **Evidence considered:** `src/content/projects/ai-news-digest.md`; `.github/workflows/deploy.yml` has no schedule.
- **Resolution:** Replaced with a static newspaper built from the entry, linking to the live site. The live feed is deferred with a reopening trigger.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** AI News Digest: the newsroom; Deferred (YAGNI)
- **Changed in tech-notes:** —

### F10: The office windows drew the two draft projects

- **Agent:** adversarial-validator, user-experience-designer, junior-developer, evidence-based-investigator
- **Category:** standards conflict (privacy and drafts)
- **Finding:** The Pick showed a talent-release desk and labeled hard drives from two `draft: true` projects, while the plan said drafts stay hidden. Nothing in the plan checked the art against the privacy rules.
- **Evidence considered:** `drive-tracker.md` and `talent-release-signing.md` (draft, with privacy comments); the published `boncom-ai-solutions-intern.md` bullets.
- **Resolution:** The windows illustrate only the published experience bullets, in generic drawings. Drafts stay out until published, and a privacy check runs before the art ships.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** AI Solutions Intern: the solutions office; Build order
- **Changed in tech-notes:** —

### F11: "Ask the host" chatbot conflicts with static hosting

- **Agent:** all four
- **Category:** YAGNI candidate
- **Finding:** The chatbot needs a server-side function, an API key, and a spending cap. The site is static on GitHub Pages, and no stated need supports it.
- **Evidence considered:** `astro.config.mjs`, `.github/workflows/deploy.yml`, CLAUDE.md API key rule, docs/PLAN.md hosting decision.
- **Resolution:** Deferred, with the reopening trigger named.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** RAG business chatbot; Deferred (YAGNI)
- **Changed in tech-notes:** —

### F12: No build order, art source, or definition of done

- **Agent:** junior-developer
- **Category:** missing prerequisite
- **Finding:** The plan read like one weekend but needs about nine custom illustrations. It didn't say where the art comes from, what ships first, or when it's finished.
- **Evidence considered:** docs/PLAN.md build phases and the open village-style decision.
- **Resolution:** Added a four-step build order that starts with labeled placeholders, plus "Done when" criteria.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Build order; Done when
- **Changed in tech-notes:** —

### F13: Accessibility commitments were missing

- **Agent:** user-experience-designer, junior-developer
- **Category:** standards conflict
- **Finding:** The pulsing seat and changing lights carry meaning through motion. The plan didn't say how labels, focus, or screen readers work.
- **Evidence considered:** CLAUDE.md reduced-motion rule; WCAG 2.2.2 on pausing motion.
- **Resolution:** Added rules: HTML labels with contrast, a hidden illustration, an ordered list of places, focus rings, still versions under reduced motion, and a pause control for long motion.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Rules every place follows → Accessibility; Labels come from the content files
- **Changed in tech-notes:** —

### F14: The plan contradicts docs/PLAN.md without saying so

- **Agent:** evidence-based-investigator, junior-developer
- **Category:** standards conflict
- **Finding:** It changes the forge's role, the "six destinations" count, and the Signpost decision. It also didn't say whether the newsroom's stock dashboard survives.
- **Evidence considered:** docs/PLAN.md village table, build phases, and open decisions.
- **Resolution:** Added a "Docs to update" list and stated that the stock dashboard stays planned for later.
- **Resolved by:** evidence
- **Raised in round:** R1
- **Changed in plan:** Docs to update when this is built; Places that aren't resume entries
- **Changed in tech-notes:** —

### F15: Two "theaters" with different jobs

- **Agent:** user-experience-designer, evidence-based-investigator
- **Category:** ambiguity
- **Finding:** docs/PLAN.md puts a theater room in the pixel house for the shows you like, while the plan puts the haptic project in a theater too.
- **Evidence considered:** docs/PLAN.md village table.
- **Resolution:** Renamed the project's place to the "haptic cinema". The owner made it its own village building on 2026-12-03.
- **Resolved by:** user input
- **Raised in round:** R1
- **Changed in plan:** Haptic Device: the haptic cinema; Decisions made
- **Changed in tech-notes:** —

### F23: The newsroom failed the landmark rule

- **Agent:** adversarial-validator
- **Category:** assumption refuted
- **Finding:** The rule gave landmarks only to featured projects with a place-tag, but the AI News Digest isn't featured. "Plus the newsroom" patched it from outside the rule.
- **Evidence considered:** `src/content/projects/ai-news-digest.md` has the `newsroom` tag and no `featured`.
- **Resolution:** The rule now reads: a landmark for the `newsroom` tag, or for a featured project with a place-tag. A featured project without a place-tag goes to the forge.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** How an entry finds its place
- **Changed in tech-notes:** —

### F24: Per-entry anchors on /map/ don't exist and could collide

- **Agent:** adversarial-validator
- **Category:** missing prerequisite
- **Finding:** The plain index gives ids only to sections, not entries. Entry ids come from file names, so a project and an experience entry, or an entry and a section, could share one.
- **Evidence considered:** `src/components/PlainIndex.astro` renders each `<article>` without an id.
- **Resolution:** Anchors are prefixed by collection: `p-` for projects, `x-` for experience.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → Clicks and panels
- **Changed in tech-notes:** —

### F25: Places with several entries had no link target in the first version

- **Agent:** user-experience-designer, adversarial-validator
- **Category:** missing prerequisite
- **Finding:** The schoolhouse "opens a list", but the first version has no panel, and its entries sit in two `/map/` sections.
- **Evidence considered:** `PlainIndex.astro` puts the degree under `#education` and the teaching jobs under `#experience`.
- **Resolution:** Each title in a multi-entry label is its own link, at least 24px tall. The rule became one click target per entry, never per decoration.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → Clicks and panels; Labels come from the content files
- **Changed in tech-notes:** —

### F26: The graduation wording contradicted itself and the date

- **Agent:** adversarial-validator
- **Category:** assumption refuted
- **Finding:** The sign said "Graduating", the banner "Class of", and `/map/` says "Expected". The entry's date (2026-12-01) has passed while it's still marked expected, and a static site can't switch on the date.
- **Evidence considered:** `src/content/experience/byui-computer-science.md`; `formatPeriod` in `src/lib/content.ts`.
- **Resolution:** The sign reuses the `/map/` wording, the owner updates the entry when the degree is conferred, and the banner is decoration with only the year.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → A sign above the town for the skimmer; Degree and teaching
- **Changed in tech-notes:** —

### F27: The town sign's contact link had no target

- **Agent:** adversarial-validator, user-experience-designer
- **Category:** standards conflict
- **Finding:** The profile lists only LinkedIn, the mailbox has no address yet, and CLAUDE.md forbids a personal email.
- **Evidence considered:** `src/content/profile.yaml`; the mailbox's null link in `Village.astro`; the CLAUDE.md contact rule.
- **Resolution:** The contact link is the profile's LinkedIn link until the mailbox has a dedicated address or form.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → A sign above the town for the skimmer
- **Changed in tech-notes:** —

### F32: Nobody checked that the town fits one desktop screen

- **Agent:** user-experience-designer
- **Category:** assumption refuted
- **Finding:** 14 places, the sign, and the signboard at 16px don't obviously fit. Project summaries are 85–105 characters, and a 1280×720 window leaves about 1280×600 for the page.
- **Evidence considered:** `src/content/projects/*.md` summary lengths.
- **Resolution:** The target is a 1280×600 page area with labels wrapping at about 24 characters, up to four lines. Build step 1 measures the real labels, and the vertical street takes over when labels can't stay at 16px.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → One view, readable without a click; Build order; Done when
- **Changed in tech-notes:** —

### F33: The map, the phone street, and the screen-reader list could drift apart

- **Agent:** user-experience-designer
- **Category:** overlap
- **Finding:** Ranking by importance on a spatial map makes keyboard focus jump around the screen. An undefined street could become a second copy of `/map/`.
- **Evidence considered:** The current village already renders its buildings as one list.
- **Resolution:** Added "One list of places, three layouts". The ranked list is the only markup, ranks 1 and 2 sit in the center band, and street rows show only art and labels.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → One list of places, three layouts
- **Changed in tech-notes:** —

### F34: The skills signboard wasn't ranked and the gate's job was unclear

- **Agent:** user-experience-designer
- **Category:** assumption refuted
- **Finding:** The ranking put "the station and the gate" fifth as service entries, while the Picks gave the gate the skills and the pick invitation. Skills, which recruiters search for, had no rank.
- **Evidence considered:** The plan's ranking against its Skills and Missionary Picks.
- **Resolution:** The skills signboard is its own ranked item, as HTML text linking to `/map/`. The gate left the ranking, and the pick button moved to the square.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → A sign above the town for the skimmer; Skills and languages
- **Changed in tech-notes:** —

### F35: The optional pick had no behavior, and today's code blocks the town

- **Agent:** user-experience-designer
- **Category:** existing code path that breaks
- **Finding:** The current gate opens on its own for new visitors, makes the town unreachable, and can't be closed without picking.
- **Evidence considered:** `src/scenes/village/village.ts` calls `openGate(false)` when no character is saved and sets `ground.inert = true`; there is no Cancel or Escape.
- **Resolution:** The pick is a button that never opens on its own, leaves the town reachable, and closes with Cancel or Escape. Build step 1 changes the current code.
- **Resolved by:** evidence
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → One view, readable without a click; Build order; Done when
- **Changed in tech-notes:** —

## Minor edits

### F16: "iPhones don't support web vibration" reworded as "support varies; check first", and the button deferred.

- **Agent:** adversarial-validator
- **Raised in round:** R1
- **Changed in plan:** Deferred (YAGNI)

### F17: Rooftop ticker deferred, and the stage lights marked as decoration.

- **Agent:** evidence-based-investigator, user-experience-designer
- **Raised in round:** R1
- **Changed in plan:** AI News Digest; Haptic Device; Deferred (YAGNI)

### F18: Skills were in two places, and the forge tool rack was committed though it wasn't the Pick; skills now live on one signboard.

- **Agent:** junior-developer, adversarial-validator
- **Raised in round:** R1
- **Changed in plan:** Skills and languages; Places that aren't resume entries

### F19: `getFeaturedProjects` had no callers; `featured` now decides which projects get landmarks.

- **Agent:** evidence-based-investigator
- **Raised in round:** R1
- **Changed in plan:** How an entry finds its place

### F20: The languages sign now shows the proficiency levels.

- **Agent:** adversarial-validator
- **Raised in round:** R1
- **Changed in plan:** Skills and languages

### F21: "Four rooms" described only three; the degree banner is now named as the fourth part.

- **Agent:** junior-developer
- **Raised in round:** R1
- **Changed in plan:** Degree and teaching

### F22: Untested claims like "a visitor who never clicks still learns the resume" now get a 30-second skim test.

- **Agent:** junior-developer
- **Raised in round:** R1
- **Changed in plan:** Build order

### F28: Refuted: "CLAUDE.md still describes the fall at `/`". The working copy of CLAUDE.md was already updated on 2026-12-03; the reviewer read an older copy.

- **Agent:** adversarial-validator
- **Raised in round:** R2
- **Changed in plan:** none (refuted)

### F29: "Done when" claimed every published entry gets a label; narrowed to projects and experience.

- **Agent:** adversarial-validator
- **Raised in round:** R2
- **Changed in plan:** Done when

### F30: The pause-control rule replaced with animations that stop within five seconds (YAGNI).

- **Agent:** adversarial-validator, user-experience-designer
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → Accessibility; Haptic Device; Deferred (YAGNI)

### F31: A departures board of every entry deferred; the station shows only its two service entries (YAGNI).

- **Agent:** adversarial-validator
- **Raised in round:** R2
- **Changed in plan:** Missionary and army service; Deferred (YAGNI)

### F36: Place names not in the content ("Teaching and education", an unlabeled station) replaced by entry titles.

- **Agent:** user-experience-designer
- **Raised in round:** R2
- **Changed in plan:** Rules every place follows → Labels come from the content files; Degree and teaching; Missionary and army service

### F37: The add-content skill update now notes that experience entries take place-tags too.

- **Agent:** adversarial-validator
- **Raised in round:** R2
- **Changed in plan:** Docs to update when this is built
