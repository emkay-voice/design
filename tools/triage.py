"""Keep the project "Emkay overview" and the labels of emkay-voice's issues together.

    python tools/triage.py [--dry-run]

- An open issue that isn't in the project is added: under New, or where its
  label says (now, next, later) when it already has one.
- The project decides: an issue's Status becomes its label, and the old one goes.
- An issue that is open again after Done goes back to New.
- An issue without an Area gets the one its repo belongs to.
- An open pull request is added too, with an Area, for the tab Pull requests.
  Only one from somebody else that no issue covers goes under New: the rest get no
  Status, and stay off the board. A pull request's labels are left alone.

Needs `gh` with a token that may write the organisation's projects and the
repos' issues (GH_TOKEN). It prints only numbers and never a repo or a title:
the log is public, and some of the repos aren't.
"""
import argparse, collections, json, re, subprocess, time

ORG = "emkay-voice"
PROJECT = 1
#: their issues are ideas for articles, not work (news has a board of its own: tools/out_loud.py)
SKIP = {"news", "nugget"}
#: whose pull requests aren't news
OURS = {"andlo"}
PRIORITY = {"Now": "now", "Next": "next", "Later": "later"}
#: name: (colour, description) – guide/issues.md
LABELS = {
    "now": ("b60205", "Being worked on, or first in line"),
    "next": ("fbca04", "Important, after what is marked now"),
    "later": ("cfd3d7", "Good, but no hurry"),
    "waiting": ("f9d0c4", "Waiting for an answer, a person or hardware"),
}

#: the project's Area: the first that matches the repo's name. Emkay, Emkay Home
#: and Devices are the core, with the parts they can't do without (guide/issues.md)
AREAS = [
    ("Out Loud", r"ovos-skill-emkay-out-loud|news"),
    ("Emkay", r"emkay|my|ovos-gui-web|ovos-phal-plugin-browser|ovos-PHAL-plugin-sync|ovos-xray"),
    ("Emkay Home", r"emkay-home.*|ovos-PHAL-plugin-(home|peers)|ovos-home-plugin.*"
                   r"|ovos-skill-(home|home-panel|when)|ovos-people-plugin|ha-ovos-integration"),
    ("Devices", r"emkay-(bootable|brick|capsule|reference)|ovos-PHAL-plugin-esphome"),
    ("Teachers", r"ovos-teacher-.*|ovos-skill-.*-teacher"),
    ("Skills", r"ovos-skill-.*"),
    ("Emkay Dev", r"blocks|code|dev|terminal"),
    ("Klondike and Atlas", r"klondike|atlas|books|nugget|ovos-(guide|prospector|routing-judge)"),
    ("Plugins", r"ovos-.*|channel-watch"),
]


def area(repo):
    return next((a for a, names in AREAS if re.fullmatch(names, repo)), "Tools and sites")


def first_status(labels):
    """Where an issue that isn't in the project yet goes."""
    if "waiting" in labels and "later" not in labels:
        return "Waiting"
    return next((s for s, l in PRIORITY.items() if l in labels), "New")


def pull_status(pull):
    """New for a pull request somebody else waits for an answer on, None for the
    rest: our own, a bot's (what tools/localize.py leaves gets an issue), and one
    whose issue is on the board."""
    who = pull["author"] or {}  # nobody: the account is gone
    if who.get("login") in OURS or who.get("__typename") == "Bot":
        return None
    return None if pull["closingIssuesReferences"]["totalCount"] else "New"


def label_changes(status, labels):
    """(to add, to remove) so the labels say what the Status says."""
    labels = set(labels)
    if status in PRIORITY:
        want = PRIORITY[status]
        drop = set(PRIORITY.values()) - {want}
        if status != "Later":  # something for later may well wait for somebody too
            drop.add("waiting")
        return {want} - labels, drop & labels
    if status == "Waiting":
        return {"waiting"} - labels, {"now", "later"} & labels
    return set(), set()


def gh(*args, body=None, ok=()):
    for attempt in range(4):
        r = subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=False,
                           input=json.dumps(body) if body is not None else None)
        out = r.stdout + r.stderr
        if r.returncode == 0:
            return json.loads(r.stdout) if r.stdout.strip() else None
        if any(o in out for o in ok):
            return None
        if "rate limit" not in out.lower() and "HTTP 5" not in out:
            break
        time.sleep(30 * (attempt + 1))
    # not the answer itself: it can name a repo that isn't public
    raise SystemExit("GitHub said no" + (" (is the token allowed to do this?)" if "HTTP 40" in out
                                         or "FORBIDDEN" in out or "NOT_FOUND" in out else ""))


def gql(query, **variables):
    data = gh("graphql", "--input", "-", body={"query": query, "variables": variables})
    return data["data"]


def pages(query, path, **variables):
    after = None
    while True:
        part = gql(query, after=after, **variables)
        for key in path:
            part = part[key]
        yield from part["nodes"]
        if not part["pageInfo"]["hasNextPage"]:
            return
        after = part["pageInfo"]["endCursor"]


ISSUE = "id number state repository{name isArchived owner{login}} labels(first:50){nodes{name}}"
PULL = ("id state repository{name isArchived owner{login}} author{login __typename} "
        "closingIssuesReferences(first:1){totalCount}")


