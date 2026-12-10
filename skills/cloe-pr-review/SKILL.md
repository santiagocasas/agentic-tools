---
name: cloe-pr-review
description: Use when reviewing, rebasing, validating, merging, or cleaning up pull requests in cloe-org repositories (cloelib, cloelike, cloe-org-environments). Covers worktree-per-PR review, rebasing onto latest main, local validation, CI checks, squash-merge message, collaborator notes, and removing merged worktrees.
---

# cloe-org PR review workflow

Distilled from real sessions (cloelib PR #595 rebase + merge, worktree cleanup) and the
workspace docs: `CLOE/FIXES.md`, `CLOE/NEXT_SESSION_ENV_VALIDATION.md`,
`CLOE/.github/colprac/README.md`, `cloelib/.github/pull_request_template.md`,
`cloelib/.github/workflows/`.

Workspace root: `$CLOE_ROOT` (this skill assumes the cloe-org repositories live in one
directory, e.g. `~/CosmoProjects/CLOE/`; adjust to your own layout). Canonical clones are
`cloelib/`, `cloelike/`, `cloe-org-environments/`, `.github/`. Each PR under review gets its
own git worktree next to them (e.g. `cloelib-pr595`, `cloelib-pr597`).

## Hard rules

- **Never run `git push` in any form.** The user always pushes. Give the exact command
  and wait for the user to paste the output. This includes `--force-with-lease`.
- Only `git add` / `git commit` when explicitly asked. Show what will be committed first.
  Stage named files only, never `git add .`.
- Never stage `PR_REVIEW_*.md`, `uv.lock`, `*.disabled` workflow files,
  `tests/validation_data/`, or other local review artifacts.
- The user often wants to be walked through git steps **one command at a time**. When
  asked, give one command, wait for the output, interpret it, then give the next.
- GitHub-hosted CI is the final authority. Local success is supporting evidence only.

## Repo conventions to enforce

- PR title must match `gh-<issue>: <description>` (CI check `PR Title`; no `#` after
  `gh-`). Example: `gh-580: Fix false-positive protocol and BACCO tests`. Bot PRs
  titled `docs: add ...` (allcontributors) are exempt.
- Branch off `main`, short-lived, one task per PR.
- At least one approval from someone with merge rights; authors do not approve their
  own PR. CI must pass on the latest commit.
- Code changes need tests; public API changes need docs (`docs/`, docstrings).
- No data files or binaries in commits. No committed commented-out code.
- Review comments are phrased as questions; use suggested changes for small fixes.
- Delete the source branch after merge.
- Do not squash during an ongoing review (reviewers lose track of new commits).
  Squash at merge time is fine and is the usual practice here.
- Reviewer checklist lives in `cloelib/.github/pull_request_template.md`: correct
  target branch, CI green on latest commit, still installable if imports added, coverage
  retained, no data files, README updated for new files, branch deleted after merge.

## Phase 1: gather PR facts (read-only)

```bash
gh pr view <N> --repo cloe-org/<repo> \
  --json title,state,baseRefName,headRefName,headRefOid,isCrossRepository,mergeable,mergeStateStatus,reviewDecision,commits,files,statusCheckRollup,url
gh pr diff <N> --repo cloe-org/<repo>
gh api repos/cloe-org/<repo>/compare/<headRefOid>...main \
  --jq '{status,ahead_by,behind_by,merge_base: .merge_base_commit.sha}'
```

`mergeStateStatus: BLOCKED` with passing checks usually means review required, not a
failure. Existing CI results predate any rebase and must be re-checked afterwards.

Before rebasing, check whether main already contains part of the PR. In #595 two of the
three hunks had already landed via other PRs; the rebase dropped them automatically and
only the BACCO `sigma8_0_cb` fix remained.

## Phase 2: set up the PR worktree

From the canonical clone:

```bash
git -C <repo> fetch origin
git -C <repo> worktree add ../<repo>-pr<N> origin/<headRefName>   # or -b review/pr-<N>
```

In the worktree, start with `git status --short --branch` and confirm it is clean.
If a worktree already exists, run `git worktree list` first.

## Phase 3: rebase onto latest main

```bash
git fetch origin main <headRefName>
git rebase origin/main
git status                      # confirm rebase finished, tree clean
git diff origin/main...HEAD     # confirm only the intended change remains
```

- On conflicts: resolve, `git add <file>`, `git rebase --continue`. Do not use
  `--skip` unless the commit is verifiably already upstream.
- Treat "Falling back to patching base and 3-way merge" as normal; check `git status`.
- The diff after rebase must match what the PR is supposed to do. Report any
  difference from the PR's original diff to the user.

## Phase 4: validate locally

Run inside the conda env `cloe-org-env` (the prompt shows it when active), using
Python/pytest from that env.

```bash
python -m pytest <affected test files>      # at minimum, impacted files
pre-commit run --all-files --show-diff-on-failure
git status --short --branch                 # still clean afterwards
```

Pre-commit runs ruff check/format, prettier, file hygiene hooks, and `ty`. CI pipeline
order is style, then tests, then build. Tests in CI run in the `cloe-org-env` environment
with extras `camb,classy,euclidemu2,baccoemu,hmcode2020emu,emantis,react,hiclassy,mgclassy,mochi_classy`.
If an optional backend cannot be installed locally, state exactly which tests could not
be validated.

## Phase 5: publish (user runs this)

Give the user, and never run it yourself:

```bash
git push --force-with-lease origin HEAD:<headRefName>
```

`--force-with-lease` protects against overwriting someone else's newer commits. A rebase
rewrites history, so tell collaborators. Suggested short note:

> I rebased PR #<N> onto the latest main before merging. The rebase rewrote the commit
> history, so I used `--force-with-lease` to update the PR branch safely. Local tests
> passed and fresh CI checks are running.

## Phase 6: watch CI, then merge

```bash
gh pr checks <N> --repo cloe-org/<repo> --watch
```

Wait until Tests and Build (not just Style) are green on the new head SHA. If checks do
not appear yet, wait a few seconds and re-run. Then recommend **Squash and merge**.

Commit title: the PR title plus the PR number, e.g.
`gh-580: Fix false-positive BACCO sigma8_0_cb test (#595)`.
Body: two or three lines on what changed and why, plus any note such as "rebased onto
latest main; other hunks already upstream".

If the PR touches the shared environment, follow the merge order in
`NEXT_SESSION_ENV_VALIDATION.md`: environments PR first, then consumer workflows (change
`ref: env-v2026.2` to `main` or a pinned merge SHA), then feature PRs.

## Phase 7: clean up merged worktrees

Remove a worktree only when its PR is merged **and** its remote branch is deleted.

1. List worktrees from the canonical clone:
   `git worktree list --porcelain` (do this for `cloelib` and `cloelike`).
2. For each branch, check the PR state and remote branch:
   `gh pr list --repo cloe-org/<repo> --state all --head <branch> --json number,state,mergedAt`
   `git ls-remote --heads origin <branch>`
   Note PR numbers can differ from folder names (folder `cloelib-367-euclidemu2` was PR
   #368), so match on branch name, not folder name.
3. Check each folder for local-only files:
   `git -C <worktree> status --short --untracked-files=all`
4. Copy untracked files worth keeping to `CLOE/_worktree-leftovers/<name>/`, then
   `git worktree remove <path>`. Only use `--force` after the backup, and only when the
   untracked files are the sole reason removal is refused.
5. `git worktree prune -v` to drop registrations whose folders are already gone.
6. Keep worktrees for open PRs, and for merged PRs whose remote branch still exists.
   Tell the user which branch to delete. Local branches are left alone unless asked.

## Report format

When summarizing a review state, give a table of worktree, PR number, state, remote branch
status, and cleanup action. Then list what remains (open PRs, review decisions, branches to
delete) and what could not be validated.
