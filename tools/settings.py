"""Does the README say what the settings are called without the control panel?

    python tools/settings.py <repo folder> [...]

Finds the settings a skill or plugin reads and compares them with its README's
"Without the control panel" (guide/readme.md). Reports, and exits 1 on:

* a setting in the code that the section doesn't have,
* a setting the control panel shows that it doesn't have,
* a missing section, or no example,
* an example that isn't JSON, or sets something the table doesn't have,
* a skill's section with another settings.json than its own,
* a television or radio provider with terms that the README doesn't put by the example that turns it on.

A provider's settings are in the file of ovos-media-provider-tv or -radio, under `providers` and its name.

A setting is found where the code reads it from its own settings: `self.settings`
and `self.config`, a DEFAULTS table, and the form fields in `settingsmeta.json` and
`controlpanel*.json`. Reads through something else aren't seen, so a clean result
is not a promise that the table is complete.

What a skill only remembers for itself, and settings in another place than the table's, are
named in a paragraph after the example. A name that isn't a setting at all goes in NOT_SETTINGS,
with the reason.
"""
import ast
import glob
import json
import os
import re
import sys

HEADING = "## Without the control panel"
#: read like a setting, but not one the user can change: {repo: {name: why}}
NOT_SETTINGS = {
    "ovos-PHAL-plugin-sync": {"path": "the storage's, chosen on the page and never in mycroft.conf",
                              "url": "the storage's, chosen on the page and never in mycroft.conf"},
    "ovos-phal-plugin-browser": {"first_boot": "kept by the plugin", "muted": "kept by the plugin",
                                 "volume": "kept by the plugin"},
    "ovos-skill-molbo": {"heard_intro": "remembered by the skill", "recent": "remembered by the skill"},
    "ovos-teacher-core": dict.fromkeys(
        ("answer_questions", "answer_seconds", "demo_pause", "explain", "learners_file", "practice_count",
         "replace_skills", "show_board"), "each teacher's own, in the teacher's README"),
}
#: how a skill or plugin reads its own settings
OWN = re.compile(r"(self|skill)\.(_?settings|_?config)(\(\))?")
TABLES = {"DEFAULTS", "DEFAULT_SETTINGS", "SETTINGS", "NOW_DEFAULTS"}
GETTERS = {"_setting", "setting", "_flag", "_number", "_pl_setting"}
ACCEPT = "Turning it on means you have read and accept them"
LEFT_OUT = re.compile(r"(^|/)(tests?|tools|docs|data|examples?|build|\.[^/]+)/|(^|/)(setup|conftest)\.py$")


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def _dotted(node):
    if isinstance(node, ast.Attribute):
        return f"{_dotted(node.value)}.{node.attr}"
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Call):
        return _dotted(node.func) + "()"
    return "?"


