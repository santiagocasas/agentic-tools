# Blablador model catalogue — working digest

Distilled from the AI@JSC **Available Models** guide and the Blablador **Model shims**
guide, and reconciled against the live catalogue.

| Item | Value |
|---|---|
| Models guide | <https://sdlaml.pages.jsc.fz-juelich.de/ai/guides/blablador_models> (also published at `ai-jsc.pages.jsc.fz-juelich.de/blablador/guides/models/`, behind a bot wall) |
| Shim / endpoint guide | <https://sdlaml.pages.jsc.fz-juelich.de/ai/guides/blablador_model_shims> |
| API base | `https://api.blablador.fz-juelich.de/v1` |
| Digest date | 10 Dec 2026 |
| Live check | `GET /v1/models` → HTTP 200, **78 entries** (10 Dec 2026) |

**The guide is documentation; `/v1/models` is the source of truth.** Names, context
lengths and availability change without notice — re-check with
`curl -H "Authorization: Bearer $BLABLADOR_API_KEY" .../v1/models` before relying on
anything below. `max_model_len` in that response is the authoritative context window.

> Machine-readable version: **`blablador/models.json`**, with per-model `use_for`,
> `skip_if`, licence and gated flags, plus `blablador/clef-router.py` to ask
> `alias-clef` to pick one — see `blablador/clef-router.md`. This page is the prose.

---

## 1. Stable aliases (safe to hardcode)

| Alias | Backing model | Context |
|---|---|---|
| `alias-fast` | `openai/gpt-oss-120b` | 131,072 |
| `alias-large` | `nvidia/Qwen3.8-Flash-Next-NVFP4` | 262,144 |
| `alias-huge` | MiMo-V2.6-Pro-RL (JUWELS Booster) | 1,048,576 |
| `alias-code` | `Qwen/Qwen3.8-27B-FP8` | 262,144 |
| `alias-embeddings` | `Qwen/Qwen3-Embedding-8B` | 8,192 |

These are the five the docs present as stable. The intent is that the *name* is a
contract and the model behind it may be swapped; the trade-off is that you cannot
pin an exact checkpoint through them.

## 2. Experimental aliases (grouped)

Grouped by the job they are built for, not by the guide's ordering. Everything here
can move or vanish.

**1M-context / frontier reasoning (all on JUWELS Booster, 1,048,576 unless noted)**

| Alias | Backing model | Notes |
|---|---|---|
| `alias-kimi-k3-1m`, `alias-kimi-k31-pro` | `Kimi-K3.1-Pro` | two aliases, one model |
| `alias-huge` | MiMo-V2.6-Pro-RL | also in the stable set |
| `alias-mimo-v2.6-pro` | MiMo-V2.6-Pro-RL | alias for the same model |
| `alias-mimo-v2.6-flash` | MiMo-V2.6-Flash-RL | 524,288 (guide says 1,048,576) |
| `alias-deepseek-v41-flash-booster` | `DeepSeek-V4.1-Flash-1017` | |
| `alias-glm-5.3-flash` | GLM-5.3-Flash-AWQ-W4A16 | |
| `alias-muse-spark` | Muse-Spark-Open-816B-A42B | gated weights |
| `alias-qwen4-35b` | `Qwen/Qwen4-35B-A3B-FP8` | 1,048,576 (Booster copy is 262,144) |

**General purpose / mid-size**

| Alias | Backing model | Context |
|---|---|---|
| `alias-aleph-kolibri-1` | Kolibri-1.1 | 262,144 |
| `alias-science` | Hydrogen-1.0-NVFP4 | 262,144 |
| `alias-apertus`, `alias-apertus-70b` | Apertus-v1.5-70B (Swiss AI) | 262,144 |
| `alias-qwen38-quick` | Swift-1.5-Qwen3.8-27b | 262,144 |
| `alias-hyper-arete`, `alias-arete` | HyperArete-27B-W4A16 | 150,000 |
| `alias-hyperqwen`, `alias-hyperqwen-27b` | HyperQwen (Qwen3.8-27B W4A16) | 150,000 |
| `alias-qwen3.8-flash-next` | same model as `alias-large` | 262,144 |
| `alias-qwen38-27b` | same model as `alias-code` | 262,144 |
| `alias-eve` | `eve-esa/EVE-Instruct` | 131,072 |
| `alias-medgemma` | medgemma-2-26b-a4b-it | 131,072 |
| `alias-mistral-large` | Mistral 4 Large (EU) | 262,144 |
| `alias-cellgemma` | cellgemma-e4b | 16,384 |
| `trustllm-v2-8b-sft`, `-8k`, `-mixb2-exp` | TrustLLM v2 8B | 4,096 / 8,192 |

**Media / utility**

