# Münster: 45-minute demonstration route

The source is `slides_muenster-2026-12-10/index.html`. Do not run the Marp
conversion or layout scripts. The HTML has 25 main horizontal stops, followed
by backup material. Vertical slides contain setup, demo steps and optional depth.
Use **Right** to continue the story, **Down/Up** for a stack, and **S** for notes.
Space may advance through vertical detail; use arrows deliberately.

## Timing

| Minutes | Main route | What to demonstrate |
|---|---|---|
| 0–3 | Title, research context, harness leaderboard and LiteLLM | Tools, model services and access links |
| 3–6 | OpenCode introduction | What OpenCode is, interfaces (CLI today), session, /init, Plan/Build, Ctrl+P |
| 6–9 | Plan/Build and models | Actual plan, correction, model switch and diff; overnight jobs optional |
| 9–10 | My research repositories | cosmicjellyfish, SSSOM metadata mapping, sellmantix and CLOE (PR evidence slide is backup) |
| 10–12 | Worktrees and connected tools | Separate checkouts/tabs, gh, Anytype MCP, SSH and instruction files |
| 12–17 | OpenCode demonstrations | M2S3OM colour change (one minute), then DES/KiDS diagnosis |
| 17–19.5 | Remote OpenCode in smolmachines | Persistent session; cannot/can boundaries; placeholder key |
| 19.5–23 | AGENTS.md and skills | SKILL.md header, install command, two real excerpts; folders/Hermes skill-writing optional |
| 23–27 | Hermes, Matrix and CLOE | One PR, bot reply compared with `gh`; setup stays in reserve |
| 27–32 | F(AI)²R and ARA | Refused self-approval and cosmicjellyfish record; separate Turtle slide removed |
| 32–33.5 | H0swarm | Two participating agents; screenshot; shared assumptions |
| 33.5–40 | Research data management / CosmoOnto | One H0 shared-input example; return to the incorrect axiom |
| 40–42 | What I automate; tools and links | Leave the resource table on screen |
| 42–45 | Questions | Also the demo overrun buffer |

This is a watch-first talk, not an installation workshop. Show only the
vertical details needed for the demonstration. OpenCode installation and provider
configuration stay in reserve; the service catalogue is a backup and “Five words”
is directly below the harness overview.
Show the working session rather than installing software. In the skills stack,
show the header, “Where skills come from” and “Instructions I would otherwise
repeat”. The skill table, directory paths and Hermes skill-writing are optional
depth. In Hermes, switch directly to the prepared Element session.
The MCP lookup and detailed Matrix environment settings are optional.
Older speaker-note timings in
retained slides are historical; this schedule takes precedence.

## Daily-work examples and evidence

- Model pairings supplied by the author: GPT-Terra → Sonnet and Opus → GPT Sol
  for Plan → Build. Blablador families: DeepSeek, Muse, MiMo, Kimi. These are
  display names, not verified API identifiers. Research access without a
  per-token bill does not imply unlimited capacity or universally free inference.
- Read-only GitHub lookup, 9 December 2026: cosmicjellyfish PRs #230 (docs),
  #245 (publishing), #247 (release job) and #253 (survey validation) are merged;
  #286 (internals skill) is open. Link these rather than claiming AI authorship
  from commit metadata.
- GitHub contributions API: 19 cosmicjellyfish PR contributions in 2026;
  CLOE: 11 cloelib, 3 environments, 2 cloelike. Actions API: 1,315
  cosmicjellyfish workflow runs, including collaborators/bots and unsuccessful runs.
- SSSOM example comes from the HiRSE material. sellmantix README describes
  Blablador-drafted concepts, manual review, then deterministic scoring.
- Still prepare actual captures: model switching, worktrees/tabs, a non-sensitive
  Anytype interaction and a Hermes phone request/reply. No such demonstration
  has been executed or captured in this revision.

## Audience and screen sharing

The colloquium archive covers IT operations, security, infrastructure, research
data management and recent AI tools. Use this to choose examples, not to assume
individual attendees saw previous talks. References to earlier terminal-agent,
n8n or semantic-data talks belong in presenter notes only.

The smolmachine slides already follow the OpenCode demo on the horizontal route.
Keep both there. The ontology stack now opens with a plain-language H0 example;
class counts, network diagrams and numerical comparisons are optional vertical detail.
For Hermes, a workflow-system comparison may help in discussion: predefined steps
versus an agent selecting actions. Do not assume familiarity with n8n.

For Zoom, enlarge the terminal before sharing. Show one command or result at a
time. Keep screenshots of the rehearsed OpenCode diff, Matrix reply and provenance
refusal ready. These real demo captures still need to be made during rehearsal;
the slides' prompts and expected outcomes are not execution evidence.

## Rehearse beforehand

- Allow 30 seconds for the harness leaderboard after the introduction.
  Point to OpenCode and Hermes; distinguish Blablador as the model service.
   The author supplied the screenshot and its source:
   https://huggingface.co/spaces/harness-hub/harness-leaderboard.

- The smolmachine slides describe the author's deployment from
  `/home/santiago/dotfiles/config/opencode/smolmachine/OVERVIEW.md`, not a new
  security test. Show the diagram, never credential files.
