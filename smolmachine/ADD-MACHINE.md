# Adding another OpenCode smolmachine

Runbook for an agent (or a person) to create one more machine from the existing
`opencode-blablador-v2.4.5` artifact, either **on a host that already runs one**
(scenario A) or **on a new host** (scenario B). Afterwards the machine is
registered in `smolh0` so `smolh0 -a <alias>` attaches to it.

Everything personal (hostnames, usernames, scratch paths) is a placeholder here.
Keep it that way: this repo is public.

## 0. Rules for the agent

- **Never print, cat, echo or paste** `blablador-key` or `opencode-password`.
  Check that they exist with `ls -l` only.
- **Ask the user before**: copying the artifact (about 205 MB), creating,
  recreating or deleting a machine, changing group membership, or any step that
  needs the user to type the BlaBlador key.
- Never use `RECREATE=1` on an existing machine without explicit approval: it
  wipes that machine's sessions, `/workspace` and any swarm token.
- Never run `git push`. Do not commit machine files; they live in
  `~/.config/opencode-smolmachine/`, outside the repo.
- Do not build or repack the artifact unless asked (see section 8).

## 1. Collect the inputs

Ask the user for anything not already given. Do not guess.

| Variable | Meaning | Rule |
|---|---|---|
| `ALIAS` | name typed after `smolh0` | `[A-Za-z0-9_-]+`, unique among `smolh0 -ls` |
| `TARGET` | ssh target, `user@host` or an `~/.ssh/config` alias | must work with `ssh -o BatchMode=yes` |
| `NAME` | smolvm machine name on that host | unique **per host**, convention `opencode-<purpose>` |
| `PORT` | port of `opencode serve` | **unique across all machines you attach to** (see below) |
| `MEM` | guest RAM in MiB | default 1536; see the memory budget |
| `CPUS` | guest vCPUs | default 2 |
| `CONF_DIR` | host dir holding `blablador-key` and `opencode-password` | default `$HOME/.config/opencode-smolmachine`; on NFS homes use a local disk |
| `EGRESS` | `open` (default) or `restricted` | `restricted` needs `EXTRA_ALLOW_HOSTS=host1,host2` and should include `registry.npmjs.org` |

**Why `PORT` must be globally unique:** `--port PORT:PORT` publishes the guest on
the host's loopback, and the launcher tunnels `localhost:PORT` to
`host:PORT` with the same number on both ends. Two machines with the same `PORT`
on one host collide, and two on different hosts cannot be attached at once from
one laptop. Pick a number that `smolh0 -ls` does not use and that is free on the
target (step 2). Existing machines use 4096 and 14096; take the next free one,
for example 14097.

**Memory budget:** keep `sum(MEM of all machines) + about 1024` below the host's
available RAM. A 3.8 GiB host with no swap fits one 1.5 GiB machine comfortably;
a second needs a smaller `MEM` or a bigger host.

## 2. Preflight on the target

Run once; read the output before continuing.

```sh
ssh TARGET 'export PATH="$HOME/.local/bin:$HOME/.smolvm:/usr/local/bin:$PATH"
command -v smolvm && smolvm --version || echo "smolvm: NOT INSTALLED"
ls -l /dev/kvm; id -nG | tr " " "\n" | grep -x kvm || echo "not in kvm group"
command -v openssl sha256sum awk >/dev/null || echo "missing openssl/sha256sum/awk"
free -m | sed -n 2p; nproc; df -h "$HOME" | tail -1
smolvm machine ls
ss -ltn | grep ":PORT " && echo "PORT IN USE" || echo "PORT free"
ls -l smolmachines/ 2>&1'
```

Replace `PORT` with the real number. What to do with the result:

- **smolvm missing:** install it without root (needs egress to the internet):
  `curl -fsSL https://smolmachines.com/install.sh | bash -s -- --version 1.40.4 --no-modify-path`
  `--no-modify-path` leaves shared shell profiles alone; the deploy scripts find
  `~/.local/bin` and `~/.smolvm` on their own.
