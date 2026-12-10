# Oti Architects website

Plain, static website for Oti Architects, Port Moresby. No framework, no third-party scripts, no tracking.

The published site is plain HTML, CSS, JavaScript and images. You can upload `dist/` to any static host.
The repository keeps the source in `content/` (text) and `src/` (design), and `build.py` writes `dist/`.

## Publish (GitHub Pages, the current host)

1. Push to `main`. The workflow in `.github/workflows/deploy.yml` runs `python3 build.py` and publishes `dist/`.
2. In GitHub: **Settings → Pages**, source = **GitHub Actions**.
3. `content/site.json` already has `"url"` = `https://avanstechworld.github.io/otiarchitects` and `"base"` = `"/otiarchitects/"`, so canonical links and `sitemap.xml` are on. For a custom domain, change both values and set `base` back to `"/"`.
4. The workflow runs `python3 build.py`, so `dist/` is never committed.

## Publish anywhere else (no build step)

`dist/` is the finished site. Upload its contents to any static host. `_headers` (Netlify, Cloudflare Pages) and
`.htaccess` (cPanel) add security headers. A custom domain, Cloudflare, Gmail and form delivery are covered in `DEPLOY.md`.

## Local check

```
python3 build.py
```
It writes `dist/` and runs the safety checks: balanced HTML, no inline styles or scripts, no external resources,
no broken internal links, every image has alt text, no EXIF data, no blocked words. The build fails with a
plain-English message if anything is wrong.

Refresh the logo files and icons after changing the mark: `python3 tools/make_brand.py`.

## What is in the box

| Path | What it controls |
|---|---|
| `content/site.json` | Name, phone, email, postal address, hero text, facts, timeline, credentials, web address |
| `content/projects.json` | The 12 projects. Each one gets a page with a drawing title block and a spec record |
| `content/services.json` | The 7 services |
| `content/team.json` | Team members |
| `content/faq.json` | The FAQ accordion (also feeds FAQPage schema) |
| `content/locations.json` | Office, phone and hours |
| `content/clients.json` | Client names and optional logo files |
| `build.py` | Generator and safety checks |
| `src/assets/css/site.css` | The design system |
| `src/assets/js/app.js` | Menu, filters, dialogs, motion. `boot.js` sets motion and script flags early |
| `src/assets/images/` | Photos and logo files |
| `tools/make_brand.py` | Draws `logo.svg`, `logo-light.svg`, `logo-mono.svg`, `logo-mark.svg`, `logo-stacked.svg`, `favicon.svg`, `favicon.png`, `apple-touch-icon.png` |

## Brand

- Wordmark: **Oti Architects**. The previous "OTI Architects Ltd" wording is gone from the site.
- Colours: navy `#0A1560` (primary), deep `#000191`, blue `#0459F1`, sky `#A9C6FF`, ink `#050A33`, paper `#F3F6FC`, line `#D5DCEC`, mute `#46506F`. Body text on white is `#1b2038`; on navy, use `#CBD9FA` or white.
- Type: one display face (Georgia, a system serif) for headings, one text face (the system UI sans) for body and labels. Nothing is downloaded, so no third party sees visitors and there is no font flash.
- Logo clear space: keep at least the height of the ring node free on all sides. Minimum width: 120 px for the horizontal lockup, 24 px for the icon.
- Do not stretch, recolour outside the palette, or place the dark logo on a dark photo. Use `logo-light.svg` there.
- Lockups are in `src/assets/images/`. The site header and footer use a vector mark with live text, so they stay sharp at any size.

## Fixed in this build

- Company name is **Oti Architects** everywhere.
- Phone is `+675 7686 0928` in the text and `tel:+67576860928` in the link, on every page.
- Hours read `Mon to Fri, 8:00 am to 5:00 pm`. Status labels are `Completed 2010` / `In progress`.
- The two facts that used to conflict now stand apart: **30 years in practice, since 1996** and **40 years' experience, Managing Director**.
- Removed "A selection from our portfolio. More projects are being added." (it appeared twice) and "See all 12 projects so far".
- WhatsApp is wired to `wa.me/67576860928` with a written message, in the header, the floating button and the mobile bar.
- "Book a scoping call" now opens a day and time picker that sends by WhatsApp or email.
- The email chooser is a real dialog: Esc closes it, focus is trapped, the choice is remembered on the device.
- The enquiry form asks for name, phone, email, project type, location, budget range, start date and a description, with inline validation, a success state and a spam honeypot.
- 404 page, breadcrumbs, active-page state, shrinking sticky header, back-to-top button.
- Project pages have a drawing title block and a spec record. Missing facts show **To be confirmed**, not a guess.

## Added

