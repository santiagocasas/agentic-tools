# Skills manifest

What is in [`skills/`](.), where each skill came from, and what was left out.

Every directory here is a self-contained skill: a `SKILL.md` with YAML
frontmatter (at minimum `name` and `description`), optionally plus reference
files. Drop a directory into any of the locations your agent reads — for
OpenCode that is `~/.config/opencode/skills/<name>/` — and it becomes
available.

## Included

### General workflow

| Skill | What it does |
| --- | --- |
| `documentation` | Write/maintain READMEs, API docs, architecture docs, runbooks. |
| `find-skills` | Discover and install agent skills for a given need. |
| `gh-cli` | Comprehensive `gh` reference: repos, issues, PRs, Actions, releases. |
| `secret-scanning` | GitHub secret scanning, push protection, custom patterns, alert triage. |
| `desloppify` | Multi-language codebase health scanner / debt cleanup plan. |

### Code review and PR hygiene

| Skill | What it does |
| --- | --- |
| `code-review` | CodeRabbit CLI reviews, saved fix prompts, auth troubleshooting. |
| `autofix` | Applies CodeRabbit PR review-thread feedback with per-change approval. |
| `coderabbit-config` | Create/update/validate `.coderabbit.yaml` through the official CLI. |
| `cloe-pr-review` | Worktree-per-PR review, rebase, local validation, squash-merge and cleanup for cloe-org repos. |

### Science and research

| Skill | What it does |
| --- | --- |
| `compiler` | ARA compiler: turn papers/repos/logs into a structured research artifact. |
| `rigor-reviewer` | Semantic epistemic review of an ARA (claims, evidence, calibration). |
| `research-manager` | End-of-turn recorder that crystallises decisions and claims into the artifact. |
| `paperclip` | Full-text search/read of PMC, bioRxiv, medRxiv and arXiv papers. |

### Codebase understanding and notebooks

| Skill | What it does |
| --- | --- |
| `graphify` | Turn code/docs/papers into a queryable knowledge graph (god nodes, communities, paths). |
| `jupyter-notebook` | Create, scaffold and edit `.ipynb` notebooks from bundled templates. |
| `jupyter-to-marimo` | Convert a Jupyter notebook to a marimo notebook. |

### Models and CLIs

| Skill | What it does |
| --- | --- |
| `hf-cli` | Hugging Face Hub CLI: auth, cache, repos, buckets, jobs, papers, endpoints. |
| `html-slides` | Build HTML slide decks. |

That is 18 skills, roughly 700 KB total.

## Not included

- **The GSD bundle** (~71 `gsd-*` skills). It is a large, fast-moving,
  separately versioned product, so vendoring a snapshot would be misleading.
  Install it from its own distribution instead — e.g. the
  `@opengsd/gsd-core` npm package, which also ships the `gsd-mcp-server` MCP
  server. Skills I had installed at the time of writing include
  `gsd-plan-phase`, `gsd-execute-phase`, `gsd-verify-work`, `gsd-code-review`,
  `gsd-debug`, `gsd-ship`, `gsd-new-project`, `gsd-map-codebase`,
  `gsd-graphify`, `gsd-mempalace-*`, plus the `gsd-ns-*` namespace shims.
- **Project-specific skills**: path layouts, repository names and internal
  conventions of private projects are the main place personal information
  leaks into a skill, so anything tied to a single private workspace was left
  out rather than genericised.
- **Anything that names a machine, account or credential.** Two skills were
  edited before inclusion (a workspace root path in `cloe-pr-review`); no
  other skill in this set referenced the local filesystem.

## Adding one

A skill is a directory with a `SKILL.md` whose frontmatter carries `name` and
`description`. The description is the trigger — it is what the agent matches
against — so write it as "use when ..." rather than as a summary. Keep any
extra material (templates, scripts, reference docs) inside the same directory
and reference it by relative path.
