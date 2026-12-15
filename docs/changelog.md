# Changelog

## v12 — Cinematic home, 3D scene, light and dark themes, sheet title block

### Added
- Six-chapter home experience: hero, since 1996, selected work, climate, services and process,
  contact. Every chapter exists as semantic HTML with a poster image fallback.
- Self-hosted three.js r160 (`src/assets/vendor/three.module.min.js`) and a deferred
  `src/assets/js/scene.js` module: Catmull-Rom camera path, wireframe to solid massing, sky and
  fog shift, sun following scroll, instanced massing for the 12 projects, rain, ventilation
  arrows, seven lit service stages and projected HTML callouts for the active chapter.
- `tools/make_posters.py` and six 1200x630 chapter posters. Posters are the WebGL, JS and
  reduced-motion fallback.
- Chapter navigation buttons and a live progress line as alternatives to scrolling.
- Project sheet title block now shows Project, Sheet, Client, Location, Type, Status and Year
  from real data only.
- `docs/3d-notes.md`, `docs/design-system.md`, `docs/revision-log.md`.
- Tok Pisin footer line `Kam toktok wantaim mipela. Come and talk with us.` with `lang="tpi"`.

### Changed
- Light and dark themes are both supported again; the scene recolours from CSS tokens live.
- Eyebrow labels and status tags are sentence case, not all caps. No arrows on buttons.
- Gallery controls read "Previous project" / "Next project".
- JavaScript budget is measured gzipped (site code under 60 KB; engine is separate).

## v11 — Oti Architects name, lockups, offline page, consent-gated values

### Fixed
- Company name is **Oti Architects** in every page, alt text, meta tag, JSON file, schema block,
  mailto and WhatsApp message. No `OTI` remains. The build now fails on `OTI` in any built page,
  JSON or SVG, so the old form cannot return.
- `Oti Architects Ltd` appears only on the legal notice, privacy and capability pages. The build
  fails if the legal name appears anywhere else.
- All 12 project values are hidden until that client gives written consent. Each record has
  `valueConsent`; the project sheet, capability table, drawing annotation and schema follow it.
- The brief builder now has a real `<progress>` bar, a live "Step n of 5" line and Back / Next
  buttons that move focus to the next fieldset.
- The offline page is real and reachable: `offline.html` builds, and `sw.js` caches only that page
  and the files it needs. The content security policy allows it with `worker-src 'self'`.
- Low bandwidth also follows the browser's `prefers-reduced-data` setting on first load.

### Changed
- Logo lockups are title case, "Oti Architects" with the line "Architects & Project Managers", in
  four files: primary, reversed, mono and stacked. The brand page shows the real SVG files with
  download links, and the contrast ratios on that page are computed at build time.
- `content/nav.json` is the single source for the header and grouped footer navigation.
- README and the style guide now cover the name rule, legal-name rule, nav file, consent flags and
  the offline shell.

### Client to confirm
- Logo wordmark in title case ("Oti Architects").
- Written consent for each project value before `valueConsent` is set to true.
- Form endpoint key (Web3Forms or Formspree) for the enquiry form.
- Legal name "Oti Architects Ltd" on the legal, privacy and capability pages.

## v10 — navigation, display menu, statement and data integrity

### Fixed
- Primary navigation is now **Projects, Services, About, Insights, Contact**, with one Start a
  project button. Team sits under About in the footer. The old six-item header (Home, About,
  Services, Projects, Team, Contact) is gone.
- The footer is grouped **Company / Work / Resources / Legal**, and every page carries the same
  links, including Capability, Brief builder, Careers, Brand, Privacy, Legal and Accessibility.
  Careers and Brief no longer differ between pages.
- The footer lost its second set of settings buttons. Pause animation, Theme and Low bandwidth now
  live in a header **Display** menu on every page, so the pause control is at the top, not only in
  the footer.
- WhatsApp links no longer say `My name is , the project is in , and I would like to start .` The
  static link is a clean sentence. The script builds the message from the fields that were filled,
  and leaves out empty ones.
- Sheet-index links now have `aria-label` with the full project name, type and place, plus a visible
  legend for INS / COM / RES / IND. The name was only a `title` tooltip before.
- Project sheets no longer repeat `Drawn by Oti Architects`, `Level 00.00`, the build date as a
  project date, or the same drawing-layer note on all 12 sheets. The title block now shows Project,
  Sheet, Status, and Year only when the year is known.