def project():
    p = gql("""query($o:String!,$n:Int!){organization(login:$o){projectV2(number:$n){id
      field(name:"Status"){... on ProjectV2SingleSelectField{id options{id name}}}
      area:field(name:"Area"){... on ProjectV2SingleSelectField{id options{id name}}}}}}""",
            o=ORG, n=PROJECT)["organization"]["projectV2"]
    items = pages("""query($o:String!,$n:Int!,$after:String){organization(login:$o){projectV2(number:$n){
      items(first:100,after:$after){pageInfo{hasNextPage endCursor} nodes{id
        fieldValueByName(name:"Status"){... on ProjectV2ItemFieldSingleSelectValue{name}}
        area:fieldValueByName(name:"Area"){... on ProjectV2ItemFieldSingleSelectValue{name}}
        content{__typename ... on Issue{%s} ... on PullRequest{%s}}}}}}}""" % (ISSUE, PULL), ("organization", "projectV2", "items"), o=ORG, n=PROJECT)
    return p, [i for i in items if (i["content"] or {}).get("id")]


def open_issues():
    found = pages("""query($q:String!,$after:String){search(query:$q,type:ISSUE,first:100,after:$after){
      pageInfo{hasNextPage endCursor} nodes{... on Issue{%s}}}}""" % ISSUE, ("search",),
                  q=f"org:{ORG} is:issue is:open archived:false")
    return [i for i in found if i.get("id") and i["repository"]["name"] not in SKIP]


def open_pulls():
    found = pages("""query($q:String!,$after:String){search(query:$q,type:ISSUE,first:100,after:$after){
      pageInfo{hasNextPage endCursor} nodes{... on PullRequest{%s}}}}""" % PULL, ("search",),
                  q=f"org:{ORG} is:pr is:open archived:false")
    return [p for p in found if p.get("id")]


def ours(issue):
    """The board may hold issues from repos outside the organisation (andlo's own):
    they are left alone, as the script may neither label them nor guess an area."""
    return issue["repository"]["owner"]["login"].lower() == ORG.lower()


def names(issue):
    return {l["name"] for l in issue["labels"]["nodes"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    dry = ap.parse_args().dry_run
    count = collections.Counter()
    p, items = project()

    def choose(item, field, name):
        if not dry:
            gql("""mutation($p:ID!,$i:ID!,$f:ID!,$o:String!){updateProjectV2ItemFieldValue(input:{
              projectId:$p,itemId:$i,fieldId:$f,value:{singleSelectOptionId:$o}}){projectV2Item{id}}}""",
                p=p["id"], i=item, f=field["id"], o=next(o["id"] for o in field["options"] if o["name"] == name))

    def add(content, status, where):
        if not dry:
            item = gql("""mutation($p:ID!,$c:ID!){addProjectV2ItemById(input:{projectId:$p,contentId:$c}){
              item{id}}}""", p=p["id"], c=content["id"])["addProjectV2ItemById"]["item"]["id"]
            if status:
                choose(item, p["field"], status)
            choose(item, p["area"], where)

    known = {i["content"]["id"] for i in items}
    there = {i["content"]["id"]: i for i in items if i["content"].get("__typename") == "PullRequest"}
    items = [i for i in items if i["content"]["id"] not in there]
    for pull in open_pulls():
        status, where = pull_status(pull), area(pull["repository"]["name"])
        i = there.get(pull["id"])
        if not i:
            add(pull, status, where)
            count["pull requests added" + (f" under {status}" if status else "")] += 1
            continue
        if status and (i["fieldValueByName"] or {}).get("name") in (None, "Done"):
            choose(i["id"], p["field"], status)
            count["pull requests to New"] += 1
        if not i["area"]:
            choose(i["id"], p["area"], where)

    work, outside = [], 0
    for i in items:
        issue, status = i["content"], (i["fieldValueByName"] or {}).get("name")
        if not ours(issue):
            outside += 1
            continue
        if issue["state"] != "OPEN" or issue["repository"]["isArchived"]:
            continue
        if status in (None, "Done"):
            status = "New"
            choose(i["id"], p["field"], status)
            count["back to New"] += 1
        if not i["area"]:
            choose(i["id"], p["area"], area(issue["repository"]["name"]))
            count["given an area"] += 1
        work.append((issue, status))
    for issue in open_issues():
        if issue["id"] in known:
            continue
        status = first_status(names(issue))
        add(issue, status, area(issue["repository"]["name"]))
        count[f"added under {status}"] += 1
        work.append((issue, status))
    made = set()
    for issue, status in work:
        repo = f"repos/{ORG}/{issue['repository']['name']}"
        new, drop = label_changes(status, names(issue))
        count["labels changed"] += bool(new or drop)
        if dry:
            continue
        for l in new:
            if (repo, l) not in made:
                gh(f"{repo}/labels", "--input", "-", ok=("already_exists",),
                   body={"name": l, "color": LABELS[l][0], "description": LABELS[l][1]})
                made.add((repo, l))
            gh(f"{repo}/issues/{issue['number']}/labels", "--input", "-", body={"labels": [l]})
        for l in drop:
            gh("-X", "DELETE", f"{repo}/issues/{issue['number']}/labels/{l}", ok=("HTTP 404",))
    waiting = sum(s == "New" for _, s in work)
    print(("Would do: " if dry else "") + (", ".join(f"{v} {k}" for k, v in count.items() if v) or "nothing to do"))
    print(f"{len(work)} open issues, {waiting} under New"
          + (f", {outside} from outside {ORG} left alone" if outside else ""))


if __name__ == "__main__":
    main()
