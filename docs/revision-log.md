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

## Tests run in this pass

- `python3 build.py`: 31 pages, all safety checks pass (name lint, shared blocks, link and anchor
  check, duplicate IDs, alt text, unique og:image, phone format, contrast pairs, placeholders,
  JS budget, vendor and chapter checks).
- `node --check` on `src/assets/js/app.js` and `src/assets/js/scene.js`: syntax OK.
- Not run in this pass: axe-core, Pa11y, Lighthouse, screen reader passes, headless frame-rate
  measurement, and device tests. Run them before launch and record results in `QA.md`.
