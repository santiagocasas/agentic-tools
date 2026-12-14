# Portable OpenCode/BlaBlador smolmachine

This is a minimal OpenCode v2.4.5 Linux x86_64 image. It includes **no** API keys,
website integration, git credentials, or MCP servers. The only OpenCode plugin is
`opencode-models-discovery@2.4.0` (pinned), which lists the BlaBlador models at
startup; it is fetched from npm on first start, so egress to the npm registry is
needed (default `EGRESS=open`; with `restricted`, add `registry.npmjs.org` to
`EXTRA_ALLOW_HOSTS`). The machine's default OpenCode agent is `plan`; the `build` agent remains available
when intentionally selected. No repository is mounted by default.

Build on a Linux x86_64 workstation with Docker and smolvm 1.40.4 or later:

```sh
docker build -t local/opencode-blablador:2.4.5 config/opencode/smolmachine
mkdir -p /tmp/opencode
docker save -o /tmp/opencode/opencode-blablador-v2.4.5.tar local/opencode-blablador:2.4.5
smolvm pack create --image /tmp/opencode/opencode-blablador-v2.4.5.tar \
  --cpus 2 --mem 1536 --output /path/to/opencode-blablador-v2.4.5
```

The executable and `.smolmachine` sidecar must be transferred together; the
sidecar alone is sufficient when `smolvm` is installed on the destination.
Neither a packed artifact nor its build context should contain secrets.

The packed artifact is itself a standalone, self-extracting executable — a
~60-200 MB stripped ELF plus its sidecar. That is build output: keep it out of
version control and publish it as a release asset if you want to share it. What
you commit is this directory (the Dockerfile, `opencode.json` and the scripts),
never the packed binary.

## Deploy to a VPS in one command

The destination needs `smolvm` installed and read/write access to `/dev/kvm`
(install without sudo: `bash install.sh --version 1.40.4`). Then, from the
workstation that holds the artifact:

```sh
push-to-vps.sh user@your-vps
```

It copies the executable and sidecar, verifies the SHA-256, prompts once for
the BlaBlador key (hidden), creates the machine, starts it, and checks that
the BlaBlador models appear. Re-running it just starts the existing machine;
`RECREATE=1` rebuilds it and `KEY_ROTATE=1` asks for a new key.

Network egress is `EGRESS=open` by default: the guest can reach any public host,
but loopback, LAN and cloud-metadata ranges are blocked (`--block-private`), so
it cannot touch other services on the VPS. Use
`EGRESS=restricted EXTRA_ALLOW_HOSTS=h0swarm.org,pypi.org` to allow only
BlaBlador plus the listed hosts. The BlaBlador key is never exposed either way:
the guest holds a placeholder that is only substituted for the BlaBlador host.

To add another machine (same host or a new one) and register it in `smolh0`,
follow [ADD-MACHINE.md](ADD-MACHINE.md).

Then enter the machine and start working:

```sh
smolvm machine shell --name opencode-blablador-v245
cd /workspace && opencode
```

Or tunnel the web UI: `ssh -L 4096:127.0.0.1:4096 user@your-vps`, then open
`http://127.0.0.1:4096` (user `opencode`; password in
`~/.config/opencode-smolmachine/opencode-password` on the VPS).

### Manual key entry inside the guest

If you prefer to type the key in the VM instead, create the machine without
`--credential`/`--secret-file BLABLADOR_API_KEY` and inside the guest run
`export BLABLADOR_API_KEY=...` in the same shell before launching `opencode`.
The trade-off is real: anything running in the guest can then read the key,
whereas the credential binding keeps it on the host and substitutes it only
for HTTPS requests to BlaBlador. Either way, never put secrets in the image,
repo, or `.smolmachine` file.

The server password is available to processes in the guest; the BlaBlador
credential is not. `--port` publishes the service on the VPS's **loopback**
only; the server binds to `0.0.0.0` *inside the guest* for forwarding to
work. Keep the host-only files available across restarts.

Allow only the website service's host when known, add its scoped credential
on the VPS, and define its integration separately. A read-only repository
should be mounted with `--volume /host/repo:/workspace/repo:ro` or cloned
with a read-only identity. No repos, credentials, or website access are
configured by this artifact. Allowing an API hostname does not make that
service's actions read-only; scope its token separately.

At 1536 MiB on a 3.8 GiB VPS without swap, start with a single VM and low
concurrency. Back up the named machine's disk/session data; recreating it from
the artifact does not restore sessions or later changes.
