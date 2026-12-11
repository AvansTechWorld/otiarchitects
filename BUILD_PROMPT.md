# Full Build Prompt: Oti Architects Website (All Revisions)

Use this prompt to recreate the complete Oti Architects static website, including every revision made so far. Follow every rule. Do not add anything not listed.

## A. Project identity
- Name: "Oti Architects" everywhere (text, alt, meta, schema, mailto, WhatsApp).
- Legal entity: "Oti Architects Ltd" only on legal, privacy, capability and copyright.
- Tagline: "Architects & Project Managers".
- Copyright: "© 2026 Oti Architects".
- Colors: navy #0A1560, ochre #B4762A (graphic accent), ochre ink #8F5A1C (small text), night #070C22.
- Fonts: Georgia + system font stacks.

## B. Repository layout
/
  build.py
  core.py
  content/
    site.json
    projects.json
    team.json
    services.json
    faq.json
    nav.json
  src/
    static/
      _headers
      .htaccess
      sw.js
      app.js
    assets/
      images/
        logo.png
        logo-light.png
        favicon.png
        apple-touch-icon.png
        icon-192.png
        icon-512.png
        icon-512-maskable.png
        favicon.ico
        (variants + OG cards)
  tools/
    make_brand.py
    make_images.py
    fonts/
      Gelasio-Regular.ttf
      Gelasio-Bold.ttf
  docs/
    style.md
    audit-report.md
    client-to-confirm.md
    changelog.md
  BUILD_PROMPT.md
  README.md
  dist/

## C. Content as data
- content/site.json: name, legalName, url, base, email, phone, address, colors, tagline, copyright, form endpoint key.
- content/projects.json: 12 projects. Each has valueConsent: false. Values hidden until written client consent.
- content/team.json, services.json, faq.json.
- content/nav.json: single source for primary nav and footer groups.

## D. Pages (exact)
Home, Projects, 12 project detail pages, Services, About, Team, Capability, Brief builder, Contact, Insights index + 3 articles, Careers, Brand, Privacy, Legal, Accessibility, 404, Offline.

## E. Navigation
- Primary: Projects, Services, About, Insights, Contact, Start a project.
- Footer groups: Company, Work, Resources, Legal.
- Both loaded from content/nav.json.

## F. Accessibility
- All pages work without JavaScript.
- Decorative layers: aria-hidden, pausable, off in Low bandwidth.
- Header brand link keeps aria-label with tagline; header lockup no longer shows tagline (kept in footer lockup).
- Sheet tiles: visible code like "01 INS" in a single spaced text run; aria-label prefixed "01 INS · …".
- One native <dialog id="enquire">. Opens focused on first input; Escape closes and returns focus to trigger.
- Form endpoint: Web3Forms or Formspree with key from config. Fallback to WhatsApp/email if no key.
- Brief builder: one-page form, <progress>, step text, Back/Next, live region, Clear button.
- Portfolio: Clear filters button.
- 320 px reflow: no horizontal scroll.
- Forced colours, dark mode, high contrast supported.
- Contrast text generated at build time.

## G. Performance
- JS budget: 60 KB max (target 43 KB).
- Minimal service worker caches only offline shell (offline.html).
- sw.js registered from app.js at load via script src base.
- /sw.js served with no-cache headers.
- CSP includes worker-src 'self'.

## H. Brand assets
- SVG lockups in title case ("Oti Architects").
- PNG lockups logo.png, logo-light.png regenerated from title-case SVGs.
- Mark-only icons: favicon.png, apple-touch-icon.png, icon-192.png, icon-512.png, icon-512-maskable.png, favicon.ico, variants, OG cards.
- Use make_brand.py + make_images.py with Pillow.
- Bundle Gelasio Regular and Bold in tools/fonts/.
- make_brand.py reproduces byte-identical PNGs (verify by hash).

## I. Data rules
- Never invent facts, credentials, quotes, dimensions, sign-offs, response times or awards.
- Missing data stays hidden.
- valueConsent: false on all 12 projects. Hide values until written client consent.
- Capability page drops "Built value" column when nobody consents.

## J. Build and CI
- Pure stdlib Python 3.8+. Command: python3 build.py.
- Output: dist/ with pages, sitemap, robots, assets.
- Lint fails on \bOTI\b in pages and in .svg/.json/.webmanifest assets.
- Lint fails on "Oti Architects Ltd" outside legal.html, privacy.html, capability.html.
- CSP in core.py, src/static/_headers, src/static/.htaccess includes worker-src 'self'.

## K. Docs
- Accessibility statement page.
- docs/style.md, docs/audit-report.md (R-01..R-30 mapped to fix + verification), docs/client-to-confirm.md, docs/changelog.md.
- README documents name rule, consent flags, nav file, offline shell, reproducible PNG workflow.

## L. Audit register
Close every item R-01 to R-30. Provide a report mapping each ID to its fix and verification. (Register text not in repo; user will supply.)

## M. Verification commands
- python3 build.py -> "OK: 31 pages built in dist/, all safety checks passed (43 KB JS)".
- axe-core: 0 violations on 20 pages at 1366 light, 6 at 390, 6 dark at 1366, 2 dark at 390.
- 320 px: scrollWidth <= innerWidth on 5 pages.
- Dialog: opens focused on first input; Escape closes and returns focus.
- Brief: selecting type fills output; Next shows "Step 2 of 5" with progress value 2.
- Offline: navigating offline shows "Offline | Oti Architects" at same URL; cache keys only shell files.
- Values hidden: no PGK on project or capability pages.
- Logo PNGs: hash 7172eb3d5f260912d0348bee8ec1d281041f529cf8e3d35c81ba06b089f59bc4, size 24383 bytes.

## N. Commit hygiene
- Commit 1: rename + audit fixes (2f2ce53).
- Commit 2: PNG regeneration + reproducibility (9886135).
- Do not mix unrelated work.

## O. Current state
- Local HEAD: e0ac449 (includes BUILD_PROMPT.md) on top of 9886135.
- Remote branch: 0d6074c (old mixed commit).
- Force push required to publish cleaned history.
- Accidental branch +freebuff/67c07bdb5639545edacde56d exists on remote; delete it.
- Fast-forward main to cleaned branch to trigger Pages rebuild.

## P. Deliverables
- Source tree with all files above.
- Built dist/.
- docs/ with style guide, audit report, client-to-confirm list, changelog.
- Reproducible brand generation scripts and bundled fonts.
- Report listing each R-01..R-30 with fix and verification.
