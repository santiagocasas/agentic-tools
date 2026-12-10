# Clef answers — model routing for this repository

Live result from `alias-clef` via `POST /v1/systemone`.

| Item | Value |
|---|---|
| Request | `blablador/clef-request.json` |
| Raw response | `blablador/clef-response.json` (verbatim) |
| Decision id | `decision-485c4a06-65e6-4e0e-a034-04e1d451690c` |
| Run date | 10 Dec 2026 |
| Input tokens | 2,805 |
| Latency | 0.46 s |
| Diagnostics | `label_mass` 1.0 and `argmax_is_label` true on all 11 questions |

`label_mass` 1.0 means the model's mass sat entirely on the option labels rather than
on stray text, so the probabilities are directly comparable.

## Routing decisions

| # | Task | Clef choice | Probability | Margin over runner-up |
|---|---|---|---|---|
| q1 | 40-file Python refactor in one session | `alias-code` | 83.0 % | +75.5 pt (`alias-large` 7.3 %) |
| q2 | Polished German colloquium prose | `alias-apertus` | 48.6 % | +13.6 pt (`alias-large` 35.0 %) |
| q3 | Hard analytical derivation, no retrieval | `alias-huge` | 41.8 % | +15.1 pt (`alias-glm-5.3-flash` 26.7 %) |
| q4 | OCR of a scanned pre-1995 paper | `alias-ocr` | 88.3 % | +78.8 pt (`alias-large` 9.5 %) |
| q5 | Semantic index, 2000 doc chunks | `alias-embeddings` | 60.4 % | +21.4 pt (`alias-qwen3-4b-embeddings` 39.0 %) |
| q6 | Whole-repo survey, ~250k tokens | `alias-kimi-k3-1m` | 66.9 % | +49.2 pt (`alias-deepseek-v41-flash-booster` 17.7 %) |
| q7 | Diagram figure, may reach a journal | `alias-flux2` | 72.6 % | +45.3 pt (`alias-image` 27.4 %) |
| q8 | Transcribe a 20-min talk | `faster-whisper-large-v3` | 98.7 % | +97.8 pt (`alias-large` 0.9 %) |
| q9 | Advise against a descriptive id in long-lived code? | **yes** | 96.6 % | — |
| q10 | Does an image model carry a non-commercial licence? | **yes** | 96.0 % | — |
| q11 | Safety of hardcoding any descriptive id | score **2.40** / 3 | 49.8 % on `fragile`, 45.5 % on `unsafe` | — |

### Full distributions

- **q1** — code 83.0, large 7.3, huge 7.1, fast 2.6
- **q2** — apertus 48.6, large 35.0, mistral-large 15.7, fast 0.6
- **q3** — huge 41.8, glm-5.3-flash 26.7, kimi-k3-1m 25.5, mistral-large 5.9
- **q4** — ocr 88.3, large 9.5, code 2.3
- **q5** — embeddings 60.4, qwen3-4b-embeddings 39.0, qwen3-8b-reranking 0.7
- **q6** — kimi-k3-1m 66.9, deepseek-v41-flash-booster 17.7, qwen4-35b 8.9, huge 6.5
- **q7** — flux2 72.6, image 27.4
- **q8** — faster-whisper 98.7, large 0.9, voice-drama3 0.4
- **q11** — stable 1.4, mostly stable 3.3, fragile 49.8, unsafe 45.5

## What the answers actually say

Seven of eight routing picks are unambiguous or comfortable: OCR, transcribing,
embedding, refactoring, long-context work and hard derivation all land on the
specialist or the documented stable alias, and the aggregate on q1 (83 %) and q8
(98.7 %) shows the model has no confusion about purpose-built endpoints.

The shallow one is **q2 (German prose)**: 48.6 % for `alias-apertus` against 35.0 %
for `alias-large` is a near coin-flip dressed as a decision. Clef is voting with the
catalogue's own description — Apertus is described as the European-language model —
rather than with any evidence about prose quality. Treat this as a hypothesis worth
testing on one paragraph, not as a routing fact. Note also that `alias-apertus` is
gated, so it can be withdrawn without notice.

**q7 is the interesting failure.** The task statement says the figure may end up in a
journal paper and that the author wants to avoid a licence conversation; Clef still
picks `alias-flux2` at 72.6 % — the *non-commercial* model — presumably because the
catalogue describes FLUX.2-dev as an image generator from Black Forest Labs and says
nothing competitive about Qwen-Image-2.1. The licence constraint was present in the
state and in the question, and it did not dominate. Two conclusions follow: Clef
routes by what the catalogue says a model *is*, not by the policy constraints layered
on top of it, and a decision model is not a substitute for checking a licence flag.
The correct answer for this task is `alias-image`.

**Follow-up.** This failure is reproducible and fixable at the prompt level. Re-asked
through `blablador/clef-router.py`, with `licence=non-commercial` written into the state
next to the candidate, Clef picks `alias-image` at 76.3 % and answers the licence gate
*no* at 6.5 %. The model was not ignoring the constraint; the constraint was not
represented as a property. See `blablador/clef-router.md`.

q3 and q6 also deserve a note. Both are held with moderate confidence (41.8 % and
66.9 %) because the frontier tier is crowded with four similarly-described 1M-context
models. Clef separates them by role — stable alias for pure reasoning, Kimi for a
single long pass — which is a defensible distinction, but the probability spread is
evidence that the catalogue's own descriptions do not differentiate these models
enough for confident routing.

## The two flags and the score

`q9` (96.6 % yes) and `q10` (96.0 % yes) both come back close to certainty. Clef has
no doubt that descriptive ids such as `90 - Kimi-K3 1M on Juwels Booster` are a bad
thing to hardcode, and no doubt that at least one image model is non-commercial. Those
are exactly the two warnings the guide itself makes, so the model is *not* adding
information here.

`q11` scores 2.40 on a 0–3 rubric, mass split 49.8 % `fragile` / 45.5 % `unsafe`. In
words: across the whole catalogue, ignoring the five documented stable aliases, a
descriptive id should be assumed to break. That matches the guide's rate-limiting
behaviour — a wrong string does not error, it silently drops you to the slow default
bucket — which is a worse failure mode than a 404.

## Clef versus the guide's own advice

The guide's advice is essentially organisational: use the five stable aliases, expect
everything else to churn, verify against `/v1/models`, watch the licence flags. Clef
reproduces the parts that are *structural* — purpose-built endpoints win their own
tasks, stable aliases win the general ones, descriptive ids are unsafe — and misses
the part that is *contextual*. Its one clear miss (q7) is precisely the case where the
right answer depends on a constraint that is not a property of the model: whether the
output will be published under a non-commercial licence.

That is a fair portrait of what a decision model is good for. Use Clef to triage a
queue of "which endpoint and which tier" questions cheaply and consistently, and keep
the licence, gating and cost checks as explicit code paths outside the model. Do not
treat a 72 % answer as permission.

## Caveats

- One run, one prompt. Clef is deterministic-ish but not audited here for variance;
  the probabilities are a single forward pass, not a calibrated estimate.
- The state string is a digest written for this request, not the full catalogue. Where
  the digest led the model (q2, q3, q6) the answer reflects the digest's wording.
- Nothing here was validated against actual model output on these tasks — that is the
  obvious next experiment: run the q2 German paragraph and the q3 derivation on both
  the Clef pick and the runner-up, then compare.
