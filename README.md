# Oti Architects website

Static site for Oti Architects Ltd, Port Moresby, Papua New Guinea.
Live at <https://avanstechworld.github.io/otiarchitects/>.

Plain HTML, CSS, JavaScript and images. No framework, no build tool to install, no tracking.
`dist/` is the finished site and can be uploaded to any static host as it is.

---

## Publish (GitHub Pages, the current host)

1. Push to `main`. The workflow in `.github/workflows/deploy.yml` runs `python3 build.py` and publishes `dist/`.
2. In GitHub: **Settings → Pages**, source = **GitHub Actions**.
3. `content/site.json` already sets `url` = `https://avanstechworld.github.io/otiarchitects` and
   `base` = `/otiarchitects/`, so canonical links and `sitemap.xml` are built. For a custom domain,
   change both values, set `base` back to `/`, and add the domain in **Settings → Pages**.

## Local check

```bash
python3 build.py          # builds dist/ and runs every safety check
cd dist && python3 -m http.server 3000
```

`build.py` fails on: unbalanced HTML, inline styles, inline scripts, inline event handlers, external
links other than `wa.me`, images without alt text, broken internal links, blocked words, EXIF data in
photographs, and JavaScript over 60 KB. Fix the cause; do not skip a check.

## How the site is put together

| Path | What it is |
| --- | --- |
| `content/*.json` | All text and project data. This is the only place an editor changes facts. |
| `src/assets/css/site.css` | One stylesheet: tokens, layout, components, themes, print. |
| `src/assets/js/boot.js`, `app.js` | Small scripts. Everything reads without JavaScript. |
| `core.py` | The parts that appear on every page: head, header, footer, dialogs, form, map, process. |
| `build.py` | Validation, every page, static files, then the safety checks. |
| `tools/make_images.py` | Responsive image widths, WebP, social cards, icons. Run it when a photo changes. |
| `tools/make_brand.py` | The SVG logo files. |
| `docs/style.md` | Writing and format rules. |
| `docs/accessibility.md` | WCAG 2.2 AA table: criterion, test method and result. |
| `accessibility.html` | Public accessibility statement, built from `build.py`. |
| `dist/` | Build output. Never edit by hand, never commit it (it is in `.gitignore`). |

Header, footer and dialogs live in `core.py`, so pages cannot drift from each other. There is no
separate homepage copy of the navigation.

## Add or change a project

1. Open `content/projects.json` and copy an existing entry.
2. Fill `slug`, `title`, `type`, `location`, `client`, `status` (`current` or `completed`),
   `statusLabel` (`Completed 2010` or `In progress`), `value`, `valueConsent`, `image` and `alt`.
   Leave `valueConsent` as `false` until that client has given written consent to publish the value.
3. Put the photograph in `src/assets/images/`, then run `python3 tools/make_images.py`
   (it writes the resized JPEG and WebP files, the 1200 x 630 social card, and the icons).
4. Run `python3 build.py`. The project page, the sheet index, the related projects, the map pin
   and the capability table all update by themselves.

Unknown fields are allowed and stay hidden: `role`, `area`, `services`, `credits`, `story`,
`hotspots`, `coords`, `checkedBy`. The project record shows one honest "More detail coming" note
instead of a row of "To be confirmed" placeholders. A story is shown only when `story.brief` is
supplied (see `content/project-story-template.md`).

## Add a photograph

- Landscape, at least 1200 px wide, JPEG. Remove location and camera metadata (the build rejects EXIF).
- Alt text names the building, type and place: `Koroboro Administration Office at Korobosea, Port Moresby`.
- Run `python3 tools/make_images.py`, then `python3 build.py`.

## Turn on the form

The enquiry form is built, validated and has a honeypot, consent checkbox, phone-or-email rule,
and WhatsApp, Gmail, Outlook, mail-app and copy fallbacks. It does not send by itself yet because no
form service account exists.

1. Create a form at <https://formspree.io> or <https://web3forms.com> (both work from a static host
   with no backend).
2. Put the endpoint URL in `content/site.json` → `formEndpoint`, and the access key (Web3Forms only)
   in `formKey`.
3. Run `python3 build.py`. The content security policy then allows only that one origin, and the
   privacy page names the service automatically.
4. Send one test enquiry and confirm it arrives.

## Publish or hide built values

- Each project has `valueConsent` in `content/projects.json`. A value shows on the project page and
  in the capability table only when `"showValues"` is true **and** that project's `valueConsent` is
  true.
- Set `valueConsent` to `true` only after that client has agreed in writing. Record the consent on
  file.
- While any value is hidden the build prints a reminder, so a blank column is never forgotten.

## Change the navigation

