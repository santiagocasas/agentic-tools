---
# FROZEN: archived Marp version (commit ee7b2b0). The source of truth is now
# slides_muenster-2026-12-10/index.html (SlideHouse). Edits here are not carried over.
marp: true
theme: default
paginate: true
size: 16:9
title: "Small agents, traceable science: from everyday workflows to an ontology of cosmology"
author: Santiago Casas
footer: "Small agents, traceable science · Münster, 10 Dec 2026"
---

<style>
  :root { --accent: #00549f; --accent2: #57ab27; --muted: #666; }
  section { font-size: 26px; padding: 50px 64px; }
  h1, h2 { color: var(--accent); }
  h2 { font-size: 40px; margin-bottom: 0.4em; }
  section.lead { display: flex; flex-direction: column; justify-content: center; }
  section.lead h1 { font-size: 54px; }
  section.lead h2 { font-size: 36px; color: #333; }
  section.part { background: var(--accent); color: #fff; display: flex; flex-direction: column; justify-content: center; }
  section.part h1, section.part h2 { color: #fff; }
  section.part footer, section.part::after { color: #cfe0f3; }
  .small { font-size: 0.72em; color: var(--muted); }
  .tiny { font-size: 0.6em; color: var(--muted); }
  .rule { border-left: 5px solid var(--accent); padding-left: 22px; }
  .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 36px; }
  .cols3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 24px; }
  .box { border: 2px solid #ddd; border-radius: 10px; padding: 12px 18px; }
  .prelim { color: #b5470b; font-weight: bold; }
  table { font-size: 0.8em; }
  code { font-size: 0.9em; }
  pre { font-size: 0.66em; }
</style>

<!-- _class: lead -->
<!-- _paginate: false -->
<!-- _footer: "" -->

# Small agents, traceable science
## from everyday workflows to an ontology of cosmology

<img src="img/santiago.jpg" alt="Santiago Casas" style="position:absolute;top:110px;right:85px;width:180px;height:180px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 4px #fff, 0 0 0 6px var(--accent);">

**Santiago Casas** <a href="https://orcid.org/0000-0002-4751-5138"><img src="img/ORCIDiD_iconvector.png" alt="ORCID" style="height:15px;width:auto;vertical-align:top;background-color:transparent;"></a> · RWTH Aachen (ERC RedH0T)

Münster · CMTC / CDSC · 10 December 2026

<a href="https://www.linkedin.com/in/santiago-casas-castro/" style="text-decoration:none;"><img src="img/linkedin.svg" alt="LinkedIn" style="height:16px;width:auto;vertical-align:-3px;background-color:transparent;"> <span style="font-size:0.62em;color:#0A66C2;">linkedin.com/in/santiago-casas-castro</span></a>

> Who wrote what, and who checked?

<!--
~30 s. Title, name, one-line promise. Thank Martin and the CMTC/CDSC hosts.
Photo, ORCID and LinkedIn ported from the HiRSE deck.
-->

---

## Where I come from

- **Cosmologist**: Bayesian parameter estimation for the nonlinear growth of structure
  Heidelberg → CEA Paris-Saclay → RWTH Aachen → Portsmouth
- **Euclid Collaboration**: co-maintain the cosmological likelihood pipeline
- **DLR / Helmholtz Metadata Collaboration**: ontologist, research data manager
- **Back at RWTH Aachen**: the Hubble tension, ERC Synergy project RedH0T
- Also: aiforscience.eu, Lightcone Research community

<div class="small">

This talk sits exactly at the overlap: *code I write with agents* and *metadata about what that code means*.

</div>

<!--
~40 s. Not a CV: establish both halves of the talk. The DLR stint is why the
metadata half is credible; cosmology is why the example is real.
-->

---

<!-- _class: lead -->

# The code was the easy part.
## Knowing what it means, and who checked it, is the rest.

<div class="small">

Agents now write a large fraction of my research code. They do not decide which
approximation is acceptable, and they do not keep track of who wrote which line
unless we make them.

</div>

<!--
~40 s. Thesis of the whole talk. Pause after the two lines.
Open-science angle for CMTC: TOP guidelines ask for transparency of data, code
and methods. With agents, "methods" now includes "which parts a machine did".
-->

---

## Plan for the next 40 minutes

<div class="rule">

**1 · Small agents**: endpoints, harnesses, skills, house rules, what goes wrong (≈17 min)

**2 · Traceability**: who wrote this line, how did we get to this number (≈12 min)

**3 · Everyday agents**: bots, to-do lists, memory (≈5 min)

**4 · Beyond code**: from *how the code was made* to *what the result means* (≈5 min)

</div>

<!--
~20 s. Signpost. Most of the talk is practical; the last five minutes are
where I am taking this next.
-->

---

<!-- _class: part -->
<!-- _footer: "" -->

# 1 · Small agents
## for everyday research workflows

---

## Four words I will keep using

<div class="rule">

**Model endpoint** — where the tokens come from. Commercial API, or *research-hosted*.

**Harness** — the program that drives the model and touches your files:
Claude Code, OpenCode, Hermes.

**Skill** — a folder of instructions + scripts a harness loads on demand. Portable.

**Agent** — a harness, a model and a skill, pointed at one task.

</div>

<!--
~60 s. Most important slide of part 1. If this lands, "one skill, three
harnesses" needs no further setup.
-->

---

## Where the tokens come from

| Endpoint | Who runs it | Access | Notes |
|---|---|---|---|
| **Blablador** | Helmholtz (FZ Jülich) | Helmholtz ID | OpenAI-compatible, open-weight models, aliases `alias-code`, `alias-fast`, `alias-huge` |
| **KISSKI / GWDG SAIA** | GWDG, Göttingen | Academic Cloud | OpenAI-compatible at `chat-ai.academiccloud.de/v1`; GWDG ships an `opencode.json` |
| Commercial APIs | Anthropic, OpenAI, … | credit card | strongest models; data leaves your institution |

<div class="small">

For most everyday glue work a small, research-hosted model is enough, and nothing leaves German research infrastructure.
SAIA does not offer the Responses API, so tools that need it require another tier.

</div>

<!--
~70 s. This is the slide most people here won't know. Many in the room have an
Academic Cloud account already (Uni Münster is a member of GWDG/KISSKI access? → check
before saying it). Blablador: open to Helmholtz and partners.
-->

---

## A lesson that costs money

<div class="cols">
<div>

**What happened**
- One long agent session on a commercial API
- **≈ $136 in four days**, mostly re-reading the same context
- Nobody noticed until the invoice

</div>
<div>

**What I do now**
- A **LiteLLM gateway** in front of every endpoint
- Per-project keys and budgets
- Small model by default, large model by explicit choice

</div>
</div>

<div class="small">

Agents are cheap per call and expensive per habit.

</div>

<!--
~60 s. People remember a number. Check the exact figure before the talk.
-->

---

## The harness I use: OpenCode

Open-source terminal agent. Works with **any** OpenAI-compatible endpoint,
so it works with Blablador and SAIA.

```bash
curl -fsSL https://opencode.ai/install | bash      # or: npm i -g opencode-ai
cd my-project && opencode
```

<div class="small">

Reads your repository, edits files, runs commands, but only what you allow.
Same idea as Claude Code or Codex; the difference is that you choose the model.

</div>

<!--
~45 s. Emphasise "any OpenAI-compatible endpoint".
-->

---

## Pointing it at a research endpoint

<div class="cols">
<div>

**Blablador**
```json
"blablador": {
  "npm": "@ai-sdk/openai-compatible",
  "options": {
    "baseURL": "https://api.helmholtz-blablador.fz-juelich.de/v1",
    "apiKey": "{env:BLABLADOR_API_KEY}"
  },
  "models": { "alias-code": {}, "alias-fast": {} }
}
```

</div>
<div>

**KISSKI / SAIA**
```json
"saia": {
  "npm": "@ai-sdk/openai-compatible",
  "options": {
    "baseURL": "https://chat-ai.academiccloud.de/v1",
    "apiKey": "{env:SAIA_API_KEY}"
  },
  "models": { "<model-id>": {} }
}
```

</div>
</div>

<div class="small">

In `~/.config/opencode/opencode.json` under `"provider"`. Keys always from the environment, never in the file.
Model IDs for SAIA: take them from GWDG's current list.

</div>

<!--
~50 s. Three lines matter: baseURL, apiKey from env, model names. Everything
else is boilerplate. Before the talk: paste the exact SAIA model id you use.
-->

---

## Two modes: Plan and Build

<div class="rule">

**Plan** — reads, greps, explores. Every edit and every command asks first.
Use it to *understand* and to *agree on an approach*.

**Build** — full tool access. Use it once you know what you want done.

</div>

<div class="small">

<kbd>Tab</kbd> switches mid-session. Each mode can have its own model: a large one to plan, a small one to type.

</div>

<!--
~45 s. The habit to sell: always start in Plan. Most failures I would not
repeat started in Build too early.
-->

---

## House rules: `AGENTS.md`

A plain file at the root of the repository. Every harness reads it before touching anything.

```markdown
## Editing Rules
- Keep custom relation terms in sync across the inline @context,
  ontology/cosmo-context.jsonld, and ontology/cosmo-onto.ttl.

## AI Assistance Record
- Treat direct user decisions, corrections, approval, and scientific
  direction as authoritative.
- Never invent token counts, costs, user approval, source verification,
  or scientific validation.
```

<div class="small">

Excerpt from the real `AGENTS.md` of one of my research repositories.
It is a contract with the agent, and a record for the reader.

</div>

<!--
~60 s. This is the cheapest, highest-value habit. Point at the last bullet:
an agent will happily write "validated by the author" unless told not to.
-->

---

## Keeping an agent in its box

<div class="cols">
<div>

**What I do**
- A separate, empty `$HOME` for agent sessions: no stray config, no old keys
- Short-lived API keys from the environment, never in files
- Plan mode first; Build only on a git branch
- No auto-commit, no push: a human reviews the diff

</div>
<div>

**What this is not**
- Not a filesystem sandbox: the agent can still read what your user can read
- Not protection against a malicious skill you installed yourself
- For that: a container or a separate machine account

</div>
</div>

<div class="small">

<code>HOME=/tmp/agent-home HERMES_HOME=/tmp/agent-hermes opencode</code>: configuration isolation you can verify in three commands.

</div>

<!--
~70 s. RDM people will ask about data protection; this is the honest answer:
isolation of configuration and credentials is cheap; real sandboxing needs a
container. Say which one you actually use.
-->

---

## Skills: portable instructions

A folder with a `SKILL.md`. The header says **what it does** and **when to use it**;
the agent loads it *on demand*, not into every prompt.

```
.opencode/skills/crosswalk-to-sssom/SKILL.md
~/.claude/skills/ai-provenance/SKILL.md
.agents/skills/<name>/SKILL.md
```

<div class="small">

Same folder format across Claude Code, OpenCode and Hermes: one skill, three harnesses.
A physics example: a skill that knows your Boltzmann code's parameter names (see CLAPP for CLASS).

</div>

<!--
~50 s. It is a filesystem convention, not a framework.
-->

---

## Where skills come from

**`skills.sh`**: a public registry. Browse it, and read the `SKILL.md` before you trust it.

```bash
npx skills search provenance
npx skills add noheton/f-ai2-r
npx @ara-commons/ara-skills          # ARA compiler + rigor reviewer
```

<div class="small">

This is executable code from the internet. Read it first, exactly as you would a pip package from an unknown author.

</div>

<!--
~40 s. The two skills named here come back in part 2.
-->

---

## Demo: Plan mode on a real question

> *"Why does query q7 say that DES Y3 and KiDS-1000 are in tension?"*

- OpenCode + small research-hosted model, **Plan mode**, on the ontology repository
- It reads the query, the ontology and the data, then explains
- Answer: an axiom declares *in tension with* **transitive**.
  Planck–DES and Planck–KiDS ⇒ DES–KiDS. Statistically, that does not follow.

<div class="small">

Recorded fallback ready. The bug was written by an agent and accepted by me; it comes back at the end.

</div>

<!--
~2 min live (or recorded). If live fails: switch to the recording without comment.
Do NOT let it fix in Build mode on stage; just show the diagnosis and the plan.
-->

---

## Failure modes I have actually seen

| What happened | Why | What fixed it |
|---|---|---|
| ≈ $136 in four days | one long session re-reading its own context | gateway, budgets, small model by default |
| "validated by the author" written into a record | the agent filled a field it could not know | an `AGENTS.md` rule: never invent approval |
| A proof that cites `/tmp/...` | the agent's scratch file, gone the next day | a reviewer skill that checks paths |
| A stale project manifest | nobody's job to update it | make it a step in the session checklist |
| A logic axiom that is valid but false | correct syntax, wrong physics | a domain expert reading the diff |

<div class="small">

None of these is exotic. All of them were invisible until someone looked.

</div>

<!--
~90 s. Every row is from my own repositories (cosmoonto, cosmicjellyfish).
The last row is the demo bug; it comes back at the end.
-->

---

<!-- _class: part -->
<!-- _footer: "" -->

# 2 · Traceability
## who wrote what, and who checked?

---

## Three questions, three scales

| Scale | Question | Tool |
|---|---|---|
| A line or a claim | Who wrote this, and who checked it? | **F(AI)²R** |
| A whole project | How did we get to this number, including the dead ends? | **ARA** |
| A scientific result | Which assumptions produced this number? | **an ontology** (part 4, briefly) |

<div class="small">

All three speak W3C PROV in some form. The framing across the three is mine, not the projects'.

</div>

<!--
~45 s. This table is the spine of part 2 and the bridge to part 4.
-->

---

## F(AI)²R: FAIR, re-read for AI-assisted work

Each FAIR axis gets an **authoring pass** and an **audit pass**; provenance is a PROV-O graph.

A claim climbs a verification ladder:

`unverified` → `needs-research` → `ai-confirmed` → **`human-confirmed`** → `source-vendored`

<div class="rule">

- **`human-confirmed`**: a human verified the source *and* the inference. An agent cannot grant it.
- A claim below `human-confirmed` cannot enter the final text.
- Going back down is an explicit invalidation, never a silent edit.

</div>

<div class="tiny">F. Krebs, "Who Did What, and Who Checked? Verifiable AI Provenance as an Executable Skill", arXiv:2607.25637 · github.com/noheton/f-ai2-r · noheton.github.io/f-ai-r. I am a user of this, not an author.</div>

<!--
~70 s. The point: the ladder makes "AI checked it" and "a human checked it"
two different states. CMTC open-science people will like the explicit refusal.
Credit Florian Krebs explicitly: I use it, I did not write it.
-->

---

<!-- _class: lead -->

An agent asks to mark its own work **human-confirmed**.

# REFUSED

Not a prompt asking it not to. **A validator that hard-fails.**

<div class="small">

`provlog.py promote --id c1 --to human-confirmed --agent alias-code` → non-zero exit.
The refusal itself is logged as an audit pass. With `--agent casas --note "reviewed the diff"` it goes through.

</div>

<!--
~40 s. From HiRSE demo 2, as one slide. The point is the mechanism: a rule
the prompt cannot talk its way past. "How much of this was AI?" then becomes
a query on the graph (`report`, `disclosure --format md`), not a memory.
-->


---

## The lightweight version I actually use

```turtle
agent:openai-gpt-5-6-terra a aiprov:AIAgent .

<.../entity/ontology-v03> a aiprov:HumanContribution ;
    rdfs:label "The author approved upgrading CosmoOnto to v0.3 with
                resolvable w3id IRI, reasoning axioms, ..." ;
    prov:wasAttributedTo agent:santiago-casas .
```

<div class="small">

From `provenance.ttl` in the ontology repository: one human-direction entry and one AI activity per substantive session, written by the agent under the `AGENTS.md` rules. Not every tool call: only what a reader needs.

</div>

<!--
~50 s. Being honest: the full ladder is heavy; this is what survives daily use.
-->

---

## ARA: agent-native research artifacts

A directory next to your code that records the **research path**, not just the result.

| Layer | Holds |
|---|---|
| `PAPER.md` | short manifest: what this is, where to look |
| `logic/` | claims, each with falsification criteria and proof |
| `src/` | configs, environment, seeds |
| `trace/` | exploration graph: experiments, decisions, **dead ends** |
| `evidence/` | raw tables, figure data |

Every entry carries a tag: `user` · `ai-suggested` · `ai-executed` · `user-revised`

<div class="tiny">ARA-Labs, "The Last Human-Written Paper: Agent-Native Research Artifacts", arXiv:2604.24658</div>

<!--
~60 s. Cosmologists know: the unpublished dead ends are where the real analysis
choices hide. ARA is the first tool I've seen that tries to keep them.
-->

---

## Three months of ARA on my own cosmology code

**cosmicjellyfish**: JAX-based nonlinear power spectra and Fisher forecasts

<div class="cols">
<div>

- **30 sessions**, 19 Aug → 3 Nov
- **122 trace nodes**
  71 experiments · 48 decisions · 2 questions · 2 dead ends
- **4 claims**, all with falsification criteria

</div>
<div>

Provenance tags (occurrences):

| tag | count |
|---|---|
| `ai-executed` | 284 |
| `user` | 105 |
| `ai-suggested` | 35 |
| `user-revised` | 16 |

</div>
</div>

<!--
~50 s. The ratio is the slide: most actions are AI-executed, but the user
entries are where the direction comes from. Tag counts are occurrences, not
hours or people. Optional: screenshot of tools/render_tree.py output here.
-->

---

## A trace a physicist recognises

**N92**: ~10% gap in the marginalised error on 10⁹A<sub>s</sub> between two emulator back-ends.

**Objection**: "both use Eisenstein–Hu, they should agree."

**N93**: the agent checks. They are *different* EH fits:
EH with wiggles in one, no-wiggle EH + Bartlett et al. corrections in the other.
A hybrid test shows the linear input explains essentially the whole gap.

**N94** · tag `user`:
> Accept ~10% agreement *for the current scope*; prioritise the release.
> Not an endorsement of a universal precision threshold.

<!--
~90 s. Everyone has hunted a discrepancy like this. Here the whole chain of
reasoning is recorded, and the decision at the end is explicitly human,
with its scope written down. That is the "what stays human" point, from a
real record rather than argued in the abstract.
-->

---

## What the record does not show

- **2 dead ends out of 122 nodes.** Real research has far more.
  The agent decides what counts as a dead end; failures get recorded as "resolved experiments".
- **4 claims out of 122 nodes.** Turning experiments into claims is slow and human. Probably as it should be.
- **Stale manifests and temporary paths** in proofs: a reviewer agent catches them, a human has to fix them.

<div class="small">

Provenance tools record what the agent chose to record. Treat them as a lab notebook written by a fast, literal assistant.

</div>

<!--
~50 s. Honesty slide. It earns the credibility for the checklist that follows.
-->

---

## An open-science checklist for agent-assisted code

<div class="rule">

**Disclose** which parts were AI-generated, with which model and endpoint, in a machine-readable file next to the code.

**Separate** "the agent did it" from "a human checked it": two states, never merged silently.

**Keep the rules** (`AGENTS.md`, skills) in the repository: they are part of the method.

**Record the dead ends**, not just the final code: they are where the analysis choices hide.

**Name the human** who accepted each tolerance, threshold or approximation, and its scope.

</div>

<div class="small">

Maps onto what CMTC already asks for under the TOP guidelines: transparency of data, code *and* methods.

</div>

<!--
~80 s. This is the slide for the CMTC open-science people. Each line is
something shown earlier in the talk. Invite them to disagree.
-->

---

<!-- _class: part -->
<!-- _footer: "" -->

# 3 · Everyday agents
## small, boring, useful

---

## Bots: a chat message becomes a task

<div class="cols">
<div>

**Hermes** (open-source agent, runs on a server)
- Reads a Matrix/chat message, picks a skill, does the task, reports back
- Same skills folder as OpenCode
- Ran the validation and data-property fixes for the ontology

</div>
<div>

**Example: PR triage** on `cloe-org/cloelib`
(Euclid likelihood library, I co-maintain it)
- "Why is PR #257 stuck?" in a Matrix room
- Bot, via `gh`: last CI run 7 May, **`Style (pre-commit)` failed**, so `Tests` and `Build` never ran
- A lint failure hiding behind a physics PR; a human still fixes, approves, merges

</div>
</div>

<div class="small">

Runs through the same gateway and budget as everything else. Bot replies only when mentioned, only to an allow-listed user.

</div>

<!--
~80 s. HiRSE demo 3 in one slide. Snapshot from May 2026 (HiRSE); PR #257 has
since been merged (Oct 2026), so say "back in May". Link the Matrix setup
(backup slide) instead of showing it. Fragile parts: rate limits, lost
sessions, and an allowlist typo looks like silence.
-->

---

## Rules, memory, trace

<div class="cols3">
<div class="box">

**Rules**
`AGENTS.md` per repository
what the agent may do, how to test, what never to claim

</div>
<div class="box">

**Memory**
Anytype, via its API
the agent reads and updates my to-do list and notes across projects

</div>
<div class="box">

**Trace**
ARA in the repository
what was tried, decided and abandoned

</div>
</div>

<div class="small">

None of this is clever. It is the boring part that makes agent output something you can sign.

</div>

<!--
~60 s. Optional: replace each box with a screenshot (AGENTS.md excerpt, Anytype
task view, one ARA node).
-->

---

## Where I draw the line

<div class="cols">
<div class="box">

**Automate freely**
- Thin API wrappers, glue scripts
- Slide and page builds in CI
- Sharing one skill folder across harnesses

<span class="small">Cheap to check, cheap to redo.</span>

</div>
<div class="box">

**Automate with guardrails**
- Model extraction only as a *fallback* after deterministic parsing
- Human review before anything is published
- Invariants a prompt cannot talk its way past

<span class="small">Plausible is not the same as correct.</span>

</div>
</div>

<div class="small">

The line is accountability, not difficulty.

</div>

<!--
~40 s. From the HiRSE closing. Bridge into part 4: the hard cases are the ones
where "looks right" and "is right" diverge.
-->

---

<!-- _class: part -->
<!-- _footer: "" -->

# 4 · Beyond code
## from how the code was made to what the result means

---

## The same question, one level up

Provenance tells us *how the code was made*. In my field we also need *what the result assumed*.

| subject | relation | object |
|---|---|---|
| DESI DR2 BAO + BBN | *assumes* | flat ΛCDM |
| DESI DR2 BAO + BBN | *uses prior* | ω<sub>b</sub> from BBN |
| H<sub>0</sub> = 68.51 ± 0.58 | *was generated by* | DESI DR2 BAO + BBN |

<div class="small">

An **ontology**: an agreed vocabulary of things and relations that software can check.
Writing one by hand took years of an expert's time; with agents doing the typing it becomes a side project. Someone still has to own the meaning.

</div>

<!--
~70 s. Keep this light. No OWL, no RDF. One sentence on the word
"ontology", one example, one claim: agents make it tractable.
-->

---

## Looked right, physically wrong

```turtle
cosmo:inTensionWith a owl:SymmetricProperty, owl:TransitiveProperty .
```

- Agent-written, syntactically valid, passed the reasoner
- Planck ↔ DES and Planck ↔ KiDS ⇒ the reasoner **infers DES ↔ KiDS**
- Statistically that does not follow, and in practice DES and KiDS agree

<div class="rule">

Symmetric: fine. Transitive: wrong. Something that *is* transitive: "was derived from".

</div>

<div class="small">

Every validator was green. Only a domain expert could catch it. (This is the bug from the demo.)

</div>

<!--
~60 s. The most important honest slide. It also answers "why not let the agent
build the whole ontology?".
-->

---

## One standard, used twice

<div class="cols">
<div class="box">

**How the code was made**
agent `ai-executed` an edit
human `user` accepted the scope
→ `prov:wasAttributedTo`, `prov:wasGeneratedBy`

</div>
<div class="box">

**How the number was made**
DESI DR2 BAO + BBN *generated* H<sub>0</sub> = 68.51
using prior ω<sub>b</sub> from BBN
→ `prov:wasGeneratedBy`, `prov:used`

</div>
</div>

<div class="small">

Traceable science is the same question at two scales: *where did this come from, and who checked it?*

</div>

<!--
~45 s. Closing synthesis. Ties the two halves.
-->

---

## What stays human

<div class="rule">

**Deciding what a concept means**: are these two numbers the same quantity?

**Accepting a tolerance, with its scope**: N94, "for the current scope".

**Signing a claim**: `human-confirmed` is not an agent's to grant.

**Catching the axiom that is valid but false**: transitive tension.

</div>

<div class="small">

Agents are fast at syntax and consistency. Meaning and responsibility stay with us.

</div>

<!--
~45 s.
-->

---

<!-- _class: lead -->
<!-- _paginate: false -->

# Thank you

You do not need a big agent. You need **small ones** that respect provenance and scientific constraints.

<img src="img/santiago.jpg" alt="Santiago Casas" style="position:absolute;bottom:70px;right:95px;width:150px;height:150px;border-radius:50%;object-fit:cover;box-shadow:0 0 0 4px #fff, 0 0 0 6px var(--accent);">

**Want to try it?** OpenCode + Blablador or SAIA, an `AGENTS.md`, and one provenance file per project.

**Want to argue about it?** What *is* a parameter in your field? I'm here all afternoon.

<div class="small">

aiforscience.eu · noheton.github.io/f-ai-r · github.com/ARA-Labs/Agent-Native-Research-Artifact · opencode.ai
Ontology paper: arXiv soon · CosmoGold, IAP Paris, 18 Dec
<img src="img/linkedin.svg" alt="" style="height:13px;width:auto;vertical-align:-2px;background-color:transparent;"> linkedin.com/in/santiago-casas-castro · <img src="img/ORCIDiD_iconvector.png" alt="" style="height:13px;width:auto;vertical-align:-2px;background-color:transparent;"> 0000-0002-4751-5138

These slides were made with AI agents driving OpenCode, under the same rules: this talk is its own demo.

</div>

<!--
Invitation. For CDSC: model reduction ≈ emulators; for CMTC nonlinear
people: nonlinear structure formation. Both are good conversation openers.
-->

---

<!-- _class: part -->
<!-- _footer: "" -->

# Backup

---

## Backup: is H<sub>0</sub> always H<sub>0</sub>?

![w:1100](img/whisker.png)

<div class="tiny">

18 published analyses, transcribed into a graph. <span class="prelim">Preliminary, unreviewed compilation.</span>

</div>

<!--
~60 s. Hook only, we come back to it at the end.
Point: the local distance ladder measures an expansion rate at z≈0. The CMB
value is a parameter of flat ΛCDM fitted at z≈1100. Same symbol, then we compute
"a 5σ tension" between them. Right panel: one filter ("no CMB data, no CMB prior")
and the picture changes. That filter is only possible because the assumptions
are recorded in a form software can read.
"Keep this question in your head; I'll come back to it in 30 minutes."
-->

---

## Backup: ask the graph a question

![w:1100](img/whisker.png)

<div class="small">

One query, *no CMB data and no CMB-derived prior*: largest pairwise difference 7.1σ → 5.0σ. Only the admitted assumptions changed.

</div>

<!--
~60 s. One picture only: the same 18 published H0 values, filtered by one
recorded assumption. The tension is a function of the assumptions you admit;
once they are recorded, that function is computable.
Numbers preliminary (1D Gaussian differences, unreviewed rows).
-->

---

## Two meanings of "ontology"

<div class="cols">
<div class="box">

**Philosophy**
What exists? What does a symbol refer to, and does that survive when the theory changes?

</div>
<div class="box">

**Computer science**
An agreed vocabulary of *kinds of things* and *relations*, written so that software can check and reason over it.

</div>
</div>

<div class="small">

This talk is about the second, with one design decision borrowed from the first:
if ΛCDM is replaced, "H<sub>0</sub> as a model parameter" may not survive, but relations such as
"this dataset constrains that distance ratio" will. So the design records **relations first**.

</div>

<!--
~70 s. Structural realism, named once at most, in passing. Theorists in the
room (nonlinear dynamics) will recognise "what survives a change of model".
-->

---

## Every statement is a sentence of three words

| subject | relation | object |
|---|---|---|
| DESI DR2 BAO + BBN | *assumes* | flat ΛCDM |
| DESI DR2 BAO + BBN | *uses prior* | ω<sub>b</sub> = 0.02218 ± 0.00055 (BBN) |
| DESI DR2 BAO + BBN | *was computed with* | Cobaya, CAMB |
| H<sub>0</sub> = 68.51 ± 0.58 | *was generated by* | DESI DR2 BAO + BBN |

<div class="small">

Not a database schema: a schema belongs to one database; an ontology is shared by groups that never coordinated.
The last relation is W3C PROV, the same standard as in part 2.

</div>

<!--
~60 s. Real row from the compilation (arXiv:2503.14738, Eq. 14, Eq. 19).
-->

---

## Other fields already did this

- **Gene Ontology** (biology, 1998): three model-organism databases agreed on terms;
  systematic comparison of gene function became possible
- **CF conventions** (climate): the shared metadata under model intercomparison
- **PDG and HEPData** (particle physics): curated values, averages, machine-readable tables
- **IVOA, Unified Astronomy Thesaurus** (astronomy): catalogues and keywords, *not yet inference*

<div class="small">

Each began with a few groups and one concrete pain, and grew by being useful.

</div>

<!--
~50 s. For the RDM people: NFDI consortia (PUNCH4NFDI for astro/particle) are
the natural home; say so only if asked.
-->

---

## Why nobody did it for cosmological inference

<div class="rule">

**Deciding what the concepts are.** Is S<sub>8</sub> one thing? Is H<sub>0</sub> from the distance ladder the same kind of thing as H<sub>0</sub> from the CMB?

**Writing axioms that are actually true.** Formal logic is unforgiving; physics is full of "usually".

**Aligning with standards** (PROV, RO-Crate, DCAT) so other tools understand it.

**Populating it.** Hundreds of papers, each with priors, data releases and codes hidden in prose and footnotes.

</div>

<div class="small">

The first is science. The other three were years of a full-time ontologist's work.

</div>

<!--
~70 s. This is the "why hard by hand" slide.
-->

---

## Where agents change the economics

| Task | By hand | With agents |
|---|---|---|
| Draft classes and relations from a description | days | an afternoon, then review |
| Extract constraints, priors, codes from papers | days per paper | minutes per paper, then check |
| Plain-English question → SPARQL query | needs a specialist | drafted, then run |
| Validate syntax, consistency, alignment | tedious | automatic |

<div class="small">

The agent does the typing. The ontology carries the meaning. **Someone has to own the meaning.**

</div>

<!--
~60 s. The hinge sentence of the whole talk is the last line.
-->

---

## What exists today

![bg right:42% contain](img/cosmo-onto-hierarchy.png)

- **CosmoOnto v0.3**: 24 classes, 18 relations, 262 statements
- Built on W3C PROV: an inference *is* a PROV activity
- Resolvable identifiers, documentation generated from the file
- A compilation of **~30 published H<sub>0</sub> and w<sub>0</sub>w<sub>a</sub> analyses**, with sources, data products, priors, codes
- Every number has a location in its paper and a *to verify* flag

<div class="tiny"><span class="prelim">Compilation first-pass, not yet reviewed by a human.</span></div>

<!--
~50 s. Keep it short; numbers, not syntax.
-->

---

## Thirty results, joined

![bg right:58% contain](img/kg-h0-w0wa.png)

- Boxes: analyses, coloured by assumed model
- Grey words: data products, larger = reused more
- **12 of 29 analyses use DESI DR2 BAO**
- The local distance ladder shares **no data product** with the CMB/BAO block

<div class="small">

"How many independent H<sub>0</sub> measurements exist?" is usually argued from memory. The graph answers it by counting.

</div>

<!--
~60 s. Point at desi-dr2-bao in the middle and the green island top right.
-->

---

## The ontology grounds AI in turn

- **Asking an LLM** "is there an S<sub>8</sub> tension?" gives a fluent answer with no record of which analyses, priors or models it compared
- **Free extraction** from papers gives numbers without their assumptions
- **Ontology-guided extraction** forces every number into a slot: model, data, prior, code, location in the paper

<div class="rule">

Experiment in preparation: free vs generic schema vs ontology-guided extraction, plus an "LLM as oracle" baseline.

</div>

<div class="small">

AI makes the ontology tractable; the ontology tells the AI which assumptions sit behind each result.

</div>

<!--
~60 s. Say clearly that the ablation is running / planned, no numbers yet.
-->

---

## Backup: why not just a YAML file or a database?

- A YAML file belongs to me; an ontology is a vocabulary *others can reuse without asking me*
- Relations have meaning a reasoner can use: *derived from* is transitive, *degenerate with* is symmetric
- Alignment with PROV means provenance tools understand the graph without knowing cosmology
- In practice: **I keep the YAML** (it is easy to edit) and **generate the graph** from it

<!--
The honest answer: the ontology is the contract; YAML is the input format.
-->

---

## Backup: what the ontology does *not* do

- It does not compute tensions: a script does, and the graph records how
- It does not validate physics or replace a likelihood
- It makes inputs **findable** and outputs **attributable**

<div class="small">

Saying this up front defuses "so it's just a database schema?".

</div>

---

## Backup: the same pattern on metadata crosswalks

<div class="cols">
<div class="small">

A **crosswalk** maps DataCite `creator` → Dublin Core `contributor`. They ship as PDF, XSL, prose; `m2s3om_graph` turns them into SSSOM, one TSV row per rule.

- Parsers find **≥ 8 rules** → deterministic wins; the model may only *add* misses
- Fewer → hand the document to Blablador
- Every rule carries type, confidence, source snippet

</div>
<div>

![w:500](img/Mainfindings.png)

</div>
</div>

**37 crosswalks · 26 SSSOM files · 1,072 rules.** The biggest one needed **zero** model calls.

<div class="tiny">codebase.helmholtz.cloud/santiago.casascastro/MetadataMappingSssOM · Helmholtz Metadata Collaboration (DLR)</div>

<!--
From HiRSE. The figure shows 51% automated (poster run); a later rerun gave 62%.
Use if someone asks "where else does deterministic-first, model-as-fallback apply?".
-->

---

## Backup: the honest state of metadata mappings

<div class="cols">
<div>

![w:480](img/Metadata-graph.png)

</div>
<div>

20 metadata standards, 23 crosswalk edges.

<span style="color:#50C878;font-weight:bold;">Green</span>: extracted deterministically.
<span style="color:#FFB84D;font-weight:bold;">Orange</span>: the model had to guess.

**23 edges. Two are green.**
That ratio is the honest state of the field.

</div>
</div>

<!--
From HiRSE. Parallel to cosmology: most of the "mapping" knowledge lives in
prose, which is exactly where a plausible-but-wrong answer hides.
-->

---

## Backup: Hermes in five commands

<div class="cols">
<div>

```bash
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
hermes setup          # model, provider, keys
hermes chat           # interactive
hermes gateway setup  # Matrix / Slack / ...
hermes doctor         # health check
```

Everything lives under `~/.hermes/`.

</div>
<div>

```yaml
# ~/.hermes/config.yaml
model:
  default: alias-code
  provider: blablador
providers:
  blablador:
    key_env: BLABLADOR_API_KEY
fallback_providers: [alias-huge]
```

</div>
</div>

<div class="small">

Matrix: bot account + room, `MATRIX_ALLOWED_USERS=@you:server`, `require_mention: true`. Allowlist the *exact* MXID: failures look like silence. `gh auth login` separately.

</div>

<!--
From HiRSE demo 3 setup. Warn: a silent fallback to a free model when auth
expires is itself a failure mode (silent degradation). Pin it or log it.
-->

---

## Backup: Hermes vs OpenCode

| | OpenCode | Hermes |
|---|---|---|
| Shape | a session you open | a daemon that stays up |
| Surface | terminal, IDE | Matrix, Slack, cron, webhooks |
| Skills | `SKILL.md` folders | same format + registry, updates, audits |
| Config | `opencode.json` | `~/.hermes/config.yaml` |

<div class="small">

One skill folder (e.g. `ai-provenance/`) installed once works in Claude Code, OpenCode and Hermes. The rules travel with the repository, not with the tool.

</div>

<!--
From HiRSE ("one skill, three harnesses" + comparison table).
-->
