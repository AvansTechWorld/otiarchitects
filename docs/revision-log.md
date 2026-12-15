# Revision log

Crawl date for the live site: 15 December 2026 (`https://avanstechworld.github.io/otiarchitects/`).
The live site was half-migrated: old pages (home, about, projects, contact, team, capability) and
new pages disagreed. Items marked **Needs client** are flagged, not silently changed.

| # | Defect (before) | Status | After (evidence) | Test that proves it |
| --- | --- | --- | --- | --- |
| 1 | Mixed `OTI` / `Oti` casing in titles, nav, copy and mailto text (live home title `OTI Architects \| …`, `Hello OTI Architects` in mailto) | **Fixed** | `Oti Architects` everywhere; legal name only on legal, privacy, capability | Build fails on `\bOTI\b` in every page and `.svg/.json/.webmanifest`; `python3 build.py` passes |
| 2 | Old and new pages disagree on header, footer, nav and meta (live nav has Team, Services links to `index.html`) | **Fixed** | One header, one footer, one nav from `content/nav.json`; primary nav Projects, Services, About, Insights, Contact | Shared-block markers and nav single source checked by build |
| 3 | `contact.html#enquire` anchor missing on old contact page | **Fixed** | `#enquire` section exists on `contact.html`; every `#enquire` link resolves | Build checks every internal link and anchor; passes |
| 4 | WhatsApp `href="#"` on old pages | **Fixed** | Every WhatsApp link is `https://wa.me/67576860928?...`; no `href="#"` | Link check and blocked-pattern review; passes |
| 5 | Mailto-only "Start a project" (live home) | **Fixed** | "Start a project" opens the shared enquiry dialog or the contact form; mailto, WhatsApp, Gmail, Outlook, app and copy are fallbacks | Source review of header, dialogs and form; keyboard dialog test |
| 6 | Enquiry dialog said nothing is sent | **Fixed** | Form posts to a form endpoint when a key is set; with no key it says plainly that it prepares a message you send. Privacy page names the endpoint | `content/site.json` gate; build warning when no key |
| 7 | WhatsApp text had blank gaps | **Fixed** | `enqText()` adds only fields with values | Source review of `app.js` `enqText`; no empty labels in generated message |
| 8 | Self-linking CTAs | **Fixed** | CTAs point to `contact.html#enquire` or open the dialog; no self-links on home | Link check; source review |
| 9 | Duplicate FAQ questions; home and contact FAQs diverged | **Fixed** | One `content/faq.json`, one `faq_section()` component used on home and contact | Source review; build passes |
| 10 | Project names disagree between cards and pages (Paga Hill / Issac Lupari, Korobosea / Sao Gabi, "Retail and Warehouse Development" / Chen You, "Lae Biscuit Factory" duplicates) | **Fixed** | One `content/projects.json` feeds cards, pages, index, map and capability; both Lae Biscuit sites named by place and year | Single data source; page titles match cards in build output |
| 11 | Project sheets show "In progress" as both status and year, repeated build date, identical boilerplate, "To be confirmed" rows | **Fixed** | Title block holds Project, Sheet, Client, Location, Type, Status, Year; year shown only when completed; unknown optional fields hidden behind one "More detail coming" note | Build fails on placeholders; project page inspection |
| 12 | Repeated home copy; "Established 1996" against "40 years" contradiction | **Fixed** | Home is six chapters; "Founded 1996" is the firm, "40 years of practice" is labelled Managing Director; counts computed from `projects.json` | Build output on `index.html`; no repeated sections |
| 13 | Capability page had an unlabelled value column and printed registration numbers while saying "available on request" | **Fixed** | Value column dropped without consent; registrations and value consent wording are consistent | Build checks hidden values; capability page inspection |
| 14 | Every page carried duplicate dialogs and header buttons | **Fixed** | One dialog pair and one header CTA set from `core.py` | Shared blocks from one source; build passes |
| 15 | Insight notes shared one URL | **Fixed** | Three notes at `insights/<slug>.html`, each with own title, description, Article schema and share image | Build output; link check |
| 16 | `og:image` workers-mutual.jpg on every old page | **Fixed** | Per-page 1200x630 share card with alt and twitter:image; build fails if missing | Build check: exactly one `og:image` per page |
| 17 | Raster `logo.png` and `logo-light.png` in use | **Fixed** | SVG lockups used in pages and footer; PNGs kept only as downloadable brand files and icons. `logo.png` verified hash `7172…` size 24383 | Build asset checks; hash check |
| 18 | Sheet-index chips relied on title tooltips | **Fixed** | Sheet tiles have visible spaced reference text and `aria-label` prefix | Source review of `sheet_strip` |
| 19 | Pause animation only in the footer | **Fixed** | Display menu in header on every page holds Theme, Low bandwidth, Pause animation | Build check that `themeBtn` exists on every page |
| 20 | Privacy claims that cannot be proven (meta-tag-only CSP, automatic checks, metadata stripping) | **Fixed** | Privacy text says the CSP is enforced by the page, describes the build checks and EXIF rejection accurately; no claim of response headers on GitHub Pages | Source review of privacy text; build EXIF check |
| 21 | No accessibility statement | **Fixed** | `accessibility.html` built on every site with known gaps listed | Page present in build output |
| 22 | No street address | **Needs client** | Postal address shown (`P.O. Box 4536, Boroko, NCD`); no street address invented | Flagged in `docs/client-to-confirm.md` |
| 23 | Hosting under a developer account with a Gmail address | **Needs client** | Site works on GitHub Pages; recommend custom domain, domain email and Oti Architects organisation | README "Move to a custom domain" |
| 24 | Name spellings: `Issac`, `Koroboro` against `Korobosea`, `Judge's` | **Needs client** | Source spellings kept unchanged and flagged | `docs/client-to-confirm.md` items 4 and 8 |
| 25 | Two Lae Biscuit factory values (PGK 65.0m and 3.0m) | **Needs client** | Values hidden until written consent (`valueConsent: false`); both projects distinguished by place and year | Build prints value consent warning; no values on public pages |
| 26 | Public registration numbers and insurance dates | **Needs client** | Shown as supplied (C17-007, architect No. 044, current to February 2027); confirm as current | Flagged; build warns 60 days before expiry |
| 27 | Brief builder and scoping call were separate flows | **Fixed** | Contact name and phone are stored once per session and prefilled in both; both are reachable from the Display/CTA set | Source review of `otiMemFill` and form bind |
| 28 | Meta-tag-only CSP with inline handlers and inline styles | **Fixed** | No inline scripts, styles or event handlers on any page; CSP meta plus `_headers`/`.htaccess` where supported; `worker-src 'self'` | Build fails on inline style, inline script and inline handler |
| 29 | No 3D signature on home | **Fixed** | One three.js r160 scene, six scroll chapters, wireframe to solid massing, sky shift, 12 instanced massing models, climate rain, seven lit service stages, projected callouts, poster fallback | `python3 build.py` checks r160 vendor, 6 chapters, posters and scene module; syntax check passes |
| 30 | Dark theme missing after a light-only change | **Fixed** | Light and dark themes follow the system until the reader chooses; three.js recolours from CSS tokens live | Source review; theme tokens verified in build CSS |
| 31 | Logo wordmark used capitals in the artwork | **Needs client** | Wordmark reads `Oti Architects` in the live lockups; keep capitals only if the client confirms a deliberate logotype | Flagged in `docs/client-to-confirm.md` |
| 32 | No real drawings or models for 3D chapters | **Needs client** | Generic massing labelled "Illustrative model"; model is not presented as any project's design | Flagged in `docs/client-to-confirm.md` |

