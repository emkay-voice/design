"""Check emkay-voice's skills and plugins against the design guide.

    python tools/audit.py [--dir DIR] [--sheet]

Clones (or pulls) every ovos-* repo of emkay-voice into DIR (default
/tmp/emkay-voice-repos) with `gh` and `git`, then prints a Markdown table of
what is missing. --sheet also writes icons/overview.png: every repo's icon.
Exits 1 when something is missing (so a workflow can open an issue).
"""
import argparse, glob, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings  # noqa: E402 - tools/settings.py, the README's "Without the control panel"

ORG = "emkay-voice"
#: not checked (going elsewhere, or being replaced)
SKIP = {"ovos-routing-judge", "ovos-skill-house-persona"}
MADE_BY = "Made by [emkay-voice]"
#: their README's "Without the control panel" isn't checked yet: they are being built (Dec 2026)
NOT_YET = re.compile(r"ovos-(skill-(tv|radio)|(tv|radio)-provider-.*)")
#: OVOS Localize, where skills and plugins with locale files get translated
LOCALIZE = "https://raw.githubusercontent.com/OpenVoiceOS/ovos-localize/dev"
#: the languages Emkay supports (guide/languages.md)
LANGUAGES = json.load(open(os.path.join(os.path.dirname(__file__), "..", "languages.json"),
                           encoding="utf-8"))["languages"]


def sh(*cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False).stdout


def repos():
    out = sh("gh", "repo", "list", ORG, "--limit", "500", "--json",
             "name,isArchived,repositoryTopics,defaultBranchRef")
    for r in json.loads(out):
        if not r["isArchived"] and r["name"].startswith("ovos-") and r["name"] not in SKIP:
            yield (r["name"], {t["name"] for t in (r.get("repositoryTopics") or [])},
                   (r.get("defaultBranchRef") or {}).get("name"))


def fetch(name, base):
    path = os.path.join(base, name)
    if os.path.isdir(path):
        # a cache, never worked in: follow the repo even when its history was rewritten (Blocks' CI)
        sh("git", "fetch", "-q", "--depth", "1", "origin", cwd=path)
        sh("git", "reset", "-q", "--hard", "FETCH_HEAD", cwd=path)
        sh("git", "clean", "-qfd", cwd=path)
    else:
        sh("git", "clone", "-q", "--depth", "1", f"https://github.com/{ORG}/{name}.git", path)
    return path


def relative_addresses(readme):
    """Pictures and links in the README given relative to the repo. PyPI shows
    the README without the repo around it, so they come out broken there."""
    text = re.sub(r"```.*?```", "", readme, flags=re.S)
    found = re.findall(r"\]\(([^)\s]+)", text)
    found += re.findall(r"""<(?:img|a|source)\b[^>]*?\b(?:src|href)\s*=\s*['"]([^'"]+)""", text, re.I)
    return [f for f in found if not re.match(r"(https?:|data:|mailto:|#|//)", f, re.I)]


def read(path):
    try:
        return open(path, encoding="utf-8").read()
    except OSError:
        return ""


def localize_tracked():
    """The emkay-voice repos OVOS Localize tracks – None until emkay-voice is
    one of its orgs (config/app_orgs.txt), so nothing is reported before."""
    import urllib.request
    def get(f):
        with urllib.request.urlopen(f"{LOCALIZE}/{f}", timeout=30) as r:
            return r.read().decode()
    try:
        if ORG not in get("config/app_orgs.txt").split():
            return None
        return {l.split("/", 1)[1].strip() for l in get("skills.txt").splitlines()
                if l.startswith(ORG + "/")}
    except Exception:
        return None


def missing_languages(path):
    """Emkay languages a repo's locale folders lack: every locale folder that
    has English must have them all (folder names compared without case)."""
    missing = set()
    for loc in glob.glob(os.path.join(path, "**", "locale"), recursive=True):
        have = {d.lower() for d in os.listdir(loc) if os.path.isdir(os.path.join(loc, d))}
        if "en-us" in have:
            missing |= {l for l in LANGUAGES if l.lower() not in have}
    return sorted(missing)


def missing_golden(name, path):
    """Languages a skill speaks that have no test/end2end/golden_utterances_<lang>.jsonl
    (guide/repo.md). It speaks a language when that locale folder (xx-YY) has
    .intent files or skill.json examples – a skill.json there only for the
    store's description (a German tale collection in English) doesn't count.
    Only skills: an adventure's rows are in ovos-skill-adventure."""
    if not name.startswith("ovos-skill-"):
        return []
    speaks = set()
    for d in glob.glob(os.path.join(path, "**", "locale", "*"), recursive=True):
        lang = os.path.basename(d)
        if os.sep + "tests" + os.sep in d or not re.fullmatch(r"[a-z]{2,3}-[a-z]{2}", lang, re.I):
            continue
        examples = (json.loads(read(os.path.join(d, "skill.json")) or "{}") or {}).get("examples")
        if examples or glob.glob(os.path.join(d, "**", "*.intent"), recursive=True):
            speaks.add(lang.lower())
    have = {os.path.basename(f)[len("golden_utterances_"):-len(".jsonl")].lower()
            for f in glob.glob(os.path.join(path, "test", "end2end", "golden_utterances_*.jsonl"))}
    missing = sorted(l for l in speaks - have)
    return ["all"] if missing and not have else missing


