# systemd user units

Three units, path-sanitised with systemd's `%h` (the home directory of the user
running the unit). None of them will start unmodified: each expects software you
install yourself.

Install any of them with:

```sh
mkdir -p ~/.config/systemd/user
cp <unit>.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now <unit>
journalctl --user -u <unit> -f        # follow logs
```

## `cliproxyapi.service`

Fully usable once you have the binary at `~/cliproxyapi/cli-proxy-api` and a
config at `~/cliproxyapi/config.yaml`. See
[`../cliproxyapi/`](../cliproxyapi/).

## `hermes-gateway.service`

The skeleton of a messaging-platform gateway: a Python venv, a `HERMES_HOME`
checkout at `~/.hermes`, `Restart=always`, `RestartForceExitStatus=75` so a
self-requested restart is not counted as a failure, `KillMode=mixed` and a
90-second stop timeout so the gateway can drain connections, and `SIGUSR1` as
the reload signal.

It is a starting point, not a working install. You need to create the checkout
and its venv yourself, and the `PATH` is intentionally near-empty — the
original ran under WSL with a long Windows-inherited `PATH`, which is exactly
the kind of machine-specific detail that does not belong in a template. Add
whatever binaries your gateway shells out to.

## `matrixreminders.service`

A compiled bot (`dist/index.js`) run by node, `Restart=on-failure`. It expects a
checkout at `~/matrix-instances/matrixreminders` and node on `PATH`; adjust the
`ExecStart` path to wherever your node lives. The Matrix access token and the
Google Calendar credentials belong in the bot's own config or environment file,
never in the unit.

## Not included

A `work-hours-bot.service` existed in the same directory and was left out: it is
specific to one workflow and carries no generally useful configuration.