`content/nav.json` is the only source for navigation. `primary` is the header list and `footer` is
the grouped footer (Company, Work, Resources, Legal). Change it there and run `python3 build.py`;
header, footer and the 404 page update together.

## Recurring reviews

- Insurance certificates: `content/site.json` → `"insuranceReview"`. The build warns 60 days before
  the date. Get current certificates and update the wording on the About and capability pages.
- `securityExpires` in `content/site.json` keeps `.well-known/security.txt` valid. Extend it yearly.
- Approvals and fee text: general practice only. Re-read it once a year.

## Add an insight note

1. Open `content/insights.json`. Copy an entry, or edit the three there.
2. Fill `slug`, `title`, `summary` and `sections` (each with `h` and `p`).
3. Run `python3 tools/make_images.py` for a new share card, then `python3 build.py`.

The build writes `insights/<slug>.html` with its own share image, Article schema and previous / next
links. Publish and review dates are the build date. Do not change them by hand.

## Add a testimonial

Quotes stay hidden until you fill `content/testimonials.json`:

```json
{ "approved": true,
  "items": [ { "quote": "...", "name": "...", "role": "...", "project": "..." } ] }
```

Use the client's exact words and keep their written permission on file. An empty or unapproved file
renders nothing. Referee contacts are not published on the site; they go with each tender response.

## Client to confirm

Nothing below was changed silently. Send this list with the site for approval.

1. **WhatsApp number.** Every WhatsApp link uses `+675 7686 0928`. Confirm this number has WhatsApp.
2. **Built values.** All 12 values are hidden (every project has `valueConsent: false`). They come
   from the previous site. Set `valueConsent` to true only for a client who gives written consent.
3. **Company name and logo.** Every page now reads `Oti Architects`, never `OTI`. The logo
   wordmark is drawn in title case. Confirm the spelling and the lockups on the brand page.
4. **Legal name.** `Oti Architects Ltd` is printed only on the legal, privacy and capability pages.
   Confirm it is the registered entity name.
5. **Insurance.** The site says policies are current to February 2027. Supply the certificates and
   the exact expiry dates.
6. **Names and spelling.** `Issac Lupari` (Isaac?), `Koroboro International School` (suburb is
   `Korobosea`), `Daru Judge's Residence` (Judge's or Judges'?), `Kru Tyre` distributor name if it
   appears anywhere.
7. **Project values not confirmed by a document.** These are carried over from the previous site and
   were not re-checked. That is why they stay hidden until consent.
8. **Two Lae Biscuit projects.** Renamed to `Lae Biscuit Co. Factory, Lae` (2010) and
   `Lae Biscuit Co. Factory, Gerehu` (1995) so they cannot be read as one project. Confirm.
9. **`Lae Central Complex, 1987`.** It predates the firm. The timeline credits it to Alama Oti as
   design architect, not to the firm. Keep or remove?
10. **Registration numbers.** C17-007 (practice) and 044 (Alama Oti) are printed. Confirm they are
   current.
11. **Tok Pisin.** The line `Kam toktok wantaim mipela.` was removed, as the brief asked. No Tok Pisin
   copy is published. A full English / Tok Pisin toggle needs copy reviewed by a speaker.
12. **Fee ranges.** No ranges are published. If Oti wants indicative ranges, fill `content/fees.json`
    and set `"published": true`.
13. **Careers page.** It lists no attachment or graduate places. Confirm the wording, the application
    address (the general email), and whether a place should be listed.
14. **Insight notes.** Three notes are published with the build date as the publish and review date.
    Confirm the wording before launch, or supply notes written by the firm.
13. **Privacy retention.** The privacy page now says an enquiry is kept for up to two years, and project
    records for as long as professional and tax rules require. Confirm this is the firm's policy.
14. **Team portraits.** The team page uses one monogram style for all four people, because the director
    has no photograph. Supply a portrait set if you prefer photographs.
15. **Enquiry source.** The form asks "How did you hear about us?". Confirm the options or remove the
    field.

## Not built, and why

| Feature | Why it is not built |
| --- | --- |
| Project gallery and lightbox | Each project has one photograph. There is no second image to page through. Add photos, then it can be built. |
| Drawing / photo toggle | No drawings were supplied, and drawings of client buildings may be confidential. |
| Hotspot notes on photographs | The pins are built and read `hotspots` from the project file, but no notes have been written or approved. |
| Before / after slider | No paired before and after images exist. |
| Testimonials and referees | The structure and the build guard exist, but no quote is approved. Nothing renders until `content/testimonials.json` has `"approved": true` and a real quote. Inventing or paraphrasing a client quote is not acceptable. |
| Individually sized AVIF images | The build produces JPEG and WebP at three widths. AVIF needs an encoder that is not in the build; add `avifenc` and extend `tools/make_images.py` if wanted. |
| Self-hosted WOFF2 fonts | No licensed font files. The two faces are system fonts: nothing to download, no layout shift, no third-party request. |
| Service worker for offline pages | The site installs from the web manifest, but pages are not cached offline. A stale cache on a content-managed site causes wrong facts to be shown. |
| Full Tok Pisin translation | No reviewed Tok Pisin copy. |
| Live floor-area dimension labels | Floor area is not supplied for any project. Labels show year and built value only. |

