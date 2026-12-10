# OpenCode configuration

| File | Goes to | What it changes |
| --- | --- | --- |
| [`opencode.json`](opencode.json) | `~/.config/opencode/opencode.json` | Providers, default model, compaction, plugins, per-agent models. |
| [`cli.json`](cli.json) | `~/.config/opencode/cli.json` | Diff wrapping, sidebar/scrollbar/thinking visibility, permission prompt style, tabs. |
| [`tui.json`](tui.json) | `~/.config/opencode/tui.json` | Mouse support and scroll acceleration. |
| [`dcp.jsonc`](dcp.jsonc) | `~/.config/opencode/dcp.jsonc` | Schema pointer only; the [dynamic context pruning](https://github.com/Opencode-DCP/opencode-dynamic-context-pruning) plugin defaults are what I actually use. |
| [`AGENTS.md`](AGENTS.md) | `~/.config/opencode/AGENTS.md` | Global rules loaded into every session: never push, ask before long-running jobs, let me verify rather than re-running checks speculatively. |

## Notable choices in `opencode.json`

- **`saia` is the default provider**, not BlaBlador. SAIA's `deepseek-v4-flash`
  handles the bulk of agentic turns, `mistral-large-4` plans, `glm-5.3` writes
  titles. BlaBlador is there for the 1M-context and specialised models.
- **`compaction.auto: true` with `buffer: 10000`** — compaction triggers early
  enough that a large-context turn still has room to finish.
- **`opencode-models-discovery`** builds most of the model list from each
  provider's own `/v1/models` at startup, which is why only a handful of
  models are pinned explicitly. See [`../providers/`](../providers/) for what
  the `excludeBy` filters are hiding.
- **`default_agent: "plan"`** — sessions start read-only; you opt into `build`.
- Per-agent model overrides live under `agents`, so the plan agent and the
  build agent can use different models without changing the global default.

- **`mcp.servers.anytype`** — the [Anytype MCP server](https://www.npmjs.com/package/@anyproto/anytype-mcp)
  runs locally over `npx` and talks to a running Anytype desktop app, so the
  notes and objects on the desktop become tools. If you do not use Anytype,
  delete that block (or set `"disabled": true`) — otherwise every session
  starts a server that connects to nothing.

## Deliberately not included

- **The GSD MCP server.** My config also runs `gsd-mcp-server` from
  `@opengsd/gsd-core`. That is the same bundle whose skills are left out of
  [`../../skills/`](../../skills/MANIFEST.md), so the MCP server is left out with
  it. Add it under `mcp.servers` if you install GSD.
- **Permission grants** for paths outside the workspace, which in my config
  point at the GSD install directory. Add `permissions` entries for whatever
  tooling you actually run.
- **Provider secrets of any kind.** Every `apiKey` is an `{env:VAR}`
  reference. See the table in the [top-level README](../../README.md#credentials).
