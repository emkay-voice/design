#!/usr/bin/env python3
"""Draft a skill's golden utterances from its own locale files (guide/repo.md).

Golden utterances are the sentences a skill must get when everything else is
installed too: test/end2end/golden_utterances_<lang>.jsonl, one row per line,
in the format OVOS' ovoscope, Klondike, Emkay's routing test, Emkay Blocks and
Emkay Code all read:

    {"utterance": "light a candle", "lang": "en-US",
     "skill_id": "ovos-skill-hygge.emkay-voice", "intent_label": "candle.intent"}

This writes a first draft for every language the skill has, to be read
through and improved by hand:

  * from every .intent file the skill's code registers (a common query
    skill's own .intent files for reading a question are left out), up to
    ROWS_PER_INTENT sentences, with the
    (a|b) alternatives and [optional] words spread over the rows, so the
    rows are not all the same; lines with a {slot} are used only when there
    is nothing else, with the slot filled from the skill's own examples
    when one fits, else left out;
  * a skill with no .intent files in a language (a common query answer, a
    reading provider) gets the examples of its skill.json instead, without
    an intent label: the row passes when the skill takes the sentence.

Only sentences that start something are rows: what a skill hears while it
is already busy (a move in a game, "next") is not routed from a fresh start,
so .intent files are the source, not every example.

Rows written by this carry "machine_generated": true. A file that is
already there is left alone unless --force.

    python3 tools/golden.py PATH_TO_SKILL_REPO [--force]
"""
import itertools
import json
import os
import re
import sys
from pathlib import Path

ROWS_PER_INTENT = 3


def skill_id(repo):
    """The skill id from pyproject's entry point."""
    text = (repo / "pyproject.toml").read_text()
    section = re.search(r'\[project\.entry-points\.["\']?(?:opm\.skill|ovos\.plugin\.skill)["\']?\](.*?)(?:\n\[|\Z)',
                        text, re.S)
    if not section:
        return None
    m = re.search(r'^\s*"?([\w.\-]+)"?\s*=', section.group(1), re.M)
    return m.group(1) if m else None


def lang_dirs(repo):
    """{"da-DK": [folder, ...]} for every locale folder outside tests."""
    out = {}
    for loc in repo.rglob("locale"):
        if not loc.is_dir() or "tests" in loc.parts or ".git" in loc.parts:
            continue
        for d in loc.iterdir():
            if d.is_dir() and re.fullmatch(r"[a-z]{2,3}-[a-z]{2}", d.name, re.I):
                code = d.name.split("-")[0].lower() + "-" + d.name.split("-")[1].upper()
                out.setdefault(code, []).append(d)
    return out


def variants(line, n):
    """Up to n sentences from one template line: each (a|b) group and
    [optional] part takes a different choice per sentence."""
    parts = re.split(r"(\([^()]*\)|\[[^\[\]]*\])", line)
    choices = []
    for p in parts:
        if p.startswith("(") and p.endswith(")"):
            choices.append(p[1:-1].split("|"))
        elif p.startswith("[") and p.endswith("]"):
            choices.append([p[1:-1], ""])
        else:
            choices.append([p])
    out = []
    for k in range(n):
        s = "".join(c[k % len(c)] for c in choices)
        s = re.sub(r"\s+", " ", s).strip()
        if s and s not in out:
            out.append(s)
    return out


def fill_slots(sentence, examples):
    """A {slot} sentence with its slots taken from an example it matches, or None."""
    pattern = re.escape(sentence)
    names = re.findall(r"\\\{(\w+)\\\}", pattern)
    if not names:
        return sentence
    regex = re.sub(r"\\\{\w+\\\}", r"(.+)", pattern)
    for ex in examples:
        m = re.fullmatch(regex, ex.strip().rstrip("?.!"), re.I)
        if m:
            return ex.strip().rstrip("?.!")
    return None


def routed_intents(repo):
    """The .intent files the skill's code registers (@intent_handler("x.intent"),
    register_intent_file …): only those are routed. A common query skill may
    keep .intent files for reading a question itself; they are no rows."""
    names = set()
    for py in repo.rglob("*.py"):
        if "tests" in py.parts or ".git" in py.parts:
            continue
        names |= set(re.findall(r"""["']([\w\-]+\.intent)["']""", py.read_text(errors="replace")))
    return names


def rows_for(sid, lang, folders, routed):
    examples, intents = [], {}
    for d in folders:
        sj = d / "skill.json"
        if sj.exists():
            try:
                examples += [e for e in json.loads(sj.read_text()).get("examples") or [] if isinstance(e, str)]
            except ValueError:
                pass
        for f in sorted(d.rglob("*.intent")):
            if f.name not in routed:
                continue
            lines = [l.strip() for l in f.read_text().splitlines() if l.strip() and not l.startswith("#")]
            intents.setdefault(f.name, []).extend(lines)
    rows = []
    for name, lines in sorted(intents.items()):
        plain = [l for l in lines if "{" not in l]
        picked = []
        for line in (plain or lines):
            for s in variants(line, ROWS_PER_INTENT):
                s = fill_slots(s, examples) if "{" in s else s
                if s and s.lower() not in {p.lower() for p in picked}:
                    picked.append(s)
            if len(picked) >= ROWS_PER_INTENT:
                break
        rows += [{"utterance": s, "lang": lang, "skill_id": sid, "intent_label": name,
                  "machine_generated": True} for s in picked[:ROWS_PER_INTENT]]
    if not intents:
        said = [e.strip().rstrip(".").strip() for e in examples]
        rows += [{"utterance": e, "lang": lang, "skill_id": sid, "machine_generated": True}
                 for e in said if e and "{" not in e]
    return rows


def main(path, force=False):
    repo = Path(path).resolve()
    sid = skill_id(repo)
    if not sid:
        sys.exit(f"{repo.name}: no skill entry point in pyproject.toml")
    out_dir = repo / "test" / "end2end"
    written = []
    routed = routed_intents(repo)
    for lang, folders in sorted(lang_dirs(repo).items()):
        target = out_dir / f"golden_utterances_{lang}.jsonl"
        if target.exists() and not force:
            continue
        rows = rows_for(sid, lang, folders, routed)
        if not rows:
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        target.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        written.append(f"{lang}:{len(rows)}")
    print(f"{repo.name} ({sid}): {' '.join(written) or 'nothing new'}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0] if args else ".", force="--force" in sys.argv)
