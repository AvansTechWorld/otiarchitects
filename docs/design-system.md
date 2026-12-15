# Design system

Source of truth for colour, type, spacing, components and motion. Tokens live at the top of
`src/assets/css/site.css`.

## Concept

One bold idea: **the drawing becomes the building**. A pale-blue wireframe on a structural grid
grows into solid massing and a lit form while the sky moves from pre-dawn navy to morning and
warm dusk. Everything around it stays quiet: solid panels, one type system, one accent.

The mark (roof triangle over a ring on a broken base line) is the source of every motif: rules,
dividers, pins, section marks and the scene's brand object.

## Colour

| Token | Value | Use |
| --- | --- | --- |
| Navy | `#0A1560` | Primary text, headers, bands, dark surfaces |
| Ochre | `#B4762A` | Warm rules, marks and large accents |
| Ochre ink | `#8F5A1C` | Small ochre labels (4.5:1 on white) |
| Ochre light | `#E0A458` | Callout accents and dark-theme text on night |
| Signal blue | `#0459F1` | Graphic marks, links, drawing lines |
| Pale blue | `#A9C6FF` | Secondary text on navy, wireframe |
| Night | `#070C22` | Dark theme page and scene background |
| Mist | `#F4F5F8` | Tinted sections |
| Slate | `#4A5266` | Secondary text |
| Paper | `#FFFFFF` | Cards and panel surfaces |

Dark theme tokens are set under `html[data-theme=dark]` and
`@media (prefers-color-scheme: dark)` for readers who have not chosen a theme. Scene tokens
(`--sc-grid`, `--sc-edge`, `--sc-fill`, `--sc-glow`, `--sc-ink`) are read by three.js.

Contrast pairs are checked at build time (text 4.5:1, controls and focus 3:1). File details are
in `brand.html`.

## Type

- Display: Georgia, "Times New Roman", serif. Headings, quotations.
- Text: system-ui stack. Body, labels, controls.
- Mono: ui-monospace stack. Sheet references, metadata, step numbers.

Sentence case for body, headings, buttons and labels. No all-caps eyebrow labels. No em dashes.
Large headings stay at or above -0.025em tracking.

## Space and shape

- Spacing scale `--s1` to `--s7` (0.5rem to 6rem).
- Container `--w` 1120px with fluid gutter `--gut`.
- Corners are 2px. Borders are 1.5px to 2px. Hairlines are `--line`.
- Primary targets are at least 44px on touch.

## Components

- **Header**: sticky; brand, primary nav, "Book a scoping call" (secondary), "Start a project"
  (primary), Display menu (Theme, Low bandwidth, Pause animation, Quality, Sound), phone on desktop.
- **Footer**: one everywhere. Brand, contact block, grouped nav (Company, Work, Resources,
  Legal), Back to top, copyright, Tok Pisin line (`lang="tpi"`), source credit.
- **Buttons**: `.btn` primary, `.btn.line` secondary, `.btn.out` fallback send options.
- **Cards**: project card with clipped photo, status tag, title, location.
- **Panels**: `.cine-panel` solid or 94% opaque surface over the scene; never text directly on
  the canvas.
- **Callouts**: HTML elements projected from 3D anchors, shown only for the active chapter and
  only when the scene is running. All are `aria-hidden` duplicates of DOM content.
- **Dialogs**: one native `<dialog>` for the enquiry form and one for the scoping call; focus is
  moved in, Escape closes and returns focus.

## Motion

Motion is progressive enhancement. `@media (prefers-reduced-motion: reduce)` removes
animation and transitions unless the reader explicitly turns motion on. The Pause animation
control sets `.rmx` and persists the choice. Motion never hides content.

## Voice

Plain, confident, sentence case. Short sentences. Active voice. No filler, no invented facts.
Company name is `Oti Architects` everywhere; `Oti Architects Ltd` only on legal, privacy and
capability pages. See `docs/style.md`.

## v13 additions: the film, the lens and the tiers

- **Film chapters.** Eight chapters on the home page, one idea per chapter: title, since 1996,
  Port Moresby (with the monsoon turn), Lae, Daru, built to stand, services, contact. The film
  is driven by `src/data/timeline.json`; see `docs/3d-notes.md`.
- **Climate lens** (chapter 3 panel): `.lens` with `.lbtn` buttons (`aria-pressed`), labelled
  range inputs with `<output>` text values, a checkbox and a select for Compare. Active choice
  uses the navy fill in the light theme and the pale fill in the dark theme; both keep 4.5:1 or
  better text contrast. `.lens-resp` panels have an ochre left rule and end with the promise line.
- **Scene palette** (kept inside the scene, never used for UI text): dry-grass gold, laterite
  earth, forest green, lagoon teal and monsoon slate. Brand tokens stay for the interface.
- **Brand tokens and type.** Navy `#0A1560`, ochre `#B4762A`, night `#070C22`, signal blue
  `#0459F1`, pale blue `#A9C6FF`, mist `#F4F5F8`, slate `#4A5266`. Georgia for display, system
  sans for text, light and dark themes. Wordmark and labels read in sentence case, never all caps.
- **Sound** lives in the Display menu only, as a text button that reads "Sound off" or "Sound on".
- **Quality** is a labelled native select: Auto (detected), High, Medium, Low: stills only.
- **Debug overlay** (`?debug`): small monospace panel, dark translucent surface, `aria-hidden`.
- **Posters**: 24 WebP stills (8 chapters by 3 places) in `src/assets/images/posters/`.
