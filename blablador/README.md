# BlaBlador model routing

BlaBlador is the Helmholtz-Jülich LLM API — OpenAI-compatible, with a wide and
fast-moving catalogue of hosted models. That width is the problem: 44 models
with aliases, descriptive ids, licence restrictions and context limits from
4k to 1M, and the choice is rarely obvious.

`alias-clef` is a 16,384-token decision model that answers exactly this
question. You hand it a task description and a set of labelled options, it
returns a pick with probabilities, in one forward pass. It does not write
prose, which is what makes it useful here.

| File | What it is |
| --- | --- |
| [`clef-router.py`](clef-router.py) | The tool. Stdlib only. |
| [`models.json`](models.json) | Catalogue snapshot: 44 models with ids, aliases, context, licences, tags and notes. |
| [`models-summary.md`](models-summary.md) | Readable digest of the same catalogue. |
| [`clef-router.md`](clef-router.md) | Write-up: how the routing works, what it got right and wrong. |
| [`clef-answers.md`](clef-answers.md) | Clef's answers to a set of worked questions, with probabilities. |
| [`clef-request.json`](clef-request.json) / [`clef-response.json`](clef-response.json) | One complete request/response pair, for the wire format. |

## Usage

```sh
python3 clef-router.py "Refactor 40 Python files, keep imports consistent"

# narrow the field before asking
python3 clef-router.py --tag vision --constraints "under 200k tokens" "read this chart"
python3 clef-router.py --candidates alias-fast,alias-code,alias-huge "quick regex fix"

# actually call Clef (needs BLABLADOR_API_KEY)
python3 clef-router.py --send "summarise 400k tokens of transcripts in one pass"

# has the catalogue drifted from reality?
python3 clef-router.py --check
```

Without `--send` it prints the request it would post — the state, the
question, the options — which is the useful part when the answer comes back
surprising.

## Two things worth knowing

**Clef accepts at most 26 options per question.** The catalogue is wider than
that, so the script narrows in stages: first several questions each pick one
model from a ~25-model group, then a final question picks between the group
winners. A one-shot version would silently lose models.

**A stated context size is a hard filter, not advice.** "400k tokens" drops all
25 models that cannot hold it *before* Clef is asked, rather than asking Clef
and hoping it respects the constraint.

`--check` compares the catalogue against the live `/v1/models` and reports
models that appeared or disappeared. BlaBlador moves fast; a stale catalogue
is the main failure mode. Only the five stable aliases are contractual —
`alias-fast`, `alias-large`, `alias-huge`, `alias-code`, `alias-embeddings`.
Everything else is experimental, and descriptive ids ("`90 - Kimi-K3 1M on
Juwels Booster`") resolve to the same models as the aliases but are keyed on
the exact string for rate limiting, so a paraphrase silently lands in the slow
default bucket.

## Endpoint

The script targets `https://api.blablador.fz-juelich.de/v1`. The OpenCode
provider config in [`../configs/providers/`](../configs/providers/) uses
`https://api.helmholtz-blablador.fz-juelich.de/v1`. Both hostnames are served;
if one stops answering, try the other.