| 33 | Home had six chapters; Lae, Daru and "Built to stand" had no chapter of their own and Port Moresby projects were lumped into "Selected work" | **Fixed** | Eight chapters: `ch-hero`, `ch-since`, `ch-pom`, `ch-lae`, `ch-daru`, `ch-brace`, `ch-services`, `ch-contact`; projects listed by place (9 Port Moresby, 1 Lae, 2 Daru) | Build requires 8 `data-chapter` sections and their ids; browser check showed "Chapter 3 of 8: Port Moresby" through "Chapter 8 of 8" |
| 34 | Camera path, sky stops, rain and sun were hard-coded in `scene.js`; editors could not change the film | **Fixed** | `src/data/timeline.json` holds place and season looks and 8 keyframes (scroll, cam, look-at, fov, sun el/az, rain, wind, water, veg, sky, callouts); embedded as `#cineTimeline` and copied to `dist/assets/data/timeline.json` | Build validates 8 keyframes and all required fields; scene reads the embedded timeline |
| 35 | No climate lens: no place or season control, no time of day, no tide, no compare, no "How the building responds" panel | **Fixed** | Place tabs, "Show dry season" / "Show wet season" buttons, time of day and tide sliders with text values, Compare checkbox with second place, response panels for every place and season ending "Not a promise about any one site."; scroll picks place and season, Port Moresby flips dry to wet mid-chapter | Browser check: place/season clicks updated state, response titles and all four panels; compare split into two viewports and two panels; debug overlay confirmed keyframe and look |
| 36 | No climate figures on the site; no sources, dates or "indicative" labels; no build gate on climate claims | **Fixed** | `content/climate.json` (places, seasons, national figures, sources, dates, caveats, ground principles); "Sources and notes" panel under the film; `docs/climate-sources.md`; figures labelled indicative | Build fails a figure without a value, source or date, an unknown source id, a response without copy, or guarantee wording; all figures pass |
| 37 | Earthquakes not addressed; no braced view or controlled shake | **Fixed** | Chapter 6 "Built to stand" with general principles, "Show how it is braced" (bracing, roof ties, load paths), explicit "Show gentle ground shake" with a Stop button, and a still alternative | Browser check: braced and shake state toggled on press, Stop hidden until shaking, shake off after Stop; reduced motion disables the shake and leaves the poster and text |
| 38 | 3D always loaded for every visitor: no quality tiers, no data saver or slow-connection gate, no remembered choice | **Fixed** | Display Quality select (Auto, High, Medium, Low); Low = poster stills only; the scene loads only after first paint on fast connections, else a "Load the 3D tour (about 0.9 MB)" button; choice remembered in `localStorage` (`oti-3d`) | Browser check: Low tier loaded only `boot.js` and `app.js` (no `scene.js`, no three.js) and showed posters; reduced motion loaded no 3D; High loaded the scene after first paint |
| 39 | Fallback was six JPEG posters, one per chapter, not per place, and not within the per-file limit | **Fixed** | 24 WebP stills, 8 chapters by 3 places, 4 to 10 KB each (limit 60 KB), 1200 x 630; swapped live by the lens | Build fails a missing poster or one over 60 KB; poster swap checked in the browser |
| 40 | No sound option | **Fixed** | Three synthesised 14 s loops as Opus in Ogg (`assets/audio/pom|lae|daru.ogg`, 41 to 52 KB each); Sound toggle in the Display menu, off by default, never autoplays, follows the place, visible on/off state | Build fails audio over 150 KB; browser check: Sound on set `aria-pressed`, loaded `daru.ogg` and played; Sound off paused it |
| 41 | No way to inspect frame time or draw calls | **Fixed** | `?debug` overlay shows frame time, draw calls, current keyframe and chapter progress, place, season, pixel ratio and fps | Browser check on `index.html?debug` showed "frame … ms · calls 19 to 23 · keyframe 3/8 (pom, 0.33)" |
| 42 | The wordmark and small labels rendered in capitals through CSS (`text-transform: uppercase`) even where the HTML read "Oti Architects"; the header showed "OTI ARCHITECTS" | **Fixed** | CSS casing overrides: wordmark reads "Oti Architects", labels read in sentence case | Screenshot of contact page header shows "Oti Architects"; CSS review |
| 43 | The three requested climate articles were missing; publish and review dates were always the build date | **Fixed** | Added "Building for the wet season in Port Moresby", "Building in Lae's rainforest climate" and "Building on Daru's low coast", each general practice with published and last-reviewed dates and a sources list; dates come from `content/insights.json` | Build output: 6 insight pages; `34 pages built`; Article schema uses the data dates |
| 44 | Chapter progress assumed equal chapter heights, so the camera keyframe drifted from the chapter on screen once one chapter was taller | **Fixed** | Progress is measured from the real chapter sections in `scene.js` and `app.js`; Port Moresby chapter activates "wet" at 55% of its height | Browser check at chapter 3 (dry, wet), Lae and Daru: nav label, highlight, debug keyframe and look agreed at each stop |
| 45 | Service worker cached only `offline.html`; posters, app files and the loaded tier were refetched | **Fixed** | `sw.js` v2 precaches the shell and default posters and caches loaded assets on demand (CSS, JS, vendor, images, audio, timeline); pages are never cached | Source review; build copies `sw.js` to `dist/` |
| 46 | Sound and the climate figures re-check were not on the client list | **Needs client** | "Sound" and "Climate figures" items added to `docs/client-to-confirm.md`; sound is documented as synthesised, not field recordings | Doc review |

