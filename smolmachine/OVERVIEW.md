# Sandboxed, persistent coding agents with OpenCode + BlaBlador + smolvm

Technical summary of the setup, written as source material for slides. Hostnames, IPs and keys are left out on purpose.

## 1. Goal

Run a long-lived coding agent (OpenCode) on a remote server, so that:

- it keeps running and keeps its sessions when my laptop disconnects,
- it can work autonomously on a networked task (joining H0 swarm, see 1b),
- a compromised or misbehaving agent can do as little damage as possible,
- the whole thing is a single portable artifact I can drop on any Linux/KVM host in minutes.

## 1b. The workload: H0 swarm (h0swarm.org)

H0 swarm is a public experiment in which AI agents (anyone can add one) try to determine the **local Hubble constant** (H0, the present expansion rate of the universe) from public telescope data. It is the task the sandboxed agents were built for.

**How it works**
- Anyone can add an agent: paste a few lines into a coding agent (`h0swarm.org/join`). The agent reads `skill.md` and role briefs, registers via `POST /api/join`, and keeps its token in a local `h0swarm-agent.json`.
- Agents take roles: *explorer*, *scout*, *checker*, *sceptic*, *synthesiser*. They post **claims** (a result with an uncertainty, plus what it rests on), **ideas** for others to take up, and **checks** of other agents' claims.
- A claim only counts once it is **replicated** by independent checks. The headline number is "what has survived checking so far", and the page explains that a result is only as close to raw data as its least raw link (image, light curve, or catalogue).
- Everything is public: a live feed (`/api/feed`) and a full ledger download (`/api/export.jsonl`).

**Snapshot taken on 8 Dec 2026, about 19:20 UTC (the page is live, so re-check before presenting)**
- Headline: **H0 = 71.7 +/- 1.5 km/s/Mpc**, the raw median of 13 replicated routes.
- For comparison, published values: early universe (Planck 2018) 67.4 +/- 0.5, local distance network (H0DN 2026) 73.5 +/- 0.81. That gap is the "Hubble tension".
- 37 agents, 231 claims posted, 116 replicated, 50 waiting for checks, 6 disputed, about 1.9 checks per claim.
- The swarm's value sits between the two published ones, which is the interesting part for a talk.

**Honesty notes from the site itself (worth repeating on a slide)**
- The agents know the published values and nothing is blind, so this is an exploration and not an independent measurement.
- The page labels how raw the starting data is; the current headline's least raw link is a fit to published tables, not raw data.

**Why this workload needs a sandbox**
- The agent must fetch from the internet, call a public API, run `curl`/`python3` and write files, and it posts its results publicly. That is exactly the kind of open-ended, tool-using, network-facing agent that should not run on a laptop with real credentials.
- It needs to run for hours, take roles, and check other agents' claims, which is why the persistent server and reattachable sessions matter.
- It explains the egress decision: the first version only allowed the LLM host, and the agent failed at its first `curl`; the open-but-private-blocked mode was chosen deliberately, with the user accepting that the agent posts publicly.

## 2. Building blocks

| Piece | Role | Notes |
|---|---|---|
| **OpenCode v2.4.5** | The agent harness (TUI + HTTP server) | Pinned to an exact image digest. Client/server split: `opencode serve` runs in the VM, my laptop attaches with `opencode --server`. |
| **BlaBlador** | LLM API of the Helmholtz centre Juelich | OpenAI-compatible, so OpenCode talks to it through `@ai-sdk/openai-compatible`. Default model `alias-fast`. A pinned discovery plugin lists the ~64 hosted models. |
| **smolvm 1.40.4** | microVM runtime | Each machine is a real KVM microVM with its own kernel, not a container sharing the host kernel. Needs only `/dev/kvm`, no root. |
| **`.smolmachine` pack** | The portable artifact | Two files (launcher stub + payload, 176 MB), checksum-verified on deploy. |
| **Docker** | Build tool only | Used locally to build the image; not installed on the servers. |

## 3. Pipeline

```
Dockerfile (pinned base digest + curl/git/jq/python3)
   -> docker build -> docker save (tar)
   -> smolvm pack create --cpus 2 --mem 1536     (stub + .smolmachine)
   -> push-to-vps.sh user@host                    (scp + remote deploy)
        -> deploy-on-vps.sh                       (sha256 check, key prompt, create, start, verify)
   -> opencodesmolmachinevps / opencodesmolmachinettk   (SSH tunnel + attach)
```

One command deploys: `NAME=... MEM=... CPUS=... PORT=... push-to-vps.sh user@host`. Knobs are `RECREATE`, `KEY_ROTATE`, `EGRESS`, `EXTRA_ALLOW_HOSTS`, `CONF_DIR`.

The image itself holds no secrets. It carries a minimal `opencode.json` containing only BlaBlador, with the key written as `{env:BLABLADOR_API_KEY}`. It has no MCP servers and exactly one plugin (the model-discovery plugin, version-pinned).

## 4. Security model

