# Project story template

Copy this into the project entry in `content/projects.json`. Use three sentences and no more.
Send it to OTI Architects for approval before publishing. If they have not approved it, leave
the `story` object out: the page then shows no story at all, which is better than an invented one.

```json
"story": {
  "brief": "What the client asked for, in one sentence.",
  "response": "What the practice designed or managed, in one sentence.",
  "outcome": "What exists now or what stage it reached, in one sentence."
}
```

Rules:

- No dimensions, costs or dates that are not in the project record.
- No claims about awards, sustainability ratings or client satisfaction.
- No names of people who have not agreed to be named.

## Photograph notes (hotspots)

Optional. Each note appears as a numbered pin on the lead photograph. Coordinates are in the
photograph's own 1000 x 560 space (x from the left, y from the top). Add notes only when the
client has written them.

```json
"hotspots": [
  { "x": 420, "y": 260, "label": "Entrance canopy", "note": "Text approved by the client." }
]
```