| Alias | Purpose | Context |
|---|---|---|
| `alias-ocr` | OCR (LightOnOCR-3-4B) | 262,144 |
| `alias-image` | Qwen-Image-2.1 — generation **and** editing | n/a |
| `alias-flux2` | FLUX.2-dev (Black Forest Labs) | n/a |
| `alias-video` | MiniMax-H3 | n/a |
| `alias-voice-drama3` | Drama 3 text-to-speech | 262,144 |
| `alias-visual-geometry` | VGGT-Omega / `vggt-omega-1b` | 32,768 |
| `alias-anonymizer` | ShinrAI PII 1.3, M-size | n/a |
| `alias-qwen3-4b-embeddings`, `alias-qwen3-8b-embeddings` | Qwen3-Embedding 4B / 8B | 32,768 / 8,192 |
| `alias-qwen3-4b-reranker`, `alias-qwen3-4b-reranking`, `alias-qwen3-8b-reranking` | Qwen3-Reranker 4B / 8B | 32,768 / 131,072 |
| `alias-bindcraft`, `alias-bioemu2`, `alias-esmfold2`, `alias-proteina-complexa`, `alias-rfdiffusion3` | molecular tools | n/a |
| `alias-clef` | Clef decision model (see §5) | 16,384 |

**Absent from the guide but present in the API:** `alias-qwen4-35b` and its two
descriptive ids (`Qwen4-35B-A3B`, December 2026) — the page predates them.
**Present in the guide but gone from the API** on 10 Dec 2026: `00 - Aleph Kolibri`,
`90 - Qwen 3.8-27B on Juwels Booster`, `alias-visual-geometry-omega` and the older
MedGemma id. `blablador/clef-router.py --check` reproduces this diff.

**Legacy compatibility names.** The catalogue still lists `gpt-3.5-turbo`,
`text-davinci-003` and `text-embedding-ada-002`, all resolving to
`Qwen/Qwen3-Embedding-8B` at 8,192 tokens. They exist so old client code keeps
running — they are *not* an endorsement of the model behind the name.

## 3. Descriptive ids and the numeric prefixes

`/v1/models` also exposes descriptive ids such as
`90 - Kimi-K3 1M on Juwels Booster`, `01 - GPT-OSS-120b - an open model released by
OpenAI in August 2025`, `999 - FLUX.2-dev - An image generator (Black Forest Labs)`.
They resolve to the same models as the aliases, and the leading number orders the
catalogue listing (lower = nearer the front of the queue).

**Do not build against these strings.** They are marketing descriptions, they contain
spaces and version prose, and the rate limiter keys on the *exact* string — so a
near-miss or a paraphrased name does not fail loudly, it silently drops you into the
slow default bucket. Always send the alias (`alias-code`), never
`07 - Qwen3.8-27B-FP8 - Multimodal model from Aug 2026`.

## 4. Route matrix — which endpoint for which alias

Base `https://api.blablador.fz-juelich.de/v1`, all with `Authorization: Bearer …`.
Path shapes below are from the shim guide.

| Job | Endpoint | Body |
|---|---|---|
| Chat / reasoning / text | `/chat/completions` | JSON |
| OCR | `/chat/completions` with an image | JSON |
| Visual geometry (VGGT) | `/chat/completions` with a command string | JSON |
| Clef decisions | `/systemone` | JSON, `{model, state, questions}` |
| Text embeddings | `/embeddings` | JSON |
| Rerank / score | `/rerank`, `/score` | JSON |
| Image generation | `/images/generations` | JSON |
| Image editing | `/images/edits` | multipart |
| Video | `/videos/sync` | multipart |
| Speech to text | `/audio/transcriptions` | multipart |
| Text to speech | `/audio/speech` | JSON |
| Molecular tools | `/responses` | JSON |

Proxy limits: 600 s per request, 256 MB body.

## 5. Clef (`alias-clef`) — not a chat model

27B decision model post-trained from Qwen3.8-27B; one forward pass per request,
16,384-token context, cheap. It does not generate prose. You hand it a `state` (the
context) and a set of questions, and it returns probability-weighted answers.

```json
{
  "model": "alias-clef",
  "state": "<context string>",
  "questions": {
    "qid": {
      "type": "choice",
      "instructions": "...",
      "criteria": {"option-key": "what this option means"}
    }
  }
}
```

- `type: "choice"` → `criteria` is an object mapping option key → description;
  answer is `{choice, confidence, probabilities}`.
- `type: "score"` → `criteria` is an **ordered list** of level names;
  answer is `{score, legend, probabilities, confidence}`.
- `type: "noul"` → no criteria; answer field is the probability of "yes"
  (a null/uncertain branch, useful as a yes/no flag).
- Up to **32 questions per request**; answers come back keyed by qid, alongside
  `usage` and `diagnostics`.
- The field is `instructions`. Sending `question` instead returns HTTP 400.

## 6. Licence and gating flags

| Model | Flag |
|---|---|
| FLUX.2-dev (`alias-flux2`) | non-commercial licence |
| VGGT (`alias-visual-geometry`) | non-commercial research weights |
| Hydrogen (`alias-science`) | gated weights |
| Apertus (`alias-apertus`) | gated weights |
| Muse-Spark (`alias-muse-spark`) | gated weights |
| TrustLLM | gated weights |

Gated = the maintainers had to be granted access to serve it; it can be withdrawn.
Non-commercial = generated assets are not for commercial use.

## 7. Rules worth internalising

1. Send the alias. Exact strings only.
2. Verify context from `/v1/models`; do not trust a remembered number.
3. Anything outside the five stable aliases is experimental — expect churn.
4. Check the licence flag before putting generated images into a publication.
5. For long jobs, the 600 s proxy timeout is the real budget, not the context window.
6. Chat/completions is for dialogue; a single classification or routing decision
   belongs in `/systemone` with `alias-clef`.