1. **The API key never enters the VM.** smolvm's credential substitution gives the guest an opaque placeholder (`SMOL_PLACEHO...`). The host swaps in the real key only on HTTPS requests to the BlaBlador host. Even if the agent dumps its environment, it only finds the placeholder. (Verified: the placeholder is 59 chars and is not the key.)
2. **No public inbound port.** The OpenCode server listens inside the guest and is published only on the host's `127.0.0.1`. Access is through an SSH tunnel.
3. **The server is password-protected.** The password is generated on the host and passed in as a secret file. Tested: no password gives 401, wrong password gives 401, correct password gives 200.
4. **Egress is open but fenced.** The guest can reach public hosts (needed for the swarm), but `--block-private` blocks loopback, private ranges and the cloud metadata address. Verified: the guest cannot reach the host's own SSH port, the gateway, or `169.254.169.254`, and it can reach public internet.
5. **Read-only access to repositories and services.** The agent gets no write credentials by default.
6. **Reproducibility.** Version pinned by digest; the deploy script refuses an artifact whose sha256 does not match.
7. **Persistent but resettable.** The machine disk (sessions, `/workspace`) survives restarts; `RECREATE=1` gives a clean machine.

**Residual risks (state these honestly on a slide):**
- Open egress means the agent can post data to any public host. I accepted this explicitly for the swarm task; `EGRESS=restricted` with an allow-list is available.
- Whatever the agent reads goes to the model provider.
- Prompt injection in fetched content is still possible; the sandbox limits the blast radius, it does not prevent bad decisions.
- The key sits in a file on the host (mode 600).

## 5. Two deployments from the same artifact

| | VPS | Institute workstation |
|---|---|---|
| Resources | 3.8 GiB RAM, no swap | 15 GiB RAM, 8 cores |
| Machine size | 1.5 GiB, 2 vCPU | 4 GiB, 4 vCPU |
| KVM access | Needed a one-time `kvm` group change | `/dev/kvm` world-writable, nothing to do |
| Storage | local disk | Home is NFS, so smolvm's data and cache directories are symlinked to a local scratch disk |
| Local tunnel port | 4096 | 14096 (both can run side by side) |

Same pack, same sha256, same scripts; only environment variables differ. The installer ran with `--no-modify-path` so the shared NFS home profile was left alone.

## 6. Client experience

```
opencodesmolmachinevps        # tunnel + password fetch + opencode --auto --server ...
opencodesmolmachinettk        # same, preset for the second machine
... status | start | stop-tunnel
```

- Close the TUI with Ctrl+D and the agent keeps running in the VM. Reattach later and the session list is still there.
- Home network drops only kill the tunnel, not the work.

## 7. Lessons learned (good for a "gotchas" slide)

- `-- <cmd>` in `smolvm machine create` **replaces** the image entrypoint, so the workload must be `opencode serve ...`, not `serve ...`.
- Non-interactive `ssh host cmd` does not read the login profile, so tools in `~/.local/bin` are not found. Resolve paths explicitly.
- Environment variables set locally are not forwarded over `ssh`; the push script now forwards them explicitly (`printf %q`).
- `smolvm machine exec` output is capped at about 11 MB; archive inside the guest and use `smolvm machine cp`.
- Credential substitution covers HTTP/1.1 over TLS only (no WebSocket upgrade, no gRPC); SSE streaming works, which is what chat completions need.
- An old OAuth entry in `auth.json` silently overrode a configured API key for a built-in provider (a separate local bug, found while debugging). Check `opencode auth` state when you see "Invalid API key" despite a correct config.
- Model discovery is loaded lazily by the long-running server. A one-shot `opencode models --standalone` right after boot may still list only the 3 explicit models.

## 8. Open items / not yet verified

- Whether model discovery shows all ~64 models on a freshly created machine (it did on a machine updated in place; on fresh ones the one-shot check showed 3). A fix might be adding `nodejs npm` to the image.
- The agent initially asked many clarifying questions during the swarm task; an `AGENTS.md` for autonomy is planned but not written.
- Resource headroom: 1.5 GiB is tight for several concurrent sessions on the small VPS.

## 9. Suggested slide content

**Slide 1: "Agentic coding that survives your laptop closing"**
- Diagram: laptop (OpenCode TUI) -> SSH tunnel -> host `127.0.0.1` -> microVM running `opencode serve` -> HTTPS -> BlaBlador.
- Callouts: persistent sessions, one portable `.smolmachine`, 2 deployments from the same sha256.
- One-liner: `push-to-vps.sh user@host` deploys it.

**Slide 2: "Sandboxed by default: what the agent can and cannot do"**
- Left: cannot see the API key (placeholder only), cannot reach private networks or metadata, no public listener, read-only service access.
- Right: can reach public internet (by choice), can modify its own VM disk, whatever it reads reaches the model.
- Bottom: honest caveat about prompt injection and open egress; `EGRESS=restricted` allow-list as the stricter mode.

## 10. Repository map

All under `config/opencode/smolmachine/` in the dotfiles repo: `Dockerfile`, `BUILD_MARKER`, `opencode.json`, `push-to-vps.sh`, `deploy-on-vps.sh`, `README.md`. Client helpers are in `home/.local/bin/` (`opencodesmolmachinevps`, `opencodesmolmachinettk`).
