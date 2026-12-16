# agentic-bootstrap

Generic, no-sudo installer that brings an OpenCode / CLIProxyAPI / Claude Code / Codex setup up on a new machine (desktop, headless server, or cluster login node). Everything lands in `$HOME`.

The engine is `bin/agentic-bootstrap` (public). What to install is described by a **profile**: a directory with four small manifests that you keep somewhere **private** (for example a private dotfiles repo). This repo only ships generic `*.example` files.

```sh
bin/agentic-bootstrap --help
bin/agentic-bootstrap --profile ~/my-private/bootstrap --dry-run      # preview
bin/agentic-bootstrap --profile ~/my-private/bootstrap                # run
bin/agentic-bootstrap --profile ~/my-private/bootstrap --cluster      # login node: no systemd, no browser
```

Profile default: `$AGENTIC_PROFILE`, else `~/dotfiles/bootstrap`.

## Steps

Default order: `tools link secrets cliproxy opencode doctor`. Optional: `services`. Pass step names as arguments to run only those.

| Step | What it does |
|---|---|
| `tools` | Checks `git curl tar`; hints for `gh glab tmux gpg openssl`; installs OpenCode, Claude Code, Node (nvm) + Codex, CLIProxyAPI (sha256-verified release), optionally smolvm. User space only. |
| `link` | Applies `links.manifest` (symlink / copy / template / sync). Replaced files are backed up as `name.bak-<timestamp>`. |
| `secrets` | Applies `secrets.manifest`: prompts silently for each missing key, writes `VAR=value` (mode 600) into `~/.secrets/`, tests it against the provider. |
| `cliproxy` | Creates CLIProxyAPI `config.yaml` from the public template with fresh random keys, starts it (systemd `--user` if available, else a pidfile), runs the OAuth logins. |
| `opencode` | Loads secrets, reports every `{env:VAR}` placeholder as set/unset, restarts OpenCode, counts models per provider. |
| `services` | Installs `--user` systemd units from `services.manifest`; enables them only when their required path exists. Skipped without systemd. |
| `doctor` | Read-only health report (tools, keys tested against providers, CLIProxyAPI, links). Exit code is non-zero on FAIL. |

## Options

| Option | Meaning |
|---|---|
| `--profile DIR` | Profile directory. |
| `-n`, `--dry-run` | Print what would change; no writes, no prompts, no key tests. |
| `--headless` / `--desktop` | Default: headless when neither `DISPLAY` nor `WAYLAND_DISPLAY` is set. |
| `--cluster` | Headless + skip tags `shell,ssh,desktop` (does not touch your login-node dotfiles). |
| `--skip TAGS` | Comma-separated `links.manifest` tags to skip. |
| `--from FILE` | Encrypted secrets pack to unpack before the `secrets` step. |

Environment: `SECRETS_DIR` (`~/.secrets`), `CLIPROXY_DIR` (`~/cliproxyapi`), `AUTH_DIR` (`~/.cli-proxy-api`).

## Profile files

All manifests: one row per line, fields separated by `|`, blank lines and `#` comments ignored, surrounding spaces trimmed.

### `bootstrap.conf`

Plain `KEY=value` shell assignments.

| Key | Meaning |
|---|---|
| `CLIPROXY_VERSION` | Release to install (e.g. `8.0.8`). |
| `CLIPROXY_LOGINS` | Space-separated logins to run, from `claude codex antigravity`. Skipped per provider if `$AUTH_DIR/<provider>-*.json` already exists. |
| `CLIPROXY_PORT` | Port for a newly created config (default 8317). |
| `TEMPLATE_REPLACE` | Old home paths that `template` rows rewrite to the current `$HOME` (e.g. `'/home/olduser'`). |
| `WANT_SMOLVM` | `1` to install smolvm (needs `/dev/kvm` read/write). |
| `OPENCODE_INSTALL_CMD` | Override the OpenCode install command. |

### `links.manifest`

`mode | source | dest | excludes | tag`

- `mode`: `symlink`, `copy`, `template` (copy and rewrite `TEMPLATE_REPLACE` paths), or `sync` (copy each top-level entry of a directory; files that only exist on the destination are left alone).
- `source`: relative to the parent directory of the profile, or `@agentic/...` for a path inside this repo. Globs allowed.
- `dest`: a trailing `/` means directory.
- `excludes`: comma-separated names to skip (optional).
- `tag`: optional label usable with `--skip`.

### `secrets.manifest`

`VAR | file | test | hint`

- `file`: name inside `$SECRETS_DIR` (one file per service).
- `test`: `bearer:<url>` (GET the URL with `Authorization: Bearer <key>`, expect HTTP 200), `anthropic:<url>` (same with `x-api-key`), `none` (present is enough), or `generated` (created by the `cliproxy` step).
- The key is read via `/dev/tty`, never echoed, and tested with `curl -K` so it never appears in a process list.

### `services.manifest`

`name | unit file | required path | enable`

The unit file is templated into `~/.config/systemd/user/`; `enable --now` only happens if the required path exists.

## Cluster / headless use

```sh
bin/agentic-bootstrap --profile <dir> --cluster
```

- No sudo, no systemd: CLIProxyAPI runs as a background process (`cliproxy.pid`, `cliproxy.log` in `$CLIPROXY_DIR`).
- Missing system tools are reported with a `conda install -c conda-forge <tool>` hint.
- OAuth logins use `-no-browser`; the Codex login uses device-code login. Where a callback is needed the installer prints an `ssh -L PORT:localhost:PORT <login-node>` command to run on your workstation, then open the printed URL there.
- On shared filesystems keep `~/.secrets` mode 700 and never put the encrypted pack next to the passphrase.

## Encrypted secrets pack

For moving keys without retyping them (OAuth login tokens are not included; re-run the logins instead):

```sh
bin/agentic-bootstrap pack-secrets [OUT]             # ~/.secrets + CLIProxyAPI config.yaml, AES-256 (gpg, or openssl fallback)
bin/agentic-bootstrap unpack-secrets IN              # lists, then restores into $HOME with numbered backups
bin/agentic-bootstrap --from IN secrets              # unpack, then continue with the secrets step
```

Files matching `*passphrase*` are never packed.

### Rotating the pack passphrase

```sh
bin/agentic-bootstrap rotate-bundle OLD [NEW] [--old-pass-file F] [--new-pass-file F | --generate]
```

The old bundle is streamed through decryption into a re-encryption under the new passphrase. The new file is verified (identical sha256 of the plaintext, valid tar listing) before it is moved into place. `OLD` is never modified or deleted, and an existing `NEW` is never overwritten. Afterwards delete the old bundle and old passphrase everywhere, including cloud-sync version history. If the old passphrase was ever exposed, also regenerate the API keys inside the pack.
