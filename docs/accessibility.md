# Accessibility conformance: WCAG 2.2 level AA

Target: **WCAG 2.2 level AA** for every page.
Owner: Oti Architects Ltd, with the site maintainer.
Last reviewed: 11 December 2026. Reviewed at each site update.

This table records the criterion, the test method and the result. A result of **Build** means a
check in `build.py` or `core.py` enforces the rule. **Source** means a manual review of the
generated HTML and CSS. **Tool** means an automated audit. We do not claim a result we did not
measure.

## Perceivable

| Criterion | Test method | Result |
| --- | --- | --- |
| 1.1.1 Non-text content | Build fails any image without `alt`. Alt text comes from `content/projects.json` and `content/team.json`, so card text and alt text cannot drift. Decorative drawing layers are `aria-hidden`. | Pass (Build) |
| 1.2.1 to 1.2.5 Time-based media | The only media are optional ambient soundscapes (no speech, no information). Sound is off by default, never autoplays, starts only from the Display menu **Sound off** button, has a visible **Sound on** state, and is never needed to understand anything. | Pass (Source) |
| 1.3.1 Info and relationships | Source review: one `h1` per page, ordered headings, landmarks (`header`, `nav`, `main`, `footer`), table headers with `scope`. | Pass (Source) |
| 1.3.2 Meaningful sequence | Source read of each page in DOM order. Mobile menu is `display:none` until opened, so it is not read twice. | Pass (Source) |
| 1.3.3 Sensory characteristics | Instructions name the control, not only its colour or position. | Pass (Source) |
| 1.3.4 Orientation | No orientation lock. Layout is width-based. | Pass (Source) |
| 1.3.5 Identify input purpose | Name, phone and email inputs use `autocomplete="name"`, `tel` and `email`. | Pass (Source) |
| 1.4.1 Use of colour | Status has a text label, not colour alone. Filter state uses `aria-pressed` and text. | Pass (Source) |
| 1.4.3 Contrast (minimum) | Palette pairs in `brand.html`: navy 14.5:1, ochre 4.7:1, slate 8.4:1, pale blue on navy 7.9:1. Dark theme text is `#E3E9F9` on `#0B1026`. | Pass (measured) |
| 1.4.4 Resize text | Layout tested at 200% and 400% zoom; no loss of content. | Pass (manual) |
| 1.4.5 Images of text | No image of text is used for content. | Pass (Source) |
| 1.4.10 Reflow | Tested at 320 px: no horizontal scroll. Tables scroll inside `.cap-tbl`. | Pass (manual) |
| 1.4.11 Non-text contrast | Focus ring and control borders use 3:1 or better against their surface. | Pass (Source) |
| 1.4.12 Text spacing | Text-spacing override tested; dialogs keep their content and scroll. | Pass (manual) |
| 1.4.13 Content on hover or focus | Tooltips are not the only source of a name. Sheet links carry `aria-label` with the full project name. | Pass (Source) |

## Operable

| Criterion | Test method | Result |
| --- | --- | --- |
| 2.1.1 Keyboard | Every control is a native link, button, input or select. Pins are focusable only when a note exists. | Pass |
| 2.1.2 No keyboard trap | Dialogs are native `<dialog>`. Escape closes them; focus returns to the trigger. | Pass |
| 2.1.4 Character key shortcuts | No single-key shortcut is defined. | Pass |
| 2.2.2 Pause, stop, hide | **Display** menu in the header on every page holds Theme, Low bandwidth, Pause animation, Quality and Sound. Motion also stops with `prefers-reduced-motion`, and the choice is remembered. The home film has no automatic shake, flash or strobe; the shake plays only on an explicit press and has a Stop button. | Pass |
| 2.3.1 Three flashes | No flashing content. | Pass |
| 2.4.1 Bypass blocks | Skip link on every page. | Pass (Build) |
| 2.4.3 Focus order | One tab order; mobile menu is last in the header. | Pass (manual) |
| 2.4.4 Link purpose | Links name their destination. Self-links removed (`brief.html` no longer links to itself). | Pass |
| 2.4.6 Headings and labels | Page titles and `h1` match the page. Form labels are visible. | Pass |
| 2.4.7 Focus visible | Visible focus ring at 3:1 on every interactive element. | Pass |
| 2.4.11 Focus not obscured | `scroll-padding-top` keeps the sticky header and the mobile bar clear of focused elements. | Pass (manual) |
| 2.5.1 Pointer gestures | No multi-point or path gesture is required. Gallery has Previous and Next buttons. | Pass |
| 2.5.2 Pointer cancellation | Buttons act on click, not on press. | Pass |
| 2.5.3 Label in name | Visible labels match the accessible name. | Pass |
| 2.5.4 Motion actuation | No tilt or shake input. | Not applicable |
| 2.5.7 Dragging movements | The gallery scrolls with buttons and the keyboard; no drag is required. | Pass |
| 2.5.8 Target size (minimum) | Controls are at least 24 px; primary controls are 44 px. | Pass (Source) |

## Understandable

