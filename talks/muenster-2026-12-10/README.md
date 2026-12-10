# Münster talk, 10 Dec 2026

*Small agents, traceable science: from everyday workflows to an ontology of cosmology*

**Live:** <https://www.santicasas.space/agentic-tools/>

This is a static SlideHouse (reveal.js) deck: `index.html` plus `img/` and `lib/`.
It needs no build step, so GitHub Pages serves the directory as-is via
`.github/workflows/pages.yml`, which publishes only this folder.

## Editing

```bash
slidehouse --decks-dir talks/muenster-2026-12-10   # pick the deck from the list
```

`index.html` is the source of truth. Every title, text column, image and caption
is its own `.sl-block` on a 1280x720 canvas. Speaker notes live in
`<aside class="notes">` (press `S` in the presenter view). Export the PDF from
SlideHouse, not by hand.

`lib/` is the reveal.js / Slides.com offline runtime copied from the SlideHouse
example deck; see SlideHouse's `THIRD_PARTY_NOTICES.md` for its licences.

## Archive

[`../archive/muenster-2026-12-10-src/`](../archive/muenster-2026-12-10-src/) holds
the frozen Marp version (`slides.md`, `slides.html`, `slides.pdf`), the one-time
`build_slidehouse.py` / `layout_pass.py` / `fit.json` import that generated this
deck, the `DEMO-RUNBOOK.md` timing/fallback notes, the HiRSE source notes, the
original space-named screenshots and `.slidehouse-backups/`. None of it is
published. Do not re-run the import scripts: they overwrite `index.html` and
discard every edit made since.

## Talk flow

69 `<section>` elements, 42 horizontal stops, with vertical detail for setup
and demo steps. The deck covers OpenCode setup, skills, Hermes/Matrix, GitHub
CLI and provenance tooling, then F(AI)²R, agent-native research records and the
closing ontology section. See the archived runbook for timing, rehearsal
requirements and fallbacks.

A 10 Dec trim removed the HiRSE service-access slides, the Blablador model
catalogue, "Plan and Build", "Failure modes", "Keeping an agent in its box",
"Hermes in five commands", the three part dividers and the "Tools and links"
take-home slide. The untrimmed deck, as of just before that edit, is archived as
[`index-before-2026-12-10-edits.html`](../archive/muenster-2026-12-10-src/index-before-2026-12-10-edits.html).
