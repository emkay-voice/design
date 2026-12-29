"""Run every repo's own tests with the newest release of everything it builds on.

A repo's tests run when the repo itself changes. When a package it builds on gets a release (ovos-teacher-core,
ovos-media-provider-radio, ovos-skill-adventure, OpenVoiceOS' own …) nobody runs them, and a fault waits until
the next change or for a user. This runs them every night (.github/workflows/family.yml):

    python tools/family.py list --shards 12       # the repos that have tests, as JSON for the workflow
    python tools/family.py run REPO [REPO …]      # clone, install as the repo's own CI does, test
    python tools/family.py report DIR             # Markdown from the runs' results

There is no list to keep: a repo with a pytest step in .github/workflows/publish.yml is in. The step is run as it
stands, in its own venv, with tools/family_names added to pytest.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ORG = "emkay-voice"
HERE = os.path.dirname(os.path.abspath(__file__))
WORKFLOW = ".github/workflows/publish.yml"
QUERY = """query($org:String!,$after:String){organization(login:$org){repositories(first:50,after:$after,
orderBy:{field:NAME,direction:ASC}){pageInfo{hasNextPage endCursor} nodes{name isArchived isPrivate
workflow:object(expression:"HEAD:%s"){... on Blob{text}}}}}}""" % WORKFLOW


def test_step(workflow):
    """The shell lines of the step that runs pytest, or None."""
    import yaml
    for job in ((yaml.safe_load(workflow or "") or {}).get("jobs") or {}).values():
        for step in job.get("steps") or []:
            if re.search(r"\bpytest\b", step.get("run") or ""):
                return step["run"]
    return None


def repos():
    after = None
    while True:
        cmd = ["gh", "api", "graphql", "-f", "query=" + QUERY, "-f", "org=" + ORG]
        out = subprocess.run(cmd + (["-f", "after=" + after] if after else []),
                             capture_output=True, text=True, check=True).stdout
        page = json.loads(out)["data"]["organization"]["repositories"]
        for r in page["nodes"]:
            if not r["isArchived"] and not r["isPrivate"] and test_step((r["workflow"] or {}).get("text")):
                yield r["name"]
        if not page["pageInfo"]["hasNextPage"]:
            return
        after = page["pageInfo"]["endCursor"]


def shards(names, n):
    """n lists, each with a bit of everything, so that they take about the same time"""
    return [" ".join(names[i::n]) for i in range(n) if names[i::n]]


def attempt(path, step, limit):
    venv = tempfile.mkdtemp(prefix="family-venv-")
    try:
        subprocess.run([sys.executable, "-m", "venv", venv], check=True)
        env = dict(os.environ, PATH=os.path.join(venv, "bin") + os.pathsep + os.environ["PATH"], VIRTUAL_ENV=venv,
                   PYTHONPATH=os.path.join(HERE, "family_names"),
                   PYTEST_ADDOPTS="-p family_names", PIP_DISABLE_PIP_VERSION_CHECK="1")
        for secret in ("GH_TOKEN", "GITHUB_TOKEN"):
            env.pop(secret, None)
        try:
            p = subprocess.run(["bash", "-e", "-c", step], cwd=path, env=env, timeout=limit, text=True,
                               errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            return p.returncode == 0, p.stdout
        except subprocess.TimeoutExpired as e:
            out = e.stdout or b""
            return False, (out if isinstance(out, str) else out.decode(errors="replace")) + f"\nstopped after {limit} s"
    finally:
        shutil.rmtree(venv, ignore_errors=True)


def run(name, limit=900):
    base = tempfile.mkdtemp(prefix="family-")
    path, start = os.path.join(base, name), time.time()
    try:
        got = subprocess.run(["git", "clone", "-q", "--depth", "1", f"https://github.com/{ORG}/{name}.git", path],
                             capture_output=True, text=True)
        if got.returncode:
            return {"repo": name, "ok": False, "tail": got.stderr[-500:], "seconds": 0}
        step = test_step(open(os.path.join(path, WORKFLOW), encoding="utf-8").read())
        ok, out = attempt(path, step, limit)
        if not ok and "\nNAME " not in out:
            ok, out = attempt(path, step, limit)        # once more: the network fails now and then
        return {"repo": name, "ok": ok, "seconds": round(time.time() - start),
                "names": re.findall(r"^NAME (.+)$", out, re.M), "tail": "\n".join(out.strip().splitlines()[-25:])}
    finally:
        shutil.rmtree(base, ignore_errors=True)


def report(results, expected=None):
    bad = sorted((r for r in results if not r["ok"]), key=lambda r: r["repo"])
    missing = sorted(set(expected or ()) - {r["repo"] for r in results})
    if not results:
        return "No tests were run.\n"
    lines = [f"{len(results) - len(bad)} of {len(results)} repos pass their own tests with the newest release of "
             "everything they build on.", ""]
    if not bad and not missing:
        return "\n".join(lines + ["All pass."]) + "\n"
    for r in bad:
        lines += [f"### [{r['repo']}](https://github.com/{ORG}/{r['repo']})", ""]
        lines += [f"- `{n}`" for n in r.get("names", [])]
        tail = r["tail"].replace("```", "'''")[-1500:]
        lines += ["", "<details><summary>The end of the output</summary>", "", "```", tail, "```", "</details>", ""]
    if missing:
        lines += ["### Not run", "", ", ".join(missing), ""]
    text = "\n".join(lines) + "\n"
    return text if len(text) < 60000 else text[:60000] + "\n```\n</details>\n\n… and more: see the run.\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("list")
    p.add_argument("--shards", type=int, default=12)
    p = sub.add_parser("run")
    p.add_argument("repos", nargs="+")
    p.add_argument("--out", help="write the results here as JSON")
    p = sub.add_parser("report")
    p.add_argument("dir")
    p.add_argument("--expected", default="", help="the repos that should have been run")
    a = ap.parse_args()
    if a.what == "list":
        print(json.dumps(shards(list(repos()), a.shards)))
    elif a.what == "run":
        results = []
        for name in a.repos:
            results.append(run(name))
            r = results[-1]
            print(f"{'ok  ' if r['ok'] else 'FAIL'} {name} ({r['seconds']} s)", flush=True)
            if not r["ok"]:
                print(r["tail"], flush=True)
            if a.out:
                json.dump(results, open(a.out, "w", encoding="utf-8"))
    else:
        results = [r for f in glob.glob(os.path.join(a.dir, "**", "*.json"), recursive=True)
                   for r in json.load(open(f, encoding="utf-8"))]
        text = report(results, a.expected.split())
        print(text)
        sys.exit("All pass." not in text)


if __name__ == "__main__":
    main()
