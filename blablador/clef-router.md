# Asking Clef which model to use

A reusable pair: `models.json` knows what each Blablador model is for, `clef-router.py`
turns that into a `/v1/systemone` request so `alias-clef` can pick one for a task you
describe in a sentence. Nothing here depends on the rest of this repository — copy the
two files anywhere.

| File | Role |
|---|---|
| `models.json` | the catalogue: 44 models, every id, context, licence, gated flag, use-for and skip-if |
| `clef-router.py` | renders the catalogue into Clef's `state`, builds the questions, optionally POSTs |
| `models-summary.md` | the same material for humans, with the routing rules in prose |
| `clef-answers.md` | the first run, with commentary and one wrong answer as a case study |

## Quick start

```bash
export BLABLADOR_API_KEY=...   # only needed for --send and --check

python3 blablador/clef-router.py "Refactor 40 Python files, keep imports consistent" --send
```

That is the whole interface: give the task, get a model. Every model in `models.json`
is a candidate.

Optional:

| Flag | Effect |
|---|---|
| `--constraints "..."` | budget, licence, language, context size, latency |
| `--tag coding` | restrict the field to models carrying a tag (repeatable) |
| `--candidates a,b,c` | narrow the field yourself, skips the group stage |
| `--no-licence` | drop the licence question |
| `--ask-stability` | also ask Clef about hardcoding safety (the catalogue already knows) |
| `--raw` | print the whole response instead of a summary |
| `--models <path>` | use another catalogue |
| `--check` | diff the catalogue against live `/v1/models` |

## Why two calls

The service rejects more than 26 options in one question: `at most 26 options for this
model`. The catalogue has 44 models, so the script routes in stages, and the staging is
where most of the design lives.

**Each model carries an ordered `tags` list.** The first tag is a capability from a
closed vocabulary of twenty (`coding`, `frontier`, `long-context`, `european`, `ocr`,
`retrieval`, …). `route_groups` in the catalogue coarsens those twenty tags into the ten
groups Clef chooses between: general, coding, frontier, reasoning, long-context,
european, retrieval, media, specialists, molecular. No group is wider than eight models.

```
group: coding  (coding 68.7%, frontier 4.6%, specialists 4.3%, general 4.2%, ...)
  -> 11 candidates: coding + runner-up frontier (3) + 2 fallback(s)

pick: alias-code  (alias-code 50.6%, alias-deepseek-v41-flash-booster 20.6%, ...)
catalogue: stability=stable, licence=open weights, not gated, context=262144
```

Three rules guard the second stage, all of them learned from watching it fail:

1. **A group pick is not a model pick.** The winning group, the runner-up group and the
   general fallbacks (`alias-large`, `alias-fast`) all go into the final question, so a
   group that was close can still be rejected one level down.
2. **No fallbacks for non-text groups.** Offering `alias-large` against an image task
   just lets a text model win a job it cannot do — it did, at 33.7 % over `alias-image`
   at 21.9 %, until this rule was added.
3. **A stated context size is a hard filter, not advice.** "400k tokens" drops all 25
   models that cannot hold it before the first call. Without it, the 400k task was routed
   to `alias-fast` at 131k context.

Narrowing the field yourself still helps: a four-way shortlist puts `alias-code` at
83 %, the staged route at 50.6 %, and a flat 26-way field at 18 %.

The script never asks Clef about stability, licence terms or context: those are fields
in the catalogue, and it prints them after the pick.

```
catalogue: stability=experimental, licence=MIT, not gated, context=1048576, kind=chat
```

## What Clef sees

One block per candidate, then the guide's own routing table, then the warnings:

```
alias-code | chat | context 262144 | tags: coding, agentic, vision, general, small-model
    use for: day-to-day coding; tool calling; agents; any prompt that carries an image or a video; ...
    skip if: -

alias-flux2 | image via images | context n/a | licence=non-commercial | tags: image-generation, ...
    use for: best prompt adherence and text rendering among the image models here; ...
```

`licence=` and `gated` appear only when they apply — that is deliberate, because they
are the constraints a decision model otherwise cannot know about.

`--send` adds one question to the routing pick: `licence_ok` (`noul`), because whether a
licence fits an intention is a judgement. Drop it with `--no-licence`.
`--ask-stability` adds the `score` question back, mostly so you can watch it disagree
with the catalogue.

## Reading the answer

```
4 candidates, state 2681 chars -> pick: alias-image  (alias-image 76.3%, alias-flux2 23.7%)
licence_ok: no  (p=6.5%)
```

- The parenthesised list is the full distribution, not just the argmax. A pick at 40 %
  against a 35 % runner-up is not a decision.
- `p=` on a `noul` answer is the probability of *yes*.
- The `catalogue:` line under an answer is the script's own verdict on the winner —
  stability tier, licence, gated flag, context. It does not depend on Clef being right.