## Tests run in this pass

- `python3 build.py`: 34 pages, all safety checks pass (name lint, shared blocks, link and anchor
  check, duplicate IDs, alt text, unique og:image, phone format, contrast pairs, placeholders,
  climate source/date and guarantee gate, timeline keyframes, 8 chapters, 24 posters under 60 KB,
  sound under 150 KB, vendored three.js r160, JS 26 KB gzipped, first load 225 KB, Low 383 KB,
  Medium 1,076 KB, High 1,109 KB).
- `node --check` on `app.js`, `boot.js` and `scene.js`: syntax OK.
- Cloud browser check on 15 December 2026 (Playwright session against the local build at
  1008 x 661): scene loaded (`html.js q-high has3d`), 19 to 23 draw calls single view, debug
  overlay showed keyframes 1 to 8, lens buttons and compare changed state, response panels,
  poster sources and the rendered view; braced view, shake and Stop worked; Sound on loaded
  `daru.ogg` and played, Sound off paused it; Low quality and `rmx` loaded no `scene.js` and showed
  the posters; chapter nav and progress matched the chapter on screen.
- Console noise in that browser came from the preview proxy only: its injected
  `cloudflareinsights.com` beacon was blocked by the site's CSP, and `site.webmanifest` returned
  403 from the proxy. No error from the site's own scripts.
- Frame time in the cloud browser was 50 to 90 ms (11 to 20 fps) at pixel ratio 1.00 on a
  software-rendered GPU. That is not a phone or desktop GPU measurement. The 30 fps phone and
  60 fps desktop goals are **not verified** here; run the headless performance check on target
  hardware and record it in `QA.md`.
- Still not run in this pass: axe-core, Pa11y, Lighthouse, NVDA, VoiceOver, TalkBack, 360 px and
  320 px screenshots, 400% zoom, forced colours, throttled 3G profile and a low-end Android device.
  Run them before launch and record the results in `QA.md`.
