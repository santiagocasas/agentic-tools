#!/usr/bin/env bash
# Create and start the OpenCode/BlaBlador machine on a host with smolvm and KVM.
# Run on the VPS (push-to-vps.sh does this for you). No sudo, no root.
#
#   ./deploy-on-vps.sh                 # create if missing, start, verify
#   RECREATE=1 ./deploy-on-vps.sh      # delete the existing machine and rebuild
#   KEY_ROTATE=1 ./deploy-on-vps.sh    # ask for a new BlaBlador key
#   EGRESS=restricted EXTRA_ALLOW_HOSTS=h0swarm.org,pypi.org ./deploy-on-vps.sh
set -euo pipefail

NAME="${NAME:-opencode-blablador-v245}"
MEM="${MEM:-1536}"
CPUS="${CPUS:-2}"
PORT="${PORT:-4096}"
ARTIFACT="${ARTIFACT:-$HOME/smolmachines/opencode-blablador-v2.4.5.smolmachine}"
EXPECTED_SHA="89ce747723d55e513da584c12357f61cdfe2e508ac636c6c3239f60de80b9607"
CONF_DIR="${CONF_DIR:-$HOME/.config/opencode-smolmachine}"
KEY_FILE="$CONF_DIR/blablador-key"
PASS_FILE="$CONF_DIR/opencode-password"
HOST="api.helmholtz-blablador.fz-juelich.de"
# open: any public host, private/loopback/metadata ranges blocked.
# restricted: only $HOST plus EXTRA_ALLOW_HOSTS (comma-separated).
EGRESS="${EGRESS:-open}"
EXTRA_ALLOW_HOSTS="${EXTRA_ALLOW_HOSTS:-}"

die() { echo "error: $*" >&2; exit 1; }

# Non-interactive SSH shells do not read the profile that adds ~/.local/bin.
for d in "$HOME/.local/bin" "$HOME/.smolvm" /usr/local/bin; do
  [[ -d "$d" ]] && PATH="$d:$PATH"
done
export PATH

command -v smolvm >/dev/null || die "smolvm not found (looked in PATH, ~/.local/bin, ~/.smolvm)"
[[ -e /dev/kvm ]] || die "/dev/kvm missing; this host cannot run smolmachines"
[[ -r /dev/kvm && -w /dev/kvm ]] || die "no read/write access to /dev/kvm; add your user to the kvm group and log in again"
[[ -f "$ARTIFACT" ]] || die "artifact not found: $ARTIFACT"

echo "==> verifying artifact"
actual="$(sha256sum "$ARTIFACT" | awk '{print $1}')"
[[ "$actual" == "$EXPECTED_SHA" ]] || die "checksum mismatch
  expected $EXPECTED_SHA
  actual   $actual"

install -d -m 700 "$CONF_DIR"

if [[ ! -s "$KEY_FILE" ]] || [[ "${KEY_ROTATE:-0}" == 1 ]]; then
  echo "Paste the BlaBlador API key. It is hidden and never enters the VM."
  read -r -s -p 'BlaBlador API key: ' key; echo
  [[ -n "$key" ]] || die "empty key"
  umask 077
  printf '%s' "$key" > "$KEY_FILE"
  unset key
fi
[[ -s "$PASS_FILE" ]] || { umask 077; openssl rand -hex 32 > "$PASS_FILE"; }
chmod 600 "$KEY_FILE" "$PASS_FILE"

state="$(smolvm machine status --name "$NAME" 2>/dev/null || true)"
if [[ "$state" == *stopped* || "$state" == *running* ]]; then
  if [[ "${RECREATE:-0}" == 1 ]]; then
    echo "==> deleting existing machine $NAME"
    smolvm machine stop --name "$NAME" --force 2>/dev/null || true
    smolvm machine delete --name "$NAME" --force
  else
    echo "==> machine $NAME already exists; starting it"
    smolvm machine start --name "$NAME" \
      || die "start failed. If its workload command is wrong, re-run with RECREATE=1"
    smolvm machine status --name "$NAME"
    echo
    echo "Enter it with:  smolvm machine shell --name $NAME"
    echo "Or tunnel:      ssh -L $PORT:127.0.0.1:$PORT $(whoami)@<this-vps>"
    exit 0
  fi
fi

egress=()
case "$EGRESS" in
  open)
    egress=(--net --block-private) ;;
  restricted)
    egress=(--allow-host "$HOST")
    for h in ${EXTRA_ALLOW_HOSTS//,/ }; do egress+=(--allow-host "$h"); done ;;
  *) die "EGRESS must be 'open' or 'restricted', got '$EGRESS'" ;;
esac

echo "==> creating machine $NAME (${MEM} MiB, ${CPUS} vCPU, egress: $EGRESS)"
smolvm machine create --name "$NAME" \
  --from "$ARTIFACT" \
  --cpus "$CPUS" --mem "$MEM" \
  "${egress[@]}" \
  --credential "blablador=BLABLADOR_API_KEY@$HOST" \
  --secret-file "BLABLADOR_API_KEY=$KEY_FILE" \
  --secret-file "OPENCODE_PASSWORD=$PASS_FILE" \
  --port "$PORT:$PORT" \
  -- opencode serve --hostname 0.0.0.0 --port "$PORT"

echo "==> starting"
smolvm machine start --name "$NAME" \
  || die "start failed. Re-run with RECREATE=1 after fixing the cause"
smolvm machine status --name "$NAME"

echo "==> verifying"
smolvm machine exec --name "$NAME" -- opencode --version
smolvm machine exec --name "$NAME" -- opencode models --standalone | grep '^blablador/' \
  || die "the machine started but lists no blablador models"

cat <<EOF

Machine '$NAME' is up.

Enter it:      smolvm machine shell --name $NAME
               then: cd /workspace && opencode
From laptop:   ssh -L $PORT:127.0.0.1:$PORT $(whoami)@<this-vps>
               then open http://127.0.0.1:$PORT (user: opencode)
Server password: $PASS_FILE

The BlaBlador key stays on this host and is injected only for HTTPS requests
to $HOST. Files in $CONF_DIR are host-only (mode 600); keep them.
EOF