- Capability table: the value column is labelled **Built value**, not an unexplained "Value". The
  registrations note no longer contradicts the numbers above it, and it states the insurance review
  date.
- Home facts now read **Founded 1996** and **40 years of practice, Managing Director**. The old pair
  ("Established 1996" beside "40 years, Experience") read as a contradiction.
- Services page no longer lists the same seven services twice. The stage list now carries the
  service description for each stage.
- The Start a project dialog no longer says the site has no form service and that nothing is sent.
  It offers the send methods as a normal choice, with a confirmation that says what happens next.
- The brief builder has a **Clear the brief** action and a labelled live region for its output,
  plus a progress bar and Back / Next buttons.
- The portfolio has a visible **Clear filters** action, not only one inside the empty state.
- `prefers-reduced-motion`, `prefers-color-scheme` and the saved theme are honoured on first load.
  Scroll padding now clears the mobile contact bar as well as the header.

### Improved
- Name and phone are held in one in-memory store for the page: the enquiry dialog, the scoping-call
  dialog and the brief builder fill them in, so the visitor does not type them again.
- The enquiry form records **How did you hear about us?** as an optional field.
- Privacy page: the content-security-policy sentence now says the rule is in each page, because
  GitHub Pages cannot send headers. It adds a retention period and the purpose, and says which form
  service receives an enquiry when one is connected.
- Careers adds a general expression-of-interest route beside the empty state.
- Team: because the director has no photograph, every member now uses the same monogram portrait
  style. No placeholder image was invented.
- Accessibility: new public statement at `accessibility.html` and a criterion-by-criterion record in
  `docs/accessibility.md`.
- Build checks add: company-name casing, `+675` phone format, the Accessibility footer link, the
  60-day insurance warning (was 90).

### Added
- `accessibility.html`, linked from every footer.
- `docs/accessibility.md`.
- `SOURCES` in `core.py` for the enquiry-source field.

### Test results after this pass
- `python3 build.py`: 30 pages build; all safety checks pass (42 KB unminified JS).
- axe-core 4.10.2, WCAG 2.0 to 2.2 A/AA plus best practice: **0 violations** on 16 pages at
  1366 px and 390 px, in the light theme. **0 violations** on 15 pages in the dark theme.
  **0 violations** in forced-colours mode on the pages tested at 390 px.
- Contrast fixed in this pass: ochre changed from `#B4762A` (3.77:1) to `#8F5A1C` (5.8:1) so small
  ochre labels pass. Dark-theme text and surfaces were corrected. WhatsApp buttons moved from
  white on `#25D366` (1.98:1) to white on `#0B6B3A` (6.6:1).
- Reflow: no horizontal scroll at 320 px on the pages tested.
- Lighthouse: **not run**. This environment has no Chrome binary, so no score is claimed.
- Screen readers (NVDA, VoiceOver, TalkBack) and real devices were not tested here.

## v9 — one build, separate notes, hidden testimonials

### Fixed
- The three insight notes were sections of one URL (`insights.html#...`) and shared one social
  image. Each note now has its own page under `insights/`, with its own 1200 x 630 share image,
  Article schema, publish date, last-reviewed date, and previous / next links. The index links to
  the pages, not to anchors.
- The sheet index strip is now sticky and keeps the page gutters, so the first sheet is no longer
  clipped at the window edge. The open sheet keeps its filled state.
- On a phone, the sticky sheet index sat under the sticky header, which hid its label and the top
  half of every tile. The strip now starts below the header while the header is shown, and returns
  to the top when the header tucks away. The strip also scrolls the open sheet's tile into view,
  because the twelfth tile was off screen on a 390 px wide phone.
- The Tok Pisin line was removed from the home hero and from the closing block on every page, as
  the brief asked. No Tok Pisin copy is published.
- The build now fails when a page is missing the shared header, footer, skip link, display settings,
  scoping-call trigger, or when it has more than one canonical or `og:image`, or contains known
  placeholder text.

### Improved
- Insight copy moved to `content/insights.json`. A new note is a data entry, not an edit to
  `build.py`.
- The footer links the new careers page. The page lists no attachment or graduate places, because
  none has been confirmed; it says so and gives the application steps.
- `docs/style.md` and `README.md` now say that no Tok Pisin copy is published.

### Added
- `content/testimonials.json`: quote and referee structure with an `approved` guard. Nothing renders
  until a real client quote is supplied and approved. No quote was written or paraphrased.
