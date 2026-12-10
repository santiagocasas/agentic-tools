#!/usr/bin/env bash
# Live-demo cue card for the Münster talk (2026-12-10).
# Prints each step and the exact command / prompt to use, then waits for Enter.
# It does not run anything itself.
#
#   CJF_DIR=/path/to/cosmicjellyfish bash talks/demo-muenster-2026-12-10.sh

set -u

bold=$'\e[1m'; dim=$'\e[2m'; cyan=$'\e[36m'; yellow=$'\e[33m'; reset=$'\e[0m'

step() {  # step <title>
  printf '\n%s== %s ==%s\n' "$bold$cyan" "$1" "$reset"
}
say() {   # say <talking point>
  printf '  %s- %s%s\n' "$dim" "$1" "$reset"
}
cmd() {   # cmd <text to type> [label]
  printf '  %s%s:%s %s%s%s\n' "$yellow" "${2:-type}" "$reset" "$bold" "$1" "$reset"
  if command -v wl-copy >/dev/null 2>&1; then
    printf '%s' "$1" | wl-copy && printf '  %s(copied to clipboard)%s\n' "$dim" "$reset"
  elif command -v xclip >/dev/null 2>&1; then
    printf '%s' "$1" | xclip -selection clipboard && printf '  %s(copied to clipboard)%s\n' "$dim" "$reset"
  fi
}
wait_key() {
  read -r -p $'\n  [Enter] next step, Ctrl-C to quit ' _
}

cjf_dir="${CJF_DIR:-<your cosmicjellyfish checkout>}"
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

printf '%sDemo cue card%s  (keep this in a second terminal)\n' "$bold" "$reset"
printf '%sBefore starting:%s\n' "$bold" "$reset"
say "Font size up, notifications off"
say "Phone: Hermes chat open, screen mirroring / camera ready, good connectivity"
say "Hermes gateway is running on the host and can reach GitHub (repo: santiagocasas/cosmicjellyfish)"
say "gh is logged in:  gh auth status"
say "BLABLADOR_API_KEY is exported (needed for the Clef --send step)"
say "CJF_DIR is set (currently: $cjf_dir)"
say "Pick the issue in advance: gh issue list -R santiagocasas/cosmicjellyfish"
wait_key

step "Part 1 - OpenCode, models, usage"

step "1. Start OpenCode"
cmd "opencode"
say "Small agents: models come from several providers, discovered at startup"
wait_key

step "2. Show the models"
say "Inside OpenCode, open the model picker"
cmd "/models"
say "Scroll the providers (Blablador, SAIA, ...) and point out the open models"
say "Esc to close, then /exit"
say "Non-interactive alternative:  opencode models"
wait_key

step "3. Show usage statistics"
cmd "opencode stats --models --cost"
say "Tokens, cost, per-model usage - shows what the traceable runs actually used"
say "Optional:  opencode stats --days 7   |   opencode stats --tools"
wait_key

step "Part 2 - Clef: which model for which task?"

step "4. Ask the audience for a task"
say "e.g. 'which model is best to build a website?', 'summarise a paper', 'refactor 40 files'"
say "Write their task down word for word; it goes into the command below"
wait_key

step "5. Dry run: show what Clef is asked"
cmd "python3 blablador/clef-router.py \"<task from the audience>\""
say "No key needed, nothing is sent: it only prints the request (the catalogue of candidate models)"
say "Point out: the field is wider than 26 models, so the script routes in stages (group, then model)"
wait_key

step "6. Ask Clef for real"
cmd "python3 blablador/clef-router.py \"<task from the audience>\" --send"
say "Needs BLABLADOR_API_KEY; prints the model Clef picked with its probabilities"
say "Optional narrowing:  --tag vision   |   --constraints \"under 200k tokens\""
say "Run it from the agentic-tools repo root: $repo_root"
wait_key

step "Part 3 - Hermes on the phone: issue -> PR in cosmicjellyfish"

step "7. Ask Hermes (on the phone) for the open issues"
cmd "Which issues are open in santiagocasas/cosmicjellyfish?" "say to Hermes"
say "Show the list on the phone screen"
say "Choose one small, well-defined issue (e.g. a documentation or small bug issue)"
wait_key

step "8. Ask Hermes to open a PR for one issue"
cmd "Create a pull request that fixes issue #<N> in santiagocasas/cosmicjellyfish. Use a new branch, keep the change small, and link the issue in the PR description." "say to Hermes"
say "Hermes works on the host while you talk; this takes a minute or two"
say "Wait for the PR link in the chat reply"
wait_key

step "Part 4 - OpenCode: verify the PR and comment on it"

step "9. Start OpenCode in cosmicjellyfish"
cmd "cd \"$cjf_dir\" && opencode"
wait_key

step "10. Verify the PR exists"
cmd "Check with gh whether there is a new open pull request for issue #<N> in santiagocasas/cosmicjellyfish. Show me its title, branch, and the changed files." "prompt"
say "Fast fallback by hand:  gh pr list -R santiagocasas/cosmicjellyfish --limit 5"
wait_key

step "11. Ask the agent to comment on the PR"
cmd "Post a short review comment on that pull request saying the change looks reasonable and listing one thing to double-check. Do not push, merge, or edit the PR itself." "prompt"
say "Approve the gh command when OpenCode asks for permission"
say "The agent comments; it never pushes or merges (global rule)"
wait_key

step "12. Open it in the browser"
cmd "gh pr view <PR-number> -R santiagocasas/cosmicjellyfish --web"
say "Show the PR description, the linked issue, and the new comment on GitHub"
wait_key

step "If something goes wrong"
say "Hermes slow / silent  -> check the gateway on the host: systemctl --user status hermes-gateway"
say "No PR yet             -> gh pr list -R santiagocasas/cosmicjellyfish; show an earlier PR instead"
say "gh errors             -> gh auth status"
say "Backup                -> slides PDF: talks/slides_muenster-2026-12-10/*.pdf"
printf '\n%sDone.%s\n' "$bold" "$reset"
