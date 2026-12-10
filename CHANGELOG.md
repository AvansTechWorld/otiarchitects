# Changelog

## v8 — go live

- `content/site.json` sets the live address and base path, so canonical links, `og:url` and `sitemap.xml` are on.
- `build.py` accepts the canonical link and `og:url` in its external-link check (they are the only absolute URLs) instead of failing the build.
- Screenshot files are ignored by Git.

## v7 — brand, content and portfolio pass

### Fixed
- Company name changes to **Oti Architects** across the whole site, including the logo, footer wordmark, legal pages and page titles.
- Header phone shows `+675 7686 0928`, and every call link uses `tel:+67576860928`.
- Hours standardise to `Mon to Fri, 8:00 am to 5:00 pm`.
- The experience claim is split into two facts: 30 years in practice (since 1996) and 40 years' experience for the Managing Director.
- Repeated filler removed: "A selection from our portfolio. More projects are being added." and "See all 12 projects so far."
- WhatsApp works from the header, the floating button and the mobile bar, with a written message.
- "Book a scoping call" no longer goes nowhere: it opens a preferred-day and time picker.
- Email chooser dialog closes on Esc and keeps keyboard focus inside.
- A CSS class clash hid the whole header after the first back-to-top change. The button now uses its own class.

### Improved
- Header, footer and favicons use vector logo files instead of raster images. Five lockups plus an icon and touch icon are included.
- Project pages carry a drawing title block (sheet number, drawn by, checked, date, scale, status) and a full spec record: client, location, type, status, year, role, floor area, value, services, credits. Unknown facts read **To be confirmed**.
- Project pages show a site-datum dimension strip that draws itself in, and keep the previous/next banner and related projects.
- Portfolio filters: type, location, status and year; sort by newest, oldest or title. The filter state is written into the address bar, so a filtered view can be shared.
- Enquiry form asks for budget range and preferred start date, and sends both through the form service, Gmail, Outlook or the device mail app.
- FAQ expanded with answers on fee structure, approval timelines in NCD and the provinces, working with builders, and site visits outside Port Moresby.
- About page gains a "Design for PNG" section on tropical, cyclone-aware, flood-aware and cost-conscious design.
- 404 page now helps: it links to the main pages and explains the likely cause.
- Back-to-top button appears after one screen of scrolling.
- The mobile menu carries the two main actions, and the header no longer wraps into three rows.

### Added
- Capability statement page with a print stylesheet and a project table, for tender and procurement teams.
- `Architect` schema with phone, opening hours and areas served, on the home, contact and capability pages.
- `tools/make_brand.py`, which draws every logo lockup and icon file.
- README rebuilt: deployment, content checklist and flagged inconsistencies.

### Known gaps
Hotspot callouts, blueprint toggles, before/after sliders, brief builder, fee ranges, insights, careers, testimonials, dark theme, PWA and the PNG map are not built. Each needs approved content or a decision from the firm. The reasons are listed in the README.