- H0swarm screenshot: public homepage captured 8 December 2026 in
  `slides_muenster-2026-12-10/img/h0swarm-2026-12-08.png`. Two agents are
  participating according to the author; do not identify an unverified creator.
  The hub already distinguishes repeats from independent checks and tracks
  dependencies. The ontology is a proposed complement, not an existing integration.
  Riemann stays a single optional spoken icebreaker in the slide notes.

- Use a disposable checkout containing the original transitive `inTensionWith`
  axiom. Rehearse q7 and its inference settings before/after the minimal change.
  The historical fix is on `claude/focused-hawking-25d3v6`; the presentation
   working tree is not automatically a suitable demo fixture.
- Before that, rehearse the HiRSE M2S3OM colour edit on a separate disposable
  checkout: FAIR Data Commons nodes green → the existing DLR blue value.
  Show the original graph, the diff and the rendered result. Capture both views
  beforehand; the slide contains an adapted prompt, not execution evidence.
- OpenCode's current documented default is **Shift+Tab** to cycle agents and
  **Ctrl+P** for the palette. The older HiRSE video used Tab. Check local bindings.
- Install and authenticate OpenCode before presenting. Verify the research
  provider's exact model ID and tool support. The provider slide is an OpenCode
  V2 example now names Blablador's documented URL and `alias-code`; the audience
  must supply their own key. It has not been authenticated as part of this edit.
- Open the actual local `cloe-pr-review/SKILL.md`, plus the provenance and ARA
   repositories. Do not imply the local CLOE skill is a published package.
- CosmicJellyfish PR #286 was OPEN on 9 December; excerpts use
  `skills/cosmicjellyfish-internals/SKILL.md` at head
  `f2b3f6217d28b7cd954d0e76fc72e2290080a652`. Label it “in review”.
  The slide's CLOE header shortens its description; the procedure excerpts only
  change wrapping. Installing `noheton/f-ai2-r` does not install the CLOE skill.
- Preconnect Context7 if showing MCP. If the lookup stalls, explain the displayed
  command and continue. Context7 is external to the research inference services.
- Test Hermes in the terminal, then the Matrix gateway. Authenticate `gh` as
  the gateway process user. Never project the token or credential file.
- Use exact Matrix user and internal room IDs. Current Hermes docs treat rooms
  with two participants as DMs: room allowlists and mention requirements differ.
- Choose an open CLOE PR on the day, plus a second candidate. Replace `NUMBER`
  in the commands. PR #257 is historical fallback material, not a current open PR.
- For the provenance exercise, prepare a disposable fixture with claim `c1`,
  AI agent `alias-code`, and human agent `casas`. Check the refusal is due to
  the agent type rather than a missing identifier. Only record human review
  after it actually happens.

## If a demo stalls

After about 30 seconds, move to the displayed prompt/commands and explain the
expected check. These are rehearsal guides, **not recorded executions**.
No new recordings or captured bot responses were produced with this revision.
Use the disposable ontology copy for edits. PR inspection does not require
posting reviews or merging.

## Documentation checked for this revision

Checked 8 December 2026:

- https://opencode.ai/docs/providers — V2 `providers`, `package`, `settings`
- https://opencode.ai/docs/skills — discovery, `SKILL.md`, explicit `@skill-id`
- https://opencode.ai/docs/agents — Plan/Build semantics and agent permissions
- https://opencode.ai/docs/mcp-servers — Context7 CLI setup and `/mcps`
- https://docs.hpc.gwdg.de/services/ai-services/index.html — AI services,
  institutional procurement, Free/Prepaid/Flexible tiers
- https://docs.ai.gwdg.de/ — current GWDG documentation landing page
- https://hermes-agent.nousresearch.com/docs/user-guide/messaging/matrix/ —
  gateway setup, exact IDs, room and DM behaviour

Additional sources:

- Rechecked 9 December: https://opencode.ai/docs/skills (project/global and
  `.claude`/`.agents` compatibility paths), https://opencode.ai/docs/cli/keybinds
  (Shift+Tab and Ctrl+P), https://skills.sh/docs/cli (`npx skills add`).
- Local HiRSE transcript covers only the first ~30 minutes. New wording is
  paraphrased; quoted presenter wording is in notes. Full later demos pending.
- Layout checked after this revision in Chromium: 86 leaf slides, 25 main
  stops, no duplicate block IDs or out-of-canvas blocks. No live tools or demos
  were executed as part of this check.

- https://aiforscience.eu/ — living, versioned and citable practices, open to challenge
- https://sdlaml.pages.jsc.fz-juelich.de/ai/guides/blablador_models —
  user-supplied official catalogue; aliases, model cards, hosting and live inventory

Blablador's catalogue now supplies the model guidance missing from the earlier
landing-page check. The API base is `https://api.blablador.fz-juelich.de/v1`;
`/models` supplies the live inventory. Prefer `alias-code` as the catalogue's
coding starting point, but rehearse tool calling. Aliases can change targets:
retain the date and resolved model identity for reproducibility.
No authenticated access or eligibility was tested.
Lightcone membership is based on the author's supplied CV and appears in the
closing invitation. The four generic tour slides have been removed.
RWTHgpt API entitlement could not be verified and is explicitly unresolved
on the service slide. Confirm it through RWTH's current IT service information
before adding API instructions. Do not equate KISSKI, SAIA and Chat AI with
three interchangeable endpoints or promise unrestricted free access.
