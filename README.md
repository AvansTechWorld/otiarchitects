# Oti Architects website

Static site for Oti Architects, Port Moresby, Papua New Guinea.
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
photographs, JavaScript over 60 KB gzipped, first load over 300 KB, Low over 400 KB, Medium over
1.2 MB, High over 2.5 MB, a climate figure without a source and date, climate wording that reads as
a guarantee, a missing timeline keyframe, a missing chapter, a poster over 60 KB, audio over
150 KB, or the wrong three.js version. Fix the cause; do not skip a check.

## How the site is put together

| Path | What it is |
| --- | --- |
| `content/*.json` | All text and project data, including `climate.json` (places, seasons, figures, sources). |
| `src/data/timeline.json` | The director's cut of the home film: place and season looks, keyframes, sun, sky, callouts. |
| `src/assets/css/site.css` | One stylesheet: tokens, layout, components, themes, film styles, print. |
| `src/assets/js/boot.js`, `app.js` | Small scripts: early classes, lens state, 3D gate, posters, forms, dialogs, sound. |
| `src/assets/js/scene.js` | The three.js film module. Loaded only through the gate in `app.js`. |
| `src/assets/vendor/three.module.min.js` | Self-hosted three.js r160 and its licence. |
| `src/assets/images/posters/` | 24 WebP chapter stills (8 chapters by 3 places), 4 to 10 KB each. |
| `src/assets/audio/` | Three Opus soundscapes (optional Sound toggle), 41 to 52 KB each. |
| `src/static/sw.js` | Service worker: shell, posters and loaded tier assets; pages are never cached. |
| `home_view.py` | Builds the eight home chapters, the climate lens and the sources panel. |
| `core.py` | The parts that appear on every page: head, header, footer, dialogs, form, map, process. |
| `build.py` | Validation, every page, static files, then the safety checks. |
| `tools/make_images.py` | Responsive image widths, WebP, social cards, icons. Run it when a photo changes. |
| `tools/make_brand.py` | The SVG logo files. |
| `tools/make_posters.py` | The 8 x 3 chapter posters (Pillow). |
| `tools/make_sounds.py` | The three Opus soundscapes (needs the `av` package). |
| `docs/style.md` | Writing and format rules. |
| `docs/accessibility.md` | WCAG 2.2 AA table: criterion, test method and result. |
| `docs/design-system.md` | Tokens, type, components, lens and tiers. |
| `docs/3d-notes.md` | Scene graph, camera path, timeline, tiers, payload budgets, fallback. |
| `docs/climate-sources.md` | Every climate figure, its source, its date and its caveat. |
| `docs/revision-log.md` | Every fixed defect with before and after evidence and the test. |
| `docs/client-to-confirm.md` | Open client decisions. Nothing was changed silently. |
| `dist/` | Build output. Never edit by hand; it is rebuilt by `build.py` and the workflow. |

Header, footer and dialogs live in `core.py`, so pages cannot drift from each other. There is no
separate homepage copy of the navigation.

## The home film: A year in three places

The home page is eight scroll chapters: title, since 1996, Port Moresby (dry season, then the
monsoon arrives), Lae, Daru, built to stand, services and contact. A single three.js r160
scene shows one illustrative building from wireframe to solid massing and lets it meet three
climates. Everything the film shows is also plain HTML in the DOM. See `docs/3d-notes.md`.

- **Climate lens** (chapter 3): place tabs, "Show dry season" / "Show wet season", time of day,
  tide at Daru, Compare (split screen and two response panels). Response copy comes from
  `content/climate.json` and every panel ends "Not a promise about any one site."
- **Built to stand** (chapter 6): "Show how it is braced" highlights bracing, roof ties and
  load paths. The gentle ground shake plays only after its own press, has a Stop button, and is
  off under reduced motion.
- **Tiers and gate**: `boot.js` sets High, Medium or Low before first paint. Low is poster stills
  only. The scene loads after first paint on fast connections; slow connections, data saver and
  reduced data get the "Load the 3D tour (about 0.9 MB)" button, and the choice is remembered.
  The Display menu carries Quality, Sound, Theme, Low bandwidth and Pause animation on every page.
- **Sound**: off by default, never autoplays, starts from the Display menu Sound button, follows
  the current place. The loops are synthesised in `tools/make_sounds.py`, not field recordings.
- **Debug**: add `?debug` to the home URL for frame time, draw calls, current keyframe, place and
  season.
- **Fallback**: no JavaScript, no WebGL, reduced motion, Low quality or reduced data all show
  the eight poster chapters with the same copy, links, controls and forms.

Budgets (raw bytes, checked by `build.py`): first load 225 KB (under 300 KB), Low 383 KB (under
400 KB), Medium 1,076 KB (under 1.2 MB), High 1,109 KB (under 2.5 MB). JS is 26 KB gzipped.

## Edit the film in `timeline.json`

Open `src/data/timeline.json`:

- `places.pom|lae|daru`: sky top and horizon, fog colour and range, ground, grass, canopy and
  water colours, light colours and intensity, exposure, rain, wind, water level, vegetation.
- `seasons.dry|wet`: rain, cloud, wind, vegetation and sun multipliers, sky tint and amount.
- `keyframes`: one per chapter, in order. `t` is scroll position 0 to 1, `cam` and `look` are
  world units, `fov` is degrees, `sun.el` and `sun.az` are degrees, `rain` and `wind` are
  multipliers, `water` and `veg` are optional overrides, `sky` overrides the place sky for that
  chapter, and `callouts` lists the `data-pt` labels shown in it.

Run `python3 build.py`. The build embeds the file in `index.html` as `#cineTimeline` and copies
it to `dist/assets/data/timeline.json`. The build fails if a field is missing.

## Climate data and sources