#: the code uses the bus: it sends or hears messages
USES_BUS = re.compile(r"\b(add_event|bus\.on|bus\.once|bus\.emit|wait_for_response|wait_for_message)\(|\bMessage\(")


def uses_bus(path):
    """Python outside tests that sends or hears bus messages (guide/bus.md)."""
    for f in glob.glob(os.path.join(path, "**", "*.py"), recursive=True):
        rel = os.path.relpath(f, path).split(os.sep)
        if {"test", "tests"} & set(rel) or rel[-1].startswith("test_"):
            continue
        if USES_BUS.search(read(f)):
            return True
    return False


def check(name, path, topics, localized=None, branch="main"):
    example = name.endswith("-example")
    readme = read(os.path.join(path, "README.md"))
    first = readme.split("\n", 1)[0]
    pyproject = read(os.path.join(path, "pyproject.toml"))
    src = re.search(r"<img[^>]*src='([^']+)'", first)
    icon = src.group(1) if src else "icon.png"
    # the header points at the repo's own file on its default branch
    icon = re.sub(rf"^https://raw\.githubusercontent\.com/{ORG}/{re.escape(name)}/[^/]+/", "", icon)
    gaps = []
    if not os.path.exists(os.path.join(path, icon)):
        gaps.append("icon file")
    if not src:
        gaps.append("README icon")
    if relative_addresses(readme):
        gaps.append("README full addresses")
    if not re.search(r"^## License", readme, re.M):
        gaps.append("License section")
    elif not example and MADE_BY not in readme:
        gaps.append("Made by")
    if not example and "github.com/orgs/emkay-voice/discussions" not in readme:
        gaps.append("Questions and ideas")
    if pyproject:
        if not re.search(r"^\s*Icon\s*=", pyproject, re.M):
            gaps.append("pyproject Icon")
        if not example and 'name = "emkay-voice"' not in pyproject:
            gaps.append("pyproject author")
    for sj in glob.glob(os.path.join(path, "**", "locale", "*", "skill.json"), recursive=True):
        data = json.loads(read(sj) or "{}")
        if not data.get("icon"):
            gaps.append("skill.json icon")
            break
    if localized is not None and not example and name not in localized and \
            glob.glob(os.path.join(path, "**", "locale"), recursive=True):
        gaps.append("ovos-localize")
    langs = missing_languages(path)
    if langs:
        gaps.append("languages: " + ", ".join(langs))
    golden = missing_golden(name, path)
    if golden:
        gaps.append("golden utterances: " + ", ".join(golden))
    if not example and not NOT_YET.fullmatch(name):
        gaps += [f"without the control panel: {p}" for p in settings.problems(path, name)]
    if uses_bus(path) and not os.path.exists(os.path.join(path, "docs", "bus.yaml")):
        gaps.append("docs/bus.yaml")
    if branch and branch != "main":
        gaps.append(f"default branch main (is {branch})")
    kind = "ovos-skill" if name.startswith("ovos-skill-") else "ovos-plugin"
    missing = {"emkay", "openvoiceos", "ovos", kind} - topics
    if missing:
        gaps.append("topics: " + ", ".join(sorted(missing)))
    return gaps, os.path.join(path, icon)


def sheet(icons, out):
    from PIL import Image, ImageDraw
    cols = 10
    size, pad = 96, 16
    rows = (len(icons) + cols - 1) // cols
    img = Image.new("RGBA", (cols * (size + pad) + pad, rows * (size + pad) + pad), (0, 0, 0, 0))
    for i, (_, f) in enumerate(icons):
        try:
            im = Image.open(f).convert("RGBA").resize((size, size))
        except OSError:
            continue
        img.paste(im, (pad + (i % cols) * (size + pad), pad + (i // cols) * (size + pad)), im)
    img.save(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="/tmp/emkay-voice-repos")
    ap.add_argument("--sheet", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.dir, exist_ok=True)
    rows, icons = [], []
    localized = localize_tracked()
    for name, topics, branch in sorted(repos()):
        path = fetch(name, args.dir)
        gaps, icon = check(name, path, topics, localized, branch)
        if os.path.exists(icon):
            icons.append((name, icon))
        if gaps:
            rows.append(f"| [{name}](https://github.com/{ORG}/{name}) | {', '.join(gaps)} |")
    if rows:
        print(f"{len(rows)} repos don't follow [the design guide](https://github.com/{ORG}/design) yet:\n")
        print("| Repo | Missing |\n|---|---|")
        print("\n".join(rows))
    else:
        print("Every skill and plugin follows the design guide.")
    if args.sheet:
        sheet(icons, os.path.join(os.path.dirname(__file__), "..", "icons", "overview.png"))
    return 1 if rows else 0


if __name__ == "__main__":
    sys.exit(main())
