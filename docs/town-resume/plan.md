# Plan: The Town Is the Resume

Draft: 2026-12-03. Reviewed in two rounds; the owner's three decisions are recorded below.

The home page becomes one illustrated town where every resume entry is a place. A visitor reads the whole resume at a glance before clicking anything, and clicking a place goes to the full entry.

This replaces the earlier idea of a village whose buildings hold whole sections, such as every project in the forge. The featured projects and each part of the work history get their own landmark instead.

## Rules every place follows

The town is a map someone can read in 30 seconds. These rules make that true for a recruiter skimming on a laptop, a visitor on a phone, and someone using a keyboard or screen reader.

### One view, readable without a click

- **The town is visible and usable on first load.** No modal, pick, or closed door stands between the visitor and the resume.
- **The character pick is optional and never opens on its own.** A "Pick a character" button sits in the square, where the picked character will stand. Opening it leaves the town reachable, and Cancel or Escape closes it and returns focus to the button. On the phone street, the picked character stands beside the town sign.
- **Desktop fits one screen.** The whole town fits a 1280×720 page area, about what a common laptop shows, with label text at least 16px. (Changed from 1280×600 during build step 1; see Build progress.) Labels wrap at about 24 characters per line, up to four lines. Build step 1 measures the real labels against this.
- **Phones get a vertical street.** Below about 40rem wide, and whenever the labels can't stay at 16px, the town becomes one column of places, each with its label showing. Shrinking the whole map to 375px would make about 14 labels unreadable.

### One list of places, three layouts

The places are written once, as one ordered list in priority order. Every layout is that same list:

- **Desktop:** the list is positioned over the illustration. Ranks 1 and 2 sit in the center band, so keyboard focus moves outward from the middle instead of jumping around the screen.
- **Phones:** the same list stacked by CSS. Each row is a small crop of the place's art plus its label. Full details stay on `/map/`, so the street doesn't become a second plain index.
- **Screen readers:** the same list, read in order, with the illustration hidden.

### A sign above the town for the skimmer

A town sign sits above the map and needs no click:

- the name and the tagline;
- the degree line, formatted the same way `/map/` formats it (today "Expected Dec 2026"). The owner updates the entry when the degree is conferred; the town never compares against today's date;
- a contact link, which is the LinkedIn link in the profile until the mailbox has a dedicated address or form;
- a "Plain résumé" link to `/map/`.

The ranking of places:

1. The internship (solutions office)
2. The three featured projects (haptic cinema, clock tower, market booth)
3. The skills signboard, as real HTML text linking to the skills on `/map/`
4. The newsroom
5. The schoolhouse
6. The train station
7. The places that aren't resume entries (library, garden, pixel house, mailbox, empty lot, forge)

### Labels come from the content files

- **A place with one entry is labeled with that entry:** its title plus one line. For projects, that line is the `summary`. For experience, it's the role and organization.
- **A place with several entries is labeled with their titles,** one per line. No place gets a name that isn't in the content files.
- **Labels are real HTML text** on a solid plate with at least 4.5:1 contrast, never text baked into the art. They then survive zoom, translation, and screen readers.
- **Text painted into the art is decoration, not information.** A marquee or a banner can carry a short phrase, but anything a visitor needs to understand must also be in the label. This keeps the rule that all text lives in `src/content/`.

### Clicks and panels

- **One click target per entry, never per decoration.** Windows, rooms, and board lines inside a place are decorative. In a place with several entries, each title in the label is its own link, at least 24px tall.
- **The first version links to the plain index.** Each entry's link goes to that entry on `/map/`, so it works without JavaScript and the Back button works. `/map/` gains one anchor per entry, prefixed by collection so ids can't collide with each other or with section ids: `p-` for projects and `x-` for experience.
- **The panel comes later.** With JavaScript, a panel can open in place of the jump: focus moves into it, Escape closes it, focus returns to the link, and the URL updates. It reuses the plain index's markup rather than duplicating it.

### Accessibility

- **The illustration is hidden from screen readers.** Each link in the list of places has a visible focus ring and an accessible name equal to its label.
- **Motion is short and never carries meaning alone.** Every animation stops within five seconds or plays only on hover or focus, so no pause control is needed. Under reduced motion, every animated detail has a still version (for example, the cinema seat drawn with vibration lines).

