#!/usr/bin/env python3
"""Ask alias-clef which Blablador model to use.

    python3 blablador/clef-router.py "Refactor 40 Python files, keep imports consistent"

Every model in models.json is a candidate. Clef accepts at most 26 options per
question, so when the field is wider than that the script routes in stages: it
first picks a group of models, then picks one model inside the group.

Prints the request it would send; add --send to POST it and print the answers.
Needs BLABLADOR_API_KEY only for --send and --check.

Stdlib only. Does not depend on the rest of this repository.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

DEFAULT_MODELS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models.json")
ENDPOINT = "https://api.blablador.fz-juelich.de/v1/systemone"
MODELS_URL = "https://api.blablador.fz-juelich.de/v1/models"

# Hard limit enforced by the service: "at most 26 options for this model".
MAX_OPTIONS = 26

STABILITY_ORDER = ["stable", "experimental", "descriptive"]


# --------------------------------------------------------------------------- io

def load_models(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def by_id(catalogue: dict) -> dict[str, dict]:
    index: dict[str, dict] = {}
    for model in catalogue["models"]:
        for model_id in model["ids"]:
            index[model_id] = model
    return index


def resolve(catalogue: dict, wanted: list[str]) -> list[dict]:
    """Map each requested id to its model entry, preserving order, dropping dupes."""
    index = by_id(catalogue)
    seen: set[str] = set()
    picked: list[dict] = []
    for model_id in wanted:
        model = index.get(model_id)
        if model is None:
            raise SystemExit(
                f"unknown id: {model_id!r}\n"
                f"known ids: {', '.join(sorted(index))}"
            )
        if model["name"] in seen:
            continue
        seen.add(model["name"])
        picked.append(model)
    return picked


def primary_id(model: dict) -> str:
    """The id a person should write in code: an alias if one exists."""
    for model_id in model["ids"]:
        if model_id.startswith("alias-"):
            return model_id
    return model["ids"][0]


# ------------------------------------------------------------------ rendering

def describe(model: dict) -> str:
    ctx = model["context"] if model["context"] else "n/a"
    use = "; ".join(model["use_for"]) or "-"
    skip = "; ".join(model["skip_if"]) or "-"
    flags = []
    if model["licence"] != "open weights":
        flags.append(f"licence={model['licence']}")
    if model["gated"]:
        flags.append("gated")
    flag_text = f" | {' '.join(flags)}" if flags else ""
    if model["kind"] == "chat" and model["endpoint"] == "chat":
        route = "chat"
    elif model["endpoint"] == "chat":
        route = f"{model['kind']} via chat/completions"
    else:
        route = f"{model['kind']} via {model['endpoint']}"
    tags = model.get("tags") or []
    tag_text = f" | tags: {', '.join(tags)}" if tags else ""
    return (
        f"{primary_id(model)} | {route} | "
        f"context {ctx}{flag_text}{tag_text}\n"
        f"    use for: {use}\n"
        f"    skip if: {skip}"
    )


def context_need(text: str) -> int | None:
    """Largest '400k tokens' / '1M context' style figure stated in the text."""
    import re
    need = None
    for number, suffix in re.findall(r"(\d+(?:[.,]\d+)?)\s*([kKmM])\b", text):
        value = float(number.replace(",", ".")) * (1000 if suffix in "kK" else 1_000_000)
        need = int(value) if need is None else max(need, int(value))
    return need


def fits(model: dict, need: int | None) -> bool:
    return need is None or model["context"] is None or model["context"] >= need


def primary_tag(model: dict) -> str:
    tags = model.get("tags") or []
    return tags[0] if tags else model["kind"]


def route_groups(catalogue: dict) -> list[dict]:
    groups = catalogue.get("route_groups")
    if not groups:
        raise SystemExit("catalogue has no route_groups; cannot group the field")
    tag_to_group = {}
    for group in groups:
        for tag in group["tags"]:
            if tag in tag_to_group:
                raise SystemExit(f"tag {tag!r} appears in two route groups")
            tag_to_group[tag] = group["label"]
    unmapped = sorted({primary_tag(model) for model in catalogue["models"]} - set(tag_to_group))
    if unmapped:
        raise SystemExit(f"primary tags with no route group: {unmapped}")
    return groups


def group_candidates(models: list[dict], catalogue: dict) -> list[dict]:
    """Bucket models into the catalogue's route groups, keeping only non-empty ones."""
    tag_to_group = {tag: group["label"]
                    for group in route_groups(catalogue)
                    for tag in group["tags"]}
    buckets: dict[str, list[dict]] = {}
    for model in models:
        buckets.setdefault(tag_to_group[primary_tag(model)], []).append(model)
    return [{"label": label, "models": members} for label, members in buckets.items()]

    groups = [{"label": kind, "models": members} for kind, members in buckets.items()]

    # A kind can still be too wide (chat usually is): split it by stability tier.
    refined: list[dict] = []
    for group in groups:
        if len(group["models"]) <= MAX_OPTIONS:
            refined.append(group)
            continue
        tiers: dict[str, list[dict]] = {}
        for model in group["models"]:
            tiers.setdefault(model["stability"], []).append(model)
        for tier in STABILITY_ORDER:
            members = tiers.pop(tier, [])
            if members:
                refined.append({"label": f"{group['label']} / {tier}", "models": members})
        for tier, members in tiers.items():
            refined.append({"label": f"{group['label']} / {tier}", "models": members})

    # Last resort: chunk anything still too wide. Order is stable, so chunks are too.
    final: list[dict] = []
    for group in refined:
        members = group["models"]
        if len(members) <= MAX_OPTIONS:
            final.append(group)
            continue
        for start in range(0, len(members), MAX_OPTIONS):
            chunk = members[start:start + MAX_OPTIONS]
            final.append({"label": f"{group['label']} ({start + 1}-{start + len(chunk)})",
                          "models": chunk})
    return final


