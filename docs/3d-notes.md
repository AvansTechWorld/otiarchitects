# 3D notes

The home page is one scroll-driven film: **A year in three places**. A single illustrative
building goes from wireframe to solid massing and meets three climates: Port Moresby, Lae and
Daru. Everything the film shows also exists as plain HTML in the DOM. The canvas is
`aria-hidden`.

## Engine

- three.js **r160** (0.160.0), MIT licence, pinned and self-hosted in
  `src/assets/vendor/three.module.min.js` (copied to `dist/assets/vendor/`). No CDN, no other
  3D dependency, no remote assets.
- `src/assets/js/scene.js` is an ES module on the home page only. It is **not** a static script
  tag: `app.js` loads it only when the connection and quality gate allows, or when the reader
  presses **Load the 3D tour (about 0.9 MB)**. The choice is remembered in `localStorage`
  (`oti-3d`).
- The scene code is counted in the 60 KB gzipped JavaScript budget. The engine is separate
  (`three.LICENSE.txt` ships beside it).

## Director's cut: `src/data/timeline.json`

The film is data, not hard-coded JavaScript. `timeline.json` holds:

- `places` (`pom`, `lae`, `daru`): sky top and horizon, fog colour and range, ground, grass,
  canopy and water colours, hemisphere and sun colours and intensity, exposure, rain, wind,
  water level, vegetation amount, cloud and mist amounts.
- `seasons` (`dry`, `wet`): rain, cloud, wind, vegetation multipliers, sun multiplier, sky tint
  and tint amount.
- `keyframes` (8, one per chapter): scroll position `t`, camera position `cam`, look-at `look`,
  focal angle `fov`, sun elevation and azimuth `sun`, rain and wind multipliers, optional
  `water` and `veg` overrides, optional `sky` override (hero night, since dawn, contact dusk),
  and the active `callouts`.

To change the film, edit `src/data/timeline.json` and run `python3 build.py`. The build embeds
the file as `#cineTimeline` in `index.html` (no extra request) and copies it to
`dist/assets/data/timeline.json` for reference. The build fails if a keyframe is missing a
field or if any place or season look is missing.

## Chapters and DOM contract

Each chapter is a `<section class="cine-ch" data-chapter="0..7" data-name="...">` with a real
heading, body copy, a WebP poster and its own links and controls. `data-place` and
`data-season` tell the scroll handler which look belongs to the chapter.

| # | id | Chapter | Place / season |
| --- | --- | --- | --- |
| 1 | `ch-hero` | Title. Pre-dawn wireframe on a drawn grid, brand mark facing the camera, sunrise. | Port Moresby / dry (night sky override) |
| 2 | `ch-since` | Since 1996. Dimension lines and proof strip from data. | Port Moresby / dry (dawn sky override) |
| 3 | `ch-pom` | Port Moresby. Dry season, then the monsoon arrives. Climate lens. | Port Moresby / dry, flips to wet at 55% of the chapter |
| 4 | `ch-lae` | Lae. Down into rainforest light. | Lae / wet |
| 5 | `ch-daru` | Daru. Pull out over the tidal flats. Tide slider. | Daru / wet (dry also available in the lens) |
| 6 | `ch-brace` | Built to stand. Braced view and gentle ground shake. | keeps the current place |
| 7 | `ch-services` | From first sketch to handover. Seven lit stages. | keeps the current place |
| 8 | `ch-contact` | Contact. Slow dusk pull-back and the enquiry form. | keeps the current place (dusk sky override) |

Chapter buttons and a live progress line (`#cinePos`) work without WebGL or the 3D engine;
they are implemented in `app.js`. Chapter progress is measured from the real chapter
sections, so chapters of different heights stay in step with the film. No scroll-jacking:
native scrolling drives progress, and Page Up, Page Down, Home, End, Tab and anchors behave
normally.

