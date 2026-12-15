# Oti Architects style guide

One page. Follow it for every edit to `content/*.json` and every page in `build.py`.

## Voice

- Short sentences. One idea each. Active voice.
- Say what the firm does, then what the client does next. No adjectives that cannot be checked.
- Never invent a fact. If a fact is not confirmed, leave it out or write `To be confirmed`. The build fails on guessed values in the project record.
- No em dashes. Use a full stop, a comma or a colon.

## Letter case

- Sentence case for body copy, headings, buttons and labels.
- Title case for proper nouns and project names: `Western Province National Court House`, `Workers Mutual Centre`, `Lae Biscuit Co. Factory, Lae`.
- Company: `Oti Architects` in display text. Never `OTI`, `Oti architects` or `OTI Architects`.
- `Oti Architects Ltd` is the legal entity. It appears only on the legal notice, privacy, capability statement and copyright line. The build fails if it appears on any other page.

## Numbers and units

- Always numerals, even under ten in data: `7 services`, `3 related projects`.
- Thousands with a comma: `2,400 m2`.
- Currency: `PGK 10.0m`, `PGK 500,000`. A space after `PGK`, `m` for million, one decimal for millions.
- Area: `m2` (not m²) in body copy and data.
- Percentages: `100%`, no space.
- Dates: `Dec 2026` for a month and year, `2010` for a year, `8 February 1996` when the day matters. Never `12/2026`.
- Phone: `+675 7686 0928`. Dial link: `tel:+67576860928`.
- Hours: `Mon to Fri, 8:00 am to 5:00 pm`.
- Years in practice: computed from the founding year, never typed as a fixed number.

## Status words

Use only these three:

- `Completed 2010` (year of completion)
- `In progress` (on site now, no year)
- `Upcoming` (commissioned, not started)

## Legal and professional terms

- `registered architect`, `registered practice`, `PNG Board of Architects`, `PNG Institute of Architects`.
- `Indicative` for any range. `Fixed fee` only for a fee agreed in writing.
- Approvals text ends with a prompt to confirm with the authority.

## Drawing-sheet language

- Sheet numbers: `P-01 of 12`.
- Scale note: `Not to scale` once per sheet, never as a repeating table cell.
- `Checked` appears only when the client confirms who checked the sheet.
- Annotation notes describe the drawing, not the design: `Level 00.00`, `Site datum`, `North point`.

## Tok Pisin

- One Tok Pisin line is kept in the footer: `Kam toktok wantaim mipela. Come and talk with us.`
  It carries `lang="tpi"` and its English translation beside it.
- New Tok Pisin copy is marked **for client review** in the changelog and is not published until a Tok Pisin speaker confirms it.

## Brand and 3D

- The company name is `Oti Architects` in all text and alt text. Never `OTI`.
- No all-caps eyebrow labels. No arrows on buttons. Primary CTA: `Start a project`. Secondary: `Book a scoping call`.
- 3D models are labelled `Illustrative model` unless the client supplies real geometry or drawings.
- See `docs/design-system.md` for colour, type and components, and `docs/3d-notes.md` for the scene.

## Climate and structure wording

- Every climate figure is labelled **Indicative** and has a source and date in
  `content/climate.json`. See `docs/climate-sources.md`.
- Every "How the building responds" panel ends with: `Not a promise about any one site.`
- Write structure as general principles ("checked by a structural engineer and approved under
  applicable PNG regulations"). Never write guarantee, guaranteed, flood-proof, earthquake-proof,
  cyclone-proof or "will never flood". The build fails on those words in climate copy.
- Controls say what they will do: "Show dry season", "Show wet season", "Show how it is braced",
  "Show gentle ground shake", "Stop the shake", "Load the 3D tour (about 0.9 MB)".
- Every generic model is labelled "Illustrative model, not a specific project".