All figures live in `content/climate.json`: each has a value, a source id and a date, and the
site labels it indicative. `docs/climate-sources.md` lists every figure, URL, date and caveat,
and the yearly re-check list. The build fails on a figure without a source or date, or on wording
that reads as a guarantee.

## Add or change a project

1. Open `content/projects.json` and copy an existing entry.
2. Fill `slug`, `title`, `type`, `location`, `client`, `status` (`current` or `completed`),
   `statusLabel` (`Completed 2010` or `In progress`), `value`, `valueConsent`, `image` and `alt`.
   Leave `valueConsent` as `false` until that client has given written consent to publish the value.
3. Put the photograph in `src/assets/images/`, then run `python3 tools/make_images.py`
   (it writes the resized JPEG and WebP files, the 1200 x 630 social card, and the icons).
4. Run `python3 build.py`. The project page, the home film's place chapter, the sheet index, the
   related projects, the map pin and the capability table all update by themselves.

Unknown fields are allowed and stay hidden: `role`, `area`, `services`, `credits`, `story`,
`hotspots`, `coords`, `checkedBy`. The project record shows one honest "More detail coming" note
instead of a row of "To be confirmed" placeholders. A story is shown only when `story.brief` is
supplied (see `content/project-story-template.md`).

## Add a photograph

- Landscape, at least 1200 px wide, JPEG. Remove location and camera metadata (the build rejects EXIF).
- Alt text names the building, type and place: `Koroboro Administration Office at Korobosea, Port Moresby`.
- Run `python3 tools/make_images.py`, then `python3 build.py`.

## Add a model or drawing to the film

Generic massing is labelled "Illustrative model, not a specific project". Supply real geometry only
if the client asks. Compress glTF with Draco or meshopt, keep the total under 1.5 MB, lazy-load
after first paint, and label illustrative models as illustrative.

## Add an insight note

1. Open `content/insights.json`. Copy an entry.
2. Fill `slug`, `title`, `summary`, `sections` (each with `h` and `p`), and optional `published`,
   `reviewed` and `sources`.
3. Run `python3 tools/make_images.py` for a new share card, then `python3 build.py`.

The build writes `insights/<slug>.html` with its own share image, Article schema and previous / next
links. Six notes are published, including three on the wet season, Lae's rainforest and Daru's low
coast.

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
- Climate figures: re-check `content/climate.json` against the list in `docs/climate-sources.md`
  once a year and update each `date`.
- Approvals and fee text: general practice only. Re-read it once a year.

## Client to confirm

The full list is in `docs/client-to-confirm.md`. In short: legal name and "Ltd", logo lettering,
name spellings (`Issac`, `Koroboro`, `Judge's`), built-value consent, public registration numbers,
insurance dates, street address, WhatsApp number, reply-time wording, custom domain and domain
email, real drawings or models for the film, sound, and the climate figures re-check. Nothing on
that list was changed silently.

## Move to a custom domain

Recommended for launch: a domain and domain email owned by Oti Architects, with the repository
under an organisation they control.

1. Set `url` in `content/site.json` to the new address and `base` to `/`.
2. In GitHub: **Settings → Pages**, add the custom domain and enable HTTPS.
3. Run `python3 build.py`. Canonicals, `sitemap.xml`, schema and `og:url` all use the new address.
4. Set up a mailbox on the domain and replace the Gmail address in `content/site.json`.

## Not built, and why

| Feature | Why it is not built |
| --- | --- |
| Project gallery with many photos | Each project has one photograph. Add photos, then the gallery pages can be filled. |
| Drawing / photo toggle | No drawings were supplied, and drawings of client buildings may be confidential. |
| Hotspot notes on photographs | The pins read `hotspots` from the project data, but no notes have been approved. |
| Testimonials and referees | Nothing renders until `content/testimonials.json` has `"approved": true` and a real, approved quote. |
| CRM or analytics | No tracking by default. Cookieless analytics only if disclosed on the privacy page. |
| Full Tok Pisin translation | No reviewed Tok Pisin copy. One footer line is kept with `lang="tpi"`. |
| Real 3D models | Generic illustrative massing only; real geometry is a client-to-confirm item. |

## Accessibility and performance notes

What the build provides:

- WCAG 2.2 AA targets: visible focus, 44 px controls, one `h1` per page, ordered headings, skip
  link, labelled form fields, `aria-live` status messages, focus trap and Esc in every dialog,
  return focus, canvas `aria-hidden`, solid panels over the scene.
- Reduced motion, Pause animation, Low quality and reduced data keep the static poster chapters.
- Service worker caches the shell, posters and loaded tier assets; pages are never cached.
- Light and dark themes follow the system until the reader chooses one.
- Photographs are lazy loaded with width and height, so nothing shifts.
- No cookies, no analytics, no third-party requests. The only external links are `wa.me`.

Not yet verified in this environment: axe-core, Pa11y, Lighthouse, NVDA, VoiceOver, TalkBack,
320 px and 400% zoom, forced colours, throttled 3G profile, a low-end Android device, and the
30 fps phone / 60 fps desktop frame goal on real GPUs. The cloud browser check ran on a
software-rendered GPU. Record the remaining results in `QA.md` before launch.

## Docs index

- `docs/style.md`: name rule, voice, formats, climate wording.
- `docs/design-system.md`: tokens, type, components, motion, lens, tiers.
- `docs/3d-notes.md`: scene graph, camera path, timeline, budgets, fallback.
- `docs/accessibility.md`: WCAG 2.2 AA table by criterion.
- `docs/climate-sources.md`: every climate figure, source, date and caveat.
- `docs/revision-log.md`: every fixed defect with before and after evidence.
- `docs/client-to-confirm.md`: open client decisions.
- `docs/audit-report.md`, `docs/changelog.md`: audit mapping and change history.