3D labels are `aria-hidden` duplicates (`.cine-callout`, `.cine-proj`) and are shown only in
the active chapter and only for the active place. Project labels appear for the project under
the pointer or keyboard focus.

## The climate lens

`app.js` owns one state object (`window.otiCine`) and dispatches `cine:state` on `document`.
`scene.js` listens and re-lights on the spot. The DOM controls are native buttons, a checkbox,
a select and two range inputs with visible labels and text values:

- **Place** tabs: Port Moresby, Lae, Daru.
- **Season** buttons: "Show dry season", "Show wet season".
- **Time of day** range 6:00 to 18:00, default 12:00. It shifts the keyframe sun elevation
  along a near-equatorial arc and turns the azimuth. It is not a temperate sun path.
- **Tide at Daru** slider, 0 to 100, default 45 (mid tide). It moves the water plane for Daru.
- **Compare** checkbox and second place. The scene renders two scissor viewports side by side
  and the response panel splits in two. The default second place is always a different place.
- Every "How the building responds" panel is written from `content/climate.json` and ends
  "Not a promise about any one site."

Scroll sets the place and season for the current chapter unless the reader has chosen by hand.
With Low quality, reduced motion or no WebGL, the lens still updates the response panels and
swaps the chapter poster stills (per chapter and place).

## Built to stand

`#braceBtn` toggles the braced view: the scene fades in X bracing on front and back elevations,
roof ties and load-path arrows. `#shakeBtn` turns on a gentle camera shake (about 3 cm of
movement). Shaking is off until that explicit press, the button is `aria-pressed`, and
`#shakeStop` appears while it runs. With reduced motion the 3D scene is not loaded, the shake
button is disabled, and the chapter poster plus the DOM list give the still alternative.
The film never shakes or flashes on its own. There is no lightning strobe.

## Scene graph (draw calls measured in the browser at 19 to 23 per viewport)

| Object | Geometry | Draw calls |
| --- | --- | --- |
| Sky dome | one sphere with vertex colours (gradient per look) | 1 |
| Sun glow | one additive sprite, High tier only | 1 |
| Ground | one circle, `MeshStandardMaterial` | 1 |
| Structural grid | one `LineSegments` | 1 |
| Building | plinth, body and gable roof prism solids plus edge lines | 9 |
| Columns | six instanced cylinders | 1 |
| Brand mark | triangle line, ring torus, broken base line | 3 |
| Bracing and ties | one `LineSegments`, visible only when asked | 1 |
| Trees | two `InstancedMesh` (trunks, canopies), 16 to 30 trees, canopy sways in a vertex shader | 2 |
| Grass | one `InstancedMesh` of crossed blades, 170 to 340, vertex sway | 1 |
| Water | one plane, 64 px canvas normal map scrolled over time, Daru only | 1 |
| Rain | one `Points` cloud, 320 to 620 points | 1 |
| Project massing | one `InstancedMesh` of 12 blocks, only the active place's blocks on the row | 1 |
| Service stages | seven thin boxes, lit in order in chapter 7 | 7 |

No real-time shadows anywhere: `renderer.shadowMap.enabled = false`, no shadow maps are
requested. Total is under 25 draw calls single view and under 50 in Compare, under the 100
budget. Framing, vignette and film grain are CSS overlays over the canvas; the grain is
hidden under reduced motion, Low bandwidth and Low quality.

High-tier extras only: an additive sun glow sprite and ACES filmic tone mapping. There is no
bloom pass, no lens flare and no post-processing library.

## Quality tiers and payload budgets

`boot.js` sets `html.q-high`, `q-medium` or `q-low` before first paint from
`localStorage.oti-quality` (`auto`, `high`, `medium`, `low`) or from device signals: data saver
or `prefers-reduced-data` or a low-memory/low-core phone gives Low; a coarse pointer or narrow
screen gives Medium; desktop gives High. The Display menu on every page has a Quality select.

