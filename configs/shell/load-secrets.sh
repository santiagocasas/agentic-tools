# Load every plain KEY=value file in ~/.secrets into the environment.
#
# Source this from ~/.profile (or ~/.bash_profile) so both login shells and
# GUI-launched terminals see the keys:
#
#     [ -f ~/.config/shell/load-secrets.sh ] && . ~/.config/shell/load-secrets.sh
#
# Layout: one file per service, mode 600, plain assignments only, e.g.
#
#     ~/.secrets/blablador    BLABLADOR_API_KEY=...
#     ~/.secrets/saia         SAIA_API_KEY=...
#     ~/.secrets/cliproxy     CLIPROXY_API_KEY=...
#
# A file is sourced only if:
#   - it is a regular file (not a symlink to somewhere else), owned by me
#   - it is not group/world-writable
#   - every non-blank, non-comment line is a plain assignment
#       [export] NAME=value | NAME='value' | NAME="value"
#     where "value" has no $, `, \ or newlines (so nothing can execute).
#
# The point of the checks is that ~/.secrets is a directory you never sync, but
# if something does get written there by a script or a sync tool, a stray line
# of shell cannot turn into code execution at login. Anything that fails a check
# is skipped with a warning on interactive shells.

load_secrets() {
    _ls_dir="${1:-$HOME/.secrets}"
    [ -d "$_ls_dir" ] || return 0
    _ls_re="^[[:blank:]]*(export[[:blank:]]+)?[A-Za-z_][A-Za-z0-9_]*=('[^']*'|\"[^\"\$\`\\\\]*\"|[A-Za-z0-9_@%+=:,./-]*)[[:blank:]]*$"
    for _ls_f in "$_ls_dir"/*; do
        [ -f "$_ls_f" ] && [ ! -L "$_ls_f" ] || continue
        if [ -z "$(find "$_ls_f" -prune -user "$(id -u)" ! -perm -020 ! -perm -002 2>/dev/null)" ]; then
            [ -t 2 ] && echo "load_secrets: skipping $_ls_f (not owned by you, or group/world-writable)" >&2
            continue
        fi
        if grep -v -E '^[[:blank:]]*(#.*)?$' "$_ls_f" | grep -v -E "$_ls_re" | grep -q .; then
            [ -t 2 ] && echo "load_secrets: skipping $_ls_f (not plain KEY=value lines)" >&2
            continue
        fi
        set -a
        . "$_ls_f"
        set +a
    done
    unset _ls_dir _ls_re _ls_f
}

load_secrets
