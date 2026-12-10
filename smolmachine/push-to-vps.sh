#!/usr/bin/env bash
# Copy the OpenCode/BlaBlador smolmachine to a VPS and create the machine there.
# Runs on your workstation; the remote half is deploy-on-vps.sh.
#
#   ./push-to-vps.sh user@vps.example.org
#
# Override the artifact with ARTIFACT_BASE=/path/to/opencode-blablador-v2.4.5
set -euo pipefail

REMOTE="${1:?usage: push-to-vps.sh user@host}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ARTIFACT_BASE="${ARTIFACT_BASE:-$HOME/smolmachines/opencode-blablador-v2.4.5}"
REMOTE_DIR="${REMOTE_DIR:-smolmachines}"
ARTIFACT_NAME="$(basename "$ARTIFACT_BASE").smolmachine"

for f in "$ARTIFACT_BASE" "$ARTIFACT_BASE.smolmachine" "$HERE/deploy-on-vps.sh"; do
  [[ -f "$f" ]] || { echo "missing: $f" >&2; exit 1; }
done

# An SSH command runs a non-login, non-interactive shell, which does not read
# the profile that puts ~/.local/bin on PATH. Look in the install locations.
resolve_path='for d in "$HOME/.local/bin" "$HOME/.smolvm" /usr/local/bin; do [ -d "$d" ] && PATH="$d:$PATH"; done; export PATH'

# Forward deploy-on-vps.sh knobs that were set in front of this script.
remote_env=''
for v in RECREATE KEY_ROTATE NAME MEM CPUS PORT CONF_DIR EGRESS EXTRA_ALLOW_HOSTS; do
  [[ -n "${!v:-}" ]] && remote_env+="$v=$(printf '%q' "${!v}") "
done

echo "==> checking $REMOTE"
ssh "$REMOTE" "set -e
$resolve_path
command -v smolvm >/dev/null || { echo 'smolvm is not installed on the VPS' >&2; exit 1; }
mkdir -p \"\$HOME/$REMOTE_DIR\"
smolvm --version
df -h \"\$HOME\" | tail -1"

echo "==> copying artifacts (about 205 MB)"
scp -q "$ARTIFACT_BASE" "$ARTIFACT_BASE.smolmachine" "$HERE/deploy-on-vps.sh" \
  "$REMOTE:$REMOTE_DIR/"

echo "==> setting up on $REMOTE"
ssh -t "$REMOTE" "set -e
$resolve_path
cd \"\$HOME/$REMOTE_DIR\"
chmod +x ./deploy-on-vps.sh
${remote_env}ARTIFACT=\"\$HOME/$REMOTE_DIR/$ARTIFACT_NAME\" ./deploy-on-vps.sh"