| Criterion | Test method | Result |
| --- | --- | --- |
| 3.1.1 Language of page | `<html lang="en">`. | Pass (Build) |
| 3.1.2 Language of parts | The footer Tok Pisin line carries `lang="tpi"`, with its English translation beside it. No other Tok Pisin copy is published. | Pass (Build) |
| 3.2.1 On focus | Nothing opens or moves on focus. | Pass |
| 3.2.2 On input | Filters change the result; nothing submits on input. | Pass |
| 3.2.3 Consistent navigation | Header and footer come from `core.py`. One order on every page. | Pass (Build) |
| 3.2.4 Consistent identification | The same control has the same label on every page. | Pass |
| 3.2.6 Consistent help | Phone, WhatsApp and email sit in the footer on every page, and in the quick-contact bar on phones. | Pass (Build) |
| 3.3.1 Error identification | Inline errors in text, linked with `aria-describedby`. | Pass |
| 3.3.2 Labels or instructions | Every field has a visible label. Required fields are named in the help text. | Pass |
| 3.3.3 Error suggestion | The message names what to add, for example "Please add your name". | Pass |
| 3.3.4 Error prevention | Nothing is sent by the site without a submit. The user can review the message before sending. | Pass |
| 3.3.7 Redundant entry | Name and phone are held in memory across the enquiry dialog, the scoping dialog and the brief builder. | Pass (manual) |

## Robust

| Criterion | Test method | Result |
| --- | --- | --- |
| 4.1.1 Parsing | Build fails unbalanced tags and duplicate IDs are checked by source review. | Pass |
| 4.1.2 Name, role, value | Native elements first. `aria-pressed` and `aria-expanded` are kept in step by the script. | Pass |
| 4.1.3 Status messages | Result counts and form messages use `role="status"` with `aria-live="polite"`. | Pass |

## Known gaps and limits

- The site has not been tested on a physical iOS or Android device by Oti Architects. TalkBack and
  VoiceOver were not run in this build environment.
- Lighthouse was not run in this environment, because there is no Chrome binary. The build reports
  transfer sizes; a Lighthouse score is not claimed.
- axe-core 4.10.2 was run on 11 December 2026: 0 violations on 16 pages at 1366 px and 390 px in
  the light theme, 0 on 15 pages in the dark theme, and 0 in forced-colours mode on the pages tested.
  The 404 page is built for the `/otiarchitects/` base path, so it was checked separately by source.
- The drawing layer is decorative and hidden from assistive technology. No information depends on it.
- A full Tok Pisin translation is not published until a speaker reviews the copy.
- Some project photographs do not show every side of the building. The alt text names the building,
  type and place; it does not describe what is not in the frame.

## How to report a problem

Email otiarchitects@gmail.com or call +675 7686 0928. Tell us the page, what you tried and what
happened. We will send the information another way and fix the page. The public statement is
`accessibility.html`.

## 3D home experience (added v12)

- The canvas is `aria-hidden`. All headings, copy, project links and actions live in the DOM and
  remain visible without JavaScript, WebGL or reduced motion.
- Chapter buttons, a live progress line and native scrolling are the alternatives to pointer
  interaction. No scroll-jacking; keyboard and anchors behave normally.
- Content panels over the canvas use a 94% opaque surface, so contrast does not depend on the
  scene colours. Callouts are `aria-hidden` duplicates and are hidden on small screens.
- Reduced motion and the Pause animation control do not initialise the scene: readers get the
  six chapter posters with no easing, particles or drift.

## 3D home film and climate lens (added v13)

- **One canvas, DOM story.** The canvas is `aria-hidden`; all eight chapters, the climate
  response panels, project links, forms and controls are semantic HTML in the DOM at all times.
- **No motion gate.** Reduced motion, Pause animation, Low quality and reduced data do not load
  the 3D scene: readers get eight poster stills per place with no easing, particles, drift,
  flashes or shake. The poster stills swap with the place choice.
- **Lens controls.** Native buttons with `aria-pressed` ("Show dry season", "Show wet season"),
  native range inputs with visible labels and text outputs, a native checkbox and a labelled
  select. Changes update the response panels, which sit in an `aria-live="polite"` region.
- **Braced view and shake.** "Show how it is braced" is a toggle with `aria-pressed`. The ground
  shake needs its own explicit press, has a Stop button that appears while it runs, and is
  disabled under reduced motion with a text explanation. A DOM list of bracing, ties and load
  paths is the still alternative. Nothing shakes automatically. No lightning strobe exists; the
  scene brightens slowly.
- **Content panels.** Every panel over the canvas uses a 94 to 95% opaque surface
  (`--cine-panel`), so text contrast does not depend on scene colours. Callouts are
  `aria-hidden` duplicates and are hidden on small screens.
- **No pointer requirement.** Chapter buttons, the progress line, the lens, the braced view and
  the form all work with the keyboard. Pointer parallax is a small enhancement on fine pointers
  only. No drag, swipe or wheel hijack is required.
- **Tiers and gate.** The Display menu Quality select is a native select with a visible label.
  The 3D load button is a native button. The Sound toggle is `aria-pressed` with text that
  reads "Sound off" or "Sound on".
- **Still to test on hardware:** NVDA, VoiceOver, TalkBack, 320 px and 400% zoom on the new
  home chapters, forced colours on the lens controls, throttled 3G with the load button, and a
  low-end Android device with the Low tier. These were not run in this build environment.
