# CLIProxyAPI

A local OpenAI/Anthropic-compatible gateway that fronts several upstream
providers through OAuth or API keys, so a single `http://localhost:8317/v1`
endpoint and a single header serves all of them. In this setup its job is to
expose Antigravity (Gemini), Claude and Codex as ordinary providers that
OpenCode can talk to — see `configs/providers/antigravity.json` and the
`anthropic` block in `configs/opencode/opencode.json`.

- Upstream: <https://github.com/router-for-me/CLIProxyAPI>
- Management UI: <https://github.com/router-for-me/Cli-Proxy-API-Management-Center>

## Files

| File | Purpose |
| --- | --- |
| [`config.example.yaml`](config.example.yaml) | Sanitised v8 config. Every key is one the binary accepts; the two `<CHANGE_ME>` values are the only things you must set. |
| [`../systemd/cliproxyapi.service`](../systemd/cliproxyapi.service) | User unit, paths via `%h`. |

## Setup

```sh
mkdir -p ~/cliproxyapi && cd ~/cliproxyapi
# download the release binary for your platform here, then:
cp /path/to/repo/configs/cliproxyapi/config.example.yaml ~/cliproxyapi/config.yaml
chmod 600 ~/cliproxyapi/config.yaml
$EDITOR ~/cliproxyapi/config.yaml     # set management.secret-key and access.api-keys
```

Generate the two secrets rather than making them up:

```sh
openssl rand -hex 30   # management.secret-key (60 hex chars, matches the placeholder length)
openssl rand -hex 25   # access.api-keys[0]
```

Then install the unit:

```sh
mkdir -p ~/.config/systemd/user
cp /path/to/repo/configs/systemd/cliproxyapi.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now cliproxyapi
journalctl --user -u cliproxyapi -f
```

Log in the upstream providers once, so credentials land in
`oauth.auth-dir` (`~/.cli-proxy-api` by default):

```sh
~/cliproxyapi/cli-proxy-api --login            # interactive provider picker
```

## What to keep

- `server.host: 127.0.0.1` — the proxy is a local trust boundary. Do not bind
  it to a public interface; tunnel to it if you need remote access.
- `management.allow-remote: false` — the management API is unauthenticated
  apart from `secret-key`.
- `config.yaml` mode `600` and **never** committed. `~/.cli-proxy-api/` holds
  OAuth refresh tokens and is just as sensitive.
- `routing.strategy: round-robin` was chosen so that several credentials for
  the same provider get used evenly; `retry.request-retry: 3` covers
  transient upstream 5xx.

## Then point OpenCode at it

```sh
export CLIPROXY_API_KEY=<the access.api-keys[0] value>
```

Both provider blocks in `configs/opencode/opencode.json` use
`http://localhost:8317/v1` with `{env:CLIPROXY_API_KEY}`. The `antigravity`
block filters discovery by `owned_by != anthropic` so the two providers do not
show the same models; the `anthropic` block disables discovery and pins Claude
Sonnet 4.5 explicitly.