- Portfolio filters: type, location, status and year, plus sort. The choice is written into the address, so a filtered list can be shared or bookmarked.
- Capability statement page (`capability.html`) with a print stylesheet, for tenders.
- "Design for PNG" section on the About page: ventilation, roof overhangs, cyclone and seismic awareness, flood-aware siting, local materials, cost control.
- FAQ answers on fee structure, approvals, working with builders and site visits outside Port Moresby, with FAQPage schema.
- `Architect` schema with phone, hours, area served, address. Canonical, Open Graph and Twitter tags when `url` is set.
- Logo assets: five SVG lockups, SVG favicon, PNG favicon, apple-touch-icon.

## Not built (and why)

These were in the brief. I left them out because the site has no approved content for them, and guessing would put false facts online.

| Feature | Why it is not here | What is needed |
|---|---|---|
| Interactive PNG map with pins | No verified coordinates for the three towns, and a rough hand-drawn map would look wrong | Confirmed coordinates, or an approved outline map |
| Photo hotspot callouts | Each note must describe the actual building | One approved note per pin |
| Blueprint / photo toggle | There are no line drawings in the repository | One drawing per project |
| Before/after and drawing-to-building sliders | No paired images | Two matched photos per project |
| 5-step brief builder | It encodes scope and budget rules that only the firm can set | Approved questions and ranges |
| Indicative fee and timeline ranges | Any number would be invented | Ranges approved by the firm |
| Insights articles | The three articles need authorship and checking | Draft text from Oti Architects |
| Careers page | No policy on attachments or vacancies | Programme details |
| Testimonials and client logo strip | No approved quotes or logo files. The structure exists (`content/clients.json`, optional `logo`) | Written permission and files |
| Light / dark theme | The identity is a white drafting sheet; a dark version needs its own palette approval | Brand decision |
| Installable PWA | Icons and manifest are ready to make, but offline content needs sign-off | Approval to cache contact and capability pages |
| English / Tok Pisin toggle | Needs translations written by a speaker, not machine text | Tok Pisin text for each heading block |
| Project gallery lightbox and downloadable sheets | Each project has one photograph today, and no PDF sheets exist | Photo sets and PDF files |

## Content checklist for Oti Architects

Please send, marked "approved for the website":

1. Project stories: two or three sentences each on the challenge, the response and the outcome.
2. Floor area (m²) for each project, and the role (design architect, project manager, both).
3. Credits: engineers, builders, photographers.
4. Photo sets per project, with the building name and what is shown.
5. Testimonials with written permission, and client logo files.
6. Registration certificate and insurance currency dates.
7. Preferred email address and physical office address.
8. Tok Pisin wording for the headline sections.
9. Fee and timeline ranges, if you want them published.
10. Project sheet PDFs, if you want a download on each project page.

## Flagged inconsistencies (please confirm)

1. **Experience.** "Established 1996" and "40 years experience of our Managing Director" are now shown as two separate facts. The build computes 30 years in practice from 1996. Confirm the 40 years figure and the starting year behind it.
2. **Postal and street address.** The site lists `P.O. Box 4536, Boroko, NCD` only. No street address appears anywhere in the repository. Confirm the office address if visitors should be able to find it.
3. **Email.** The site uses `otiarchitects@gmail.com`. Confirm this is the address that is monitored.
4. **Project values.** Built values (for example "PGK 65.0m" for Lae Biscuit Factory) come from the current site. Confirm they may be published.
5. **Current work.** Daru Court House, Chen You, Koroboro Aquatic Centre and Daru Judge's Residence are marked In progress, with no year. Confirm the status and expected completion.
6. **Lae Central Complex, 1987.** It predates the firm (founded 1996). The timeline says it was designed by Alama Oti, which is accurate as a personal credit, not a firm project. Keep or remove?
7. **Phone display.** The site shows the full country code `+675 7686 0928`. If you prefer the local form in the header, say so.
8. **Domain.** `content/site.json` uses the GitHub Pages address `https://avanstechworld.github.io/otiarchitects`. When a custom domain is chosen, change `"url"` and `"base"` and push again.

## Accessibility and performance notes

- Semantic landmarks, one `h1` per page, ordered headings, skip link, visible focus rings, 44 px touch targets.
- Decorative drawing layers are `aria-hidden`. The logo mark is `aria-hidden` and the link carries the name.
- `prefers-reduced-motion` is respected. The "Pause animation" button works on every page and is remembered on the device.
- Dialogs use the native `<dialog>` element, so Esc and focus trapping come from the browser.
- No cookies, no analytics, no external fonts, images or scripts. The privacy page matches this.
- If you add privacy-friendly analytics later, add its address to the content security policy in `build.py` and describe it on the privacy page first.

## Privacy and security

- Strict content security policy on every page: no inline script or style, no external resources.
- Images are checked for EXIF data at build time.
- `security.txt` is published under `/.well-known/`.