## Accessibility and performance notes

Measured in this build (gzip transfer, one page):

| File | Raw | Gzipped |
| --- | --- | --- |
| `index.html` | 36.9 KB | 9.1 KB |
| `site.css` | 80.6 KB | 19.7 KB |
| `app.js` | 41.5 KB | 12.0 KB |
| `boot.js` | 0.7 KB | 0.3 KB |

Lighthouse was **not** run in this environment (no Chrome binary, so no honest score to publish).
Run it before launch:

```bash
npx lighthouse https://avanstechworld.github.io/otiarchitects/ --preset=desktop --view
npx lighthouse https://avanstechworld.github.io/otiarchitects/ --form-factor=mobile --view
```

What the build does provide:

- WCAG 2.2 AA targets: visible focus, 44 px controls, one `h1` per page, ordered headings, skip link,
  labelled form fields, `aria-live` status messages, focus trap and Esc in every dialog, return focus.
- Decorative drawing layers are `aria-hidden` with `pointer-events: none`. Pins are the only
  focusable annotation, and they exist only when a note exists.
- Motion stops with `prefers-reduced-motion`, with the **Pause animation** control, and with
  **Low bandwidth**; all three also stop the drawing layer. Low bandwidth also follows the browser's
  `prefers-reduced-data` setting on first load.
- `sw.js` caches only `offline.html` and the files it needs. No other page is cached, so a reader
  never sees a stale fact.
- Light and dark themes follow the system until the reader chooses one.
- Photographs are lazy loaded with width and height, so nothing shifts.
- No cookies, no analytics, no third-party requests. The only external links are `wa.me`.


## The 3D home experience

The home page is six scroll chapters: hero, since 1996, selected work, climate, services and
process, and contact. A single three.js r160 scene (self-hosted in `src/assets/vendor/`) turns a
wireframe into solid massing while the sky moves from pre-dawn to dusk. See `docs/3d-notes.md`
for the scene graph, camera path, budget and fallback rules.

- `src/assets/js/scene.js` is a deferred module on the home page only. It starts after first
  contentful paint, stops when the tab is hidden, and renders only while something changes.
- Colours come from CSS custom properties (`--sc-*`), so the Display theme recolours the scene
  live.
- Reduced motion, the Pause animation control, Low bandwidth, no WebGL or no JavaScript all keep
  the static page: six chapters with poster images (`src/assets/images/posters/`), the same copy,
  links and actions. Regenerate posters with `python3 tools/make_posters.py`.
- The 3D models are generic block massing. They are labelled "Illustrative model", not a project
  design. Real drawings or glTF models are a client-to-confirm item.

## Add a project, photo, FAQ or model

- **Project**: copy an entry in `content/projects.json` (see above). Figures, sheet title block,
  filters, related projects, map pin and capability table follow the data.
- **Photo**: see "Add a photograph". Run `python3 tools/make_images.py` then `python3 build.py`.
- **FAQ**: edit `content/faq.json`. Home and contact share the same list, so they cannot drift.
- **Model or drawing**: supply real geometry only if the client asks. Compress glTF with Draco or
  meshopt, keep the total under 1.5 MB, lazy-load after first paint, and label illustrative
  models as illustrative.

## Move to a custom domain

Recommended for launch: a domain and domain email owned by Oti Architects, with the repository
under an organisation they control.

1. Set `url` in `content/site.json` to the new address and `base` to `/`.
2. In GitHub: **Settings → Pages**, add the custom domain and enable HTTPS.
3. Run `python3 build.py`. Canonicals, `sitemap.xml`, schema and `og:url` all use the new address.
4. Set up a mailbox on the domain and replace the Gmail address in `content/site.json`.

## Docs index

- `docs/style.md`: name rule, voice and formats.
- `docs/design-system.md`: tokens, type, components, motion.
- `docs/3d-notes.md`: scene graph, camera path, performance budget, fallback.
- `docs/accessibility.md`: WCAG 2.2 AA table by criterion.
- `docs/revision-log.md`: every fixed defect with before and after evidence.
- `docs/client-to-confirm.md`: open client decisions.
- `docs/audit-report.md`, `docs/changelog.md`: audit mapping and change history.