def group_blurb(group: dict, meanings: dict | None = None) -> str:
    names = ", ".join(primary_id(model) for model in group["models"])
    meaning = (meanings or {}).get(group["label"], "")
    lead = f"{meaning}: " if meaning else ""
    flags = []
    restricted = [model for model in group["models"]
                  if model["licence"] != "open weights"]
    if restricted:
        licences = sorted({model["licence"] for model in restricted})
        flags.append(f"{len(restricted)} of {len(group['models'])} carries "
                     f"{' / '.join(licences)} (rest of the group does not)")
    if any(model["gated"] for model in group["models"]):
        flags.append(f"{sum(model['gated'] for model in group['models'])} gated on Hugging Face")
    tail = f" ({'; '.join(flags)})" if flags else ""
    return f"{lead}{len(group['models'])} models: {names}{tail}"


def base_state(catalogue: dict, task: str, constraints: str | None) -> list[str]:
    parts = [
        "You are routing one task to one model on the Blablador service. "
        "Judge routing, not the quality of a specific answer.",
        "",
        "TASK",
        task.strip(),
    ]
    if constraints:
        parts += ["", "CONSTRAINTS", constraints.strip()]
    return parts


def rules_block(catalogue: dict) -> list[str]:
    return ["", "RULES", *[f"- {warning}" for warning in catalogue["warnings"]]]


def build_state(catalogue: dict, task: str, candidates: list[dict],
                constraints: str | None) -> str:
    defaults = "\n".join(
        f"  {row['need']} -> {', '.join(row['use'])}"
        for row in catalogue["routing_defaults"]
    )
    parts = base_state(catalogue, task, constraints)
    parts += ["", "CANDIDATES", "\n\n".join(describe(model) for model in candidates)]
    parts += ["", "GENERAL ROUTING DEFAULTS", defaults]
    parts += rules_block(catalogue)
    return "\n".join(parts)


