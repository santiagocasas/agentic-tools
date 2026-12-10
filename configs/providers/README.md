# Provider snippets

Extracted verbatim from a working OpenCode config, so you can paste a single
provider into your own `opencode.json` instead of adopting mine. Each file is a
complete `providers` fragment:

```jsonc
{
  "providers": {
    // paste the body of blablador.json / saia.json / antigravity.json here
  }
}
```

| File | Endpoint | Auth |
| --- | --- | --- |
| [`blablador.json`](blablador.json) | `https://api.helmholtz-blablador.fz-juelich.de/v1` | `BLABLADOR_API_KEY` |
| [`saia.json`](saia.json) | `https://chat-ai.academiccloud.de/v1` | `SAIA_API_KEY` |
| [`antigravity.json`](antigravity.json) | `http://localhost:8317/v1` (local [CLIProxyAPI](../cliproxyapi/)) | `CLIPROXY_API_KEY` |

## What each one demonstrates

**`blablador`** — `modelInfoFormat: "vllm"`, because BlaBlador serves vLLM's
`/v1/models` payload. Ten `excludeBy` rules hide what a coding agent cannot
use: embeddings, whisper, the anonymizer, image generation, and a few
borrowed-name compatibility models (`gpt-3.5-turbo`, `text-davinci-003`) that
exist only so old client code keeps working. Discovery is cached for a day.
`timeout: 600000` / `headerTimeout: 180000` are generous on purpose: the
big reasoning models queue, and a short header timeout aborts a request that
is merely waiting its turn.

The pinned models show two tricks. `reasoningEffort` is set per alias
(`low`/`medium`/`high`), and the *same* underlying `alias-qwen38-27b` appears
twice under different ids so you can pick a thinking budget from the model
list rather than editing config.

**`saia`** — `modelInfoFormat: "models.dev"`, so descriptions and context
windows come from the public models.dev catalogue instead of the API.
`smartModelName: true` prettifies the ids for the picker. `excludeBy` drops
`status: unavailable` entries and embeddings. The explicit `models` entries
only exist to declare `capabilities` (which ones accept images), which the
catalogue does not carry.

**`antigravity`** — a CLIProxyAPI endpoint. Discovery is on, with one
`owned_by` filter so the Gemini models show up here and the Claude ones show
up in the `anthropic` provider instead of both appearing twice.

## Endpoint note

`blablador/models-summary.md` documents `https://api.blablador.fz-juelich.de/v1`
while these provider blocks use
`https://api.helmholtz-blablador.fz-juelich.de/v1`. Both hostnames are served;
the `helmholtz-` one is what the OpenCode provider has been using in practice.
If model discovery returns nothing, that difference is the first thing to check.