- **`/dev/kvm` not readable and writable by the user:** the user must be in the
  `kvm` group (admin action, then log in again). Stop and tell the user. The
  guest cannot run without it.
- **`$HOME` is NFS** (the host's data would land on the network): before the
  first smolvm use, point its data and cache at a local disk:

  ```sh
  mkdir -p /LOCAL/DISK/<user>/share /LOCAL/DISK/<user>/cache ~/.local/share ~/.cache
  ln -s /LOCAL/DISK/<user>/share ~/.local/share/smolvm
  ln -s /LOCAL/DISK/<user>/cache ~/.cache/smolvm
  ```

  Also set `CONF_DIR` to a directory on that local disk, for example
  `/LOCAL/DISK/<user>/opencode-smolmachine`.
- **Machine `NAME` already listed, or `PORT` in use:** choose other values. If
  `NAME` exists, the deploy script only starts it and ignores the new `MEM`,
  `CPUS` and `PORT` without any warning.

## 3. Scenario A: same host as an existing machine

The host already has `~/smolmachines/opencode-blablador-v2.4.5.smolmachine`, so
nothing large needs copying. Refresh only the small deploy script, then run it:

```sh
scp smolmachine/deploy-on-vps.sh TARGET:smolmachines/deploy-on-vps.sh
ssh -t TARGET 'export PATH="$HOME/.local/bin:$HOME/.smolvm:/usr/local/bin:$PATH"
cd ~/smolmachines && NAME=NAME MEM=MEM CPUS=CPUS PORT=PORT CONF_DIR=CONF_DIR ./deploy-on-vps.sh'
```

Add `EGRESS=...` / `EXTRA_ALLOW_HOSTS=...` in front of `./deploy-on-vps.sh` when
needed. Environment variables set locally are **not** forwarded by plain `ssh`,
so every knob must be spelled out in the remote command as above.

**Key and password.** The script creates `CONF_DIR/opencode-password` if absent
and asks for the BlaBlador key only if `CONF_DIR/blablador-key` is absent.

- Reusing the existing machine's `CONF_DIR`: no prompt, and both machines share
  the same server password and key. Fine when both are yours.
- A new `CONF_DIR`: the script prompts for the key with hidden input. This needs
  a terminal (`ssh -t`), which an agent without a TTY does not have. In that case
  give the user the exact command above and let them run it; do not ask them to
  paste the key into the chat.

## 4. Scenario B: new host

Run on the machine that holds the artifact (your workstation), from the repo
root, after step 2 passed. Ask the user first: it copies about 205 MB.

```sh
NAME=NAME MEM=MEM CPUS=CPUS PORT=PORT CONF_DIR=CONF_DIR \
  smolmachine/push-to-vps.sh TARGET
```

`push-to-vps.sh` forwards exactly these variables:
`RECREATE KEY_ROTATE NAME MEM CPUS PORT CONF_DIR EGRESS EXTRA_ALLOW_HOSTS`.
It then checks smolvm on the target, copies the artifact, its sidecar and
`deploy-on-vps.sh` into `~/smolmachines/`, verifies the SHA-256, prompts once
for the key (the same TTY caveat as above: let the user run it if needed),
creates the machine, starts it and checks that BlaBlador models are listed.

If the artifact is not at `$HOME/smolmachines/opencode-blablador-v2.4.5`, set
`ARTIFACT_BASE=/path/to/opencode-blablador-v2.4.5`. If it does not exist
anywhere, copy it from an already deployed host (both files: the executable and
the `.smolmachine` sidecar) or build it, see section 8.

## 5. Verify

```sh
ssh TARGET '~/.local/bin/smolvm machine status --name NAME'
ssh TARGET 'curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:PORT/'
```

Expected: the machine is `running`, and the HTTP code is `401` (the server is up
and password-protected). A connection refused means the machine is not up yet or
`PORT` differs from what was deployed.

## 6. Register in smolh0

Create `~/.config/opencode-smolmachine/machines/ALIAS.env` (mode 600) on the
laptop:

```sh
VPS=TARGET
MACHINE=NAME
PORT=PORT
PASS_FILE=CONF_DIR/opencode-password
```

`PASS_FILE` is a path on the target: absolute, or relative to its `$HOME`
(the default `.config/opencode-smolmachine/opencode-password` matches the default
`CONF_DIR`). Then:

```sh
smolh0 -ls                 # the new alias appears
smolh0 status ALIAS        # running
smolh0 -a ALIAS            # attach (tunnel + password + opencode --auto)
```

These files are the only copy of the machine list. After adding or changing one,
tell the user to refresh their backup: the maintainer keeps
`~/.config/opencode-smolmachine/` in a private dotfiles repo under
`config/opencode-smolmachine/` (restore with
`cp -a <dotfiles>/config/opencode-smolmachine ~/.config/`). Never copy these files
into this public repo.

To make it the default machine, set `DEFAULT=ALIAS` in
`~/.config/opencode-smolmachine/smolh0.conf`.

## 7. Operate and remove

```sh
smolh0 restart ALIAS
smolh0 shell ALIAS                       # then: cd /workspace && opencode
smolh0 stop-tunnel ALIAS
```

Removal, only with the user's approval (this deletes sessions and `/workspace`):

```sh
ssh TARGET '~/.local/bin/smolvm machine stop --name NAME --force; ~/.local/bin/smolvm machine delete --name NAME --force'
rm ~/.config/opencode-smolmachine/machines/ALIAS.env
```

Remove `CONF_DIR` on the target only if no other machine uses it.

## 8. When the artifact does not exist or was repacked

Build only when asked, on a Linux x86_64 workstation with Docker and smolvm
1.40.4 or later. From the repo root:

```sh
docker build -t local/opencode-blablador:2.4.5 smolmachine
mkdir -p /tmp/opencode
docker save -o /tmp/opencode/opencode-blablador-v2.4.5.tar local/opencode-blablador:2.4.5
smolvm pack create --image /tmp/opencode/opencode-blablador-v2.4.5.tar \
  --cpus 2 --mem 1536 --output "$HOME/smolmachines/opencode-blablador-v2.4.5"
```

After repacking, **update `EXPECTED_SHA` in `smolmachine/deploy-on-vps.sh`**
(`sha256sum <file>.smolmachine`), or every deploy fails its checksum. If the
version changes, bump it everywhere together: `smolmachine/README.md`,
`deploy-on-vps.sh`, `push-to-vps.sh` and the `bin/opencodesmolmachine*` defaults.

## 9. Gotchas

| Symptom | Cause and fix |
|---|---|
| New `MEM`/`CPUS`/`PORT` have no effect | `NAME` already exists; the script just started it. Use another `NAME`, or `RECREATE=1` with approval. |
| `smolvm: command not found` over ssh | Non-login ssh shells skip the profile; export `~/.local/bin` and `~/.smolvm` in the command, as above. |
| A variable set locally is ignored on the host | Plain `ssh` does not forward env vars; put it in the remote command line. |
| `checksum mismatch` | The artifact differs from `EXPECTED_SHA`; recopy it, or update the hash after a deliberate repack. |
| `no read/write access to /dev/kvm` | User is not in the `kvm` group; needs an admin and a fresh login. |
| First `curl` from the agent fails | `EGRESS=restricted` without the needed hosts; add them to `EXTRA_ALLOW_HOSTS` (include `registry.npmjs.org` for the model-discovery plugin). |
| `smolh0 -a` says the machine is stopped | `smolh0 start ALIAS`. |
| Only 3 models listed right after boot | Discovery loads lazily in the long-running server; re-check after a minute inside the attached session. |
| `smolvm machine exec` output truncated | It is capped at about 11 MB; archive inside the guest and use `smolvm machine cp`. |

## 10. Report back

When done, tell the user: alias, target, machine name, port, `MEM`/`CPUS`,
egress mode, where `CONF_DIR` is, whether key and password were reused or newly
created (never their values), and the output of `smolh0 status ALIAS`.