- The script warns if `diagnostics[qid].argmax_is_label` is false — that means the
  model's probability mass landed on stray text instead of your option labels, and the
  answer should be discarded.

## Live runs (10 Dec 2026)

Five tasks, given only a sentence each, routed correctly through the full pipeline:

| Task | Group | Pick | Margin |
|---|---|---|---|
| Refactor 40 Python files | coding 68.7 % | `alias-code` **50.6 %** | 30 pts |
| German summary of a physics paper | specialists 53.2 % | `alias-aleph-kolibri-1` **84.2 %** | 80 pts |
| 400k tokens of transcripts, one pass | — (context filter left 19) | 940k Qwen build **41.2 %** | 18 pts |
| Scanned pages with handwriting → Markdown | specialists 71.7 % | `alias-ocr` **96.8 %** | 96 pts |
| Diagram for a slide, publishable | media 18.4 % | `alias-image` **62.4 %** | 36 pts |

The German row is why the runner-up group is carried: the group stage was certain it wanted
a *specialist* because the task said "physics paper", and `alias-aleph-kolibri-1` only
entered the final question as a member of the runner-up group `european`.

**Licence-sensitive image.** Task: one diagram for a slide, probably published later.
Constraints: non-commercial licences not acceptable.

```
group: media  (media 18.4%, general 17.2%, specialists 16.3%, ...)
pick: alias-image  (alias-image 62.4%, alias-flux2 26.0%, alias-video 8.1%)
licence_ok: no  (p=8.8%)
catalogue: stability=experimental, licence=open weights, not gated, context=n/a
```

This is the case that failed in `clef-answers.md` without the catalogue: asked the same
thing with only prose descriptions, Clef chose `alias-flux2` at 72.6 % and ignored the
licence constraint entirely. With `licence=non-commercial` written into the state, the
pick flips to `alias-image` and the licence question comes back *no* at 6.5 %. The
lesson is about how the state is built, not about the model: a constraint that is not a
property of the model has to be made an explicit property in the text.

**A model with no alias.** Task: summarise ~400k tokens of transcripts in one pass.

```
pick: 90 - Qwen 3.8-Flash-Next-125B-AWQ-W4A16 on Juwels Booster - ... (83.8%, alias-large 16.2%)
catalogue: stability=descriptive, ...
```

Clef reaches for the 940k build because it is the only candidate that fits, and the
catalogue line immediately flags that this id is a descriptive string rather than a
contract. That pair of answers is the useful output: the model you must use, and the
warning that you must not hardcode it.

## Detecting drift

The catalogue is a snapshot. Before trusting it:

```bash
python3 blablador/clef-router.py --check
```

```
catalogue 81 ids, live 78 ids, snapshot 2026-12-10

gone from the API (3):
  00 - Aleph Kolibri
  90 - Qwen 3.8-27B on Juwels Booster
  alias-visual-geometry-omega

not in the catalogue (0):
```

Stale ids are kept rather than deleted, because a `/v1/models` entry can come back and
because the mismatch is itself information: three of the guide's ids were already gone
when this catalogue was written, and Qwen4-35B had appeared without being documented.
Every conflict found this way is recorded in `conflicts_with_live_api`. Re-run `--check`
whenever a routing answer depends on a context ceiling or on a model actually existing.

## Extending it

Add an entry to `models` with the same keys — `name`, `ids`, `tags`, `kind`, `endpoint`,
`context`, `weights`, `stability`, `licence`, `gated`, `use_for`, `skip_if`, optional
`notes` — then bump `snapshot_date`. `tags[0]` must be a tag that appears in exactly one
entry of `route_groups`; the script refuses to run if a model's primary tag is unmapped.
Secondary tags are free keywords used only by `--tag`. `stability` is one of `stable`, `experimental` or
`descriptive`; `endpoint` is one of the keys in `endpoints`. Keep `use_for` as the
vendor's own claims where they exist, and say so in `notes` when they do not: the Qwen4
entry is filled from an architecture and an id, and is labelled as such.

## Limits worth stating

- Clef is a 16,384-token decision model, one forward pass, not a chat model, and it
  accepts at most 26 options per question. A full-field run costs two calls of 1,000–3,000
  input tokens each.
- The group stage is the weak link: on the image task the winning group scored 18.4 %.
  Treat a group result under ~25 % as "several groups are plausible" and read the final
  distribution with that in mind.
- It routes on what the catalogue says. If a `use_for` line is wrong, the answer is
  wrong, and the probabilities will not tell you.
- One run is one sample. Probabilities from a single pass are not calibrated
  confidence, and nothing here validates a pick against real output on the task.
- Licence, gating and cost are policy, not routing. Keep them in code paths of your
  own; a 76 % answer is not permission.