| Tier | What loads | Budget | Measured |
| --- | --- | --- | --- |
| First page load (HTML, CSS, boot, app, hero poster, logo, manifest) | always | under 300 KB | 225 KB |
| Low | stills only: no three.js, no `scene.js`; posters per chapter and place, gentle scroll parallax | under 400 KB | 383 KB |
| Medium | first load + posters + three.js + `scene.js` + timeline; antialias off, pixel ratio cap 1.5, fewer instances | under 1.2 MB | 1,076 KB |
| High | Medium with full instance counts, pixel ratio cap 2, antialias, sun glow | under 2.5 MB | 1,109 KB |

Budgets are raw bytes, checked by `build.py`, so they are conservative against gzip transfer.

3D gate (`app.js`): the scene never loads automatically when quality is Low, motion is
reduced or paused, `saveData` or `prefers-reduced-data` is set, or the connection reports
2G or 3G. Those visitors get the **Load the 3D tour (about 0.9 MB)** button and the page
remembers their choice. On fast connections the module loads after `load` and first
contentful paint.

Rendering rules in `scene.js`:

- One canvas, one `requestAnimationFrame` loop. The loop stops when the tab is hidden and
  when nothing is changing (camera settled, rain, water, tree sway and stage lighting idle).
  Animation time advances only for 2.6 s after the last scroll, pointer, key or state change,
  so the scene is still when the reader stops.
- Pixel ratio capped at 2 on High and 1.5 on Medium/Low. An exponential frame-time average
  above 20 ms for a sustained period lowers the pixel ratio in 0.25 steps to 1, then trims
  grass and rain counts. Low bandwidth caps ratio at 1.
- Compare mode renders two viewports with `setScissorTest`.

## Sound

`tools/make_sounds.py` synthesises three 14-second loops as Opus in Ogg (Port Moresby: wind
and cicadas; Lae: rain on roofing; Daru: tide and birds). Each is 41 to 52 KB, under the
150 KB limit. They are not field recordings. Sound is off by default, never autoplays, and
starts only from the **Sound off** button in the Display menu; the button reads **Sound on**
while playing. The loop follows the current place. Sound is never needed to understand
anything.

## Debug overlay

Add `?debug` to the home URL. A small monospace panel shows frame time in ms, draw calls for
the last frame, the current keyframe and chapter progress, place and season, pixel ratio and
frames per second. It is `aria-hidden` and pointer-events none.

## Fallback behaviour

1. No JavaScript: the posters, chapters, links and forms are plain HTML.
2. No WebGL, three.js failure, or an exception in `init()`: `fallback()` removes `has3d`, the
   canvas pin is hidden by CSS, and the chapters show their posters. This is the designed
   page, not an error.
3. `webglcontextlost`: handled with `preventDefault`, the page falls back to posters.
   `webglcontextrestored` reloads the page once.
4. Reduced motion or Pause animation (`.rmx`): `scene.js` is not loaded, the pin is hidden and
   the eight poster chapters stack as a complete static page. No particles, drift, shake or
   flashes.
5. Low quality or reduced data: poster stills only, with a gentle scroll parallax that stops
   under reduced motion.
6. Service worker (`sw.js`): caches the shell, the eight default posters and any loaded tier
   assets (CSS, app, scene module, three.js, timeline, sound) on demand. Pages are never
   cached; navigations are network first with `offline.html` as the fallback.

Posters are procedural stills for eight chapters by three places, generated with
`python3 tools/make_posters.py` into `src/assets/images/posters/ch-{1..8}-{pom|lae|daru}.webp`.
Each is 4 to 10 KB, under the 60 KB limit, 1200 x 630.

## Real models

Generic massing is labelled "Illustrative model, not a specific project" on the page. If the
client supplies drawings or glTF models, compress with Draco or meshopt, keep the total under
1.5 MB, lazy-load after first paint, and never label an illustrative model as a project
design.
