# AGENTS.md

## Repo shape

- This is a public, dotfiles-style collection of OpenCode/provider configs, shell/Python helpers, vendored skills, and a smolmachine build — not an application. There is no root manifest, package manager, test suite, CI, or lint config. Do not invent `npm test` / `pytest` steps.
- Global git/verification rules live in `configs/opencode/AGENTS.md` (shipped as the user's `~/.config/opencode/AGENTS.md`). Keep that file generic; repo-specific instructions belong here.

## Source-of-truth map

- `configs/opencode/opencode.json` is the working OpenCode config. `cli.json`, `tui.json`, `dcp.jsonc`, and `AGENTS.md` are separate drop-ins; all are installed to `~/.config/opencode/`. There is no repo-root `opencode.json`, so opening this repo does not apply these settings.
- `configs/providers/*.json` are standalone, paste-ready snippets, not loaded by the repo. They currently differ from the provider blocks in `configs/opencode/opencode.json`; update both deliberately if a snippet is meant to mirror the live config.
- Most models are discovered at startup by `opencode-models-discovery`; if a model list looks too short, check the provider URL/API key and plugin network access before adding models manually.
- `blablador/clef-router.py` is standalone stdlib Python (no dependencies). Without `--send` it only prints the request; `--send` and `--check` need `BLABLADOR_API_KEY`. `models.json` is a snapshot — use `--check` to detect catalogue drift. The script uses `api.blablador.fz-juelich.de`; the OpenCode config uses `api.helmholtz-blablador.fz-juelich.de`; both hostnames are served.
- `skills/` is vendored third-party work (currently 18 skills). Preserve `SKILL.md` frontmatter, license files, `MANIFEST.md`, and `ATTRIBUTION.md`; do not relicense anything. Nested `CLAUDE.md` / `CODEX.md` / etc. under `skills/` are skill payloads, not repo instructions.
- `agents/` holds custom OpenCode agents installed to `~/.config/opencode/agents/`. `remote.md` depends on `bin/opencode-ssh` and an exported `OPENCODE_SSH_HOST`; without those it is inert, not broken.
- `smolmachine/` is the Docker build context. The `config/opencode/smolmachine` path in its README/OVERVIEW is stale; build from the repo root with `docker build -t local/opencode-blablador:2.4.5 smolmachine`.
- `bin/` has `opencode-ssh` (shared SSH control master at `~/.ssh/cm-<host>`) and the two tunnel/attach helpers.
- `bin/smolh0` is the multi-machine front end (status/list/attach/start/stop/restart/shell). It reads one `machines/NAME.env` per machine from `~/.config/opencode-smolmachine/` (personal, never in this repo; backed up in the maintainer's private dotfiles repo under `config/opencode-smolmachine/`) and delegates attach to `opencodesmolmachinevps`. `smolh0 --help` prints the header comment, so keep that comment current.
- `bin/agentic-bootstrap` is the no-sudo installer for a new machine/cluster. It is generic: personal manifests (`links`, `secrets`, `services`, `bootstrap.conf`) live in a private profile dir, never here; `bootstrap/*.example` and `bootstrap/README.md` document the formats. `agentic-bootstrap --help` prints the header comment, so keep it current. Never run it without `--dry-run` unless asked, and never run `rotate-bundle`/`pack-secrets` on real bundles without asking.

## Safety / publishing

- The repo is public by design. Never commit API keys, OAuth files, session data, personal hostnames/usernames/paths, or generated artifacts.
- Keep credentials as `{env:VAR}` references; keep template placeholders such as `<CHANGE_ME-...>` and systemd `%h` intact. `.gitignore` already blocks `config.yaml`, keys, `auth.json`, `.cli-proxy-api/`, and packed smolmachine artifacts — do not weaken it.
- `configs/shell/load-secrets.sh` is sourced, not executed: running it only affects that subshell. Source it from a profile.
- `configs/systemd/*.service` are templates; they expect software the user installs and will not start unmodified.

## Smolmachine gotchas

- To create another machine (same or new host) and register it in `smolh0`, follow `smolmachine/ADD-MACHINE.md`; it also lists what an agent must not print or do without asking.
- `smolmachine/deploy-on-vps.sh` verifies a hard-coded `EXPECTED_SHA`. After repacking, update it or deploys fail.
- The version/name `v2.4.5` / `opencode-blablador-v245` is duplicated across `smolmachine/README.md`, `deploy-on-vps.sh`, `push-to-vps.sh`, and `bin/opencodesmolmachine*`; bump all together.
- The Dockerfile pins the base image by digest and smolmachine pins model discovery to `2.4.0`; update either only deliberately.
- Repacking needs Docker and smolvm 1.40.4+; deploying needs smolvm and read/write `/dev/kvm` on the target. Do not run build/deploy unless asked.
- In `smolvm machine create -- <cmd>`, the command replaces the image entrypoint; keep it `opencode serve ...`.

## Checks

No test suite. Minimal local checks:

```sh
python3 -m py_compile blablador/clef-router.py
python3 blablador/clef-router.py "sanity check"   # dry-run, no key needed
bash -n bin/* configs/shell/load-secrets.sh smolmachine/*.sh
python3 -m json.tool configs/opencode/opencode.json >/dev/null
```

Shell scripts are Bash (`[[`, arrays); invoke with `bash`, not `sh`.