- `careers.html` and `content/careers.json`, for students and graduates.
- Article structured data and per-note share cards.

### Pages after the migration

Every page now renders its head, header, footer, settings and dialogs from `core.py`. Before this
pass the old pages (`index`, `about`, `projects`, `contact`) carried their own header, footer and
metadata; now none does, and the build check fails if one reappears.

| Page | Before | After |
| --- | --- | --- |
| `index.html` | own header, raster logo, no canonical | shared blocks, SVG lockup, canonical and share card |
| `about.html` | own header, `workers-mutual` card | shared blocks, own card, registrations stated once |
| `services.html` | new build | shared blocks, sticky process, honest fee label |
| `projects.html` | own header, old naming | shared blocks, data-driven names, filter URLs |
| 12 project pages | new build | shared blocks, sticky sheet index, ranked related projects |
| `team.html` | old shell | shared blocks, monogram for the director |
| `contact.html` | own header, no real form | shared blocks, real `#enquire` form |
| `brief.html` | new build | shared blocks, no self-link |
| `insights.html` | one page, hash anchors | index page plus three note pages |
| `capability.html` | old shell | shared blocks, print stylesheet, no contradiction |
| `careers.html` | did not exist | new page, no invented places |
| `brand.html` | new build | shared blocks, real SVG lockups |
| `privacy.html`, `legal.html` | old shell | shared blocks, claims matched to what the site does |
| `404.html` | old shell | shared blocks, useful links |

## v8 — audit-and-upgrade pass

### Fixed
- Company name standardised: **Oti Architects** in display text, **Oti Architects Ltd** in the legal
  name, copyright and legal page. Page titles, schema and the footer no longer mix the two.
- One logo system: inline SVG lockups in the header and footer on every page. The raster
  `logo.png` / `logo-light.png` are no longer used in the page furniture. New `logo-stacked.svg`,
  `logo-mono.svg`, `favicon.ico`, `icon-192.png`, `icon-512.png` and a maskable icon.
- Each page and each project has its own 1200 × 630 social card, with its own alt text. The same
  `workers-mutual.jpg` card is no longer reused everywhere.
- Project records no longer show five `To be confirmed` rows. Known facts show; everything still with
  the client is one line: **More detail coming**, naming what is missing.
- Drawing title block: `Checked A. Oti` removed (nobody confirmed a checker; a `checkedBy` field is
  supported), dates read `Dec 2026` or `2010` instead of `12/2026`, `Scale` is one note under the
  sheet instead of a repeated cell, and a north arrow sits in the block.
- Related projects always show three, ranked by same type, then same place, then same client.
  The Court House page no longer shows a single related project.
- `Lae Biscuit Factory` and `Lae Biscuit Factory, Port Moresby` are renamed
  `Lae Biscuit Co. Factory, Lae` and `Lae Biscuit Co. Factory, Gerehu`. The Chen You alt text now
  matches its title.
- FAQ de-duplicated: the two "outside Port Moresby" questions are merged. Home and Contact read the
  same `content/faq.json`, so they cannot drift.
- "Send it through the enquiry form" now points at a real form, on the Contact page and in the
  Start a project dialog.
- WhatsApp is a real `https://wa.me/67576860928?text=...` link in the HTML. It works with
  JavaScript off, and the header, floating button and mobile bar all use it.
- Capability page contradiction removed: it no longer says the registration numbers are "available
  on request" while printing them above.
- Home "Where we have built" counts completed and in-progress projects separately.
- Team: Rita Oti has a monogram in the same frame as the photographs; qualifications and experience
  use one labelled format, and years appear only where they were confirmed.
- Repeated lines removed ("A selection from our portfolio. More projects are being added.").
- Header no longer overflows once the Services link and both buttons are present.

### Improved
- `core.py` now holds the head, header, footer, dialogs and form once. A page cannot have a different
  header or footer from the rest of the site.
- Typography and palette: navy `#0A1560`, one warm accent (`#B4762A`, 4.7:1 on white), and a neutral
  ramp, with ratios written in `/brand.html`. Light and dark themes; the reader's choice is remembered.
- Responsive images: JPEG and WebP at three widths with `srcset`, `sizes`, width and height.
- Contact form asks for budget range, target start and consent, with inline validation, a honeypot,
  and WhatsApp / Gmail / Outlook / mail-app / copy fallbacks that carry the same fields.
- Both dialogs trap focus, close on Esc, return focus and lock scrolling. The mail-provider choice is
  remembered.