def build_group_state(catalogue: dict, task: str, groups: list[dict],
                      constraints: str | None) -> str:
    blocks = []
    meanings = {group["label"]: group["meaning"] for group in route_groups(catalogue)}
    for group in groups:
        blocks.append(f"{group['label']} | {group_blurb(group, meanings)}")
    parts = base_state(catalogue, task, constraints)
    parts += [
        "",
        "GROUPS OF MODELS",
        "The field is too wide to pick a single model in one step, so first pick "
        "the group that can do the job.",
        "",
        "\n".join(blocks),
    ]
    parts += rules_block(catalogue)
    return "\n".join(parts)


# ------------------------------------------------------------------ questions

def extras(ask_stability: bool, ask_licence: bool) -> dict:
    questions: dict[str, dict] = {}
    if ask_licence:
        questions["licence_ok"] = {
            "type": "noul",
            "instructions": (
                "Is the licence of the candidates compatible with the intended "
                "use of the output as stated in the task constraints?"
            ),
        }
    if ask_stability:
        questions["stability"] = {
            "type": "score",
            "instructions": (
                "How safe is it to hardcode the id chosen above in long-lived "
                "code, given its stability tier?"
            ),
            "criteria": ["stable", "mostly stable", "fragile", "unsafe"],
        }
    return questions


def build_request(catalogue: dict, state: str, candidates: list[dict],
                  ask_stability: bool, ask_licence: bool) -> dict:
    questions: dict[str, dict] = {
        "pick": {
            "type": "choice",
            "instructions": (
                "Which candidate should handle the task above? Weigh what it is "
                "good at against the constraints, and prefer a stable alias when "
                "the task does not need a speciality."
            ),
            "criteria": {
                primary_id(model): "; ".join(model["use_for"]) or model["kind"]
                for model in candidates
            },
        }
    }
    questions.update(extras(ask_stability, ask_licence))
    return {"model": "alias-clef", "state": state, "questions": questions}


def build_group_request(catalogue: dict, state: str, groups: list[dict]) -> dict:
    return {
        "model": "alias-clef",
        "state": state,
        "questions": {
            "group": {
                "type": "choice",
                "instructions": (
                    "Which group contains the model that should handle the task "
                    "above? Pick the group by what its models produce: an image "
                    "task belongs to image generation even when a text model is "
                    "more capable overall. Respect the constraints, including "
                    "licence and gating. Pick the group, not a model inside it."
                ),
                "criteria": {
                    group["label"]: group_blurb(
                        group, {g["label"]: g["meaning"] for g in route_groups(catalogue)})
                    for group in groups
                },
            }
        },
    }


# --------------------------------------------------------------------- output

def report(reply: dict, prefix: str = "") -> str:
    lines = []
    for qid, answer in reply.get("answers", {}).items():
        kind = answer["type"]
        if kind == "choice":
            ranked = sorted(answer["probabilities"].items(), key=lambda kv: -kv[1])
            spread = ", ".join(f"{key} {value:.1%}" for key, value in ranked)
            lines.append(f"{prefix}{qid}: {answer['choice']}  ({spread})")
        elif kind == "score":
            legend = answer["legend"]
            label = legend[str(round(answer["score"]))]
            lines.append(f"{prefix}{qid}: {answer['score']:.2f} -> {label}")
        else:
            verdict = "yes" if answer["noul"] >= 0.5 else "no"
            lines.append(f"{prefix}{qid}: {verdict}  (p={answer['noul']:.1%})")
        diagnostic = reply.get("diagnostics", {}).get(qid, {})
        if diagnostic and not diagnostic.get("argmax_is_label", True):
            lines.append(f"{prefix}    WARNING: mass landed off-label for {qid}")
    return "\n".join(lines)


def post(payload: dict, api_key: str, timeout: int = 300) -> dict:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        ENDPOINT,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


# ----------------------------------------------------------------------- main

