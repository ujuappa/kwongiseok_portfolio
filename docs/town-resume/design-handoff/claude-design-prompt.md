# Tile town: handoff to Claude Design

This folder holds what Claude Design needs to polish the art of the tile-town mockup (`/mockups/tile-town/`).

## Files to attach

| File | What it shows |
| --- | --- |
| `tile-town-with-labels-1280x720.png` | The page as visitors see it, with the labels on top. The dark bar at the bottom center is the dev server's toolbar, not part of the design. |
| `tile-town-art-only-1280x720.png` | The art alone, with no labels: the thing to redraw. |
| `tile-town-phone-375.png` | The phone layout, where each place shows a crop of the same picture. |
| `tile-town-art.svg` | The current art as vector, on the 640×360 grid. Attach it if Claude Design accepts SVG. |

## Prompt

Copy everything below the line.

---

Please redraw the art for my portfolio's home page. I've attached the current mockup: one image with the labels on top, and one with the art alone. Keep the layout and polish the art.

**What the page is.** My portfolio opens on a small top-down town, and the town is my résumé. Every building stands for one résumé entry, and an HTML label next to it gives the title and a one-line description. Visitors should see the whole town in one screen and understand what each building is before reading anything. Clicking a label opens that entry's details.

**Style.** Keep the current look, done better:

- A top-down, three-quarter view on a 16px tile grid, like a classic 2D RPG town.
- Pixel art with a 1px dark outline (#3b2b2e) and flat colors with one shade each. Warm, cozy and readable.
- Make it original. Don't copy the look, buildings or layout of any existing game, Pokémon included.

**Size.** The canvas is 640×360 art pixels. It's shown at exactly 2×, as 1280×720 on screen. All coordinates below are in screen pixels (1280×720); halve them for art pixels.

**The layout is fixed.** The HTML labels sit at fixed spots, so:

- Keep every building in the same place, at about the same size.
- Don't put anything important under a label zone, because labels hide it.
- A building may grow into empty grass, but not into a label zone.

**Each building and what it should say.** The purpose matters more than the details. A visitor should guess the theme from the picture alone.

| Place | Résumé entry | Where the art is (x, y) | Label zone, keep clear | What it should show |
| --- | --- | --- | --- | --- |
| Newsroom | AI News Digest: a site that collects, ranks and summarizes the day's AI news on its own | 12–208, 100–208 | 16–248, 212–340 | A newspaper office: printing press or chimney smoke, bundles of fresh papers, a news board. "Automatic daily news" is the theme. |
| School | My degree, plus three teaching and tutoring jobs | 260–392, 116–296 | 404–764, 116–338 | A schoolhouse: bell cupola, many windows, a sense of both learning and teaching (a chalkboard by the door, for example). It's the tallest building. |
| Station | Military service (army vehicle driver) and a two-year volunteer mission | 768–1280, 120–324 | 952–1268, 112–242 | A train station: platform, departures board, rails, a train leaving the map. The theme is "journeys away from home". |
| Cinema | Haptic Device for the Hearing Impaired: turns a film's scenes and emotions into vibrations | 32–224, 392–484 | 16–256, 490–638 | A small movie theater with a marquee of bulbs. Add a hint of "feeling" the movie, like vibration marks on a seat or speaker. |
| Office | AI Solutions Intern, my most recent job | 288–480, 388–484 | 272–512, 490–552 | A modern office with lit windows and a briefcase sign. No logos or company names. |
| Clock tower | Imprint Success DNA: a scheduling platform that won third place at a hackathon | 840–944, 388–488 | 784–1024, 490–595 | A clock tower (scheduling) with a bronze third-place medal or ribbon. |
| Market | A chatbot that turns messy spreadsheets into business insights | 1048–1264, 400–484 | 1040–1268, 490–638 | Three market stalls read left to right: crumpled papers, then a machine, then neat insight cards. |
| Town square | My visitor's character stands here | 520–760, 388–636 | Keep 524–600, 392–496 empty (the character) and 520–760, 590–628 (a button) | A plaza with a fountain in the middle, benches and lamps. The town's heart. |

**The edge of town.** A dirt lane runs along the bottom (y 680–708) with six small icons, each about 52×52, at x 12, 216, 420, 664, 868 and 1072 (y 632–686). A small label sits to the right of each icon (148px wide, y 652–700), so keep that strip clear.

| Icon | Holds | What it should show |
| --- | --- | --- |
| Library | Books I've read | A small library with a book sign |
| Garden | Hobbies | A fenced plot with sprouts |
| Pixel house | Food, music and shows; it will open a small game later | A cozy little house with a warm window |
| Forge | Smaller projects | A stone forge with a glowing fire |
| Mailbox | Contact | A red mailbox |
| Empty lot | A future art studio | A marked-out lot with a blank sign |

**Other areas.**

- The main street runs across the whole map at y 344–384.
- The top band (y 8–112) sits under the town sign, so only trees are needed there.

**Please don't include:**

- Any text, letters or numbers in the art. Every word comes from the labels.
- Logos, school or company branding, or real people.
- Characters or creatures. The visitor's character is added separately.

**What I need back:**

1. The full town as one 640×360 PNG at 1× scale, with no labels and no blur or smoothing, so it scales up cleanly to 1280×720.
2. If you can, each building also as its own sprite with a transparent background, named after its place (newsroom, school, …).
3. Optional: ideas for small, short animations (chimney smoke, marquee bulbs, the fountain, the train). Draw each as separate frames for that element only. Any motion must stop within 5 seconds.
4. Optional: the characters visitors pick are painted, not pixel art, so they look out of place in this town. Suggest how to make one fit, for example a ground shadow or an outline.