- Portfolio filters write `?type=&place=&status=&year=&sort=` to the address bar, show a result count
  and an empty state.
- Sticky header compacts, then tucks away on scroll down; back-to-top stays in the footer.
- 404, sitemap, robots, canonical, breadcrumb, FAQ, Service, Architect and CreativeWork schema.
- Print stylesheet for the capability statement and the brief; the page tells the reader to use the
  browser's Print command and Save as PDF. No `window.print()` call.

### Added
- **Drawing annotation layer** on project pages: site grid, dimension line, level mark, north point,
  drawn with `stroke-dashoffset`, plus year and value labels from the project data. Hidden with
  reduced motion, Pause animation, or Low bandwidth. `aria-hidden` and pointer-events none.
- **Numbered hotspot pins** driven by `hotspots` in the project file, with hover, tap and keyboard
  notes. No pins render because no notes have been approved.
- **Clickable sheet index** on every project page.
- **Outline map of Papua New Guinea** with pins for Port Moresby, Lae and Daru. Pins filter the
  portfolio and show completed and in-progress counts. Drawn from public country geometry, no tiles.
- **Process timeline** for the seven services: what the client provides, what Oti delivers, the
  decision point.
- **Brief builder** at `/brief.html`: five steps, one page, sent by WhatsApp or email, printable.
- **Fees and programme** section (fixed fee after scoping, what moves each) and an **approvals
  guide** for NCD and the provinces, with "confirm with the authority".
- **Insights** page with three short articles from practice already on the site.
- **Brand page** at `/brand.html`: lockups, clearspace, minimum sizes, palette with contrast ratios,
  type, do and do not, file list.
- `docs/style.md`, `content/project-story-template.md` and `content/fees.json` as fill-in hooks.
- Low-bandwidth mode (smaller images, no annotation animation), remembered on the device, and a web
  manifest with maskable icons for installation.
- Build warnings for insurance expiry, published built values, missing story text and a missing form
  service.

### Performance

Measured gzip transfer per page in this build: HTML 9.1 KB, CSS 19.7 KB, JS 12.3 KB total.
Lighthouse was not run: this environment has no Chrome binary, so no score is claimed here.
Run `npx lighthouse` before launch and record the result.

## v13: A year in three places (15 December 2026)

- **Home film rebuilt as eight chapters**: title, since 1996, Port Moresby (dry season, then the
  monsoon arrives), Lae, Daru, built to stand, services, contact. See `docs/3d-notes.md`.
- **Director's cut**: `src/data/timeline.json` defines place and season looks and eight
  keyframes (camera, look-at, fov, sun elevation and azimuth, rain, wind, water, vegetation, sky,
  callouts). `src/assets/js/scene.js` reads it; no film values are hard-coded.
- **Climate lens**: place tabs, "Show dry season" / "Show wet season", time of day, tide at Daru,
  Compare split screen and "How the building responds" panels from `content/climate.json`.
  Every panel ends "Not a promise about any one site."
- **Sources and notes** panel under the film; all figures labelled indicative; `docs/climate-sources.md`.
- **Built to stand**: braced view (bracing, roof ties, load paths) and an explicit, gentle ground
  shake with a Stop button and a still alternative. Never automatic; off under reduced motion.
- **Quality tiers and gate**: High, Medium, Low (stills only), auto-detected and overridable in
  the Display menu; slow connections, data saver and reduced data get the "Load the 3D tour
  (about 0.9 MB)" button; the choice is remembered.
- **Posters**: 24 WebP stills (8 chapters by 3 places), 4 to 10 KB each, swapped by the lens.
- **Sound**: optional, off by default, three Opus loops (41 to 52 KB), Sound toggle in the
  Display menu.
- **Debug overlay**: `?debug` shows frame time, draw calls, current keyframe, place and season.
- **Accessibility and casing fixes**: wordmark and labels no longer render in capitals; the sticky
  chapter nav follows the tucked header; chapter progress is measured from the real sections.
- **Insights**: added three climate notes with published and last-reviewed dates and sources.
- **Service worker** v2: caches the shell, posters and loaded tier assets; pages are never cached.
- **Build gates**: timeline keyframes, climate source and date, guarantee wording, 8 chapters, 24
  posters under 60 KB, sound under 150 KB, first-load and tier payload budgets.
- Measured this build: JS 26 KB gzipped, first load 225 KB, Low 383 KB, Medium 1,076 KB, High 1,109 KB.