def check(catalogue: dict, api_key: str, timeout: int = 120) -> int:
    """Compare the catalogue against the live /v1/models list."""
    request = urllib.request.Request(
        MODELS_URL, headers={"Authorization": f"Bearer {api_key}"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        live = {entry["id"] for entry in json.loads(response.read().decode())["data"]}

    known = set(by_id(catalogue))
    missing = sorted(known - live)
    new = sorted(live - known)
    print(f"catalogue {len(known)} ids, live {len(live)} ids, snapshot {catalogue['snapshot_date']}")
    for label, ids in (("gone from the API", missing), ("not in the catalogue", new)):
        print(f"\n{label} ({len(ids)}):")
        for model_id in ids:
            print(f"  {model_id}")
    return 0


def facts(candidates: list[dict], chosen: str) -> str:
    """What the catalogue itself says about the winning id."""
    for model in candidates:
        if primary_id(model) == chosen or chosen in model["ids"]:
            ctx = model["context"] if model["context"] else "n/a"
            gated = "gated" if model["gated"] else "not gated"
            return (f"\ncatalogue: stability={model['stability']}, "
                    f"licence={model['licence']}, {gated}, context={ctx}, "
                    f"kind={model['kind']}, weights={model['weights']}")
    return ""


def plan_stages(candidates: list[dict]) -> list[dict]:
    """Group repeatedly until every stage fits in one question."""
    stages: list[dict] = []
    pool = candidates
    while len(pool) > MAX_OPTIONS:
        groups = group_candidates(pool, catalogue)
        if len(groups) == 1 and groups[0]["models"] is pool:
            break
        stages.append({"groups": groups})
        pool = max(groups, key=lambda group: len(group["models"]))["models"]
    return stages


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("task", nargs="?", help="what you are trying to do")
    parser.add_argument("--task", dest="task_flag", help="same as the positional task")
    parser.add_argument("--candidates",
                        help="comma-separated ids to narrow the field (default: all models)")
    parser.add_argument("--tag", action="append", metavar="TAG",
                        help="restrict the field to models carrying this tag (repeatable)")
    parser.add_argument("--constraints", help="budget, licence, context size, latency")
    parser.add_argument("--models", default=DEFAULT_MODELS, help="catalogue path")
    parser.add_argument("--check", action="store_true",
                        help="only compare the catalogue against live /v1/models")
    parser.add_argument("--ask-stability", action="store_true",
                        help="also ask Clef how safe the pick is to hardcode (the "
                             "catalogue already knows: prefer its answer)")
    parser.add_argument("--no-licence", action="store_true",
                        help="skip the licence question")
    parser.add_argument("--send", action="store_true",
                        help="POST to /v1/systemone (needs BLABLADOR_API_KEY)")
    parser.add_argument("--raw", action="store_true",
                        help="with --send, print the whole response instead of a summary")
    args = parser.parse_args(argv)

    catalogue = load_models(args.models)

    if args.check:
        api_key = os.environ.get("BLABLADOR_API_KEY")
        if not api_key:
            raise SystemExit("BLABLADOR_API_KEY is not set")
        return check(catalogue, api_key)

    task = args.task_flag or args.task
    if not task:
        parser.error("give a task, or pass --check")

    if args.candidates:
        wanted = [part.strip() for part in args.candidates.split(",") if part.strip()]
        candidates = resolve(catalogue, wanted)
    else:
        candidates = catalogue["models"]
    if args.tag:
        wanted_tags = {tag.lower() for tag in args.tag}
        candidates = [model for model in candidates
                      if wanted_tags & {tag.lower() for tag in model.get("tags", [])}]
        if not candidates:
            known = sorted({tag for model in catalogue["models"] for tag in model.get("tags", [])})
            raise SystemExit(f"no model carries {sorted(wanted_tags)}; known tags: {', '.join(known)}")
    need = context_need(" ".join(filter(None, [task, args.constraints])))
    if need is not None:
        kept = [model for model in candidates if fits(model, need)]
        dropped = len(candidates) - len(kept)
        if kept:
            print(f"context need {need:,} tokens: dropped {dropped} model(s) that cannot hold it")
            candidates = kept
        else:
            print(f"context need {need:,} tokens: no candidate in the field can hold it")

    if len(candidates) < 2:
        raise SystemExit("need at least two distinct candidates")

    ask_stability = args.ask_stability
    ask_licence = not args.no_licence
    api_key = os.environ.get("BLABLADOR_API_KEY")
    if args.send and not api_key:
        raise SystemExit("BLABLADOR_API_KEY is not set")

    # Stage 1..n-1 narrow the field; the last stage picks the model.
    pool = candidates
    while len(pool) > MAX_OPTIONS:
        groups = group_candidates(pool, catalogue)
        state = build_group_state(catalogue, task, groups, args.constraints)
        payload = build_group_request(catalogue, state, groups)
        if not args.send:
            print(f"# stage: {len(pool)} candidates -> {len(groups)} groups, "
                  f"state {len(state)} chars", file=sys.stderr)
            json.dump(payload, sys.stdout, indent=2, ensure_ascii=False)
            sys.stdout.write("\n")
            return 0
        try:
            reply = post(payload, api_key)
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", "replace")
            raise SystemExit(f"HTTP {error.code}: {detail}") from error
        chosen = reply["answers"]["group"]["choice"]
        if not any(group["label"] == chosen for group in groups):
            raise SystemExit(f"Clef returned a group that was not offered: {chosen!r}")
        print(report(reply, prefix=""))

        # A group pick is not a model pick. Carry the winning group, the runner-up
        # group, and the general fallbacks into the final question, so a group that
        # was close can still be rejected one level down.
        ranked = [label for label, _ in sorted(
            reply["answers"]["group"]["probabilities"].items(), key=lambda kv: -kv[1])]
        by_label = {group["label"]: group["models"] for group in groups}
        pool = list(by_label[ranked[0]])
        present = {primary_id(model) for model in pool}
        # A chat fallback only makes sense when the winning group also speaks text.
        # Offering alias-large against an image or OCR task just invites a text model
        # to win a job it cannot do.
        chat_only = all(model["kind"] == "chat" for model in pool)
        if not chat_only:
            print(f"  -> {len(pool)} candidate(s): {chosen} "
                  f"(non-text group, no fallbacks)")
            continue
        added = []
        for label in ranked[1:2]:
            extra = [model for model in by_label[label]
                     if primary_id(model) not in present]
            if len(pool) + len(extra) + 2 <= MAX_OPTIONS:
                pool += extra
                present |= {primary_id(model) for model in extra}
                added.append(f"{label} ({len(extra)})")
        fallbacks = [model for model in resolve(catalogue, catalogue.get("fallback_ids", []))
                     if primary_id(model) not in present and fits(model, need)]
        pool += fallbacks
        note = f" + runner-up {', '.join(added)}" if added else ""
        print(f"  -> {len(pool)} candidate(s): {chosen}{note}"
              f"{f' + {len(fallbacks)} fallback(s)' if fallbacks else ''}")

    state = build_state(catalogue, task, pool, args.constraints)
    payload = build_request(catalogue, state, pool, ask_stability, ask_licence)

    if not args.send:
        json.dump(payload, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0

    try:
        reply = post(payload, api_key)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", "replace")
        raise SystemExit(f"HTTP {error.code}: {detail}") from error
    if args.raw:
        json.dump(reply, sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
    else:
        print(f"\n{len(pool)} final candidates, state {len(state)} chars")
        print(report(reply))
        print(facts(pool, reply.get("answers", {}).get("pick", {}).get("choice", "")))
        usage = reply.get("usage", {})
        if usage:
            print(f"\nlast call: {usage.get('input_tokens', '?')} input tokens, "
                  f"{usage.get('output_tokens', '?')} output")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