## How an entry finds its place

Entries are placed with internal tags, the mechanism the newsroom already uses. A place-tag such as `cinema` or `school` is added to `INTERNAL_TAGS`, so visitors never see it in a tag list.

- **A project gets a landmark when it carries the `newsroom` tag, or is featured and has a place-tag.** At most three projects are featured, so there are at most four project landmarks. A featured project without a place-tag goes to the forge.
- **Every other published project goes to the forge.** A new project needs no new art: it appears as a sign in the forge.
- **Experience entries get place-tags too.** The schoolhouse holds the degree and the three teaching jobs, the station holds the service entries, and the office holds the internship.
- **Drafts never appear.** The town reads entries through `getPublished`, which drops drafts, the same as every other page.

Tags in use and where they live:

```
INTERNAL_TAGS (src/lib/content.ts): newsroom, cinema, clocktower, market, office, school, station
```

## Ideas for each place

Each entry has two or three ideas. **Pick** marks the recommended first version. Ideas marked *(deferred)* are listed under Deferred (YAGNI) with what would bring them back.

### AI News Digest: the newsroom

Label: "AI News Digest" and its summary.

1. **Pick: a newspaper in the window.** The front page shows the digest's name and its summary as the headline, with the bullets as smaller stories. "Read the paper" links to the live site.
2. **The pipeline as floors of the building.** News moves upward through a cutaway: a mail chute of RSS feeds, a desk that throws out duplicate stories, an editor ranking stories with Gemini, and a printing press. Each floor matches one bullet in the entry.
3. **Live headlines from the digest's feed** *(deferred)*.

### Haptic Device for the Hearing Impaired: the haptic cinema

The haptic cinema is its own village building. The pixel house keeps its theater room for the shows you like.

Label: "Haptic Device for the Hearing Impaired" and its summary, which says it turns a video's scenes and emotional tone into haptic patterns.

1. **Pick: a marquee and a glowing seat.** The marquee reads "Now showing: feel the movie". One seat in the open doorway pulses briefly on load and on hover or focus, and shows vibration lines under reduced motion.
2. **Stage lights that change color, once per five seconds of film**, matching how often the device sampled the film's emotion. The colors are decoration; the content has no list of emotions.
3. **A "Feel it" vibration button** *(deferred)*.

### Imprint Success DNA: the town hall clock tower

Label: "Imprint Success DNA" and "A personalized scheduling platform · third place, BYU–Idaho Hackathon".

1. **Pick: a clock tower with a calendar face and a third-place ribbon.** The calendar makes "scheduling" readable, where a plain clock would only say "time".
2. **Four builders and one blueprint.** A drawn, generic blueprint pinned outside shows the entry's point about keeping a four-person team on one shared plan. It's not the team's real diagram.
3. **A calendar board** beside the town hall door. It's simpler, but less distinctive.

### RAG business chatbot: the market's information booth

Label: "AI Chatbot Service for Business Analytics" and its summary.

1. **Pick: messy ledgers in, neat answers out.** A stall where crumpled spreadsheets go into a sorting machine and come out as tidy answer cards. It shows the entry's before and after: from irrelevant output to contextually relevant business insights.
2. **A clerk cutting spreadsheets into pieces.** A playful picture of chunking, the step that splits the Excel sheets into small pieces before searching them.
3. **"Ask the host", a working chatbot** *(deferred)*.

### AI Solutions Intern: the solutions office

Label: "AI Solutions Intern, Boncom".

The windows illustrate only what the published experience entry says, in generic drawings. The two internship projects are drafts and stay out until they're published. Before any art ships, check it against the privacy rules: no company code, data, documents, logos, or screenshots.

1. **Pick: three lit windows.** A meeting table (leading projects from client conversations to delivery), a desk with a laptop and a phone (the talent sign-up apps on web and iOS), and a shelf of office equipment (the internal tools). When a draft project publishes, its panel joins the office's list.
2. **A van leaving the office, stamped "delivered"**, for taking projects all the way to delivery.
3. **The office as a workshop** with tools in rows, for the mix of project management, UI/UX design, and development.

### Degree and teaching: the schoolhouse

Label: the titles of its four entries, each linking to its entry on `/map/`.

The degree and the three teaching jobs share one building because they tell one story: learning, then teaching others.

