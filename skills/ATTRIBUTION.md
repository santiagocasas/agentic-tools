# Attribution

The directories in [`skills/`](.) are **not** my work, with the exception of
`cloe-pr-review`, which is distilled from my own sessions and repository
conventions. Each skill belongs to its author and is subject to its own
license; nothing here is relicensed by being copied into this repository.

## Sources I recorded at install time

| Skill | Source |
| --- | --- |
| `compiler`, `research-manager`, `rigor-reviewer` | npm package `@orchestra-research/ara-skills` |
| `jupyter-notebook` | Apache License 2.0 — full text in [`jupyter-notebook/LICENSE.txt`](jupyter-notebook/LICENSE.txt) |
| `html-slides` | frontmatter declares `author: claude-office-skills`, `license: MIT` |
| `gh-cli`, `hf-cli`, `secret-scanning`, `documentation`, `find-skills`, `desloppify`, `jupyter-to-marimo` | community/agent-skill collections; installed from `~/.agents/skills` |
| `autofix`, `coderabbit-config`, `code-review`, `paperclip` | installed from `~/.claude/skills` |
| `graphify` | installed alongside the graphify tooling |
| `cloe-pr-review` | mine |

## Caveat

The skills were collected from local install directories that did not always
carry provenance metadata, so the right-hand column above is a record of
*where I got them*, not a verified upstream licence statement. Before
redistributing or vendoring any of them elsewhere, check the upstream project
for its license. If a license turns out to be incompatible with redistribution,
delete that directory — it is not load-bearing for anything else in this repo.

The ones I would verify first, because they are the biggest and least obviously
licensed: `graphify`, `desloppify`, `gh-cli`, `secret-scanning`, `hf-cli`.

## Product names

BlaBlador, SAIA, OpenCode, CLIProxyAPI, CodeRabbit, Hugging Face, Jupyter,
marimo, GitHub and the rest are trademarks of their respective owners. Their
appearance here is descriptive, not a claim of affiliation.