def _text(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def in_python(source):
    """The settings a piece of Python reads."""
    found = set()
    for n in ast.walk(ast.parse(source)):
        key = None
        if isinstance(n, ast.Call) and n.args and isinstance(n.func, ast.Attribute):
            if n.func.attr in ("get", "setdefault") and OWN.fullmatch(_dotted(n.func.value)):
                key = _text(n.args[0])
            elif n.func.attr in GETTERS and _dotted(n.func.value) == "self":
                key = _text(n.args[0])
        elif isinstance(n, ast.Subscript) and OWN.fullmatch(_dotted(n.value)):
            key = _text(n.slice)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(n.value, ast.Dict):
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            if any(isinstance(t, ast.Name) and t.id in TABLES for t in targets):
                found |= {_text(k) for k in n.value.keys if k is not None and _text(k)}
        if key:
            found.add(key)
    return found


def in_page(node):
    """The settings the forms of a controlpanel.json save."""
    if isinstance(node, list):
        return set().union(*map(in_page, node)) if node else set()
    if not isinstance(node, dict):
        return set()
    found, save = set(), node.get("save") or {}
    if node.get("type") == "form" and save.get("settings"):
        found = {f["name"] for f in node.get("fields", []) if f.get("name")}
    elif node.get("type") == "form" and str(save.get("config", "")).count(".") == 1:
        found = {f["name"] for f in node.get("fields", []) if f.get("name")}   # not a part of a part
    return found.union(*map(in_page, node.values()))


def in_code(path):
    """Every setting found in a repo."""
    found = set()
    for f in glob.glob(os.path.join(path, "**", "*.py"), recursive=True):
        if not LEFT_OUT.search(os.path.relpath(f, path).replace(os.sep, "/")):
            found |= in_python(_read(f))
    for f in glob.glob(os.path.join(path, "**", "controlpanel*.json"), recursive=True):
        if os.sep + "locale" + os.sep not in f:
            found |= in_page(json.loads(_read(f)))
    for f in glob.glob(os.path.join(path, "**", "settingsmeta.json"), recursive=True):
        for section in json.loads(_read(f)).get("skillMetadata", {}).get("sections", []):
            found |= {x["name"] for x in section.get("fields", []) if x.get("name")}
    return found


def skill_id(path):
    m = re.search(r'^\[project\.entry-points\."opm\.skill"\]\n"?([^"\s=]+)"?\s*=', _read(os.path.join(path, "pyproject.toml")), re.M)
    return m[1] if m else None


def provider(path):
    """(the file its settings are in, its name there) for a television or radio provider."""
    m = re.search(r'^\[project\.entry-points\."ovos\.(tv|radio)\.provider"\]\n"?([^"\s=]+)"?\s*=', _read(os.path.join(path, "pyproject.toml")), re.M)
    return (f"media_providers/{m[1]}.json", m[2]) if m else None


def unaccepted(section, name):
    """What is wrong with how the README turns on a provider with terms."""
    turns = [m for m in re.finditer(r"^```json\n(.*?)^```", section, re.S | re.M) if '"accepted"' in m[1]]
    if not turns:
        return [f"has terms, but no example with {name} in accepted"]
    out = []
    for m in turns:
        above = section[:m.start()].strip().rpartition("\n\n")[2]
        if "](" not in above or ACCEPT not in " ".join(above.split()):
            out.append(f"the terms, and \"{ACCEPT}\", should stand right above the example that turns it on")
        if name not in m[1] or '"providers"' in m[1]:
            out.append(f"the example that turns it on should only have {name} in accepted")
    return out


def problems(path, name=None):
    """What is wrong with a repo's section: a list of sentences, empty when it is fine."""
    name = name or os.path.basename(os.path.abspath(path))
    code = in_code(path) - set(NOT_SETTINGS.get(name, ()))
    m = re.search(rf"^{HEADING}\n(.*?)(?=^## |\Z)", _read(os.path.join(path, "README.md")), re.S | re.M)
    of = provider(path)
    terms = of and os.path.exists(os.path.join(path, "terms.json"))
    if not m:
        return (["no section, but settings: " + ", ".join(sorted(code))] if code else []) + (["no section, but terms"] if terms else [])
    section, out = m[1], []
    rows = set(re.findall(r"^\| `([^`]+)` \|", section, re.M))
    # after the example comes how to use it, and then what else there is to say: other parts' settings,
    # and what the skill only remembers for itself
    told = {k for p in re.split(r"\n\s*\n", section.rpartition("\n```\n")[2].strip())[1:] for k in re.findall(r"`([^`]+)`", p)}
    missing = sorted(code - rows - told)
    if missing:
        out.append("not in the README: " + ", ".join(missing))
    sid = skill_id(path) if code or rows else None       # a skill may have none, and say where they are instead
    file = of[0] if of else f"skills/{sid}/settings.json" if sid else ""
    if file not in section:
        out.append(f"should name {file}")
    under = re.search(r"mycroft\.conf`, under ((?:`[^`]+`(?: → )?)+)", section)
    parts = ["providers", of[1]] if of else re.findall(r"`([^`]+)`", under[1]) if under else []
    if terms:
        out += unaccepted(section, of[1])
    examples = re.findall(r"^```json\n(.*?)^```", section, re.S | re.M)
    if not examples and (code or rows or of):
        out.append("no example")
    for text in examples:
        try:
            example = json.loads(text)
            if of and set(example) == {"accepted"} or set(example) == {"media_providers"}:      # turns it on, or all of it off
                continue
            for part in parts:
                example = example[part]
        except ValueError:
            out.append("the example is not JSON")
        except (KeyError, TypeError):
            out.append("the example doesn't go in under " + " → ".join(parts))
        else:
            strange = sorted(set(example) - rows)
            if strange:
                out.append("in the example, not in the table: " + ", ".join(strange))
    return out


def main(paths):
    bad = 0
    for path in paths:
        for p in problems(path):
            bad = 1
            print(f"{os.path.basename(os.path.abspath(path))}: {p}")
    if not bad:
        print("Every README has the settings.")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or ["."]))
