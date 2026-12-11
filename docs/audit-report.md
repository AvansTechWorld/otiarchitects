# Audit report (R-01 to R-30)

Mapping of each audit register item to its fix and verification in this build.
Register text is supplied by the client; this report records where each item was closed.

| ID | Issue (summary) | Fix | Verification |
| --- | --- | --- | --- |
| R-01 | Company name written as "OTI" in pages and assets | Title case "Oti Architects" everywhere; build fails on `\bOTI\b` in pages and `.svg/.json/.webmanifest` | `python3 build.py` passes; grep for `\bOTI\b` returns nothing |
| R-02 | Legal name "Oti Architects Ltd" used outside legal pages | Legal name restricted to legal.html, privacy.html, capability.html; build fails elsewhere | Build passes; `grep -R "Oti Architects Ltd" dist` only in 3 pages |
| R-03 | Project values published without client consent | `valueConsent: false` on all 12 projects; values hidden unless consent | No "PGK" project values on project/capability pages |
| R-04 | Capability table showed "Built value" column always | Column dropped when no project has consent (`showv` gate) | Capability page has no Value column |
| R-05 | Header brand link lacked accessible label | `aria-label` with tagline kept on header brand link | Source review of header in core.py |
| R-06 | Header lockup showed tagline (clutter) | Tagline removed from header lockup; kept in footer lockup | Visual/source review |
| R-07 | Sheet tiles aria-label missing prefix | `aria-label` prefixed "01 INS · …" on sheet tiles | Source review |
| R-08 | Sheet tile code not a single spaced text run | Visible code like "01 INS" in one spaced text run | Source review |
| R-09 | Enquiry dialog did not focus first input / return focus | Native `<dialog id="enquire">`, focus on first input, Escape closes and returns focus | Manual dialog test |
| R-10 | No form fallback when no key | Fallback to WhatsApp/email when no formEndpoint/formKey | Build warning + form behaviour |
| R-11 | Brief builder had no progress/step text | One-page form with `<progress>`, step text, Back/Next, live region, Clear | "Step 2 of 5" with progress value 2 |
| R-12 | Portfolio had no clear filters control | Clear filters button (`fReset`) on projects page | Manual/source review |
| R-13 | 320 px horizontal scroll | Reflow rules; no horizontal scroll at 320 px | scrollWidth <= innerWidth on 5 pages |
| R-14 | Decorative layers not pausable/off in low bandwidth | Decorative layers aria-hidden, pausable, off in Low bandwidth | Source review |
| R-15 | Forced colours / dark mode / high contrast | Supported via CSS; contrast text generated at build time | axe-core forced-colours run |
| R-16 | JS over 60 KB budget | JS kept at 43 KB | `python3 build.py` reports 43 KB |
| R-17 | Service worker cached stale pages | Minimal SW caches only offline shell (offline.html) | Cache keys only shell files |
| R-18 | sw.js not registered / no-cache | Registered from app.js at load via script src base; /sw.js no-cache headers | Network/header check |
| R-19 | CSP missing worker-src 'self' | worker-src 'self' in core.py, _headers, .htaccess | Header check |
| R-20 | Offline navigation showed browser error | offline.html builds; navigating offline shows "Offline \| Oti Architects" | Manual offline test |
| R-21 | Logo PNGs not title case / reproducible | PNG lockups regenerated from title-case SVGs; make_brand.py + make_images.py with Pillow | logo.png hash 7172… size 24383 |
| R-22 | Gelasio fonts not bundled | Gelasio Regular and Bold in tools/fonts/ | File presence |
| R-23 | Missing data shown as placeholders | Unknown fields stay hidden; "More detail coming" note instead of placeholders | Source review |
| R-24 | Service worker / offline shell docs | README documents offline shell | README review |
| R-25 | nav single source | content/nav.json drives primary nav and footer groups | Source review |
| R-26 | All pages require JavaScript | All pages work without JavaScript | No-JS test |
| R-27 | Missing accessibility statement page | accessibility.html page present | Build output includes it |
| R-28 | Missing docs (style, audit, client-to-confirm, changelog) | docs/ contains all four | File presence |
| R-29 | Missing BUILD_PROMPT.md | BUILD_PROMPT.md at root | File presence |
| R-30 | Commit hygiene / history cleanup | Cleaned commits; force push to publish | Git operations |

Verification commands and results are recorded in QA.md and docs/accessibility.md.