1. **Pick: a schoolhouse with one part for each of its four entries.** For the degree, a graduation banner hangs over the door, with the year from the degree entry's date. The three teaching rooms show a chalkboard of algorithms (teaching assistant in Korea), a laptop mid-debug (online tutor, 60-minute sessions), and a study room with planners (study skills coach).
2. **A tally board in the schoolyard:** "100+ students mentored, 3 coaches trained". It puts the numbers where a skimming visitor sees them.
3. **Class names on the chalkboard:** Machine Learning, Object-Oriented Programming, and Data Structures, the related classes from the degree entry.

### Missionary and army service: the train station and the gate

Label: the titles of its two service entries.

1. **Pick: a small station with a departures board** listing the two service entries as "years · role · place", built from each entry's dates, title, and `location`. A full timeline of every entry is deferred.
2. **A cleared stretch of railroad track** with a sign for the 50+ community service events in Melbourne, including the track clearing the entry mentions.
3. **A guard post at the village gate.** The army entry covers base security, vehicle maintenance, and combat training as a certified vehicle driver, so the gate becomes a guard post with a vehicle beside it.

### Skills and languages: the signboard

1. **Pick: one text signboard beside the square.** It lists the skill groups from the profile and the four languages with their levels: Korean and English (fluent), Spanish and Japanese (conversational). Recruiters search for words like "C++", so the skills stay as text.
2. **A welcome line in four languages** across the top of the signboard: Korean, English, Spanish, and Japanese.
3. **A tool rack in the forge**, one tool per skill. Tools can't say "C++" on their own, so this only works next to the signboard.

## Places that aren't resume entries

The library (books), garden (hobbies), pixel house (food, music, shows, notes), mailbox (contact), and empty lot (future art studio) stay as docs/PLAN.md describes them. They sit around the edge of the town, last in the ranking.

The forge changes role. It holds every published project that isn't featured, as signs. The newsroom keeps the stock dashboard from docs/PLAN.md for later; it isn't a resume entry yet.

## Build order

Each step ends with a site that works.

1. **Labeled placeholder town.** Placeholder shapes for every place, the town sign, labels from the content files, the place-tags, the one list of places, and the phone street. Each entry links to its anchor on `/map/`. The character pick becomes the optional button: today the gate opens on its own for new visitors and can't be closed without picking, so this step changes that. Measure the real labels against the desktop fit.
2. **Skim test.** Show the placeholder town to two or three people for 30 seconds, then ask what they learned without clicking. Fix the labels that failed.
3. **Art.** Draw or source each landmark in the village style, which is still an open decision in docs/PLAN.md. Run the privacy check on the office art.
4. **Panel.** Add the panel on top of the links.

## Done when

- Every published project and experience entry has a visible label and is reachable with one click, without JavaScript, and on `/map/`. Books, hobbies, tastes, and notes keep their own buildings.
- The town fits a 1280×720 page area on desktop, and phones show the vertical street.
- Reduced-motion visitors see still versions of every animated detail, and no animation runs longer than five seconds.
- The town works without picking a character.
- Lighthouse performance and accessibility checks pass, as docs/PLAN.md requires after each phase.

## Docs to update when this is built

- **docs/PLAN.md:** the village table (forge role, new places), the "six destinations" count in the village phase, and the Signpost open decision (answered by the town sign). The three decisions above are already recorded there.
- **CLAUDE.md:** the village section and the internal tags list.
- **The add-content skill:** the new place-tags, that experience entries now take place-tags too, and where each kind of entry shows.

## Decisions made

The owner answered the round-1 questions on 2026-12-03 and accepted all three recommendations.

1. **The character pick is optional.** The town shows at once, and the gate invites a pick. This reverses the earlier "required" decision in docs/PLAN.md.
2. **The haptic cinema is its own village building**, separate from the pixel house's theater room.
3. **Phones get the vertical street** below about 40rem wide.

## Deferred (YAGNI)

These ideas have no stated need behind them yet. Each one lists what would bring it back.

