<p align="center">
  <img src="assets/generated_image.png" alt="agentic-tools logo" width="180">
</p>

# agentic-tools

A grab bag of the agentic-coding plumbing I actually use day to day: a
model-routing script for the Helmholtz **BlaBlador** LLM API, OpenCode
configuration for BlaBlador / **SAIA** (GWDG) / a local **CLIProxyAPI** gateway,
the skills and custom agents I keep installed, a helper that runs OpenCode
against a remote machine over SSH, and the scripts that pack an OpenCode image
into a **smolmachine** and push it to a VPS.

Everything here is public configuration. **No API keys, tokens, passwords,
session data or personal paths are included** — see
[Credentials](#credentials) for what you have to supply yourself.

---

## What is inside

| Path | What it is |
| --- | --- |
| [`blablador/`](blablador/) | `clef-router.py` — asks the BlaBlador `alias-clef` decision model which model to use for a task. Includes the catalogue snapshot (`models.json`), a summary digest (`models-summary.md`) and a worked session (`clef-router.md`, `clef-answers.md`, sample request/response JSON). |
| [`configs/opencode/`](configs/opencode/) | An OpenCode config wired to BlaBlador, SAIA and a local CLIProxyAPI, plus the small `cli.json` / `tui.json` / `dcp.jsonc` preferences and a global `AGENTS.md`. |
| [`configs/providers/`](configs/providers/) | The individual provider blocks, extracted verbatim so you can paste one into your own `opencode.json` instead of adopting mine. |
| [`configs/cliproxyapi/`](configs/cliproxyapi/) | Sanitised `config.example.yaml` for CLIProxyAPI (the local gateway that fronts Antigravity/Gemini, Claude, Codex, ...). |
| [`configs/systemd/`](configs/systemd/) | User units for CLIProxyAPI, a Hermes agent gateway and a Matrix reminder bot. Basic, generic, path-sanitised — they will need editing before they run. |
| [`configs/shell/`](configs/shell/) | `load-secrets.sh` — loads `~/.secrets/*` `KEY=value` files into the environment, refusing anything that is not a plain assignment. |
| [`agents/`](agents/) | Custom OpenCode agents. Currently `remote.md`, a thin wrapper around SSH. |
| [`skills/`](skills/) | The 18 non-GSD skills I keep installed. See [`skills/MANIFEST.md`](skills/MANIFEST.md) for what is here, what was deliberately left out, and [`skills/ATTRIBUTION.md`](skills/ATTRIBUTION.md) for where each one came from. |
| [`smolmachine/`](smolmachine/) | Dockerfile that pins an OpenCode release, a BlaBlador-only `opencode.json`, and `push-to-vps.sh` + `deploy-on-vps.sh` to pack it with smolvm and run it on a VPS. |
| [`bin/`](bin/) | `opencode-ssh` runs OpenCode against a remote machine over one shared SSH connection; `opencodesmolmachinevps` / `opencodesmolmachinettk` tunnel to a running smolmachine and attach the local TUI to it; `smolh0` is a multi-machine front end for those; `agentic-bootstrap` is a no-sudo installer for a new machine or cluster (see [`bootstrap/`](bootstrap/)). |
| [`talks/slides_muenster-2026-12-10/`](talks/slides_muenster-2026-12-10/) | Static SlideHouse deck for the 10 Dec 2026 Münster talk, *Small agents, traceable science*. Served by GitHub Pages at <https://www.santicasas.space/agentic-tools/>; the Marp sources and runbook sit unserved in [`talks/archive/`](talks/archive/). |

---

## Quick starts

### Route a task to a BlaBlador model

```sh
python3 blablador/clef-router.py "Refactor 40 Python files, keep imports consistent"
python3 blablador/clef-router.py --tag vision --constraints "under 200k tokens" --send
python3 blablador/clef-router.py --check      # compare catalogue against live /v1/models
```

Stdlib only, no dependencies. By default it prints the request it *would*
send; `--send` posts it to `/v1/systemone` and prints the model Clef picked
with its probabilities. Clef accepts at most 26 options per question, so the
script narrows wider fields in stages. See [`blablador/clef-router.md`](blablador/clef-router.md)
for the full write-up.

### Use the OpenCode config

```sh
cp configs/opencode/opencode.json ~/.config/opencode/opencode.json
cp configs/opencode/cli.json configs/opencode/tui.json configs/opencode/dcp.jsonc ~/.config/opencode/
cp configs/opencode/AGENTS.md ~/.config/opencode/AGENTS.md
export BLABLADOR_API_KEY=...   # BlaBlador
export SAIA_API_KEY=...        # SAIA / GWDG
export CLIPROXY_API_KEY=...    # only if you run CLIProxyAPI on :8317
```

Model discovery is done by the [`opencode-models-discovery`](https://www.npmjs.com/package/opencode-models-discovery)
plugin, which is why the configs list only a few pinned models and let the rest
appear from `/v1/models` at startup.

### Run CLIProxyAPI behind it

```sh
cp configs/cliproxyapi/config.example.yaml ~/cliproxyapi/config.yaml
chmod 600 ~/cliproxyapi/config.yaml      # fill in the two <CHANGE_ME> values first
systemctl --user enable --now cliproxyapi
```

See [`configs/cliproxyapi/README.md`](configs/cliproxyapi/README.md).

### Work against a remote machine

```sh
bin/opencode-ssh myhost            # one shared SSH connection, then opencode
bin/opencode-ssh myhost --continue
ssh -O exit -S ~/.ssh/cm-myhost myhost    # close it
```

`opencode-ssh` opens an SSH control master at `~/.ssh/cm-<host>` and exports
`OPENCODE_SSH_HOST`, so the session — and the `remote` agent in
[`agents/`](agents/) — can run commands on that host without authenticating
again. Every later invocation reuses the socket.

### Pack and deploy a smolmachine

```sh
docker build -t local/opencode-blablador:2.4.5 smolmachine
docker save -o /tmp/opencode/opencode-blablador-v2.4.5.tar local/opencode-blablador:2.4.5
smolvm pack create --image /tmp/opencode/opencode-blablador-v2.4.5.tar \
  --cpus 2 --mem 1536 --output ~/smolmachines/opencode-blablador-v2.4.5

smolmachine/push-to-vps.sh user@your-vps
bin/opencodesmolmachinevps        # tunnel + attach; VPS=user@host
```

Full details, including the credential-binding model and egress policy, are in
[`smolmachine/README.md`](smolmachine/README.md) and
[`smolmachine/OVERVIEW.md`](smolmachine/OVERVIEW.md).

---

## Credentials

Nothing sensitive is committed. The configs reference environment variables
only; set them in your shell profile or a secret manager. This repo ships the
mechanism I use: [`configs/shell/load-secrets.sh`](configs/shell/load-secrets.sh)
loads every plain `KEY=value` file in `~/.secrets/` at login, and refuses
anything that is a symlink, group/world-writable, or not a bare assignment.

| Variable | Used by | Where to get it |
| --- | --- | --- |
| `BLABLADOR_API_KEY` | `blablador/clef-router.py`, BlaBlador provider, smolmachine | your Jülich account |
| `SAIA_API_KEY` | SAIA provider | GWDG / AcademicCloud |
| `CLIPROXY_API_KEY` | `antigravity` / `anthropic` providers, `access.api-keys` in CLIProxyAPI | one you generate, e.g. `openssl rand -hex 25` |

The example `configs/cliproxyapi/config.example.yaml` uses `<CHANGE_ME-...>`
placeholders for its `management.secret-key` and `access.api-keys`. Generate
your own; never reuse someone else's config file.

What was deliberately stripped before publishing: home directory paths, SSH
host and user names, machine names, the Windows/WSL `PATH` from the Hermes
unit, a Matrix bot's working directory, personal email addresses, and every
key, token and password. Service units that referenced absolute paths now use
systemd's `%h`.

---

## License

MIT for my own code and documentation (see [`LICENSE`](LICENSE)). The skills in
[`skills/`](skills/) are third-party work redistributed under their own terms —
read [`skills/ATTRIBUTION.md`](skills/ATTRIBUTION.md) before reusing them.
