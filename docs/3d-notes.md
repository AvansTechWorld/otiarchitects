# 3D notes

The home page carries one continuous scene: the drawing becomes the building.
Everything the scene shows is also in the HTML. The canvas is `aria-hidden`.

## Engine

- three.js **r160** (0.160.0), MIT licence, pinned and self-hosted in `src/assets/vendor/three.module.min.js`
  (copied to `dist/assets/vendor/`). No CDN, no other 3D dependency.
- `src/assets/js/scene.js` is a deferred ES module on `index.html` only. It starts after
  `window.load` and first contentful paint, never before.
- The scene code is counted in the 60 KB gzipped JavaScript budget. The engine is separate
  (`three.LICENSE.txt` ships beside it).

## Scene graph

| Object | Geometry | Draw calls |
| --- | --- | --- |
| Structural grid | one `LineSegments` | 1 |
| Wire building, roof, plinth | three `EdgesGeometry` line sets plus overhang lines | 5 |
| Solid massing | three `MeshStandardMaterial` boxes, opacity 0 to 1 in chapter 1 | 3 |
| Brand mark | triangle line, ring torus, broken base line, floating at y 7.4 | 3 |
| Seven service stages | seven thin boxes; the active stage lights in order (chapter 5) | 7 |
| Twelve project models | one `InstancedMesh` (one draw call), block massing only | 1 |
| Rain | one `Points` cloud, 420 points, chapter 4 only | 1 |
| Ventilation arrows | one `LineSegments`, chapter 4 only | 1 |

Total is about 23 draw calls, under the 100 budget. No shadows are rendered.

## Camera path

- One `CatmullRomCurve3` (`camCurve`) of 12 points, two per chapter boundary, plus a matching
  look-at curve. Native scroll sets `overall` from 0 to 1; the camera lerps toward the curve
  point with damping (factor 0.085). No wheel hijacking and no scroll-jacking.
- Sun angle and intensity follow scroll. Sky and fog colour move through six stops:
  pre-dawn navy, first light, morning, pale rain sky, warm afternoon, dusk.
- Pointer parallax runs on fine pointers only, is small (0.9 world units), and is off for
  reduced motion.

## Chapters and DOM contract

Each chapter is a `<section class="cine-ch" data-chapter="0..5">` with a real heading, body copy,
a poster image and its own links and actions. Chapter navigation buttons and a live progress
line (`#cinePos`) sit above the chapters. Chapter 3 lists all 12 projects as links with name,
location, status and year. `3D labels are aria-hidden duplicates` (`[data-pt]`, `.cine-proj`).

## Live theming and preferences

- Grid, edge, fill, glow and ink colours come from CSS custom properties
  (`--sc-grid`, `--sc-edge`, `--sc-fill`, `--sc-glow`, `--sc-ink`). `MutationObserver` on
  `data-theme` and `class` recolours the scene live when the Display theme or Low bandwidth
  control changes.
- Low bandwidth: pixel ratio capped at 1 and antialias off (chosen at init; toggling Low
  bandwidth updates the pixel ratio). Images use the small source.
- Reduced motion or the Pause animation control (`.rmx`): `scene.js` does not initialise.
  The six posters stay visible and the chapters stack as a complete static page.
- The loop stops when the tab is hidden and renders only while scroll, pointer, camera easing,
  rain or stage lighting is changing.

## Fallback behaviour

1. No JavaScript: the posters, chapters, links and forms are plain HTML.
2. No WebGL, three.js failure, or an exception in `init()`: `fallback()` removes `has3d` and
   adds `no3d`; posters stay visible. This is the designed page, not an error.
3. `webglcontextlost`: handled with `preventDefault`, the page falls back to posters.
   `webglcontextrestored` reloads the page once.
4. Reduced motion, or a machine that prefers reduced data, gets the same static layout.

Posters are procedural line drawings (illustrative models only), generated with
`python3 tools/make_posters.py` into `src/assets/images/posters/ch-1..6.jpg`.

## Real models

Generic massing is labelled "Illustrative model" on the page. If the client supplies drawings
or glTF models, compress with Draco or meshopt, keep the total under 1.5 MB, and lazy-load
after first paint. Do not label an illustrative model as a project design.
