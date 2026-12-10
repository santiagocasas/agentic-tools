# Global OpenCode Rules

## Git

- **NEVER run `git push` or any push variant** (`--force`, `-u`, etc.) — pushing is always done by the user.
- **NEVER run `git push --force` or `git push -f`** under any circumstances.
- Only stage (`git add`) and commit (`git commit`) when explicitly asked.
- Always show the user what will be committed before committing.
- **NEVER open a merge/pull request (e.g. via `glab mr create`, `gh pr create`) after modifying code without discussing it with the user first** — after implementing/committing changes, stop and ask the user whether/how they want it opened as an MR (target branch, base branch, whether it should be separate from other in-flight work) rather than creating it proactively.
- Before branching off another feature/topic branch, check whether it has already been merged into the target branch (e.g. `git log --oneline main | grep ...`, `glab mr list`) — don't assume a branch is still unmerged just because it was recently referenced.

## Verification and Tool Usage

- Do not run verification commands (lint, type-check, `pre-commit run`, `poetry install`, `poetry lock`, `uv lock`, tests, etc.) repeatedly or speculatively "just to check." Ask first, or tell the user what you'd run and let them run it themselves, especially when a single round of checks would suffice.
- Prefer letting the user run/verify things themselves when they can easily do so (e.g. they already have an environment/session open) instead of running it yourself — this saves tokens and avoids redundant work.
- Before editing a file that may be open/in active use in another interactive session (e.g. a Jupyter notebook currently running, a file someone is actively editing), ask first or confirm it's safe — editing it out from under them can cause conflicts or lost work.

## Long-Running Commands

- **NEVER launch long-running or background scripts/processes (e.g. multi-minute simulations, benchmark suites, `nohup`/`setsid`/`&`-detached jobs) without the user's explicit permission first.** Describe what the command will do and its rough expected duration, then wait for confirmation before running it.
- This applies per-invocation — even if a similar long-running command was already run earlier in the session, ask again before running it (or a variant of it) again, unless the user has explicitly said to proceed without asking each time.