- **Live headlines from the digest's RSS feed.** The feed URL isn't in the content, the digest's daily runs are paused, and the site rebuilds only on a push, so "today's" headlines would be stale. A failed fetch could also break the build. Reopen when the daily runs resume, the feed URL is known, and the site rebuilds on a schedule, with a fallback to the static newspaper.
- **A "presses paused" sign.** Nothing in the content records that the runs are paused (only a comment does). Reopen with the live headlines.
- **"Ask the host" chatbot.** It needs a server-side function for the API key and a spending cap, and the site is static on GitHub Pages. Reopen when hosting moves to a platform with functions and you decide you want it.
- **"Feel it" vibration button.** Support for web vibration varies by browser, so the button would need to check for it first. Reopen if the haptic panel needs an interactive demo.
- **Rooftop news ticker.** Constant motion with no stated need. Reopen if the skim test shows the newsroom gets missed.
- **A departures board of every entry.** It would add text for entries other places already hold. Reopen if the skim test shows visitors miss the timeline of your life.
- **A pause control for long animations.** Every animation stops within five seconds instead. Reopen if a long animation is ever needed.

## Build progress

Steps 1–3 were built on 2026-12-03. The owner asked for the recommended option wherever a choice came up; these are the choices made and what changed from the plan above.

- **Step 1, labeled town: done.** The places are one list in rank order, laid out as a map on wide screens and a street on phones. Each entry links to its own anchor on `/map/`. The character pick is an optional button in the square.
- **Step 2, skim test: done as a stand-in.** No real people were available, so a reviewer who had never seen the site judged two screenshots as a 30-second recruiter skim. It understood who you are, your internship, and your graduation date. It found these problems, and each was fixed:
  - Experience entries had no organization or dates, so each one now shows "organization · years".
  - Nothing looked clickable, so every title now ends in an arrow.
  - Six "coming soon" buildings made the town look unfinished, so empty places now fold into one "Still being built" line.
  - "Pick a character" gave no hint, so it now reads "Pick a character for your visit".
- **Step 3, art: first pass done.** The village style is original flat drawings in SVG, drawn in code, because the Kenney packs have no marquee, calendar clock tower, or departures board, and using them would mean downloading files. Each landmark has a banner across the top of its card.

Two changes to the plan came out of the build:

- **The skills signboard moved into the town sign.** Adding organizations and dates made the map taller, and the sign had room. Skills are now read first instead of third, and still link to the full list.
- **The desktop target is a 1280×720 page area, not 1280×600.** With dates and organizations on every entry, the town needs 692px at 16px. At 1280×600 the page now needs a short scroll.

Still open:

- A skim test with two or three real people.
- The art banners are small (40px tall) so the town fits one screen. Bigger art needs either less text per card or a taller target.
- Step 4, the panel.

## Review History

- **Review mode:** team.
- **Rounds completed:** 2, the cap for a medium plan. See [artifacts/review-iteration-history.md](artifacts/review-iteration-history.md).
- **Team composition:**
  - junior-developer (round 1): plain-terms reframe, hidden prerequisites, and conflicts with the project rules.
  - adversarial-validator (rounds 1 and 2): attacked the facts, the feed idea, the placement rule, and the privacy assumptions.
  - evidence-based-investigator (round 1): checked the plan's claims against the content files and code.
  - user-experience-designer (rounds 1 and 2): whether a skimmer, a phone user, and a keyboard user can read the town.
- **Findings raised:** 37 (24 major, 13 minor). See [artifacts/review-findings.md](artifacts/review-findings.md). 33 were resolved by evidence, 3 by the owner's decisions (F1, F2, F15), and 1 was refuted (F28).
- **YAGNI candidates:** 7, all deferred to the Deferred (YAGNI) section: the live feed, the pause sign, the chatbot, the vibration button, the ticker, the full departures board, and the pause control.
- **Assumptions challenged:** that a required pick and a "one view" can coexist, that the feed is live, that each Pick reads at a glance, that the office art avoids draft content, that 14 labels fit one desktop screen, and that the newsroom fits the landmark rule.
- **Consolidations made:** skills live in one place, the panel reuses the plain index, and the map, the phone street, and the screen-reader list are one list of places.
- **Ambiguities resolved:** placement by internal tags, one click target per entry, prefixed anchors on `/map/`, links before the panel, a rule for new projects, the degree wording, and the contact link.
- **Open items remaining:** none that block build step 1. The round cap stopped the review while round 2 still had major findings, so the skim test in build step 2 is the next check.
