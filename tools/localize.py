"""Merge the translations OVOS Localize sends to emkay-voice's repos.

    python tools/localize.py [--dry-run] [--report FILE]

OVOS Localize opens one pull request per translated file. One is merged here when
- it is opened by the ovos-localize app, from a branch in the repo itself, to `main`,
- it only adds new .dialog, .voc, .intent or .entity files under locale/<lang>/,
- each file has the same {fields} as the English one, and
- the repo's own build is green.

A red build that is behind `main` is brought up to date first, so it is tested
again. Everything else is left for a person and listed in the report. Nobody
checks here whether a translation is good: that is the translator's work.

Reads and merges with `gh`, so GH_TOKEN needs write access to contents and pull
requests in every repo.
"""
import argparse, base64, json, re, subprocess, sys
from urllib.parse import quote

ORG = "emkay-voice"
#: the app's bot user – the id can't be taken by someone else, a name could
BOT = ("ovos-localize[bot]", 269068724)
#: a new text file in a language's folder
TEXT = re.compile(r"(?P<root>(?:[\w.-]+/)*locale)/(?P<lang>[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)/"
                  r"(?P<rest>(?:[\w.-]+/)*[\w.-]+\.(?:dialog|voc|intent|entity))")
FIELD = re.compile(r"\{+\s*([^{}]*?)\s*\}+")
MAX_BYTES = 100_000


class Left(Exception):
    """This one is for a person – and why."""


class Waiting(Exception):
    """Nothing to decide yet: the build is running."""


def gh(path, method="GET", **fields):
    cmd = ["gh", "api", "-X", method, path]
    for k, v in fields.items():
        cmd += ["-f", f"{k}={v}"]
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if r.returncode:
        raise RuntimeError((r.stderr.strip() or r.stdout.strip()).split("\n")[0][:200])
    return json.loads(r.stdout) if r.stdout.strip() else {}


def pages(path, key=None):
    """Every item of a list, 100 at a time."""
    out, n = [], 1
    while True:
        got = gh(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        got = got[key] if key else got
        out += got
        if len(got) < 100:
            return out
        n += 1


def fields(text):
    return set(FIELD.findall(text))


def content(repo, path, ref):
    got = gh(f"repos/{ORG}/{repo}/contents/{quote(path)}?ref={quote(ref)}")
    if got.get("type") != "file" or got["size"] > MAX_BYTES:
        raise Left(f"`{path}` is not an ordinary text file")
    try:
        return base64.b64decode(got["content"]).decode("utf-8")
    except UnicodeDecodeError:
        raise Left(f"`{path}` is not UTF-8") from None


def english(tree, root, rest):
    """The English file a translation belongs to (en-US or en-us)."""
    want = f"{root}/en-us/{rest}".lower()
    return next((p for p in tree if p.lower() == want), None)


def check_origin(pr):
    if (pr["user"]["login"], pr["user"]["id"]) != BOT:
        raise Left("not opened by OVOS Localize")
    if (pr["head"].get("repo") or {}).get("full_name") != pr["base"]["repo"]["full_name"]:
        raise Left("comes from a fork")
    if pr["base"]["ref"] != "main":
        raise Left(f"goes to `{pr['base']['ref']}`, not `main`")
    if pr["draft"]:
        raise Left("is a draft")


def check_files(files):
    """[(path, root, rest)] when every file is a new text, else Left."""
    if not files:
        raise Left("changes nothing")
    out = []
    for f in files:
        name = f["filename"]
        m = TEXT.fullmatch(name)
        if not m or ".." in name:
            raise Left(f"`{name}` is not a .dialog, .voc, .intent or .entity file in a language's folder")
        if f["status"] != "added":
            raise Left(f"changes a text we already have: `{name}`")
        out.append((name, m["root"], m["rest"]))
    return out


def check_text(name, text, en):
    if not text.strip():
        raise Left(f"`{name}` is empty")
    if any(ord(c) < 32 and c not in "\r\n\t" for c in text):
        raise Left(f"`{name}` has control characters")
    got, want = fields(text), fields(en)
    if got != want:
        show = lambda s: ", ".join(f"`{{{x}}}`" for x in sorted(s)) or "none"
        raise Left(f"`{name}` has the fields {show(got)}, English has {show(want)}")


def build(runs):
    """green, red, running or none, from a commit's check runs."""
    if any(r["status"] != "completed" for r in runs):
        return "running"
    done = [r["conclusion"] for r in runs]
    if any(c not in ("success", "skipped", "neutral") for c in done):
        return "red"
    return "green" if "success" in done else "none"


def handle(repo, number, dry):
    """Merge it (True), or raise Left or Waiting."""
    base = f"repos/{ORG}/{repo}"
    pr = gh(f"{base}/pulls/{number}")
    check_origin(pr)
    sha = pr["head"]["sha"]
    texts = check_files(pages(f"{base}/pulls/{number}/files"))
    tree = [t["path"] for t in gh(f"{base}/git/trees/main?recursive=1")["tree"]]
    for name, root, rest in texts:
        en = english(tree, root, rest)
        if not en:
            raise Left(f"`{name}` has no English file")
        check_text(name, content(repo, name, sha), content(repo, en, "main"))
    state = build(pages(f"{base}/commits/{sha}/check-runs", "check_runs"))
    if state == "running":
        raise Waiting("the build is running")
    if state != "green":
        behind = gh(f"{base}/compare/main...{sha}")["behind_by"]
        if state == "red" and behind:
            if not dry:
                gh(f"{base}/pulls/{number}/update-branch", "PUT", expected_head_sha=sha)
            raise Waiting("brought up to date with main, to be tested again")
        raise Left("the build is red" if state == "red" else "no build has run")
    if pr["mergeable"] is False:
        raise Left("conflicts with `main`")
    if not dry:
        # sha: only what was checked here is merged
        gh(f"{base}/pulls/{number}/merge", "PUT", merge_method="squash", sha=sha)
        try:
            gh(f"{base}/git/refs/heads/{quote(pr['head']['ref'])}", "DELETE")
        except RuntimeError as e:
            print(f"{repo}#{number}: the branch is still there: {e}")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="only say what would happen")
    ap.add_argument("--report", help="write what is left for a person here (empty when nothing is)")
    args = ap.parse_args()
    found = pages(f"search/issues?q={quote(f'org:{ORG} is:pr is:open archived:false author:app/ovos-localize')}", "items")
    left = []
    for item in sorted(found, key=lambda i: (i["repository_url"], i["number"])):
        repo, number = item["repository_url"].rsplit("/", 1)[1], item["number"]
        try:
            handle(repo, number, args.dry_run)
            print(f"{repo}#{number}: {'would be merged' if args.dry_run else 'merged'}")
        except Waiting as e:
            print(f"{repo}#{number}: waiting – {e}")
        except (Left, RuntimeError) as e:
            print(f"{repo}#{number}: left – {e}")
            left.append(f"- {ORG}/{repo}#{number}: {e}")
    if args.report:
        with open(args.report, "w", encoding="utf-8") as f:
            if left:
                f.write("These translations from OVOS Localize were not merged by themselves "
                        "([the rules](https://github.com/emkay-voice/design/blob/main/guide/languages.md"
                        "#translations-from-ovos-localize)):\n\n" + "\n".join(left) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
